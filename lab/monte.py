"""Reproducible single-axis synthetic comparison, one row per seed."""
import numpy as np
from .kalman import Tilt


def trial(seed, count=1600):
    rng = np.random.default_rng(seed)
    dt = .005
    t = np.arange(count)*dt
    truth = 20*np.sin(1.5*t)
    rate = 30*np.cos(1.5*t)+rng.normal(0,.65)+rng.normal(0,.4,count)
    measurement = truth+rng.normal(0,1,count)
    kf = Tilt()
    comp = 0.
    errors = []
    for i in range(count):
        valid = not (3<t[i]<3.4)
        comp += rate[i]*dt
        if valid:
            comp += dt/(.45+dt)*(measurement[i]-comp)
        estimate = kf.step(rate[i],measurement[i] if valid else None,dt)
        errors.append([comp-truth[i],estimate-truth[i]])
    return np.sqrt(np.mean(np.square(errors),axis=0))


if __name__ == "__main__":
    runs = np.array([trial(i) for i in range(40)])
    print("Median and 95th percentile RMSE in degrees, complementary then Kalman")
    print(np.percentile(runs,[50,95],axis=0))
    np.savetxt("trials.csv",np.c_[np.arange(len(runs)),runs],delimiter=",",
               header="seed,complementary_deg,kalman_deg")
