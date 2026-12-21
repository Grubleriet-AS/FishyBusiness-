"""The mackerel word (tilbakemelding #1636): «Makrell på kroken: makrellkvoten gjelder bare …» stood at the foot of the chart again and
again while a sjark jigged without the mackerel quota (the owner not aboard: the plan fishing alone), also with the plain jig, which
takes a mackerel now and then. It was said once a spell on the place (S.fsess), and a spell starts afresh each time the boat has
drifted 300 m. Now it is said when the first mackerel of the trip comes aboard, and not again until the hold has none. Here the boat
jigs at the best mackerel ground in August with a new spell every 20 minutes."""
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
        r = json.loads(await J("""(() => { const b = S.boat, t0 = toast, rl0 = relLive, ts = []; toast = (m, ms) => { ts.push(m); }; relLive = () => false;
          S.tut = 0; S.hold = []; delete b.byc; S.fsess = null; S.plan = null; S.target = 'makrell'; S.tripOwner = false;
          S.t = Math.round((Date.UTC(2027, 7, 12, 8) - EPOCH) / 6e4); const H0 = S.t / 60, g = GROUNDS.reduce((a, x) => density('makrell', x.p, H0) > density('makrell', a.p, H0) ? x : a, GROUNDS[0]);
          b.type = 'sjark'; applyVessel(); b.port = null; b.pos = {...g.p}; b.v = 0; b.gear = true; S.equip.jukse = 3; S.crew = [0, 1].map(() => Object.assign(genCrew(), {off:false, bi:false}));
          const R = {lim:makLimit(access()), spells:0, seen:vSeen()};
          b.status = 'fishing'; b.deckStop = false; b.deckEnd = null; b.fishUntil = S.t + 100;
          for (let k = 0; k < 100 && b.status === 'fishing'; k++){ S.t += 1; if (k && k % 20 === 0){ if (S.fsess && S.fsess.kg > 0) R.spells++; S.fsess = null; } fish(S.t / 60, 3, 0.3); deckMinute(); }
          R.mk = Math.round(S.hold.reduce((a, x) => a + (x.sp === 'makrell' ? x.kg : 0), 0)); R.told = ts.filter(m => /Makrell på kroken|Mackerel on the hooks/.test(m)).length;
          // the hold emptied (a landing): the next trip's first mackerel is told again
          S.hold = []; S.fsess = null; b.status = 'fishing'; b.deckStop = false; b.deckEnd = null; b.fishUntil = S.t + 20;
          for (let k = 0; k < 20 && b.status === 'fishing'; k++){ S.t += 1; fish(S.t / 60, 3, 0.3); deckMinute(); }
          R.told2 = ts.filter(m => /Makrell på kroken|Mackerel on the hooks/.test(m)).length;
          toast = t0; relLive = rl0; S.tripOwner = true; S.target = null; S.hold = []; S.fsess = null; b.status = 'idle'; b.fishUntil = null; return R; })()"""))
        check(r['lim'] == 0 and r['mk'] > 0, 'a sjark jigging without the owner aboard takes mackerel (the setting for the word)', r)
        check(r['spells'] >= 2 and r['told'] == 1, 'a new spell every 20 minutes (as when she drifts 300 m), mackerel in each: the word comes once a trip', r)
        check(r.get('told2') == 2, "the hold emptied: the next trip's first mackerel is told again", r)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
