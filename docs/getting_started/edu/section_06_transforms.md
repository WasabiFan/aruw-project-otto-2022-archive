# Section 6: Transforms

```{contents}
:local:
```

Try out the `Transform` class, which allows you to translate measurements from one frame to another.

:::{admonition} Relevant files:
- `project_otto_edu/section_06_transforms.py`
- `project_otto_edu/test_section_06_transforms.py`
:::

:::{admonition} To check for completion:
```
poetry run test 6
poetry run typecheck 6
```
:::

## Task

This section will be a bit more involved than past ones.

:::{tip}
The [](/library_infrastructure/reference_frames_as_generics.md) page and
{py:class}`project_otto.spatial.Transform` class documentation will be vital for this section.
:::

### Provided code and background

#### Frames

The starter code defines three frames, like this:

```python
class LeftTargetSensorFrame(Frame):
    pass
```

These frames are empty types used to represent a reference frame to the type-checker.

For this task, we're imagining a robot with nonspecific "target sensors" on either side of it. These
sensors can detect the 3D coordinates of a target within their view, but they only measure its
distance relative to the sensor itself. They are also quite noisy -- the measurements have random
error that makes the sensor values jump around.

The "left" and "right" target sensor frames represent measurements taken from the perspective of
these two sensors.

The "chassis center" frame represents measurements relative to the center of our robot frame. We
don't have any actual sensors at the center of our chassis; no measurements are taken in this frame.
**However, since we know how far away each sensor is from the center of the robot, we can
_transform_ measurements taken relative to a sensor into the "center" reference frame, as if it were
taken from that perspective.**

#### Transform provider

You are given a "transform provider" type, named `TargetSensorToChassisCenterTransformProvider`. We
won't go into detail about how this is defined or used here.

The important aspect of this type is the properties defined on it:

- 
  ```python
  right_target_sensor_to_chassis_center_transform: Transform[RightTargetSensorFrame, ChassisCenterFrame]
  ```
- 
  ```python
  left_target_sensor_to_chassis_center_transform: Transform[LeftTargetSensorFrame, ChassisCenterFrame]
  ```

Given a transform provider instance `provider`, you can access these two properties using the `.`
operator. The first represents a transformation which can convert from "right target sensor" frame
into "center" frame, and the second does the same for the "left target sensor".

A "transform provider" is just an object which contains useful transforms. It is pre-populated with
physical robot measurements sufficient to compute the transform.

### Your function

We've provided a skeleton for the `compute_mean_target_position` function. Its job is to take in
measurements from the left and right sensors _of the same target_, and return the mean of those two
measurements.

The mean is a simple way of de-noising a measurement: if you measure the same thing twice, the mean
will be more precise than a single measurement alone.

Of course, computing the mean position of distances relative to two different positions would be
unhelpful: the two sensors have different perspectives, and thus their measurements are incompabile.
However, using the given `transform_provider`, you can first _transform_ each measurement to be
relative to the same point before you compute the mean.

**This is your task: transform both measurements into a common frame, take their mean, and return
it.**

:::{tip}
You will also need to fill in the type of the second parameter and the return type. Don't use `Any`!
:::

## Hints

- See [](/library_infrastructure/reference_frames_as_generics.md) for an overview of this reference
  frame system.
- The [API docs](/api.rst) will be important to see how you can operate on `Position` values. You
  will need to use the `x`, `y` and `z` properties, as well as the `Position` constructor.
- Using a `Transform` means calling its `apply_to_position` or `apply_to_vector` functions. They
  take in a value in the source frame and translate it to the target frame.
