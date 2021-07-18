# Project Otto

> By the way, is there anyone on board who knows how to fly a plane?

The new 2021-2022 auto-aim vision system.

## Development guide

Prerequisites:
- [Python 3.8 or greater](https://www.python.org/downloads/)
- [Poetry](https://python-poetry.org/docs/)

### Setup

Install dependencies:

```bash
poetry install
```

### Important commands

- `poetry update`: update the lockfile for latest dependencies in `pyproject.toml`
- `poetry run pytest`: run tests
- `poetry run flakehell lint`: run all linter steps
- `poetry run black ./project_otto/ ./tests/`: run auto-formatter
