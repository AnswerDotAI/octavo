r"""Convert Quarto sources and settings for Octavo

`octavo-migrate-quarto` converts a source-root Quarto project in place. Read the migration instructions below before running it. For nbdev projects, use nbdev's migration instructions and `nbdev-migrate-octavo`.

Python callers use `migrate_quarto` with a configuration callback. `quarto_project_config` handles source-root projects; integrations supply their own callback and any extra accepted page keys. Octavo does not read nbdev project configuration.

## Migration instructions (share this with your AI)

Help me migrate this Quarto site to Octavo. Start with a read-only assessment. Propose a short plan and ask for approval before changing sources, executing project code, or accepting any loss of behavior. Use `nbdev-migrate-octavo` for an nbdev project instead of the standalone command.

Read `_quarto.yml`, its profiles and included metadata, directory `_metadata.yml` files, page frontmatter, build scripts and deployment workflows. Identify the source root, output directory, public URL and deployment subpath. Inventory the features this site actually uses. The command's warnings are not a complete compatibility assessment: supported key names can still have unsupported values or different behavior.

Before conversion, commit or back up all inputs, including needed untracked files. Preserve the complete rendered Quarto site outside both the source tree and output directory, including assets, search files and feeds. If a baseline build is needed, inspect its execution settings and ask before running project code. Record pre-existing build failures. Migration edits sources in place without rollback; retaining `_quarto.yml` does not make the converted sources Quarto-compatible.

After approval, run `octavo-migrate-quarto` from the source root, or `octavo-migrate-quarto /path/to/site`. Keep its output and review the diff. It renames `.qmd` documents to `.md`, updates source links and `.html.md` links, converts conditional block markers, and moves `subtitle` or legacy `summary` to `description` when no description exists. Notebook code and saved outputs are retained. It creates missing `octavo.yml` from the root `_quarto.yml`, preserving explicit Quarto output settings and leaving `output` unset otherwise. Sidebar navigation is disabled when no Quarto sidebar is configured. Explicit sidebar entries are converted. Existing Octavo configuration is preserved. It does not migrate Python render scripts or merge profiles and included configuration.

Turn the assessment and `REVIEW` diagnostics into a short, site-specific list of affected files, proposed changes and decisions. Resolve execution and publication risks before the first Octavo build:

- **Execution.** Inventory executable code fences and notebooks, plus `execute`, `eval`, `freeze` and cache settings at every level. Octavo runs Markdown `{python}` blocks at build time and displays their output rather than their source. The migrator converts explicit document/cell `eval: false` Python fences to display-only fences. It does not resolve inherited execution settings or reproduce frozen results. Review every `REVIEW execution` location before building, including remaining executable blocks and cell overrides. Do not treat successful conversion as permission to execute. Propose how each disabled or frozen example will retain its published result without unexpectedly executing code.
- **Publication scope and drafts.** List each draft and its effective draft mode. Ask whether it should be excluded or remain directly accessible but unlinked; these are different behaviors. The migrator reports drafts but does not choose for you. Inspect `draft`, `draft-mode`, `project.render`, resource declarations and exclusions. Octavo's visible-file discovery differs from Quarto's publication selection. Octavo publishes visible files beneath the source directory; paths with a component starting with `.` or `_` are omitted. Use `exclude` globs relative to that directory for private notes, drafts, generators and other non-public files. Matching a directory excludes its contents. Verify the output list, listings, search and feeds before publishing; a hidden navigation link is not a privacy control.
- **Configuration and metadata.** Compare the old settings with `octavo.yml`, including settings inherited from profiles and `_metadata.yml`. Check author dictionaries and URLs, dates, categories, title banners, descriptions, social cards and preview images. Do not flatten structured metadata merely to make the build succeed. Report unsupported values as well as unknown keys.
- **Output and deployment.** Check the resolved `output` destination before building: the build replaces it. Sources and output must not overlap in either direction, even for hidden output directories. If `output` is unset or the preserved Quarto destination overlaps, agree on a separate destination before building. Do not silently relocate it. For example, sources in `docs/` can use `output: ../_site`. YAML output is relative to `octavo.yml`. Explicit Python output arguments and CLI `--output` are relative to the working directory. Update CI, hosting previews and publish directories after approval. Review pre/post-build hooks and generated assets; the standalone command does not port them.

Review content and presentation against the baseline:

- **Styles and layout.** First compare font family and size, header background, text colors and link colors against the baseline. Prefer a small site stylesheet using Octavo's existing header and prose variables. Use source-root-relative paths for site `css`, without a leading `/`, and verify the generated references on both the homepage and a nested article. Inspect Octavo's rendered HTML before adapting CSS. Keep typography/palette changes separate from grid changes and category repositioning; ask before expanding the scope. It has no Bootstrap or Quarto compatibility layer. Replace Bootstrap-dependent markup with site-specific classes and CSS rather than enabling the old stylesheet wholesale. Site-level Quarto CSS is not automatically carried over; page `css` still applies. Check columns, wide content, tables, callouts, collapsible blocks, light/dark themes, title areas and mobile layouts. Quarto's `article` and `full` layouts and classes such as `.column-page` and `.column-screen-inset-right` need manual CSS replacements. Octavo supports `page-layout: custom` for hand-built pages. Compare table-of-contents depth on ordinary and custom pages.
- **Conditional content and shortcodes.** Inspect every `when-format` and `unless-format` conversion in HTML and Markdown. Exclusion conditions are not reliably preserved, and Markdown bodies inside HTML-only blocks need manual conversion; use a raw `{=html}` block where appropriate and inspect the result. Search for `{{<` and replace unsupported include/video shortcodes deliberately. Check embedded media, bibliography files, citations, footnotes and cross-references on representative pages.
- **Navigation and public URLs.** Compare left and right navbar links, dropdowns, icons, footer, favicon, sidebar order, anchors and search results. Do not introduce a documentation sidebar where the baseline has none. Use `sidebar: false` site-wide for a blog, or on its directory index for a blog inside a documentation site. Verify which descendants inherit it. Add explicit links for dropped automatic/glob sidebar entries. Test historical aliases at the actual host, including extensionless paths. Markdown-copy URLs change from `.html.md` to `.md` without automatic redirects. Report URL changes and agree on redirect handling.
- **Listings and feeds.** If the listing TOC repeats every post, propose `toc: false` on that index. Index settings are inherited: restore `toc: true` on articles or their directory index if their heading TOCs should remain. Check category filtering separately from where the controls appear; repositioning is a layout decision. Check ordering, categories, author display, dates, drafts and image selection. Compare RSS entries and full versus partial content. Test social previews with the public `site-url` and explicit page images; do not assume Octavo selects the first image from page content.
- **Scripts and maths.** Review HTML includes and external scripts. Use Octavo's `js` setting where suitable; it loads module scripts, which can change script behavior. Migration sets `math: dollars`; check maths and escape literal dollars near maths as `\$`.
- **Remaining references.** Search the whole project for `.qmd`, including generators, tests, workflows, contributor instructions and stored notebook outputs. Mechanical replacement is textual, not link-aware. Inspect changes to examples and other text as well as actual links. Run the full project test suite after updating paths and globs; verify that tests still find their documentation inputs. Regenerate saved notebook outputs that contain old links.

After approving the remaining edits and execution plan, build with `octavo-build /path/to/site`. Compare HTML, Markdown, assets, file lists and feeds with the baseline. Separate pre-existing failures, agreed changes and regressions. A successful build alone is not acceptance.

Serve the baseline separately from `octavo-preview /path/to/site`. Verify their document roots and test the actual deployment subpath, not only `/`. At desktop and phone widths, test menus, anchors, images, search from the homepage and nested pages, and the optional features found in the assessment.

Report the changes, checks actually run, unresolved differences, omitted settings and decisions I need to make. Keep the original configuration and baseline until I review the migration. Only then remove unused Quarto configuration and support files, after checking that no remaining workflow uses them. Do not publish without approval.

Docs: https://AnswerDotAI.github.io/octavo/migrate.html.md"""

# AUTOGENERATED! DO NOT EDIT! File to edit: ../nbs/04_migrate.ipynb.

# %% auto #0
__all__ = ['repl_qmd_links', 'repl_html_md_links', 'repl_content_visible', 'repl_frontmatter_keys', 'python_blocks',
           'python_execution', 'repl_disabled_python', 'report_quarto_controls', 'report_migration_risks',
           'source_frontmatter', 'report_page_keys', 'migrate_nb_cells', 'migrate_md_file', 'quarto_sidebar',
           'read_quarto_config', 'quarto_config', 'migrate_quarto_source', 'migrate_quarto', 'quarto_project_config',
           'octavo_migrate_quarto']

# %% ../nbs/04_migrate.ipynb #bc4249a3
import yaml
from itertools import takewhile
from fastcore.utils import *
from fastcore.script import call_parse
from fastcore.nbio import read_nb, write_nb
from . import *
from mdhtml import blocks

# %% ../nbs/04_migrate.ipynb #1044647d
def _qmd_moves(path):
    "QMD documents under `path`, mapped to Markdown filenames"
    path = Path(path)
    return {p:p.with_suffix('.md') for p in sorted(path.rglob('*.qmd'))
        if not any(o[0] in '._' for o in p.relative_to(path).parts)}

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

def _repl_cv_match(m):
    attrs,body = m.group(1),m.group(2).strip()
    m_fmt = re.search(r'when-format=["\']?(\w+)["\']?', attrs)
    fmt = m_fmt.group(1).lower() if m_fmt else 'html'
    target = 'md' if fmt in ('markdown', 'commonmark', 'md') else fmt
    if target=='html':
        if (m_style := re.search(r'style=["\']([^"\']+)["\']', attrs)):
            body = f'<div style="{m_style.group(1)}">\n{body}\n</div>'
    return f'```{{={target}}}\n{body}\n```'

def repl_content_visible(s):
    "Convert Quarto `::: {.content-visible when-format=...}` to ````{=md}```` / ````{=html}````"
    return _re_cv.sub(_repl_cv_match, s)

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
        if p.name!='_quarto.yml':
            print(f'{p}: REVIEW inheritance: this configuration is not merged; check its affected pages before building.')

# %% ../nbs/04_migrate.ipynb #45197021
def source_frontmatter(p, source=None):
    "Frontmatter of a document or notebook, optionally using its already-read source"
    p = Path(p)
    if source is None: source = read_nb(p) if p.suffix=='.ipynb' else p.read_text()
    if p.suffix=='.ipynb':
        source = first(c.source for c in source.cells if c.cell_type in ('markdown','raw') and c.source.startswith('---')) or ''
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
    "Convert Quarto navbar settings into Octavo navigation links and icon tools"
    cfg = {}
    def _nav(k): return nested_idx(qy,'website','navbar',k) or nested_idx(ny,'website','navbar',k) or []
    if nav_left := _nav('left'): cfg['nav-links'] = [_nav_item(o) for o in nav_left if 'text' in o and ('href' in o or 'menu' in o)]
    links = L(_nav('right')+_nav('tools')).filter(lambda o: 'icon' in o and 'href' in o)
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
_WEBSITE_KEYS = ('title', 'site-url', 'favicon', 'description', 'open-graph', 'twitter-card')
_HTML_KEYS = ('toc', 'toc-depth')

def read_quarto_config(path):
    "Read a Quarto YAML mapping; missing or empty files give empty settings"
    path = Path(path)
    settings = yaml.safe_load(path.read_text()) if path.exists() else {}
    if settings is not None and not isinstance(settings, dict): raise ValueError(f'{path} must contain a YAML mapping')
    return settings or {}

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
    if drop: print(f"{root}: Octavo has no equivalent for {', '.join(drop)}")
    return cfg

# %% ../nbs/04_migrate.ipynb #4a465c94
def _convert_markdown(txt, procs, metadata, src, loc=''):
    execution = python_execution(txt, metadata)
    for line,enabled in execution.items():
        if enabled: print(f'{src}:{line}{loc}: REVIEW execution: Python block remains executable; approve before building.')
    return _apply_procs(repl_disabled_python(txt, execution), procs)

def migrate_quarto_source(path, procs, extra_keys=(), dest=None):
    "Convert one document or notebook and report risks using the same loaded source"
    source = read_nb(path) if path.suffix=='.ipynb' else path.read_text()
    metadata = source_frontmatter(path, source)
    report_quarto_controls(path, metadata)
    convert = partial(_convert_markdown, procs=procs, metadata=metadata, src=path)
    if path.suffix=='.ipynb':
        changed = False
        for i,c in enumerate(c for c in source.cells if c.cell_type=='markdown'):
            new = convert(c.source, loc=f' (Markdown cell {i+1})')
            if new != c.source: c.source,changed = new,True
        if changed: write_nb(source, path)
    else:
        new = convert(source)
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
        else: migrate_quarto_source(src, procs+[repl_content_visible, repl_frontmatter_keys], extra_keys, moves.get(src))

    for old,new in moves.items(): old.rename(new)

    if cfg: (path/CFG_FILE).write_text(yaml.dump(cfg, sort_keys=False))
    return moves

# %% ../nbs/04_migrate.ipynb #d3182919
def quarto_project_config(root):
    "Convert a source-root Quarto project's settings, output directory and sidebar"
    root = Path(root)
    qy = read_quarto_config(root/'_quarto.yml')
    cfg = quarto_config(qy, root)
    if out := nested_idx(qy, 'project', 'output-dir'): cfg['output'] = out
    sb = nested_idx(qy, 'website', 'sidebar')
    cfg['sidebar'] = sb is not None and sb is not False
    if cfg['sidebar']: cfg |= quarto_sidebar(sb, root/'_quarto.yml')
    return cfg

# %% ../nbs/04_migrate.ipynb #e4e2d2c3
@call_parse(pos=['path'])
def octavo_migrate_quarto(
    path:str='.' # Source directory containing `_quarto.yml` or `octavo.yml`
):
    "Convert a Quarto project to Octavo in place; commit or back up first"
    moves = migrate_quarto(Path(path).expanduser().resolve(), quarto_project_config)
    for old,new in moves.items(): print(f'{old} -> {new}')
