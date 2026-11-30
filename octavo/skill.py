r"""Build static sites, Python API docs, and `llms.txt` from Markdown, `.qmd`, notebooks, and `.py` modules; run literate `.py` tests; configure GitHub Pages.

- Authoring, structuring, or testing docs: read `doc(octavo.guidance)`
- Migrating a Quarto site or nbdev project: read `doc(octavo.migrate)`

### CLIs

- `octavo-build [path] [--output dir]`: build HTML + `.md` pages, Pagefind search, sitemap, RSS feeds, and `llms.txt`; auto-detects Python projects (`pyproject.toml` + `README.md` + `docs/` + public `.py` modules with docstring + `# - ...` frontmatter) and delegates `[tool.nbdev]` repo roots to `nbdev.docs`
- `octavo-preview [path] [--output dir] [--port N]`: serve built site and rebuild on file edits via `watchdog`
- `octavo-llms [path] [--out file] [--base-url url]`: generate or refresh `llms.txt`, `llms-*.txt` companions, and `pkg/_modidx.py`
- `octavo-test [path]`: execute literate `.py` module docstring ```` ```{python} ```` blocks in isolated `execnb.minipy` processes (also registered as `pytest11` plugin; delegates `[tool.nbdev]` to `nbdev-test`)
- `octavo-pages`: write `.github/workflows/docs.yml` (`AnswerDotAI/workflows/octavo-docs@master`), enable GitHub Pages workflow deployment, and set `[project.urls].Documentation` and `[project.entry-points.nbdev]`
- `octavo-migrate-quarto [path]`: convert a Quarto project in place (`nbdev-migrate-octavo` for nbdev repos)

### Conventions

- `.md` and `.py` `{python}` fences never execute at build time (rendered statically with `#| hide` dropped and `#| ` directives stripped; tested by `octavo-test`); `.qmd` executes `{python}` at build time via `execnb.minipy` (zero Jupyter)
- output links use `.md` for Markdown copies (not `.html.md`); backticked symbols link automatically via `octavo.doclinks.DocLookup` (AST-loaded `_modidx.py`) and `octavo.site.Linker`
- sidebar sections derive recursively from folders and `dir/index.md` metadata; ordering uses explicit `order:` / `# - order:`, then numeric filename prefix (`00_`, `00a_`), then title
"""
