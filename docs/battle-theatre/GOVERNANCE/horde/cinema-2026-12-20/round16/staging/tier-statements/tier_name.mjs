// Reads tier statements (a JSON array of strings on stdin or in argv[2]) the way the product reads them: app/src/ui/extensions.mjs tierName.
// Prints a JSON object {statement: tier-or-null}. Usage: node tier_name.mjs <app-root> < statements.json   (app-root: docs/battle-theatre/app)
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const app = path.resolve(process.argv[2] || '.');
const ext = await import(pathToFileURL(path.join(app, 'src', 'ui', 'extensions.mjs')).href);
const stm = JSON.parse(fs.readFileSync(0, 'utf8')), out = {};
for (const s of stm) out[s] = ext.tierName(s);
process.stdout.write(JSON.stringify(out));
