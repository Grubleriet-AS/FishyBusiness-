#!/usr/bin/env python3
"""Grensene: which ocean vessels each place takes by the quay rule (06b-coastports.js placeWhy), which of them the new planner
has a bane for, out to open water and in again, and what each part of the coast has left of plants and yards for each size
(Autonav 2.0, steg 142; Jonas 28.11.2026: places an ocean vessel has no way in to are shut to her in the chart plotter).

    python3 tools/autonav/grenser.py --tar FILE.json [--bare id,id]       the places and the ocean vessels each takes today (the game's own rule, on the bench's page;
                                                                          --bare: only those, into FILE as it is, after a place is moved)
    python3 tools/autonav/grenser.py --tabell TAR.json TURER.jsonl [...]  the table, from that and the bench's runs (benk.py --alle --bare-rute)
    python3 tools/autonav/grenser.py --data TAR.json TURER.jsonl [...]    writes src/data/innseiling.json: per place, the ocean vessels the quay rule takes that have no way in, and why
                                                                          (--bare id,id: only these places, the rest of the file kept. After places are moved: their old limits are
                                                                          taken out first, --data TAR.json --bare id,id with no runs, and the game built, as the bench asks them too)

    python3 tools/autonav/grenser.py --dybde FILE.jsonl [--del i/n] [--bare id,id]   by the chart's own depths (#dybde2, steg 289): every boat type, the coast's too, at every place it takes
    python3 tools/autonav/grenser.py --dybde-tabell FILE.jsonl [...]      what that says: the places with a limit, and the coast's boats left without a plant, a yard or a shop within reach
    python3 tools/autonav/grenser.py --dybde-data FILE.jsonl [...]        writes it to «dybde» in src/data/innseiling.json
    python3 tools/autonav/grenser.py --naboer PAR.jsonl [...]             the places a boat gets to open water from and no farther (tools/autonav/par.py's lines): added to «dybde», and kept
                                                                          for themselves in «naboer», so the two above do not lose them (steg 144)
    python3 tools/autonav/grenser.py --ligger FILE.jsonl [--del i/n] [--bare id,id]   the places where vessels of the game lie by the berth day and night (a ferry quay beside a yard), and the
                                                                          types that never get past them there: a line each, every type the place takes at eight hours of the day (steg 146)
    python3 tools/autonav/grenser.py --ligger-data FILE.jsonl [...]       writes it to «dybde» (trangt), and to «ligger» by itself, as --naboer does
    python3 tools/autonav/grenser.py --over FILE.jsonl [--del i/n] [--bare id,id]     the ferry quays where one that lies over shuts the way in or out at a place, a winter and a summer week hour
                                                                          by hour, and the longest she still has to wait with those laid elsewhere (05b-ferje.js ferjeAway; steg 146)
    python3 tools/autonav/grenser.py --over-data FILE.jsonl [...]         writes the quays to «over»; then --ligger again, for the places they freed
    python3 tools/autonav/grenser.py --hjem-data TURER.jsonl [...]        the rorbuer and the naust a boat of up to 15 m has no way in to or out from, by benk.py --hjem --uten-grenser: written to «hjem» (steg 146)

With the chart's own depths nothing is dug, so a place can be too shallow for a coast boat as well. --dybde lays every type the place takes at
her berth there: with less than half a metre under her keel at the lowest tide the quay itself is too shallow (kai), else the new planner
finds her bane out to open water and in again, or says why there is none (grunt, trangt, bru). The other vessels are not there: one lying
still in the way that hour is no limit. A place takes a type «with a bane» when the bench has a bane for her both out and in. Every type is
planned herself (26.12.2026): that a bigger one has a bane was taken to say a smaller one has one too, and it does not. She can be the higher
one under a bridge, or draw more, and the search itself is no sure thing: of 562 pairs of place and ocean vessel, ten were wrong that way.
--tar needs what benk.py needs (dist-vec/ with the whole coast, or KYST_DIST).
"""
import argparse, asyncio, collections, datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'src', 'data', 'innseiling.json')
HAV = ['ringnot38', 'autoliner', 'snokrabbe', 'bunntral', 'pelagisk']   # by length
LEN = {'ringnot38': 38.55, 'autoliner': 45.4, 'snokrabbe': 50, 'bunntral': 60.3, 'pelagisk': 75}
LIST = r"""() => PORTS.filter(q => !(typeof HAVN !== 'undefined' && HAVN.shut && typeof isBerth === 'function' && isBerth(q.id))).map(q => ({id:q.id, navn:q.name, lat:+natLL(q.p).lat.toFixed(4), lon:+natLL(q.p).lon.toFixed(4), slag:q.mottak || q.havOnly ? 'mottak' : /verft/.test(q.sted || '') ? 'verft' : /butikk/.test(q.sted || '') ? 'butikk' : 'annet'}))"""
TAR = r"""async (id) => { if (typeof INNSEILING !== 'undefined' && INNSEILING) INNSEILING.steder = {};   /* (the quay rule alone, not the limits this file is made from) */ const E = await BK.end({port:id}); if (E.skip) return {skip:E.skip}; const out = {}; for (const t of Object.keys(VESSELS)) if (VESSELS[t].cls === 'hav'){ const w = BK.takes(E, t); out[t] = w ? String(w) : null; } return {tar:out}; }"""


def kind(pid): return 'mottak' if pid.startswith('m') and pid[1:2].isupper() else 'verft' if pid.startswith('sv') else 'butikk' if pid.startswith('sb') else 'annet'
def del_(lat): return 'sør' if lat < 63 else 'midt' if lat < 67 else 'nord'


async def tar(path, only=()):
    sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tests'))
    os.environ.setdefault('KYST_DIST', os.path.join(ROOT, 'dist-vec'))
    import benk  # noqa: F401 (the bench's own environment)
    src = open(os.path.join(ROOT, 'tests', 'allesteder.py'), encoding='utf-8').read().split('\nasync def main():')[0]
    ns = {'__file__': os.path.join(ROOT, 'tests', 'allesteder.py'), '__name__': 'allesteder_js'}; exec(compile(src, ns['__file__'], 'exec'), ns)
    from _env import GAME, boot
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch(); res = {}; P = None
        async def page():
            pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d'))
            await pg.evaluate(ns['SETUP'], ['kyst21', 0, True]); await pg.evaluate(open(os.path.join(HERE, 'benkobs.js'), encoding='utf-8').read()); await pg.evaluate(open(os.path.join(HERE, 'benk.js'), encoding='utf-8').read()); return pg
        pg = await page(); P = await pg.evaluate(LIST)
        if only: P = [q for q in P if q['id'] in only]   # (--bare: these places measured again, the rest of FILE kept)
        for k, q in enumerate(P):
            if k and k % 60 == 0: await pg.context.close(); pg = await page()   # (a fresh page: the map of the whole coast is not kept in one)
            try: r = await asyncio.wait_for(pg.evaluate(TAR, q['id']), 120)
            except Exception as e: r = {'skip': 'feil: ' + str(e)[:80]}
            res[q['id']] = dict(q, **r); print('%-22s %-28s %s' % (q['id'], q['navn'][:28], ' '.join(t for t in HAV if r.get('tar') and r['tar'].get(t) is None) or (r.get('skip') or '-')), flush=True)
        await br.close()
    if only and os.path.exists(path): res = dict(json.load(open(path, encoding='utf-8'))['steder'], **res)
    json.dump({'laget': datetime.date.today().isoformat(), 'steder': res}, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print('skrev', path, len(res))


# one place by the chart's own depths: {type: null (a bane both ways) or [why, the least depth by her berth in m below chart datum, the planner's own words]}
DYBDE = r"""async (id) => { const I = typeof INNSEILING !== 'undefined' && INNSEILING; if (I){ I.steder = {}; I.dybde = {}; I.plass = {}; }   /* (none of the limits this makes, and her berth in the middle of the face) */
  for (const q in BERTHPOSE) if (q.startsWith(id + '|')) delete BERTHPOSE[q];
  if (!SJO.on) throw new Error('the chart depths are not on: #dybde2'); BK.ny = true; BK.strek = id;
  globalThis.fixBoats = () => [];   /* (a vessel that happens to lie still in the way at this hour is no limit of the place, as in data()) */
  const E = await BK.end({port:id}); if (E.skip) return {skip:E.skip}; await farbNeed([E.p], 1.6); const Z = await BK.end({sea:id}), out = {}, V = VESSELS, t0 = performance.now(); let n = 0;
  const T = Object.keys(V).filter(t => !BK.takes(E, t)).sort((a, b) => V[b].draft - V[a].draft || V[b].len - V[a].len);
  const bed = (b, tol = 2) => { let m = Infinity, on = 0; const c = Math.cos(b.hd), s = Math.sin(b.hd); for (let i = 0; i <= 6; i++) for (let j = 0; j <= 2; j++){ const a = (i / 6 - 0.5) * b.Lb, w = (j / 2 - 0.5) * b.Bb, q = {x:b.x + (a * s + w * c) / 1000, y:b.y + (-a * c + w * s) / 1000}; const d = depthNav(q); if (d <= 0 && !(depthFine(q) || {k:1}).k) on++; else m = Math.min(m, d === 0 ? -9 : d); } return on > tol || m === Infinity ? -9 : m; };
  // (the game's own depths: over the chart's own quay the water just outside it, 07-harbours.js quayFoot. A corner of her on the chart's land, two of the 21 points, is its 5 m cells; with more of her there she cannot lie)
  for (const t of T){ const v = V[t]; let bp = null; for (let k = 0; k < 40; k++){ bp = berthPose(id, t, 'main'); if (Object.keys(BERTHPOSE).some(q => q.startsWith(id + '|' + t + '|main'))) break; await sleep(100); }
    let d = bp ? +bed(bp).toFixed(1) : null;
    /* (too shallow at the middle of a unit's own face: the nearest place along it with water enough, 07-harbours.js berthSlide. Her whole hull within the face, and no nearer its ends than unitAlong lets her. First one with no corner of her on the chart's land: with one there she has no way off it, Lesund with the boat of 45 m) */
    const slots = [], wet = (h, tol) => { const U = UNITS[id]; return +bed(Object.assign({}, bp, {x:bp.x + U.u[0] * h / 1000, y:bp.y + U.u[1] * h / 1000}), tol).toFixed(1); };
    const put = ([h, e]) => { (I.plass[id] || (I.plass[id] = {}))[t] = h; d = e; for (const q in BERTHPOSE) if (q.startsWith(id + '|' + t + '|')) delete BERTHPOSE[q]; (out.plass || (out.plass = {}))[t] = h; };
    if (bp && d < v.draft + 0.5 - 0.05 && UNITS[id] && bp.face.unit){ const U = UNITS[id], g = ugeo(U), lx = g.berth.main[0] + (bp.a || 0), r = g.E - v.len / 2 - UNIT_END;
      for (const tol of [0, 2]) for (let k = 1; k <= 2 * g.E && !slots.length; k++) for (const h of [k, -k]){ if (Math.abs(lx + h) > r) continue; const e = wet(h, tol); if (e >= v.draft + 0.5 - 0.05){ slots.push([h, e]); for (let n = 1; n <= 4; n++){ const f = h + n * Math.sign(h), q = Math.abs(lx + f) > r ? -9 : wet(f, tol); if (q >= v.draft + 0.5 - 0.05) slots.push([f, q]); } break; } }
      if (slots.length) put(slots.shift()); }
    if (!bp){ out[t] = ['kai', null, 'no berth']; continue; } if (d < v.draft + 0.5 - 0.05){ out[t] = ['kai', d, '']; continue; }
    if (Z.skip){ out[t] = ['trangt', d, Z.skip]; continue; }
    /* (no way from the nearest of them: one of the next 4 m along may have one) */
    BK.cond([t, 3, 225, 0]); let bad = null, was = slots.length ? [I.plass[id][t], d] : null;
    for (;;){ bad = null; for (const [A, B] of [[E, Z], [Z, E]]){ BK.A = A; BK.Z = B; BK.from = BK.put(A); await BK.vecReady([BK.from, B.p]); const q = await BK.route(A, B, BK.from); n++; if (!q.r){ const w = String(q.cause || '') + ' ' + q.why; bad = [/bru/.test(w) ? 'bru' : /grunt|grunn|land|strand/.test(w) ? 'grunt' : 'trangt', d, (A === E ? 'ut: ' : 'inn: ') + q.why + (q.cause ? ' (' + q.cause + ')' : '')]; break; } }
      if (!bad || !slots.length) break; put(slots.shift()); }
    if (bad && was) put(was); out[t] = bad; }
  const plass = out.plass; delete out.plass; return {plass, navn:E.pt.name, slag:E.pt.mottak || E.pt.havOnly ? 'mottak' : E.pt.sted || 'annet', lat:+natLL(E.pt.p).lat.toFixed(3), p:[+E.pt.p.x.toFixed(3), +E.pt.p.y.toFixed(3)], bat:out, n, s:Math.round((performance.now() - t0) / 100) / 10}; }"""


# one place and the vessels that lie by it: {type: 'inn' or 'ut' where her way goes through one of them at every hour asked, and there is none round (17c-plan.js planBane, planMeets)}
LIGGER = r"""async (id) => { if (!SJO.on) throw new Error('the chart depths are not on: #dybde2'); PLAN.on = true; if (INNSEILING.ligger && INNSEILING.ligger[id]) for (const t in INNSEILING.ligger[id]) delete INNSEILING.dybde[id][t];   /* (not what this made) */
  BK.ny = true; BK.strek = id; const E = await BK.end({port:id}); if (E.skip) return {skip:E.skip}; await farbNeed([E.p], 1.6); const Z = await BK.end({sea:id}), V = VESSELS, out = {}, t0 = performance.now(), S0 = S.t, day = Math.floor(S.t / 1440) * 1440; let n = 0; S.boat.pos = {x:E.p.x, y:E.p.y}; await BK.ready();
  const T = Object.keys(V).filter(t => !BK.takes(E, t)).sort((a, b) => V[a].len - V[b].len), H = [12, 1, 7, 18, 4, 10, 15, 22]; if (Z.skip || !T.length) return {navn:E.pt.name, bat:{}, n, skip:Z.skip ? undefined : 'tar ingen'};
  const at = h => { S.t = day + h * 60; FIX.boats = null; fixBoats(E.p.x * 1000, E.p.y * 1000); return FIX.boats.all.some(o => Math.hypot(o.x - E.p.x * 1000, o.z - E.p.y * 1000) < 2.6 * V[T[T.length - 1]].len); };
  try { if (H.every(at)) for (const t of T){ for (const [dir, A, B] of [['inn', Z, E], ['ut', E, Z]]){ let shut = true;
      for (const h of H){ S.t = day + h * 60; BK.cond([t, 3, 225, 0]); S.t = day + h * 60; FIX.boats = null; BK.A = A; BK.Z = B; BK.from = BK.put(A); await BK.vecReady([BK.from, B.p]); const pe = planEnd(id, t); if (!pe){ shut = false; break; }
        const o = {kn:BOAT.vmax, exact:true, [dir === 'inn' ? 'to' : 'from']:pe}, P = await planBane(dir === 'inn' ? BK.from : pe, dir === 'inn' ? pe : B.p, t, o); n++; if (P && P.bane ? !planMeets(P.bane, t, o) : !/b\u00e5t|fart\u00f8y/.test(String(P && P.cause))){ shut = false; break; } }
      if (shut){ out[t] = dir; break; } } } } finally { S.t = S0; FIX.boats = null; }
  return {navn:E.pt.name, bat:out, n, s:Math.round((performance.now() - t0) / 100) / 10}; }"""


# one place, a winter and a summer week: over: the ferry quays ([x, y (m), name]) where one that lies over shuts her way with none round; rest: per type the longest she waits (min) when those
# are laid elsewhere, and for whom; fast: who shuts it that is no such ferry. The types that stand for the rest: one that is longer meets what a shorter one meets
OVER = r"""async (id) => { if (!SJO.on) throw new Error('the chart depths are not on: #dybde2'); PLAN.on = true; if (INNSEILING.ligger && INNSEILING.ligger[id]) for (const t in INNSEILING.ligger[id]) delete INNSEILING.dybde[id][t];
  BK.ny = true; BK.strek = id; const E = await BK.end({port:id}); if (E.skip) return {skip:E.skip}; await farbNeed([E.p], 1.6); const Z = await BK.end({sea:id}), V = VESSELS, t0 = performance.now(), S0 = S.t, F = ferjeInit(), over0 = F.over; let n = 0; S.boat.pos = {x:E.p.x, y:E.p.y}; await BK.ready();
  const T = ['sjark', 'kyst15', 'kyst21', 'ringnot38', 'autoliner', 'snokrabbe', 'bunntral', 'pelagisk'].filter(t => !BK.takes(E, t)), out = {navn:E.pt.name, over:[], rest:{}, fast:{}}; if (Z.skip || !T.length) return Object.assign(out, {skip:'tar ingen'});
  const W = [[], []], over = new Set(), d0 = gDate(S.t / 60), sum = Date.UTC(d0.getUTCFullYear() + 1, 6, 1) - d0.getTime(), weeks = [Math.floor(S.t / 1440) * 1440, Math.floor((S.t + sum / 60000) / 1440) * 1440];
  try { F.over = over; const B = [];
    for (const t of T) for (const [dir, A, C] of [['inn', Z, E], ['ut', E, Z]]){ BK.cond([t, 3, 225, 0]); BK.A = A; BK.Z = C; BK.from = BK.put(A); await BK.vecReady([BK.from, C.p]); const pe = planEnd(id, t); if (!pe) continue; globalThis.FB = globalThis.FB || fixBoats; globalThis.fixBoats = () => []; let P; const a = BK.from, o = {kn:BOAT.vmax, exact:true, [dir === 'inn' ? 'to' : 'from']:pe};
      try { P = await planBane(dir === 'inn' ? a : pe, dir === 'inn' ? pe : C.p, t, o); } finally { globalThis.fixBoats = FB; } n++; if (!P || !P.bane) continue; const Q = []; for (let s = 0; s <= P.bane.len; s += 2){ const q = baneAt(P.bane, s); Q.push([q.X, q.Z, q.psi]); } B.push({t, dir, a, c:C.p, pe, o, Q, boat:planBoat(t, a.x * 1000, a.y * 1000), memo:new Map(), way:new Map()}); }
    S.boat.pos = {x:E.p.x, y:E.p.y}; S.boat.status = 'port'; S.boat.port = id;   /* (she lies there herself: none of them keeps away for her sake) */
    const x0 = Math.min(...B.flatMap(b => b.Q.map(q => q[0]))) - 150, x1 = Math.max(...B.flatMap(b => b.Q.map(q => q[0]))) + 150, z0 = Math.min(...B.flatMap(b => b.Q.map(q => q[1]))) - 150, z1 = Math.max(...B.flatMap(b => b.Q.map(q => q[1]))) + 150;
    // who she meets on the way at the hour of S.t: the vessels there now that her hull comes nearer than the margin, but for those that are as near where she lies (planBoatBy)
    const met = (b, key) => { if (b.memo.has(key)) return b.memo.get(key); const by = planBeside(b.pe.x * 1000, b.pe.y * 1000, b.pe.hd, b.boat, S.t / 60, FARB.side), M = new Map(), near = h => Math.hypot(h.x - b.pe.x * 1000, h.z - b.pe.y * 1000) < BANE.own * b.boat.L + (h.box ? 0 : h.R || 0);
      for (const q of b.Q) farbPose(q[0], q[1], q[2], b.boat, S.t / 60, {m:FARB.side - 0.05, boats:true, trafficOnly:true, skip:h => { if (!(near(h) && planBoatBy(h, {by}))) M.set(h.id, h); return true; }}); const r = [...M.values()]; b.memo.set(key, r); return r; };
    const look = m => { S.t = m; FIX.boats = null; fixBoats(E.p.x * 1000, E.p.y * 1000); return FIX.boats.all.filter(o => o.x > x0 && o.x < x1 && o.z > z0 && o.z < z1).map(o => Math.round(o.x) + ',' + Math.round(o.z) + ',' + Math.round(o.l)).sort().join(';'); };
    const round = async (b, key) => { if (b.way.has(key)) return b.way.get(key); const m = S.t, p = S.boat.pos; S.boat.type = b.t; planFresh(); const P = await planBane(b.dir === 'inn' ? b.a : b.pe, b.dir === 'inn' ? b.pe : b.c, b.t, Object.assign({}, b.o, {past:false})); S.t = m; S.boat.pos = p; n++; const ok = !!(P && P.bane); b.way.set(key, ok); return ok; };
    const who = h => { const q = npcStates(S.t / 60).find(k => Math.hypot(k.p.x * 1000 - h.x, k.p.y * 1000 - h.z) < 2), m = q && /^j(\d+)\.(\d+)$/.exec(q.id); if (!m) return [q ? q.id + ' ' + q.name : 'bøye ' + Math.round(h.x) + ',' + Math.round(h.z), null];
      const s = F.s.find(k => k.i === +m[1]), C = ferjeClock(S.t / 60), v = s.ch[C.sum && s.s ? 's' : 'w'][+m[2]], a = ferjeAt(s, v, C.w, ferjeSailed(s, v, C.H0)); return [q.id + ' ' + q.name, a]; };
    for (const w of weeks) for (let m = w; m < w + 10080; m += 60){ const key = look(m); if (!key) continue; for (const b of B){ const M = met(b, key); if (!M.length || await round(b, key)) continue; for (const h of M){ const [nm, a] = who(h); if (a && a.lain != null && a.lain + a.left >= FERJE_OVER.min) over.add(a.q); else if (!(a && a.lain != null)) out.fast[nm] = (out.fast[nm] || 0) + 1; } } }
    for (const q of over) out.over.push([Math.round(F.q[q].p.x * 1000), Math.round(F.q[q].p.y * 1000), F.q[q].name]);
    for (const b of B) b.memo.clear(); const run = new Map();
    for (const w of weeks){ for (const b of B) run.set(b, 0); for (let m = w; m < w + 10080; m += 10){ const key = look(m); for (const b of B){ const M = key ? met(b, key) : [], shut = M.length > 0 && !await round(b, key), k = shut ? run.get(b) + 10 : 0; run.set(b, k); const o = out.rest[b.t]; if (k && (!o || k > o[0])) out.rest[b.t] = [k, who(M[0])[0]]; } } }
  } finally { S.t = S0; FIX.boats = null; F.over = over0; }
  return Object.assign(out, {n, s:Math.round((performance.now() - t0) / 100) / 10}); }"""


async def dybde(path, dele, only, js=DYBDE):
    """Every place by the chart's own depths (js: LIGGER and OVER, by the vessels that lie there), a line each into FILE; the places FILE has already are not taken again."""
    sys.path.insert(0, os.path.join(ROOT, 'tests')); os.environ.setdefault('KYST_DIST', os.path.join(ROOT, 'dist-vec'))
    src = open(os.path.join(ROOT, 'tests', 'allesteder.py'), encoding='utf-8').read().split('\nasync def main():')[0]
    ns = {'__file__': os.path.join(ROOT, 'tests', 'allesteder.py'), '__name__': 'allesteder_js'}; exec(compile(src, ns['__file__'], 'exec'), ns)
    path = os.path.abspath(path); from _env import GAME, boot
    from playwright.async_api import async_playwright
    G = GAME + ('' if 'no3d' in GAME else ',no3d') + ('' if 'dybde2' in GAME else ',dybde2'); err = []
    had = {json.loads(l)['id'] for l in open(path, encoding='utf-8')} if os.path.exists(path) else set()
    async with async_playwright() as p:
        br = await p.chromium.launch()
        async def page():
            pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); pg.on('pageerror', lambda e: err.append(str(e)[:200])); await boot(pg, G)
            await pg.evaluate(ns['SETUP'], ['kyst21', 0, True]); await pg.evaluate(open(os.path.join(HERE, 'benkobs.js'), encoding='utf-8').read()); await pg.evaluate(open(os.path.join(HERE, 'benk.js'), encoding='utf-8').read()); return pg
        pg = await page(); P = [q['id'] for q in await pg.evaluate(LIST)]
        if dele: i, n = (int(v) for v in dele.split('/')); P = P[i - 1::n]
        P = [q for q in P if (q in only if only else q not in had)]
        for k, q in enumerate(P):
            if k and k % 40 == 0: await pg.context.close(); pg = await page()
            try: r = await asyncio.wait_for(pg.evaluate(js, q), 1800)
            except Exception as e:
                r = {'skip': 'feil: ' + (str(e)[:160] or type(e).__name__)}
                try: await pg.context.close()
                except Exception: pass
                pg = await page()
            with open(path, 'a', encoding='utf-8') as f: f.write(json.dumps(dict(r, id=q), ensure_ascii=False) + '\n')
            if js is OVER: print('%-20s %-34s %s' % (q, r.get('navn', '')[:34], r.get('skip') or '%d ruter %.0f s | %s | venter %s %s' % (r['n'], r.get('s', 0), ', '.join(k[2] for k in r['over']) or '-', r['rest'] or '-', r['fast'] or '')), flush=True); continue
            if js is LIGGER: print('%-20s %-34s %s' % (q, r.get('navn', '')[:34], r.get('skip') or '%d ruter %.0f s | %s' % (r['n'], r.get('s', 0), r['bat'] or '')), flush=True); continue
            print('%-20s %-34s %s' % (q, r.get('navn', '')[:34], r.get('skip') or ('%d ruter %.0f s | ' % (r['n'], r['s']) + ' '.join('%s:%s%s' % (t, w[0], '' if w[1] is None else ' %.1f' % w[1]) for t, w in r['bat'].items() if w) + (' | plass ' + json.dumps(r['plass']) if r.get('plass') else ''))), flush=True)
        await br.close()
    print('ferdig', len(P), 'sidefeil', err[:3], flush=True)


def dlest(files):
    R = {}
    for f in files:
        for l in open(f, encoding='utf-8'):
            r = json.loads(l)
            if r['id'] in R and r.get('skip'): continue   # (a later line stands, but one that failed never over one that did not)
            R[r['id']] = r
    return R


REKK = {'mottak': 40, 'butikk': 60, 'verft': 100}   # km between a place that is shut and the nearest open one of the same kind, over which Jonas is shown it


def dtabell(R):
    SM = ('skiff', 'sjark', 'kyst21'); F = [r for r in R.values() if r.get('skip')]; R = {k: r for k, r in R.items() if not r.get('skip')}
    print('Steder: %d, feil: %d %s' % (len(R), len(F), [(r['id'], r['skip'][:60]) for r in F][:8]))
    coast = [t for t in next(r for r in R.values() if 'skiff' in r['bat'])['bat'] if t not in HAV]
    C = {k: r for k, r in R.items() if any(t in r['bat'] for t in coast)}
    n = lambda r: sum(1 for t in coast if t in r['bat'] and r['bat'][t]); print('Kystbåtene: %d steder åpne for alle, %d for noen, %d for ingen' % (sum(1 for r in C.values() if not n(r)), sum(1 for r in C.values() if 0 < n(r) < len(coast)), sum(1 for r in C.values() if n(r) == len(coast))))
    print('Grunner: %s' % dict(collections.Counter(w[0] for r in R.values() for w in r['bat'].values() if w)))
    print('\n| Sted | Slag | Del | Stengt for |\n|---|---|---|---|')
    for k, r in sorted(C.items(), key=lambda q: (-n(q[1]), q[1]['lat'])):
        if n(r): print('| %s (`%s`) | %s | %s | %s |' % (r['navn'], k, r['slag'], del_(r['lat']), ', '.join('%s (%s%s)' % (t, r['bat'][t][0], '' if r['bat'][t][1] is None else ' %.1f m' % r['bat'][t][1]) for t in coast if r['bat'].get(t))))
    print('\nFor langt til neste for skiff, sjark eller kyst21:')
    for k, r in sorted(C.items(), key=lambda q: q[1]['lat']):
        for t in SM:
            if not r['bat'].get(t): continue
            d = min((((r['p'][0] - q['p'][0]) ** 2 + (r['p'][1] - q['p'][1]) ** 2) ** 0.5, q['navn']) for q in C.values() if q['slag'] == r['slag'] and t in q['bat'] and not q['bat'][t])
            if d[0] > REKK.get(r['slag'], 1e9): print('- %s, %s, %s: %.0f km til %s' % (r['navn'], r['slag'], t, d[0], d[1]))


def ddata(R, only=()):
    """only: these places alone are measured again (--bare), the rest of the file stays as it is"""
    J = json.load(open(OUT, encoding='utf-8')); R = {k: r for k, r in R.items() if not only or k in only}; D = {k: {t: w[0] for t, w in r['bat'].items() if w} for k, r in sorted(R.items()) if not r.get('skip')}; kept = J.get('plass', {}) if only else {}
    if only: D = {**{k: v for k, v in alene(J).items() if k not in D}, **D}
    flett(J, {k: v for k, v in D.items() if v}, J.get('naboer', {})); plass = {**{k: v for k, v in kept.items() if k not in R}, **{k: r['plass'] for k, r in R.items() if r.get('plass')}}; J['plass'] = {k: plass[k] for k in sorted(plass)}; J['plassOm'] = "By the chart's own depths: how far along the face (m) from the middle a boat lies where the middle is too shallow for her, the nearest place with half a metre under her keel (07-harbours.js berthSlide; tools/autonav/grenser.py --dybde). Not edited by hand."
    J['dybdeOm'] = "By the chart's own depths (#dybde2): every boat type a place is shut to, and why: kai (under half a metre of water under her keel by the quay), grunt, trangt, bru (tools/autonav/grenser.py --dybde). Not edited by hand."
    json.dump(J, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('skrev', OUT, len(J['dybde']))


def flett(J, measured, near, lies=None):
    """«dybde» is what was measured at the place, and «naboer» only what its neighbours add to it, «ligger» what the vessels that lie there do: so what they add can be taken out again, by a new measurement of either"""
    rest = lambda D, *had: {k: o for k, v in sorted(D.items()) if (o := {t: w for t, w in v.items() if not any(t in h.get(k, {}) for h in had)})}
    J['naboer'] = rest(near, measured); J['ligger'] = rest(J.get('ligger', {}) if lies is None else lies, measured, J['naboer'])
    J['dybde'] = {k: {**J['ligger'].get(k, {}), **J['naboer'].get(k, {}), **measured.get(k, {})} for k in sorted({*measured, *J['naboer'], *J['ligger']})}
    return J


def alene(J):
    """«dybde» without what the neighbours and the vessels that lie there added"""
    return {k: o for k, v in J.get('dybde', {}).items() if (o := {t: w for t, w in v.items() if t not in J.get('naboer', {}).get(k, {}) and t not in J.get('ligger', {}).get(k, {})})}


def ligger(R):
    J = json.load(open(OUT, encoding='utf-8')); near = J.get('naboer', {}); out = {k: {t: 'trangt' for t in r['bat']} for k, r in sorted(R.items()) if r.get('bat')}
    flett(J, alene(J), near, out); J['liggerOm'] = 'What the vessels of the game that lie by a berth day and night add to «dybde»: the types with no way past them (tools/autonav/grenser.py --ligger). Not edited by hand.'
    json.dump(J, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('skrev', OUT, json.dumps(J['ligger'], ensure_ascii=False))


# where a boat of up to 15 m does not get in to or out from a rorbu or a naust (benk.py --hjem), by type and why, «hjem» (06b-coastports.js homeWhy). A later line of the same trip stands, so the files in the order they were run
def hjem(files):
    R = {}
    for f in files:
        for l in open(f, encoding='utf-8'):
            t = json.loads(l); ty = t.get('type') or t.get('bat')
            if not ty or t.get('kat') != 'hjem': continue
            d, art, pid = t['strek'].split('-', 2); R[pid, ty, d] = None if t.get('skip') else t.get('ingen_rute')   # (skip: the game's own rules do not take her there, and need no table)
    out = collections.defaultdict(dict)
    for (pid, ty, d), w in sorted(R.items()):
        if w and ('for stort' in w or 'not a place' in w): print('ikke en grense, se på den:', pid, ty, d, w); continue   # (the open water the bench chose lies round an island; or the naust is no end for her)
        if w and 'fartøy' not in w: out[pid][ty] = 'bru' if 'brua' in w else 'grunt' if 'grunt' in w else 'trangt'   # (a vessel in the way at the bench's hour is no limit of the place)
    J = json.load(open(OUT, encoding='utf-8')); J['hjem'] = dict(sorted(out.items()))
    J['hjemOm'] = 'By the chart\'s own depths: the boats of up to 15 m with no way in to or out from a rorbu (its id) or the naust by a plant (the plant\'s id), and why (benk.py --hjem, then grenser.py --hjem-data). Not edited by hand.'
    json.dump(J, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('skrev', OUT, 'hjem', len(out), sum(len(v) for v in out.values()))


def over(R):
    J = json.load(open(OUT, encoding='utf-8')); Q = {}
    for r in R.values():
        for x, y, nm in r.get('over') or []: Q[x, y] = nm
    J['over'] = [[x, y, nm] for (x, y), nm in sorted(Q.items(), key=lambda q: (q[1], q[0]))]; J['overOm'] = 'The ferry quays ([x, y] in m, the name) where a ferry that lies over shuts the way to one of the places: she is laid elsewhere meanwhile (05b-ferje.js ferjeAway; tools/autonav/grenser.py --over). Not edited by hand.'
    json.dump(J, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('skrev', OUT, len(J['over']), J['over'])


def selftest():
    J = {'dybde': {'a': {'kyst21': 'kai'}, 'c': {'sjark': 'grunt'}}}; T = lambda **o: json.loads(json.dumps(o))
    flett(J, alene(J), T(a={'sjark': 'grunt', 'kyst21': 'grunt'}, b={'sjark': 'grunt'})); ok = J['dybde'] == {'a': {'sjark': 'grunt', 'kyst21': 'kai'}, 'b': {'sjark': 'grunt'}, 'c': {'sjark': 'grunt'}}
    ok = ok and J['naboer'] == {'a': {'sjark': 'grunt'}, 'b': {'sjark': 'grunt'}}; print('OK' if ok else 'FEIL', 'naboene legger til det som mangler, og det målte står')
    flett(J, alene(J), {}); gone = J['dybde'] == {'a': {'kyst21': 'kai'}, 'c': {'sjark': 'grunt'}} and not J['naboer']; print('OK' if gone else 'FEIL', 'har naboene en vei igjen, er det de la til, borte, og det målte står', J['dybde'])
    flett(J, alene(J), T(b={'sjark': 'grunt'}), T(a={'kyst21': 'trangt', 'bunntral': 'trangt'}, b={'sjark': 'trangt', 'bunntral': 'trangt'})); lies = J['dybde']['a'] == {'bunntral': 'trangt', 'kyst21': 'kai'} and J['dybde']['b'] == {'bunntral': 'trangt', 'sjark': 'grunt'} and alene(J) == {'a': {'kyst21': 'kai'}, 'c': {'sjark': 'grunt'}}
    flett(J, alene(J), J['naboer']); lies = lies and J['ligger'] == {'a': {'bunntral': 'trangt'}, 'b': {'bunntral': 'trangt'}}; flett(J, alene(J), J['naboer'], {}); lies = lies and J['dybde'] == {'a': {'kyst21': 'kai'}, 'b': {'sjark': 'grunt'}, 'c': {'sjark': 'grunt'}}
    print('OK' if lies else 'FEIL', 'fartøy som ligger der hele døgnet, legger til sitt, står når resten måles igjen, og kan tas ut', J['dybde']); sys.exit(0 if ok and gone and lies else 1)


def naboer(files):
    """--dybde asks for a way out to open water a few km off, and a fjord is that too. Halden: 25 km of it inside, and a sound the map has 2 m in. A type that has no way to any of
    the place's neighbours, nor in from them (two of them or more, each for a reason that lasts: grunt, trangt, bru), where a smaller boat has one, is shut to it; for the water,
    every type that draws as much is too. Only the types par.py asks are measured"""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'leia')); import led
    T = {k: v['T'] for k, v in led.boats().items()}; J = json.load(open(OUT, encoding='utf-8')); W = collections.defaultdict(lambda: collections.defaultdict(dict)); out = {}
    for f in files:
        for l in open(f, encoding='utf-8'):
            r = json.loads(l)
            if r.get('nm') or r.get('why'):
                for p, n, d in ((r['a'], r['b'], 0), (r['b'], r['a'], 1)): W[p][r.get('type')][(n, d)] = 'ok' if r.get('nm') else r.get('cause')
    for p, B in W.items():
        o = {}; way = {t: set(w.values()) for t, w in B.items()}
        for t, w in way.items():
            C = {q: c for q, c in B[t].items() if c in ('grunt', 'trangt', 'bru')}
            if 'ok' not in w and len({n for n, d in C}) > 1 and any('ok' in v for v in way.values()): o[t] = collections.Counter(C.values()).most_common(1)[0][0]
        # (the shallowest that is shut out for the water, and every type that draws as much; not where one of those has a way)
        g = min((T[t] for t in o if o[t] == 'grunt'), default=None)
        if g is not None and not any('ok' in way.get(t, ()) for t in T if T[t] >= g): o = {**{t: 'grunt' for t in T if T[t] >= g}, **{t: w for t, w in o.items() if w == 'bru'}}
        if o: out[p] = o
    flett(J, alene(J), out); json.dump(J, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('skrev', OUT, json.dumps(out, ensure_ascii=False))


def les(tarfile, runs):
    T = json.load(open(tarfile, encoding='utf-8'))['steder']; ok = collections.defaultdict(dict); why = collections.defaultdict(dict)
    for f in runs:
        for l in open(f, encoding='utf-8'):
            t = json.loads(l); ty = t.get('type')
            if t.get('skip') or not ty: continue
            d, pid = t['strek'].split('-', 1); has = not t.get('ingen_rute'); o = ok[pid].setdefault(ty, {}); o[d] = has   # (a later run of the same stands: the files in the order given)
            if not has: why[pid][ty] = t['ingen_rute'].split(':', 1)[-1].split('(')[0].strip()
            elif d in ('ut', 'inn') and o.get('ut') and o.get('inn'): why[pid].pop(ty, None)
    rows = {}
    for pid, q in T.items():
        tar_ = [t for t in HAV if q.get('tar') and q['tar'].get(t) is None]; got = ok.get(pid, {}); both = lambda t: got.get(t, {}).get('ut') and got.get(t, {}).get('inn')
        small = {t: (both(t) if t in got else None) for t in ('skiff', 'kyst21')}
        bane = {}
        for t in tar_:
            if t in got: bane[t] = bool(both(t))
            else: bane[t] = None   # (not planned: she is to be planned herself, --rest. The biggest having a bane says nothing sure of a smaller one: of 562 pairs all planned, ten were shut to one where the biggest got in, 26.12.2026)
        rows[pid] = dict(q, tar_=tar_, bane=bane, small=small, why=why.get(pid, {})); rows[pid]['slag'] = q['slag'] if q.get('slag') == 'mottak' else kind(pid)
    return rows


def tabell(rows):
    print('Steder: %d. Tar en havbåt etter kairegelen: %d.' % (len(rows), sum(1 for r in rows.values() if r['tar_'])))
    lim = [r for r in rows.values() if any(v is False for v in r['bane'].values())]; unk = [r for r in rows.values() if any(v is None for v in r['bane'].values())]
    print('\nSteder der en havbåt kairegelen tar, ikke har bane (%d):' % len(lim))
    print('| Sted | Slag | Del | Tar i dag | Har bane | Uten bane (årsak) |\n|---|---|---|---|---|---|')
    for r in sorted(lim, key=lambda r: (del_(r['lat']), r['slag'], r['navn'])):
        yes = [t for t in r['tar_'] if r['bane'][t]]; no = [t for t in r['tar_'] if r['bane'][t] is False]
        print('| %s (`%s`) | %s | %s | %s | %s | %s |' % (r['navn'], r['id'], r['slag'], del_(r['lat']), ', '.join(r['tar_']), ', '.join(yes) or 'ingen', ', '.join('%s (%s)' % (t, r['why'].get(t, '?')) for t in no)))
    if unk: print('\nIkke planlagt (%d): %s' % (len(unk), ', '.join(r['id'] for r in unk[:40])))
    sm = [r for r in rows.values() if r['small'].get('skiff') is False or r['small'].get('kyst21') is False]
    print('\nSteder uten bane for skiff eller kyst21 (%d): %s' % (len(sm), '; '.join('%s (%s%s)' % (r['navn'], del_(r['lat']), ''.join(', %s: %s' % (t, r['why'].get(t, '?')) for t in ('skiff', 'kyst21') if r['small'].get(t) is False)) for r in sorted(sm, key=lambda r: r['lat']))))
    print('\nHva hver landsdel har per havbåt (etter kairegelen i dag → med bane):')
    print('| Del | Slag | ' + ' | '.join(HAV) + ' |\n|---|---|' + '---|' * len(HAV))
    for dl in ('sør', 'midt', 'nord'):
        for sl in ('mottak', 'verft', 'butikk'):
            cells = []
            for t in HAV:
                a = [r for r in rows.values() if del_(r['lat']) == dl and r['slag'] == sl and t in r['tar_']]; b = [r for r in a if r['bane'][t]]; cells.append('%d → %d' % (len(a), len(b)))
            print('| %s | %s | %s |' % (dl, sl, ' | '.join(cells)))


def data(rows, only=()):
    out = {}
    for r in rows.values():
        no = [t for t in r['tar_'] if r['bane'][t] is False]
        if not no: continue
        # (by type, not by length: the crab vessel of 50 m draws 6 m and the trawler of 60 m 5.1, so the shorter one is shut out of
        # places the longer one gets in to. A vessel lying still in the way at the bench's hour is no limit of the place, unless
        # a shorter type is shut out of it for its width)
        o = {}
        for t in no:
            w = r['why'].get(t, ''); k = 'bru' if 'bru' in w else 'grunt' if 'grunt' in w else 'fartøy' if 'fartøy' in w else 'trangt'
            if k == 'fartøy':
                if not any(o.get(u) == 'trangt' for u in no if LEN[u] < LEN[t]): continue
                k = 'trangt'
            o[t] = k
        if o: out[r['id']] = o
    old = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}   # (usikre, tools/steder/kaiflytt.py, and dybde, --dybde-data, are kept)
    if only: out = {**{k: v for k, v in old.get('steder', {}).items() if k not in only}, **{k: v for k, v in out.items() if k in only}}   # (--bare)
    json.dump({**old, 'v': 2, 'laget': datetime.date.today().isoformat(), 'om': 'The ocean vessels with no way in to a place whose quay takes them, and why: grunt, trangt, bru (tools/autonav/grenser.py from the bench, benk.py --alle; 06b-coastports.js innWhy). Not edited by hand.', 'steder': dict(sorted(out.items()))},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('skrev', OUT, len(out))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--tar'); ap.add_argument('--bare', default='', help='with --tar and --data: only these places (ids), measured again into FILE, the rest of it kept'); ap.add_argument('--tabell', nargs='+'); ap.add_argument('--data', nargs='+'); ap.add_argument('--rest', nargs='+', help='the places where a type the place takes is not planned yet, for benk.py --alle --strek'); 
    ap.add_argument('--over'); ap.add_argument('--over-data', nargs='+'); ap.add_argument('--hjem-data', nargs='+'); ap.add_argument('--dybde'); ap.add_argument('--del', dest='dele', default=''); ap.add_argument('--dybde-tabell', nargs='+'); ap.add_argument('--dybde-data', nargs='+'); ap.add_argument('--naboer', nargs='+'); ap.add_argument('--ligger'); ap.add_argument('--ligger-data', nargs='+'); ap.add_argument('--selftest', action='store_true'); a = ap.parse_args()
    if a.selftest: selftest()
    if a.tar: asyncio.run(tar(a.tar, [x for x in a.bare.split(',') if x]))
    elif a.dybde: asyncio.run(dybde(a.dybde, a.dele, [x for x in a.bare.split(',') if x]))
    elif a.over: asyncio.run(dybde(a.over, a.dele, [x for x in a.bare.split(',') if x], OVER))
    elif a.over_data: over(dlest(a.over_data))
    elif a.hjem_data: hjem(a.hjem_data)
    elif a.ligger: asyncio.run(dybde(a.ligger, a.dele, [x for x in a.bare.split(',') if x], LIGGER))
    elif a.ligger_data: ligger(dlest(a.ligger_data))
    elif a.dybde_tabell: dtabell(dlest(a.dybde_tabell))
    elif a.dybde_data: ddata(dlest(a.dybde_data), {x for x in a.bare.split(',') if x})
    elif a.naboer: naboer(a.naboer)
    elif a.tabell: tabell(les(a.tabell[0], a.tabell[1:]))
    elif a.data: data(les(a.data[0], a.data[1:]), {x for x in a.bare.split(',') if x})
    elif a.rest: print(','.join(sorted(r['id'] for r in les(a.rest[0], a.rest[1:]).values() if any(v is False for v in r['bane'].values()) and any(t not in r['why'] and r['bane'][t] is not True for t in r['tar_']) or any(v is None for v in r['bane'].values()))))
    else: ap.print_help()
