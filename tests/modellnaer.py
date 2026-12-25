"""The 3D view waits for the near models only (O0 of docs/planer/oppstart.md, ui/11-boot.js bootDataLate, nearTypes, glbWaits, glbWant).
The boat models of types the player does not own are held back in the browser (a route that answers them only when the test lets go),
so: the 3D view comes while they are out, with the skiff's and those of the boats round the start in; nothing is built without them
(no NPCMOD entry, vessel3d.js), and a boat of such a type within 1.5 km is the far box; the 3D view asked for again after the near queue
is done waits for the types round her only; the showroom of a type on its way waits with «Henter båten …» over the game and opens when
it is in; a boat bought in that type: no frame drawn and the same cover till her model is in; and when they are let go, the cover goes.
python3 tests/modellnaer.py (3D, the minimal scene). Prints OK or FEIL."""
from _env import GAME3D_MIN, boot
import asyncio, json, re
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:600])
    if not c: bad.append(msg)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 900, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        held, let_go = [], asyncio.Event()
        # the boat types' models asked for after the near ones (bootDataLate asks for them after MODELS.near, before MODELS.done) are held
        # until the test lets go; the rest are answered at once (on a build without O0 there is no MODELS.near: nothing is held)
        async def hold(route):
            m = re.search(r'/data/glb-([a-z0-9]+)-[0-9a-f]+\.bin', route.request.url)
            late = m and await pg.evaluate("t => typeof MODELS !== 'undefined' && !!MODELS.near && !MODELS.done && !!VESSELS[t]", m.group(1))
            if not late or let_go.is_set(): return await route.continue_()
            held.append((m.group(1), route))
        await pg.route('**/data/glb-*.bin', hold)
        await boot(pg, GAME3D_MIN)
        await pg.evaluate("G3.show(true)")
        await pg.wait_for_function("G3.isActive()", timeout=180000); await pg.wait_for_timeout(3000)
        st = await pg.evaluate("""(() => ({near: !!MODELS.near, done: MODELS.done,
          waits: typeof glbWaits === 'function' ? Object.keys(VESSELS).filter(t => glbWaits(t)) : [], built: Object.keys(NPCMOD).map(k => k.split('|')[0]),
          npc: G3._debug.npcK || [], vt: G3._debug.vt, nearT: typeof nearTypes === 'function' ? nearTypes() : []}))()""")
        print('held', sorted({t for t, _ in held}), 'waits', st['waits'], 'npc', st['npc'][:12])
        check(st['near'] and not st['done'] and len(st['waits']) >= 5, 'the 3D view is up with the far boats\' models still out', {k: st[k] for k in ('near', 'done', 'waits')})
        # (the types as the 3D view draws them, npcK, within nearTypes' 4 km: nearTypes itself goes by size alone and names a type for a coast
        # boat the 3D view draws by her gear, as the 20 m «ship-snurrevad» in the start's harbour, 24.12.2026)
        drawn = {x[0] for x in st['npc'] if x[2] is not None and x[2] < 4000}
        check(st['near'] and 'skiff' not in st['waits'] and drawn and not drawn & set(st['waits']), 'the skiff and the types round the start are in before the 3D view', [sorted(drawn), st['nearT'], st['waits']])
        check(not set(st['built']) & set(st['waits']), 'nothing built without its model (NPCMOD) for a type on its way', sorted(set(st['built']) & set(st['waits'])))
        # a boat of a type on its way comes within 1.5 km (none is at the start: their types come first): the own boat put 400 m from the
        # nearest one, as the 3D view's fleet takes its type (nearTypes)
        # (nearest one of each type first, till the 3D view draws one as her type: a boat drawn by her gear is not of a type on its way)
        cand = await pg.evaluate("""(() => { const p = S.boat.pos, w = new Set(Object.keys(VESSELS).filter(t => glbWaits(t))), best = {};
          for (const n of npcStates(S.t / 60)){ const t = (n.player || n.hav) && n.vtype ? n.vtype : n.L ? npcKit(n.L, n.B) : null;
            if (n.p && w.has(t)) (best[t] = best[t] || []).push({p:{x:n.p.x, y:n.p.y}, t, d:dist(n.p, p)}); }
          return Object.values(best).flatMap(a => a.sort((u, v) => u.d - v.d).slice(0, 2)).sort((u, v) => u.d - v.d); })()""")
        q, nk = None, []
        for q in cand[:5]:
            await pg.evaluate("""q => { const b = S.boat; b.status = 'idle'; b.port = null; b.pos = {x:q.p.x + 0.4, y:q.p.y}; S.plan = null; S.draft = []; b.v = 0; mapNeed(b.pos, MAPD.simR); }""", q)
            await pg.wait_for_timeout(6000)
            nk = await pg.evaluate("G3._debug.npcK")
            if any(x[0] == q['t'] and x[2] is not None and x[2] < 1500 for x in nk): break
        check(q and any(x[0] in st['waits'] and x[2] is not None and x[2] < 1500 for x in nk) and not [x for x in nk if x[0] in st['waits'] and x[1]],
              'a boat of a type on its way within 1.5 km is the far box (and there is one)', [q, nk[:12]])
        # the 3D view asked for again here, after the near queue is done, with a type round her on its way: it waits for that type
        # only, and is ready when it comes (before: it waited on the near queue's promise, long since resolved, for ever)
        mr = await pg.evaluate("t => { window.MRDONE = false; const want = nearTypes().includes(t); modelsReady().then(() => { window.MRDONE = true; }); return want; }", q['t'] if q else '')
        # the showroom of a type on its way: not before it is in
        if len(st['waits']) < 2:
            print('FEIL %d (too few models on their way to go on)' % len(bad)); await br.close(); return
        t = st['waits'][0]
        cover = "(() => { const l = document.getElementById('loader'); return {up: !!l && !l.classList.contains('gone'), s: l ? l.querySelector('.ld-s').textContent : ''}; })()"
        await pg.evaluate("t => G3.showroom(t)", t); await pg.wait_for_timeout(1500)
        s1 = await pg.evaluate("G3.showing"); c1 = await pg.evaluate(cover)
        check(s1 is None and c1['up'] and 'Henter båten' in c1['s'], 'the showroom of a type on its way waits for her model, with «Henter båten …» over the game', [s1, c1])
        # a boat bought in a type on its way: no frame is drawn (nothing of hers built from the stand-in) and «Henter båten …» covers it
        t2 = st['waits'][1]
        await pg.evaluate("t => { S.boat.type = t; applyVessel(); }", t2); await pg.wait_for_timeout(800)
        n0 = await pg.evaluate("G3.hangInfo().n"); await pg.wait_for_timeout(1500)
        n1 = await pg.evaluate("G3.hangInfo().n"); c2 = await pg.evaluate(cover)
        check(n1 == n0 and c2['up'] and 'Henter båten' in c2['s'], 'a new boat of a type on its way: no frame drawn, «Henter båten …» over the game', [n0, n1, c2])
        # let go: everything held comes in
        let_go.set()
        for _, r in held: await r.continue_()
        await pg.wait_for_function("MODELS.done", timeout=180000); await pg.wait_for_timeout(4000)
        mrd = await pg.evaluate("window.MRDONE")
        check(mr and mrd, 'the 3D view asked for after the near ones: ready when the types round her come', [mr, mrd])
        n2 = await pg.evaluate("G3.hangInfo().n"); c3 = await pg.evaluate(cover); await pg.wait_for_timeout(1000); n3 = await pg.evaluate("G3.hangInfo().n")
        check(not c3['up'] and n3 > n2, 'the cover goes and the 3D view draws again when the models are in', [c3, n2, n3])
        en = await pg.evaluate("({showing: G3.showing, vt: G3._debug.vt, has: [glbHas(arguments[0]), glbHas(arguments[1])], npc: G3._debug.npcK})".replace('arguments[0]', json.dumps(t)).replace('arguments[1]', json.dumps(t2)))
        check(en['showing'] == t and en['has'][0], 'the showroom opens when her model is in, with it', en['showing'])
        check(en['vt'] == t2 and en['has'][1], 'the new boat is drawn as her own type, with her model', en['vt'])
        near = [x for x in en['npc'] if x[2] is not None and x[2] < 1500]   # (within 1.5 km: drawn as models, not the far box)
        hq = await pg.evaluate("t => glbHas(t)", q['t'])
        check(hq and all(x[1] for x in near), 'the fleet within 1.5 km has its models when they are in', [q['t'], hq, en['npc'][:12]])
        check(errs == [], 'sidefeil []', errs)
        await br.close()
    print('FEIL %d' % len(bad) if bad else 'OK alt')

asyncio.run(main())
