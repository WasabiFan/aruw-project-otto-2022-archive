# MCB to Jetson Messages

## Odometry Message (message ID 1)

Odometry messages will contain information on the chassis position and pitch/yaw/roll and the pitch/yaw of each turret at a certain point in time as specified by the timestamp.

- Time:
  Will be stored as a `MCB Timestamp` representing the time in microseconds at which this odometry information was recorded.
- Chassis position:
  Will be stored as a `Position` class with a x, y, and z coordinate.
- Chassis pitch/yaw/roll:
  Stored as floats representing the orientation of the chassis (independently from the turrets) in radians.
- Number of turrets:
  Indicates the number of turret pitch/yaw pairs that are in the message.

There can be an arbitrary number of pitch/yaw pairs:
- Turret Pitch:
  Will be stored as a `float` representing the angle from the plane parallel to the ground.
- Turret Yaw:
  Will be stored as a `float` between 0 and 360 representing the counterclockwise rotation angle from a pre-established origin.

### Encoding

Odometry messages can be stored in byte format where offset is from the left and the data is stored in little endian format.

| Offset | Data                       | Size    | Datatype |
| ------ | -------------------------- | ------- | -------- |
| 0      | Timestamp (time_microsecs) | 4 bytes | int      |
| 4      | Position (x)               | 4 bytes | float    |
| 8      | Position (y)               | 4 bytes | float    |
| 12     | Position (z)               | 4 bytes | float    |
| 16     | Chassis Pitch              | 4 bytes | float    |
| 20     | Chassis Yaw                | 4 bytes | float    |
| 24     | Chassis Roll               | 4 bytes | float    |
| 28     | Number of turrets          | 1 bytes | int      |
| 29     | Turret 1 Time              | 4 bytes | int      |
| 33     | Turret 1 Pitch             | 4 bytes | float    |
| 37     | Turret 1 Yaw               | 4 bytes | float    |
| 41     | Turret 2 Time              | 4 bytes | int      |
| 45     | Turret 2 Pitch             | 4 bytes | float    |
| 49     | Turret 2 Yaw               | 4 bytes | float    |
| ...    | (continued turret pitch/yaw pairs) | | float    |


## Referee realtime data message (message ID 3)

Sent at 1Hz from MCB to Jetson.

### Encoding

| Offset | Data                                      | Size    | Datatype                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Notes                                                                                                                                                                                                                                                               |
| ------ | ----------------------------------------- | ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0      | Competition Type and Stage                | 1 byte  | Two 4-bit integers:<br>0-3 bit: Competition type<br>- 1 = RoboMaster Competitions<br>- 2 = RoboMaster University Technical Challenge<br>- 3 = ICRA RoboMaster University AI Challenge<br>- 4 = RoboMaster University League 3V3 Confrontation<br>- 5 = RoboMaster University League Standard Confrontation<br><br>4-7 bit: Current stage<br>- 0 = Pre-competition stage<br>- 1 = Setup period<br>- 2 = Initialization stage<br>- 3 = 5-second countdown<br>- 4 = In combat<br>- 5 = calculating competition results |                                                                                                                                                                                                                                                                     |
| 1      | Remaining time in current round (seconds) | 2 bytes | int                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |                                                                                                                                                                                                                                                                     |
| 3      | Unix time of competition status update    | 8 bytes | int                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |                                                                                                                                                                                                                                                                     |
| 11     | Main controller power supply condition    | 1 byte  | 3 bits:<br>(0 = no 24V output, 1 = 24V output)<br>- 0 bit: output from gimbal port<br>- 1 bit: output from chassis port<br>- 2 bit: output from shooter port                                                                                                                                                                                                                                                                                                                                                        | Data is actually updated at 10Hz from the referee system, but we only transmit from MCB to Jetson at 1Hz.<br>Example of byte format: if data is True, False, True, byte content should be `00000101`. (padding on left, fill bits from least significant bit first) |

## Referee competition result message (message ID 4)

Sent when the competition ends.

### Encoding

| Offset | Data               | Size   | Datatype                                                                  |
| ------ | ------------------ | ------ | ------------------------------------------------------------------------- |
| 0      | Competition result | 1 byte | int <br>- 0 = Draw <br>- 1 = Red Team victory <br>- 2 = Blue Team victory |

## Referee warning message (message ID 5)

Sent when our team receives a warning from the referee system.

### Encoding

| Offset | Data          | Size   | Datatype                                                                                                                                 |
| ------ | ------------- | ------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| 0      | Warning level | 1 byte | int<br>- 1 = Yellow Card<br>- 2 = Red Card<br>- 3 = Forfeiture                                                                           |
| 1      | Foul robot ID | 1 byte | int<br>- When receiving a punitive forfeiture, robot ID = 0.<br>- When receiving Yellow Card or Red Card, robot ID is the foul robot ID. |

## Referee robot ID message (message ID 6)

MCB receives this data at 10Hz from referee, but MCB only sends a message to Jetson when there is a change detected in the value.

### Encoding

| Offset | Data             | Size   | Datatype                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------ | ---------------- | ------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0      | Current robot ID | 1 byte | int<br>- 1 = Red Team hero robot<br>- 2 = Red Team engineer robot<br>- 3/4/5 = Red Team standard robot<br>- 6 = Red Team aerial robot<br>- 7 = Red Team sentry robot<br>- 8 = Red Team dart robot<br>- 9 = Red Team radar station<br>- 101 = Blue Team hero robot<br>- 102 = Blue Team engineer robot<br>- 103/104/105 = Blue Team standard robot<br>- 106 = Blue Team aerial robot<br>- 107 = Blue Team sentry robot<br>- 108 = Blue Team dart robot<br>- 109 = Blue Team radar station |

## Select New Target Message (message ID 7)

Select new target messages represents a request from the MCB for a new target selection to be done. This message will come with a request id.

- request_id: a unique ID, aside from eventual wrap-around, representing this selection command

### Encoding

4-byte unsigned integer.

## Reboot Message (message ID 8)

Sent when the robot needs to be shutdown.

## Shutdown Message (message ID 9)

Sent when the robot needs to reboot.
