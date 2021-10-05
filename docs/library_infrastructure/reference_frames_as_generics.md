# Using generic type parameters for compile-time reference frame validation

## Background

In robotics systems, we rarely if ever get to take measurements in an "absolute" sense. More often,
we measure relative to some "frame of reference": for example, an angle of a turret relative to the
chassis front, or the position of an opponent relative to that of our camera.

Intermixing measurements from one frame with measurements from another is incorrect: you must
_transform_ a measurement in one frame to another, using additional data about their relative
position and orientation.

```{note}
To learn more about Python type-checking, see [](/development/type_checking).
```

## Concept

To ensure frame correctness, we want to:
  - Clearly document the reference frame of every measurement in our system
  - Disallow intermixing data in different fames without explicitly transforming it

In source code, the common way to distinguish between compatible and incompatible values is to
assign and compare their _types_. Typically, _types_ might look like `str`, `int`, or `MyClass`. In
our codebase, we're trying something "clever": using types to identify the reference frame of a
measurement.

The idea is to assign each measurement a type which corresponds to its reference frame. Since, in
simplified terms, equal types are compatible while different types are not, two measurements in
different frames will be disallowed from mixing by the type-checker.

"frame types" are just empty classes extending a `Frame` base class. We then declare measurements
parameterized on a particular "frame type", and thus make it incompatible with measurements using
another "frame type.

## Implementation and syntax

The `project_otto.spatial` types `Position`, `Orientation`, `Vector` and `Transform` use this system.
We will use the `Position` class for demonstration purposes.

The key to our definition of `Position` is as follows:

```python
class Frame:
    pass

InFrame = TypeVar("InFrame", bound="Frame")

class Position(Generic[InFrame]):
    ...
```

`InFrame` is a [_generic type parameter_](https://mypy.readthedocs.io/en/stable/generics.html)
constrained to be a subclass of `Frame`. `Frame` is just an empty class, but anyone can make a
subclass of it.

```{hint}
Recall that generic parameters are parameters to a class or function which specify a _type_ rather
than a _value_. One might make a collection class generic to be able to store any type of contents,
for example. In our case, this means that `Position` takes a generic parameter specifying a dummy
"frame" type.
```

Consider some frame types defined as follows:

```python
class MyFrame1(Frame):
    pass

class MyFrame2(Frame):
    pass
```

`MyFrame1` and `MyFrame2` are useless types in themselves, but they can still be used as type
parameters.

Note that in Python syntax, one specifies the generic parameters in square brackets (`[]`) rather
than Java's angle brackets (`<>`). So, for `Position`s, you might have a `Position[MyFrame1]` for a
`Position` in frame `MyFrame`.

Since the generic type parameter is a part of the overall type of a value, two `Position`s with the
same type parameter are compatible, while two positions with differing type parameters are not. When
using these types, the type-checker will validate that what you're doing is frame-correct:

```python
# Create a position in MyFrame1
pos_1: Position[MyFrame1] = Position(1, 2, 3)
# Assigning to variable in same frame is allowed
pos_2: Position[MyFrame1] = pos_1
# Attempt to assign this position to a variable in frame MyFrame2 triggers error
#    error: Expression of type "Position[MyFrame1]" cannot be assigned to declared type "Position[MyFrame2]"
#        "MyFrame1" is incompatible with "MyFrame2"
pos_3: Position[MyFrame2] = pos_1
```

Since the type of every value identifies the frame it is in, we are forced to define and notice the
reference frames in use. Further, the type-checker will error when we mingle incompatible frames.

## Relationship to transforms

The `Transform` class takes two parameters: a "source" frame and a "target" frame. Thus, a
`Transform` might be declared with the type `Transform[MyFrame1, MyFrame2]`. You use the `Transform`
via methods defined in this form:

```python
#                                                 source                     target
#                                              vvvvvvvvvvv                vvvvvvvvvvv
def apply_to_position(self, position: Position[SourceFrame]) -> "Position[TargetFrame]":
    ...
```

Thus, calling `apply_to_position` on a `Transform[MyFrame1, MyFrame2]` requires a parameter of type
`Position[MyFrame1]` and returns a value of type `Position[MyFrame2]`. Any other types will fail the
type-checker.

## Comparison to Java syntax

To aid those more familiar with Java syntax, the following illustrates the equivalent to the above:

```java
static interface Frame {}
static class MyFrame1 implements Frame {}
static class MyFrame2 implements Frame {}

static class Position<InFrame extends Frame> {}

public static void main (String[] args)
{
    // Create a position in MyFrame1
    Position<MyFrame1> pos = new Position<MyFrame1>();
    // Attempt to assign this position to a variable in frame MyFrame2 triggers error
    //     error: incompatible types: Position<MyFrame1> cannot be converted to Position<MyFrame2>
    Position<MyFrame2> otherpos = pos;
}
```
