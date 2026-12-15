"""Single-axis tilt and gyro bias estimator. Angles in degrees."""
import numpy as np


class Tilt:
    def __init__(self):
        self.x = np.zeros(2)
        self.P = np.diag([4., 1.])

    def step(self, gyro, gravity, dt):
        if dt <= 0:
            raise ValueError("positive step required")
        F = np.array([[1., -dt], [0., 1.]])
        self.x = F @ self.x + [dt*gyro, 0]
        self.P = F @ self.P @ F.T + np.diag([.01, .0001])*dt
        if gravity is not None:
            K = self.P[:, 0] / (self.P[0, 0] + 1.)
            self.x += K*(gravity-self.x[0])
            A = np.eye(2) - np.outer(K, [1, 0])
            self.P = A @ self.P @ A.T + np.outer(K, K)
        return self.x[0]
