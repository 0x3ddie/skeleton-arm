# skarm (skeleton arm)

<p align="center">
  <img src="media/arm.png" width="49%" alt="Skeleton Arm">
  <img src="media/reach.png" width="49%" alt="Skeleton Arm reaching forward">
</p>

Skeleton Arm is my open-source desktop robot arm with 5 degrees of freedom and a parallel gripper. It has a flat, 3D-printed frame that is quick to print and easy to repair. It uses seven STS3215 bus servos and runs with [LeRobot](https://github.com/huggingface/lerobot).

First arm has been built with PLA+ on a Neptune 3 Pro Elegoo printer. 

Second arm will use PETG filament. Issues from Arm 1 come from weak servos, so an upgrade is needed + will modify arm specs when I find something suitable. 


## Specifications

| | |
|---|---|
| Degrees of freedom | 5 + gripper |
| Reach | 405 mm from the base center |
| Payload (calculated) | 400 g |
| Gripper opening | 90 mm |
| Servos | 7x Feetech STS3215-C018, 12 V, two at the shoulder |
| Supply | 12 V, 5 A |
| Printed mass | 525 g, 44 parts, no supports |
| Print bed | 220 x 220 mm |

Rubber bands balance the shoulder and the elbow, so the servos do not hold the full weight of the arm.

## Sourcing parts

Prices are in USD, from December 2026, before shipping and tax.

| Part | Qty | Cost | Buy |
|---|---|---|---|
| STS3215-C018 servo, 12 V, 1:345, with two metal horns | 7 | $112 | [Alibaba](https://www.alibaba.com/product-detail/6pcs-12V-30KG-1-345-STS3215_1601991898672.html), [Waveshare](https://www.waveshare.com/st3215-servo.htm?sku=22414) |
| Waveshare Bus Servo Adapter (A) | 1 | $4 | [Alibaba](https://www.alibaba.com/product-detail/Waveshare-Bus-Servo-Adapter-Driver-Board_1602031425556.html), [Waveshare](https://www.waveshare.com/bus-servo-adapter-a.htm) |
| 5264 3-pin servo cable, 300 mm, pack of 6 | 1 | $2 | [Alibaba](https://www.alibaba.com/product-detail/5264-3PIN-Servo-Cable-6PCS-Options_1602005097814.html) |
| MEAN WELL GST60A12-P1J, 12 V 5 A | 1 | $19 | [Bravo Electro](https://bravoelectro.com/gst60a12-p1j.html) |
| AC cord, C13 | 1 | $8 | Any PC cord |
| USB-C data cable | 1 | | |
| 6808-2RS bearing, 40 x 52 x 7 mm | 1 | $1 | [Alibaba](https://www.alibaba.com/product-detail/61808-61808-2RS1-61808ZZ-6808-6808_1601920935871.html) |
| M3 socket head screws: 24x 6 mm, 8x 8 mm, 37x 10 mm, 8x 12 mm, 4x 16 mm, 4x 30 mm | | $4 | [Alibaba](https://www.alibaba.com/product-detail/50pcs-bag-Black-Oxide-12-9_1601421718532.html) |
| M2 x 6 mm pan head screws for plastic | 30 | | |
| M3 washers | 3 | | |
| M8 x 50 mm hex bolts (full thread) and nuts | 2 | | |
| Rubber bands, size 32 | 8 | | |
| Adhesive rubber strip, 25 x 2 mm | 60 mm | | |
| Cable ties, 250 mm | 10 | | |
| PLA+ or PETG filament | 525 g | | |

Buy the 12 V servo and not the 7.4 V version. A 12 V supply can damage the 7.4 V servo.

## Printing the parts

Use the plates in [3MF](3MF), which have the walls and infill for each part, or the separate files in [STL](STL). Print plates `0` and `0b` first, and check that a servo fits between the two shoulder plates before you print the others. Settings and the fit check are in [docs/printing.md](docs/printing.md).

## Assembly

Follow [docs/assembly.md](docs/assembly.md). You need a 2.5 mm hex key, a PH0 screwdriver and a knife.

## Software

Install LeRobot 0.7.1, and apply the patch for the second shoulder servo:

```bash
pip install 'lerobot[feetech]==0.7.1'
cd "$(python -c 'import lerobot, os; print(os.path.dirname(os.path.dirname(lerobot.__file__)))')"
patch -p1 < /path/to/skeleton-arm/Software/dual_shoulder.patch
```

Then use the arm as an `so101_follower`:

```bash
lerobot-setup-motors --robot.type=so101_follower --robot.port=PORT
lerobot-calibrate --robot.type=so101_follower --robot.port=PORT --robot.id=arm1
```

The patch has been tested only with simulated servos. Before the first movement, set the torque and temperature limits in [docs/assembly.md](docs/assembly.md).

## Simulation

[Simulation](Simulation) has a MuJoCo model of the arm with the rubber bands, the gripper linkage and an overhead camera. The actuators use the LeRobot joint names.

```bash
pip install mujoco
python -m mujoco.viewer --mjcf=Simulation/scene.xml
```

<p align="center">
  <img src="media/pick_can.gif" width="60%" alt="The simulated arm moves a can">
</p>

It also has Gymnasium environments for a reach and a pick task, a PufferLib training script and two trained policies. In simulation, both policies passed all of 500 test episodes. The [benchmark and training videos](Simulation/README.md#reinforcement-learning) show all runs.

<p align="center">
  <img src="media/training_pick.gif" width="80%" alt="The pick policy at three points in training">
</p>

## CAD

[STEP/skeleton_arm.step](STEP/skeleton_arm.step) has the full assembly. The parametric source is in [CAD](CAD) as Partdown text files. [docs/stress_tests.md](docs/stress_tests.md) lists the load cases and results.

## Loads

[docs/loads.md](docs/loads.md) shows the load on each servo and printed part during a motion, and has charts of the payload, torque, supply current and stress.

<p align="center">
  <img src="media/loads.gif" width="100%" alt="Load on each servo and printed part while the arm picks up a can">
</p>

## Safety

Clamp the base to the desk before you connect power. The arm drops when it loses power, so hold it before you switch it off. Keep hands, hair and faces away from it when it moves. Have someone with mechanical or electrical experience check the design before you use it.

## License

[Apache 2.0](LICENSE)
