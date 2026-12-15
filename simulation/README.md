# UnoQuad in Simulink

In MATLAB change directory to simulation and run run_quad. It opens the text-format UnoQuad.mdl model, runs eight seconds at 200 Hz, compares every logged sample with a direct MATLAB loop, saves a local SLX copy and plots roll, pitch and motor commands. The model uses a Level-1 MATLAB S-function. Keep all files together. MATLAB and Simulink are required. No hardware connection is involved.

quad_core.m contains the sensor, gravity gate, complementary fusion, angle and rate control, mixer and a simplified rotational plant. quad_step.m handles Simulink state and output callbacks. The log columns are time, two targets, two true angles, two estimates, yaw rate and four pulse widths.

The plant assumes a 45 ms motor time constant, ideal axes and illustrative torque gains. It starts armed at 1400 us and omits radio, takeoff, translation, vibration, battery and fault handling. Do not use it to certify gains. Native MATLAB execution and SLX conversion remain unverified.
If your release cannot read the MDL, run build_quad to construct UnoQuadNative.slx from Simulink library blocks. Run that model directly to log flight.
