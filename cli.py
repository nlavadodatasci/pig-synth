"""Command-line entry points exposed via pyproject.toml [project.scripts].

After `pip install -e .` you can run:

    pig-synth-mock --n 50 --out outputs/test1
    pig-synth-viz --dataset outputs/test1 --n 4

instead of the longer `PYTHONPATH=. python examples/run_mock.py ...` form.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

from . import export, layouts, qa, render
from .config import LayoutConfig, QAConfig, SceneConfig
from .prompts import scene_to_prompt


def run_mock_cli(argv: list[str] | None = None) -> int:
    """End-to-end mock dataset generation. Returns process exit code."""
    ap = argparse.ArgumentParser(prog="pig-synth-mock")
    ap.add_argument("--n", type=int, default=20, help="number of scenes to attempt")
    ap.add_argument("--out", default="outputs/mock_dataset", help="output directory")
    ap.add_argument("--backend", default="mock", choices=["mock", "gligen"])
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)

    layout_cfg = LayoutConfig()
    scene_cfg = SceneConfig()
    qa_cfg = QAConfig()

    print(f"[pig_synth] generating {args.n} scenes, backend={args.backend}")
    print(f"[pig_synth] output → {args.out}")

    t0 = time.time()
    n_passed = 0
    failure_counter: Counter = Counter()
    posture_counter: Counter = Counter()

    for i in range(args.n):
        scene = layouts.sample_scene(layout_cfg, scene_cfg, seed=args.seed + i)
        if i == 0:
            grounded = scene_to_prompt(scene)
            print(f"[pig_synth] example caption: {grounded.caption!r}")
            print(f"[pig_synth] example phrase[0]: {grounded.phrases[0]!r}")

        img = render.render(scene, backend=args.backend)
        report = qa.check(img, scene, qa_cfg)
        if not report.passed:
            for reason in report.reasons:
                failure_counter[reason.split("(")[0]] += 1
            continue

        export.write_yolo(img, scene, out_dir=args.out, stem=f"frame_{i:06d}")
        n_passed += 1
        for pig in scene.pigs:
            posture_counter[pig.posture] += 1

    export.write_data_yaml(args.out)

    elapsed = time.time() - t0
    summary = {
        "attempted": args.n,
        "passed": n_passed,
        "yield_rate": n_passed / max(1, args.n),
        "elapsed_sec": round(elapsed, 2),
        "scenes_per_sec": round(args.n / max(1e-6, elapsed), 2),
        "failure_modes": dict(failure_counter),
        "posture_distribution": dict(posture_counter),
    }
    print("\n[pig_synth] run summary:")
    print(json.dumps(summary, indent=2))

    out_path = Path(args.out)
    out_path.mkdir(parents=True, exist_ok=True)
    (out_path / "run_summary.json").write_text(json.dumps(summary, indent=2))

    return 0


def visualize_cli(argv: list[str] | None = None) -> int:
    """Overlay YOLO labels on generated images for visual QA."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("ERROR: visualize_cli needs Pillow. `pip install Pillow`.", file=sys.stderr)
        return 1

    import numpy as np

    ap = argparse.ArgumentParser(prog="pig-synth-viz")
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    ds = Path(args.dataset)
    img_dir = ds / "images"
    lbl_dir = ds / "labels"
    out_dir = Path(args.out) if args.out else ds / "_debug_overlays"

    img_files = sorted(img_dir.glob("*.png"))[: args.n]
    print(f"[viz] rendering overlays for {len(img_files)} images → {out_dir}")

    for img_path in img_files:
        labels = []
        label_path = lbl_dir / f"{img_path.stem}.txt"
        if label_path.exists():
            for line in label_path.read_text().splitlines():
                parts = line.strip().split()
                if len(parts) == 5:
                    cls = int(parts[0])
                    cx, cy, w, h = map(float, parts[1:])
                    labels.append((cls, cx, cy, w, h))

        img_arr = np.array(Image.open(img_path).convert("RGB"))
        pil = Image.fromarray(img_arr)
        draw = ImageDraw.Draw(pil)
        H, W = img_arr.shape[:2]
        for cls, cx, cy, w, h in labels:
            x1 = int((cx - w / 2) * W)
            y1 = int((cy - h / 2) * H)
            x2 = int((cx + w / 2) * W)
            y2 = int((cy + h / 2) * H)
            draw.rectangle([x1, y1, x2, y2], outline=(0, 255, 0), width=3)
            draw.text((x1 + 4, y1 + 4), f"cls {cls}", fill=(0, 255, 0))

        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{img_path.stem}_overlay.png"
        pil.save(out_path)
        print(f"  {img_path.name}: {len(labels)} boxes drawn → {out_path.name}")

    return 0


if __name__ == "__main__":
    sys.exit(run_mock_cli())
