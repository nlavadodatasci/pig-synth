# pig_synth

[![CI](https://github.com/nlavadodatasci/pig-synth/actions/workflows/ci.yml/badge.svg)](https://github.com/nlavadodatasci/pig-synth/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

A skeleton for **GLIGEN-style synthetic data generation** for pig
detection, inspired by [Intflow's edgefarm](https://intflow.ai)
production pipeline.

The point of this repo is **pedagogical and incremental**: it lets you
develop and validate every step of the pipeline on a CPU-only laptop
(no GPU required), and swap in a real Stable Diffusion + GLIGEN backend
only when you have GPU access (Colab, RunPod, etc).

> [!NOTE]
> This is a research skeleton, not a production system. The mock
> renderer produces stylized placeholders — useful for wiring the
> pipeline end-to-end and unit-testing every component, but **not**
> useful for training a real model. For that, plug in the GLIGEN
> backend (see [Switching to real GLIGEN](#switching-to-real-gligen)).

## Why this design

In a GLIGEN-style pipeline, the diffusion model is just one of five
components, and arguably the least interesting one:

```
sample_scene ─► scene_to_prompt ─► render ─► qa.check ─► export.write_yolo
   (CPU)            (CPU)         (CPU/GPU)    (CPU)         (CPU)
```

Four of five components run on CPU. The one that needs a GPU has a
clean interface that can be mocked out completely. So we develop and
test everything that doesn't need a GPU *first*, with full visual
debugging, and only burn GPU credits when we know the rest is solid.

## Quick start

```bash
git clone https://github.com/nlavadodatasci/pig-synth.git
cd pig-synth
pip install -e .

# Generate 50 mock scenes
pig-synth-mock --n 50 --out outputs/test1

# Verify labels visually
pig-synth-viz --dataset outputs/test1 --n 4
```

For development:

```bash
pip install -e ".[dev]"
pre-commit install
pytest -v
```

Outputs:

* `outputs/test1/images/*.png` — stylized placeholder renders
* `outputs/test1/labels/*.txt` — YOLO-format labels
* `outputs/test1/posture_meta/*.json` — auxiliary posture data
* `outputs/test1/data.yaml` — ready to feed Ultralytics YOLO
* `outputs/test1/_debug_overlays/*.png` — visual sanity check

## Module map

| File | Runs on | Responsibility |
|---|---|---|
| `config.py` | CPU | All tunables — no magic numbers anywhere else |
| `layouts.py` | CPU | Sample plausible (boxes + posture + breed) scenes |
| `prompts.py` | CPU | Translate a scene into GLIGEN's grounded inputs |
| `render.py` | CPU **or** GPU | Mock (CPU, fast) vs GLIGEN (GPU, real) |
| `qa.py` | CPU | Post-generation quality filters — the safety net |
| `export.py` | CPU | YOLO-format dataset writer |
| `cli.py` | CPU | Argparse-based entry points |

## Switching to real GLIGEN

On a GPU machine (Colab/RunPod with ≥8 GB VRAM):

```bash
pip install -e ".[gpu]"
```

```python
from diffusers import StableDiffusionGLIGENPipeline
import torch

from pig_synth import layouts, render
from pig_synth.config import LayoutConfig, SceneConfig

pipe = StableDiffusionGLIGENPipeline.from_pretrained(
    "masterful/gligen-1-4-generation-text-box",
    variant="fp16",
    torch_dtype=torch.float16,
).to("cuda")

scene = layouts.sample_scene(LayoutConfig(), SceneConfig(), seed=42)
img = render.render_gligen(scene, pipe=pipe, seed=42)
```

Nothing else in the pipeline changes.

## What's still missing (deliberately)

This is a skeleton, not the finished pipeline. Honest gaps:

1. **Layout sampler is naive.** Real pigs cluster around feeders, walls,
   and each other. We sample uniformly. A real one would learn a spatial
   prior from your real videos.

2. **Mock renderer doesn't simulate occlusion correctly.** Two overlapping
   ellipses both stay visible; in reality the back pig would be occluded.
   GLIGEN handles this correctly because it's a real generative model.

3. **No posture-conditioned shape priors.** A "lying" pig should be wider
   than a "standing" one. We use the same size distribution for all
   postures. Easy fix when you want it.

4. **No physics check.** Two pigs can be sampled too close; QA only
   catches it via the max-pair-IoU constraint in `layouts.py`, which is
   a proxy. A real pipeline would use depth ordering.

5. **No active-learning loop.** A real pipeline would track which scenes
   the trained model fails on, bias the synthetic generator toward those
   failure modes, and iterate.

These are tracked in [CHANGELOG.md](CHANGELOG.md) under `[Unreleased]`
and are good first issues for new contributors.

## Comparison to Intflow's real pipeline (best guesses)

| Aspect | This skeleton | Intflow (inferred from public sources) |
|---|---|---|
| Generator | GLIGEN + SD 1.5 | GLIGEN + SD fine-tuned on pig data |
| Seed images per farm | N/A | ~10 photos |
| Throughput | 1 image / 20s on A100 | Same order; 200k/day claimed |
| Layout prior | Uniform | Learned from real video |
| QA | 4 heuristic checks | Likely a learned classifier |
| Real:synth ratio | 80:20 default | Unknown |
| Output | YOLO format | Proprietary (probably PaddleDetection) |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). TL;DR: open an issue first,
branch from `develop`, keep tests green, run `pre-commit`.

## License

[MIT](LICENSE). © 2026 pig_synth contributors.

## Citation

If this code helped your research, please cite as:

```bibtex
@software{pig_synth_2026,
  title  = {pig_synth: A GLIGEN-style synthetic data pipeline skeleton},
  year   = {2026},
  url    = {https://github.com/nlavadodatasci/pig-synth}
}
```
