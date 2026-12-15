# Offline control lab

Install Python 3.12 or later and run these commands from the project root.

    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python -m lab.monte
    python -m lab.control
    python -m lab.flight

The simulator shows body orientation, plan view and target tracking. Drag the 3D view to rotate. Space pauses and another key resumes. Use --headless to just compare gains. Orange identifies the front arms. See simulation/linear_quad.m for the MATLAB counterpart and control.png for the frequency response. The linear model neglects sample delay and saturation. These example gains use newtons and radians and are incompatible with Uno pulse units.

The Monte Carlo script records 40 seeded eight-second trials in trials.csv. Each simulates sinusoidal roll, bias, rate noise, 1 degree observation noise and a short observation gap. The two-state filter estimates tilt and bias. lab.ekf uses a separate six-dimensional attitude and bias error with a unit quaternion. Feed it body rates in rad/s and gravity in body coordinates, level +Z. Gravity cannot fix heading.

For a uniformly sampled single column vibration record run python -m lab.dsp samples.txt --fs 200 --notch 65 --cutoff 35. Inspect spectrum.csv and filtered.csv. Forward-backward filtering uses future data and is for offline work. MODE 0 output is too slow for this example.
