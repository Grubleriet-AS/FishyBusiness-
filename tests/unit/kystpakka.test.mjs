// The coast's pack (VK2, steg 341, 29.12.2026; core/01-world.js): what the game knows of one coast lies in one pack, and what is worked
// out of it is worked out in one step when the pack is in. The danger in that is quiet: a line at the top level of a core file that reads
// a table before the coast is in gets null, or the empty table, and the game starts all the same, with other weather or fewer harbours.
// So the core is loaded with the coast put in at once, where each table is then worked out where it stands in its file (as it was until
// this step), and with the coast put in last, as the game does, and every top-level value must be the same in both.
import { readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { del, forut } from '../../tools/oppstart/kystdel.mjs';

const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src');
const START = 'coastStart(COAST_PACK, FRAME_PACK);\n', REG = '  for (const f of COAST_IN.q.splice(0)) f(COAST_IN.d);\n}\n';   // (the last line of the core; the end of coastStart itself)
// a value as one number: all it holds, in its order, a thing met again as the number it had; a function only as one
function mark(v){ const seen = new Map(), h = createHash('md5');
  const go = v => {
    if (v === null || typeof v !== 'object'){ h.update(typeof v === 'function' ? 'F;' : typeof v + String(v) + ';'); return; }
    if (seen.has(v)){ h.update('@' + seen.get(v) + ';'); return; } seen.set(v, seen.size);
    if (ArrayBuffer.isView(v)){ h.update(Buffer.from(v.buffer, v.byteOffset, v.byteLength)); return; }
    if (v instanceof Map){ h.update('M'); for (const [a, b] of v){ go(a); go(b); } return; }
    if (v instanceof Set){ h.update('S'); for (const a of v) go(a); return; }
    if (Array.isArray(v)){ h.update('A' + v.length + ';'); for (const a of v) go(a); return; }
    h.update('O'); for (const k of Object.keys(v)){ h.update(k + ':'); let x; try { x = v[k]; } catch (e){ x = 'needs a save'; } go(x); } };   // (a getter that asks for S)
  go(v); return h.digest('hex'); }
const marks = K => { const o = {}; for (const n of Object.keys(K)) if (!['get', 'set', '__v'].includes(n)){ const v = K.get(n); if (typeof v !== 'function') o[n] = mark(v); } return o; };
const diff = (a, b) => [...new Set([...Object.keys(a), ...Object.keys(b)])].filter(n => a[n] !== b[n]);
// (what is drawn at random as the core loads is drawn the same each time: Math is the harness's copy)
const SEED = 'let __i = 1; Math.random = () => (__i = __i * 16807 % 2147483647) / 2147483647;\n';

export default function (t){
  // ---- the data are in the registry and nowhere else ----
  const js = d => readdirSync(d, {withFileTypes:true}).flatMap(e => e.isDirectory() ? js(join(d, e.name)) : e.name.endsWith('.js') ? [join(d, e.name)] : []);
  const has = js(join(SRC, 'js')).flatMap(f => [...readFileSync(f, 'utf8').matchAll(/\/\*@(?:include|text)\((data\/[^)]+\.json)\)\*\//g)].map(m => [f.slice(SRC.length + 4), m[1]]));
  t.eq(has.filter(([f, d]) => f !== 'core/01-world.js' && d !== 'data/cloud.json'), [], 'ingen fil utenom kystpakka legger inn en datafil (cloud.json er oppsettet, ikke kysten)');
  const C = t.K.COAST_KEYS.concat(t.K.FRAME_KEYS), core = js(join(SRC, 'js')).map(f => readFileSync(f, 'utf8')).join('\n');
  t.eq(C.filter(k => k !== 'id' && !new RegExp('\\b(?:D|K|COAST_IN\\.d)\\.' + k + '\\b').test(core)), [], 'alt i pakka blir lest');

  // ---- put in last or put in at once: the same game ----
  const last = t.edited(s => SEED + s), first = t.edited(s => SEED + s.replace(START, '').replace(REG, REG + START)), A = marks(last), B = marks(first);
  t.eq(last.COAST_IN.id + ' ' + first.COAST_IN.id, t.K.COAST_PACK.id + ' ' + t.K.COAST_PACK.id, 'begge har kysten inne');
  t.ok(Object.keys(A).length > 850, Object.keys(A).length + ' verdier i kjernen sammenlignet');
  t.eq(diff(A, B), [], 'regnet ut til slutt eller der de står: alle verdiene er like');

  // ---- without the coast: nothing is half there, and it can come later ----
  const wait = t.edited(s => SEED + s.replace(START, '')), TAB = ['PIERS', 'SEAMARKS', 'CLIM', 'TIDEP', 'RU', 'SEA_ICE', 'STROM', 'LNET', 'PIERBOX', 'RORBUER', 'MOTTAK', 'STEDER_D', 'FERJE_D', 'FISKE_T'];
  t.eq(TAB.filter(n => wait.get(n) !== null), [], 'før kysten er inne, er tabellene null');
  t.throws(() => wait.coastStart({...wait.COAST_PACK, rules:undefined}, wait.FRAME_PACK), 'en pakke uten reglene');
  t.throws(() => wait.coastStart(null, wait.FRAME_PACK), 'ingen pakke');
  t.eq([wait.COAST_IN.id, wait.COAST_IN.d, wait.get('RU'), wait.PORTS.some(p => p.coastal)], ['', null, null, false], 'og da er ingenting lagt inn');
  wait.coastStart(wait.COAST_PACK, wait.FRAME_PACK);
  t.eq(diff(A, marks(wait)), [], 'kommer kysten senere, blir spillet det samme');
  t.throws(() => wait.coastStart(wait.COAST_PACK, wait.FRAME_PACK), 'kysten lagt inn to ganger');

  // ---- and one number changed in a file is seen ----
  const one = t.edited(s => SEED + s.replace(START, `COAST_PACK.tide.points[0][COAST_PACK.tide.cols.indexOf('zc')] += 0.01; COAST_PACK.rorbuer.r[0][0] += 0.001; COAST_PACK.strom.s[0][0] += 0.001; COAST_PACK.climate.pts[3].t[6] += 0.1; COAST_PACK.piers[0][1] += 0.001;\n` + START));
  const D = diff(A, marks(one)); t.eq(['TIDEP', 'RORBUER', 'STROM', 'CLIM', 'PIERS'].filter(n => !D.includes(n)), [], 'ett tall endret i fem av filene ses i tabellene deres');
  t.eq(D.filter(n => ['PORTS', 'RU', 'SEA_ICE', 'LNET', 'FLEET'].includes(n)), [], 'og de andre er som før');

  // ---- out of the page (part b, tools/oppstart/kystdel.mjs): the page has the names, the two files the values ----
  const HODE = '<title>x</title><script id="bld" type="application/octet-stream"></script>', bygd = {};
  const side = t.edited(s => { const o = Object.assign(bygd, del(HODE + s)); return SEED + o.html.slice(o.html.indexOf(HODE.slice(16)) + HODE.length - 16); });
  t.eq(bygd.packs.map(p => p.id), ['kyst-' + t.K.COAST_PACK.id, 'kyst-ramme'], 'to pakker: kystens og den alle kyster deler');
  const urort = t.edited(s => SEED + s.replace(START, ''));   // (the game works on the pack's own tables once it is in)
  t.ok([urort.COAST_PACK, urort.FRAME_PACK].every((o, i) => JSON.stringify(o) === bygd.packs[i].json), 'filene har det pakka i kjernen har');
  t.eq([side.COAST_PACK.id, side.COAST_KEYS, side.FRAME_KEYS], [t.K.COAST_PACK.id, t.K.COAST_KEYS, t.K.FRAME_KEYS], 'siden har navnene');
  t.eq(TAB.concat('COAST_IN').filter(n => n === 'COAST_IN' ? side.COAST_IN.d !== null : side.get(n) !== null), [], 'og ingen verdier: kjernen er lest uten at kysten er lagt inn');
  let linjer = 0; t.edited(s => { linjer = (HODE + s).split('\n').length; return s + '\n'; });
  t.eq(bygd.html.split('\n').length, linjer, 'ingen linje flyttes, så feillista peker på rett linje');
  t.throws(() => side.coastStart({...side.COAST_PACK}, side.FRAME_PACK), 'de tomme navnene tas ikke for en kyst');
  const [kyst, ramme] = bygd.packs.map(p => JSON.parse(p.json)); side.coastStart(kyst, ramme);
  t.eq(diff(A, marks(side)).filter(n => !['COAST_PACK', 'FRAME_PACK'].includes(n)), [], 'med filene lagt inn er spillet det samme');
  // (what the build must not let through)
  t.edited(s => { const H = HODE + s;
    t.throws(() => del(H.replace('\n  rules:', ' rules:')), 'et navn som ikke begynner sin egen linje');
    t.throws(() => del(H.replace('\n  rules:', '\n  rules:1 && ')), 'et uttrykk i pakka: verdiene leses som data og kjøres aldri');
    t.throws(() => del(H.replace('\n  rules:', '\n  tide:{},\n  rules:')), 'et navn som står to ganger');
    t.throws(() => del(H.replace("{id:'norge'", "{id:'Norge/x'")), 'et navn som ikke kan stå i et filnavn');
    t.throws(() => del(H.replace(START, '')), 'linja som legger pakka inn, er borte');
    t.throws(() => del(H + START), 'linja som legger pakka inn, står to ganger');
    return s + '\n'; });
  // (build.mjs' marks of the source file stay on their lines: without them the error list names a wrong line for the code after the pack)
  const M = l => '/*@@src js/core/01-world.js:' + l + '@@*/', liten = [HODE + 'const FRAME_PACK = {', '  is:{"a":1}' + M(2) + ',', '  havflaate:"{}"' + M(3), '};', "const COAST_PACK = {id:'prove',",
    '  piers:[1,', ' 2', ']' + M(6) + ',', '  fyr:{', '}' + M(7), '};', 'const COAST_KEYS = 1;', 'coastStart(COAST_PACK, FRAME_PACK);', ''].join('\n'), kort = del(liten);
  const merker = s => s.split('\n').flatMap((l, i) => (l.match(/\/\*@@src [^*]*\*\//g) || []).map(m => i + ' ' + m));
  t.eq(merker(kort.html), merker(liten), 'kildemerkene står på de samme linjene som før');
  t.eq(kort.packs.map(p => p.json), ['{"id":"prove","piers":[1,2],"fyr":{}}', '{"is":{"a":1},"havflaate":"{}"}'], 'og er ikke med i filene');
  t.throws(() => forut(bygd.html), 'ingen lenker i hodet til pakker som ikke er skrevet til fil');
}
