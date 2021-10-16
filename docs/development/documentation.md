# Writing documentation

Documentation is essential to making our system approachable by those new to the project.

There are two kinds of documentation we expect along with our code: inline docstrings and standalone pages.

Both kinds of documentation will appear in the [online rendered webpage](https://aruw.gitlab.io/vision/project-otto). When working locally, you can preview it by running the following:

```
poetry run gen-docs
poetry run serve-docs
```

And open [http://localhost:8000/](http://localhost:8000/) in a browser. The first command must b
re-run every time you make a change for it to appear in the preview.

## Docstrings

"Docstrings", or "doc comments", are English descriptions of a class, function/method, field,
parameter, or other code construct which appear inline in the source code. Docstrings appear in
editor autocomplete suggestions, and are also picked up by our documentation generator to be [rendered online](https://aruw.gitlab.io/vision/project-otto).

To introduce a docstring, write a multiline string literal between `"""` fences immediately after
the first line of a class or method. On the first line of the string, provide a
100-character-or-less summary of the entity. Then, leave a blank line, and provide as much further
description as you would like.

Docstrings are authored in [reStructuredText](https://www.sphinx-doc.org/en/master/usage/restructuredtext/basics.html).
`*italics*`, `**bold**`, ```links <https://aruw.org/>`_``, and other similar formatting are
supported. This is slightly different from Markdown, and unfortunately, it is not easy to swap to
standard Markdown syntax for docstrings.

You can provide specific descriptions of individual parameters and returns, so that they are called
out visually as corresponding to each entry. They follow a specific syntax, called the
"Google-style docstring" format. The most common special syntax is the `Args:` and `Returns:`
attributes. See [here](https://www.sphinx-doc.org/en/master/usage/extensions/napoleon.html#docstring-sections)
for a full list of known attributes you can specify in a docstring.

Note that parameters to `__init__` should be specified in the docstring for the enclosing class.

An example is provided below.

```python
class SomeClass:
    """
    A simple class, to **demonstrate** docstring formatting.

    This is a follow-up line. You can write as much as you want here. Just make sure to break after
    one hundred characters.

    Args:
        foo: A simple example parameter.
        bar: A more complex example parameter, complete with long docstring which must wrap onto
            a new line. Its follow-up lines are indented by four spaces.
    """

    def __init__(self, foo: int, bar: str):
        # No docstring here. The __init__ args are documented above.
        self.foo = foo
        self.bar = bar

    def do_something(self, baz: list[str]) -> int:
        """
        Updates foo using the given baz.

        Args:
            baz: An argument to document.

        Returns:
            The new foo.
        """
        self.foo = len(baz)
        return self.foo
```


## Standalone pages

You can create separate pages (like the one you're reading), which are independent of our API
documentation. To start, simply create a source file in the appropriate `docs/` directory.

You can author pages in either reStructuredText (`.rst` files) or Markdown (`.md` files). Markdown
should be preferred for all significant content. See [here](https://myst-parser.readthedocs.io/en/latest/syntax/syntax.html)
for details on the specific Markdown variant we use.

Every page should have a title. For Markdown files, start the first line of the documentation with
a `#` and then the title.

After creating the appropriate file under `docs/`, you will need to ensure that it is included in
the document hierarchy. For a file `docs/really_cool_things/my_page.md`, you must:
- Add a `really_cool_things` entry under `.. toctree::` in `docs/index.rst`
- Create an intermediate module page for `really_cool_things` in a file called `docs/really_cool_things.md` or `docs/really_cool_things.md`. I recommend copying `docs/infrastructure.rst` and updating the title and `toctree` to suit your needs.
- Add a `my_page` entry under `.. toctree::` in `docs/really_cool_things.rst`

If you do this correctly, running `poetry run gen-docs` should print no errors. If the document was
accidentally omitted from the "toctree", included twice, or otherwise malformed, the console output
will tell you.

### Embedding images and diagrams

Images can be embedded as described [here](https://myst-parser.readthedocs.io/en/latest/syntax/optional.html#images)
in Markdown documents.

In short, use the following syntax for Markdown documents:

```
:::{image} /assets/system_architecture/soldier_sensor_overview.png
  :height: 400px
:::
```

Images, videos and other non-text media should be put in the `/docs/assets` folder. This folder is
a "git submodule", and as such you must commit the media within the `assets` repo separately from
the parent `project-otto` repo. Media is stored in this separate repository so to avoid polluting
our source code repository's history.

## Handy formatting tricks

### "Admonitions"

Admonitions are colored blocks which give tips, warnings, or likely errors. They look like these:

```{hint}
This is an example hint.
```

```{warning}
This is an example warning.
```

```{error}
This is an example error.
```

They can improve documentation clarity and lighten the natural flow of the document when used
with intention and care.

See here for an overview, including a list of all available admonitions: https://restructuredtext.documatt.com/admonitions.html

In reStructuredText (docstrings and `.rst` files), the syntax for an admonition is as follows:

```rst
.. hint:: This is an example hint.
```

You can indent content on the line following the initial declaration for multi-line bodies.

In Markdown (`.md` files), the syntax is:

    :::{hint}
    This is an example hint.
    :::
