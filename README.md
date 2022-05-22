# Project Otto

> By the way, is there anyone on board who knows how to fly a plane?

The new 2021-2022 auto-aim vision system.

[Visit the online documentation](https://aruw.gitlab.io/vision/project-otto/)

## System design

The overall system is detailed in the [Auto-aim system end-to-end specification](https://docs.google.com/document/d/1jRb1YU15V5PbGqzYq_I7KQOBejH-WdekICkbGLt-rdM/edit)
(requires ARUW Drive access), which is the design document we'll be implementing against.

Note also the [roadmap overview](https://aruw.gitlab.io/vision/project-otto/roadmap.html),
which describes the key deliverables and goals for this project.

## Getting stared

Start with the [linked resources and Project Otto Edu tutorial series](https://aruw.gitlab.io/vision/project-otto/getting_started.html#project-otto-edu).
It will guide you through learning how to work with Project Otto.

## Development guide

### Prerequisites

- [Python 3.8 or Python 3.10](https://www.python.org/downloads/)
  - Choose the 64-bit version of Python, not the 32-bit (x86) version.
  - Check the "Add to PATH" box in the Python installer 
- [Poetry](https://python-poetry.org/docs/). In short:

  For Linux, macOS or WSL, run:

  ```bash
  curl -sSL https://raw.githubusercontent.com/python-poetry/poetry/master/install-poetry.py | python -
  ```

  For Windows, open a PowerShell window and run:

  ```powershell
  (Invoke-WebRequest -Uri https://raw.githubusercontent.com/python-poetry/poetry/master/install-poetry.py -UseBasicParsing).Content | python -

  ```
- [Node.js](https://nodejs.org/), for type-checking outside of your editor.
  - If you're on Ubuntu, download via [NVM](https://github.com/nvm-sh/nvm)
- (recommended) [Visual Studio Code](https://code.visualstudio.com/)

### Prepping this repo

_Note: if starting on Project Otto Edu, you will be asked to follow these steps using the
`project-otto-edu.git` repo instead._

Set up your system as described above.

Clone this repo:

```
git clone --recursive https://gitlab.com/aruw/vision/project-otto.git
cd project-otto
```

Install local dependencies:

```bash
poetry install
```

Now, open the folder in Visual Studio Code. When prompted in the lower right, accept installation
of the recommended extensions. Ensure that the Python interpreter in use, shown in the lower left,
says "poetry" at the end. It will look of the form:

> ```
> Python 3.10.4 64-bit ('project-otto-AAH5_ffx-py3.10': poetry)
> ```

If this is not the selected environment, click the status bar item and select the correct one.

### Node setup

If you have Node.js installed, you can also install Pyright, to enable type-checking from the terminal. From the repository root dir:

```bash
npm install
```

### Important commands

- Correctness checks
  - `poetry run test`: run unit tests
  - `poetry run ui-test`: run typing "user interface" tests (requires Pyright)
  - `poetry run update-snapshots`: updates the snapshots captured by "snapshot tests"
    - This is only necessary if snapshot tests are failing (including new tests added). (requires Pyright)
  - `poetry run typecheck`: check code for type correctness (requires Pyright)
- Policy checks
  - `poetry run lint`: run all linter steps
  - `poetry run format`: run auto-formatters
- Combined checks
  - `poetry run check`: runs lint, typecheck, test, and ui-test (requires Pyright)
    - Passing this is a requirement prior to submitting a merge request.
- Dependency management
  - `poetry add <package_name>`: add and install package dependency
  - `poetry update`: update dependencies
  - `poetry run relock`: ensure lockfile is up-to-date (alias for `poetry lock --no-update`)
  - `poetry install`: install all required dependencies
    - This should be run frequently, e.g. whenever you pull or switch branches.
- Documentation
  - `poetry run gen-docs`: generate static documentation page in `docs/_build/html`
  - `poetry run serve-docs`: serve the generated documentation locally at [`http://localhost:8000/`](http://localhost:8000/)
  - `poetry run clean-docs`: delete generated documentation
    - This is necessary to pick up changes to `theme.css` and other static files.

## Running the system

Note: this only applies to running on a Jetson. We do not currently support the end-to-end loop on host PCs.

### One-time launch (for development)

1. Connect to the Jetson in question. vscode's "Remote - SSH" feature makes this convenient.
1. Make sure that the service isn't already running in the background. You can `disable` and `stop`
   it as shown in the section below.
1. Run `sudo nvpmodel -m 0 && sudo jetson_clocks --fan`. You need to do this
   **every time you reboot**.
1. Activate the virtualenv. Run `source ~/cockpit/bin/activate`. You need to do this for
   **every new terminal** you wish to run poetry commands in.
1. (Alternatively, run `source ~/dev_startup.sh` to combine the above two steps)
1. `cd ~/project-otto`
1. `poetry run main ~/local_config.yaml base_config.yaml`

It will run until killed with <kbd>Ctrl</kbd>+<kbd>C</kbd>.

### Automatic on boot (for competition, testing)

1. `cd ~/project-otto`
1. `./deployment/ottoctl.py COMMAND`, where `COMMAND` is one of:
   - `enable`: Configure the service to run automatically on boot
   - `disable`: Inverse of the above
   - `start`: Launch the service in the background
   - `stop`: Stop the service. Only applies if Project Otto was run by the service; if you ran
     `poetry` manually, this does not work.
   - `status`: Check the status of the service and the most recent log output.

Note that, when running as a service, the stdout of the process won't appear in the terminal. You
can check our application log files for most output. However, some kinds of errors may only appear
on stdout. For these, you can check the service output as follows:
- `sudo journalctl -u project_otto.service`: Open `less` with the full output log for all past runs.
  You might have to scroll down a ways.
- `sudo journalctl -u aruw_vision.service --follow`: Show the latest output and stream updates as
  the app prints more data.
