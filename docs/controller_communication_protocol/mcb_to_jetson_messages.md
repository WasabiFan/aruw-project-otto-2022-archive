# MCB to Jetson Messages

## Odometry Message (message ID 1)

Odometry messages will contain information on the chassis position, the turret pitch, and the turret yaw, at a certain point in time as specified by the timestamp.

- Chassis position:
  Will be stored as a `Position` class with a x, y, and z coordinate.
- Turret Pitch:
  Will be stored as a `float` representing the angle from the plane parallel to the ground.
- Turret Yaw:
  Will be stored as a `float` between 0 and 360 representing the clockwise rotation angle from a pre-established origin.
- Time:
  Will be stored as a `MCB Timestamp` representing the time in microseconds at which this odometry information was recorded.

### Encoding

Odometry messages can be stored in byte format where offset is from the left and the data is stored in little endian format.

| Offset | Data                       | Size    | Datatype |
| ------ | -------------------------- | ------- | -------- |
| 0      | Position (x)               | 4 bytes | float    |
| 4      | Position (y)               | 4 bytes | float    |
| 8      | Position (z)               | 4 bytes | float    |
| 12     | Turret Pitch               | 4 bytes | float    |
| 16     | Turret Yaw                 | 4 bytes | float    |
| 20     | Timestamp (time_microsecs) | 4 bytes | int      |
