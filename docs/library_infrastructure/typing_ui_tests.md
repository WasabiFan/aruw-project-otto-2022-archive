# Typing "UI tests"

```{toctree}
:hidden:
:glob:
typing_ui_tests/*
```

This project includes library infrastructure for testing that code either fails or passes a Pyright
type-check, which specific output messages.

```{note}
This page is advanced infrastructure content. It is only necessary when working with "typing" tests.

For general information on this repo's type-checking strategy, refer to [](../development/type_checking.md).
```

```{hint}
A version of this code is available publicly [on GitHub](https://github.com/WasabiFan/pyright-ui-test-poc).
```

## Why write typing tests?

In short, this library aims to let us enforce that "clever" usage of static types, such as those
used in {py:mod}`project_otto.spatial` to specify reference frames. We can write automated tests
which verify typing behavior.

For more information, refer to the dedicated [](typing_ui_tests/use_case.md) page.

## Usage

### Writing tests

In short, typing tests should:
- By convention: be in a file exclusively for typing tests, with a file name ending in "_types"
- Be annotated with `@ui_test`
- Use the smallest snippets possible, to minimize boilerplate code in strings
- Use the `typecheck_snapshot` fixture

See `tests/spatial/test_orientation_types.py` for a real example of typing tests. The below is an
abbreviated example.

```python
from tests._test_utils.typechecker_ui_testing import (
    TypecheckSnapshotFixture,
    ui_test,
)

@ui_test
def test__can_add_inches_to_inches(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from my_library import Inches
        result = Inches(1) + Inches(2)
        """
    )

@ui_test
def test__adding_inches_to_centimeters_fails(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_failing_typecheck(
        """
        from my_library import Inches, Centimeters
        result = Inches(1) + Centimeters(2)
        """
    )
```

### Managing snapshots

After authoring a new snapshot test, run `poetry run update-snapshots` to generate updated
snapshots. Review all changed files via `git diff` and, if they are correct, commit them.

In the future, if a snapshot test begins failing, you must manually run the above command again and
inspect the diff. If the changes are warranted and expected, commit the updated files; if not,
revert the changes and investigate the reason for the changed behavior.
