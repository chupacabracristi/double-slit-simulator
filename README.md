# Double-Slit Quantum Interference Simulator (Assignment 0)

Interactive desktop simulator of Young's double-slit experiment built in Python 3.13. It models wave interference, single-slit diffraction envelopes, particle-by-particle quantum detection via rejection sampling, and wave-function collapse under a which-path observer.

## Architecture

- `src/maths_framework/` - pure mathematical and physical intensity models (I(y), fringe spacing, de Broglie wavelength, rejection sampling).
- `src/validators/` - input validation layer ensuring physical bounds and raising domain-specific exceptions on invalid user input.
- `src/services/` - simulation orchestration, presets (Red He-Ne Laser, Green Laser, Electron Beam), and histogram binning.
- `src/gui/` - Tkinter desktop interface (optical bench canvas, intensity curve + particle histogram, real-time animation).
- `tests/` - unit and integration test suite with 100% statement coverage across `maths_framework`, `validators`, and `services`.
- `docs/api/` - auto-generated HTML API documentation (`pdoc`).
- `docs/USER_MANUAL.md` - step-by-step usage guide.

## Installation & Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running the Application

```bash
python -m src.gui.main
```

## Running Tests & Coverage

```bash
pytest --cov=src/maths_framework --cov=src/validators --cov=src/services --cov-report=term-missing
```

## Regenerating API Documentation

```bash
PYTHONPATH=. pdoc src -o docs/api
```

Open `docs/api/index.html` in a browser to inspect all modules, classes, and functions.
