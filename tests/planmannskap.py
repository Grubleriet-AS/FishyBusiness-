"""The plan's crew check when you are ashore and fewer than two of the crew are aboard (tilbakemelding #1500, 18.12.2026): a sjark with
room for three, you ashore and one hand (or none) aboard. Before the fix the check (core/06g-plan2.js plan2Check) and the engine's stop
(core/06h-plan2-engine.js plan2CrewWhy) said only «both a skipper and a mate must be appointed», which cannot be done with one hand or
none: the player did not know whether the skipper, the mate or the place was missing. Now they say that two must be aboard, how many there
are, and that you can go aboard yourself; with two aboard and no roles the old words stand. Without 3D (LITE), on Senja, with
driftsplan2test's harness."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright
from driftsplan2test import D2
ok = lambda c: 'OK  ' if c else 'FEIL'

JS = r"""(async () => { const R = {};
  for (const n of [0, 1, 2]){ D2.reset(30 + n); const home = D2.boat('sjark', n, false); await mapNeed(portById(home).p, 14);
    for (const c of S.crew){ delete c.sk; delete c.mate; }
    const J = D2.spots(1, 2.5, 4), H = Math.floor(driftHod(S.t / 60));
    const o = S.ops = plan2New({home, rig:'juksa', jig:true, places:[D2.juks('j1', J[0])], dep:H, land:{mode:'near', port:null, when:'trip'}});
    const C = plan2Check(o), w = plan2CrewWhy(o, true);
    R[n] = {check:C.errors.map(String), go:C.go, why:w && w.no, k:w && w.k, fix:w && w.fix}; }
  return R; })()"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate(D2)
        r = await pg.evaluate(JS)
        print(json.dumps(r, ensure_ascii=False)[:1500])
        crewE = lambda x: [e for e in x['check'] if 'om bord' in e and ('skipper' in e or 'mannskap' in e)]
        for n, word in (('0', 'ingen'), ('1', 'bare én')):
            x = r[n]; e = crewE(x)
            print(ok(len(e) == 1 and 'utnevnt' not in e[0] and 'to i mannskapet' in e[0] and word in e[0] and 'gå om bord selv' in e[0] and x['go'][x['check'].index(e[0])] == 'mannskap'),
                  'check, ' + n + ' aboard and you ashore: two must be aboard, how many there are, and you can go aboard; not «appoint» what cannot be appointed', e)
            print(ok(x['k'] == 'roles' and x['fix'] == 'mannskap' and x['why'] and 'utnevnt' not in x['why'] and 'to i mannskapet' in x['why'] and word in x['why']),
                  'engine, ' + n + ' aboard: the stop says the same', [x['k'], x['why']])
        x = r['2']; e = crewE(x)
        print(ok(len(e) == 1 and 'både en skipper og en styrmann være utnevnt' in e[0] and x['k'] == 'roles' and 'utnevnt' in (x['why'] or '')), 'two aboard without roles: appoint a skipper and a mate, as before', [e, x['why']])
        print(ok(not errs), 'sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
