# Setup

## Preparing your environment

Before continuing, make sure you have installed the dependencies listed in this project's
[README](https://gitlab.com/aruw/vision/project-otto/-/blob/main/README.md). You should install
Node.js and the optional `pyright` dependency.

To get started, clone the repository and install local required libraries:

```shell
git clone https://gitlab.com/aruw/vision/project-otto-edu.git
# or, if you use SSH auth:
# git clone git@gitlab.com:aruw/vision/project-otto-edu.git
cd project-otto-edu
poetry install
```

Now open the `project-otto-edu` directory in Visual Studio Code. The `code .` command can do this
from the terminal you used above. **Install the recommended extensions and select the correct Python
(Poetry) environment, as described in the main project-otto README linked above.**

```{hint}
We recommend you use the vscode [integrated terminal](https://code.visualstudio.com/docs/editor/integrated-terminal)
to easily see both command-line output and your code at the same time.
```

## Creating a branch to work on

We develop in Git repositories, isolating our work-in-progress changes on a "feature branch". You
should get in the habit of doing this, even for the project-otto-edu tutorial content.

Create and switch to a branch named of the form `tutorial/FirstL`, where "FirstL" is your first name
and last initial, like this:

```bash
git switch -c tutorial/FirstL
```

In "real" repos, we'd typically use a slightly different convention, but here we'll use a simple
one.

You should commit and push your code often, to ensure you don't lose it and to make it easy to look
back at older versions if you need to see what changed.

## Getting started

Visit [](/getting_started/edu/section_01_intro.md) or click "Next" below to get started.
