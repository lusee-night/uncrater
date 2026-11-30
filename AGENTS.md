# Repository Guidelines

## Project Structure & Module Organization

`uncrater/` decodes LuSEE-Night spectrometer telemetry: `Packet_*.py` implements packet types, and `Collection.py` groups recorded packets. Versioned bindings live in `uncrater/coreloop/`; preserve compatibility with historical firmware layouts.

`commander/` handles hardware and simulator backends; `scripter/` builds command sequences. `test/` contains integration tests, `test/standalone/` contains pytest tests, and `test/report_templates/` holds LaTeX report assets. Operational instructions are in `documentation/`; firmware upload utilities are in `swupdate/`.

## Build, Test, and Development Commands

Run commands from the repository root; scripts depend on relative import paths. Use Python 3.11 to match CI.

- `pip install -r requirements.txt` installs Python dependencies.
- `export CORELOOP_DIR=../coreloop` selects an external coreloop checkout. Build its Python bindings and simulator following that repository's instructions before running simulator tests.
- `python test/cli_driver.py -l` lists integration tests; `-i alive` shows a test's setup and options.
- `python test/cli_driver.py -r alive -b coreloop --skip-report` runs the aliveness test against the local simulator without LaTeX rendering.
- `python test/cli_driver.py -a alive` repeats analysis and report generation using existing session data. PDF reports require `pdflatex`.
- `python -m pytest test/standalone/` runs standalone tests. C parity checks may skip when coreloop's shared library is unavailable.

## Coding Style & Naming Conventions

Use four-space indentation and follow surrounding Python style. Prefer `snake_case` for new functions and variables; retain established names such as `Packet_Spectrum` and `Test_Alive`. No repository-wide formatter or linter configuration is present; keep formatting changes focused.

## Testing Guidelines

Add algorithm regression tests as `test/standalone/test_*.py` with `test_*` functions. Integration tests inherit `Test` from `test/test_base.py`; register them in `test/cli_driver.py`, keep option/help keys identical, and supply the corresponding report template.

CI runs standalone pytest tests plus simulator tests `alive`, `time_resolved`, and `data_interface`. No coverage threshold is configured. Keep generated `session*/` and `prod*/` artifacts out of commits.

## Commit & Pull Request Guidelines

History uses short, descriptive subjects such as “Fix AppId packet type helpers”; follow that pattern. PRs should explain the behavior changed, link relevant issues, and state validation commands, results, and any hardware or firmware dependencies. Include report excerpts or plots when analysis output changes.
