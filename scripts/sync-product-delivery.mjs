#!/usr/bin/env node
import { readdir, readFile, mkdir, writeFile, rm } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const claudeRoot = path.join(root, 'plugins/product-delivery-claude');
const copilotRoot = path.join(root, 'plugins/product-delivery-copilot');
const sourceAgents = path.join(claudeRoot, 'agents');
const sharedReference = path.join(claudeRoot, 'shared/product-delivery-reference.md');
const copilotManifestSource = path.join(root, 'sources/product-delivery/copilot-plugin.json');
const copilotGuardSource = path.join(root, 'sources/product-delivery/copilot-guard.mjs');
const checkOnly = process.argv.includes('--check');
const errors = [];

async function normalizeClaudeSources(directory) {
    for (const relative of await allFiles(directory)) {
        if (!/\.(md|sh|mjs|json)$/.test(relative)) continue;
        const filePath = path.join(directory, relative);
        const original = await readFile(filePath, 'utf8');
        const expected = brand(original);
        if (expected === original) continue;
        if (checkOnly) errors.push(`Out of date Claude source: ${path.relative(root, filePath)}`);
        else {
            await writeFile(filePath, expected, 'utf8');
            console.log(`Updated ${path.relative(root, filePath)}`);
        }
    }
}

async function normalizeClaudeFile(filePath) {
    const original = await readFile(filePath, 'utf8');
    const expected = brand(original);
    if (expected === original) return;
    if (checkOnly) errors.push(`Out of date Product Delivery documentation: ${path.relative(root, filePath)}`);
    else {
        await writeFile(filePath, expected, 'utf8');
        console.log(`Updated ${path.relative(root, filePath)}`);
    }
}

function brand(text) {
    const protectedMemoryPath = '__PRODUCT_DELIVERY_WORKSPACE_PATH__';
    const legacyMemoryPath = '__PRODUCT_DELIVERY_LEGACY_WORKSPACE_PATH__';
    return text
        .replace(/\b(legacy|Legacy)(\s+`?)\.squad/g, `$1$2${legacyMemoryPath}`)
        .replace(/git mv \.squad/g, `git mv ${legacyMemoryPath}`)
        .replace(/\.squad/g, protectedMemoryPath)
        .replace(/squad-shared/g, 'product-delivery-shared')
        .replace(/\/squad:/g, '/product-delivery-claude:')
        .replace(/\bclaude --agent squad:([a-z-]+)/g, 'claude --agent product-delivery-claude:$1')
        .replace(/\bsquad\b/gi, 'Product Delivery')
        .replace(/\ba thirteen-person software development Product Delivery\b/gi, 'a thirteen-person software delivery team')
        .replace(/\bthe Product Delivery's\b/gi, "the team's")
        .replace(/\bProduct Delivery's\b/gi, "team's")
        .replace(/\bProduct Delivery members\b/gi, 'team members')
        .replace(/\bProduct Delivery member\b/gi, 'team member')
        .replace(/\bthe Product Delivery\b/gi, 'the team')
        .replace(/\bWhole Product Delivery\b/g, 'Whole team')
        .replace(/\bWhole product-delivery-claude\b/gi, 'Whole team')
        .replace(/([.!?]\s+)the team\b/g, '$1The team')
        .replaceAll(protectedMemoryPath, '.agents')
        .replaceAll(legacyMemoryPath, '.squad');
}

function forCopilot(text) {
    return brand(text)
        .replace(/claude --agent product-delivery-claude:([a-z-]+)/g, 'copilot --agent $1')
        .replace(/\/product-delivery-claude:([a-z-]+)/g, 'the $1 skill');
}

function renderCopilotAgent(source, filename) {
    const copilotText = forCopilot(source);
    const frontmatter = copilotText.match(/^(---\r?\n[\s\S]*?\r?\n---)(\r?\n[\s\S]*)$/);
    if (!frontmatter) {
        throw new Error(`Missing YAML frontmatter in ${filename}`);
    }
    if (/^hooks:/m.test(frontmatter[1])) {
        throw new Error(`Claude agent ${filename} must not define Copilot hooks`);
    }
    const agentId = filename.replace(/\.agent\.md$/, '');
    if (!new RegExp(`^name: ${agentId}$`, 'm').test(frontmatter[1])) {
        throw new Error(`Agent name does not match ${filename}`);
    }
    const scopedHooks = [
        'hooks:',
        '  PreToolUse:',
        '    - type: command',
        '      command: node "${PLUGIN_ROOT}/hooks/copilot-guard.mjs"',
        '      timeoutSec: 10',
    ].join('\n');
    const header = frontmatter[1].replace(/\r?\n---$/, `\n${scopedHooks}\n---`);
    const body = frontmatter[2].replace(/\r\n/g, '\n');
    return `${header}${body}`;
}

async function allFiles(directory, relative = '') {
    const entries = await readdir(path.join(directory, relative), { withFileTypes: true });
    const files = [];
    for (const entry of entries) {
        const child = path.posix.join(relative, entry.name);
        if (entry.isDirectory()) {
            files.push(...await allFiles(directory, child));
        } else if (entry.isFile()) {
            files.push(child);
        }
    }
    return files.sort();
}

async function syncTree(source, target, transform = (content) => content) {
    const sourceFiles = await allFiles(source);
    const targetFiles = await allFiles(target).catch((error) => {
        if (error.code === 'ENOENT') return [];
        throw error;
    });
    const sourceSet = new Set(sourceFiles);

    for (const relative of sourceFiles) {
        const sourcePath = path.join(source, relative);
        const targetPath = path.join(target, relative);
        const content = transform(await readFile(sourcePath, 'utf8'), relative);
        let existing;
        try {
            existing = await readFile(targetPath, 'utf8');
        } catch (error) {
            if (error.code !== 'ENOENT') throw error;
        }
        if (existing === content) continue;
        if (checkOnly) {
            errors.push(`Out of date or missing: ${path.relative(root, targetPath)}`);
        } else {
            await mkdir(path.dirname(targetPath), { recursive: true });
            await writeFile(targetPath, content, 'utf8');
            console.log(`Synced ${path.relative(root, targetPath)}`);
        }
    }

    for (const relative of targetFiles) {
        if (sourceSet.has(relative)) continue;
        const targetPath = path.join(target, relative);
        if (checkOnly) {
            errors.push(`Orphaned generated file: ${path.relative(root, targetPath)}`);
        } else {
            await rm(targetPath, { force: true });
            console.log(`Removed ${path.relative(root, targetPath)}`);
        }
    }
}

const sourceAgentFiles = (await readdir(sourceAgents)).filter((file) => file.endsWith('.agent.md')).sort();
if (sourceAgentFiles.length === 0) {
    throw new Error(`No Claude agent sources found in ${sourceAgents}`);
}

await normalizeClaudeSources(path.join(claudeRoot, 'agents'));
await normalizeClaudeSources(path.join(claudeRoot, 'skills'));
await normalizeClaudeSources(path.join(claudeRoot, 'shared'));
await normalizeClaudeSources(path.join(claudeRoot, 'hooks'));
await normalizeClaudeFile(path.join(root, 'docs/product-delivery-questions.md'));

const reference = brand((await readFile(sharedReference, 'utf8')).trimEnd());
for (const filename of sourceAgentFiles) {
    const filePath = path.join(sourceAgents, filename);
    const original = await readFile(filePath, 'utf8');
    const source = brand(original);
    const marker = /<!-- product-delivery-shared:start[\s\S]*?<!-- product-delivery-shared:end -->/;
    if (!marker.test(source)) {
        throw new Error(`Missing product-delivery shared markers in ${filename}`);
    }
    const withReference = source.replace(marker, reference);
    if (withReference !== original) {
        if (checkOnly) {
            errors.push(`Out of date Claude source: ${path.relative(root, filePath)}`);
        } else {
            await writeFile(filePath, withReference, 'utf8');
            console.log(`Updated ${path.relative(root, filePath)}`);
        }
    }
}

const copilotManifest = JSON.parse(await readFile(copilotManifestSource, 'utf8'));
const copilotManifestPath = path.join(copilotRoot, 'plugin.json');
const existingManifest = await readFile(copilotManifestPath, 'utf8').catch((error) => {
    if (error.code === 'ENOENT') return undefined;
    throw error;
});
const expectedManifest = `${JSON.stringify(copilotManifest, null, 2)}\n`;
if (existingManifest !== expectedManifest) {
    if (checkOnly) errors.push(`Out of date or missing: ${path.relative(root, copilotManifestPath)}`);
    else {
        await mkdir(copilotRoot, { recursive: true });
        await writeFile(copilotManifestPath, expectedManifest, 'utf8');
        console.log(`Synced ${path.relative(root, copilotManifestPath)}`);
    }
}

await syncTree(path.join(claudeRoot, 'skills'), path.join(copilotRoot, 'skills'), forCopilot);
await syncTree(sourceAgents, path.join(copilotRoot, 'com.github.copilot/agents'), (content, filename) => renderCopilotAgent(content, filename));

const copilotGuardPath = path.join(copilotRoot, 'hooks/copilot-guard.mjs');
const copilotGuard = await readFile(copilotGuardSource, 'utf8');
const installedGuard = await readFile(copilotGuardPath, 'utf8').catch((error) => {
    if (error.code === 'ENOENT') return undefined;
    throw error;
});
if (installedGuard !== copilotGuard) {
    if (checkOnly) errors.push(`Out of date or missing: ${path.relative(root, copilotGuardPath)}`);
    else {
        await mkdir(path.dirname(copilotGuardPath), { recursive: true });
        await writeFile(copilotGuardPath, copilotGuard, 'utf8');
        console.log(`Synced ${path.relative(root, copilotGuardPath)}`);
    }
}

if (checkOnly && errors.length > 0) {
    for (const error of errors) console.error(error);
    process.exitCode = 1;
} else if (checkOnly) {
    console.log('Product Delivery Claude and Copilot packages are synchronized.');
}
