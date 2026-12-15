# 01 / Firmware and project integration

## Decision

Use the existing 16 MHz Uno R3 and retain the MPU-6050 complementary filter as the embedded baseline. The firmware reads registers over Wire, estimates sensor bias at startup and combines gravity with integrated rates. Keeping the new estimators offline allows comparison on identical records without changing the motor loop. The STM32 and FreeRTOS evaluation is deferred in [issue 1](https://github.com/Chirag-R-Karanth/Drone/issues/1).

## Evidence

[Pull request 2](https://github.com/Chirag-R-Karanth/Drone/pull/2) brought the R, Simulink, KiCad and mechanical projects into the firmware tree. The earlier R run measured 0.216 degrees roll and 0.086 degrees pitch RMS error over a synthetic eight-second trace. It included a vertical acceleration pulse. Reproduce with Rscript analysis/fusion.R. Those numbers use a different trajectory from Phase 2.

The host C++ and AVR simulator checks exercise known tilt, rejection of a 2 g sample, mixer directions and receiver checksum handling. Both compile the same Control.h as the Uno. The sketch defaults to inactive motor outputs. A build or simulated sample does not exercise the physical bus or PWM timing.

## Verification gap

Measure the actual loop period, PWM jitter, sensor axis signs and receiver behavior after interrupted power. Record scope traces and firmware revision beside every capture. Preserve the hardware guide's props-off boundary. MATLAB and KiCad need native checks. The bench serial stream added later has a separate build flag.
