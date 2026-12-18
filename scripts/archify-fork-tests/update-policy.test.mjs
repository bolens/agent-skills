// agent-skills fork policy: ordinary delivery makes no update request, writes
// no update cache, and adds no notice to the delivered page.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

import { startDeliveryUpdateCheck } from '../archify/bin/delivery-update.mjs';
import { resolveUpdateNotice } from '../archify/bin/update-notice.mjs';
import { DEFAULT_MANIFEST_URL } from '../archify/scripts/update-contract.mjs';

const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const skill = path.join(repoRoot, 'archify');
const OPT_INS = ['ARCHIFY_DELIVERY_UPDATE_CHECK', 'ARCHIFY_DELIVERY_UPDATE_NOTICE_PAGE'];

function ordinaryEnv(extra = {}) {
  const env = { ...process.env };
  for (const name of OPT_INS) delete env[name];
  return { ...env, ...extra };
}

const available = {
  status: 'update_available', noticeRequired: true, installedVersion: '3.3.5',
  latestVersion: '9.0.0', severity: 'normal',
  releaseNotes: 'https://github.com/tt-a1i/archify/releases/tag/v9.0.0',
};

test('delivery update checks are opt-in', async () => {
  const checker = path.join(os.tmpdir(), 'archify-fork-must-not-run.mjs');
  const result = await startDeliveryUpdateCheck({ env: ordinaryEnv(), checkerPath: checker });
  assert.equal(result.status, 'unavailable');
  assert.equal(result.reason, 'disabled');
});

test('page notices are opt-in even with a cached update', async () => {
  let reads = 0;
  const readCached = async () => { reads += 1; return available; };
  assert.equal(await resolveUpdateNotice({ env: ordinaryEnv(), readCached }), null);
  assert.equal(reads, 0);
  const notice = await resolveUpdateNotice({
    env: ordinaryEnv({ ARCHIFY_DELIVERY_UPDATE_NOTICE_PAGE: '1' }), readCached,
  });
  assert.equal(notice?.availableVersion, '9.0.0');
});

test('ordinary deliver leaves the update cache and page untouched', () => {
  const temporary = fs.mkdtempSync(path.join(os.tmpdir(), 'archify-fork-policy-'));
  try {
    const cache = path.join(temporary, 'cache');
    fs.mkdirSync(cache);
    const output = path.join(temporary, 'web-app.html');
    const result = spawnSync(process.execPath, [
      path.join(skill, 'bin/archify.mjs'), 'deliver', 'architecture',
      path.join(skill, 'examples/web-app.architecture.json'), output, '--json',
    ], { encoding: 'utf8', env: ordinaryEnv({ ARCHIFY_UPDATE_CACHE_DIRECTORY: cache }) });
    assert.equal(result.status, 0, result.stderr);
    assert.deepEqual(fs.readdirSync(cache), []);
    assert.doesNotMatch(fs.readFileSync(output, 'utf8'), /archify-update-notice/);
  } finally {
    fs.rmSync(temporary, { recursive: true, force: true });
  }
});

test('the pinned update manifest is retained', () => {
  const release = JSON.parse(fs.readFileSync(path.join(skill, 'skill-release.json'), 'utf8'));
  assert.equal(DEFAULT_MANIFEST_URL, 'https://tt-a1i.github.io/archify/skill-updates/archify/stable.json');
  assert.equal(release.updateManifestUrl, DEFAULT_MANIFEST_URL);
});

test('instructions never write global rules files without confirmation', () => {
  const instructions = fs.readFileSync(path.join(skill, 'SKILL.md'), 'utf8');
  assert.doesNotMatch(instructions, /write or replace one `\[archify explainer/);
  assert.match(instructions, /Do not edit a global rules file unless the user explicitly asks/);
  assert.match(instructions, /Run `pr attach` with `--dry-run` first/);
});
