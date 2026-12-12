"""The bycatch word (Discord 12.12.2026): in the North Sea after its 3 tonnes, or in the Skagerrak, the word «Det er 15 % torsk i
fangsten her …» came to the phone four times in one evening, each 30–40 minutes. It was said once a spell on the place (S.fsess), and
a spell starts afresh each time the boat has drifted 300 m. Now it is said once a trip, and again only once the share has been under
the limit and goes over it anew. Here the place is made a Skagerrak place (bycHere), and the boat jigs cod with a new spell every
25 minutes."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:400]), flush=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        J = lambda js: pg.evaluate('JSON.stringify(' + js + ')')
        r = json.loads(await J("""(() => { const b = S.boat, by0 = bycHere, rl0 = relLive; bycHere = () => 'skag'; relLive = () => false;   // (the cod is kept: here it would go back alive)
          S.tut = 0; S.hold = []; delete b.byc; S.fsess = null; S.plan = null;
          S.t = Math.round((Date.UTC(2027, 2, 10, 8) - EPOCH) / 6e4); const H0 = S.t / 60, g = GROUNDS.reduce((a, x) => density('torsk', x.p, H0) > density('torsk', a.p, H0) ? x : a, GROUNDS[0]);   // (the skrei in March, the best cod ground)
          b.type = 'sjark'; applyVessel(); b.port = null; b.pos = {...g.p}; /* (a sjark: room in the hold for the second part) */ b.v = 0; b.gear = true; S.equip.jukse = 3; S.crew = [0, 1].map(() => Object.assign(genCrew(), {off:false, bi:false})); const n0 = S.msgs.length, R = {spells:0};
          b.status = 'fishing'; b.deckStop = false; b.deckEnd = null; b.fishUntil = S.t + 100;
          for (let k = 0; k < 100 && b.status === 'fishing'; k++){ S.t += 1; if (k && k % 25 === 0){ if (S.fsess && S.fsess.zk >= 20) R.spells++; S.fsess = null; } fish(S.t / 60, 3, 0.3); deckMinute(); }
          const c = b.byc && b.byc.skag; R.cod = c ? Math.round(c.cod) : 0; R.kg = c ? Math.round(c.kg) : 0;
          R.told = S.msgs.slice(n0).filter(m => m.from === 'Regler' && /bifangst/.test(m.no)).length;
          // the share under four fifths of the limit on a place, then over it anew, on the same trip: the word once more
          const cz = b.byc && b.byc.skag; b.status = 'fishing'; b.deckStop = false; b.fishUntil = S.t + 30; R.room = capHold() - holdLoad();
          const min = () => { S.t += 1; fish(S.t / 60, 3, 0.3); deckMinute(); };
          for (let k = 0; k < 5 && (!S.fsess || S.fsess.zk < 20); k++) min();
          for (let k = 0; k < 15 && cz && cz.zTold; k++){ if (S.fsess) S.fsess.zc = 0; min(); } R.rearm = cz ? !cz.zTold : null;   // (a minute with no catch asks nothing)
          for (let k = 0; k < 15 && cz && !cz.zTold; k++){ if (S.fsess) S.fsess.zc = S.fsess.zk; min(); }
          R.told2 = S.msgs.slice(n0).filter(m => m.from === 'Regler' && /bifangst/.test(m.no)).length;
          bycHere = by0; relLive = rl0; b.status = 'port'; b.fishUntil = null; return R; })()"""))
        check(r['cod'] > 0 and r['cod'] / max(1, r['kg']) > 0.05, 'the boat took cod over the 5 % share (the setting for the word)', r)
        check(r['spells'] >= 2 and r['told'] == 1, 'a new spell on the place every 25 minutes (as when she drifts 300 m), each over the share: the bycatch word comes once', r)
        check(r.get('rearm') and r.get('told2') == 2, 'the share under the limit on the same trip and over it anew: the word comes once more', r)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
