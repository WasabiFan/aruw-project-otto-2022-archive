# Section 1: Introduction

Your first experience with Project Otto Edu, designed to get you familiar with the tools and process.

:::{admonition} Relevant files:
- `project_otto_edu/section_01_intro.py`
- `project_otto_edu/test_section_01_intro.py`
:::

:::{admonition} To check for completion:
```
poetry run test 1
poetry run typecheck 1
```
:::

This section will walk you through the core Project Otto Edu flow. Future sections will not include
instructions for the steps common to all of them.

## Task

Fill in the return statement so that it squares the provided integer.



**When you're done, commit and push your work!**
```
git status
# confirm the right files were modified
git add .
git commit -m "Completed section 1"
git push
# If git suggests that you create an upstream branch, run the command it provides to do so. This is
# a one-time step per branch you create.
```

## Hints

None.

## Process

Open `section_01_intro.py`. You will see a function we've defined for you, but with "TODO" comments
noting a line you need to change. This is the starter code for the exercise.

Open `test_section_01_intro.py`. These are the "unit tests" which validate expected functionality of
the function seen above. Usually, we write unit tests along with implementing robot code to both
demonstrate correctness and document the expected behaviors. In this case, we've written the tests
for you, and you need to implement the function to make the tests pass.

Run the commands shown at the top of this page. The type-check will pass, as all variable types in
this section are correct. However, the tests should fail.

Modify `section_01_intro.py` so that it computes the square of the integer, and save the file.
Now re-run the above commands. If you've done it correctly, both the tests and type-check should
pass.

:::{warning}
Always make sure to run the provided validation commands when you implement a section. If one of the
checks fails, it's your job to fix it.
:::

:::{tip}
If implemented correctly, you should see output like the following:

```
$ poetry run typecheck 1
No configuration file found.
pyproject.toml file found at C:\path\to\project-otto-edu.
Loading pyproject.toml file at C:\path\to\project-otto-edu\pyproject.toml
Assuming Python platform Windows
stubPath C:\path\to\project-otto-edu\typings is not a valid directory.
Searching for source files
Found 2 source files
0 errors, 0 warnings, 0 infos 
Completed in 0.836sec
$ poetry run test 1
======================================================== test session starts ========================================================
platform win32 -- Python 3.8.6, pytest-6.2.5, py-1.10.0, pluggy-1.0.0
rootdir: C:\path\to\project-otto-edu
collected 3 items                                                                                                                     

tests\test_section_01_intro.py ...                                                                                             [100%]

========================================================= 3 passed in 0.02s ========================================================= 
```
:::
