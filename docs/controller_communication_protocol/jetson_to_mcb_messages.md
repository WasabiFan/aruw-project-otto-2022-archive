# Jetson to MCB Messages

## Auto aim target update (message ID 2)

Auto aim target update messages will contain information on whether a valid target exists and the target's position, velocity, and acceleration at a certain point in time as specified by the timestamp.

Position, Velocity, and Acceleration values are in reference to the odometry/world frame.

- Target Position:
  Will be stored as a `Position` object with a x, y, and z coordinate.
- Target Velocity:
  Will be stored as a `Vector` object with a x, y, and z coordinate.
- Target Acceleration:
  Will be stored as a `Vector` object with a x, y, and z coordinate.
- Valid Target Flag:
  Will be stored as a boolean: `True` if a valid target is detected, `False` otherwise
- Time:
  Will be stored as a `Timestamp` representing the MCB time in microseconds at which this target information was recorded.
- Fire Rate:
  Will be stored as a `FireRate` enumeration object with a value from 0 to 3 (inclusive).

### Encoding

Auto Aim Target Update messages are stored in byte format where offset is from the left and the data is stored in little endian format.

| Offset | Data                           | Size    | Datatype      |
| ------ | ------------------------------ | ------- | ------------- |
| 0      | Position (x)                   | 4 bytes | float         |
| 4      | Position (y)                   | 4 bytes | float         |
| 8      | Position (z)                   | 4 bytes | float         |
| 12     | Velocity (x)                   | 4 bytes | float         |
| 16     | Velocity (y)                   | 4 bytes | float         |
| 20     | Velocity (z)                   | 4 bytes | float         |
| 24     | Acceleration (x)               | 4 bytes | float         |
| 28     | Acceleration (y)               | 4 bytes | float         |
| 32     | Acceleration (z)               | 4 bytes | float         |
| 36     | Valid Target Flag (has_target) | 1 byte  | boolean       |
| 37     | Timestamp (time_microsecs)     | 4 bytes | int           |
| 38     | Fire Rate (value)              | 1 byte  | unsigned char |
