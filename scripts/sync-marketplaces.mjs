#!/usr/bin/env node
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sourcePath = path.join(root, '.claude-plugin/marketplace.json');
const targetPath = path.join(root, '.github/plugin/marketplace.json');
const checkOnly = process.argv.includes('--check');
const source = JSON.parse(await readFile(sourcePath, 'utf8'));
const productEntries = source.plugins.filter((plugin) => plugin.name === 'product-delivery-claude');

if (productEntries.length !== 1) {
    throw new Error(`Expected one product-delivery-claude marketplace entry, found ${productEntries.length}`);
}

const copilotCatalog = {
    ...source,
    // A -claude package with no Copilot counterpart stays out of the Copilot catalog.
    plugins: source.plugins.filter(({ name }) => name === 'product-delivery-claude' || !name.endsWith('-claude')).map((plugin) => plugin.name === 'product-delivery-claude'
        ? {
            ...plugin,
            name: 'product-delivery-copilot',
            description: 'A full software delivery team for GitHub Copilot CLI and VS Code, with portable workflow skills and Copilot-specific custom agents.',
            source: './plugins/product-delivery-copilot',
        }
        : plugin),
};
const expected = `${JSON.stringify(copilotCatalog, null, 2)}\n`;
const actual = await readFile(targetPath, 'utf8').catch((error) => {
    if (error.code === 'ENOENT') return undefined;
    throw error;
});

if (actual?.replace(/\r\n/g, '\n') === expected) {
    if (checkOnly) console.log('Claude and Copilot catalogs contain their respective Product Delivery packages.');
    process.exit(0);
}

if (checkOnly) {
    console.error('Copilot catalog is out of date; run node scripts/sync-marketplaces.mjs.');
    process.exitCode = 1;
} else {
    await mkdir(path.dirname(targetPath), { recursive: true });
    await writeFile(targetPath, expected, 'utf8');
    console.log(`Synced ${path.relative(root, targetPath)}`);
}
