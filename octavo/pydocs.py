r"""Render Python modules, `{{< doc ... >}}` shortcodes, and `pyproject.toml` site defaults for Octavo.

Use `render_mod` or `mod_page` to turn a Python module's docstring, `# - key: val` frontmatter comments, top-level Markdown strings, and public classes/callables into Markdown in AST definition order. Use `expand_docs` to expand `{{< doc sym [level=N] >}}` shortcodes in hand-written `.md` or `.qmd` pages, and `pkg_pages` to discover uncovered public modules in a package for automatic API documentation.

```{python}
py_frontmatter('"Mod."\n# - order: 6\n# - title: Python docs\nx = 1\n')
```
"""
# - order: 6
# - title: Python module docs

import ast, functools, importlib, inspect, shlex, subprocess, types, yaml
from pathlib import Path
from urllib.parse import urlsplit

from fastcore.utils import *
from fastcore.basics import _clsmethod
from fastcore.docments import MarkdownRenderer, split_first_para
from mdhtml import rewrite
from fastcore.project import find_pkg_path as _fc_find_pkg_path
from pyskills.core import _first_para, _is_own, has_public_api, mod_items, pkg_mods
from .core import _prep_code
from .pages import page_nm

__all__ = [
    'DocRenderer', 'py_frontmatter', 'py_fences', 'clean_doc_md',
    'render_mod', 'mod_page', 'expand_docs', 'pkg_pages', 'pkg_mod_urls', 'project_defaults', 'docs_base_url',
]

_RE_DOC = re.compile(r'\{\{<\s*doc\s+([\w.]+)(?:\s+level=(\d+))?\s*>\}\}')
_RE_FENCE_OPEN = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')
_RE_PY_FENCE = re.compile(r'^\{python(?:\b.*)?\}$')
_RE_ATX = re.compile(r'^ {0,3}(#{1,6})\s+\S')


"""## Frontmatter and `{python}` fences

Extract `# - key: val` module metadata and prepare ```` ```{python} ```` blocks for static documentation rendering.
"""


def py_frontmatter(
    src: str, # Python module source text
) -> dict: # Parsed YAML dict from leading `# - key: val` comments after the module docstring
    """Parse `# - key: val` frontmatter comments immediately after a module's docstring.

    ```{python}
    assert py_frontmatter('"Doc."\n# - order: 2\n# - title: Core\n') == {'order': 2, 'title': 'Core'}
    assert py_frontmatter('x = 1\n') == {}
    ```
    """
    try: body = ast.parse(src).body
    except SyntaxError: return {}
    b0 = body[0] if body else None
    has_doc = isinstance(b0, ast.Expr) and isinstance(b0.value, ast.Constant) and isinstance(b0.value.value, str)
    start, kvs = b0.end_lineno if has_doc else 0, []
    for ln in src.splitlines()[start:]:
        st = ln.strip()
        if not st: continue
        if (mt := re.match(r'^#\s*-\s+([^:\s]+)\s*:\s*(\S.*)$', st)): kvs.append(f'{mt.group(1)}: {mt.group(2)}')
        else: break
    if not kvs: return {}
    try: return frontmatter('---\n' + '\n'.join(kvs) + '\n---\n')[0]
    except yaml.YAMLError as e:
        warn(f'Failed to create YAML dict for:\n{kvs}\n\n{e}\n')
        return {}


def _parse_fence(lines: list[str]) -> tuple[str, str, str]:
    m = _RE_FENCE_OPEN.match(lines[0])
    tok, info = (m.group(1), m.group(2).strip()) if m else ('```', '')
    closed = len(lines) > 1 and bool(re.match(rf'^ {{0,3}}{re.escape(tok[0])}{{{len(tok)},}}\s*$', lines[-1]))
    return tok, info, '\n'.join(lines[1:-1] if closed else lines[1:])


def py_fences(
    txt: str, # Markdown or docstring text to scan
) -> list[tuple[str, int]]: # `(code, line_offset)` pairs for each top-level `{python}` fence (`line_offset` is 0-based body start in `txt`)
    """Extract executable `{python}` fenced code blocks and their 0-based body line offsets from Markdown `txt`.

    ```{python}
    assert py_fences('Hi\n\n```{python}\nx = 1\n```\n') == [('x = 1', 3)]
    ```
    """
    res = []
    for b in md_blocks(txt):
        if b.kind != 'fence': continue
        _, info, body = _parse_fence(b.lines)
        if _RE_PY_FENCE.match(info): res.append((body, b.start + 1))
    return res


def clean_doc_md(
    txt: str, # Markdown or rendered docstring text
) -> str: # Text with hidden `{python}` blocks dropped, `#| ` directives stripped, and `{python}` rendered as `python`
    """Prepare Markdown `txt` with `{python}` fences for static docs, dropping `#| hide` blocks and stripping `#| ` directives.

    ```{python}
    src = 'Intro\n\n```{python}\n#| hide\nx = 1\n```\n\n```{python}\n#| eval: false\ny = 2\n```\n'
    assert clean_doc_md(src) == 'Intro\n\n```python\ny = 2\n```'
    ```
    """
    if '{python' not in txt: return txt
    return re.sub(r'\n{3,}', '\n\n', rewrite(txt, dict(code_block=_prep_code))).strip()


"""## Rendering modules and shortcodes

Turn Python modules and `{{< doc ... >}}` shortcodes into Markdown pages with YAML frontmatter.
"""


class DocRenderer(MarkdownRenderer):
    "Markdown renderer for `expand_docs` and `render_mod` with a heading."
    def _repr_markdown_(self):
        name = self.nm.replace("__", r"\_\_")
        return f'{"#"*self.title_level} {name}\n\n{super()._repr_markdown_()}'


def _import_sym(name: str):
    parts = name.split('.')
    for i in range(len(parts), 0, -1):
        mod_nm = '.'.join(parts[:i])
        try:
            obj = importlib.import_module(mod_nm)
            for a in parts[i:]: obj = getattr(obj, a)
            return obj
        except ModuleNotFoundError as e:
            if e.name and not mod_nm.startswith(e.name): raise
        except (ImportError, AttributeError): pass
    raise ImportError(f"Cannot resolve symbol: {name}")


def _render_one(obj, level: int, renderer) -> str:
    r = renderer(obj, title_level=level)
    return clean_doc_md(r._repr_markdown_() if hasattr(r, '_repr_markdown_') else str(r))


def _mod_names(mod) -> list[str]:
    if (names := getattr(mod, '__all__', None)) is not None: return list(names)
    return [n for n in vars(mod) if not n.startswith('_') and _is_own(mod, n)]


def _cls_members(cls) -> list:
    res = []
    for n, raw in vars(cls).items():
        if n.startswith('_'): continue
        if isinstance(raw, property) or inspect.isgetsetdescriptor(raw) or inspect.ismemberdescriptor(raw): res.append(raw)
        elif isinstance(raw, functools.cached_property): res.append(raw.func)
        elif isinstance(raw, (classmethod, _clsmethod, types.ClassMethodDescriptorType)): res.append(getattr(cls, n))
        elif isinstance(raw, staticmethod): res.append(raw.__func__)
        elif inspect.isfunction(raw) or isinstance(raw, (types.MethodDescriptorType, types.BuiltinFunctionType)): res.append(raw)
    return res


def _member_name(m) -> str | None: return getattr(m, '__name__', None) or getattr(getattr(m, 'fget', None), '__name__', None)


def _last_heading_level(txt: str) -> int | None:
    lvls = [len(m.group(1)) for b in md_blocks(txt) if b.kind == 'block' for l in b.lines if (m := _RE_ATX.match(l))]
    return lvls[-1] if lvls else None


def render_mod(
    mod: types.ModuleType, # Imported Python module to document
    level: int = 2, # Base heading level for top-level symbols (class methods use `sym_level + 1`)
    renderer=DocRenderer, # Renderer class or callable taking `(sym, title_level=level)`
    skip_first: bool = False, # Omit paragraph 1 of the module docstring (when already in YAML `description:`)
    src: str = None, # Optional module source text (defaults to reading `mod.__file__`)
) -> str:
    "Render a module's docstring, top-level Markdown strings, and public classes/callables in definition order."
    parts, sym_level = [], level
    if doc_txt := inspect.cleandoc(mod.__doc__ or '').strip():
        body = clean_doc_md(split_first_para(doc_txt)[1].strip() if skip_first else doc_txt)
        if body: parts.append(body)
    for kind, *rest in mod_items(mod, _mod_names(mod), src=src):
        if kind == 'md':
            txt = clean_doc_md(rest[0])
            if txt: parts.append(txt)
            if (hl := _last_heading_level(txt)) is not None: sym_level = max(level, min(6, hl + 1))
        else:
            _, obj = rest
            if isinstance(obj, types.ModuleType) or not (isinstance(obj, type) or callable(obj)): continue
            parts.append(_render_one(obj, sym_level, renderer))
            if isinstance(obj, type):
                for m in _cls_members(obj): parts.append(_render_one(m, min(6, sym_level + 1), renderer))
    return '\n\n'.join(parts)


def mod_page(
    mod_nm: str, # Dotted module name to import and render
    path: str | Path = None, # Optional `.py` path (defaults to `mod.__file__`)
    level: int = 2, # Heading level for top-level module symbols (class methods use `level + 1`)
    renderer=DocRenderer, # Renderer class or callable taking `(sym, title_level=level)`
) -> str:
    "Render a standalone Markdown page (YAML frontmatter + module docs) for `mod_nm`."
    mod = importlib.import_module(mod_nm)
    py = Path(path) if path else (Path(mod.__file__) if getattr(mod, '__file__', None) else None)
    src = py.read_text(encoding='utf-8') if py and py.is_file() else None
    raw_meta = py_frontmatter(src) if src else {}
    has_desc = 'description' in raw_meta
    title = str(raw_meta.get('title') or (py.stem if py and py.stem != '__init__' else mod_nm.rsplit('.', 1)[-1]))
    desc = str(raw_meta.get('description') or (_first_para(mod.__doc__) if mod.__doc__ else ''))
    fm = {'title': title}
    if desc: fm['description'] = desc
    for k, v in raw_meta.items():
        if k not in ('title', 'description', 'publish'): fm[k] = v
    head = f'---\n{yaml.safe_dump(fm, sort_keys=False, allow_unicode=True)}---\n'
    body = render_mod(mod, level=level, renderer=renderer, skip_first=bool(desc) and not has_desc, src=src)
    return f'{head}\n{body}\n' if body else head


def expand_docs(
    text: str, # Markdown or Quarto source text
    renderer=DocRenderer, # Renderer class or callable taking `(sym, title_level=level)`
) -> str:
    "Expand `{{< doc sym [level=N] >}}` shortcodes in `text`, skipping code blocks and inline code."
    if '{{<' not in text: return text
    fm, body = frontmatter(text)
    pre, mod = text[:len(text) - len(body)], fm.get('module')
    def _sub(m):
        sym, obj = m.group(1), None
        if mod:
            try: obj = _import_sym(f'{mod}.{sym}')
            except ModuleNotFoundError: raise
            except ImportError: pass
        if obj is None: obj = _import_sym(sym)
        if isinstance(obj, types.ModuleType): return render_mod(obj, level=int(m.group(2) or 2), renderer=renderer)
        return _render_one(obj, int(m.group(2) or 3), renderer)
    return pre + md_sub(_RE_DOC, _sub, body)


"""## Package discovery and `pyproject.toml` defaults

Discover uncovered hand-written `.py` modules, determine their sidebar placement (`api/` vs root for flat `nbdev` projects), and derive site defaults from `pyproject.toml`.
"""


def _is_nbdev(data: dict) -> bool: return 'nbdev' in ((data or {}).get('tool') or {})


def _find_pkg(root: Path, data: dict = None) -> Path:
    data = data or {}
    pkg = nested_idx(data, 'tool', 'octavo', 'package') or nested_idx(data, 'tool', 'fastship', 'package') or nested_idx(data, 'tool', 'nbdev', 'lib_path')
    return _fc_find_pkg_path(root, data, pkg=pkg)


def _git_cmd(cmd: str, default: str = '', path: Path = None) -> str:
    try:
        r = subprocess.run(['git', *shlex.split(cmd)], cwd=path, capture_output=True, text=True, check=True)
        return r.stdout.strip() or default
    except Exception: return default


def _parse_repo(repo: str = None, path: Path = None) -> tuple[str | None, str | None]:
    if repo and '/' in repo: return tuple(repo.split('/', 1))
    try: g_owner, g_repo = repo_details(_git_cmd('config --get remote.origin.url', path=path))
    except Exception: g_owner = g_repo = None
    return g_owner, repo or g_repo


def _urls(data: dict) -> dict[str, str]:
    return {k.lower(): v.strip() for k, v in (nested_idx(data, 'project', 'urls') or {}).items() if isinstance(v, str)}


def _repo_slug(root: Path, data: dict) -> tuple[str | None, str | None]:
    urls = _urls(data)
    for k in ('repository', 'source', 'homepage'):
        if 'github.com/' in (u := urls.get(k, '')):
            try:
                if all(slug := repo_details(u.rstrip('/'))): return tuple(slug)
            except Exception: pass
    return _parse_repo(path=root)


def _repo_branch(root: Path, data: dict) -> str:
    return nested_idx(data, 'tool', 'nbdev', 'branch') or nested_idx(data, 'tool', 'fastship', 'branch') or _git_cmd('branch --show-current', 'main', path=root) or 'main'


def _repo_blob_base(root: Path, data: dict) -> str:
    owner, repo = _repo_slug(root, data)
    return f'https://github.com/{owner}/{repo}/blob/{_repo_branch(root, data)}/' if owner and repo else ''


def docs_base_url(
    root: str | Path, # Project root directory
    data: dict = None, # Parsed `pyproject.toml` mapping (read from `root` when omitted)
) -> str: # Published docs base URL ending with `/`, or `""` when unknown
    "Return the published docs base URL from `[project.urls].Documentation` or the GitHub Pages URL inferred from the repo slug."
    root = Path(root).expanduser().resolve()
    if data is None: data = (root/'pyproject.toml').read_toml() if (root/'pyproject.toml').is_file() else {}
    if doc := _urls(data).get('documentation'): return doc.rstrip('/') + '/'
    owner, repo = _repo_slug(root, data)
    return f'https://{owner}.github.io/{repo}/' if owner and repo else ''


def _modidx_settings(root: Path, data: dict, pkg_path: Path) -> dict:
    site = docs_base_url(root, data)
    u = urlsplit(site) if site else None
    owner, repo = _repo_slug(root, data)
    br = _repo_branch(root, data)
    s = {'branch': br, 'lib_path': pkg_path.relative_to(root).as_posix()}
    if owner and repo: s['git_url'] = f'https://github.com/{owner}/{repo}'
    if u and u.scheme and u.netloc:
        s['doc_host'] = f'{u.scheme}://{u.netloc}'
        s['doc_baseurl'] = u.path.rstrip('/') or '/'
    return s


def _is_autogenerated(p: Path | str) -> bool:
    try: txt = p.read_text(encoding='utf-8') if isinstance(p, Path) else p
    except Exception: return False
    return bool(re.search(r'^# AUTOGENERATED!', txt, re.M))


def _has_root_exp_nbs(docs_dir: Path | None) -> bool:
    if not docs_dir or not docs_dir.is_dir(): return False
    for p in docs_dir.glob('*.ipynb'):
        if p.name.startswith(('_', '.')): continue
        try:
            if 'default_exp' in p.read_text(encoding='utf-8'): return True
        except Exception: pass
    return False


def _doc_files(docs_dir: Path | None) -> list[Path]:
    if not docs_dir or not docs_dir.is_dir(): return []
    return globtastic(docs_dir, skip_folder_re=r'^[_.]', skip_file_re=r'^(?:[_.]|sidebar\.yml$|llms.*\.txt$)').map(Path)


def _covered_mods(docs_dir: Path | None, mod_names: set[str]) -> tuple[dict[str, Path], set[Path]]:
    covered, rels = {}, set()
    for p in _doc_files(docs_dir):
        rel = p.relative_to(docs_dir)
        rels.add(rel)
        if p.suffix not in ('.md', '.qmd'): continue
        txt = p.read_text(encoding='utf-8')
        try: meta, body = frontmatter(txt)
        except Exception: meta, body = {}, txt
        if (m := meta.get('module')) and m in mod_names: covered.setdefault(m, rel)
        plain = '\n'.join(l for b in md_blocks(body) if b.kind != 'fence' for l in b.lines)
        for m in _RE_DOC.findall(plain):
            if m[0] in mod_names: covered.setdefault(m[0], rel)
    return covered, rels


def _mod_src(pkg_path: Path, pkg_name: str, mod_nm: str) -> Path:
    if mod_nm == pkg_name: return pkg_path/'__init__.py'
    rel = pkg_path.joinpath(*mod_nm[len(pkg_name)+1:].split('.'))
    return rel/'__init__.py' if (rel/'__init__.py').is_file() else rel.with_suffix('.py')


def _py_prefix(docs_dir: Path | None) -> str:
    if docs_dir and (docs_dir/'api').is_dir(): return 'api'
    if _has_root_exp_nbs(docs_dir): return ''
    return 'api'


def _publish_meta(src: str) -> dict | None:
    if _is_autogenerated(src): return None
    try: tree = ast.parse(src)
    except SyntaxError: return None
    if not (ast.get_docstring(tree) or '').strip(): return None
    meta = py_frontmatter(src)
    if not meta or ('publish' in meta and not str2bool(meta['publish'])): return None
    return meta


def _py_order(meta: dict) -> float:
    o = meta.get('order')
    try: return float('inf') if o is None else float(o)
    except (TypeError, ValueError): return float('inf')


def pkg_pages(
    root: str | Path, # Project root directory
    pkg_path: str | Path = None, # Package directory (inferred from `pyproject.toml` when omitted)
    docs_dir: str | Path = None, # Docs or notebooks directory to check for existing/covered pages
    excl: set | list = (), # Relative paths or directory names to exclude
    renderer=DocRenderer, # Renderer passed to `mod_page`
    render: bool = True, # Import and render discovered modules? False returns AST-only `mod_pages` and `mod_urls`
) -> tuple[list[tuple[str, Path, Path, str]], dict[str, tuple[str, str]], dict[str, str]]: # `(auto_pages, mod_pages, mod_urls)`
    """Discover uncovered hand-written `.py` modules and render them as standalone Markdown pages.

    Skips `_*.py`, `skill.py`, `guidance.py`, `# AUTOGENERATED!` files, modules without both a module docstring and `# - ...` frontmatter (or with `# - publish: false`), modules without public API, modules covered by a hand-written page, and excluded paths. Places generated pages under `api/` unless `docs_dir` has visible root `#| default_exp` notebooks and no `api/` subfolder. Returns `(auto_pages, mod_pages, mod_urls)` where `auto_pages` holds `(mod_nm, py_path, rel_md, md_text)`, `mod_pages` maps `mod_nm -> (html_rel, py_rel)`, and `mod_urls` maps `mod_nm -> md_rel`.
    """
    root = Path(root).expanduser().resolve()
    data = (root/'pyproject.toml').read_toml() if (root/'pyproject.toml').is_file() else {}
    if pkg_path is None:
        try: pkg_path = _find_pkg(root, data)
        except FileNotFoundError: return [], {}, {}
    pkg_path = Path(pkg_path).expanduser().resolve()
    if not pkg_path.is_dir(): return [], {}, {}
    ddir = Path(docs_dir).expanduser().resolve() if docs_dir else None
    excl = set(L(excl))
    pkg_name = pkg_path.name
    _, submods = pkg_mods(pkg_path, pkg_name)
    cands = ([pkg_name] if has_public_api(pkg_path/'__init__.py') else []) + list(submods)
    covered, existing = _covered_mods(ddir, set(cands))
    existing_stems = {(p.parent, page_nm(p)) for p in existing if p.suffix in ('.md', '.qmd', '.ipynb')}
    prefix = _py_prefix(ddir)
    skills = {v.split(':')[0] for v in (nested_idx(data, 'project', 'entry-points', 'pyskills') or {}).values()}
    found = []
    for m in cands:
        if m in covered or (m in skills and m != pkg_name): continue
        py = _mod_src(pkg_path, pkg_name, m)
        if not py.is_file(): continue
        try: meta = _publish_meta(py.read_text(encoding='utf-8'))
        except Exception: continue
        if meta is None: continue
        rel_parts = [pkg_name] if m == pkg_name else m[len(pkg_name)+1:].split('.')
        rel_md = (Path(prefix, *rel_parts) if prefix else Path(*rel_parts)).with_suffix('.md')
        if (rel_md.parent, rel_md.stem) in existing_stems: continue
        if (prefix and prefix in excl) or rel_md.as_posix() in excl: continue
        found.append((m, py, rel_md, meta))
    found.sort(key=lambda t: (_py_order(t[3]), t[0]))
    auto, pages, urls = [], {}, {}
    for m, py, rel_md, _ in found:
        if render: auto.append((m, py, rel_md, mod_page(m, path=py, renderer=renderer)))
        pages[m] = (rel_md.with_suffix('.html').as_posix(), py.relative_to(root).as_posix())
        urls[m] = rel_md.as_posix()
    for m, rel in covered.items():
        if rel.as_posix() in excl: continue
        py = _mod_src(pkg_path, pkg_name, m)
        if py.is_file():
            pages.setdefault(m, (rel.with_suffix('.html').as_posix(), py.relative_to(root).as_posix()))
            urls.setdefault(m, rel.with_suffix('.md').as_posix())
    return auto, pages, urls


def pkg_mod_urls(
    root: str | Path, # Project root directory
    pkg_path: str | Path = None, # Package directory (inferred from `pyproject.toml` when omitted)
    docs_dir: str | Path = None, # Docs or notebooks directory to check for existing/covered pages
    excl: set | list = (), # Relative paths or directory names to exclude
) -> dict[str, str]: # Mapping of public module name to relative Markdown doc URL without importing modules
    "Discover uncovered and covered `.py` module doc URLs via AST without importing any package code."
    return pkg_pages(root, pkg_path, docs_dir=docs_dir, excl=excl, render=False)[2]


def project_defaults(
    root: str | Path, # Project root containing `pyproject.toml`
    data: dict = None, # Optional parsed `pyproject.toml` mapping
) -> dict: # Default Octavo site settings (snake-case) derived from `pyproject.toml`
    "Derive default Octavo site settings (`title`, `description`, `site_url`, `tools`, `exclude`) from `pyproject.toml`."
    root = Path(root).expanduser().resolve()
    if data is None: data = (root/'pyproject.toml').read_toml() if (root/'pyproject.toml').is_file() else {}
    proj = data.get('project') or {}
    res = {'title': proj.get('name') or root.name}
    if desc := proj.get('description'): res['description'] = desc
    if site_url := docs_base_url(root, data): res['site_url'] = site_url.rstrip('/')
    owner, repo = _repo_slug(root, data)
    if owner and repo: res['tools'] = [dict(icon='github', href=f'https://github.com/{owner}/{repo}', label='GitHub')]
    if excl := L(nested_idx(data, 'tool', 'docs', 'exclude')): res['exclude'] = list(excl)
    return res
