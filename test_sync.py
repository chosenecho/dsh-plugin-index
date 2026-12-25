import base64
import json
import unittest
from pathlib import Path
from sync import RENAMES, update


class SyncTest(unittest.TestCase):
    def setUp(self):
        self.plugin = json.loads(Path('index.json').read_bytes())['plugins'][0]
        self.plugin['versions'] = [dict(version='1.9.9', source=dict(commit='a'*40))]
        self.pkg = dict(name=self.plugin['name'], version='1.10.0', engines=dict(dsh='>=0.3.0'))

    def get(self, path):
        if path.endswith('/git/ref/heads/main'):
            return dict(object=dict(sha='b'*40))
        self.assertTrue(path.endswith('/contents/package.json?ref=' + 'b'*40))
        return dict(content=base64.b64encode(json.dumps(self.pkg).encode()))

    def test_new_release_and_repeat(self):
        old = self.plugin['versions'][0].copy()
        self.assertTrue(update(self.plugin, self.get))
        self.assertFalse(update(self.plugin, self.get))
        new, previous = self.plugin['versions']
        self.assertEqual(old, previous)
        self.assertEqual(new['source']['commit'], 'b'*40)
        self.assertEqual(new['engines'], self.pkg['engines'])
        self.assertEqual(new['version'], '1.10.0')

    def test_skip(self):
        for version in ('1.9.9', '0.9.0', '2.0.0-beta.1'):
            self.pkg['version'] = version
            self.assertFalse(update(self.plugin, self.get))

    def test_identity(self):
        self.pkg['name'] = 'other'
        self.assertRaises(ValueError, update, self.plugin, self.get)

    def test_rename_keeps_installable_history(self):
        for old, new in RENAMES.items():
            plugins = json.loads(Path('index.json').read_bytes())['plugins']
            plugin = next(p for p in plugins if p['name'] == old)
            history = json.loads(json.dumps(plugin['versions']))
            title = plugin['title'].copy()
            entries = [plugin]
            self.pkg.update(name=new, version=history[0]['version'])
            self.assertFalse(update(plugin, self.get, plugins=entries))
            self.assertEqual(len(entries), 1)
            self.pkg.update(version='99.0.0')
            self.assertTrue(update(plugin, self.get, plugins=entries))
            self.assertEqual(plugin['versions'], history)
            self.assertEqual(plugin['name'], old)
            self.assertIn(new, plugin['description']['zh'])
            current = entries[1]
            self.assertEqual(current['title'], title)
            self.assertEqual(current['name'], new)
            self.assertEqual([v['version'] for v in current['versions']], ['99.0.0'])
            self.assertFalse(update(plugin, self.fail, plugins=entries))
            self.assertFalse(update(current, self.get, plugins=entries))
            self.assertEqual(len(entries), 2)

    def test_reject_wrong_successor(self):
        self.pkg['name'] = 'dsh-other-together'
        self.assertRaises(ValueError, update, self.plugin, self.get, plugins=[self.plugin])

    def test_repository_mapping(self):
        for plugin in json.loads(Path('index.json').read_bytes())['plugins']:
            repo = plugin['repository']['url'].split('/')[-1]
            calls = []
            def fetch(path):
                calls.append(path)
                return dict(object=dict(sha=plugin['versions'][0]['source']['commit']))
            self.assertFalse(update(plugin, fetch))
            self.assertEqual(calls, ['repos/ChosenEcho/' + repo + '/git/ref/heads/main'])
            plugin['repository']['url'] += '-other'
            self.assertRaises(ValueError, update, plugin, fetch)
