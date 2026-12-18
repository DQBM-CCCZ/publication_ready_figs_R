"""Assemble GitHub Pages from immutable renders, never rerendering old releases."""
import argparse
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from zipfile import ZipFile

REPO = 'https://github.com/DQBM-CCCZ/publication_ready_figs_R'
LEGACY = '0a8dc7de82324eca63ea9bd229fc52ebb5e5efde'  # v1
BASELINE = '6bcde128bb3b42fa5154797dd33dd514655b6bc2'  # pre-migration public site
VERSION = re.compile(r'v[0-9]{4}\.(?:0[1-9]|1[0-2])(?:\.[1-9][0-9]*)?')


def version_key(name):
    if not VERSION.fullmatch(name):
        raise ValueError('Expected vYYYY.MM or vYYYY.MM.patch')
    return tuple(map(int, name[1:].split('.')))


def validate(site):
    for path in ('index.html', 'search.json', 'qmd/schedule.html', 'slides/slide_block_1.html'):
        if not (site / path).is_file():
            raise ValueError(f'Incomplete website: {site / path}')
    if not json.loads((site / 'search.json').read_text()):
        raise ValueError('Empty search index')
    if any(p.is_symlink() for p in site.rglob('*')):
        raise ValueError('Symlinks are not allowed in a published site')


def restore(commit, target):
    archive = subprocess.check_output(['git', 'archive', '--format=zip', commit + ':docs'])
    with ZipFile(io.BytesIO(archive)) as files:
        files.extractall(target)
    validate(target)


def pages(folder):
    return [folder / 'index.html', *(p for group in ('slides', 'qmd', 'exercises', 'solutions')
                                     for p in (folder / group).glob('*.html'))]


def decorate(folder, label, status, paths, root):
    for file in pages(folder):
        relative = file.relative_to(folder)
        def link(target):
            return os.path.relpath(target, file.parent)
        links = []
        for name, base in paths.items():
            target = base / relative
            if not target.is_file():
                target = base / 'index.html'
            links.append(f'<a href="{link(target)}">{name}</a>')
        links.append(f'<a href="{link(root / "versions/index.html")}">All editions</a>')
        text = file.read_text()
        if label == 'v2025.11' and relative.as_posix() == 'slides/slide_block_1.html':
            # The original links left both the protocol and filename outside the anchor.
            text = re.sub(r'<a href="data-to-viz.com/caveat/">data-to-viz.com/caveat/</a>(\w+\.html)',
                          r'<a href="https://www.data-to-viz.com/caveat/\1">data-to-viz.com/caveat/\1</a>', text)
        slide = relative.parts[0] == 'slides'
        menu = (f'<details class="edition-switch"><summary>{label}</summary>'
                + ''.join(links) + '</details>')
        if slide:
            menu = f'<div class="edition-slide">{menu}</div>'
        notice = ''
        if status and not slide:
            notice = (f'<div class="edition-notice {status}">{status.title()} edition · {label} · '
                      f'<a href="{link(root / "index.html")}">Open the stable course</a></div>')
        css = f'<link rel="stylesheet" href="{link(root / "editions.css")}">'
        if '</head>' not in text or '</body>' not in text:
            raise ValueError(f'Not a full page: {file}')
        text = text.replace('</head>', css + '</head>', 1)
        marker = '<button class="navbar-toggler"'
        if not slide and marker in text:
            text = text.replace(marker, menu + marker, 1)
        else:
            text = text.replace('</body>', menu + '</body>', 1)
        if notice:
            if '<main ' not in text:
                raise ValueError(f'No main content in {file}')
            text = re.sub(r'<main [^>]*>', lambda m: m.group() + notice, text, count=1)
        file.write_text(text)


def assemble(render, store, out, tag, sha):
    validate(render)
    if not re.fullmatch('[0-9a-f]{40}', sha):
        raise ValueError('Expected full source commit ID')
    if tag:
        version_key(tag)
    store.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=False)
    legacy = store / 'v2025.11'
    if not legacy.exists():
        restore(LEGACY, legacy)
        (legacy / 'revision.txt').write_text(LEGACY)
    # The December workshop moved to January. Both source commits have identical trees.
    december = store / 'v2026.12'
    january = store / 'v2027.01'
    if december.exists():
        validate(december)
        if january.exists() or (december / 'revision.txt').read_text().strip() != '362340bf75ce4445f3b7db7b62f26486bc2f92f3':
            raise ValueError('Unexpected snapshot during January migration')
        december.rename(january)
        (january / 'revision.txt').write_text('06c1dba9fbd5f9b829c6c08949ee0f4f9e95a1e8')
    dest = store / (tag or 'dev')
    if dest.exists() and tag:
        if (dest / 'revision.txt').read_text() != sha:
            raise ValueError(f'{tag} already published; issue a patch release instead')
    else:
        if dest.exists():
            validate(dest)
            if not (dest / 'revision.txt').is_file():
                raise ValueError('Unmanaged development directory')
            shutil.rmtree(dest)
        shutil.copytree(render, dest)
        (dest / 'revision.txt').write_text(sha)
    versions = sorted((p.name for p in store.iterdir() if p.name != 'dev'),
                      key=version_key, reverse=True)
    stable = versions[0] if len(versions) > 1 else None
    if stable:
        shutil.copytree(store / stable, out, dirs_exist_ok=True)
    else:
        restore(BASELINE, out)
    paths = {'Stable': out}
    for name in versions + ['dev']:
        source = store / name
        if not source.exists() and name == 'dev':
            continue
        validate(source)
        paths[name] = out / name
        shutil.copytree(source, paths[name])
    shutil.copyfile(Path(__file__).with_name('editions.css'), out / 'editions.css')
    for name, folder in paths.items():
        status = 'development' if name == 'dev' else '' if name in ('Stable', stable) else 'archived'
        label = (stable or 'Stable') if name == 'Stable' else name
        decorate(folder, label, status, paths, out)
    # Keep bookmarked pages (including slide fragments) and direct downloads working.
    if january.exists():
        alias = out / december.name
        for page in pages(paths[january.name]):
            stub = alias / page.relative_to(paths[january.name])
            stub.parent.mkdir(parents=True, exist_ok=True)
            target = os.path.relpath(page, stub.parent)
            stub.write_text('<!doctype html><meta charset="utf-8"><title>January 2027</title>'
                            f'<script>location.replace("{target}"+location.search+location.hash)</script>'
                            f'<meta http-equiv="refresh" content="0;url={target}">'
                            f'<a href="{target}">January 2027 edition</a>')
        shutil.copytree(january / 'assets', alias / 'assets')
        shutil.copytree(january / 'starters', alias / 'starters')
    rows = []
    for name in versions:
        ref = 'v1' if name == 'v2025.11' else name
        source = f'{REPO}/archive/refs/tags/{ref}.zip'
        bundle = paths[name] / 'assets/workshop.zip'
        materials = f' · <a href="../{name}/assets/workshop.zip">Workshop ZIP</a>' if bundle.exists() else ''
        rows.append(f'<li><a href="../{name}/index.html">{name}</a> · '
                    f'{"Stable" if name == stable else "Archived"}{materials} · '
                    f'<a href="{REPO}/releases/tag/{ref}">Release notes</a> · '
                    f'<a href="{source}">Source and renv.lock</a></li>')
    (out / 'versions').mkdir()
    (out / 'versions/index.html').write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Course editions</title><link rel="stylesheet" href="../editions.css">'
        '<main class="edition-index"><h1>Course editions</h1><p>Publication-ready figures in R</p>'
        '<a href="../index.html">Current stable course</a><ul>' + ''.join(rows) + '</ul>'
        + ('<a href="../dev/index.html">Development preview</a>' if 'dev' in paths else '') + '</main></html>')
    (out / 'versions.json').write_text(json.dumps({'stable': stable, 'editions': versions}, indent=2))
    (out / '.nojekyll').touch()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('render', type=Path)
    ap.add_argument('store', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('--tag', default='')
    ap.add_argument('--sha', required=True)
    a = ap.parse_args()
    assemble(a.render, a.store, a.out, a.tag, a.sha)
