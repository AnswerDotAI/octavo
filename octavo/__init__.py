"""Build static sites from markdown and notebooks.

Modules:

- `octavo.cli`: Build, preview and migrate sites from the command line
- `octavo.core`: Convert notebook content and Markdown to HTML and GitHub-flavored Markdown
- `octavo.doclinks`: Resolve and linkify backticked Python symbols across `nbdev` entry points and live package indexes.
- `octavo.ghpages`: Configure GitHub Pages workflow deployment and `pyproject.toml` docs metadata for Octavo sites.
- `octavo.guidance`: Guidance for structuring, writing, and testing documentation with Octavo (Markdown, Quarto Markdown, notebooks, and Python modules).
- `octavo.llms`: Generate `llms.txt`, companion `llms-*.txt` files, and `docs_tree` metadata from `pkg/skill.py` and project docs.
- `octavo.migrate`: Convert Quarto sources and settings for Octavo
- `octavo.pages`: Read source documents, metadata, and output destinations
- `octavo.pydocs`: Render Python modules, `{{< doc ... >}}` shortcodes, and `pyproject.toml` site defaults for Octavo.
- `octavo.site`: Configure and build a documentation website
- `octavo.skill`: Build static sites, Python API docs, and `llms.txt` from Markdown, `.qmd`, notebooks, and `.py` modules; run literate `.py` tests; configure GitHub Pages.
- `octavo.test`: Execute literate `.py` modules as tests by running top-level code interspersed with ```` ```{python} ```` docstring examples.
- `octavo.theme`: Default styles, icons, and page layout"""

__version__ = "0.0.5"

from .core import *
from .pages import *
from .site import *
from .theme import *

