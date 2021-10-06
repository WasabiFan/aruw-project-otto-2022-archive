# Section 5: Frames and generics

Learn to use our "reference frames as generics" infrastructure.

:::{admonition} Relevant files:
- `project_otto_edu/section_05_frames_and_generics.py`
- `project_otto_edu/test_section_05_frames_and_generics.py`
:::

:::{admonition} To check for completion:
```
poetry run test 5
poetry run typecheck 5
```
:::

## Task

Copy your solution (the body of the function _only_) from section 4.

Note that the parameter and return types are incorrect: they are specified as `Any`. You will need
to replace these with a more meaningful type. For now, make them `Vector` like they were in the last
section.

Run the type-checker. It will give errors like:

```
error: Return type, "Vector[Unknown]", is partially unknown
```

This is because we have removed the alias provided in section 4 that makes `Vector` a standalone
type. The "real" `Vector` type requires you to specify the _reference frame_ this measurement was
taken in.

Your task in this section is to make the function type signature correct, so that:
- This function can be used with Vectors in any frame (the frame isn't hard-coded)
- Both input vectors and the output vector are enforced to be in the _same_ frame by the
  type-checker

To do this, you will need to make your whole function _generic_ over the frame it operates in.

:::{warning}
One of the unit-tests for this section is designed to validate that your code is correctly typed. To
do this, it expressly checks the types you've used. For this reason, a failure of that test won't
tell you much about what actually needs to be done.

**Remember to run the type-checker as shown above, in addition to the tests, to confirm your
implementation is correct.**
:::

## Hints

- See [](/library_infrastructure/reference_frames_as_generics.md) for an overview of this reference
  frame system. **This is an extremely important reference.**
- Making a function or class generic requires defining a special variable to represent the generic
  type. See the link above for examples. This variable will be of type `TypeVar` ("type variable",
  a variable representing an unspecified type itself) and you will need to specify that the
  supported types must all be `Frame`s.
- The [API docs](/api.rst) may still be helpful here.
- Make sure to import necessary types such as `TypeVar` at the top of the file.
