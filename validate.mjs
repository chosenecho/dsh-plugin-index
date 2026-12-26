import {parseMarketIndex} from '@deepseek-ai/dsh-plugin-market-index';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';

const registry = JSON.parse(readFileSync(new URL('./registry.json', import.meta.url), 'utf8'));
const catalog = JSON.parse(readFileSync(process.argv[2] ?? 'index.json', 'utf8'));
const remaining = new Set(Object.keys(registry));
assert.equal(remaining.size, 6, 'The catalog must contain six registered packages');
const repositories = new Set();
for (const plugin of catalog.plugins) {
  const {name, versions, repository} = plugin;
  assert(remaining.delete(name), 'Unexpected or duplicate package: ' + name);
  const url = 'https://github.com/ChosenEcho/' + registry[name].repo;
  assert.equal(repository.url, url, name);
  assert(!repositories.has(url), 'Multiple packages for ' + url);
  repositories.add(url);
  assert.equal(versions.length, 1, name + ' must have exactly one release');
  const release = versions[0];
  assert.match(release.version, /^(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}$/, name);
  assert.equal(release.source.type, 'git', name);
  assert.equal(release.source.url, url, name);
  assert.match(release.source.commit, /^[a-f0-9]{40}$/, name);
  assert(release.engines.dsh.trim(), 'Missing DSH compatibility: ' + name);
}
assert.equal(remaining.size, 0, 'Missing packages: ' + [...remaining].join(', '));
for (const url of ['https://chosenecho.github.io/dsh-plugin-index/index.json',
                   'git+https://github.com/ChosenEcho/dsh-plugin-index.git']) {
  const index = parseMarketIndex(catalog, url);
  assert.equal(index.plugins.length, 6);
  console.log(url, index.plugins.length);
}
