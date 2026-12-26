import base64
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from sync import REGISTRY, RENAMES, REPOSITORIES, latest_only, published_release, sync, update, validate


def entry(name='dsh-writing-together'):
    url = 'https://github.com/ChosenEcho/' + REPOSITORIES.get(name, name)
    release = dict(version='1.9.9', source=dict(type='git', url=url, commit='a'*40),
                   publishTimestamp=1234, engines=dict(dsh='>=0.3.0'))
    return dict(name=name, repository=dict(url=url), versions=[release],
                title=dict(zh='测试', en='Test'), description=dict(en='Example'))


def release(tag='v1.10.0', **data):
    return dict(dict(tag_name=tag, published_at='2026-01-01T00:00:00Z', draft=False, prerelease=False), **data)


class SyncTest(unittest.TestCase):
    def setUp(self):
        for target in ('sync.check_archive', 'sync.check_directory'):
            mock_check = patch(target)
            mock_check.start()
            self.addCleanup(mock_check.stop)
        self.plugin = entry()
        self.pkg = dict(name=self.plugin['name'], version='1.10.0', engines=dict(dsh='>=0.3.0'))
        self.tag = 'v1.10.0'
        self.sha = 'b'*40

    def get(self, path):
        if path.endswith('/releases?per_page=100&page=1'):
            return [release(self.tag)]
        if path.endswith('/git/ref/tags/' + self.tag):
            return dict(object=dict(type='commit', sha=self.sha))
        self.assertTrue(path.endswith('/contents/package.json?ref=' + self.sha), path)
        return dict(content=base64.b64encode(json.dumps(self.pkg).encode()))

    def test_new_release_and_repeat(self):
        self.assertTrue(update(self.plugin, self.get))
        self.assertFalse(update(self.plugin, self.get))
        new, = self.plugin['versions']
        self.assertEqual(new['source']['commit'], self.sha)
        self.assertEqual(new['engines'], self.pkg['engines'])
        self.assertEqual(new['version'], '1.10.0')
        self.assertEqual(new['publishTimestamp'], 1767225600)

    def test_annotated_tag(self):
        def fetch(path):
            if '/git/ref/tags/' in path:
                return dict(object=dict(type='tag', sha='c'*40))
            if path.endswith('/git/tags/' + 'c'*40):
                return dict(object=dict(type='commit', sha=self.sha))
            return self.get(path)
        self.assertTrue(update(self.plugin, fetch))
        self.assertEqual(self.plugin['versions'][0]['source']['commit'], self.sha)

    def test_highest_published_version_across_pages(self):
        pages = [[release('v1.9.9')]*100, [
            release(), release('v3.0.0', prerelease=True), release('v4.0.0', draft=True),
            release('v4.1.0', published_at=None), release('v3.1.0-rc.1'), release('v01.0.0')]]
        self.assertEqual(published_release('repo', lambda path: pages.pop(0))[0], '1.10.0')
        self.assertRaises(ValueError, published_release, 'repo', lambda path: [release('v1.0.0-beta')])

    def test_invalid_release_metadata(self):
        for change in (dict(private=True), dict(engines=dict(dsh=' ')), dict(name='dsh-reading-together'),
                       dict(name=None), dict(version='1.10.1'), dict(version='1.10.0-beta')):
            with self.subTest(change=change), patch.dict(self.pkg, change):
                self.assertRaises(ValueError, update, self.plugin, self.get)
                self.assertEqual(self.plugin, entry())

    def test_downgrade_or_moved_tag_leaves_original_intact(self):
        for version in ('1.9.8', '1.9.9'):
            self.tag = 'v' + version
            self.pkg['version'] = version
            self.assertRaises(ValueError, update, self.plugin, self.get)
            self.assertEqual(self.plugin, entry())

    def test_rename_replaces_entry_only_on_higher_stable_release(self):
        for old, new in RENAMES.items():
            with self.subTest(old=old):
                plugin = entry(old)
                self.pkg.update(name=new, version='1.9.9')
                self.tag = 'v1.9.9'
                self.assertRaises(ValueError, update, plugin, self.get)
                self.assertEqual(plugin, entry(old))
                self.pkg.update(version='2.0.0')
                self.tag = 'v2.0.0'
                self.assertTrue(update(plugin, self.get))
                self.assertEqual(plugin['name'], new)
                self.assertEqual(plugin['title'], entry(old)['title'])
                self.assertEqual(plugin['description'], entry(old)['description'])
                self.assertEqual([v['version'] for v in plugin['versions']], ['2.0.0'])
                self.assertFalse(update(plugin, self.get))

    def test_existing_successor_wins_in_either_order(self):
        for old, new in RENAMES.items():
            legacy, current = entry(old), entry(new)
            legacy['title']['en'] += ' (Legacy)'
            for plugins in ([legacy, current], [current, legacy]):
                self.assertEqual(latest_only(plugins), [current])
            self.assertEqual(latest_only([legacy]), [legacy])

    def test_invalid_catalog(self):
        for versions in ([], [dict(version='1.0.0-alpha')], [dict(version='01.2.3')]):
            self.assertRaises(ValueError, latest_only, [dict(self.plugin, versions=versions)])
        self.assertRaises(ValueError, latest_only, [self.plugin, self.plugin])
        for change in (dict(commit='bad'), dict(type='url'), dict(url='https://example.org')):
            with patch.dict(self.plugin['versions'][0]['source'], change):
                self.assertRaises(ValueError, latest_only, [self.plugin])

    def test_wrong_commit_target(self):
        def fetch(path):
            if '/git/ref/tags/' in path:
                return dict(object=dict(type='tree', sha=self.sha))
            return self.get(path)
        self.assertRaises(ValueError, update, self.plugin, fetch)
        self.assertEqual(self.plugin, entry())

    def test_missing_extra_legacy_duplicate_and_history(self):
        valid = [entry(n) for n in REGISTRY]
        for plugins in (valid[:-1], valid + [entry('dsh-other')], valid[1:] + [entry('dsh-writing')],
                        valid[1:] + [valid[1]], valid + [entry()]):
            self.assertRaises(ValueError, validate, plugins)
        valid[0]['versions'].append(copy.deepcopy(valid[0]['versions'][0]))
        self.assertRaises(ValueError, validate, valid)

    def test_repository_mapping(self):
        for name, spec in REGISTRY.items():
            plugin = entry(name)
            self.pkg.update(name=name)
            def fetch(path):
                self.assertTrue(path.startswith('repos/ChosenEcho/' + spec['repo'] + '/'))
                return self.get(path)
            self.assertTrue(update(plugin, fetch))
            plugin['repository']['url'] += '-other'
            self.assertRaises(ValueError, update, plugin, fetch)

    def test_rejects_same_version_engine_drift(self):
        self.tag, self.sha = 'v1.9.9', 'a'*40
        self.pkg.update(version='1.9.9', engines=dict(dsh='>=0.4.0'))
        self.assertRaises(ValueError, update, self.plugin, self.get)
        self.assertEqual(self.plugin, entry())

    def test_cleanup_and_noop(self):
        entries = [entry(n) for n in REGISTRY]
        old = copy.deepcopy(entries)
        old[0]['versions'] += [dict(version='1.9.8'), dict(version='3.0.0-beta.1')]
        old.extend(entry(name) for name in RENAMES)
        self.tag, self.sha = 'v1.9.9', 'a'*40
        def fetch(path):
            self.pkg.update(name=next(n for n in REGISTRY if REPOSITORIES[n] == path.split('/')[2]),
                            version='1.9.9')
            return self.get(path)
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'index.json'
            original = json.dumps(dict(format=1, plugins=old)).encode()
            path.write_bytes(original)
            self.assertRaises(ValueError, sync, path, fetch, check=True)
            self.assertEqual(path.read_bytes(), original)
            sync(path, fetch)
            self.assertEqual(json.loads(path.read_bytes())['plugins'], entries)
            with patch.object(Path, 'replace') as replace:
                sync(path, fetch)
                replace.assert_not_called()

    def test_failed_fetch_leaves_entire_file_intact(self):
        original = json.dumps(dict(format=1, plugins=[entry(), entry('dsh-reading')])).encode()
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'index.json'
            path.write_bytes(original)
            def fetch(route):
                if 'read-together' in route:
                    raise TimeoutError
                return self.get(route)
            self.assertRaises(TimeoutError, sync, path, fetch)
            self.assertEqual(path.read_bytes(), original)
