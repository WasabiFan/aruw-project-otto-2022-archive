# Python type-checking

Python is a dynamically-typed, duck-typed language. This means that:

- Variables can be assigned to arbitrary types at runtime
- There are no annotations in the source code which signify the type of each variable
- The only way to verify that usage of each variable is "correct" is to run it

While some people enjoy these properties, they mean that Python does not naturally catch typos,
inappropriate function parameters, or mistakes during a refactor. It also often restricts the
usefulness of editor autocomplete.

In our codebase, we have adopted Python 3 [type hints](https://docs.python.org/3/library/typing.html).
This means that we can specify the data type of variables, parameters, fields and return types in
a similar way to what one might do in a statically-typed language like Java.

Type hints to not inherently confirm that your code adheres to the specified types. For this, we use
the [Pyright](https://github.com/Microsoft/pyright) type-checker and [Pylance](https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance)
vscode extension. These validate that our usage of variables aligns with their annotated types.

The specifics of these tools should not matter to most developers. It is sufficient to know that not
all Python code includes appropriate type annotations, but code in this repo must. You should write
type annotations in all Python code.

## Type annotation syntax

The [official typing documentation](https://docs.python.org/3/library/typing.html) is the best full
reference for the type-hinting syntax. However, the following sample gives an overview.

```python
from typing import List, Dict

class Foo:
    # a field with a type
    x: int

    ...

# param and other_param have specified types, and the function has a return type
def func(param: str, other_param: List[Foo]) -> Dict[int, Foo]:

    # somevar's type will be inferred as "str" automatically
    somevar = param + "hello"
    # anothervar's type is explicitly annotated, although this is unnecessary
    anothervar: Foo = other_param[0]

    return { 3: anothervar } 
```

## Running the type-checker

If you have the Pylance extension installed in vscode, it will show you type errors for you.

You can also run Pyright from the command-line, so long as you have it installed.
You can also run Pyright from the command-line, so long as you have it installed (run `npm install` to install):

```
poetry run typecheck
```

## Handling type-checking errors

In general, type-checker errors will be fairly self-explanatory. If it's difficult to interpret the
error from within vscode, try running the type-check from the command line (see above).

There are a handful of specific cases which are outlined in more detail below.

### External libraries and type stubs

When possible, choose external libraries which come with type hints or stubs built-in. These will
provide Pyright with high-fidelity type information for the external library.

If a library you want to use _doesn't_ have type hints built-in, check to see whether there is a
third-party pip package which provides them. Installing that package should resolve the problem.

If neither of the above are available, you can fall back to ignoring the lack of correct types. To
do so, see the below section. You must add `# type: ignore` comments to the import and all usages of
the package.

Note that the following options for handling missing type annotations do exist, but were not deemed
appropriate for our needs:
- Using Pyright to auto-generate type stubs: we don't want to be burdened with maintaining typings
  for third-party libraries. They are likely to be subtly broken.
- Generating an empty stub: this suppresses the import error, but runs afoul of our other enabled
  rules.

### Ignoring a rule or particular error

Sometimes, we might decide to ignore a type error. This should be done rarely, and only with prior
discussion.

- To ignore an individual line, add a `# type: ignore` line to the end of it:

  ```python
  x = 5 + "foo"  # type: ignore
  ```

  This will ignore _all_ type errors on that line.

- To configure rules on a per-file basis, see [here](https://github.com/microsoft/pyright/blob/main/docs/comments.md#file-level-type-controls).
- To disable or reconfigure a rule globally, modify or add settings to `pyproject.toml` as follows:

  ```toml
  [tool.pyright]
  # ...
  reportImplicitStringConcatenation = "error"
  ```

## Tips and tricks

- There is a special function, `reveal_type`, which can be used to provoke Pyright into showing you
  the inferred type of a variable. For example:

  ```python
  whatisthis = { "foo": 77 }
  reveal_type(whatisthis)
  # Pyright output:
  #     info: Type of "whatisthis" is "dict[str, int]"
  #     warning: Result of call expression is of type "Literal['dict[str, int]']" and is not used; assign to variable "_" if this is intentional
  ```
  This can also be used in [](/library_infrastructure/typing_ui_tests).
