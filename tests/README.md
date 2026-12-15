# Controller notes and checks

The Uno reads raw acceleration and angular velocity directly over I2C using the Arduino core Wire transport. See the [MPU-6050 register map](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6000-Register-Map.pdf). No sensor driver, fusion, radio, PID or motor library is needed.

The sensor runs with a 1 kHz internal sample rate. The main loop targets 200 Hz. During startup the gyro mean is measured at rest. Each update converts body rates to roll and pitch rates and integrates them using measured elapsed time. For each angle the complementary filter uses

~~~text
prediction = old_angle + angular_rate * dt
weight = dt / (0.45 + dt)
angle = prediction + weight * (gravity_angle - prediction)
~~~

Acceleration outside 0.9–1.1 g skips gravity correction. Sustained horizontal acceleration can still bias the estimate. Yaw uses rate only. There is no absolute heading, position or altitude hold.

An outer proportional angle loop requests up to 20 degrees of nominal stick tilt. Inner PI loops convert rate errors into motor pulse corrections. The mixer clips outputs individually. Gains are provisional. Clipping can reduce control authority. No automatic landing, battery cutoff, independent watchdog or redundant IMU is implemented.

A missing valid radio frame for over 100 ms or tilt beyond 45 degrees disarms. IMU errors and active-mode loop periods above 7.5 ms latch a fault and cease pulses. A cutoff can cause a fall. Receiver-generated failsafe frames are indistinguishable from stick inputs. Arming requires a recent left-yaw gesture followed by centered yaw and a high switch. Test that a link interruption does not cause rearming, especially during the two-second gesture window. Check this explicitly with props removed. Do not fly with that behavior. Software-timed pulses are subject to interrupt jitter.

## Repeat the checks on Windows

Run from the repository root with Arduino CLI, Node and npm available. The PowerShell script uses the AVR compiler path installed by Arduino AVR Boards 1.8.8.

~~~powershell
arduino-cli core install arduino:avr@1.8.8
0..5 | ForEach-Object {
  arduino-cli compile --fqbn arduino:avr:uno --build-property "compiler.cpp.extra_flags=-DMODE=$_" Quad
  if ($LASTEXITCODE) { throw "Build failed" }
}
npm.cmd install --prefix .tools --ignore-scripts avr8js@0.21.1
./tests/run.ps1
~~~

The test compiles the actual Control.h for the ATmega328P and executes it in AVR8js. It checks rejection of a 2 g gravity observation, convergence to known roll and pitch, motor differential signs, a valid i-BUS packet and corruption rejection. It does not simulate the sketch loop, electrical signals, arming sequence, ESC response or airframe dynamics.
