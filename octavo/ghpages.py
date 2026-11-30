"""Configure GitHub Pages workflow deployment and `pyproject.toml` docs metadata for Octavo sites.

Run `octavo-pages` once in a repository to write `.github/workflows/docs.yml` (when absent), remove legacy Jekyll `_config.yml` and `_layouts/`, enable workflow-based GitHub Pages via the GitHub API, set the repository homepage and `[project.urls].Documentation`, and register `[project.entry-points.nbdev]` for non-nbdev Python packages.

```bash
octavo-pages
octavo-pages --runner macos-latest
```
"""
# - order: 10
# - title: GitHub Pages deployment

import os, shutil, yaml
from pathlib import Path

from fastcore.utils import *
from fastcore.project import project_root
from fastcore.script import call_parse

from .pydocs import _find_pkg, _is_nbdev, _parse_repo

__all__ = ['octavo_pages', 'docs_workflow', 'fastws_docs_install']

_DOCS_ACTION = 'AnswerDotAI/workflows/octavo-docs@master'


class _YamlDumper(yaml.SafeDumper): pass
_YamlDumper.add_representer(str, lambda d, s: d.represent_scalar('tag:yaml.org,2002:str', s, style='|' if '\n' in s else None))
_YamlDumper.add_representer(type(None), lambda d, _: d.represent_scalar('tag:yaml.org,2002:null', ''))


def fastws_docs_install(
    proj: str, # Package name in `pyproject.toml`
) -> str: # Shell install command for `fastws` maturin projects in CI
    "Return the CI install snippet for a `fastws`-backed maturin project."
    return f'uv pip install --system --config-settings-package {proj}:metadata-only=1 -e . fastws-cli\ncargo develop'


def _is_rust(root: Path, data: dict) -> bool:
    if (root/'Cargo.toml').exists(): return True
    bs = data.get('build-system') or {}
    return 'maturin' in (bs.get('build-backend') or '') or any('maturin' in r for r in bs.get('requires') or ()) or bool(nested_idx(data, 'tool', 'maturin'))


def _gh_only(root: Path, data: dict) -> bool:
    if nested_idx(data, 'project', 'version') is None: return False
    if nested_idx(data, 'tool', 'octavo', 'package') or nested_idx(data, 'tool', 'fastship', 'package'): return False
    try: _find_pkg(root, data)
    except FileNotFoundError: return True
    return False


def _toml_set(p: Path, section: str, items: dict, replace: bool = True):
    try: import tomlkit
    except ImportError: raise CliError('tomlkit is required for `octavo-pages` (install `tomlkit` or `aai-octavo[pages]`)')
    doc = tomlkit.parse(p.read_text(encoding='utf-8'))
    tbl, parts = doc, section.split('.')
    for k in parts[:-1]: tbl = tbl.setdefault(k, tomlkit.table(is_super_table=True))
    tbl = tbl.setdefault(parts[-1], tomlkit.table())
    existing = {k.lower(): k for k in tbl}
    for k, v in items.items():
        if k.lower() in existing:
            if replace: tbl[existing[k.lower()]] = v
        else: tbl[k] = v
    write_if_changed(p, tomlkit.dumps(doc))


def _get_token(root: Path = None) -> str | None:
    for var in ('OCTAVO_TOKEN', 'FASTSHIP_TOKEN'):
        if tok := os.getenv(var): return tok
    for p in ([root/'token'] if root else []) + [Path('token')]:
        if p.exists(): return p.read_text().strip()
    return os.getenv('GITHUB_TOKEN')


def _gh_api(owner: str = None, repo: str = None, token: str = None, root: Path = None):
    try: from ghapi.all import GhApi
    except ImportError: raise CliError('ghapi is required for `octavo-pages` (install `ghapi` or `aai-octavo[pages]`)')
    if not owner: owner, repo = _parse_repo(repo, root)
    if not owner or not repo: raise CliError('Could not infer GitHub owner/repo from git remote `origin`.')
    token = token or _get_token(root)
    if not token: raise CliError('Failed to find token (OCTAVO_TOKEN, FASTSHIP_TOKEN, GITHUB_TOKEN, or a ./token file)')
    return GhApi(owner, repo, token)


def docs_workflow(
    rust: bool = False, # Include Rust toolchain and sccache settings for maturin/PyO3 projects
    install: str = None, # Optional custom install shell script (`""` skips package installation)
    runner: str = 'ubuntu-latest', # GitHub Actions runner label (e.g. `"macos-latest"`)
    action: str = _DOCS_ACTION, # Composite GitHub Action building and deploying docs
) -> str: # Rendered `.github/workflows/docs.yml` YAML text
    """Build the `.github/workflows/docs.yml` workflow YAML for GitHub Pages deployment.

    ```{python}
    wf = docs_workflow()
    assert 'pages: write' in wf and 'ubuntu-latest' in wf
    ```
    """
    step = {'id': 'docs', 'uses': action}
    opts = {}
    if rust: opts |= {'rust': 'true', 'r2-url': '${{ secrets.SCCACHE_R2 }}'}
    if install is not None: opts['install'] = install
    if opts: step['with'] = opts
    env = {'name': 'github-pages', 'url': '${{ steps.docs.outputs.page_url }}'}
    deploy = {'runs-on': runner, 'environment': env, 'steps': [step]}
    wf = dict(name='Docs', on={'push': {'branches': ['main']}, 'workflow_dispatch': None},
        permissions={'contents': 'read', 'pages': 'write', 'id-token': 'write'},
        concurrency={'group': 'pages', 'cancel-in-progress': False}, jobs={'deploy': deploy})
    return yaml.dump(wf, Dumper=_YamlDumper, sort_keys=False)


@call_parse
async def octavo_pages(
    token: str = None, # GitHub token (else `$OCTAVO_TOKEN`, `$FASTSHIP_TOKEN`, `./token`, or `$GITHUB_TOKEN`)
    runner: str = 'ubuntu-latest', # GitHub Actions runner label (e.g. `"macos-latest"`)
) -> str: # Published GitHub Pages URL
    """Configure GitHub Pages Actions docs deployment and enable Pages on the GitHub repository.

    Creates `.github/workflows/docs.yml` when absent (adding Rust or `fastws` install steps for maturin projects) and removes legacy `_config.yml` and `_layouts/`. Enables GitHub Pages with `build_type="workflow"` (ignoring HTTP 409 if already enabled), sets the repository homepage, fills `[project.urls].Documentation` if unset, and adds `[project.entry-points.nbdev]` (`pkg = "pkg._modidx:d"`) for non-nbdev packages.
    """
    from ghapi.all import APIError
    root, data, pyproj = project_root()
    skip_install = not data or nested_idx(data, 'tool', 'maturin', 'bindings') == 'bin' or _gh_only(root, data)
    rust = not skip_install and _is_rust(root, data)
    backend = nested_idx(data, 'build-system', 'build-backend') or ''
    install = '' if skip_install else (fastws_docs_install(nested_idx(data, 'project', 'name') or root.name) if rust and 'fastws.build_backend' in backend else None)
    wf = root/'.github'/'workflows'/'docs.yml'
    if not wf.exists() and not (root/'.github'/'workflows'/'docs.yaml').exists(): wf.mk_write(docs_workflow(rust=rust, install=install, runner=runner))
    if (root/'_config.yml').exists(): (root/'_config.yml').unlink()
    if (root/'_layouts').is_dir(): shutil.rmtree(root/'_layouts')
    gh = _gh_api(token=token, root=root)
    try: pages = await gh.repos.create_pages_site(build_type='workflow')
    except APIError as e:
        if e.status_code != 409: raise
        await gh.repos.update_information_about_pages_site(build_type='workflow')
        pages = await gh.repos.get_pages()
    await gh.repos.update(homepage=pages.html_url)
    if pyproj is not None: _toml_set(pyproj, 'project.urls', {'Documentation': pages.html_url.rstrip('/') + '/'}, replace=False)
    if pyproj is not None and not skip_install and not _is_nbdev(data):
        try: pkg = _find_pkg(root, data).name
        except FileNotFoundError: pkg = None
        if pkg: _toml_set(pyproj, 'project.entry-points.nbdev', {pkg: f'{pkg}._modidx:d'}, replace=False)
    print(f'GitHub Pages enabled: {pages.html_url}')
    return pages.html_url
