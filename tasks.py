"""
Tasks to be invoked via "poetry run".

Any task added here must also be specified as a "script" in pyproject.toml.
"""

import os
import subprocess
import sys

repo_root = os.path.dirname(__file__)


def _command(command):
    command_exit_code = subprocess.call(
        command,
        cwd=repo_root,
    )

    if command_exit_code != 0:
        sys.exit(command_exit_code)


def test():
    _command(["pytest"])


def lint():
    _command(["flakehell", "lint"])


def format():
    _command(["black", "."])
    _command(["isort", "."])
