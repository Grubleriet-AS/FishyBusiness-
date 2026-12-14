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

// ---------- the build is the wall (round 2 of the check of PR #571) ----------
// The gate reads the lines a fix adds, and each round of checking found one more way to hide a line from that reading (a comment, a
// line break only JavaScript sees, a lone CR that git's output was split on). So the build itself refuses, whatever anyone read:
//   - a source that is not valid UTF-8, or has a NUL, a CR, U+2028 or U+2029 (lesKilde): nothing laid into the page has a line break
//     other than \n, so what a reader sees as one line is one line to the browser too;
//   - «</script» and «</style», in any letter case, in any file laid into the template: the page then has exactly the script and
//     style elements the template itself has (side counts them against the template, and against the fixed numbers build.mjs gives);
//   - a .json that does not parse as one JSON value, a .b64 that is not base64, and an .svg that is not one <svg> element without
//     script, event handlers or javascript: addresses.
const SKJULT = /[\u0000\r\u2028\u2029]/, LUKKER = /<\s*\/\s*(?:script|style)/i;
export function lesKilde(full, navn){
  const buf = readFileSync(full), t = buf.toString('utf8');
  if (!Buffer.from(t, 'utf8').equals(buf)) throw new Error('build: ' + navn + ' er ikke gyldig UTF-8');
  const m = SKJULT.exec(t);
  if (m) throw new Error('build: ' + navn + ':' + t.slice(0, m.index).split('\n').length + ': et tegn som skjuler resten av linja (NUL, CR, U+2028 eller U+2029; U+' + m[0].charCodeAt(0).toString(16).padStart(4, '0') + ')');
  return t;
}
// What a file laid into the template must be, by its type.
export function form(navn, t){
  const feil = why => new Error('build: ' + navn + ' ' + why);
  if (LUKKER.test(t)) throw feil('har «</script» eller «</style»: det ville lukket elementet fila legges i, og åpnet for et nytt');
  // («<!--» in a script puts the browser's reader in a state where a later «<script» makes it read past the script's end)
  if (t.includes('<!--')) throw feil('har «<!--»: i et skript leser nettleseren da forbi slutten av det');
  const type = (/\.([A-Za-z0-9]+)$/.exec(navn) || [])[1];
  if (type === 'json'){ try { JSON.parse(t); } catch (e) { throw feil('er ikke JSON'); } }
  if (type === 'b64' && !/^[A-Za-z0-9+\/=\n]*$/.test(t)) throw feil('er ikke base64');
  if (type === 'svg' && (!/^\s*<svg[\s>][\s\S]*<\/svg>\s*$/i.test(t) || (t.match(/<\/svg/gi) || []).length !== 1 || /<\s*(?:script|iframe|object|embed|foreignObject)\b|[\s"'/]on[a-z]+\s*=|javascript\s*:/i.test(t)))
    throw feil('er ikke ett <svg>-element uten skript, hendelser og javascript:-adresser');
  return t;
}
const tell = (t, rx) => (t.match(rx) || []).length;
// The whole page: the template with every mark expanded, and the count of what it has. skript, stil: how many <script> elements
// that run and <style> elements the template is to have (build.mjs gives the fixed numbers; null: not asked).
export function side(src, file = MAL, {merk = null, patch = null, skript = null, stil = null} = {}){
  const mal = lesKilde(join(src, file), file), html = utvid(src, file, {merk, patch, mal:file});
  const kjort = [...mal.matchAll(/<script\b([^>]*)>/gi)].filter(m => !/^ id="[^"]+" type="application\/octet-stream"/.test(m[1])).length;
  if (skript !== null && kjort !== skript) throw new Error('build: malen har ' + kjort + ' skript som kjører, ventet ' + skript);
  if (stil !== null && tell(mal, /<style\b/gi) !== stil) throw new Error('build: malen har ' + tell(mal, /<style\b/gi) + ' <style>, ventet ' + stil);
  for (const [hva, rx] of [['</script', /<\s*\/\s*script/gi], ['</style', /<\s*\/\s*style/gi]])
    if (tell(html, rx) !== tell(mal, rx)) throw new Error('build: siden har ' + tell(html, rx) + ' «' + hva + '», malen har ' + tell(mal, rx) + ': noe som er lagt inn, lukker et element');
  return html;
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
  const imal = file === mal, js = file.endsWith('.js'), text0 = lesKilde(stack.length ? maal(src, file, stack[stack.length - 1]) : join(src, file), file), text = imal ? text0 : form(file, text0);
  if (!imal && !js && MERKE.test(text)) throw new Error('build: ' + file + ' har et av byggets merker, og bare malen og JS-filene kan ha dem');
  // (a mark that is none of the forms: what is left of the text when the forms are taken out has no mark)
  const rest = (js ? text.replace(PATCH, '') : text).replace(TEKST, '').replace(imal ? BAR : IJS, ''), m = MERKE.exec(rest);
  if (m){
    const linje = rest.slice(0, m.index).split('\n').length, t = rest.split('\n')[linje - 1].trim().slice(0, 140);
    throw new Error('build: ' + file + ':' + linje + ': et byggemerke i en form bygget ikke leser her (det bare «@include(» leses bare i malen; en kommentar skal ikke ha et merke):\n  ' + t);
  }
  const inn = (p, at, whole) => utvid(src, p, {merk, patch, mal}, [...stack, file]).replace(/\n$/, '') + (js && merk ? merk(file, whole.slice(0, at).split('\n').length) : '');
  // (@text puts a file in as one line, so the lines after it are where they were)
  const out0 = text.replace(TEKST, (_, path) => JSON.stringify(form(path, lesKilde(maal(src, path, file), path)).replace(/\n$/, '')).replace(/<\//g, '<\\/'))
    .replace(imal ? BAR : IJS, imal ? (_, jsonPath, path, at, whole) => inn(jsonPath || path, at, whole)
      : (_, jsonPath, q, b64, at, whole) => jsonPath ? inn(jsonPath, at, whole) : "'" + b64tekst(form(b64, lesKilde(maal(src, b64, file), b64)).replace(/\n$/, ''), b64) + (merk ? merk(file, whole.slice(0, at).split('\n').length) : '') + "'");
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

// ---------- the two tables of text, read as data (round 10 of the check of PR #571) ----------
// The patch notes' list (PATCH) and the text table (T) are tables of text, and a change of them that is only text goes out without a
// test. But a line shaped as text can break the table: «'x']» and then «['y',» laid in at the top made PATCH undefined in the page that
// was built. So the build reads the two as data after the page is put together, without running anything (a small reader of
// literals: texts, numbers, lists, objects, a spread of a list, comments), and stops when the value is anything but a list of
// [id, date, title no, title en, [[line no, line en], …]] or an object of texts for each language, or when the statement does not
// end where the value ends.
const ESC = {n:'\n', t:'\t', "'":"'", '"':'"', '\\':'\\'};
function lesVerdi(t, i0){
  let i = i0;
  const feil = why => { throw new Error(why + ' (ved «' + t.slice(i, i + 40).replace(/\n/g, ' ') + '»)'); };
  const rom = () => { for (;;){ const m = /^(?:\s+|\/\/[^\n]*|\/\*[\s\S]*?\*\/)/.exec(t.slice(i, i + 4000)); if (!m) return; i += m[0].length; } };
  const tekst = () => {
    const q = t[i]; let out = ''; i++;
    for (;;){
      const c = t[i];
      if (c === undefined || c === '\n') feil('en tekst som ikke slutter på linja');
      if (c === q){ i++; return out; }
      if (c !== '\\'){ out += c; i++; continue; }
      const n = t[i + 1];
      if (n in ESC){ out += ESC[n]; i += 2; }
      else if (n === 'u' && /^[0-9a-fA-F]{4}$/.test(t.slice(i + 2, i + 6))){ out += String.fromCharCode(parseInt(t.slice(i + 2, i + 6), 16)); i += 6; }
      else feil('et tegn etter omvendt skråstrek som ikke leses her');
    }
  };
  const verdi = () => {
    rom();
    const c = t[i];
    if (c === "'" || c === '"') return tekst();
    if (c === '['){
      i++; const out = [];
      for (;;){
        rom(); if (t[i] === ']'){ i++; return out; }
        if (t.startsWith('...', i)){ i += 3; const v = verdi(); if (!Array.isArray(v)) feil('en spredning av noe som ikke er en liste'); out.push(...v); } else out.push(verdi());
        rom(); if (t[i] === ','){ i++; continue; }
        if (t[i] !== ']') feil('en liste uten komma eller slutt');
      }
    }
    if (c === '{'){
      i++; const out = Object.create(null);
      for (;;){
        rom(); if (t[i] === '}'){ i++; return out; }
        let k; if (t[i] === "'" || t[i] === '"') k = tekst(); else { const m = /^[A-Za-z_$][A-Za-z0-9_$]*/.exec(t.slice(i, i + 200)); if (!m) feil('en nøkkel som ikke er et navn eller en tekst'); k = m[0]; i += k.length; }
        rom(); if (t[i] !== ':') feil('en nøkkel uten kolon'); i++;
        if (k === '__proto__') feil('nøkkelen __proto__ er ikke en tekst i en tabell');
        if (k in out) feil('nøkkelen «' + k + '» står to ganger');
        out[k] = verdi();
        rom(); if (t[i] === ','){ i++; continue; }
        if (t[i] !== '}') feil('et objekt uten komma eller slutt');
      }
    }
    const m = /^-?\d+(?:\.\d+)?/.exec(t.slice(i, i + 40));
    if (m){ i += m[0].length; return Number(m[0]); }
    feil('noe som ikke er en tekst, et tall, en liste eller et objekt');
  };
  const v = verdi(); rom();
  if (t[i] !== ';') feil('setningen slutter ikke der verdien slutter');
  return v;
}
const erTekst = s => typeof s === 'string' && s.length > 0;
const objekt = v => v && !Array.isArray(v) && typeof v === 'object' && Object.keys(v).length > 0;
const lister = v => objekt(v) && Object.values(v).every(l => Array.isArray(l) && l.length > 0 && l.every(erTekst));   // (texts in a list for each language)
// The tables, and the shape of each. Every table of the two text files that the gate calls «only text» (risiko.TEKST_JS and the
// place rule) is here: round 11 of the check broke BFS, which the build did not read, with the two lines that broke PATCH. The gate's
// selftest holds this list against the files, so a sixth table does not fall outside.
const FORM = {
  PATCH: v => Array.isArray(v) && v.length > 0 && v.every(e => Array.isArray(e) && e.length === 5 && e.slice(0, 4).every(erTekst) && Array.isArray(e[4]) && e[4].length > 0
    && e[4].every(l => Array.isArray(l) && l.length === 2 && l.every(erTekst))),
  T: v => objekt(v) && Object.values(v).every(sp => sp && !Array.isArray(sp) && typeof sp === 'object' && Object.values(sp).every(x => typeof x === 'string')),
  BFN: lister, BFS: lister, SEAN: lister,
};
export const TABELLER = ['PATCH', 'T', 'BFN', 'BFS', 'SEAN'];
// The table «const <navn> = …;» of the page's text, read as data: the value, or an error that says what is not as it should be.
export function tabell(html, navn){
  // (T is the one at the start of a line, the shared scope's; a function may have a «const T» of its own further in)
  const merke = (navn === 'PATCH' ? '' : '\n') + 'const ' + navn + ' = ', a = html.indexOf(merke);
  if (a < 0 || html.indexOf(merke, a + 1) >= 0) throw new Error('build: «' + merke.trim() + '» står ikke nøyaktig én gang i siden');
  let v; try { v = lesVerdi(html, a + merke.length); } catch (e) { throw new Error('build: tabellen ' + navn + ' er ikke bare tekst: ' + e.message); }
  if (!FORM[navn] || !FORM[navn](v)) throw new Error('build: tabellen ' + navn + ' har ikke formen den skal ha (' + (navn === 'PATCH' ? 'en liste av [id, dato, norsk, engelsk, [[norsk, engelsk], …]]' : navn === 'T' ? 'et objekt av tekster per språk' : 'en liste av tekster per språk') + ')');
  return v;
}
