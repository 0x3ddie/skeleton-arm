# Assembly

Tools: 2.5 mm hex key (100 mm or longer), PH0 screwdriver, knife, scissors, eye protection.

The servos are numbered 1 base, 2 and 7 shoulder, 3 elbow, 4 wrist, 5 roll, 6 gripper.

## 1. Clean the printed parts

- No part has supports. Remove loose plastic with a knife.
- Put the bearing and one servo into their places by hand. If a place is too tight, scrape it. Do not use force.
- Put each gripper link on its pin. It must turn freely. If it does not, scrape the hole.
- The M3 and M2 screws cut their own thread in the plastic. Stop when the head touches the part.

## 2. Install the software

- On your computer, install Python 3.12 and LeRobot 0.7.1:
```
pip install 'lerobot[feetech]==0.7.1'
```
- Set both jumpers on the servo board to B (USB).
- Connect the USB cable and the 12 V plug to the board. Then run:
```
lerobot-find-port
```

## 3. Add the second shoulder servo to the software

Apply [dual_shoulder.patch](../Software/dual_shoulder.patch) as the [README](../README.md#software) shows. It adds servo 7 and gives it the same goal position as servo 2.

## 4. Give each servo its number

- Connect only one servo to the board at a time.
```
lerobot-setup-motors --robot.type=so101_follower --robot.port=PORT
```
- Do the steps on the screen. The numbers are 6 gripper, 5 roll, 4 wrist, 3 elbow, 7 second shoulder, 2 shoulder, 1 base.
- Write the number on each servo. Then disconnect the power.

## 5. Put the horns on the servos

- Push the toothed horn onto the output shaft of each servo. Fasten it with the center screw from the servo bag.
- Put the rear horn on servos 2, 3 and 4. Servo 7 does not need it.
- Make sure that each horn turns freely by hand.

## 6. Fasten the servo board

- Put the USB socket and the 12 V socket to the right side of the arm.
- Use four M2 x 6 screws. Turn them lightly.

## 7. Hang the base servo in the stand

- Use servo 1, with its toothed horn up.
- Push it into the stand from below.
- Use two M2 x 6 screws from above.

## 8. Press in the large bearing

- Press only on the outer ring, until it is level.
- Put three M3 washers on the edge of the bearing. Fasten them with three M3 x 10 screws.

## 9. Fasten the turret

- Push the turret into the bearing. Turn it until its four holes align with the horn.
- Use four M3 x 6 screws and the long hex key.

## 10. Fasten the stand to the frame

- First connect a 150 mm cable and a 300 mm cable to servo 1.
- Put the stand on the frame, with the servo to the rear. Hold both and turn them over.
- Use four M3 x 10 screws.

## 11. Connect servo 1 to the board

- Turn the frame upright.
- Put the 150 mm cable from servo 1 into one of the two servo sockets on the board.
- Pull the 300 mm cable out behind the stand.

## 12. Fasten the power supply

- Do not connect the supply to the wall. Do not open its case.
- Put the AC socket to the left and the 12 V lead to the right.
- Use two cable ties around the supply and the frame.

## 13. Fasten the shoulder plates

- The two plates are different. The plate with a slot that is open at the end goes on the left side.
- Use two M3 x 10 screws in the right plate.
- The left plate gets its long screws later. The servo holds it in the next step.

## 14. Slide in the shoulder servo

- Use servo 2, with its toothed horn to the right.
- Pull the 300 mm cable from servo 1 up through the window of the turret. Keep a loop behind the turret, because the turret turns.
- Connect it to servo 2. Connect a 150 mm cable for servo 7 and pull it out to the left.
- Slide the servo in from the top. Use two M2 x 6 screws on each side.

## 15. Fasten the lower band post

- Use a 19.3 mm post and the M3 x 30 screw.

## 16. Build the upper arm frame

- Use the two long arm plates and two cross bars.
- The plate with a slot that is open at the end goes on the left side.
- Use three M3 x 10 screws on the right. Keep the front hole of the first bar empty.
- Use two M3 x 10 screws on the left, in the second bar only. Keep the two holes of the first bar empty.

## 17. Fasten the elbow band post

- Use a 17.3 mm post and the M3 x 30 screw. Put it in the empty hole.

## 18. Slide in the elbow servo

- Use servo 3, with its toothed horn to the right.
- First connect two 300 mm cables to it, one for servo 4 and one for servo 7.
- Slide the servo in from the open end of the arm. Use two M2 x 6 screws on each side.

## 19. Fasten the upper arm

- Slide the arm down over the two horns of servo 2. Turn the horns by hand to align the holes.
- Right side: put the shoulder lever on the arm. Its four holes are in line with its arm. Its long end points away from the elbow. Use four M3 x 12 screws.
- Left side: use four M3 x 8 screws. A longer screw can press on the servo case.

## 20. Fasten the post on the lever

- Use the 12.7 mm post and an M3 x 16 screw.

## 21. Build the second shoulder unit

- Use servo 7, with its toothed horn to the right.
- Put the tall plate with the long foot on its left side. Put the third shoulder plate on its right side.
- Use two M2 x 6 screws on each side.
- Then put the orange coupler on the horn, with its deep round side away from the servo. Use four M3 x 6 screws.

## 22. Fasten the second shoulder unit

- Put the orange spacer against the left shoulder plate.
- Push the unit against it from the left. Turn the horn by hand until the coupler aligns with the arm.
- Put two M3 x 30 screws through the two deep holes of the foot. Use the long hex key.
- Then use two M3 x 16 screws in the coupler.
- To replace servo 7, remove these four screws.

## 23. Connect servos 2, 7 and 3

- Put the 150 mm cable from servo 2 into servo 7.
- Put a 300 mm cable from servo 7 into servo 3. Pull it along the outside of the left arm plate and hold it with a cable tie.
- Keep a loop at the shoulder, so that the cable does not become tight.
- Move the arm by hand from front to rear to make sure.

## 24. Build the forearm frame

- Use the two short arm plates and two cross bars.
- The plate with a slot that is open at the end goes on the left side.
- Use four M3 x 10 screws on each side.

## 25. Slide in the wrist servo

- Use servo 4, with its toothed horn to the right.
- Slide the servo in from the open end of the forearm. Use two M2 x 6 screws on each side.

## 26. Fasten the forearm

- Slide the forearm over the two horns of servo 3. Turn the horns by hand to align the holes.
- Right side: put the elbow lever on the forearm. Its four holes are diagonal. It points up and to the rear when the forearm is level. Use four M3 x 12 screws.
- Left side: use four M3 x 8 screws.
- These eight screws and the two center screws of the horns carry the full load of the elbow. Tighten them again after the first day.

## 27. Fasten the post on the second lever

- Use the 12.7 mm post and an M3 x 16 screw.

## 28. Connect servo 3 to servo 4

- Pull the 300 mm cable through the two cross bars of the forearm.
- Keep a small loop at the elbow.
- Fold the forearm fully by hand. It must not touch the plugs on servo 3.

## 29. Fasten the roll servo

- Use servo 5. First connect a 150 mm cable for servo 4 and a 300 mm cable for servo 6 to it.
- Put the servo in the orange front frame, with its horn through the hole.
- Use four M2 x 6 screws from the front.

## 30. Fasten the hand plates

- The two plates are the same. Their long corner points up.
- Use two M3 x 10 screws in each plate.

## 31. Fasten the gripper servo

- Use servo 6. Put its horn through the large hole of the gripper base.
- Use four M2 x 6 screws from the other side.

## 32. Fasten the gripper to the hand

- Do this before you put the links on, because they cover the screws.
- Align the wall of the gripper base with the horn of servo 5.
- Use four M3 x 6 screws.

## 33. Connect servo 5 to servo 6

- Keep a loop beside the roll joint, because this joint turns 150 degrees each way.
- Turn the gripper by hand in the two directions. The cable must not become tight.

## 34. Fit the four gripper links

- Put the link with four screw holes on the horn of servo 6. Use four M3 x 6 screws.
- Put the second gear link on its pin. Engage the teeth so that both links open equally.
- Put the two plain links on the outer pins.

## 35. Fasten the gripper cover

- Use three M3 x 10 screws, one in each pin.
- Make sure that all links move freely. If they do not, loosen the screws a small amount.

## 36. Put the pads on the fingers

- Cut two pieces of 24 mm x 30 mm from the rubber strip.
- Remove the paper and press one on the flat inner face of each finger.

## 37. Fit the two fingers

- Put the two pins of each finger into the holes of its two links.
- Put an orange cap on each pin. A normal M3 washer is too small. Use four M3 x 10 screws.
- The fingers must stay parallel when they open. The jaws open to 90 mm, for a can or a glass.

## 38. Fasten the hand to the wrist

- Slide the hand over the two horns of servo 4. Turn the horns by hand to align the holes.
- Use four M3 x 6 screws on each side.

## 39. Connect servo 4 to servo 5

- Use the 150 mm cable.
- Then move each joint slowly by hand through its full travel. No cable must be tight or between two parts.
- Hold the cables to the cross bars with cable ties.

## 40. Build the two desk clamps

- Put an M8 nut in the pocket of each clamp.
- Push the knob onto the head of the M8 bolt. If the knob is loose, use a drop of glue. Turn the bolt up through the nut.
- Push the round foot onto the end of the bolt.

## 41. Fasten the clamps to the base

- Slide the clamps into the two openings at the rear.
- Use two M3 x 10 screws from above in each clamp.

## 42. Clamp the arm to the desk

- Do this before you put on the bands or connect the power. The arm can tip if it is loose.
- Use a strong desk, up to 40 mm thick. Put the rear of the base at the edge of the desk.
- Tighten the two knobs by hand only. Pull the arm to make sure that the base does not move.
- PLA+ becomes loose under a constant load. Tighten the knobs again after one day, and then before each session. If you do not use the arm for weeks, loosen them.

## 43. Put the shoulder bands on

- Wear eye protection, because a band can break.
- Hold the upper arm vertical. Put 5 size 32 bands on the two posts at the shoulder. Loop each band twice.
- Hold the arm when you move it. The bands pull it to the vertical position.

## 44. Put the elbow bands on

- Put 3 size 32 bands on the two posts at the elbow. Loop each band twice.
- Hold the forearm while you do this.

## 45. Adjust the number of bands

- Keep the power off. Hold the arm during this step.
- Shoulder: hold the full arm straight out, with an empty gripper. The arm must almost stay in position. Use four to six bands.
- Elbow: hold the upper arm level and the forearm straight out, with approximately 100 g in the gripper. The forearm must almost stay in position. If it falls, add one band. If it goes up, remove one. Do not use more than three.
- With an empty gripper, the forearm can go up. This is correct.
- Examine the bands each month. Replace them if you see a crack.

## 46. Connect the power and USB

- Put the 12 V plug and the USB cable into the board from the right side.
- Move the arm to a low position. Then connect the AC cord to the supply, and then to the wall.
- If something smells hot or buzzes, disconnect the cord from the wall immediately.

## 47. Limit the torque and heat

- Do this before the first movement.
- Set Max_Torque_Limit to 500 (50 %) on servos 1 to 5 and 7, with the torque off. In LeRobot, use bus.write. The strength of the printed parts depends on this limit.
- Set Max_Torque_Limit to 300 (30 %) on servo 6. The gripper pushes with its full torque while it holds an object, and more than 33 % is too much for continuous use.
- Each time you start, set Goal_Velocity to 650 on servo 1. The base then turns at about 57 degrees each second. If the hand hits an object at a higher speed, the force can be more than in the stress test.
- For an empty can or a thin glass, set the gripper to 200 (20 %) first.
- Set Max_Temperature_Limit to 55 on all seven servos. PLA+ becomes soft at about 53 °C. In your software, also read Present_Temperature, and stop the arm when a servo is at 50 °C.
- The supply gives 5 A. One blocked servo can take 2.7 A, so do not block several joints.

## 48. Calibrate the arm

- Hold the arm. Put each joint at the middle of its travel. Then run:
```
lerobot-calibrate --robot.type=so101_follower --robot.port=PORT --robot.id=arm1
```
- Do not fold the shoulder, the elbow and the wrist fully forward together. The hand hits the base. Set a limit for this pose in your software.
- The calibration does not limit the roll joint. Keep it between -150 and 150 degrees, or the cable can break.

## 49. Test with no load

- Keep hands, hair and faces away from the arm.
- Move one joint at a time, slowly. The two shoulder servos must move together. If one becomes hot or makes a loud noise, stop and calibrate again.
- Then lift 50 g, 100 g, 250 g and 400 g.
- The arm falls when the power stops. Hold it before you switch it off.

## 50. Hang the camera

- Hang the Logitech C270 above the work area, about 900 mm over the desk.
- Put it about 200 mm in front of the center of the arm's base. Point it straight down, with the long side of the picture from left to right.
- It then sees about 810 mm x 450 mm of the desk.
- The highest point of the arm is 540 mm over the desk, so the arm does not reach the camera.
- Mark the position, so that you can use it again.

## 51. Know the load limits

- Long hold: up to 400 g in front of the arm. With the hand high and near the base, up to 380 g.
- Short movement: up to 600 g, for a few seconds.
- If the bands are old or weak, hold 350 g or less.
- A full 355 ml can is about 380 g. An empty drinking glass is often 250 to 400 g. A full glass can be too heavy.
- These are calculated values for new bands. Do not hold a load for long with the forearm tilted back past vertical.
- If a servo becomes too hot to touch, stop and let it cool. A warm PLA+ part can bend slowly and stay bent.
- Do not leave the arm in a hot car or in direct sun.
- The arm falls when the power stops. Support it before you turn the power off.
- Keep liquids away from the board and the supply.
- With a level hand, put a tall can or glass 300 mm to 345 mm from the center of the base. Tilt the hand down for a nearer object.
- Aim the open jaws at the middle of the object. In the simulation, a can 12 mm off center and a glass 5 mm off center still went between the jaws.
