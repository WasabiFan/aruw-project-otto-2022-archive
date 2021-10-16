# Robot-level system overview

Our robots are run via cooperation of a handful of software systems, each running on separate but
interconnected hardware. In order to understand the vision component, we should first look at the
bigger pocture.

## Component interconnections

Each robot has two primary software-capable processors: the "Main Control Board" (MCB), an embedded
microcontroller responsible for interaction with most hardware, and the NVIDIA Jetson Xavier, a more
powerful GPU-capable computer which runs our vision system.

These two processors "talk" via a low-speed (by modern standards) two-wire connection running
directly from one to the other on our robot. Hardware peripheral devices are connected to one of
these two components or the other, but not both. If software running on one processor requires
access to a device connected to the other, it must cooperate with the other host to get the data it
needs or forward a command.

The architecture is as shown below. Green rectangles are processors running software, red arrows are
signals being directly exchanged, and yellow curved boxes are peripherals we use.

% Drawing source, in ARUW Google Drive: https://docs.google.com/drawings/d/1RNKgA1yaLwmK4iN_p2J9vh2gL-264GLBYXo303CmOa0/edit

:::{image} /assets/system_architecture/robot-system-interconnection-overview.png
  :height: 600px
:::

## Hardware devices

### Intel RealSense

Each turret we build is outfitted with an [Intel Realsense D435](https://www.intelrealsense.com/depth-camera-d435/).
They look like this:

:::{image} /assets/system_architecture/realsense_front.png
  :height: 300px
:::

:::{image} /assets/system_architecture/d435_camera_modules.jpg
  :height: 300px
:::

The RealSense uses a pair of infrared cameras to estimate object distance; this process is known as "stereo
differencing", and is the same method our eyes use to estimate distance. The RealSense also has a
normal color camera. The end result is two "images": one is an RGB image like from a webcam, and the
other is a matrix where each pixel is a depth measurement (estimated distance between the camera
and the object in that pixel).

This is the sensor we use to identify and monitor opposing robots and their plates.

### NVIDIA Jetson AGX Xavier DevKit

The Jetson (also referred to as "Xavier") is a moderately sized Linux-capable computer, with USB
ports and an internal Graphics Processing Unit (GPU). The GPU allows it to perform compute-intensive
operations on images which would be too slow on a normal CPU.

We can write code in typical desktop programming languages and run them on the Jetson. We can also
connect a display, keyboard and mouse like a normal workstation PC and interact with it locally.

The Jetson looks like this:

:::{image} /assets/system_architecture/xavier_devkit_perspective.jpg
  :height: 400px
:::

The exposed metal pins are similar to an Arduino or other microcontroller's: you can connect
hardware to them to communicate.

### "Main Control Board" (MCB)

The MCB, which is physically a [RoboMaster Development Board Type A](https://store.dji.com/product/rm-development-board-type-a), is a resource-constrained microcontroller based on an STM32F4
processor.

It runs bare-metal C++ code (i.e., no operating system). This controller runs its main loop at high
frequency with consistent latency, making it ideal for operating motors and reasoning about live
sensor data. However, it can't do any large computations without overloading its loop time budget.

### Motors

The turret and drive motors are, technically, distinct types of motors with unique controller
hardware. However, for software purposes, all that matters is:
- They can apply torque to rotate the output shaft
- They can measure how fast the shaft is rotating and how much it has rotated overall

## Sensors and key robot geometry

We build a handful of different robot designs. Out of those, three are of particular interest to our
vision system: the Standards, the Hero and the Sentry. All have turrets which must be aimed and
fired at opposing robots. Although they each have a different chassis and turret mechanism, our
perspective of them as vision engineers is very similar.

The key aspects are as shown below on a model Standard robot.

% Drawing source, in ARUW Google Drive: https://docs.google.com/drawings/d/1-LrBMpiqxeh_CJW4HBWhczkVj3akXsmdnCNFqxrHm4A/edit

:::{image} /assets/system_architecture/soldier_sensor_overview.png
  :height: 600px
:::

The labeled components are:

- The Intel RealSense camera on the front (circled in green)

  This camera faces forward and is mounted to the same rigid frame as the turret barrel.
- The turret barrel, where projectiles come out (green line and arrow)
- Rotational axes along which our turret rotates (red and yellow axes)

  Pitch is pictured in yellow and yaw is pictured in red.

  The MCB measures these two values using an Inertial Measurement Unit (IMU), which estimates the
  tilt of the sensor relative to the ground as well as its rotational heading. As such, we are _not_
  measuring the actual angles of these joints on the chassis. The measurements are "ideal" pitch and
  yaw as if the chassis were always flat on the ground, even if it's physically on a ramp.

  Note that our turret is often the most stable reference point during operation. The chassis moves
  independently and sometimes actively spins at high speed, while the turret stays steady.
- Wheels (blue rotating arrows)

  In addition to moving our robot, we use the motors to estimate how far we have travelled and where
  we're moving. This is called ["odometry"](https://en.wikipedia.org/wiki/Odometry). Knowing how the
  robot is moving enables us to improve our visual estimations of target motion from the camera.
- Target plates (purple dotted outlines)

  The plates are what we want to fire at and hit with projectiles.
