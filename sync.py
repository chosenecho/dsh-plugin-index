"""Read package metadata at immutable commits. Never load plugin code."""
import base64
import json
from pathlib import Path
import re
import subprocess
import time


def api(path):
    return json.loads(subprocess.check_output(['gh', 'api', path], timeout=30))


def stable(version):
    if isinstance(version, str) and re.fullmatch(r'(?:0|[1-9][0-9]*)(?:[.](?:0|[1-9][0-9]*)){2}', version):
        return tuple(map(int, version.split('.')))
    return ()


def update(plugin, get=api):
    name = plugin['name']
    repository = {
        'dsh-writing': 'write-together',
        'dsh-reading': 'read-together',
        'dsh-drawing': 'draw-together',
        'dsh-explore': 'explore-together',
        'dsh-pdf-index': 'search-together',
    }.get(name, name)
    url = 'https://github.com/ChosenEcho/' + repository
    if not re.fullmatch('dsh-[a-z0-9-]+', name) or plugin['repository']['url'] != url:
        raise ValueError('Unexpected plugin repository')
    repo = 'repos/ChosenEcho/' + repository
    sha = get(repo + '/git/ref/heads/main')['object']['sha']
    if not re.fullmatch('[0-9a-f]{40}', sha):
        raise ValueError('Invalid commit for ' + name)
    versions = plugin['versions']
    if any(v['source']['commit'] == sha for v in versions):
        return False
    blob = get(repo + '/contents/package.json?ref=' + sha)
    pkg = json.loads(base64.b64decode(blob['content']))
    if pkg['name'] != name or pkg.get('private'):
        raise ValueError('Unexpected package for ' + name)
    version = pkg['version']
    if not stable(version) or stable(version) <= max(stable(v['version']) for v in versions):
        return False
    engine = pkg['engines']['dsh']
    if not isinstance(engine, str) or not engine.strip():
        raise ValueError('Missing Harness compatibility for ' + name)
    versions.insert(0, dict(version=version, publishTimestamp=int(time.time()),
                            source=dict(type='git', url=url, commit=sha), engines=dict(dsh=engine)))
    return True


if __name__ == '__main__':
    path = Path('index.json')
    index = json.loads(path.read_bytes())
    changed = False
    for plugin in index['plugins']:
        added = update(plugin)
        changed |= added
        print(plugin['name'], plugin['versions'][0]['version'], 'added' if added else 'unchanged')
    if changed:
        path.write_bytes((json.dumps(index, ensure_ascii=False, indent=2) + chr(10)).encode())
