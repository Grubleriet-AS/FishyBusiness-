#!/usr/bin/env node
// Unit tests for the core (29.10.2026): the pure simulation logic (quotas, rules, stability …) checked in Node,
// without a build, a browser or Playwright. The core files cannot be imported one by one (they share one script scope and depend on
// the order in src/index.html), so this assembles js/core/* in the template's order, expands the @include data as build.mjs does, and
// runs the whole core once per test file with the browser stubbed (no location, so the world clock is off and the game keeps
// its own clock from 0). Each *.test.mjs in this folder gets a context of its own and the core's functions by name.
//
//   node tests/unit/run.mjs            all the tests
//   node tests/unit/run.mjs quota      the files whose name has «quota»
//   KYST_UNIT_JOBS=1 node tests/unit/run.mjs   one after the other in this process (the default: one worker process a core, at most eight)
//
// A test file exports `export default function (t){ … }` and uses t.eq, t.near, t.ok, t.throws and t.K (the core's names), and may export
// `stubs` to change the browser it runs in (location, localStorage …) and call t.fresh(stubs) for a second core. It prints one
// OK line per check and a FEIL line for a failure, as the Playwright tests do; the exit code is 1 on any failure. tests/run.py runs this
// first when a file in src/js/core/ or here has changed, and /lever runs it before a push.
import { readFileSync, readdirSync } from 'node:fs';
import { dirname, join, basename } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { fork } from 'node:child_process';
import { availableParallelism } from 'node:os';
import { inspect } from 'node:util';
import { utvid } from '../../tools/ci/byggmerke.mjs';

const HERE = dirname(fileURLToPath(import.meta.url)), ROOT = join(HERE, '..', '..'), SRC = join(ROOT, 'src');
// the folder the test files are read from: this one, or the runner's own fixtures when its test asks (tests/unit/kjorer.test.mjs
// sets KYST_UNIT_DIR=kjorer; only a folder inside this one, and the last line says so, so a run of the fixtures is never taken for the real one)
const SUB = process.env.KYST_UNIT_DIR || '';
if (SUB && !/^[a-z0-9_-]+$/.test(SUB)) throw new Error('KYST_UNIT_DIR: bare en mappe rett under tests/unit/');
const DIR = SUB ? join(HERE, SUB) : HERE;

// the same expansion as build.mjs, by the same reader (tools/ci/byggmerke.mjs): a target outside src/ or a mark in a comment stops it
const expand = file => utvid(SRC, file);
// the core files in the template's order (the template is the one place that order is written)
const coreFiles = [...readFileSync(join(SRC, 'index.html'), 'utf8').matchAll(/@include\((js\/core\/[^)]+)\)/g)].map(m => m[1]);
if (!coreFiles.length) throw new Error('no js/core includes in src/index.html');
const CORE = coreFiles.map(f => `// ---- ${f}\n` + expand(f)).join('\n');

// the names a test may ask for: every top-level function, const and let in the core (one shared script scope, so `let S` and the
// functions are reachable by name from a later script in the same context, which is how the game's own files see them)
// (and the upper-case names after a comma in such a line: «const WORLD_T0 = …, WORLD_SEED = …» in 01-world.js; before 12.11.2026 a test
// that asked for WORLD_SEED got undefined, and «the same in two saves with WORLD_SEED» compared two saves with no seed)
const multiNames = src => [...src.matchAll(/^(?:const|let)\s[^\n;]*?,\s*([A-Z][A-Z0-9_]*)\s*=[^=>]/gm)].map(m => m[1]);
const NAMES = [...new Set([...CORE.matchAll(/^(?:function\s+([A-Za-z_$][\w$]*)|(?:const|let)\s+([A-Za-z_$][\w$]*))/gm)].map(m => m[1] || m[2]).concat(multiNames(CORE)))];

// the browser, as little of it as the core needs to run its top level: no location (so WCLOCK is off), an empty document, a
// localStorage that keeps nothing, timers that never fire, and a Worker that does nothing (the vec and coast workers are made on demand)
function browserStubs(){
  const noop = () => {}, el = () => ({style:{}, classList:{add:noop, remove:noop, toggle:noop, contains:() => false}, setAttribute:noop, getAttribute:() => null,
    addEventListener:noop, removeEventListener:noop, appendChild:noop, querySelector:() => null, querySelectorAll:() => [], getContext:() => null, textContent:'', hidden:true, dataset:{}});
  const store = {}; const storage = {getItem:k => k in store ? store[k] : null, setItem:(k, v) => { store[k] = String(v); }, removeItem:k => { delete store[k]; }, clear:noop, key:() => null, length:0};
  const document = {getElementById:() => null, querySelector:() => null, querySelectorAll:() => [], createElement:el, createElementNS:el, body:el(), documentElement:el(), head:el(),
    addEventListener:noop, removeEventListener:noop, hidden:false, visibilityState:'visible', fonts:{ready:Promise.resolve()}};
  const window = {document, localStorage:storage, sessionStorage:storage, navigator:{userAgent:'node', language:'nb', onLine:true, storage:{}},
    location:undefined, requestAnimationFrame:() => 0, cancelAnimationFrame:noop, setTimeout:() => 0, clearTimeout:noop, setInterval:() => 0, clearInterval:noop,
    addEventListener:noop, removeEventListener:noop, dispatchEvent:noop, matchMedia:() => ({matches:false, addEventListener:noop}),
    Worker:function (){ this.postMessage = noop; this.terminate = noop; }, Image:function (){}, Audio:function (){}, AudioContext:undefined, webkitAudioContext:undefined,
    fetch:() => Promise.reject(new Error('no network in the unit tests')), screen:{width:1280, height:800}, innerWidth:1280, innerHeight:800, devicePixelRatio:1,
    alert:noop, confirm:() => false, open:noop, scrollTo:noop, getComputedStyle:() => ({getPropertyValue:() => ''}), history:{replaceState:noop, pushState:noop}};
  window.window = window; window.self = window;
  return window;
}

// one fresh core per test file. The core runs as the body of one ordinary function in Node's own realm (a node:vm context makes every
// global lookup go through an interceptor, which made PIERBOX in 07-harbours.js take 13 s instead of 0.1), with the browser's names as
// parameters that shadow Node's globals. The core's top-level functions, consts and lets are then locals of that function, and a direct
// eval appended inside the same body hands them out by name (and `set` assigns to them, so a test can do set('S', newState())).
const PARAMS = ['Math', 'window', 'self', 'document', 'localStorage', 'sessionStorage', 'navigator', 'location', 'requestAnimationFrame', 'cancelAnimationFrame',
  'setTimeout', 'clearTimeout', 'setInterval', 'clearInterval', 'addEventListener', 'removeEventListener', 'dispatchEvent', 'matchMedia', 'Worker', 'Image', 'Audio',
  'AudioContext', 'webkitAudioContext', 'fetch', 'screen', 'innerWidth', 'innerHeight', 'devicePixelRatio', 'alert', 'confirm', 'open', 'scrollTo', 'getComputedStyle', 'history'];
const EXPORTER = `\nconst __K = {set:(n, v) => { __K.__v = v; eval(n + ' = __K.__v'); }, get:n => eval(n)};
for (const n of ${JSON.stringify(NAMES)}) { try { __K[n] = eval(n); } catch (e) {} }
return __K;`;
const FNS = {};
// a test file may also ask for scripts after the core (export const scripts = ['js/vessel3d.js']: the boat models, which need no WebGL)
// and for the page's data elements (export const data = true: document.getElementById('glb-sjark') gives the model's base64 as the
// built page's <script type="application/octet-stream"> does), so the models are checked in Node from src/data/ without a build
const DATAEL = Object.fromEntries([...readFileSync(join(SRC, 'index.html'), 'utf8').matchAll(/<script id="([^"]+)" type="application\/octet-stream"(?: data-ask)?>@include\(([^)]+)\)<\/script>/g)].map(m => [m[1], m[2]]));
const DATACACHE = {};
function dataEl(id){ const f = DATAEL[id]; if (!f) return null; if (!(f in DATACACHE)) DATACACHE[f] = readFileSync(join(SRC, f), 'utf8'); return {textContent:DATACACHE[f]}; }
// `stubs` from a test file (export const stubs = {location:{hash:'#seed=5', hostname:'localhost'}}) replace the defaults by name. Math is a
// copy of its own (Object.create(Math)) so a core that replaces Math.random (#seed) does not touch the harness's or the next test's
function fresh(stubs, scripts, data){
  const key = (scripts || []).join('|');
  if (!FNS[key]){ const extra = (scripts || []).map(f => `// ---- ${f}\n` + expand(f)).join('\n'), src = CORE + '\n' + extra;
    const names = [...new Set([...src.matchAll(/^(?:function\s+([A-Za-z_$][\w$]*)|(?:const|let)\s+([A-Za-z_$][\w$]*))/gm)].map(m => m[1] || m[2])
      .concat([...src.matchAll(/^(?:const|let)\s[^\n]*?;\s*function\s+([A-Za-z_$][\w$]*)/gm)].map(m => m[1])).concat(multiNames(src)))];   // (vessel3d.js puts a function after a const on one line: glbHas)
    FNS[key] = new Function(...PARAMS, src + EXPORTER.replace(JSON.stringify(NAMES), JSON.stringify(names))); }
  const w = Object.assign(browserStubs(), stubs || {}); w.Math = Object.create(Math);
  if (data){ const gid = w.document.getElementById; w.document.getElementById = id => dataEl(id) || gid(id); }
  return {K:FNS[key](...PARAMS.map(p => w[p]))};
}

function harness(name, K){
  const out = [];
  let fails = 0;
  const say = (ok, msg, got) => { out.push((ok ? 'OK ' : 'FEIL ') + name + ': ' + msg + (ok || got === undefined ? '' : ' (fikk ' + fmt(got) + ')')); if (!ok) fails++; };
  const fmt = v => { try { return typeof v === 'number' ? String(Math.round(v * 1000) / 1000) : JSON.stringify(v); } catch (e){ return String(v); } };
  return {
    K, out, get fails(){ return fails; },
    ok:(c, msg) => say(!!c, msg, c),
    eq:(a, b, msg) => say(JSON.stringify(a) === JSON.stringify(b), msg + ' = ' + fmt(b), a),
    near:(a, b, tol, msg) => say(typeof a === 'number' && Math.abs(a - b) <= tol, msg + ' ≈ ' + fmt(b) + ' ±' + fmt(tol), a),
    throws:(fn, msg) => { let t = false; try { fn(); } catch (e){ t = true; } say(t, msg + ' kaster'); },
    note:msg => out.push('   ' + name + ': ' + msg)
  };
}

// the page's number formats (ui/02-format-state.js fmt, kr and hm), which the core calls and Node has not loaded: every file starts with
// them, in the plain form the test files give them themselves (25.12.2026). Before, a file that needed one only now and then had it from
// a file before it in the same process: mannskapsordre alone was red in 2 of 32, when a mistake on deck was drawn and written in the log
const p2 = n => String(n).padStart(2, '0');
const uiFormats = K => ({fmt:(n, d = 0) => (+n || 0).toFixed(d).replace('.', ','), kr:n => Math.round(n) + ' kr', hm:H => { const d = K.gDate(H); return p2(d.getUTCHours()) + ':' + p2(d.getUTCMinutes()); }});

// one test file, in this process: the lines it printed, its failures and its checks. A caught exception logged by the core
// (console.error) must still fail its file; tests/run.py extracts FEIL lines from stdout, and the full stack stays in the log too.
async function runFile(f){
  const name = basename(f, '.test.mjs'), report = console.error, lines = [];
  // (the names a file puts on globalThis go with it, 25.12.2026: egnlagring left its own number format, fmt = String, behind, and
  // snurrevad was red whenever the two came to the same worker and none before them had set the right one. Which files share a worker
  // is up to who is free, so what one leaves behind would make another red by chance)
  const had = Object.getOwnPropertyDescriptors(globalThis);
  let fails = 0;
  console.error = (...args) => { fails++; lines.push(['FEIL ' + name + ': console.error', ...args.map(a => typeof a === 'string' ? a : inspect(a))].join(' ')); };
  try {
    const mod = await import(pathToFileURL(join(DIR, f)).href);
    const {K} = fresh(mod.stubs, mod.scripts, mod.data), t = harness(name, K);
    t.fresh = stubs => fresh(stubs, mod.scripts, mod.data).K;
    // a core whose source edit(source) has changed first (kystpakka: the coast put in at another time, or half a coast)
    t.edited = edit => { const src = edit(CORE); if (src === CORE) throw new Error('t.edited: ingenting ble endret'); const w = browserStubs(); w.Math = Object.create(Math); return new Function(...PARAMS, src + EXPORTER)(...PARAMS.map(p => w[p])); };
    for (const [k, f] of Object.entries(uiFormats(K))) if (!(k in globalThis)) globalThis[k] = f;
    try { await mod.default(t); }
    catch (e){ t.out.push('FEIL ' + name + ': ' + (e && e.stack || e)); fails++; }
    if (!t.out.some(line => /^(OK|FEIL) /.test(line))) t.ok(false, 'ingen sjekker utført');
    lines.push(...t.out);
    return {lines, fails:fails + t.fails, checks:t.out.filter(l => l.startsWith('OK ')).length};
  } finally {
    console.error = report;
    for (const k of Object.getOwnPropertyNames(globalThis)) if (!Object.hasOwn(had, k)) delete globalThis[k];   // (names only: Node keeps its own things there under symbols)
    for (const k of Object.getOwnPropertyNames(had)){ const a = had[k], b = Object.getOwnPropertyDescriptor(globalThis, k); if (a.configurable && 'value' in a && (!b || a.value !== b.value)) Object.defineProperty(globalThis, k, a); }
  }
}

// a worker (#366, 20.12.2026): one file at a time from the parent, the answer back, until the parent hangs up
if (process.env.KYST_UNIT_WORKER){
  process.on('message', async f => {
    let r;
    try { r = await runFile(f); }
    catch (e){ r = {lines:['FEIL ' + basename(f, '.test.mjs') + ': ' + (e && e.stack || e)], fails:1, checks:0}; }   // (the file could not be loaded)
    process.send({f, ...r});
  });
} else {
  const want = process.argv.slice(2);
  const files = readdirSync(DIR).filter(f => f.endsWith('.test.mjs') && (!want.length || want.some(w => f.includes(w)))).sort();
  const missing = want.filter(w => !files.some(f => f.includes(w)));
  if (missing.length){ console.error('ukjent testfilter: ' + missing.join(', ')); process.exit(2); }
  if (!files.length){ console.error('ingen testfiler i tests/unit/'); process.exit(2); }
  const t0 = performance.now();
  let fails = 0, checks = 0;
  // The files ran one after the other in one process until 20.12.2026 (#366: 3–5 of the roll-out's 7 minutes). Each file has a core
  // of its own and shares nothing with the next, so they are dealt to worker processes, one file at a time to whoever is free, and
  // printed in the files' order as before. KYST_UNIT_JOBS=1 runs them here, one after the other (as do fewer than four files, where
  // starting a worker costs more than it saves); the default is the machine's cores, at most eight.
  const asked = Number(process.env.KYST_UNIT_JOBS);
  const jobs = Math.max(1, Math.min(asked >= 1 ? Math.floor(asked) : Math.min(availableParallelism(), 8), files.length));
  const done = {};
  let shown = 0;
  const show = () => { for (; shown < files.length && done[files[shown]]; shown++){ const r = done[files[shown]]; for (const line of r.lines) console.log(line); fails += r.fails; checks += r.checks; } };
  if (jobs === 1 || files.length < 4){
    for (const f of files){
      try { done[f] = await runFile(f); }
      catch (e){ done[f] = {lines:['FEIL ' + basename(f, '.test.mjs') + ': ' + (e && e.stack || e)], fails:1, checks:0}; }
      show();
    }
  } else {
    let next = 0;
    await new Promise(resolve => {
      let alive = 0;
      const start = () => {
        if (next >= files.length) return;
        const w = fork(fileURLToPath(import.meta.url), [], {env:{...process.env, KYST_UNIT_WORKER:'1'}});
        let has = null;
        const give = () => { if (next < files.length){ has = files[next++]; w.send(has); } else { has = null; w.disconnect(); } };
        alive++;
        w.on('message', r => { done[r.f] = {lines:r.lines, fails:r.fails, checks:r.checks}; show(); give(); });
        // a worker that dies with a file in hand (process.exit in a test, a rejection nobody caught, out of memory) fails that file,
        // and another worker takes its place: no file is left without an answer, and none counts as green without having run
        w.on('exit', (code, sig) => {
          alive--;
          if (has){ done[has] = {lines:['FEIL ' + basename(has, '.test.mjs') + ': arbeideren døde før fila var ferdig (' + (sig || 'kode ' + code) + ')'], fails:1, checks:0}; show(); start(); }
          if (!alive) resolve();
        });
        give();
      };
      for (let i = 0; i < jobs; i++) start();
    });
    for (const f of files) if (!done[f]) done[f] = {lines:['FEIL ' + basename(f, '.test.mjs') + ': fila fikk ikke noe svar'], fails:1, checks:0};
    show();
  }
  console.log(`\n${checks} OK, ${fails} FEIL i ${files.length} fil${files.length === 1 ? '' : 'er'}, på ${Math.round(performance.now() - t0)} ms (kjernen ${(CORE.length / 1e6).toFixed(2)} MB, ${NAMES.length} navn)${SUB ? ', fra tests/unit/' + SUB + '/' : ''}`);
  process.exit(fails ? 1 : 0);
}
