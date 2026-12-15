# Desktop dashboard

Install requirements.txt as described in README.md here. Start with the synthetic session.

    python -m lab.dashboard
    python -m lab.dashboard --record demo.csv
    python -m lab.dashboard --replay demo.csv

Close the window to finish recording. Existing files are protected. Replay advances one record per redraw with a nominal 20 ms interval. Sample timestamps on the plots preserve the captured timing. The 3D view shows measured tilt with fixed heading. No absolute heading or position is inferred. The artificial horizon shows bank and pitch. The Kalman trace estimates roll separately from the firmware.

## Live Uno

1. Remove props, disconnect ESCs and flight battery. Use just the USB Uno and IMU. Keep MODE 0. Uncomment #define BENCH_STREAM in Quad/Quad.ino, upload and close Serial Monitor.
2. Place the IMU flat. Substitute the Arduino port for COM4 in the command below. Opening serial may reset the Uno. Allow startup calibration.

       python -m lab.dashboard --port COM4 --record bench01.csv

3. Slowly tilt right and return level. Check the gravity indicator, roll traces and temperature trend. The app never sends serial commands. Close before unplugging. Comment out BENCH_STREAM and upload again to restore normal output.

Wire records begin with B and use milliseconds. CSV recordings use seconds. The remaining fields are roll and pitch (deg), acceleration (g), body rates (deg/s), MPU die temperature (C), optional volts and amps. The die reading cannot represent battery, ESC or motor temperature. Missing channels stay blank. The display reports the peak of the last 500 samples. Integration skips gaps over a second and restarts on clock reset.

Power inputs are disabled by default. Use only external conditioned voltage and current transducers rated for the application with outputs within the Uno ADC range, sharing logic ground. Never wire a pack directly to the Uno. A0 maps to volts, A1 to amps. Determine voltsPerCount from reference volts divided by A0 count, zeroCurrentCount at zero load and ampsPerCount from reference amps divided by the A1 count change. Validate at a second reference point before relying on readings. This is instrumentation only.
