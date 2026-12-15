# 02 / Estimation and control experiments

## Which estimator handled injected bias better?

In this simulation the two-state Kalman filter reduced median roll RMSE from 0.2340 to 0.1153 degrees. This compares two configurations on the same synthetic input. It cannot establish which estimator performs better on a vibrating airframe.

| Roll RMSE statistic | Complementary | Kalman |
|---|---:|---:|
| Median, degrees | 0.23405 | 0.11529 |
| 95th percentile, degrees | 0.56524 | 0.14857 |

Run python -m lab.monte for 40 paired trials, seeds 0 through 39. Each lasts eight seconds at 200 Hz. Truth is 20 sin(1.5 t) degrees. A constant rate bias varies by seed with standard deviation 0.65 degrees/s. Independent rate and gravity noise standard deviations are 0.4 degrees/s and 1 degree. Both filters miss the observation between 3 and 3.4 seconds. The gyro remains available. The observation is a noisy angle directly, so translation and vibration are excluded. The [trial table](data/trials.csv) preserves the pairs.

## Estimator derivation

Integrating the measured angular rate minus estimated bias gives angle at the next sample. Retaining the bias as a random walk gives the transition F = [[1, -dt], [0, 1]]. The covariance prediction is F P F transpose plus process covariance. Observing the angle alone selects the first column of predicted P. Dividing that column by P00 plus observation variance yields the Kalman gain. The Joseph update maintains symmetry and positive semidefiniteness up to rounding.

The complementary estimate uses weight dt / (0.45 + dt) for gravity. During invalid acceleration only the gyro prediction is retained. The quaternion EKF instead propagates a unit quaternion and estimates small rotation and bias errors. Predicted gravity is the inverse rotation of world vertical. A small right rotation produces a gravity residual with Jacobian skew(h). No observation constrains yaw about gravity.

## Closed-loop simulation

The 1.2 kg rigid-body model commands roll and pitch steps with a 45 ms motor lag. At proportional gains 0.22, 0.38 and 0.55, full-run roll tracking RMSE was 2.927, 2.359 and 2.114 degrees. The gain sweep holds integral and derivative coefficients constant. The lowest error alone does not establish actuator margin or disturbance rejection.

With lever L = 0.225 / sqrt(2), differential thrust u creates roll moment 4 L u. Solving I times angular acceleration plus drag times rate equal to moment and including the motor pole gives G(s) = 4L / [s(Is+b)(0.045s+1)]. The nominal continuous loop has poles near -52.39, -15.90, -2.45 plus or minus 2.72i and -0.110. The slow real pole motivates longer settling measurements. The result omits delay and saturation. See the [Bode and locus plots](data/control.png). No simulated gain is an Uno recommendation.
