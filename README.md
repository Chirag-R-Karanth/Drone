# Build an Uno R3 quadcopter

## Project guide

[Engineering report (PDF)](reports/engineering.pdf) · [Five phase reports](reports/README.md) · [Architecture](docs/architecture.md) · [Research paper source](reports/paper.tex)

| Goal | Start here |
|---|---|
| Explore the project without hardware | [Python 3D simulator and estimator experiments](lab/README.md) |
| See live tilt or replay a CSV | [Desktop dashboard](lab/BENCH.md) |
| Compare models | [R analysis](analysis/README.md) and [Simulink](simulation/README.md) |
| Inspect the boards | [UnoHub](electronics/README.md) and [UnoShield prototype](electronics/v2/README.md) |
| Inspect mechanical designs | [Commercial frame mounts](mechanical/README.md), [custom frame](mechanical/v2/README.md), [offline 3D viewer](mechanical/viewer/README.md) |
| See structural and airflow studies | [Native CalculiX / OpenFOAM simulation results](mechanical/solvers/README.md), [Python screening / ANSYS handoff](mechanical/studies/README.md) |
| View animated assembly | [Custom frame exploded-to-assembled animation](mechanical/animation/README.md) |
| Step through assembly and estimate costs | Open [docs/index.html](docs/index.html) locally after extracting the repository. Export the budget as CSV. |

![Custom-frame mechanical assembly animation](mechanical/animation/assembly.gif)

The default firmware stays on the Uno R3. [STM32 and FreeRTOS are deferred](https://github.com/Chirag-R-Karanth/Drone/issues/1). The instructions below cover the commercial frame and original harness.

Start with the Uno you already own. Your first milestone is seeing the correct tilt on a computer with only four sensor wires. Add the radio next. Leave the battery and motors for later.

**Experimental build. Keep propellers off throughout this guide.** The firmware has been compiled and parts of the math simulated. No physical drone has been tested. A control error can cause an instant flip. The gains, motor response, receiver failsafe and loop timing need physical validation before flight.

[Open the sketch](Quad/Quad.ino) · [Read the math](Quad/Control.h) · [Testing and limitations](tests/README.md)

![Top view showing motor numbers, rotation and sensor axes](docs/frame.svg)

## 1. Gather the parts

This is a proposed 450 mm X quad. Buy the propulsion parts as a matched set with published 3S thrust and current data. The sizes below are starting points. Check connector types, mount spacing and ratings before ordering.

| Quantity | Part | What to check |
|---|---|---|
| 1 | Your [Uno R3](https://docs.arduino.cc/hardware/uno-rev3/) and USB A to B data cable | ATmega328P, 16 MHz |
| 1 | [Adafruit MPU-6050 breakout](https://learn.adafruit.com/mpu6050-6-dof-accelerometer-and-gyro/pinouts) | VIN and level-shifted I2C. A bare chip or different board needs its own voltage check |
| 1 each | FlySky FS-i6 transmitter with batteries and [FS-iA6B receiver](https://www.flysky-cn.com/ia6b-canshu) | i-BUS **SERVO** output and programmable channel 5 |
| 1 | F450-style frame with integrated power distribution board (PDB) | Four arms, landing legs, insulated electronics deck, clearance for Uno |
| 4 | Matching 2212 class brushless motors around 920 KV | Rated for your exact prop and battery |
| 4 | 30 A multicopter electronic speed controllers (ESCs) | Must accept **200 Hz ordinary PWM**, 1000–2000 microseconds, 5 V signal, stop on signal loss. Avoid DShot-only models |
| 2 pairs | Matched 10 x 4.5 inch props, CW and CCW, correct hubs and locknuts | Store separately until supervised validation |
| 1 | 3S 2200 mAh LiPo with XT60, e.g. 50C | Confirm continuous current rating against combined load |
| 1 each | 3S balance charger, cell alarm, battery strap and grippy pad | Match battery plug and balance connector |
| 1 | Regulated 5 V switching UBEC with USB-A output, 2 A or more | Must accept fully charged 3S input. Use USB cable to Uno |
| As needed | XT60 PDB input lead, matching motor connectors, servo leads, headers, soldered power splitters, heat shrink, standoffs, cable ties | Size PDB, battery connector and power wires for total current |

Also get a multimeter, current-limiting smoke stopper, soldering iron and stand, eye protection, fume extraction, cutters, hex drivers and a logic analyzer or oscilloscope for pulse checks. Get hands-on help for your first high-current solder joints.

**Before buying**, add up the finished weight including the battery. Aim for combined rated static thrust around twice that weight or more. For example, four motors producing 600 g each give 2400 g total for a roughly 1200 g build. If each draws 15 A, the battery and main power path must handle over 60 A with margin. Those are example numbers. Use your motor maker's table.

## 2. Connect just the sensor

![Four sensor wires above three radio wires](docs/logic.svg)

1. Unplug USB. Put the Uno on a dry, nonconductive surface. Solder headers onto the sensor if needed.
2. Read the labels on both boards. Each drawing shows connections schematically. Pin order on real boards varies.
3. Connect the **top four lines** only. Uno 5V goes to sensor VIN, GND to GND, A4 to SDA and A5 to SCL. Leave AD0 at its default low setting for address 0x68. Leave INT disconnected.
4. Put the sensor flat, component side up, with its printed +X arrow pointing toward the future nose and +Y pointing left. Check that +Z points up. Mark the nose with tape.
5. Keep the sensor still on a level surface during every reset. It collects 600 samples over about three seconds.

## 3. Upload and watch it tilt

1. Install [Arduino IDE](https://www.arduino.cc/en/software/). Download this branch using **Code → Download ZIP** and extract it. Open **Quad/Quad.ino** with Control.h beside it.
2. Leave **#define MODE 0** unchanged. This holds D2–D5 low. No extra Arduino libraries are required.
3. Connect USB. Select **Tools → Board → Arduino AVR Boards → Arduino Uno** and the port that appeared. Click Upload.
4. Open Serial Monitor at **115200 baud**. Opening it can restart the Uno. Wait five seconds. Expect a line like the one below.

~~~text
0.3 -0.2 0.1 NO_RX | 1000 1000 1000 1000
~~~

5. Read the first three numbers as roll in degrees, pitch in degrees and yaw speed in degrees per second. Drop the right edge and hold still. Roll should stay positive. Lift the nose and pitch should stay positive. Turn clockwise as seen from above and yaw speed should be positive during the turn.
6. Return to level. Both angles should settle near zero. Stop if any sign is wrong. Check orientation and the printed axes. A fast blinking L LED means a latched fault. Check 5V, ground, A4/A5, sensor identity and level placement, then reset. NO_RX is expected here.

## 4. Add the radio while still on USB

1. With power off, split Uno 5V and GND to feed both the receiver and sensor. Connect receiver + and − using the markings. Use a soldered splitter for the finished build.
2. Bind the receiver following the radio manual. Typically insert the bind plug in B/VCC while unpowered, supply power through a channel's + and − pins, then turn on the transmitter holding BIND. After binding, power down and remove the plug.
3. Choose an airplane model without mixing. Assign a two-position switch to CH5. Set receiver failsafe to throttle low, yaw centered and CH5 low. Leave trims centered.
4. Connect **i-BUS SERVO signal → D0/RX**. Avoid the telemetry sensor port. Disconnect this signal for uploads because USB shares RX. Never send Serial Monitor text with the receiver attached.
5. Power up with throttle down and switch off. In MODE 0, NO_RX should become five numbers. Move one control at a time. Reverse channels on the transmitter if necessary.

| Column after yaw speed | Low near 1000 | High near 2000 |
|---|---|---|
| CH1 roll | Left | Right |
| CH2 pitch | Stick forward | Stick back |
| CH3 throttle | Down | Up |
| CH4 yaw | Left | Right |
| CH5 arm | Off | On |

6. Center CH1, 2 and 4 near 1500. With the board level, set throttle below 1050 and CH5 below 1300, move yaw fully left (below 1100), center yaw and flip CH5 above 1700 within two seconds. The L LED should light. The four numbers after the bar simulate M1–M4 in order.
7. Raise simulated throttle to 1400. Lower the right side. M2 and M3 should rise relative to M1 and M4. Lift the nose. M3 and M4 should rise relative to M1 and M2. Return level and disarm. All four should read 1000.
8. Repeat while simulated armed and switch the transmitter off. Verify the LED goes out, all outputs return to 1000 and restoring the link with the switch high does not restart motors. **Stop if the receiver holds the last commands or rearms.** Valid repeated frames can defeat a software timeout. Restore throttle low and switch off.

## 5. Assemble the frame

1. Lay out the arms like the first picture. Mark the two front arms with bright tape. Label each arm, ESC and motor cable M1 through M4.
2. Bolt a motor to each arm. Check screw length against the motor instructions. Screws must clear the copper windings. Turn each bell by hand to check clearance.
3. Secure one ESC along each arm with airflow around it. Connect its three motor wires to that arm's motor in any order for now. Insulate each joint separately.
4. Dry-fit the plates. Leave the distribution pads accessible. Mount the Uno on insulating standoffs with space for its USB plug. Mount the sensor flat near the center, aligned as in step 2, on a firm vibration-damping pad.
5. Keep sensor leads short and away from power wiring. Place the receiver antennas as its manual shows, clear of moving parts. Strap the battery underneath near the center **without connecting it**. Shift it until the frame balances front to back and side to side, then remove it.

## 6. Wire power with the battery removed

![Battery to PDB, four parallel ESCs, and separate regulated USB supply](docs/power.svg)

1. Identify the positive and negative pads on the PDB. Solder the matching XT60 input pigtail to them. Verify actual connector polarity with a meter. Keep the battery away from the iron.
2. Solder each ESC's thick positive wire to a positive pad and thick negative to a negative pad. All four are in parallel.
3. Connect the UBEC **input** across the same PDB positive and negative rails. Its regulated USB **output** will power the Uno. Never connect battery voltage to the Uno 5V pin, USB, IMU or receiver.
4. Check for loose strands and solder bridges. Insulate exposed conductors. With everything unpowered, check for a persistent short across the input. Capacitors may briefly make the meter beep. Resolve any sustained short before continuing.
5. Leave the Uno unplugged. With props removed, power through the smoke stopper. Disconnect immediately if it trips, anything heats up or smells unusual. Check UBEC output with a USB meter for a steady 5 V, then unplug the battery.

## 7. Connect the thin motor control wires

![Individual Uno signals and common ground for the four ESCs](docs/esc.svg)

1. Connect D2 to M1 signal, D3 to M2, D4 to M3 and D5 to M4. These are usually white, yellow or orange. Check the ESC labels.
2. Join all four thin signal grounds to Uno GND. If the ESC leads supply 5 V on a red wire, remove each red contact from its plug and individually insulate it. Use only the separate UBEC for logic power.
3. Secure wires away from the motor bells. Close the frame plates and ensure no wires are pinched. Use the computer USB cable for programming or UBEC USB for battery operation, one source at a time.

## 8. Check one motor at a time, still without props

1. Secure the frame on a clear bench. Wear eye protection. Confirm all four propellers are physically removed. Use ESCs with known endpoints, following their manual. This sketch provides no ESC calibration routine.
2. Battery disconnected, unplug D0 signal. Change the sketch to **#define MODE 1**, upload over computer USB, then disconnect USB. Reconnect D0 and attach the UBEC USB cable to the Uno.
3. Turn the radio on first, arm off, throttle down. Connect the battery. Wait for calibration and normal ESC startup tones. Do not run a motor through a low-current smoke stopper.
4. Repeat the left-yaw, center, arm gesture from step 4, then gently cross 1050 throttle. Only M1 should spin, limited to 1150. Lower throttle, disarm and disconnect the battery. If it fails to start, check the ESC manual and PWM waveform. Avoid increasing limits blindly.
5. Check rotation from above using slow-motion video of a mark on the bell. With power disconnected, swap any two of the three motor phase wires to reverse rotation. Never swap the battery wires.
6. Repeat with MODE 2, 3 and 4. Verify M1 and M3 clockwise, M2 and M4 counterclockwise. Any unexpected motor movement means stop and recheck the harness.

## 9. Check the full controller

**MODE 5 spins all four motors at idle immediately upon arming.** Keep props off. Repeat the upload procedure and check disarm, signal loss, restart behavior and motor order. With a logic analyzer check D2–D5 against ground for a roughly 5 ms period, 1000 microseconds disarmed, 1080 armed idle and at most 1900 during control. Check jitter and missed pulses under radio load. Confirm your ESCs stop on lost pulses, including a controller fault.

After these tests return to MODE 0. Before fitting props, have an experienced builder verify the assembly, validate the gains on a guarded test rig and review battery monitoring and radio loss behavior. The matching prop for each arm must produce downward airflow in the marked rotation direction. Follow the hub manufacturer's fastening instructions. No free-flight procedure has been validated.

**Battery care** — Use a compatible LiPo balance charger set to the pack's specified cell count and charge rate. Charge attended on a nonflammable surface away from combustible material. Stop using damaged or swollen packs. Follow the [charger and battery safety instructions](https://www.horizonhobby.com/on/demandware.static/Sites-horizon-us-Site/Sites-horizon-master/default/Manuals/VNR0656-Manual.pdf). Disconnect the flight battery before turning off the transmitter or touching wiring.
