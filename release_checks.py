"""Independent series and release checks. Never run code from a release archive."""
import base64
from hashlib import sha256
from io import BytesIO
import json
import re
import subprocess
import tarfile


# This list is deliberately independent of the migration registry.
PACKAGES = {
    'dsh-writing-together', 'dsh-reading-together', 'dsh-drawing-together',
    'dsh-memory-together', 'dsh-clarify-together', 'dsh-voice-input-together',
}


def check_registry(registry):
    if registry.keys() != PACKAGES or len({s['repo'] for s in registry.values()}) != 6:
        raise ValueError('Registry does not contain the six official packages')
    previous = [s['previous'] for s in registry.values() if 'previous' in s]
    if set(previous) & PACKAGES or len(set(previous)) != len(previous):
        raise ValueError('Conflicting historical package names')


def check_directory(registry, get):
    check_registry(registry)
    blob = get('repos/ChosenEcho/try-together/contents/README.md?ref=main')
    text = base64.b64decode(blob['content']).decode()
    rows = re.findall(
        r'^\|[^|]+\|\s*\[[^\]]+\]\(https://github\.com/ChosenEcho/([\w-]+)\)\s*\|'
        r'\s*`(dsh-[\w-]+)`\s*\|[ \t]*$', text, re.M)
    if sorted(rows) != sorted((s['repo'], name) for name, s in registry.items()):
        raise ValueError('Series directory and registry disagree on repositories or names')


def download(path):
    return subprocess.check_output(['gh', 'api', '-H', 'Accept: application/octet-stream', path],
                                   timeout=45)


def check_archive(repo, release, pkg, fetch=download):
    expected = f"{pkg['name']}-{pkg['version']}.tgz"
    assets = [a for a in release['assets'] if a['name'].endswith('.tgz')]
    if len(assets) != 1 or assets[0]['name'] != expected:
        raise ValueError('Expected one release archive named ' + expected)
    asset = assets[0]
    if not 0 < asset['size'] <= 64 * 1024**2:
        raise ValueError('Unexpected archive size: ' + expected)
    raw = fetch(f"{repo}/releases/assets/{int(asset['id'])}")
    if len(raw) != asset['size'] or asset['digest'] != 'sha256:' + sha256(raw).hexdigest():
        raise ValueError('Release asset digest mismatch: ' + expected)
    with tarfile.open(fileobj=BytesIO(raw), mode='r:gz') as archive:
        manifests = [f for f in archive if f.name == 'package/package.json']
        if len(manifests) != 1 or not manifests[0].isfile() or manifests[0].size > 1024**2:
            raise ValueError('Missing or ambiguous package manifest: ' + expected)
        packed = json.load(archive.extractfile(manifests[0]))
    if (packed.get('private') or packed.get('name') != pkg['name']
            or packed.get('version') != pkg['version']
            or packed.get('engines', {}).get('dsh') != pkg['engines']['dsh']):
        raise ValueError('Archive disagrees with release source: ' + expected)
