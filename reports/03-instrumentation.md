# 03 / Instrumentation and replay

## Finding

A separate MODE 0 stream makes paired comparisons possible without issuing motor commands. The ordinary monitor omits raw sensor samples. The new stream targets 50 Hz with a millisecond clock and includes acceleration, bias-corrected body rates, onboard tilt and die temperature. A 50 Hz record cannot characterize vibrations above 25 Hz. High-frequency DSP experiments require a faster, uniformly sampled source.

## Resources and tests

| Uno build | Flash bytes | Static RAM bytes |
|---|---:|---:|
| Normal monitor | 11054 | 542 |
| Bench stream | 11176 | 546 |
| Controller | 10174 | 526 |

The streamed build used 122 extra flash bytes and four additional static RAM bytes versus the normal monitor. This comparison excludes peak stack consumption. Serial printing may change timing. The [GitHub run](https://github.com/Chirag-R-Karanth/Drone/actions/runs/49581845212) passed after integration.

Eight local tests covered estimation, saturation, vibration filtering, rigid-body tracking, column parsing, CSV replay and energy integration. The energy fixture supplied 12 V and 2 A for one second. Expected consumption was 0.006667 Wh or 0.5556 mAh. The desktop demo rendered headlessly. USB communication, real-time frame rate and transducer calibration remain untested.

## Collection protocol

Follow the [bench instructions](../lab/BENCH.md). Record the exact board, sensor orientation, supply, room temperature, sample gaps and firmware commit. Capture stationary data, repeatable inclinations at known angles and a return to level. Use an independent reference for ground truth. Report drift per minute and settled angle error separately. Comparing two algorithms to each other measures disagreement only.

The temperature channel measures the IMU die. Missing voltage and current stay blank. The software integrates only adjacent valid readings, using area under the power curve. A clock discontinuity starts a fresh session. Keep the original CSV with its timestamps.
