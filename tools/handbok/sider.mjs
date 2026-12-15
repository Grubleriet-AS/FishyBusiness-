// The handbook's pages (OV1, 14.12.2026, docs/planer/handbok-oppslagsverk.md): src/handbok/<id>.json, one file a page, so two
// sessions that each write a page never meet in the same file (as the patch notes, tools/ci/patchfil.mjs). build.mjs reads them
// through here and lays them out as dist/handbok.json, which the game fetches the first time the handbook is opened
// (ui/07d-oppslag.js); the page itself carries none of it. The web pages are built from the same files (OV4, tools/handbok/nett.mjs).
//
// A page file is text and cannot carry code: a JSON object with exactly the fields below, strings only, both languages always,
// no «<» or «>» (the texts are laid into HTML), no control characters and none of the build's own marks. Anything else stops
// the build, with every fault said. A number of the game is never written in a text: it is a mark, [[key]], looked up in the
// game's data (core/18-fakta.js); tests/unit/handbok.test.mjs is red when a key is not known.
//
//   {"id": "<the file's name>", "emne": one of EMNER, "type": one of TYPER,
//    "tittel": [no, en], "ord": [[no, …], [en, …]]   (the other words a player may search by),
//    "blokker": [ [no, en]                           a paragraph
//               | {"h": [no, en]}                    a heading
//               | {"li": [[no, en], …]}              a list
//               | {"tabell": "<key>"} ],             a table of core/18-fakta.js (HBF_TAB)
//    "se": ["<id>", …]                               (optional) pages beside this one
//    "kilde": [[no, en], …]                          (optional) the sources, as text
//    "flater": ["<menu>", …]}                        (optional) the menus whose «?» opens this page: a phone app or a drawer
//                                                    page by its id (ui/07e-hjelpknapp.js, Magnus, steg 244; OPPSLAG.forFlate);
//                                                    one page per menu, the menus read from the game's own lists (menyer)
//
// In a text, **this** is shown bold and [[some-page]] is a link to another page (its title, pressed to open it). A link has no dot
// and a fact's key always has one ([[tid.rate]], core/18-fakta.js HBF_MERKE), so the two marks are never mistaken for each other.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join } from 'node:path';

export const DIR = 'handbok';                               // (relative to src/)
export const EMNER = ['kvote', 'redskap', 'baater', 'drift', 'fisk', 'mannskap', 'steder', 'okonomi', 'sikkerhet', 'spillet'];
export const TYPER = ['fakta', 'sideomside', 'veivalg', 'sporsmaal'];
export const MAKS = {fil: 40000, tittel: 120, tekst: 1600, blokker: 60, punkter: 20, ord: 30, ordlengde: 40, se: 12, kilde: 8, id: 60, flater: 8};
// a link to another page in a text: [[id]] with no dot (a fact's key has one); the ids it names
export const LENKE = /\[\[([a-z0-9][a-z0-9-]*)\]\]/g;
export const lenker = s => [...String(s).matchAll(LENKE)].map(m => m[1]);
const ID = /^[a-z0-9][a-z0-9-]*$/, NOKKEL = /^[a-z0-9.]+$/;
// (the same characters a patch note never has, tools/ci/patchfil.mjs: markup, control characters, the invisible ones and those
// that turn the reading direction, and the marks the build reads in a source file)
const FORBUDT = /[<>\u0000-\u001f\u007f-\u009f\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u2028-\u202e\u2060-\u206f\u2800\u3164\ufeff\uffa0\ufff9-\ufffd]|\p{Cs}|@@|@(?:include|text|patch)\(/u;
const SYNLIG = /[0-9A-Za-zÀ-ÖØ-öø-ɏ]/;
const tekstOk = (s, n) => typeof s === 'string' && s.trim().length > 0 && s.length <= n && !FORBUDT.test(s) && SYNLIG.test(s) && (s.split('**').length - 1) % 2 === 0;   // (a bold that is opened is closed)
const parOk = (p, n) => Array.isArray(p) && p.length === 2 && tekstOk(p[0], n) && tekstOk(p[1], n);
const bare = (o, felt) => Object.keys(o).every(k => felt.includes(k));

// The page of one file's text, or why it is not one: {s} or {feil}.
export function les(navn, tekst){
  const stamme = navn.replace(/\.json$/, '');
  if (!navn.endsWith('.json') || !ID.test(stamme) || stamme.length > MAKS.id) return {feil:'navnet er ikke <id>.json med små bokstaver, tall og bindestrek'};
  if (typeof tekst !== 'string' || tekst.length > MAKS.fil) return {feil:'fila er større enn ' + MAKS.fil + ' tegn'};
  let s; try { s = JSON.parse(tekst); } catch (x) { return {feil:'ikke gyldig JSON'}; }
  if (!s || typeof s !== 'object' || Array.isArray(s)) return {feil:'ikke et objekt'};
  if (!bare(s, ['id', 'emne', 'type', 'tittel', 'ord', 'blokker', 'se', 'kilde', 'flater'])) return {feil:'et felt som ikke hører til en side'};
  if (s.id !== stamme) return {feil:'id-en er ikke filas navn'};
  if (!EMNER.includes(s.emne)) return {feil:'emnet er ikke ett av ' + EMNER.join(', ')};
  if (!TYPER.includes(s.type)) return {feil:'typen er ikke en av ' + TYPER.join(', ')};
  if (!parOk(s.tittel, MAKS.tittel)) return {feil:'tittelen mangler på et av språkene, er for lang, eller har tegn en tekst ikke skal ha'};
  if (s.tittel.some(x => x.includes('**') || lenker(x).length)) return {feil:'tittelen har fet skrift eller en lenke (de vises som rå tegn i listene)'};
  if (!Array.isArray(s.ord) || s.ord.length !== 2 || !s.ord.every(l => Array.isArray(l) && l.length >= 1 && l.length <= MAKS.ord && l.every(o => tekstOk(o, MAKS.ordlengde)))) return {feil:'ord er ikke to lister med søkeord (norsk, engelsk)'};
  if (!Array.isArray(s.blokker) || !s.blokker.length || s.blokker.length > MAKS.blokker) return {feil:'blokkene er ikke en liste med 1 til ' + MAKS.blokker};
  const blokker = [];
  for (const b of s.blokker){
    if (Array.isArray(b)){ if (!parOk(b, MAKS.tekst)) return {feil:'et avsnitt er ikke et par av tekster (norsk, engelsk), er for langt, eller har tegn en tekst ikke skal ha'}; blokker.push([b[0], b[1]]); }
    else if (b && typeof b === 'object' && bare(b, ['h']) && parOk(b.h, MAKS.tittel)) blokker.push({h:[b.h[0], b.h[1]]});
    else if (b && typeof b === 'object' && bare(b, ['li']) && Array.isArray(b.li) && b.li.length && b.li.length <= MAKS.punkter && b.li.every(p => parOk(p, MAKS.tekst))) blokker.push({li:b.li.map(p => [p[0], p[1]])});
    else if (b && typeof b === 'object' && bare(b, ['tabell']) && typeof b.tabell === 'string' && NOKKEL.test(b.tabell) && b.tabell.length <= MAKS.id) blokker.push({tabell:b.tabell});
    else return {feil:'en blokk er verken et avsnitt, en overskrift (h), en liste (li) eller en tabell'};
  }
  const ut = {id:s.id, emne:s.emne, type:s.type, tittel:[s.tittel[0], s.tittel[1]], ord:[s.ord[0].slice(), s.ord[1].slice()], blokker};
  if (s.se !== undefined){ if (!Array.isArray(s.se) || s.se.length > MAKS.se || !s.se.every(i => typeof i === 'string' && ID.test(i) && i !== s.id)) return {feil:'se er ikke en liste med andre siders id'}; ut.se = s.se.slice(); }
  if (s.kilde !== undefined){ if (!Array.isArray(s.kilde) || !s.kilde.length || s.kilde.length > MAKS.kilde || !s.kilde.every(p => parOk(p, MAKS.tekst))) return {feil:'kilde er ikke en liste med par av tekster'}; ut.kilde = s.kilde.map(p => [p[0], p[1]]); }
  if (s.flater !== undefined){ if (!Array.isArray(s.flater) || !s.flater.length || s.flater.length > MAKS.flater || !s.flater.every(f => typeof f === 'string' && ID.test(f) && f.length <= MAKS.id) || new Set(s.flater).size !== s.flater.length) return {feil:'flater er ikke en liste med menyenes id'}; ut.flater = s.flater.slice(); }
  return {s:ut};
}

// Every text of a page, by language (0 no, 1 en): what the marks are read from and what the search reads.
export function tekster(s, l){
  const t = [s.tittel[l]];
  for (const b of s.blokker){ if (Array.isArray(b)) t.push(b[l]); else if (b.h) t.push(b.h[l]); else if (b.li) for (const p of b.li) t.push(p[l]); }
  for (const p of s.kilde || []) t.push(p[l]);
  return t;
}

// The menus a page may name in «flater», read from the game's own lists, so a misspelt menu stops the build instead of leaving its
// «?» grey: the phone's apps (APPS in ui/phone/00-shell.js) and the drawer's pages (DRAWER in ui/phone/11-rederi.js). null when a
// list is not found (then the check is not made, and tests/unit/handbok.test.mjs is red). (Magnus' code from PR #636, steg 244, taken
// in by OV2 14.12.2026 so the two are one)
export function menyer(src){
  const les = f => { try { return readFileSync(join(src, 'js', f), 'utf8'); } catch (e){ return null; } };
  const sh = les('ui/phone/00-shell.js'), rd = les('ui/phone/11-rederi.js'), hj = les('ui/07e-hjelpknapp.js');
  const a = sh && sh.match(/const APPS = \[(.*?)\];/s), d = rd && rd.match(/const DRAWER = new Set\(\[(.*?)\]\)/s);
  // (OV8, steg 249) and the surfaces without a head: FLATER in ui/07e-hjelpknapp.js (the strip, the plotter, the deck log, the rooms)
  const f = hj && hj.match(/const FLATER = \[(.*?)\];/s);
  if (!a || !d || !f) return null;
  return new Set([...[...a[1].matchAll(/\['([a-z0-9]+)', '/g)].map(m => m[1]), ...[...d[1].matchAll(/'([a-z0-9]+)'/g)].map(m => m[1]), ...[...f[1].matchAll(/'([a-z0-9]+)'/g)].map(m => m[1])]);
}

// The pages the game points at from outside the menus (OV5, steg 244): «Hvorfor?» by a refusal (HVORFOR in ui/07e-hjelpknapp.js, place →
// page) and «Les mer» in Ordboka (the fifth field of a row of ORDBOK, ui/05k-ordbok.js). [where, page id] for each, read from the game's
// own files as menyer() reads the menus; null when a file or the table is not found (then the check is not made, and
// tests/unit/hvorfor.test.mjs is red)
export function henvisninger(src){
  const les = f => { try { return readFileSync(join(src, 'js', f), 'utf8'); } catch (e){ return null; } };
  const hj = les('ui/07e-hjelpknapp.js'), ob = les('ui/05k-ordbok.js');
  const h = hj && hj.match(/const HVORFOR = \{(.*?)\};/s), o = ob && ob.match(/const ORDBOK = \[(.*?)\n\];/s);
  if (!h || !o) return null;
  const ut = [...h[1].matchAll(/([a-z0-9]+):'([^']*)'/g)].map(m => ['hvorfor:' + m[1], m[2]]);
  for (const l of o[1].split('\n')){ const m = /^  \['((?:[^'\\]|\\.)*)', .*, '([a-z0-9-]+)'\],$/.exec(l); if (m) ut.push(['ord:' + m[1], m[2]]); }
  // (OV6, steg 245) an item card's «Mer» (ICMORE in ui/05a-itemcard.js, card → page) and every «Mer om …» written as data-hbid="page" in
  // the UI's files: the old entries of the handbook's kap. 8 became pages, and a «Mer» to one that is not there stops the build too. Read
  // when the files are there (a copy of only some of them, as tests/unit/hvorfor.test.mjs makes, checks what it has)
  const ic = les('ui/05a-itemcard.js'), im = ic && ic.match(/const ICMORE = \{(.*?)\};/s);
  if (im) for (const m of im[1].matchAll(/([A-Za-z0-9]+):'([^']*)'/g)) ut.push(['mer:' + m[1], m[2]]);
  const ui = join(src, 'js', 'ui');
  const filer = d => { try { return readdirSync(d, {withFileTypes:true}).flatMap(e => e.isDirectory() ? filer(join(d, e.name)) : e.name.endsWith('.js') ? [join(d, e.name)] : []); } catch (e){ return []; } };
  for (const f of filer(ui)) for (const m of readFileSync(f, 'utf8').matchAll(/data-hbid="([^"]*)"/g)) if (!/['+]/.test(m[1])) ut.push(['mer:' + f.slice(ui.length + 1), m[1]]);
  return ut;
}

// Every page file under src/<DIR>, read and sorted by id. Throws with every fault: a file that is not a page, or a «se» that
// names a page that is not there. (dir: another folder of pages than src/<DIR>, for a test that builds from a copy, OV4)
export function lesAlle(src, dir){
  const d = dir || join(src, DIR), feil = [], sider = [];
  for (const navn of existsSync(d) ? readdirSync(d).sort() : []){
    if (!navn.endsWith('.json')) continue;                  // (LES.md says how a page is written)
    const r = les(navn, readFileSync(join(d, navn), 'utf8'));
    if (r.feil) feil.push(navn + ': ' + r.feil); else sider.push(r.s);
  }
  const ids = new Set(sider.map(s => s.id));
  for (const s of sider) for (const i of s.se || []) if (!ids.has(i)) feil.push(s.id + '.json: se peker på «' + i + '», som ikke er en side');
  for (const s of sider) for (const l of [0, 1]) for (const x of tekster(s, l)) for (const i of lenker(x)) if (!ids.has(i)) feil.push(s.id + '.json: lenka [[' + i + ']] peker på en side som ikke finnes');
  for (const [fra, id] of (dir ? null : henvisninger(src)) || []) if (!ids.has(id)) feil.push(fra + (fra.startsWith('mer:') ? ' (ICMORE i ui/05a-itemcard.js eller data-hbid)' : ' (ui/07e-hjelpknapp.js eller ui/05k-ordbok.js)') + ' peker på «' + id + '», som ikke er en side');
  const kjent = menyer(src), eier = {};
  for (const s of sider) for (const f of s.flater || []){
    if (kjent && !kjent.has(f)) feil.push(s.id + '.json: flater har «' + f + '», som ikke er en app, en side i skuffen eller en flate i FLATER');
    if (eier[f]) feil.push(s.id + '.json: menyen «' + f + '» hører alt til ' + eier[f] + '.json'); else eier[f] = s.id;
  }
  if (feil.length) throw new Error('handbok: ' + feil.join('; '));
  // (by id, not by file name: «driftsplanen.json» comes after «driftsplanen-stopper.json», since '.' sorts after '-'; OV6)
  return sider.sort((a, b) => a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
}

// The file the game fetches: {v, sider}, the same bytes for the same pages whoever builds.
export const pakke = sider => JSON.stringify({v:1, sider});
