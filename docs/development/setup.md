# Development set-up

## Prerequisites

- [Python 3.8 or Python 3.10](https://www.python.org/downloads/)
  - Choose the 64-bit version of Python, not the 32-bit (x86) version.
  - Check the "Add to PATH" box in the Python installer if installing on Windows.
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
  - If you're on Linux, download via [NVM](https://github.com/nvm-sh/nvm)
- (recommended) [Visual Studio Code](https://code.visualstudio.com/)

## Prepping the Project Otto repository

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
# For Python libraries and tools:
poetry install

# For the Pyright type-checker:
npm install
```

Now, open the folder in Visual Studio Code. When prompted in the lower right, accept installation
of the recommended extensions. Ensure that the Python interpreter in use, shown in the lower left,
says "poetry" at the end. It will look of the form:

> ```
> Python 3.10.4 64-bit ('project-otto-AAH5_ffx-py3.10': poetry)
> ```

If this is not the selected environment, click the status bar item and select the correct one.
