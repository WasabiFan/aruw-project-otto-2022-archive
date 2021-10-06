# Section 3: Reading tests

An opportunity to learn how tests define programmatic behavior.

:::{admonition} Relevant files:
- `project_otto_edu/section_03_reading_tests.py`
- `project_otto_edu/test_section_03_reading_tests.py`
:::

:::{admonition} To check for completion:
```
poetry run test 3
poetry run typecheck 3
```
:::

## Task

At its core, this task is the same as the last one: sum the squares of the given input. You should
begin by pasting in your previous solution -- make sure to retain the new function name, though!

If you run the tests, you'll see a handful of passing tests and a handful of failing ones. The
failing tests are new requirements!

We are no longer implementing a "normal" sum-of-squares. **We've added a few special features which
aren't specified anywhere but the tests.**

To complete this section, you'll have to read the failing tests. Identify what's new about this
version and tweak your code to make the tests pass. You'll probably have to use a few new Python
syntax constructs in the process.

:::{danger}
_Do not_ modify the tests.
:::

## Hints

- Check out [](/development/coding_conventions.md) for information on how our unit tests are
  structured. The function name and body comments are designed ot make it easy to interpret the
  intended behavior.
- Read the test failure output carefully. It will tell you what values were expected and what was
  actually produced.
