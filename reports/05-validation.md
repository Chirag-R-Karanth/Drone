# 05 / Reproduction and acceptance plan

## Reproduce the software evidence

Use an isolated Python environment, install requirements.txt, then run the following from the root.

    python -m unittest discover -s tests -v
    python -m lab.monte
    python -m lab.flight --headless
    python -m lab.control
    python -m lab.fea

The local suite passed eleven tests through Phase 4. It covers tilt and bias estimation, EKF convergence, PID saturation, the DSP fixture, model tracking, serial parsing, recording, energy, PCB connectivity, STL closure and beam convergence. CI also compiles the C++ checks and the Uno sketch. The [workflow](../.github/workflows/checks.yml) describes its environment. Use [the AVR instructions](../tests/README.md) for local simulator checks.

## Evidence still needed

| Gate | Evidence to keep | Status |
|---|---|---|
| Electrical review | Native ERC and DRC, measured header spacing, independent pin map | Open |
| Sensor bench | Raw capture, calibrated angle fixture, sample interval histogram | Open |
| Radio | Props-off disconnect, hold-last and reconnect traces | Open |
| Timing | Scope traces for all PWM lines and loop overruns | Open |
| Mechanical | As-built dimensions, static deflection and modal sweep | Open |
| Power | Meter comparison, thermal traces and current margin | Open |
| MATLAB | Model execution and reference comparison | Open |

For each physical run save the date, commit ID, component revisions, instrument settings, raw observations and the criterion decided before the test. Record failures as well as passes. Do not substitute the demo CSV for a physical capture.

## Release decision

This revision is suitable for offline analysis and early props-off checks. It is not flight-qualified. Resolve the open items before any flight review. Treat the optional shield and custom frame as independent prototypes. Verify each separately before combining them. The migration backlog remains open.
