"""Build static sites from markdown and notebooks.

Modules:

- `octavo.core`: Convert notebook content and Markdown to HTML and GitHub-flavored Markdown
- `octavo.pages`: Read source documents, metadata, and output destinations
- `octavo.site`: Configure and build a documentation website
- `octavo.theme`: Default styles, icons, and page layout"""

__version__ = "0.0.4"

from .core import *
from .pages import *
from .site import *
from .theme import *

