# Coding conventions

## Workflow

- Name feature branches `FirstL/#XXX/brief-description`. If pair programming, feel free to pick someone's name or include both names.

## Application code

Most of our conventions are enforced by our linter and other automated tooling. However, the
following additional rules should be followed. 

- Prefix private field and method names with an underscore, like this:
  ```python
  def MyClass:
      some_public_field: int
      _some_private_field: int

      def some_public_method(self):
          self._some_private_method()

      def _some_private_method(self):
          pass
  ```
- Only expose one way of importing a given type or method. If you want to "re-export" a type in its parent module, prefix
  the original file name with an underscore to make it "private". Example:

  ```python
  # in "project_otto/shapes/_trapezoid.py", declare the class
  class Trapezoid:
      ...

  # in "project_otto/shapes/__init__.py", re-export the class
  from ._trapezoid import Trapezoid

  # elsewhere, use the class
  from project_otto.shapes import Trapezoid
  trap = Trapezoid()
  ```
- Use [`@dataclass`](https://docs.python.org/3/library/dataclasses.html) where appropriate to minimize boilerplate
- Use `@staticmethod` and `@classmethod` where appropriate, to define functions related to class types you create
- Use `@property` instead of getter functions
- Use `__all__` in modules that re-export types, to clarify the public API and restrict unnecessary
  exports, like this:

  ```python
  from ._frame import Frame
  from ._orientation import Orientation
  from ._position import Position
  from ._vector import Vector

  __all__ = ["Frame", "Orientation", "Position", "Vector"]
  ```

## Tests

Tests have some additional conventions:

- **Test files should be prefixed with `test_`. This is a hard technical requirement.**
- **Test methods should be prefixed with `test_`. This is a hard technical requirement.**
- All files containing tests should be within the top-level `tests/` directory, in a sub-folder
  matching the path to the module being tested
- Test files should contain _only_ tests and test utils. Non-test files should contain _only_ application code.
- Test files should be named according to the module or class they are testing.
- Test methods should be named following the below form:
  ```python
  def test__method_to_be_tested__description_of_test_case():
  ```

  Notice that there are _two_ underscores separating the `test` prefix, test target, and
  description.

  For example, a test in `test_trapezoid.py` might be defined as:

  ```python
  def test__total_side_length__returns_four_times_side_length_for_square():
  ```
- Tests should be laid out with separate "given"/"when"/"then" sections, and have comments labelling each. For example:
  ```python
  def test__total_side_length__returns_four_times_side_length_for_square():
      # Given
      side_length = 4
      trap = Trapezoid([side_length, side_length, side_length, side_length])

      # When
      length = trap.total_side_length

      # Then
      assert length == side_length * 4
  ```
