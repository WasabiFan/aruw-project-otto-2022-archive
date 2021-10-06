# Section 7: Classes and "domain" types

Implement a Python class, and get some experience working with data of the sort we often use.

:::{admonition} Relevant files:
- `project_otto_edu/section_07_classes_and_domain_types.py`
- `project_otto_edu/test_section_07_classes_and_domain_types.py`
:::

:::{admonition} To check for completion:
```
poetry run test 7
poetry run typecheck 7
```
:::

## Task

:::{tip}
Remember the [](/library_infrastructure/reference_frames_as_generics.md) page and
[API docs](/api.rst).
:::

We've provided a mostly empty Python class called `StateMeasurement`. This class is intended to
represent some estimated measurements of the motion of an object: its position, velocity and
acceleration in 3D space. It should:
- Provide a constructor taking these three values. The three values should be set as properties of
  the class.
- Be generic over a reference frame, so that the position, velocity and acceleration are in the
  same (but arbitrary) frame.
- Define a `project_forward_by` function that predicts the state of this object in the near future.

```{tip}
`Position` represents an absolute positional measurement, while `Vector` represents a relative
quantity not affected by its placement within the coordinate frame (only its orientation).
Transforms both rotate and translate (move linearly) `Position` values, but only rotate
`Vector` values, since `Vector`s aren't dependent on a particular start position.

We haven't included the types of the `position`, `velocity` or `acceleration` parameters in the
starter code. These _should_ have well-defined types. Which should be `Position` and which should be
`Vector`?

You'll also need to update the `project_forward_by` return type.
```

When implementing `project_forward_by`, apply the below equations describing a "constant
acceleration" model of kinematics.

Given $\Delta t$, the time in seconds, and $x_0, v_0, a_0$, the measurements in `self`:

$$x_t = x_0 + v_0 \cdot \Delta t + \frac 1 2 a_0 \cdot {\Delta t}^2$$
$$v_t = v_0 + a_0 \cdot \Delta t$$
$$a_t = a_0$$

You'll have to apply the $x_t$ and $v_t$ equations three times each -- once for each dimension.

## Hints

- The class will need to be generic. In addition to defining a `TypeVar` like you've done before,
  this requires effectively "subclassing" the `Generic` type. See the link below for more info.
- The tests for the constructor work independently from those for the "project" function. You can
  implement the constructor and get the `test__constructor__constructor_sets_fields` test to pass
  before working on the projection logic.
- See [](/library_infrastructure/reference_frames_as_generics.md) for an overview of this reference
  frame system.
- The [API docs](/api.rst) will be important to see how you can operate on `Position` and `Vector`
  values. It will be similar to previous sections.
- Your `project_forward_by` function needs to return a value of the same type as the enclosing
  class. In Python, the type hint would normally look like `-> MyType:`. However, specifically when
  returning an instance of the defining type, you need to enclose it in quotes: `-> "MyType":`.
