// «Hvorfor?» by the refusals and «Les mer» in Ordboka (OV5, steg 244, 14.12.2026; ui/07e-hjelpknapp.js HVORFOR, ui/05k-ordbok.js ORDBOK's
// fifth field): every place and every word points at a page that is there, and the build stops one that does not
// (tools/handbok/sider.mjs henvisninger). Counts the words of Ordboka without a page, so the gap shows.
// Seen red before the pages were written: lesAlle stopped on «autonav-nei», «driftsplanen-stopper» and «lott» («peker på …, som ikke er en side»).
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, copyFileSync, rmSync, readdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import * as sider from '../../tools/handbok/sider.mjs';

const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src');

export default function (t){
  const { henvisninger, lesAlle } = sider;
  t.ok(typeof henvisninger === 'function', 'lasteren har henvisninger');
  if (typeof henvisninger !== 'function') return;
  const h = henvisninger(SRC);
  t.ok(Array.isArray(h), 'tabellen HVORFOR og ORDBOK er funnet', h && h.length);
  if (!h) return;
  // the six places of OV5, each with a page
  const steder = h.filter(x => x[0].startsWith('hvorfor:')).map(x => x[0].slice(8)).sort();
  t.eq(steder, ['autonav', 'bolge', 'drift', 'inndratt', 'kvotefull', 'levering'], 'de seks stedene: Autonav, bølgegrensa, driftsplanen, inndratt, kvota full, levering');
  const ids = new Set(lesAlle(SRC).map(s => s.id));
  const borte = h.filter(x => !ids.has(x[1]));
  t.eq(borte, [], 'hvert sted og hvert ord peker på en side som finnes');
  // the words of the plan's list have a page (åpen gruppe, hjemmel, lott, sløyd, rund vekt)
  const ord = new Map(h.filter(x => x[0].startsWith('ord:')).map(x => [x[0].slice(4).split('|')[0], x[1]]));
  // (OV6, steg 245: the words a new page explains; seen red before the rows had their fifth field)
  for (const [w, s] of [['åpen gruppe', 'hjemmel'], ['hjemmel(?:en', 'hjemmel'], ['lott(?:en', 'lott'], ['sløy(?:d', 'lasterommet-fullt'], ['rund ?vekt', 'lasterommet-fullt'],
    ['bløgg', 'is-og-kvalitet'], ['teine', 'teiner-og-krabbe'], ['haler', 'halere'], ['ekkolodd', 'ekkoloddet'], ['leia', 'lang-rute'], ['kvotefaktor', 'mer-kvote'], ['strukturkvot', 'mer-kvote'], ['høvedsmann', 'mannskapet'], ['fangstfelt', 'sluttseddelen-og-trekkene']])
    t.ok([...ord].some(([k, v]) => k.startsWith(w) && v === s), 'ordet ' + w.replace(/[(?:\\]/g, '') + ' har «Les mer» til ' + s);
  // the count: the words of Ordboka without a page (the gap OV6 fills)
  const ob = readFileSync(join(SRC, 'js', 'ui', '05k-ordbok.js'), 'utf8').match(/const ORDBOK = \[(.*?)\n\];/s)[1].split('\n').filter(l => /^  \['/.test(l));
  const uten = ob.length - ord.size;
  t.ok(ord.size >= 28 && uten >= 0, 'Ordboka: ' + ord.size + ' av ' + ob.length + ' ord har en side, ' + uten + ' har ingen ennå');
  // a copy of the game's files and all the pages: a place or a word pointing at a page that is not there stops the build (lesAlle, as
  // build.mjs runs it)
  const d = mkdtempSync(join(tmpdir(), 'hvf-'));
  try {
    mkdirSync(join(d, 'handbok')); mkdirSync(join(d, 'js', 'ui', 'phone'), {recursive:true});
    for (const f of ['ui/07e-hjelpknapp.js', 'ui/05k-ordbok.js', 'ui/phone/00-shell.js', 'ui/phone/11-rederi.js']) copyFileSync(join(SRC, 'js', f), join(d, 'js', f));
    for (const f of readdirSync(join(SRC, 'handbok'))) if (f.endsWith('.json')) copyFileSync(join(SRC, 'handbok', f), join(d, 'handbok', f));
    const prov = () => { try { lesAlle(d); return ''; } catch (e){ return e.message; } };
    t.eq(prov(), '', 'kopien bygges');
    const f07 = join(d, 'js', 'ui', '07e-hjelpknapp.js'), f05 = join(d, 'js', 'ui', '05k-ordbok.js');
    writeFileSync(f07, readFileSync(f07, 'utf8').replace("autonav:'autonav-nei'", "autonav:'autonav-finnes-ikke'"));
    t.eq(prov(), 'handbok: hvorfor:autonav (ui/07e-hjelpknapp.js eller ui/05k-ordbok.js) peker på «autonav-finnes-ikke», som ikke er en side', 'et sted som peker på en side som ikke finnes, stopper bygget');
    copyFileSync(join(SRC, 'js', 'ui', '07e-hjelpknapp.js'), f07);
    writeFileSync(f05, readFileSync(f05, 'utf8').replace("'lott'],", "'lott-finnes-ikke'],"));
    t.ok(/ord:lott.*peker på «lott-finnes-ikke», som ikke er en side/.test(prov()), 'et ord som peker på en side som ikke finnes, stopper bygget', prov());
    rmSync(join(d, 'handbok', 'lott.json')); copyFileSync(join(SRC, 'js', 'ui', '05k-ordbok.js'), f05);
    t.ok(/peker på «lott», som ikke er en side/.test(prov()), 'en side som blir borte, stopper bygget', prov());
    t.eq(henvisninger(join(d, 'tom')), null, 'uten filene gjøres ingen sjekk (null)');
  } finally { rmSync(d, {recursive:true, force:true}); }
}
