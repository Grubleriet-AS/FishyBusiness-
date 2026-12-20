// runs one unit test file with a minimal t.ok, against a given build.mjs text (mutations)
import { pathToFileURL } from 'node:url';
const mod = await import(pathToFileURL(process.argv[2]).href + '?' + Date.now());
let ok = 0, bad = 0; const t = { ok(c, m){ if (c) ok++; else { bad++; console.log('  FEIL ' + m); } } };
mod.default(t); console.log(`${ok} OK, ${bad} FEIL`);
