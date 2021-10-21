"""
Tasks to be invoked via "poetry run".

Any task added here must also be specified as a "script" in pyproject.toml.
"""

import os
import shutil
import subprocess
import sys
from typing import List, Union

repo_root = os.path.dirname(__file__)


def _command(command: Union[List[str], str], shell: bool = False):
    custom_env = os.environ.copy()
    custom_env["PATH"] = (
        os.path.join(repo_root, "node_modules/.bin") + os.pathsep + custom_env["PATH"]
    )
    command_exit_code = subprocess.call(command, cwd=repo_root, shell=shell, env=custom_env)

    if command_exit_code != 0:
        sys.exit(command_exit_code)


def test():
    _command(["pytest", "-m", "not ui_test"])


def ui_test():
    _command(["pytest", "-m", "ui_test"])


def update_snapshots():
    _command(["pytest", "--snapshot-update"])


def lint():
    _command(["flakehell", "lint"])


def format():
    _command(["black", "."])
    _command(["isort", "."])


def check():
    typecheck()
    lint()
    test()
    ui_test()


def typecheck():
    # shell=True because pyright installs as scripts "pyright.cmd" and "pyright.ps1" on Windows.
    # Passing through CMD will let it implicitly add the ".cmd".
    _command(["pyright"], shell=True)


def relock():
    _command(["poetry", "lock", "--no-update"])


def gen_docs():
    source_dir = "docs/"
    build_dir = "docs/_build/"
    _command(
        [
            "sphinx-build",
            *["-M", "html"],
            source_dir,
            build_dir,
        ]
    )


def serve_docs():
    _command(["python", "-m", "http.server", "--directory", "docs/_build/html/"])


def clean_docs():
    shutil.rmtree("docs/_build/", ignore_errors=True)
