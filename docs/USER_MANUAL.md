# User Manual - Double-Slit Simulator

## 1. Launching the Simulator

Activate the virtual environment and start the GUI from the project root:

```bash
source .venv/bin/activate
python -m src.gui.main
```

## 2. Interface Overview

The window is organized into three main panels:

1. **Left Control Panel (Experiment Setup):**
   - **Preset:** Switch between calibrated setups (Red He-Ne Laser 632.8 nm, Green Diode Laser 532 nm, Electron Beam 50 pm).
   - **View Mode:** Wave Intensity, Particle Impacts, or Combined.
   - **Physical Parameters (SI Units):** Wavelength, slit separation, slit width, screen distance, screen half-width, and particle count.
   - **Quantum Measurement:**
     - *Activate Which-Path Observer (Collapse)* disables the interference term and displays the classical two-slit pattern.
     - *Overlay Classical / Wave Comparison* plots the reference curve on top of the active mode.
   - **Actions:** Run / Validate Parameters, Animate Particle-by-Particle, and Reset Selected Preset.

2. **Center Panel (Optical Bench & Detection Screen):**
   Shows the emitter, the double-slit barrier, propagating circular wavefronts, and accumulated particle hits on the detector screen.

3. **Right Panel (Intensity I(y) & Histogram):**
   Overlays the theoretical intensity distribution I(y) with the empirical particle histogram and displays the fringe spacing.

## 3. Recommended Walkthroughs

- **Standard Interference Pattern:** Select *Red He-Ne Laser (632.8 nm)*, click *Reset Selected Preset*, and press *Animate Particle-by-Particle*.
- **Wave-Function Collapse:** Enable both *Activate Which-Path Observer (Collapse)* and *Overlay Classical / Wave Comparison* to compare both distributions.
- **Quantum Matter Waves:** Switch to *Electron Beam (de Broglie 50 pm)* to observe matter-wave interference fringes.
- **Input Validation:** Enter `-5` in the *Wavelength* field and click *Run / Validate Parameters* to see the validation dialog intercept bad input safely.

## 4. Screenshots

Screenshots are stored in `docs/screenshots/`:

- `docs/screenshots/wave_interference.png` - Combined wave + particle interference fringes.
- `docs/screenshots/observer_collapse.png` - Which-path observer enabled with comparison overlay.
- `docs/screenshots/electron_beam.png` - Electron beam preset.
- `docs/screenshots/validation_error.png` - Validation warning on invalid input.
