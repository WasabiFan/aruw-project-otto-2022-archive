# Auto aim system design

Make sure to read [](hardware_overview) for background on the system Project Otto is a part of.

Project Otto is the software which runs on our Jetsons. Its job is to perform automatic aim and
related vision tasks. This page gives an overview of what it does and how it works.

The full details of the algorithms and data structures involved are documented [here](https://docs.google.com/document/d/1jRb1YU15V5PbGqzYq_I7KQOBejH-WdekICkbGLt-rdM/edit)
(requires ARUW Drive access).

## The task

The RoboMaster competition relies on firing at, and hitting, lit-up plates like these:

:::{image} /assets/system_architecture/plates.jpg
  :height: 300px
:::

Humans are OK at aiming, but not very precise. Additionally, the Sentry robot does not have a human
operator, instead being operated purely by software. Our goal is to make an automated system which
can aim and fire by itself.

Such a system must:
- Identify targets in the area
- Compute their location (either angles, like "ten degrees to the left", or 3D distances)
- Select a target of interest
- Aim the turret such that projectiles fired will hit the target

ARUW has had such a system since 2019. However, we have learned a lot in the interim, rendering some
of its design ineffective in real use. This implementation also suffered from code quality and
maintenance challenges.

Project Otto is a new vision system designed and implemented from the ground up based on our
learnings from the old system. It borrows some of the design aspects from the old system while
replacing others.

The term "vision system" does not limit the task to purely computer vision; as shown in the list
above, much of what this system does comes _after_ the image processing step.

## System in action

The below video demonstrates our auto-aim system running on the practice field at 2019's
International Regional Competition in Shenzhen. This footage is what the auto-aim system perceived,
with true plate detections overlaid on top of the raw footage.

:::{youtube} c6SWMHwGQ1Q
:::

## Inputs

Make sure to review [](hardware_overview) to understand each of these devices.

Although the Project Otto repository is exclusively code running on the Jetson, the broader vision
system involves code running on the MCB as well. We will detail both.

The vision system takes inputs from the following sources:
- RealSense camera. Color and depth images. Used to perceive targets.
- Wheel encoders and chassis IMU. Fused into translational and rotational odometry to estimate our own
  motion. 
- Turret encoders and turret IMU. Translated into an estimate of our turret's orientation relative
  to the flat ground.

## Desired outputs

The goal is to aim at an opposing robot. Thus, the final output is an "aiming solution".

The overall auto-aim system generates a pair of angles, pitch and yaw, which describe the angle the
turret should be facing at that time. The angles are in "world frame" -- i.e., the "pitch" is
oriented relative to gravity and the "yaw" is oriented relative to an estimated compass heading.

## High-level overview

A neural network detects possible targets in the RealSense image. We compute the 3D position of
each, use the information we have from past frames to estimate how fast each is moving and select
the single target that we'd like to fire at.

The estimated position, velocity and acceleration of the selected target are then transmitted to the
MCB, which predicts ahead, accounts for gravity, and computes an aiming solution. These angles are
passed to the main controls code.

The data flow is as follows:

:::{mermaid} architecture_diagram.mmd
:::

## Process breakdown

The below breakdown is an abbreviated, simplified form of the end-to-end specification linked at the
top of this page. Steps below don't correspond one-to-one to the spec, as some steps are merged or
elided.

### Odometry computation (MCB)

Our odometry system must compute a "pose" -- combined position and orientation in space. The result
should be indicative of the pose of the turret, without respect to the chassis. The rest of our
vision system operates in this chassis-independent "global" frame.

To compute translation, we integrate the motion of our wheels over time. The four wheels' motions 
are sampled at high frequency by the MCB software. Each time, it computes how far and in what
direction the robot has moved since the last time it inspected sensor state. The directionality is
first computed relative to the wheels themselves and then rotated according to the heading reported
by our IMU.

To compute orientation, we combine IMU and turret motor encoder measurements. This is done by the
main controls software.

These measurements are sent to the Jetson for future use.

### Target detection (Jetson)

Frames are captured by the RealSense at 60Hz. Each "frameset" consists of two separate images: the
color/RGB image, and the depth image/distance map.

We run a deep learning network based on the CenterNet architecture on the color image to identify
rectangular areas containing plates. An active experiment also has this model identify whole robots.
These detections are then deprojected into 3D spatial coordinates using their position in the image
and the known geometry of the camera lens.

### Target correlation and estimation (Jetson)

Our system not only cares about where things _currently_ are, but also where they have been recently
and will be in the near future.

Each detection in a new frame is only a snapshot in time. To estimate the target's motion, we need
to identify which objects the system previously saw are still visible in the new image, and which
one corresponds to each. We compare the 3D position of each new detection with the position we'd
expect each of the older targets to be at. If a target was expected to be close to a new detection,
we assume it is indeed the new position of that target.

Using these correspondences, the system then uses a [Kalman filter](https://en.wikipedia.org/wiki/Kalman_filter)
to estimate the velocity and acceleration of each target. It also smooths the noisy position
measurement. This gives a list of known targets' positions, velocities and accelerations.

### Target selection (Jetson)

Our system can only aim at one target at a time. Thus, it needs to pick one.

Depending on the robot and tuning, this can be done different ways. For a human-controlled system,
we might want to allow the human to select a particular target (i.e., select a target which we're
already being aimed at). For the Sentinel, we might prioritize robots which are closest to avoid
wasting ammo.

In this step, we apply such rules. Logically, this is also where we might exclude plates which are
of our own team color (i.e., allies), although in practice we do this earlier to minimize wasted
computation.

The selected target's state (position, velocity, acceleration) is sent to the MCB.

### Aim solution (MCB)

Given the position and motion of a target, the system now needs to compute the angle at which to
fire.

Naively, one might aim directly at the position we want to hit. However, this is a poor choice for
two reasons:
- Gravity makes the projectile droop, which means we have to aim up to counteract gravity
- Robots can move fast. At typical projectile speeds, a robot could conceivably move a whole
  "plate width" (the size of the thing we want to hit) between when we fire and when it arrives. So
  it's best to aim ahead at where the target will be.

Due to the above, we have a more involved computation which uses the projectile speed, target
position, and target velocity/acceleration. Although there do exist closed-form solutions, they are
complicated and unpleasant to work with; we have opted to use a numerical approximation for Project
Otto.

This computation is done at the high update frequency of the MCB, updating the predicted position
as well as our own position at each step.
