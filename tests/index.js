/** Lets `node --test tests/` run everything: Node takes the folder for a module and starts this file. */
import { readdirSync } from 'node:fs';

for (const file of readdirSync(import.meta.dirname)) if (file.endsWith('.test.js')) await import(`./${file}`);
