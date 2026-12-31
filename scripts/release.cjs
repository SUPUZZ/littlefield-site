#!/usr/bin/env node
'use strict';
// Check and push the committed site tree. Uncommitted files are ignored.
const os = require('node:os');
const path = require('node:path');
const {spawnSync} = require('node:child_process');

const ROOT = path.resolve(__dirname, '..');
const DRY = process.argv.includes('--dry-run');

function run(command, args, cwd) {
  const result = spawnSync(command, args, {cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe']});
  if (result.error) throw result.error;
  const output = `${result.stdout ?? ''}${result.stderr ?? ''}`;
  if (result.status !== 0) {
    const error = new Error(`${command} ${args.join(' ')} failed (exit ${result.status})`);
    error.output = output;
    throw error;
  }
  return output;
}
function git(args) {
  return run('git', args, ROOT).trim();
}

(async () => {
  let worktree = null;
  try {
    const branch = git(['branch', '--show-current']);
    if (!branch) throw new Error('HEAD is detached; check out a branch before releasing.');
    const sha = git(['rev-parse', '--short', 'HEAD']);
    const dirty = git(['status', '--short']);
    if (dirty) console.log(`site: checking ${sha}; uncommitted changes are ignored`);
    else console.log(`site: checking ${sha}`);

    const target = path.join(os.tmpdir(), `lf-site-release-${process.pid}-${Date.now()}`);
    git(['worktree', 'add', '--detach', target, sha]);
    worktree = target;
    run('python3', ['scripts/check-links.py'], target);
    run('bash', ['scripts/stage.sh'], target);
    console.log('site: check-links and dist staging passed');
    git(['worktree', 'remove', '--force', target]);
    worktree = null;

    if (DRY) {
      console.log('site: dry run complete; nothing pushed');
      return;
    }
    git(['push', 'origin', branch]);
    console.log(`site: pushed ${branch}`);
  } catch (error) {
    console.error(`site release failed: ${error.message}`);
    if (error.output) console.error(error.output.slice(-4000));
    process.exitCode = 1;
  } finally {
    if (worktree) {
      try { git(['worktree', 'remove', '--force', worktree]); } catch {}
    }
  }
})();
