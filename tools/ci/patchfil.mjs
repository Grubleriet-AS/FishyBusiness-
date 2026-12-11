// A patch note in a file of its own (steg 238, 11.12.2026): src/js/ui/phone/patch/<id>.json, one file per new entry of PATCH
// (src/js/ui/phone/07-patch.js). Every fix that is noticed in the game adds a note; while they all added it on the same line of the
// same file, two fixes collided in GitHub's merge each time (#549 and #558, the first day of fixes without a click). Two fixes now
// never touch the same file. build.mjs puts the files in at the top of PATCH, the newest first; the long list in 07-patch.js stands as
// it is. The same rules are read by the gate without running anything (tools/ci/patchfil.py; its selftest holds the two together).
//
// A note file is text and cannot carry code: a JSON array of exactly the five fields of an entry, [id, date, title no, title en,
// [[line no, line en], …]], strings only, no «<» or «>» (the notes are laid into the page as HTML), no control characters, limited
// lengths, the id the file's own name and not one the list already has. Anything else stops the build.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join } from 'node:path';

export const DIR = 'js/ui/phone/patch';                     // (relative to src/)
export const MAKS = {fil: 16000, tittel: 120, linje: 1200, linjer: 20, id: 60};
const ID = /^[a-z0-9][a-z0-9-]*$/, DATO = /^(\d\d)\.(\d\d)\.(\d{4})$/, FORBUDT = /[<>\u0000-\u001f\u007f-\u009f\u2028\u2029]/;

// The entry of one file's text, or why it is not one: {e} or {feil}.
export function les(navn, tekst){
  const stamme = navn.replace(/\.json$/, '');
  if (!navn.endsWith('.json') || !ID.test(stamme) || stamme.length > MAKS.id) return {feil:'navnet er ikke <id>.json med små bokstaver, tall og bindestrek'};
  if (typeof tekst !== 'string' || tekst.length > MAKS.fil) return {feil:'fila er større enn ' + MAKS.fil + ' tegn'};
  let e; try { e = JSON.parse(tekst); } catch (x) { return {feil:'ikke gyldig JSON'}; }
  if (!Array.isArray(e) || e.length !== 5) return {feil:'ikke en liste med de fem feltene [id, dato, tittel, title, linjer]'};
  const [id, dato, no, en, linjer] = e, tekstOk = (s, n) => typeof s === 'string' && s.trim().length > 0 && s.length <= n && !FORBUDT.test(s);
  if (id !== stamme) return {feil:'id-en (' + String(id).slice(0, 40) + ') er ikke filas navn'};
  if (typeof dato !== 'string' || !DATO.test(dato)) return {feil:'datoen er ikke dd.mm.åååå'};
  if (!tekstOk(no, MAKS.tittel) || !tekstOk(en, MAKS.tittel)) return {feil:'tittelen mangler på et av språkene, er for lang, eller har tegn en tekst ikke skal ha (< > eller kontrolltegn)'};
  if (!Array.isArray(linjer) || !linjer.length || linjer.length > MAKS.linjer) return {feil:'linjene er ikke en liste med 1 til ' + MAKS.linjer + ' par'};
  for (const l of linjer)
    if (!Array.isArray(l) || l.length !== 2 || !tekstOk(l[0], MAKS.linje) || !tekstOk(l[1], MAKS.linje)) return {feil:'en linje er ikke et par av tekster (norsk, engelsk), er for lang, eller har tegn en tekst ikke skal ha (< > eller kontrolltegn)'};
  return {e:[id, dato, no, en, linjer.map(l => [l[0], l[1]])]};
}

const nokkel = e => { const m = DATO.exec(e[1]); return m[3] + m[2] + m[1]; };
// The newest first: by the date, and within a day by the id (a fixed order, whoever builds).
export const sorter = es => es.slice().sort((a, b) => nokkel(b).localeCompare(nokkel(a)) || a[0].localeCompare(b[0]));

// Every note file under src/<DIR>, read and sorted. liste: the text of 07-patch.js (an id the list has is not taken twice).
// Throws with every fault when one file does not hold.
export function lesAlle(src, liste = ''){
  const d = join(src, DIR), feil = [], es = [];
  for (const navn of existsSync(d) ? readdirSync(d).sort() : []){
    if (!navn.endsWith('.json')) continue;                  // (LES.md says how a note is written)
    const r = les(navn, readFileSync(join(d, navn), 'utf8'));
    if (r.feil) { feil.push(navn + ': ' + r.feil); continue; }
    if (liste.includes("['" + r.e[0] + "',")) { feil.push(navn + ': id-en står alt i lista i 07-patch.js'); continue; }
    es.push(r.e);
  }
  if (feil.length) throw new Error('patchnotatene i src/' + DIR + ' holder ikke:\n  ' + feil.join('\n  '));
  return sorter(es);
}

// The entries as they are laid into the page: one line of JSON, with nothing that can end the script it stands in.
export const somJs = es => JSON.stringify(es).replace(/</g, '\\u003c').replace(/>/g, '\\u003e').replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029');

// The text of a JS file with every /*@patch(<dir>)*/[] replaced by the note files' entries (build.mjs, the unit test).
export const settInn = (tekst, src) => tekst.replace(/\/\*@patch\(([^)]+)\)\*\/\[\]/g, () => somJs(lesAlle(src, tekst)));
