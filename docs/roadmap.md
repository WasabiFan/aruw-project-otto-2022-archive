# Implementation roadmap (2021-2022 archive)

```{warning}
This page is archived from the 2021-2022 season. It represents plans for that season only and as of
Summer 2022 most if not all of the below has been completed.
```

The overall system is documented in the [2022 Auto-aim system end-to-end spec](https://docs.google.com/document/d/1jRb1YU15V5PbGqzYq_I7KQOBejH-WdekICkbGLt-rdM/edit).
Review a summary of this design on the [](system_architecture) page.

Those documents will be kept up-to-date as design changes are made.

To prioritize implementation, we will be building the system in two stages: a "Minimum Viable Product" (MVP) and "Version 1" (V1).

## The Minimum Viable Product

The MVP includes:
- Odometry messages which contain only a timestamp and turret pitch/yaw; chassis position is omitted
- Plate detection without robot detection
- Plate-only tracking, which acts as our existing plate tracking algorithm would
- An arbitrary or simplified scoring and selection metric, likely selecting closest point
- Either direct aim-at-target logic, or the true ballistics; whichever is feasible

The goal of this milestone is to validate core functionality and produce a system that we know can fit the operational needs.

## Version 1.0

Version 1.0 of Project Otto is intended to support all functionality outlined in the end-to-end spec. This includes robot tracking, correct odometry, and ballistics. It also must support a video dumper to save recorded match footage and well-placed logging.

## Unscheduled features

Some desired behaviors are not currently specified or planned, but may be required in simple form as early as MVP. These include:
- Debug visualizations and output, for live introspection of the system
- Beyblade detection and adaptive aiming
- Continuous monitoring for filter covariances, velocities, queue sizes, and other system state
- Trajectory planning for the turret controller
- Adaptive bullet velocity handling
- More precise time synchronization between Jetson and MCB

## Experiments

The following are experiments we will likely need to run to ensure that our design meets efficiency and correctness requirements.
- Precise time synchronization between Jetson and MCB
- Hardware profiling to identify the correctness of Jetson timestamps and any associated latency
- Maximum baud rate of the serial line between the Jetson and MCB
- Overall latency of the serial/UART communications stack
