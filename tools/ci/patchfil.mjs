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
// The date, and after it the time the note was written when the writer gives it (dd.mm.åååå tt:mm): the time is only for the order
// of the notes of one day, and is not laid into the page. ASCII digits only.
const ID = /^[a-z0-9][a-z0-9-]*$/, DATO = /^([0-9]{2})\.([0-9]{2})\.([0-9]{4})(?: ([0-9]{2}):([0-9]{2}))?$/;
// What a text of a note never has: «<» and «>» (the notes are laid into the page as HTML), control characters, the characters that
// cannot be seen or that turn the reading direction, a character that could not be read (U+FFFD), a lone surrogate, and the marks
// the build itself reads in a source file (@include(, @text(, @patch(, @@: the independent check of the step laid a document into
// the page with the first of them).
// (11.12.2026, the check of PR #571: the newer direction marks U+2066–2069 and U+061C and the characters that show nothing; and a text
// has at least one Latin letter or digit, SYNLIG. A fixed list of characters, the same as in patchfil.py, not the Unicode classes)
const FORBUDT = /[<>\u0000-\u001f\u007f-\u009f\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u2028-\u202e\u2060-\u206f\u2800\u3164\ufeff\uffa0\ufff9-\ufffd]|\p{Cs}|@@|@(?:include|text|patch)\(/u;
const SYNLIG = /[0-9A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u024f]/;
const datoOk = m => m && +m[1] >= 1 && +m[1] <= 31 && +m[2] >= 1 && +m[2] <= 12 && +m[3] >= 2024 && +m[3] <= 2100 && (m[4] === undefined || (+m[4] <= 23 && +m[5] <= 59));

// The entry of one file's text, or why it is not one: {e} or {feil}.
export function les(navn, tekst){
  const stamme = navn.replace(/\.json$/, '');
  if (!navn.endsWith('.json') || !ID.test(stamme) || stamme.length > MAKS.id) return {feil:'navnet er ikke <id>.json med små bokstaver, tall og bindestrek'};
  if (typeof tekst !== 'string' || tekst.length > MAKS.fil) return {feil:'fila er større enn ' + MAKS.fil + ' tegn'};
  let e; try { e = JSON.parse(tekst); } catch (x) { return {feil:'ikke gyldig JSON'}; }
  if (!Array.isArray(e) || e.length !== 5) return {feil:'ikke en liste med de fem feltene [id, dato, tittel, title, linjer]'};
  const [id, dato, no, en, linjer] = e, tekstOk = (s, n) => typeof s === 'string' && s.trim().length > 0 && s.length <= n && !FORBUDT.test(s) && SYNLIG.test(s);
  if (id !== stamme) return {feil:'id-en (' + String(id).slice(0, 40) + ') er ikke filas navn'};
  if (typeof dato !== 'string' || !datoOk(DATO.exec(dato))) return {feil:'datoen er ikke dd.mm.åååå, med eller uten klokkeslett (tt:mm) etter'};
  if (!tekstOk(no, MAKS.tittel) || !tekstOk(en, MAKS.tittel)) return {feil:'tittelen mangler på et av språkene, er for lang, eller har tegn en tekst ikke skal ha (< > eller kontrolltegn)'};
  if (!Array.isArray(linjer) || !linjer.length || linjer.length > MAKS.linjer) return {feil:'linjene er ikke en liste med 1 til ' + MAKS.linjer + ' par'};
  for (const l of linjer)
    if (!Array.isArray(l) || l.length !== 2 || !tekstOk(l[0], MAKS.linje) || !tekstOk(l[1], MAKS.linje)) return {feil:'en linje er ikke et par av tekster (norsk, engelsk), er for lang, eller har tegn en tekst ikke skal ha (< > eller kontrolltegn)'};
  return {e:[id, dato, no, en, linjer.map(l => [l[0], l[1]])]};
}

const nokkel = e => { const m = DATO.exec(e[1]); return m[3] + m[2] + m[1] + (m[4] || '00') + (m[5] || '00'); };
const cmp = (a, b) => a < b ? -1 : a > b ? 1 : 0;           // (character by character, the same on every machine: never localeCompare)
// The newest first: by the date and the time, and then by the id (a fixed order, whoever builds).
export const sorter = es => es.slice().sort((a, b) => cmp(nokkel(b), nokkel(a)) || cmp(a[0], b[0]));
// The entry as the page has it: the date without the time.
export const vist = e => [e[0], e[1].slice(0, 10), e[2], e[3], e[4]];

// Every note file under src/<DIR>, read and sorted. liste: the text of 07-patch.js. A file whose id the list already has is left
// out, and said: two changes can each be right alone and meet that way (one wrote the note as a file, another into the list), and
// that must not stop the build for everyone. Throws with every fault when a file is not a note.
export function lesAlle(src, liste = ''){
  const d = join(src, DIR), feil = [], es = [];
  for (const navn of existsSync(d) ? readdirSync(d).sort() : []){
    if (!navn.endsWith('.json')) continue;                  // (LES.md says how a note is written)
    const r = les(navn, readFileSync(join(d, navn), 'utf8'));
    if (r.feil) { feil.push(navn + ': ' + r.feil); continue; }
    if (liste.includes("['" + r.e[0] + "',")) { console.warn('patchnotatet ' + navn + ' er utelatt: id-en står alt i lista i 07-patch.js'); continue; }
    es.push(r.e);
  }
  if (feil.length) throw new Error('patchnotatene i src/' + DIR + ' holder ikke:\n  ' + feil.join('\n  '));
  return sorter(es);
}

// The entries as they are laid into the page: one line of JSON, with nothing that can end the script it stands in.
export const somJs = es => JSON.stringify(es.map(vist)).replace(/</g, '\\u003c').replace(/>/g, '\\u003e').replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029');

// The text of a JS file with every /*@patch(<dir>)*/[] replaced by the note files' entries (build.mjs, the unit test).
export const settInn = (tekst, src) => tekst.replace(/\/\*@patch\(([^)]+)\)\*\/\[\]/g, () => somJs(lesAlle(src, tekst)));
