# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Real GLIGEN backend integration tested on Colab
- Bruno-project dataset loader (RLE JSON → YOLO conversion)
- Posture-conditioned size priors in layout sampling
- Active-learning loop: bias generator toward failure modes of trained model

## [0.1.0] — 2026-05-16

### Added
- Initial skeleton with mock + GLIGEN render backends
- Six-module architecture: `config`, `layouts`, `prompts`, `render`, `qa`, `export`
- CPU-only mock renderer producing stylized placeholder images
- Stub for real GLIGEN renderer (Stable Diffusion + grounded inputs)
- Layout sampler enforcing IoU constraints and bounded coordinates
- Post-generation QA with four configurable failure modes
- YOLO-format dataset export with auxiliary posture JSON
- 16 pytest tests covering layout invariants, label round-trips, QA modes
- CLI entry points: `pig-synth-mock`, `pig-synth-viz`
- GitHub Actions CI: tests on Python 3.10/3.11/3.12 + ruff lint + mypy
- Pre-commit hooks for ruff and basic file hygiene
- MIT license

[Unreleased]: https://github.com/nlavadodatasci/pig-synth/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/nlavadodatasci/pig-synth/releases/tag/v0.1.0
