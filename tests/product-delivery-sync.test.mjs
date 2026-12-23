import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import test from 'node:test';

const root = path.resolve('.');
const claudeRoot = path.join(root, 'plugins/product-delivery-claude');
const copilotRoot = path.join(root, 'plugins/product-delivery-copilot');
const claudeCatalog = JSON.parse(readFileSync(path.join(root, '.claude-plugin/marketplace.json'), 'utf8'));
const copilotCatalog = JSON.parse(readFileSync(path.join(root, '.github/plugin/marketplace.json'), 'utf8'));

function manifestAt(pluginRoot, relativePath, expectedName) {
    const manifest = JSON.parse(readFileSync(path.join(pluginRoot, relativePath), 'utf8'));
    assert.equal(manifest.name, expectedName);
    return manifest;
}

test('Claude and Copilot are separate packages with platform manifests', () => {
    manifestAt(claudeRoot, '.claude-plugin/plugin.json', 'product-delivery-claude');
    const copilotManifest = manifestAt(copilotRoot, 'plugin.json', 'product-delivery-copilot');
    const copilotManifestSource = JSON.parse(readFileSync(path.join(root, 'sources/product-delivery/copilot-plugin.json'), 'utf8'));
    assert.equal(copilotManifest.$schema, 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json');
    assert.deepEqual(copilotManifest, copilotManifestSource);
});

test('Copilot package contains a counterpart for every Claude agent and skill', () => {
    const claudeAgents = readdirSync(path.join(claudeRoot, 'agents')).filter((file) => file.endsWith('.agent.md')).sort();
    const copilotAgents = readdirSync(path.join(copilotRoot, 'com.github.copilot/agents')).filter((file) => file.endsWith('.agent.md')).sort();
    const claudeSkills = readdirSync(path.join(claudeRoot, 'skills')).sort();
    const copilotSkills = readdirSync(path.join(copilotRoot, 'skills')).sort();

    assert.deepEqual(copilotAgents, claudeAgents);
    assert.deepEqual(copilotSkills, claudeSkills);
    assert.ok(claudeAgents.length > 0);
    assert.ok(claudeSkills.length > 0);
});

test('both packages use .agents project data paths and preserve the standard skills subtree', () => {
    const claudeMira = readFileSync(path.join(claudeRoot, 'agents/mira.agent.md'), 'utf8');
    const mira = readFileSync(path.join(copilotRoot, 'com.github.copilot/agents/mira.agent.md'), 'utf8');
    assert.match(mira, /copilot --agent mira/);
    assert.doesNotMatch(mira, /claude --agent squad:/);
    assert.doesNotMatch(mira, /\/product-delivery-claude:/);
    assert.doesNotMatch(mira, /\bSquad\b/);
    assert.match(claudeMira, /\.agents\//);
    assert.match(mira, /\.agents\//);
    assert.doesNotMatch(claudeMira, /\.squad\//);
    assert.doesNotMatch(mira, /\.squad\//);
    assert.match(readFileSync(path.join(root, 'README.md'), 'utf8'), /\.agents\/skills/);
});

test('kickoff explains collision-safe migration and keeps skills in place', () => {
    const kickoff = readFileSync(path.join(claudeRoot, 'skills/kickoff/SKILL.md'), 'utf8');
    assert.match(kickoff, /\.agents\/skills/);
    assert.match(kickoff, /Never overwrite/);
    assert.match(kickoff, /destination conflicts/);
    assert.match(kickoff, /Legacy `\.squad\//);
    assert.match(kickoff, /git mv \.squad \.agents/);
});

test('each marketplace catalog lists only its platform-specific package', () => {
    assert.deepEqual(claudeCatalog.plugins.map(({ name, source }) => ({ name, source })), [
        { name: 'product-delivery-claude', source: './plugins/product-delivery-claude' },
        { name: 'maker-skills-claude', source: './plugins/maker-skills-claude' },
    ]);
    assert.deepEqual(copilotCatalog.plugins.map(({ name, source }) => ({ name, source })), [
        { name: 'product-delivery-copilot', source: './plugins/product-delivery-copilot' },
    ]);
});

test('ordinary prose is not rewritten as a Claude agent namespace', () => {
    const questions = readFileSync(path.join(root, 'docs/product-delivery-questions.md'), 'utf8');
    assert.match(questions, /Whole team:/);
    assert.doesNotMatch(questions, /Whole product-delivery-claude:/);
});

test('Devon is present in both generated agent packages', () => {
    const sourceAgentFiles = readdirSync(path.join(claudeRoot, 'agents'));
    const copilotAgentFiles = readdirSync(path.join(copilotRoot, 'com.github.copilot/agents'));
    assert.ok(sourceAgentFiles.includes('devon.agent.md'));
    assert.ok(copilotAgentFiles.includes('devon.agent.md'));
    const claudeDevon = readFileSync(path.join(claudeRoot, 'agents/devon.agent.md'), 'utf8');
    const copilotDevon = readFileSync(path.join(copilotRoot, 'com.github.copilot/agents/devon.agent.md'), 'utf8');
    assert.match(claudeDevon, /name: devon/);
    assert.match(copilotDevon, /name: devon/);
});