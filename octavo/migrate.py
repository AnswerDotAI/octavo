r"""Convert Quarto sources and settings for Octavo

`octavo-migrate-quarto` converts a source-root Quarto project in place. Read the migration instructions below before running it. For nbdev projects, use nbdev's migration instructions and `nbdev-migrate-octavo`.

Python callers use `migrate_quarto` with a configuration callback. `quarto_project_config` handles source-root projects; integrations supply their own callback and any extra accepted page keys. Octavo does not read nbdev project configuration.

## Migration instructions (share this with your AI)

Help me migrate this Quarto site to Octavo. Investigate technical questions yourself. Ask me before changing source files, running project code, removing existing behavior, or publishing. If you discover work outside the agreed plan, explain it and ask for permission before proceeding.

For an nbdev project, follow nbdev’s migration instructions and use `nbdev-migrate-octavo` instead of the standalone command below.

### 1. Inspect the project without changing files

Find the source root: the directory containing `_quarto.yml`.

Read the files that contribute settings:

- `_quarto.yml`.
- Project profiles named `_quarto-<profile>.yml`. Identify which profiles the build and deployment commands select.
- Configuration files referenced through `metadata-files`.
- Directory `_metadata.yml` files.
- Page frontmatter.

Read build scripts and deployment workflows. Identify the current output directory, public URL, and any deployment subpath, such as `/blog/`.

Use the checks in steps 4 and 6 to identify which parts of the site need attention.

### 2. Agree on the changes and save the original site

Before changing files, explain the proposed migration and ask for approval. Identify:

- Which files will change.
- Whether any project code needs to run.
- Whether the site uses drafts, how Quarto currently handles them, and whether Octavo's unlinked behavior meets the publication requirements.
- Where Octavo will write the built site.
- Any existing features you expect the migration not to preserve.

Commit or back up all inputs, including needed untracked files. Migration edits sources in place and has no automatic rollback. Keeping `_quarto.yml` does not make the converted sources usable by Quarto.

Save a complete copy of the Quarto-rendered site for comparison, including assets, search files, and feeds. Keep this copy outside both the source directory and the proposed output directory.

If the Quarto site needs rebuilding, inspect its execution settings and obtain approval before running project code. Record any existing build failures.

### 3. Convert the sources and review the changes

Run:

```bash
octavo-migrate-quarto /path/to/site
```

You can omit the path when running from the source root.

The command:

- Renames `.qmd` documents to `.md` and updates references to them.
- Changes Markdown-copy links from `.html.md` to `.md`.
- Converts Quarto conditional `.content-visible` divs into `{{#html}}` / `{{#md}}` / `{{^html}}` / `{{^md}}` sections and moves callout `title="..."` attributes to headings.
- Moves `subtitle`, or a legacy `summary`, to `description` when the page has no description.
- Preserves notebook code cells and saved outputs.
- Converts a raw frontmatter cell at the start of a notebook to Markdown, the only form Octavo reads.
- Creates `octavo.yml` if it is missing. Existing Octavo configuration is left unchanged.
- Copies an explicit Quarto output directory. If none is specified, it leaves `output` unset.
- Converts explicit sidebar entries. If Quarto has no sidebar, it disables Octavo’s generated sidebar.

It does not merge profiles or included configuration files, port render scripts, or update deployment workflows.

Save the migration command’s output and review the changed files. Filename replacements also affect examples and prose, not just links. Check that those edits still make sense.

**Callout titles.** The migrator moves `title="..."` attributes on callouts into a leading `## Title` heading inside the callout when no heading is present.

**Figure numbers.** Octavo numbers every captioned figure. Remove numbers typed into captions, such as `Fig 1.`

### 4. Resolve execution, publication, and configuration before building

Investigate each `REVIEW` message from the migration command.

**Decide which code may run**

Inspect Python fences, notebooks, and the `execute`, `eval`, `freeze`, and cache settings that apply to them. Include settings inherited from project profiles, included files, and directory metadata.

Octavo executes `{python}` blocks only in `.qmd` files (via `execnb.minipy`), honoring `#| echo`, `#| eval`, `#| output`, `#| hide`, and `execute:` frontmatter. Plain `.md` files never execute `{python}` at build time.

The migrator changes Python fences with an explicit document or cell `eval: false` into display-only `python` fences. It does not resolve inherited settings or reproduce frozen results.

For a converted display-only `python` fence that had `#|` lines, remove the `#|` lines; for a folded block, wrap the fence in `::: {.details .code-fold}` (add `open=""` for `show`) with a `## Show the code` heading. After building, search the rendered pages for `#|`.

Octavo does not support Quarto’s `freeze` setting. For pages using `freeze`, identify which published results would need to be preserved and propose how to retain them. Review each `REVIEW execution` message. Before building, identify which Python blocks Octavo will run and ask me to approve running them.

**Decide which files may be published**

Check for `draft`, `website.drafts`, and `website.draft-mode`, including settings inherited from directory metadata and profiles. Report the affected pages and their Quarto behavior. Ask how to proceed before building; do not silently publish drafts or replace their settings with exclusions.

Octavo supports page-local `draft: true` with `draft-mode: unlinked` in `octavo.yml`. These pages remain public through their HTML, Markdown, and alias URLs but are omitted from generated navigation, listings, feeds, sitemap, and site search. Authored content links remain unchanged. Draft status does not disable code execution.

Migration preserves page `draft` metadata but does not copy `website.draft-mode` or resolve `website.drafts`, profiles, or inherited draft metadata. With approval, set unlinked mode explicitly and put `draft: true` on each affected page. Without that mode, drafts remain discoverable. Draft status does not inherit from directory indexes. The `gone` and `visible` modes, Draft banner, and preview-visible override are not supported.

Octavo publishes visible files beneath the source root. It omits paths with any component beginning with `.` or `_`. If we agree to exclude particular files, use source-relative `exclude` globs. Check drafts, private notes, generators, and other files that must not be published. Excluding a directory excludes its contents.

Removing a page from navigation does not make it private. Do not assume Quarto’s `project.render` selection carries over.

**Check the converted settings**

Compare `octavo.yml` with the original configuration, including profiles, `metadata-files`, and directory `_metadata.yml` files.

Check author names and URLs, dates, categories, title banners, descriptions, social cards, and preview images. Preserve structured metadata such as author dictionaries. Do not flatten it merely to make a build succeed.

Report unsupported values as well as unknown keys. For each setting that needs manual conversion, explain the replacement or the behavior that will be lost.

**Confirm the output directory**

Octavo builds replace the output directory. That directory must not contain the sources or sit inside them, even under a hidden directory.

If `output` is missing or overlaps the sources, ask me to approve a separate destination. Do not silently relocate the site.

For sources in `docs/`, this YAML setting writes to a sibling directory:

```yaml
output: ../_site
```

YAML `output` paths are relative to `octavo.yml`. Explicit Python output paths and CLI `--output` paths are relative to the working directory.

**Update build and deployment commands**

Review pre-build and post-build hooks, render scripts, and generated assets. The standalone migrator does not port them.

Update CI commands, hosting previews, and publish directories within the agreed scope. Inspect HTML includes and external scripts before adapting them. Octavo’s `js` setting loads scripts as modules; check whether existing scripts depend on non-module behavior.

### 5. Build and run project checks

After execution is approved and the checks above are resolved, run:

```bash
octavo-build /path/to/site
```

Search for remaining `.qmd` references in generators, tests, workflows, documentation, and saved outputs. Update references that should point to converted files. Run the project’s existing tests.

### 6. Compare the built site with the Quarto copy

Compare the generated HTML, Markdown, assets, file lists, and feeds. Record whether each difference is an existing problem, an agreed change, or a regression.

Markdown copies keep the meaning of the source but not its exact spelling: expect escaped punctuation, changed blank lines, and maths written as `$\displaystyle …$`.

Serve the saved Quarto site separately from:

```bash
octavo-preview /path/to/site
```

Confirm which directory each server serves. Test the deployment subpath, not only `/`. For a site published at `username.github.io/repositoryname`, test under `/repositoryname/`. Check the site at desktop and phone widths.

Use the following checks for features present on this site.

**Navigation and links**

Compare both sides of the navbar, dropdowns, icons, footer, favicon, sidebar order, and anchors. Test images and search from both the homepage and a nested article.

Replace dropped automatic or glob-based sidebar entries with explicit links.

Where the Quarto site has no sidebar, use `sidebar: false` site-wide for a blog or on the blog directory index within a documentation site. Check which descendant pages inherit the setting.

Test historical aliases at the actual host, including extensionless URLs. For the folder form Quarto used (`x/index.html`), write an extensionless alias with a trailing slash, such as `/x/`. Markdown-copy URLs change from `.html.md` to `.md`; the migration does not create redirects. List changed URLs and agree on any redirects.

**Fonts, colors, and page layout**

First compare font families and sizes, header backgrounds, text colors, and link colors. Keep these adjustments separate from changes to columns or grids. Ask before redesigning the layout.

Prefer a small stylesheet using Octavo’s header and prose variables. Inspect the rendered HTML before adapting selectors. Quarto’s site-level CSS is not carried over automatically; page `css` still applies. CSS paths are source-root-relative without a leading `/`. Check stylesheet references on both the homepage and a nested article.

Octavo has no Bootstrap or Quarto compatibility layer. Replace markup that depends on them with site-specific classes and CSS rather than loading the old stylesheet wholesale.

Quarto’s `article` and `full` layouts, `.column-page`, and `.column-screen-inset-right` need manual replacements. Use `page-layout: custom` for hand-built pages where appropriate.

Octavo keeps Quarto’s `fig-align` on the image without applying it. Centre those images with `img[fig-align="center"] { display: block; margin-inline: auto; }`.

Compare wide content, columns, tables, callouts, collapsible blocks, title areas, light and dark themes, and mobile layouts. Check table-of-contents depth on ordinary and custom pages.

**Conditional content and embedded features**

Inspect converted `{{#html}}` / `{{#md}}` / `{{^html}}` / `{{^md}}` sections in both HTML and Markdown output. Both branches render Markdown normally.

Search for `{{<` and replace unsupported shortcodes such as `{{< include >}}` (`{{< doc >}}` and `{{< video >}}` are supported natively). Check embedded media, bibliography files, citations, footnotes, and cross-references on representative pages.

**Citations.** Octavo does not read the `bibliography` frontmatter key. For each page that sets it, remove the key and add the works the page cites as a bibliography at the end of the page, keeping their citation keys. Follow mdhtml's documentation on citations and bibliographies. Rewrite any Quarto citations that mdhtml's syntax does not support. Warn me about changed pages so I can manually review.

**Listings, drafts, and feeds**

Check listing order, author display, dates, images, and category filtering.

Listing pages show category filters in place of a table of contents and ignore `toc`. Do not add `toc: false` to a listing index for this reason: descendants inherit it and lose their tables of contents.

Verify that output files contain only pages approved for publication. Unlinked drafts must remain accessible through their HTML, Markdown, and alias URLs but absent from generated navigation, listings, category counts, sitemap, site search, and feeds. Check authored links separately: Octavo leaves links to drafts in page content unchanged. Verify that excluded files are absent.

Compare RSS entries and whether they contain full or partial articles. Test social previews using the public `site-url`. Listing thumbnails use each page's `image`, falling back to its first non-embedded body image. Social previews use the same fallback when no page or site preview image is configured. Set a page's `image` explicitly when its thumbnail and preview should use a different image. For a listing page without its own image, Quarto uses the first card thumbnail whose filename contains `preview`, `feature`, `cover` or `thumbnail` as the preview image. Octavo never takes previews from card thumbnails. Compare the migrated homepage's `og:image` with the live site's. To keep the live site's image, set `image` in `octavo.yml` to its path from the source root, such as `image: posts/flying-thumbnail.png`.

**Scripts and maths**

Test adapted HTML includes and external scripts in the browser.

Migration sets `math: dollars`. Check rendered maths and escape literal dollar signs near maths as `\$`.

### 7. Report the result before publishing

Fix differences within the agreed scope, rebuild, and repeat the affected checks. Ask before accepting a loss of behavior or extending the work.

Report:

- Changes made.
- Builds, tests, and browser checks actually run.
- Remaining differences from the Quarto site.
- Settings or features not converted.
- Decisions still needing my approval.

Keep the saved Quarto site and original configuration until I review the migration. Before proposing removal of unused Quarto files, check that no workflow still uses them. Obtain approval before publishing.

Docs: https://AnswerDotAI.github.io/octavo/migrate.md"""

# AUTOGENERATED! DO NOT EDIT! File to edit: ../nbs/04_migrate.ipynb.

# %% auto #0
__all__ = ['repl_qmd_links', 'repl_html_md_links', 'repl_content_visible', 'repl_callout_titles', 'repl_frontmatter_keys',
           'python_blocks', 'python_execution', 'repl_disabled_python', 'report_quarto_controls',
           'report_migration_risks', 'source_frontmatter', 'report_page_keys', 'migrate_nb_cells', 'migrate_md_file',
           'quarto_sidebar', 'parse_quarto_config', 'read_quarto_config', 'quarto_config', 'convert_quarto_nb',
           'migrate_quarto_source', 'migrate_quarto', 'quarto_project_cfg', 'quarto_project_config',
           'octavo_migrate_quarto']

# %% ../nbs/04_migrate.ipynb #bc4249a3
import yaml
from itertools import takewhile
from fastcore.utils import *
from fastcore.script import call_parse
from fastcore.nbio import read_nb, write_nb
from . import *
from mdhtml import blocks, rewrite

# %% ../nbs/04_migrate.ipynb #1044647d
def _qmd_moves(path):
    "Static QMD documents (without enabled `{python}` blocks) under `path`, mapped to Markdown filenames"
    path = Path(path)
    return {p:p.with_suffix('.md') for p in sorted(path.rglob('*.qmd'))
        if not any(o[0] in '._' for o in p.relative_to(path).parts)
        and not any(python_execution(p.read_text()).values())}

# %% ../nbs/04_migrate.ipynb #a561027c
def _qmd_repls(src, path, moves):
    "Old and new spellings of each moved document, as seen from `src`"
    def _rel(p, start): return os.path.relpath(p, start).replace(os.sep, '/')
    res = {}
    for old,new in moves.items():
        res[_rel(old, path)] = _rel(new, path)
        res[_rel(old, src.parent)] = _rel(new, src.parent)
    return sorted(res.items(), key=lambda o: len(o[0]), reverse=True)

def repl_qmd_links(txt, moves, src, root):
    "Rewrite relative and root-relative `.qmd` link targets to `.md`"
    for old,new in _qmd_repls(src, root, moves): txt = txt.replace(old, new)
    return txt

def repl_html_md_links(txt):
    "Rewrite Quarto `.html.md` Markdown-copy targets to Octavo's `.md`"
    return re.sub(r'\.html\.md\b', '.md', txt)

# %% ../nbs/04_migrate.ipynb #4cc19faa
_re_cv = re.compile(r'^:{3,}[^\S\r\n]*\{([^}]*\.content-visible[^}]*)\}[^\S\r\n]*\n(.*?)\n:{3,}[^\S\r\n]*$', re.MULTILINE | re.DOTALL)

def _norm_fmt(s): return 'md' if s.lower() in ('markdown', 'commonmark', 'gfm', 'md') else s.lower()

def _repl_cv_match(m):
    attrs, body = m.group(1), m.group(2).strip()
    if (mu := re.search(r'unless-format=["\']?(\w+)["\']?', attrs)): prefix, key = '^', _norm_fmt(mu.group(1))
    else:
        mw = re.search(r'when-format=["\']?(\w+)["\']?', attrs)
        prefix, key = '#', _norm_fmt(mw.group(1)) if mw else 'html'
    rem = re.sub(r'\.content-visible|\b(?:when|unless)-format=(?:"[^"]*"|\'[^\']*\'|\S+)', '', attrs).strip()
    if rem: body = f'::: {{{rem}}}\n{body}\n:::'
    return f'{{{{{prefix}{key}}}}}\n{body}\n{{{{/{key}}}}}'

def repl_content_visible(s):
    "Convert Quarto `::: {.content-visible when-format=... / unless-format=...}` to `{{#html}}` / `{{#md}}` / `{{^html}}` / `{{^md}}`"
    return _re_cv.sub(_repl_cv_match, s)

def _callout_title(node):
    attrs = dict(node.get('attrs', {}).get('pairs', ()))
    if not (title := attrs.get('title')): return None
    lines = node['source'].splitlines(keepends=True)
    if len(lines) < 2: return None
    body = ''.join(lines[1:-1])
    if re.match(r'\s*#{1,6}\s', body): return None
    first = re.sub(r'\s*\btitle=(?:"[^"]*"|\'[^\']*\'|\S+)', '', lines[0])
    return f'{first}## {title}\n\n{body}{lines[-1]}'

def repl_callout_titles(s):
    "Move Quarto callout `title=\"...\"` attributes into a leading `## Title` heading inside the callout"
    return rewrite(s, dict(panel=_callout_title))

# %% ../nbs/04_migrate.ipynb #0bbfc857
def _dump_fm(fm): return yaml.dump(fm, sort_keys=False, allow_unicode=True, width=10**9)

def repl_frontmatter_keys(s):
    "Move Quarto's `subtitle`, or a legacy `summary`, to the `description` Octavo shows, unless the page has one"
    fm,body = frontmatter(s)
    if not fm or 'description' in fm or not (old := first(k for k in ('subtitle','summary') if k in fm)): return s
    fm['description'] = fm.pop(old)
    return f'---\n{_dump_fm(fm)}---\n\n{body.lstrip(chr(10))}'

# %% ../nbs/04_migrate.ipynb #7af5ed04
def python_blocks(txt):
    "Executable Python fences with source line locations; never execute them"
    return [b for b in blocks(txt, nested=True) if b['type']=='code_block' and b.get('info')=='{python}']

def python_execution(txt, metadata=None):
    "Map original 1-based Python fence lines to whether they remain executable"
    if metadata is None: metadata = frontmatter(txt)[0]
    execute = metadata.get('execute', {})
    default = execute.get('eval') if isinstance(execute, dict) else execute
    res = {}
    for b in python_blocks(txt):
        opts = '\n'.join(o[2:] for o in takewhile(lambda o: o.startswith('#|'), b['text'].splitlines()))
        opts = yaml.safe_load(opts) or {}
        res[b['fence_start']+1] = not (isinstance(opts, dict) and opts.get('eval', default) is False)
    return res

def repl_disabled_python(txt, execution):
    "Make disabled fences display-only using the execution map"
    lines = txt.splitlines(keepends=True)
    for line,enabled in execution.items():
        if not enabled: lines[line-1] = lines[line-1].replace('{python}', 'python', 1)
    return ''.join(lines)

# %% ../nbs/04_migrate.ipynb #da5276bc
def report_quarto_controls(p, metadata):
    "Report execution and publication decisions separately from unsupported presentation keys"
    if metadata.get('draft') is True: print(f'{p}: REVIEW publication: draft page; choose exclusion or unlinked behavior before building.')
    if mode := nested_idx(metadata, 'website', 'draft-mode'):
        print(f'{p}: REVIEW publication: draft-mode={mode!r} is not preserved; exclusion is not equivalent to unlinked.')
    if any(k in metadata for k in ('execute', 'eval', 'freeze')):
        print(f'{p}: REVIEW execution: check inherited settings, cell overrides and frozen results before building.')
    if any(k in metadata for k in ('metadata-files', 'profile', 'profiles')):
        print(f'{p}: REVIEW metadata: included files and profiles are not merged; resolve execution, drafts and navigation manually.')

# %% ../nbs/04_migrate.ipynb #3437dfdc
def report_migration_risks(root, srcs):
    "Report project and ancestor configuration without reading page contents"
    configs = set(root.glob('_quarto*.yml'))
    for src in srcs:
        for folder in (src.parent, *src.parent.parents):
            if not folder.is_relative_to(root): break
            if (p := folder/'_metadata.yml').is_file(): configs.add(p)
    for p in sorted(configs):
        meta = read_quarto_config(p)
        report_quarto_controls(p, meta)
        if p.name!='_quarto.yml' and (p.name!='_metadata.yml' or any(k not in DEFAULTS for k in snake_keys(meta))):
            print(f'{p}: REVIEW inheritance: this configuration is not merged; check its affected pages before building.')

# %% ../nbs/04_migrate.ipynb #45197021
def source_frontmatter(p, source=None):
    "Frontmatter of a document or notebook, optionally using its already-read source"
    p = Path(p)
    if source is None: source = read_nb(p) if p.suffix=='.ipynb' else p.read_text()
    if p.suffix=='.ipynb': source = c.source if (c:=first(source.cells)) and c.cell_type in ('raw','markdown') else ''
    return frontmatter(source)[0]

def report_page_keys(
    p,             # Source path used in diagnostics
    extra_keys=(), # Metadata keys consumed by the calling integration
    metadata=None # Parsed metadata; otherwise read from the document
):
    "Print frontmatter keys outside Octavo's settings and `extra_keys`"
    if metadata is None: metadata = source_frontmatter(p)
    unk = unknown_keys(snake_keys(metadata), PAGE_KEYS|set(extra_keys))
    if unk: print(f"{p}: Octavo ignores {', '.join(k.replace('_','-') for k in unk)}")

# %% ../nbs/04_migrate.ipynb #2408bd77
def _apply_procs(txt, procs):
    for p in procs: txt = p(txt)
    return txt

def migrate_nb_cells(path, procs):
    "Apply `procs` to all markdown cells in a notebook in-place"
    nb,changed = read_nb(path),False
    for c in nb.cells:
        if c.cell_type != 'markdown' or not c.get('source'): continue
        new_src = _apply_procs(c.source, procs)
        if new_src != c.source: c.source,changed = new_src,True
    if changed: write_nb(nb, path)

def migrate_md_file(path, procs):
    "Apply `procs` to a Markdown, QMD or text file in-place"
    txt = path.read_text()
    new_txt = _apply_procs(txt, procs)
    if new_txt!=txt: path.write_text(new_txt)

# %% ../nbs/04_migrate.ipynb #df5569e5
def _nav_href(h):
    "Quarto link `h`, with a documentation source path changed to its published HTML page"
    if not h or '://' in h or h.startswith(('#','mailto:')): return h
    m = re.fullmatch(r'(.*?)([^/?#]+)\.(?:ipynb|qmd|md)([?#].*)?', h)
    return f'{m[1]}{page_nm(m[2])}.html{m[3] or ""}' if m else h

def _nav_item(item):
    res = {'text': item['text']}
    if 'menu' in item: res['children'] = [{'text': m['text'], 'href': _nav_href(m['href'])} for m in item['menu'] if 'href' in m]
    elif 'href' in item: res['href'] = _nav_href(item['href'])
    return res

# %% ../nbs/04_migrate.ipynb #91c53b99
_ICON_MAP = {'twitter':'x', 'twitter-x':'x'}
_ICON_LABELS = {'github':'GitHub', 'rss':'RSS'}

def _tool_item(item):
    "An octavo `tools` entry from a Quarto icon link, or None where octavo has no such icon"
    from octavo.theme import ICONS
    ico = _ICON_MAP.get(item['icon'], item['icon'])
    if ico not in ICONS: return None
    return {'icon': ico, 'href': _nav_href(item['href']), 'label': item.get('aria-label') or item.get('text') or _ICON_LABELS.get(ico, ico.title())}

# %% ../nbs/04_migrate.ipynb #b7d66624
def _octavo_nav(nbs_path, qy, ny):
    "Convert Quarto navbar settings into Octavo navigation links, logo, and icon tools"
    cfg = {}
    def _nav(k, default=None):
        for d in (ny, qy):
            nb = nested_idx(d, 'website', 'navbar')
            if isinstance(nb, dict) and k in nb and nb[k] is not None: return nb[k]
        return default
    if logo := _nav('logo'): cfg['logo'] = logo
    if _nav('title') is False: cfg['show-title'] = False
    if nav_left := _nav('left', []): cfg['nav-links'] = [_nav_item(o) for o in nav_left if 'text' in o and ('href' in o or 'menu' in o)]
    links = L(_nav('right', [])+_nav('tools', [])).filter(lambda o: 'icon' in o and 'href' in o)
    tools = links.map(_tool_item)
    for o,t in zip(links,tools):
        if t is None: print(f"{nbs_path/'octavo.yml'}: dropped tool icon {o['icon']!r} ({o['href']}): not bundled by octavo. Add it back with `icon: <path-or-url>` to your own SVG.")
    if (tools := tools.filter()): cfg['tools'] = list(tools)
    return cfg

# %% ../nbs/04_migrate.ipynb #24982b3d
def _sidebar_item(o, drop):
    "An Octavo `sidebar-links` item from Quarto sidebar entry `o`; `drop` reports entries without an equivalent"
    if isinstance(o, str): o = dict(href=o)
    res = {}
    if (text := o.get('section') or o.get('text')) == '---': return None
    if text: res['text'] = text
    if href := o.get('href'):
        if href=='auto' or '*' in href: return drop(href)
        res['href'] = _nav_href(href)
    if 'contents' in o: res['children'] = [i for c in listify(o['contents']) if (i := _sidebar_item(c, drop))]
    return res or None

def quarto_sidebar(sb, path):
    "Convert Quarto sidebar settings; use `path` to identify reported omissions"
    if not isinstance(sb, dict):
        print(f'{path}: not converted: Octavo supports one sidebar. Set `sidebar-links` in octavo.yml by hand.')
        return {}
    def drop(h): print(f'{path}: dropped sidebar entry {h!r}: Octavo has no equivalent. List those pages explicitly.')
    links = [i for o in listify(sb.get('contents')) if (i := _sidebar_item(o, drop))]
    return {'sidebar-links': links} if links else {}

# %% ../nbs/04_migrate.ipynb #63dd2d1a
_WEBSITE_KEYS = ('title', 'site-url', 'favicon', 'description', 'open-graph', 'twitter-card', 'image')
_HTML_KEYS = ('toc', 'toc-depth')

def parse_quarto_config(text:str, path:str='_quarto.yml'):
    "Parse Quarto YAML `text` into a mapping; empty text gives empty settings"
    settings = yaml.safe_load(text)
    if settings is not None and not isinstance(settings, dict): raise ValueError(f'{path} must contain a YAML mapping')
    return settings or {}

def read_quarto_config(path):
    "Read a Quarto YAML mapping; missing or empty files give empty settings"
    path = Path(path)
    return parse_quarto_config(path.read_text(), path) if path.exists() else {}

def quarto_config(qy, root, overrides=None):
    "Convert parsed Quarto settings and optional overlay, reporting omissions under `root`"
    root,ny = Path(root).resolve(),overrides or {}
    ws = {**(qy.get('website') or {}), **(ny.get('website') or {})}
    html = nested_idx(qy, 'format', 'html') or {}
    # Quarto reads `$…$` as inline maths, and Octavo does only with this setting.
    cfg = {'math': 'dollars'}
    cfg |= {k:ws[k] for k in _WEBSITE_KEYS if ws.get(k)} | {k:html[k] for k in _HTML_KEYS if k in html}
    if 'site-url' in cfg: cfg['site-url'] = cfg['site-url'].rstrip('/')
    cfg |= _octavo_nav(root, qy, ny)
    drop = [f'website.{k}' for k in ws if k not in (*_WEBSITE_KEYS, 'navbar', 'sidebar')] + [f'format.html.{k}' for k in html if k not in _HTML_KEYS]
    drop += [k.replace('_','-') for k in unknown_keys(snake_keys(cfg), SITE_KEYS)]
    if drop: print(f"{root}: Octavo migration does not convert {', '.join(drop)}")
    return cfg

# %% ../nbs/04_migrate.ipynb #4a465c94
def _convert_markdown(txt, procs, metadata, src, loc=''):
    execution = python_execution(txt, metadata)
    for line,enabled in execution.items():
        if enabled: print(f'{src}:{line}{loc}: REVIEW execution: Python block remains executable; approve before building.')
    return _apply_procs(repl_disabled_python(txt, execution), procs)

def convert_quarto_nb(nb, procs, path='notebook.ipynb', metadata=None):
    "Convert raw frontmatter and Markdown cells of `nb` in place, returning whether any cell changed"
    if metadata is None: metadata = source_frontmatter(path, nb)
    c = first(nb.cells)
    changed = bool(c and c.cell_type=='raw' and c.source.startswith('---'))
    if changed:
        c.cell_type = 'markdown'
        print(f'{path}: converted raw frontmatter cell to Markdown')
    convert = partial(_convert_markdown, procs=procs, metadata=metadata, src=path)
    for i,c in enumerate(c for c in nb.cells if c.cell_type=='markdown'):
        new = convert(c.source, loc=f' (Markdown cell {i+1})')
        if new != c.source: c.source,changed = new,True
    return changed

def migrate_quarto_source(path, procs, extra_keys=(), dest=None):
    "Convert one document or notebook and report risks using the same loaded source"
    source = read_nb(path) if path.suffix=='.ipynb' else path.read_text()
    metadata = source_frontmatter(path, source)
    report_quarto_controls(path, metadata)
    if path.suffix=='.ipynb':
        if convert_quarto_nb(source, procs, path, metadata): write_nb(source, path)
    else:
        new = _convert_markdown(source, procs, metadata, path)
        if new != source: path.write_text(new)
        source = new
    report_page_keys(dest or path, extra_keys, metadata=source_frontmatter(path, source))

# %% ../nbs/04_migrate.ipynb #291ef7a5
def migrate_quarto(
    path,          # Source directory
    config,        # Callable taking the source directory and returning Octavo settings
    extra_keys=(),  # Page metadata keys consumed by the calling integration
    extra_moves=None # Additional source-to-destination Path pairs; supplied relative paths include `path`
):
    "Convert sources in place, create missing configuration, and return the rename mapping"
    path = Path(path).expanduser()
    if not path.is_dir(): raise NotADirectoryError(path)
    moves = _qmd_moves(path) | (extra_moves or {})
    for new in moves.values():
        if new.exists(): raise FileExistsError(f'Cannot rename to existing file: {new}')
    qy = path/'_quarto.yml'
    if (path/CFG_FILE).exists(): read_cfg(path)
    elif not qy.is_file(): raise FileNotFoundError(qy)
    cfg = config(path) if qy.exists() and not (path/CFG_FILE).exists() else None

    files = source_files(path).map(lambda o: path/o)
    srcs = files.filter(lambda p: p.suffix in ('.ipynb','.qmd','.md','.txt'))
    report_migration_risks(path, srcs)
    for src in srcs:
        procs = [partial(repl_qmd_links, moves=moves, src=src, root=path), repl_html_md_links]
        if src.suffix=='.txt': migrate_md_file(src, procs)
        else: migrate_quarto_source(src, procs+[repl_content_visible, repl_callout_titles, repl_frontmatter_keys], extra_keys, moves.get(src))

    for old,new in moves.items(): old.rename(new)

    if cfg: (path/CFG_FILE).write_text(yaml.dump(cfg, sort_keys=False))
    return moves

# %% ../nbs/04_migrate.ipynb #d3182919
def quarto_project_cfg(qy, root='.'):
    "Convert parsed Quarto settings `qy` into Octavo settings, output directory and sidebar"
    root = Path(root)
    cfg = quarto_config(qy, root)
    if out := nested_idx(qy, 'project', 'output-dir'): cfg['output'] = out
    sb = nested_idx(qy, 'website', 'sidebar')
    cfg['sidebar'] = sb is not None and sb is not False
    if cfg['sidebar']: cfg |= quarto_sidebar(sb, root/'_quarto.yml')
    return cfg

def quarto_project_config(root):
    "Convert a source-root Quarto project's settings, output directory and sidebar"
    root = Path(root)
    return quarto_project_cfg(read_quarto_config(root/'_quarto.yml'), root)

# %% ../nbs/04_migrate.ipynb #e4e2d2c3
@call_parse(pos=['path'])
def octavo_migrate_quarto(
    path:str='.' # Source directory containing `_quarto.yml` or `octavo.yml`
):
    "Convert a Quarto project to Octavo in place; commit or back up first"
    moves = migrate_quarto(Path(path).expanduser().resolve(), quarto_project_config)
    for old,new in moves.items(): print(f'{old} -> {new}')
