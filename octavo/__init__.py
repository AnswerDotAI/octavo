"""Build static sites from markdown and notebooks.

Modules:

- `octavo.cli`: Build, preview and migrate sites from the command line
- `octavo.core`: Convert notebook content and Markdown to HTML and GitHub-flavored Markdown
- `octavo.migrate`: Convert Quarto sources and settings for Octavo
- `octavo.pages`: Read source documents, metadata, and output destinations
- `octavo.site`: Configure and build a documentation website
- `octavo.theme`: Default styles, icons, and page layout"""

__version__ = "0.0.5"

from .core import *
from .pages import *
from .site import *
from .theme import *

