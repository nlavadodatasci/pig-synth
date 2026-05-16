# Contributing to pig_synth

Thank you for your interest in contributing! This project is an
educational/research-oriented skeleton for synthetic data generation in
precision livestock farming. Contributions of all sizes are welcome,
from typo fixes to new render backends.

## Quick start for contributors

```bash
git clone https://github.com/YOUR_USERNAME/pig-synth.git
cd pig-synth

# Editable install with dev tools (ruff, mypy, pytest, pre-commit)
pip install -e ".[dev]"

# Install the git hooks that run lint/format on every commit
pre-commit install

# Verify everything is wired up
pytest -v
```

## Development workflow

1. **Open an issue first** for anything non-trivial. A quick discussion
   saves hours of "this isn't what we needed" later.

2. **Branch from `develop`** (not `main`). Naming convention:
   - `feat/<short-description>` for new features
   - `fix/<short-description>` for bug fixes
   - `docs/<short-description>` for documentation-only changes

3. **Write tests** for new behaviour. We aim for >85% coverage on
   `pig_synth/` (CLI excluded). Tests live in `tests/` and mirror the
   module structure: `pig_synth/foo.py` → `tests/test_foo.py`.

4. **Run the local checks** before pushing:
   ```bash
   pre-commit run --all-files   # ruff lint + format + misc hooks
   pytest                       # full test suite
   mypy pig_synth               # type checks (not yet strict)
   ```

5. **Open a PR against `develop`**. CI will run automatically. A
   maintainer will review within a few days.

## Code style

- Formatted by `ruff format` (line length 100, double quotes).
- Linted by `ruff check`. The config in `pyproject.toml` is the source
  of truth — please don't override per-file unless there's a clear reason.
- Type hints encouraged everywhere; required for public APIs.
- Docstrings in Google style for public functions and classes.

## Adding a new render backend

The point of `render.py` is that it's a clean swap-out interface. To add
a backend (e.g. ControlNet, T2I-Adapter, depth-conditioned):

1. Add a `render_<name>(scene, ...)` function in `pig_synth/render.py`.
2. Register it in the `render()` dispatcher at the bottom of that file.
3. Add the dependency under `[project.optional-dependencies]` in
   `pyproject.toml`, NOT under the core deps.
4. Add at least one integration test (marked `@pytest.mark.gpu` if it
   needs CUDA, so CI skips it).

## Reporting bugs

When opening a bug report, please include:

- The exact command you ran
- The full traceback (not just the last line)
- Output of `python --version` and `pip list` (or just the `pyproject.toml`
  optional-deps group you installed)
- Whether you're on CPU or GPU, and the GPU model if relevant

## License

By contributing, you agree that your contributions will be licensed
under the MIT License (see `LICENSE`).
