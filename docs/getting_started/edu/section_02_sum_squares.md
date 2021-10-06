# Section 2: Sum of Squares

An introduction to slightly more involved Python syntax.

:::{admonition} Relevant files:
- `project_otto_edu/section_02_sum_squares.py`
- `project_otto_edu/test_section_02_sum_squares.py`
:::

:::{admonition} To check for completion:
```
poetry run test 2
poetry run typecheck 2
```
:::

## Task

Fill in the type annotations in the function signature. This function takes in a list of integers,
and returns a single integer.

:::{tip}
The Python `Any` type is a type that can be anything: integer, string, list, etc. You shouldn't use
`Any` unless absolutely necessary in "real" code, and should replace it here.
:::

Fill in the body of the function so that it squares every entry in the input list and returns the
collective sum. In other words, it returns:

$$\sum_{i=1}^n v_i^2$$

It shouldn't modify the provided list.

Remember to commit and push once you're done with each section. This is a good habit to develop.

## Hints

- For information on type annotation syntax, see [](/development/type_checking.md).
- You'll need a new import from the `typing` module.
- Read the output of test and type-checker errors. They will tell you what is wrong.
- We use ellipsis (`...`) in starter code sometimes to indicate that you should put code there.
  Delete the ellipsis and replace it with your solution, unless a comment tells you otherwise. 