import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { commitProblems, commitSubject, preBashAdvice, sessionStartAdvice } from '../plugins/product-delivery-claude/hooks/advisory.mjs';

const root = path.resolve('plugins/product-delivery-claude');
const hook = path.join(root, 'hooks/advisory.mjs');

function runHook(event, input, env = {}) {
  const result = spawnSync(process.execPath, [hook, event], {
    input: JSON.stringify(input),
    encoding: 'utf8',
    env: { ...process.env, CLAUDE_PROJECT_DIR: '', ...env },
  });
  assert.equal(result.status, 0, result.stderr);
  return result.stdout ? JSON.parse(result.stdout).hookSpecificOutput : undefined;
}

function projectWithAgents() {
  const project = mkdtempSync(path.join(os.tmpdir(), 'pd-hooks-'));
  mkdirSync(path.join(project, '.agents'));
  return project;
}

test('commit messages: reads the subject from -m in each quoting style', () => {
  assert.equal(commitSubject('git commit -m "Add login form"'), 'Add login form');
  assert.equal(commitSubject("git commit -m 'Add login form'"), 'Add login form');
  assert.equal(commitSubject('git commit --message="Add login form"'), 'Add login form');
  assert.equal(commitSubject('git commit -m "Add login form\\n\\nBody text"'), 'Add login form');
  assert.equal(commitSubject('git commit'), undefined);
});

test('commit messages: flags lazy, past-tense, long, and punctuated subjects', () => {
  assert.deepEqual(commitProblems('Add login form'), []);
  assert.match(commitProblems('fix stuff')[0], /says nothing/);
  assert.match(commitProblems('wip')[0], /says nothing/);
  assert.match(commitProblems('Added login form')[0], /imperative/);
  assert.match(commitProblems('Fixing the build')[0], /imperative/);
  assert.match(commitProblems('Add login form.')[0], /trailing period/);
  assert.match(commitProblems('x'.repeat(80))[0], /72/);
  assert.deepEqual(commitProblems('Speed up the report query'), []);
});

test('pre-bash advice: commit hygiene and a push reminder, nothing for other commands', () => {
  assert.match(preBashAdvice('git commit -m "updates"'), /Commit hygiene/);
  assert.equal(preBashAdvice('git commit -m "Add login form"'), undefined);
  assert.equal(preBashAdvice('git commit --amend --no-edit'), undefined);
  assert.equal(preBashAdvice('git commit'), undefined);
  assert.match(preBashAdvice('git push origin story/S-1-login'), /standards/);
  assert.equal(preBashAdvice('npm test'), undefined);
});

test('pre-bash hook: only advises Product Delivery agents in a project with .agents/', () => {
  const project = projectWithAgents();
  const input = { agent_type: 'product-delivery-claude:barry', cwd: project, tool_input: { command: 'git commit -m "wip"' } };
  const advice = runHook('pre-bash', input);
  assert.equal(advice.hookEventName, 'PreToolUse');
  assert.match(advice.additionalContext, /Commit hygiene/);

  assert.equal(runHook('pre-bash', { ...input, agent_type: 'someone-else:agent' }), undefined);
  assert.equal(runHook('pre-bash', { ...input, agent_type: undefined }), undefined);
  assert.equal(runHook('pre-bash', { ...input, cwd: os.tmpdir() }), undefined);
});

test('session-start: silent without .agents/, orients with it', () => {
  const bare = mkdtempSync(path.join(os.tmpdir(), 'pd-bare-'));
  assert.equal(sessionStartAdvice(bare), undefined);
  assert.equal(runHook('session-start', { cwd: bare }), undefined);

  const project = projectWithAgents();
  assert.match(sessionStartAdvice(project), /No `\.agents\/standards\.md` yet/);

  writeFileSync(path.join(project, '.agents/standards.md'), '# Standards\n');
  writeFileSync(path.join(project, '.agents/log.md'), '# log\n### 2026-12-01: Kickoff complete\n### 2026-12-02: Story S-1 merged\n');
  const advice = runHook('session-start', { cwd: project });
  assert.equal(advice.hookEventName, 'SessionStart');
  assert.match(advice.additionalContext, /\.agents\/standards\.md`; they add to/);
  assert.doesNotMatch(advice.additionalContext, /Story S-1 merged|Kickoff complete/, 'file contents must not be echoed into the agent context');
});

test('hooks.json registers the guards and the advisory hooks, and every script exists', () => {
  const config = JSON.parse(readFileSync(path.join(root, 'hooks/hooks.json'), 'utf8'));
  const commands = Object.values(config.hooks).flat().flatMap((group) => group.hooks.map((h) => h.command)).join('\n');
  for (const script of ['component-guard.sh', 'git-guard.sh', 'advisory.mjs']) {
    assert.match(commands, new RegExp(script.replace('.', '\\.')));
    assert.equal(existsSync(path.join(root, 'hooks', script)), true);
  }
  assert.ok(config.hooks.SessionStart);
});

test('every agent has its own comms-ready definition and the new roster is complete', () => {
  const agents = readdirSync(path.join(root, 'agents')).filter((f) => f.endsWith('.agent.md')).map((f) => f.replace('.agent.md', ''));
  for (const name of ['bea', 'rex', 'enzo', 'tress', 'optimus', 'pia', 'sasha', 'sue', 'cora', 'dana', 'rhea', 'ally']) assert.ok(agents.includes(name), `${name} is missing`);
  const reference = readFileSync(path.join(root, 'shared/product-delivery-reference.md'), 'utf8');
  for (const name of agents) {
    assert.match(reference, new RegExp(`\\| ${name[0].toUpperCase()}${name.slice(1)} \\|`), `${name} is not in the team table`);
    const text = readFileSync(path.join(root, 'agents', `${name}.agent.md`), 'utf8');
    assert.match(text, new RegExp(`^name: ${name}\\r?$`, 'm'));
    assert.doesNotMatch(text, /thirteen|eighteen/i, `${name} still hard-codes the team size`);
  }
});

test('every skill has frontmatter with a name that matches its folder', () => {
  const skillsDir = path.join(root, 'skills');
  for (const dir of readdirSync(skillsDir)) {
    const text = readFileSync(path.join(skillsDir, dir, 'SKILL.md'), 'utf8');
    assert.match(text, new RegExp(`^---\\r?\\nname: ${dir}\\r?\\n`), `${dir}: name does not match its folder`);
    assert.match(text, /^description: .{40,}/m, `${dir}: description is missing or too short`);
  }
  for (const skill of ['spec', 'standards', 'code-review', 'consistency-audit', 'systematic-debugging', 'discover', 'incident', 'support', 'compliance-review', 'accessibility-audit']) {
    assert.ok(existsSync(path.join(skillsDir, skill, 'SKILL.md')), `${skill} is missing`);
  }
});

test('the shared block stays compact however large the team gets', () => {
  const reference = readFileSync(path.join(root, 'shared/product-delivery-reference.md'), 'utf8');
  assert.ok(reference.length < 9000, `shared block is ${reference.length} bytes; move detail into the kickoff workspace map instead`);
});

test('every file in the shared workspace table is described in the kickoff workspace map', () => {
  const reference = readFileSync(path.join(root, 'shared/product-delivery-reference.md'), 'utf8');
  const kickoff = readFileSync(path.join(root, 'skills/kickoff/SKILL.md'), 'utf8');
  const mapStart = kickoff.indexOf('## Workspace map');
  assert.ok(mapStart > 0, 'kickoff has no workspace map');
  const map = kickoff.slice(mapStart);
  const paths = [...reference.matchAll(/^\| `(\.agents\/[^`]+)` \|/gm)].map((m) => m[1]);
  assert.ok(paths.length > 25, 'expected the workspace table to list the team files');
  for (const p of paths) assert.ok(map.includes(`\`${p}\``), `${p} is missing from the kickoff workspace map`);
});

test('every agent lists its owned file in the shared workspace table', () => {
  const reference = readFileSync(path.join(root, 'shared/product-delivery-reference.md'), 'utf8');
  const owned = { pia: 'product', sasha: 'reliability', sue: 'support', cora: 'compliance', dana: 'analytics', rhea: 'releases', ally: 'accessibility' };
  for (const [agent, file] of Object.entries(owned)) {
    assert.match(reference, new RegExp(`\\\`\\.agents/${file}\\.md\\\` \\| ${agent[0].toUpperCase()}${agent.slice(1)} \\|`), `${file}.md is not owned by ${agent}`);
  }
});

test('tracker skill defines both modes, the ADO rules, and the safety rules', () => {
  const text = readFileSync(path.join(root, 'skills/tracker/SKILL.md'), 'utf8');
  for (const phrase of ['Local mode', 'Azure DevOps mode', 'AZURE_DEVOPS_EXT_PAT', 'az boards', 'Never write the token',
    'Stop and tell Mira', 'ID and severity only', 'No Tracker section means local mode', 'Status mapping', 'Story type']) {
    assert.ok(text.includes(phrase), `tracker skill is missing: ${phrase}`);
  }
  for (const event of ['Create a Feature', 'Create the story', 'Move the card', 'Add a comment', 'Create a Bug']) {
    assert.ok(text.includes(event), `tracker skill does not cover: ${event}`);
  }
});

test('the shared block points at the tracker skill and stays within budget', () => {
  const reference = readFileSync(path.join(root, 'shared/product-delivery-reference.md'), 'utf8');
  assert.match(reference, /Tracker section/);
  assert.match(reference, /`tracker` skill/);
  assert.ok(reference.length < 9000, `shared block is ${reference.length} bytes`);
});

test('kickoff offers the tracker choice and the README template has a Tracker section', () => {
  const kickoff = readFileSync(path.join(root, 'skills/kickoff/SKILL.md'), 'utf8');
  assert.match(kickoff, /\| Pam \| .*where stories, bugs and docs live/);
  assert.match(kickoff, /Azure DevOps/);
  assert.match(kickoff, /\r?\n## Tracker\r?\nMode: local \| azure-devops/);
  assert.match(kickoff, /`tracker` skill/);
});

test('workflows that touch stories or bugs defer to the tracker skill', () => {
  for (const skill of ['plan', 'bug', 'status', 'retro', 'incident', 'release']) {
    const text = readFileSync(path.join(root, 'skills', skill, 'SKILL.md'), 'utf8');
    assert.match(text, /`tracker` skill/, `${skill} does not mention the tracker skill`);
  }
  for (const agent of ['pam', 'terry', 'mira']) {
    const text = readFileSync(path.join(root, 'agents', `${agent}.agent.md`), 'utf8');
    assert.match(text, /`tracker` skill/, `${agent} does not mention the tracker skill`);
  }
});

test('feature uses a feature branch, an explicit loop, and a once-per-feature optimization gate', () => {
  const text = readFileSync(path.join(root, 'skills/feature/SKILL.md'), 'utf8');
  for (const phrase of ['feature/<id>', 'story/<id>', 'Optimization gate', 'Optimus', 'combined diff', 'single pull request',
    'until every acceptance criterion passes', 'escalate to the human', '`tracker` skill']) {
    assert.ok(text.includes(phrase), `feature is missing: ${phrase}`);
  }
  assert.ok(text.indexOf('Optimization gate') > text.indexOf('Accept'), 'the gate comes after acceptance');
  assert.ok(text.indexOf('Optimization gate') < text.indexOf('Finish'), 'the gate comes before the pull request');
});

test('Optimus describes the gate, and the shared PR rule waits for it', () => {
  const optimus = readFileSync(path.join(root, 'agents/optimus.agent.md'), 'utf8');
  assert.match(optimus, /feature gate/i);
  assert.match(optimus, /files? (a )?bugs?/i);
  assert.match(optimus, /never fix|doesn't fix|does not fix/i);
  const reference = readFileSync(path.join(root, 'shared/product-delivery-reference.md'), 'utf8');
  assert.match(reference, /optimization gate passes/);
  assert.ok(reference.length < 9000);
});

test('review fixes: no unqualified writes to bugs.md, a named merger, a Mira lane that knows the gate', () => {
  const allowed = new Set(['skills/kickoff/SKILL.md', 'skills/tracker/SKILL.md', 'shared/product-delivery-reference.md']);
  const files = [...readdirSync(path.join(root, 'agents')).map((f) => `agents/${f}`), ...readdirSync(path.join(root, 'skills')).map((d) => `skills/${d}/SKILL.md`)];
  for (const file of files) {
    const text = readFileSync(path.join(root, file), 'utf8');
    if (allowed.has(file) || !text.includes('bugs.md')) continue;
    assert.match(text, /`tracker` skill/, `${file} mentions bugs.md without the tracker skill`);
  }
  for (const file of ['agents/eric.agent.md', 'skills/systematic-debugging/SKILL.md']) {
    assert.match(readFileSync(path.join(root, file), 'utf8'), /`tracker` skill/, `${file} must defer to the tracker skill`);
  }
  const terry = readFileSync(path.join(root, 'agents/terry.agent.md'), 'utf8');
  assert.match(terry, /Add to `\.agents\/bugs\.md` in local mode/);
  const reference = readFileSync(path.join(root, 'shared/product-delivery-reference.md'), 'utf8');
  assert.match(reference, /except Mira merging an accepted story into its `feature\/<id>` branch/);
  const mira = readFileSync(path.join(root, 'agents/mira.agent.md'), 'utf8');
  assert.match(mira, /feature\/<id>/);
  assert.match(mira, /optimization gate/);
});

test('review fixes: tracker skill commands, scope of the Mira paragraph, and security handling', () => {
  const tracker = readFileSync(path.join(root, 'skills/tracker/SKILL.md'), 'utf8');
  const beforeSetup = tracker.slice(0, tracker.indexOf('### Setup'));
  assert.doesNotMatch(beforeSetup, /ask to switch to Mira/);
  assert.match(tracker, /az boards work-item update/);
  assert.match(tracker, /--state/);
  assert.doesNotMatch(tracker, /az devops configure/);
  assert.match(tracker, /\[ -n "\$AZURE_DEVOPS_EXT_PAT" \]/);
  assert.match(tracker, /Mira then tells the human/);
  assert.match(tracker, /definition of done/);
  const bug = readFileSync(path.join(root, 'skills/bug/SKILL.md'), 'utf8');
  assert.match(bug, /shared ADO project/);
  assert.match(bug, /ID and severity only until Seth/);
  const feature = readFileSync(path.join(root, 'skills/feature/SKILL.md'), 'utf8');
  assert.match(feature, /steps 7 to 11/);
  assert.match(feature, /fix branch from `feature\/<id>`/);
});
