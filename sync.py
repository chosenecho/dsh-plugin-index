"""Keep the six DSH packages pinned to their highest published stable releases."""
import argparse
import base64
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess

from release_checks import check_archive, check_directory, check_registry


def api(path):
    return json.loads(subprocess.check_output(['gh', 'api', path], timeout=30))


def stable(version):
    if isinstance(version, str) and re.fullmatch(r'(?:0|[1-9][0-9]*)(?:[.](?:0|[1-9][0-9]*)){2}', version):
        return tuple(map(int, version.split('.')))
    return ()


REGISTRY = json.loads(Path(__file__).with_name('registry.json').read_bytes())
check_registry(REGISTRY)
RENAMES = {spec['previous']: name for name, spec in REGISTRY.items() if 'previous' in spec}
REPOSITORIES = {name: spec['repo'] for name, spec in REGISTRY.items()}
REPOSITORIES.update({old: REPOSITORIES[new] for old, new in RENAMES.items()})


def repository_for(plugin):
    name = plugin['name']
    repository = REPOSITORIES.get(name)
    if not repository or plugin['repository']['url'] != 'https://github.com/ChosenEcho/' + repository:
        raise ValueError('Unexpected plugin repository: ' + name)
    return repository


def latest_only(plugins):
    """Normalize old catalogs before contacting the release repositories."""
    current = {}
    for plugin in plugins:
        name = plugin['name']
        repository_for(plugin)
        if name in current:
            raise ValueError('Duplicate package: ' + name)
        latest = max(plugin['versions'], key=lambda v: stable(v['version']), default=None)
        if not latest or not stable(latest['version']):
            raise ValueError('No stable release for ' + name)
        source = latest['source']
        if (source['type'] != 'git' or source['url'] != plugin['repository']['url']
                or not re.fullmatch('[0-9a-f]{40}', source['commit'])):
            raise ValueError('Invalid release source for ' + name)
        current[name] = dict(plugin, versions=[latest])
    return [p for name, p in current.items() if RENAMES.get(name) not in current]


def published_release(repo, get):
    # GitHub's default ordering is not numerical. A backport must not demote a release.
    page, best = 1, None
    while True:
        releases = get(f'{repo}/releases?per_page=100&page={page}')
        for release in releases:
            if release['draft'] or release['prerelease'] or not release['published_at']:
                continue
            version = release['tag_name'].removeprefix('v')
            if stable(version) > (stable(best[0]) if best else ()):
                best = (version, release)
        if len(releases) < 100:
            break
        page += 1
    if not best:
        raise ValueError('No published stable release for ' + repo)
    return best


def tag_commit(repo, tag, get):
    target = get(f'{repo}/git/ref/tags/{tag}')['object']
    if target['type'] == 'tag':
        target = get(f"{repo}/git/tags/{target['sha']}")['object']
    if target['type'] != 'commit' or not re.fullmatch('[0-9a-f]{40}', target['sha']):
        raise ValueError('Invalid release tag: ' + tag)
    return target['sha']


def update(plugin, get=api):
    name = plugin['name']
    repo = 'repos/ChosenEcho/' + repository_for(plugin)
    current, = plugin['versions']
    version, release = published_release(repo, get)
    if stable(version) < stable(current['version']):
        raise ValueError('Refusing downgrade for ' + name)
    sha = tag_commit(repo, release['tag_name'], get)
    blob = get(repo + '/contents/package.json?ref=' + sha)
    pkg = json.loads(base64.b64decode(blob['content']))
    if (pkg.get('name') not in (name, RENAMES.get(name, name))
            or pkg.get('private') or pkg.get('version') != version):
        raise ValueError('Unexpected release package for ' + name)
    engine = pkg.get('engines', {}).get('dsh')
    if not isinstance(engine, str) or not engine.strip():
        raise ValueError('Missing Harness compatibility for ' + name)
    check_archive(repo, release, pkg)
    if version == current['version']:
        if (sha != current['source']['commit'] or name != pkg['name']
                or current['engines']['dsh'] != engine):
            raise ValueError('Existing release identity changed for ' + name)
        return False
    timestamp = int(datetime.fromisoformat(release['published_at'].replace('Z', '+00:00')).timestamp())
    source = dict(type='git', url=plugin['repository']['url'], commit=sha)
    plugin['name'] = pkg['name']
    plugin['versions'] = [dict(version=version, publishTimestamp=timestamp,
                               source=source, engines=dict(dsh=engine))]
    return True


def validate(plugins):
    if (len(plugins) != 6 or {p['name'] for p in plugins} != set(REGISTRY)
            or len({repository_for(p) for p in plugins}) != 6):
        raise ValueError('Expected exactly the six registered plugins')
    if latest_only(plugins) != plugins:
        raise ValueError('Only one stable release per package is allowed')


def sync(path, get=api, *, check=False):
    check_directory(REGISTRY, get)
    index = json.loads(path.read_bytes())
    plugins = latest_only(index['plugins'])
    for plugin in plugins:
        update(plugin, get)
    validate(plugins)
    if plugins != index['plugins']:
        if check:
            raise ValueError('Stale index. Run python -B sync.py to update it.')
        index['plugins'] = plugins
        tmp = path.with_suffix('.json.tmp')
        tmp.write_bytes((json.dumps(index, ensure_ascii=False, indent=2) + '\n').encode())
        tmp.replace(path)
    return plugins


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare with GitHub without writing')
    for plugin in sync(Path('index.json'), check=parser.parse_args().check):
        release = plugin['versions'][0]
        print(plugin['name'], release['version'], release['source']['commit'])
