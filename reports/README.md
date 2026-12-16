# Engineering report | Uno R3 quadcopter

**Decision. Keep the Uno as the reference platform and validate the estimator on a bench before changing the controller.** The project now has a reproducible simulation, a read-only acquisition path and mechanical and electrical prototypes. The current evidence supports software experiments. It does not establish stable flight.

[Download the engineering report (PDF)](engineering.pdf) · [IEEE-style paper source](paper.tex) · [Simulation data](data/trials.csv)

| Phase | Report | Main finding |
|---|---|---|
| 1 | [System integration](01-integration.md) | Four design projects share one Uno baseline |
| 2 | [Estimation and control](02-estimation.md) | Median synthetic roll RMSE fell from 0.234 to 0.115 degrees |
| 3 | [Instrumentation](03-instrumentation.md) | The optional USB build added 122 flash bytes |
| 4 | [Electronics and mechanics](04-design.md) | The first idealized arm mode is near 33 Hz |
| 5 | [Validation and release](05-validation.md) | Eleven local checks passed. Physical gates remain open |
| 6 | [Recording timing](06-timing.md) | All 1,499 synthetic intervals measured 20 ms |

The biggest measurement gap is vibration. The optional dashboard targets 50 samples per second, too slow to measure the predicted first bending mode without aliasing. Collect a higher-rate trace independently before choosing a notch frequency. The 65 Hz DSP test uses synthetic data and does not identify a real airframe resonance.

The first Kalman comparison uses a single simulated axis with additive angle noise. Its advantage may change with translational acceleration, mounting compliance or timing jitter. Use the same independent angle reference and captured samples for both algorithms. Track temperature and sample loss alongside roll error.

Run python reports/build.py to regenerate the PDF from these reports. To compile paper.tex, run pdflatex paper.tex twice from reports with IEEEtran installed. The PDF report and the paper are separate documents.
