// The build's own marks, read one way by everything that assembles src/ (build.mjs and tests/unit/run.mjs):
//
//   @include(path)             the file, in the template (src/index.html) only
//   /*@include(path)*/null     a JSON value in a JS file (the source file still parses on its own)
//   '@include(path.b64)'       a base64 file as a string in a JS file
//   /*@text(path)*/null        the file as a string literal
//   /*@patch(js/ui/phone/patch)*/[]   the patch notes that lie in files of their own (tools/ci/patchfil.mjs)
//
// path is relative to src/. Until 11.12.2026 a bare «@include(» was expanded wherever it stood, also in a comment, and the path could
// leave src/ with «..»: the independent check of steg 238 had one comment line of a fix («// se notatet: @include(../docs/x.md)») lay a
// document, which the gate for automatic fixes does not read as code, into the game's main script. Now:
//   - a target is a file under src/ (the real path, so no link leads out), with a plain relative name and one of the known types (TYPER);
//   - the bare form is read in the template only; a JS file has the three forms above and no other;
//   - a mark that is none of them stops the build, with the file and the line. Nothing is ever left standing unexpanded or guessed at.
// The gate reads the same marks in the lines a fix adds (tools/autofix/gate.py merker); its selftest holds the two together.
import { readFileSync, realpathSync, existsSync } from 'node:fs';
import { join, sep } from 'node:path';

export const TYPER = ['js', 'json', 'css', 'svg', 'b64'];
export const MAL = 'index.html', NOTER = 'js/ui/phone/patch';
const NAVN = /^[A-Za-z0-9_][A-Za-z0-9_.-]*(?:\/[A-Za-z0-9_][A-Za-z0-9_.-]*)*$/;

// The real path of a mark's target, or an error that says why it is not one. mappe: the target is a folder (the patch notes').
export function maal(src, path, fra, mappe = false){
  const feil = why => new Error('build: ' + fra + ': merket peker på «' + String(path).slice(0, 120) + '», ' + why);
  if (typeof path !== 'string' || !NAVN.test(path) || path.split('/').includes('..')) throw feil('som ikke er en vanlig sti under src/');
  const type = (/\.([A-Za-z0-9]+)$/.exec(path) || [])[1];
  if (!mappe && !TYPER.includes(type)) throw feil('som ikke er en av typene bygget legger inn (' + TYPER.join(', ') + ')');
  const full = join(src, path);
  if (!existsSync(full)) throw feil('som ikke finnes');
  const rot = realpathSync(src) + sep, ekte = realpathSync(full);
  if (!(ekte + sep).startsWith(rot)) throw feil('som ligger utenfor src/ (en lenke eller en sti ut av mappa)');
  if (ekte !== join(realpathSync(src), path)) throw feil('som er en lenke');
  return ekte;
}

// (a base64 file laid between apostrophes is base64 and nothing else: anything more could end the string it stands in)
const b64tekst = (t, path) => { if (!/^[A-Za-z0-9+\/=\s]*$/.test(t)) throw new Error('build: ' + path + ' er ikke base64'); return t; };
const BAR = /\/\*@include\(([^)]+)\)\*\/null|@include\(([^)]+)\)/g;                    // (the template)
const IJS = /\/\*@include\(([^)]+)\)\*\/null|(')@include\(([^)]+\.b64)\)'/g;            // (a JS file)
const TEKST = /\/\*@text\(([^)]+)\)\*\/null/g, PATCH = /\/\*@patch\(([^)]+)\)\*\/\[\]/g, MERKE = /@(?:include|text|patch)\(/;

// file (relative to src/) with its marks expanded. merk(file, line): the source mark build.mjs puts first in a JS file and after a file
// included in one (null: none). patch(text, src): lays the patch notes in (null: the mark is left, as the unit tests want it).
export function utvid(src, file, {merk = null, patch = null, mal = MAL} = {}, stack = []){
  if (stack.includes(file)) throw new Error('include cycle: ' + [...stack, file].join(' -> '));
  const text = readFileSync(stack.length ? maal(src, file, stack[stack.length - 1]) : join(src, file), 'utf8'), js = file.endsWith('.js'), imal = file === mal;
  if (!imal && !js && MERKE.test(text)) throw new Error('build: ' + file + ' har et av byggets merker, og bare malen og JS-filene kan ha dem');
  // (a mark that is none of the forms: what is left of the text when the forms are taken out has no mark)
  const rest = (js ? text.replace(PATCH, '') : text).replace(TEKST, '').replace(imal ? BAR : IJS, ''), m = MERKE.exec(rest);
  if (m){
    const linje = rest.slice(0, m.index).split('\n').length, t = rest.split('\n')[linje - 1].trim().slice(0, 140);
    throw new Error('build: ' + file + ':' + linje + ': et byggemerke i en form bygget ikke leser her (det bare «@include(» leses bare i malen; en kommentar skal ikke ha et merke):\n  ' + t);
  }
  const inn = (p, at, whole) => utvid(src, p, {merk, patch, mal}, [...stack, file]).replace(/\n$/, '') + (js && merk ? merk(file, whole.slice(0, at).split('\n').length) : '');
  // (@text puts a file in as one line, so the lines after it are where they were)
  const out0 = text.replace(TEKST, (_, path) => JSON.stringify(readFileSync(maal(src, path, file), 'utf8').replace(/\n$/, '')).replace(/<\//g, '<\\/'))
    .replace(imal ? BAR : IJS, imal ? (_, jsonPath, path, at, whole) => inn(jsonPath || path, at, whole)
      : (_, jsonPath, q, b64, at, whole) => jsonPath ? inn(jsonPath, at, whole) : "'" + b64tekst(readFileSync(maal(src, b64, file), 'utf8').replace(/\n$/, ''), b64) + (merk ? merk(file, whole.slice(0, at).split('\n').length) : '') + "'");
  // The notes go in last, after every @include and @text of the file is expanded: nothing in a note's text is read as one of the
  // build's own marks (the readers refuse the marks in a note as well)
  let out = out0;
  if (js && patch && PATCH.test(text)){
    PATCH.lastIndex = 0;
    for (const p of text.matchAll(PATCH)){ if (p[1] !== NOTER) throw new Error('build: ' + file + ': notatene ligger i ' + NOTER + ', ikke i «' + p[1].slice(0, 80) + '»'); maal(src, p[1], file, true); }
    out = patch(out0, src);
  }
  PATCH.lastIndex = 0;
  return js && merk ? merk(file, 1) + out : out;
}
