# Tools we use

## Python

This system is implemented in Python 3 (3.8 or above, as of writing).

### Resources:
- Homepage: https://python.org/
- Documentation: https://docs.python.org/3/
- Introductory tutorial: https://docs.python.org/3/tutorial/index.html

## `pyproject.toml`

A central configuration file for Python-related tools. We specify all our dependency, type-checker
and linter settings here. It lives in the repository root dirctory.

## Poetry

[Poetry](https://python-poetry.org/) is used for dependency management, environment isolation, and
task-running.

Its primary function is to install the appropriate version of PyPi dependencies. Packages we rely on
are specified in the `[tool.poetry.dependencies]` and `[tool.poetry.dev-dependencies]`, and Poetry
uses this dependency list to resolve a combination of specific package versions that everyone who
pulls our repo will be using. Running `poetry install` downloads the appropriate dependencies.

To use these installed dependencies, we prefix a command with `poetry run`. This runs the command
that follows in an environment which contains those specific packages.

We also have some convenient command aliases, declared in the `[tool.poetry.scripts]` section of
`pyproject.toml` and defined in `tasks.py`, for most of the common commands.

```{danger}
Poetry replaces and/or wraps `pip`, `requirements.txt` and virtual environments, often used in other
Python projects. This means you should not directly interact with any of these tools.

Instead of `pip install <packagename>`, use `poetry add <packagename>`.
```

## Pyright

Pyright is the type-checking tool we use to validate the set of operations allowed for a given
value.

See [](type_checking) for more information.
