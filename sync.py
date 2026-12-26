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


RENAMES = {f'dsh-{kind}': f'dsh-{kind}-together' for kind in ('writing', 'reading')}
RENAMES.update({'dsh-clarify': 'dsh-clarify-together', 'dsh-local-dictation': 'dsh-voice-input-together'})
REPOSITORIES = {
    'dsh-clarify': 'dsh-clarify',
    'dsh-local-dictation': 'dsh-local-dictation',
    'dsh-writing': 'write-together',
    'dsh-reading': 'read-together',
    'dsh-drawing': 'draw-together',
    'dsh-memory-together': 'memory-together',
}
REPOSITORIES.update({new: REPOSITORIES[old] for old, new in RENAMES.items()})


def update(plugin, get=api, *, plugins=None):
    name = plugin['name']
    repository = REPOSITORIES.get(name, name)
    url = 'https://github.com/ChosenEcho/' + repository
    if not re.fullmatch('dsh-[a-z0-9-]+', name) or plugin['repository']['url'] != url:
        raise ValueError('Unexpected plugin repository')
    successor = RENAMES.get(name)
    if successor and plugins is not None and any(p['name'] == successor for p in plugins):
        return False
    repo = 'repos/ChosenEcho/' + repository
    sha = get(repo + '/git/ref/heads/main')['object']['sha']
    if not re.fullmatch('[0-9a-f]{40}', sha):
        raise ValueError('Invalid commit for ' + name)
    versions = plugin['versions']
    if any(v['source']['commit'] == sha for v in versions):
        return False
    blob = get(repo + '/contents/package.json?ref=' + sha)
    pkg = json.loads(base64.b64decode(blob['content']))
    renamed = successor is not None and pkg['name'] == successor and plugins is not None
    if (pkg['name'] != name and not renamed) or pkg.get('private'):
        raise ValueError('Unexpected package for ' + name)
    version = pkg['version']
    if not stable(version) or stable(version) <= max(stable(v['version']) for v in versions):
        return False
    engine = pkg['engines']['dsh']
    if not isinstance(engine, str) or not engine.strip():
        raise ValueError('Missing Harness compatibility for ' + name)
    if renamed:
        # A package name is an installation identity. Never mix commits across identities.
        versions = []
        plugins.append(dict(plugin, name=successor, versions=versions))
        plugin['title'] = {**plugin['title'], 'zh': plugin['title']['zh'] + '（旧版）',
                           'en': plugin['title']['en'] + ' (Legacy)'}
        plugin['description'] = {
            'zh': f'请先保存作品并备份配置，移除旧包后再安装 {successor}。',
            'en': f'Save your work and back up your profile. Remove this package before installing {successor}.',
        }
    versions.insert(0, dict(version=version, publishTimestamp=int(time.time()),
                            source=dict(type='git', url=url, commit=sha), engines=dict(dsh=engine)))
    return True


if __name__ == '__main__':
    path = Path('index.json')
    index = json.loads(path.read_bytes())
    changed = False
    for plugin in list(index['plugins']):
        count = len(index['plugins'])
        added = update(plugin, plugins=index['plugins'])
        if len(index['plugins']) > count:
            plugin = index['plugins'][-1]
        changed |= added
        print(plugin['name'], plugin['versions'][0]['version'], 'added' if added else 'unchanged')
    if changed:
        path.write_bytes((json.dumps(index, ensure_ascii=False, indent=2) + chr(10)).encode())
