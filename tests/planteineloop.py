# A kyst21 on Driftsplan with pots round the clock at her home plant in Finnmark (tilbakemelding #1146, 12.12.2026): she cast off from the
# plant's quay and moored there again, over and over, instead of going out to fish. The day round the clock always ended with a landing at
# the plant, also a day with nothing to set, haul or land, so she sailed from the quay to the same quay and laid the day again at once; and
# it never bought bait, so pots without bait stayed aboard for good. Here: four aboard (round the clock), 30 pots with bait for one round
# only, the plan made at Gjesvær (mF343) and played closed for three days. She must set, haul and set again, buy bait at the plant, and
# never cast off without going anywhere.
#   python3 tests/planteineloop.py [port] [hours]
import asyncio, json, sys
from playwright.async_api import async_playwright
from _env import boot
from driftsplan2test import D2
ok = lambda c: 'OK  ' if c else 'FEIL'
AT = sys.argv[1] if len(sys.argv) > 1 else 'mF343'
HOURS = int(sys.argv[2]) if len(sys.argv) > 2 else 72

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate(D2)
        await pg.evaluate("lifeDay = () => {}; lifeInjury = () => {};")
        await pg.evaluate("() => { window.mk3 = (c, rig, pick) => { const o = S.ops = plan3New(c, rig, pick); return new Promise(res => plan3Make(o, err => res(err || null))); }; }")
        r = await pg.evaluate("""(async (at) => { D2.reset(1); D2.boat('kyst21', 4, false, at); D2.gear('teine', 30, 30 * GPRICE.potBait); const P = portById(at); await mapNeed(P.p, 14);
          const C = D2.spots(1, 4, 10, P.p)[0]; if (!C) return {err:'no spot'}; await mapNeed(C, 14);
          const err = await mk3(C, 'teiner', {bait:'makrell'}), o = S.ops; if (err) return {err};
          plan2Start(o); return {home:o.home, M:o.M, rhythm:o.rhythm, places:o.places.map(q => [q.id, q.k, q.n, q.soak])}; })""", AT)
        print(json.dumps(r, ensure_ascii=False), flush=True)
        if r.get('err'): print('FEIL the plan is made', r['err']); await b.close(); return
        ev, logs = [], []
        for k in range(HOURS):
            L = await pg.evaluate("(async () => { const L = await D2.run(60, 'closed', 'k'); return {ev:L.ev, log:L.log}; })()")
            ev += L['ev']; logs += L['log']
        fin = await pg.evaluate("""(() => ({gear:(S.gearLog || []).map(e => ({n:e.n, set:D2.when(e.tSet), haul:e.tHaul ? D2.when(e.tHaul) : null})), bait:Object.values(S.pgear.bait || {}).reduce((a, v) => a + v, 0), sets:mySets().map(s => [s.fid, s.n]), wait:S.ops.run && S.ops.run.wait && S.ops.run.wait.no}))()""")
        print('\n'.join(e[0] + ' ' + e[1] for e in ev if not ('idle' in e[1] and 'port' in e[1]))[:6000])
        casts = [e for e in logs if e[1].startswith('Kastet loss')]
        bought = [e for e in logs if e[1].startswith('Kjøpte') and 'makrell' in e[1]]
        hauls = [g for g in fin['gear'] if g['haul']]
        print('casts off:', len(casts), [c[0] for c in casts][:20]); print('gear:', fin['gear']); print('bait bought:', bought[:5]); print('end:', fin)
        print(ok(r['rhythm'] == 'watch' and r['home'] == r['M'] == AT), 'the plan goes round the clock with the home at the plant (else this test tries nothing)', [r['rhythm'], r['home'], r['M']])
        print(ok(len(casts) <= 8), 'she casts off a few times in three days, not over and over from the plant to its own quay', len(casts))
        print(ok(len(hauls) >= 2 and len(fin['gear']) >= 4), 'the pots are set, hauled after their soak and set again', [len(fin['gear']), len(hauls)])
        print(ok(len(bought) >= 1), 'the bait is bought at the plant round the clock', bought[:2])
        print(ok(not errs), 'no page errors', errs[:3])
        await b.close()
asyncio.run(main())
