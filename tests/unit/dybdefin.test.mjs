// The chart's own depths round the harbours (DY2, steg 288, 23.12.2026; docs/planer/dybde-naer-land.md): the one reader, depthFine
// (core/01b-mapdata.js), and what asks it: depthF, depthNav, groundCheck's rule for a harbour (harbDeep) and Autonav's worker, on a
// little window made here. Shut to the players until Jonas has measured it on a phone: #dybde2 opens it in the test edition and on a
// developer's own machine only.
import {readFileSync, readdirSync} from 'node:fs';
import {deflateRawSync, inflateRawSync} from 'node:zlib';

const SRC = new URL('../../src/js/', import.meta.url);
const files = d => readdirSync(d, {withFileTypes:true}).flatMap(e => e.isDirectory() ? files(new URL(e.name + '/', d)) : e.name.endsWith('.js') ? [new URL(e.name, d)] : []);
const N = 360, noop = () => {};

// a window as tools/map/game.py packs it: cell(i, j) says [depth in m or null for none (Infinity: 46 m or more), k]
function pack(id, mid, zc, cell){
  const raw = new Uint8Array(2 * N * N);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++){ const [d, k] = cell(i, j), p = j * N + i; raw[p] = d == null ? 0 : d >= 46 ? 255 : Math.max(1, Math.round((d + 5) / 0.2)); raw[N * N + p] = k; }
  const b = deflateRawSync(raw); return {file:'sjo-' + id + '.wasm', hash:id, kind:'sjo', tile:[0, 0], mid, zc, buf:new Uint8Array(b), idx:new Map([['sjo:0:0', [0, b.length, N]]])};
}

export default function (t){
  // ---- the lock ----
  const page = (hostname, hash, ch) => {
    const el = () => ({style:{}, classList:{add:noop, remove:noop, toggle:noop, contains:() => false}, setAttribute:noop, addEventListener:noop, appendChild:noop, getContext:() => null, dataset:{}});
    const document = {querySelector:q => ch != null && /meta\[name="?dsb-channel"?\]/.test(q) ? {content:ch} : null, querySelectorAll:() => [], getElementById:() => null, createElement:el, addEventListener:noop, removeEventListener:noop, body:el(), documentElement:el(), head:el(), hidden:false, visibilityState:'visible'};
    return t.fresh({location:{hash, hostname, search:'', href:'https://' + hostname + '/' + hash}, document}).sjoOpenHere();
  };
  // (planEdition, which editions count, has its own test: autonavlaas.test.mjs. A page is a whole core, a second each)
  t.eq([page('detstorebla.no', '#dybde2'), page('test.detstorebla.no', '#dybde2')], [false, false], 'spillernes bygg er stengt, også på testadressen (/auto/)');
  t.eq([page('test.detstorebla.no', '#no3d,dybde2&ro0', 'test'), page('127.0.0.1', '#dybde2')], [true, true], 'testutgaven og en egen maskin med #dybde2: åpen');
  t.eq(page('127.0.0.1', '#dybde22'), false, 'uten akkurat det prøvevalget: som hos spillerne');
  // (the new Autonav has them with it: its net and ready ways were laid by them; and its lock is theirs, 17c-plan.js planOn)
  t.eq([page('test.detstorebla.no', '#autonav2', 'test'), page('127.0.0.1', '#no3d,autonav2&ro0'), page('test.detstorebla.no', '', 'test')], [true, true, false], 'den nye Autonav har dybdene med seg');
  t.eq([page('detstorebla.no', '#autonav2'), page('thecoldbluegame.com', '#autonav2,dybde2'), page('test.detstorebla.no', '#autonav2')], [false, false, false], 'men ikke hos spillerne');
  t.eq(files(SRC).filter(u => /[^A-Za-z]dybde2[^0-9]/.test(readFileSync(u, 'utf8').replace(/\/\/.*$/gm, ''))).map(u => u.href.split('/').pop()), ['01b-mapdata.js'], 'prøvevalget leses ett sted');
  t.eq(files(SRC).filter(u => /'sjo:0:0'|sjo:0:0/.test(readFileSync(u, 'utf8'))).map(u => u.href.split('/').pop()), ['01b-mapdata.js'], 'og bare leseren åpner et vindu');

  // ---- the reader, on a window with its middle at 500, 500 m (x, z -400 to 1400 m): 10 m of water, land on the chart west of x = 100, a flat
  // that dries 1.4 m from x = 100 to 200, unsure cells of 3 m from 200 to 300, not charted from 1000 to 1100, and 46 m or more from 1200
  globalThis.fflate = {inflateSync:b => new Uint8Array(inflateRawSync(b))};
  const K = t.K, SJO = K.get('SJO'), X = i => -400 + i * 5, zc = 1.4;
  const cell = i => X(i) < 100 ? [-1.8 * zc, 0] : X(i) < 200 ? [-1.4, 3] : X(i) < 300 ? [3, 2] : X(i) < 1000 ? [10, 1] : X(i) < 1100 ? [null, 4] : X(i) < 1200 ? [30, 1] : [Infinity, 1];
  const at = (x, z) => ({x:x / 1000, y:z / 1000}), depthOf = (x, z, old) => { const f = K.depthFine(at(x, z)); return f ? K.sjoMix(f, old) : null; };
  const reset = (...pks) => { SJO.on = true; SJO.list.length = 0; SJO.cell.clear(); SJO.lk = NaN; SJO.ll = null; for (const pk of pks) K.sjoFile(pk); };
  const keep = {on:SJO.on};
  try {
    const A = pack('aaa', [500, 500], zc, cell); reset(A);
    t.near(depthOf(600, 500, 2), 10, 1e-9, 'innenfor: kartets dybde, uansett hva den gamle var'); t.eq([K.depthFine(at(600, 500)).b, K.depthFine(at(600, 500)).k], [0, 1], 'og ingenting igjen av den gamle, sikker rute');
    t.near(depthOf(150, 500, 9), -1.4, 1e-9, 'tørrfall: under null'); t.eq(K.depthFine(at(150, 500)).k, 3, 'og koden vet at det tørker');
    t.near(depthOf(250, 500, 9), 3, 1e-9, 'usikker rute: dybden brukes'); t.eq(K.depthFine(at(250, 500)).k, 2, 'og koden vet at den er usikker (steg 289)');
    t.near(depthOf(200, 500, 9), 0.8, 1e-9, 'midt mellom to ruter: midt mellom dem');
    t.near(depthOf(50, 500, 9), -1.8 * zc, 1e-9, 'land på kartet der spillet har vann: kartets kystlinje, middel høyvann');
    t.near(depthOf(101, 500, 9), -1.4, 1e-9, 'vannet ved landet blandes ikke med landet');
    // the edge of the window and of what is not charted: no step
    t.eq(depthOf(-401 - 3, 500, 7), null, 'utenfor: null'); t.eq(K.depthFine(at(600, 1500)), null, 'og sør for vinduet');
    const line = (x0, x1, z, old, step = 0.5) => { let last = null, big = 0; for (let x = x0; x <= x1; x += step){ const d = depthOf(x, z, old), v = d === null ? old : d; if (last !== null) big = Math.max(big, Math.abs(v - last)); last = v; } return big; };
    let big = 0, last = null; for (let z = 1360; z <= 1410; z += 0.5){ const d = depthOf(600, z, 4), v = d === null ? 4 : d; if (last !== null) big = Math.max(big, Math.abs(v - last)); last = v; }
    t.ok(big > 0.01 && big < 0.2, 'over kanten av vinduet: jevnt fra 10 til 4 m, største trinn per halvmeter ' + big.toFixed(3) + ' m');
    t.near(depthOf(600, 1374, 4), 10, 1e-9, '26 m innenfor kanten: helt kartets');
    t.ok(line(960, 1140, 500, 4) < 0.6, 'inn i det som ikke er kartlagt og ut igjen: uten trinn (' + line(960, 1140, 500, 4).toFixed(3) + ')'); t.near(depthOf(1050, 500, 4) ?? 4, 4, 1e-9, 'ikke kartlagt: den gamle dybden');
    t.near(depthOf(1300, 500, 180), 180, 1e-9, '46 m eller dypere: den gamle når den er dypere'); t.near(depthOf(1300, 500, 20), 46, 1e-9, 'og minst 46 m');
    // two windows over the same water: the nearest middle, and no edge inside the other
    const B = pack('bbb', [1100, 500], zc, () => [6, 1]); reset(A, B);
    t.near(depthOf(600, 500, 2), 10, 1e-9, 'to vinduer: det nærmeste gjelder (vest)'); t.near(depthOf(1040, 500, 2), 6, 1e-9, 'og øst'); t.near(depthOf(1395, 500, 2), 6, 1e-9, 'ved kanten av det ene står det andre fullt');
    // the nearest window is not charted there and the other is (Codex' check of PR #978, 23.12.2026): the depth and how far the layer holds are
    // from the same window. The cover was taken from the one and the cell from the other, and water stood as land, -1.8 zc
    const E1 = pack('eee', [500, 500], zc, i => X(i) < 700 ? [10, 1] : [null, 4]), E2 = pack('fff', [1500, 500], zc, () => [6, 1]);
    for (const [L, n] of [[[E1, E2], 'to vinduer'], [[E2, E1], 'to vinduer, andre rekkefølge']]){ reset(...L);
      t.near(depthOf(900, 500, 7), 6, 1e-9, n + ': det nærmeste er ikke kartlagt der, så det andre gjelder, aldri land'); t.eq(K.depthFine(at(900, 500)).k, 1, n + ': og ruta er sikker'); t.near(depthOf(650, 500, 7), 10, 1e-9, n + ': der det nærmeste er kartlagt, gjelder det');
      let low = Infinity; for (let x = 600; x <= 1300; x += 0.5) low = Math.min(low, depthOf(x, 500, 7)); t.ok(low >= 6 - 1e-9, n + ': aldri grunnere enn det grunneste kartet sier (' + low.toFixed(2) + ')');
      const cut2 = K.sjoCut(600, 200, 1200, 800), o2 = {a:0, b:1, c:0, k:0}; let far = 0; for (let x = 1; x < 600; x += 13) for (let z = 1; z < 600; z += 37){ const v = K.sjoRead(cut2, x, z, o2) ? K.sjoMix(o2, 7) : 7; far = Math.max(far, Math.abs(v - depthOf(600 + x, 200 + z, 7))); }
      t.ok(far < 1e-9, n + ': bakgrunnstråden det samme (' + far + ')'); }
    reset(E1); t.near(depthOf(900, 500, 7) ?? 7, 7, 1e-9, 'bare det som ikke er kartlagt der: den gamle dybden');
    // the picture of the windows (the shore texture in 3D, sjoCells) has the depth the reader has, whichever is drawn last (Codex' second
    // check of PR #978): three windows, one 12 cells beside another with other depths, one 200 cells south with a hole, laid over each other
    // cell by cell as the view does it, against depthFine at the cells' middles
    const F1 = pack('ggg', [500, 500], zc, i => i % 7 ? [3, 1] : [-1.4, 3]), F2 = pack('hhh', [560, 500], zc, i => i % 5 ? [-2.4, 3] : [10, 1]), F3 = pack('iii', [500, 1500], zc, (i, j) => j < 60 && i > 100 && i < 160 ? [null, 4] : i % 3 ? [20, 1] : [Infinity, 1]);
    for (const L of [[F1, F2, F3], [F3, F2, F1], [F2, F1, F3]]){ reset(...L); depthOf(500, 500, 0); const W = L.map(K.sjoWin), D = new Map(); let apart = 0, thin = 0, cells = 0;
      for (const w of W){ const S = K.sjoCells(w, W); for (let j = 0; j < w.nz; j++) for (let i = 0; i < w.nx; i++){ const p = j * w.nx + i, a = S.e[p] / 5, k = (w.j0 + j) * 4096 + w.i0 + i, was = D.get(k) || [0, 0]; D.set(k, [was[0] * (1 - a) + S.d[p] * a, was[1] * (1 - a) + a]); } }
      for (const [k, [d, a]] of D){ const j = Math.round(k / 4096), i = k - j * 4096, f = K.depthFineM((i + 0.5) * 5, (j + 0.5) * 5), E = f ? 1 - f.b : 0; cells++; thin = Math.max(thin, Math.abs(E - a)); if (E > 0) apart = Math.max(apart, Math.abs(d / a - (f.a + f.c * 46) / E)); }
      t.ok(cells > 200000 && apart < 1e-4 && thin < 1e-6, 'bildet av vinduene, ' + L.map(q => q.hash).join(', ') + ': samme dybde og dekning som leseren i ' + cells + ' ruter (' + apart.toFixed(4) + ' m, ' + thin.toFixed(4) + ')'); }
    // just as near to both: the same one in the worker's cut as here, whatever order they come in (13 cells apart, the middle on a cell)
    const G1 = pack('jjj', [500, 500], zc, () => [6, 1]), G2 = pack('kkk', [565, 500], zc, () => [9, 1]), mid = [];
    for (const L of [[G1, G2], [G2, G1]]){ reset(...L); depthOf(500, 500, 0); const c = K.sjoCut(500, 400, 600, 600); mid.push(depthOf(532.5, 502.5, 0)); for (const R of [c, c.slice().reverse()]){ const o = {a:0, b:1, c:0, k:0}; K.sjoRead(R, 32.5, 102.5, o); mid.push(o.a); } }
    t.ok(mid.every(v => v === mid[0]) && (Math.abs(mid[0] - 6) < 1e-9 || Math.abs(mid[0] - 9) < 1e-9), 'midt mellom to vinduer: samme vindu i alle rekkefølger (' + mid.map(v => v.toFixed(1)).join(' ') + ')');
    // what is asked for: a window that is not in, or let go
    const C = pack('ccc', [500, 500], zc, () => [5, 1]), buf = C.buf; C.buf = null; reset(C); t.eq(K.depthFine(at(600, 500)), null, 'et vindu som ikke er kommet: null, aldri en feil');
    C.buf = buf; SJO.lk = NaN; t.near(depthOf(600, 500, 2), 5, 1e-9, 'og kommet'); C.win = null; SJO.lk = NaN; t.near(depthOf(600, 500, 2), 5, 1e-9, 'pakket ut igjen når det er sluppet');
    C.buf = null; t.eq([K.sjoReady(C), K.sjoReady(Object.assign(C, {bad:Date.now()}))], [false, true], 'spillet venter på et vindu som er på vei, og ikke på et som ikke kom');
    SJO.on = false; reset(A); SJO.on = false; SJO.lk = NaN; t.eq([K.depthFine(at(600, 500)), K.sjoIn(0, 0, 1, 1).length, K.sjoVer(0, 0, 500, 500)], [null, 0, ''], 'prøvevalget av: null, og ingen vinduer');

    // ---- the readers over it ----
    const was = Object.fromEntries(['isLand', 'mapSimAt', 'depthHas', 'offDepth', 'inHarbour'].map(k => [k, K.get(k)]));
    try {
      K.set('isLand', p => p.x < 0.1); K.set('mapSimAt', () => false); K.set('offDepth', () => 2); K.set('inHarbour', p => p.y < 0.6);
      const get = x => [K.depthF(at(x, 500)), K.depthNav(at(x, 500))], HD = K.get('HARB_DRAFT');
      const off = [50, 150, 250, 600, 1050].map(get);
      t.eq(off, [[0, 0], ...[1, 2, 3, 4].map(() => [2, HD])], 'av: depthF og depthNav som før (havna regnet som mudret)'); t.eq([K.harbDeep(at(600, 500)), K.harbDeep(at(600, 700))], [true, false], 'av: harbDeep er inHarbour');
      reset(A);
      t.eq(get(50), [0, 0], 'spillets land er land også der kartet er med'); for (const [x, d] of [[150, -1.4], [250, 3], [600, 10]]){ const g = get(x); t.near(g[0], d, 1e-9, 'på: depthF ' + d + ' m'); t.near(g[1], d, 1e-9, 'på: depthNav det samme, ingen mudring'); }
      t.eq(get(1050), [2, HD], 'på, men ikke kartlagt: som før'); t.eq([K.harbDeep(at(600, 500)), K.harbDeep(at(1050, 500)), K.harbDeep(at(600, 700))], [false, true, false], 'harbDeep: bare der kartet ikke gjelder');
      t.eq([K.depthShort(at(250, 500), 3.5), K.depthShort(at(600, 500), 3.5), K.depthShort(at(1050, 500), 9)], [true, false, false], 'depthShort: tre meter i havna er for grunt for tre og en halv der kartet gjelder, aldri i vannet spillet regner som gravd');
      SJO.on = false; t.eq(K.depthShort(at(250, 500), 9), false, 'av: aldri for grunt i havna'); SJO.on = true;
      t.eq([K.depthSound(at(150, 500), 5) >= 0, K.depthSound(at(600, 500), 5) > 9], [true, true], 'ekkoloddet: aldri under null');
      t.near(K.depthOld(at(600, 500)), 2, 1e-9, 'depthOld: dybden uten laget'); t.eq(SJO.on, true, 'og laget er på etterpå');
      // Autonav's worker: a tile over the edge of the window, against depthNav cell by cell
      const cut = K.sjoCut(0, 1000, 500, 1500), o = {a:0, b:1, c:0, k:0}; let worst = 0, nIn = 0;
      for (let x = 101; x < 500; x += 7) for (let z = 1; z < 500; z += 11){ const f = K.depthFineM(x, 1000 + z), v = f ? K.sjoMix(f, 2) : 2, w = K.sjoRead(cut, x, z, o) ? K.sjoMix(o, 2) : 2; worst = Math.max(worst, Math.abs(v - w)); if (f) nIn++; }
      t.ok(nIn > 1000 && worst < 1e-9, 'utsnittet til bakgrunnstråden gir samme dybde som leseren (' + nIn + ' punkter, største forskjell ' + worst + ')');
      // and the field itself where the tile is gathered on a lattice and not from the depth layer's cells (no coast in it, no depth block, or
      // the layer's edge; Codex' third check of PR #978): 60 x 60 cells of 2 m from 90, 500 over the flat that dries and the 3 m beyond, 2 m
      // without the layer. What dries was land there, and the field had 0.8 m over the whole flat
      { const lat = (v, dg) => ({n:7, step:20, v:new Float32Array(49).fill(v), dg}), dg = o => Object.assign({un:new Float32Array(0), st:new Float32Array(0), hb:new Float32Array(0), site:{a:12, w:14, slope:0.5, max:16, want:3.5}, harb:HD}, o || {});
        const F0 = K.get('FARB'), job = (x0, z0, dep) => ({N:60, cell:2, cap:60, q:0.25, zs:20, deck:8, shore:F0.shore, molo:F0.molo, zc:0, fw:K.sjoCut(x0, z0, x0 + 120, z0 + 120), co:null, eo:new Float32Array(0), ec:null, pk:new Float32Array(0), th:new Float32Array(0), dep, dr:null, sit:new Float32Array(0)});
        const z = (r, x, y) => r.z[Math.floor(y / 2) * 60 + Math.floor(x / 2)] / 20; let r = K.farbFieldBuild(job(90, 800, lat(2, dg())));
        t.eq([z(r, 40, 61), z(r, 80, 61)], [0, 0], 'reservefeltet: flata som tørker, er tørr (' + z(r, 40, 61) + ' m)'); r = K.farbFieldBuild(job(210, 800, lat(2, dg()))); t.near(z(r, 40, 61), 3, 0.051, 'og ved siden av er det kartets 3 m, ikke de 2 fra før');
        r = K.farbFieldBuild(job(90, 800, lat(-1.4))); t.eq(z(r, 40, 61), 0, 'også når rutenettet selv sier at det tørker');
        r = K.farbFieldBuild(job(110, 800, lat(2, dg({hb:Float32Array.from([40, 61, 30])})))); t.eq(z(r, 40, 61), 0, 'ingen mudret havn der kartet gjelder');
        r = K.farbFieldBuild(job(110, 800, lat(2, dg({st:Float32Array.from([30, 60, 1, 0, 0])})))); t.eq(z(r, 30, 66), 0, 'og plassen foran naustet graves ikke ut der heller (steg 289)');
        r = K.farbFieldBuild(job(1500, 800, lat(2, dg({hb:Float32Array.from([40, 61, 30])})))); t.eq([K.sjoCut(1500, 800, 1620, 920).length, z(r, 40, 61)], [0, Math.min(HD, 12.7)].map(v => +v.toFixed(2)), 'uten vindu: havna er mudret som før');
        // over the window's edge, where a berth is dredged: mixed first and dredged after, as unitDredge and siteDredge do (Codex' fourth check:
        // 8.8 m where it is 8, for the lattice had the dredged depth). Father's naust with its face at 600, 1385, the window out at z = 1400
        const S0 = K.get('S'), P0 = K.get('PCELL'); try { K.set('PCELL', new Map()); K.set('S', {naust:{o:[600, 1385], u:[1, 0]}}); const x0 = 540, z0 = 1330, W = K.get('SITE_DRAFT') + 0.5;
          t.near(K.depthOld(at(600, 1390)), W, 1e-9, 'depthOld: plassen foran naustet er gravd ut'); t.eq([K.depthBed(at(600, 1390)), SJO.bed, SJO.on], [2, false, true], 'depthBed: bunnen før det graves, uten laget');
          const G = K.get('farbDredgeG')(x0, z0, 120); let q = G.next(); while (!q.done) q = G.next(); const v = new Float32Array(3721); for (let k = 0; k < 3721; k++) v[k] = K.depthBed(at(x0 + (k % 61) * 2, z0 + Math.floor(k / 61) * 2));
          r = K.farbFieldBuild(job(x0, z0, {n:61, step:2, v, dg:q.value})); let far = 0, n = 0, mid = 0; const dN = (i, j) => K.depthNav(at(x0 + i * 2 + 1, z0 + j * 2 + 1));
          for (let j = 1; j < 59; j++) for (let i = 1; i < 59; i++){ let m = Infinity; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) m = Math.min(m, dN(i + a, j + b)); far = Math.max(far, Math.abs(r.z[j * 60 + i] / 20 - Math.min(12.7, m))); n++; const f = K.depthFineM(x0 + i * 2 + 1, z0 + j * 2 + 1); if (f && f.b > 0.1 && f.b < 0.9 && Math.abs(i - 30) < 6 && j > 28) mid++; }
          t.ok(mid > 50 && far <= 0.051, 'feltet over kanten av vinduet er depthNav, også der det er gravd (' + n + ' ruter, ' + mid + ' i overgangen: ' + far.toFixed(3) + ' m)'); } finally { K.set('S', S0); K.set('PCELL', P0); } }
      t.ok(K.farbFieldVer(2, 0, 0) !== K.farbFieldVer(2, 40, 40), 'en flis som har et vindu over seg, bygges om når det kommer; en langt unna ikke');
    } finally { for (const k in was) K.set(k, was[k]); }
  } finally { reset(); SJO.on = keep.on; }
}
