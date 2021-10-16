# Configuration reference:
# https://www.sphinx-doc.org/en/master/usage/configuration.html


import os
import sys

# module discovery path for autodoc
sys.path.insert(0, os.path.abspath("../project_otto/"))

project = "project-otto"
copyright = "2021, Advanced Robotics at the University of Washington"
author = "Advanced Robotics at the University of Washington"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx_autodoc_typehints",
    "myst_parser",
    "sphinxcontrib.mermaid",
    "sphinxcontrib.youtube",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]
html_theme_options = {"titles_only": True}

autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
}
# Note: use autodoc_type_aliases for FloatPoint, FloatRectangle, etc. if they appear unclear in docs


# sphinx-autodoc-typehints options
always_document_param_types = True

myst_heading_anchors = 2
myst_enable_extensions = [
    "linkify",
    "colon_fence",
    "amsmath",
    "dollarmath",
    "deflist",
]


# https://stackoverflow.com/questions/23211695/modifying-content-width-of-the-sphinx-theme-read-the-docs
def setup(app):  # type: ignore
    app.add_css_file("theme.css")  # type: ignore
