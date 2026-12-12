"""The fleet's catch (Discord 12.12.2026): with two boats fishing at once, the crew on the boat seen in 3D drew up the fish of every boat
in the company (one shared queue, window.CATCHQ), so a man in the aluminium skiff drew as much as the sjark with five jigging machines;
and the catch cards at the right showed the other boat's fish with no name. Here a second boat jigs on the fleet loop while the player
follows the first: her fish must not go into the 3D queue, and her cards carry her name. The followed boat's own fish still go in."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:400]), flush=True)


JIG = """(() => { S.boat.status = 'fishing'; S.boat.pos = {...GROUNDS[0].p}; S.boat.fishUntil = S.t + 60; S.boat.gear = true; S.equip.jukse = 0; S.hold = [];
  for (let i = 0; i < 60 && S.boat.status === 'fishing'; i++){ S.t++; fish(S.t / 60, 4, 0.4); }
  const kg = S.hold.reduce((a, x) => a + x.kg, 0); S.boat.status = 'port'; S.boat.fishUntil = null; return kg; })"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        J = lambda js: pg.evaluate('JSON.stringify(' + js + ')')
        r = json.loads(await J("""(() => { S.tut = 0; const O = LIC_OFFERS.find(o => o.id === 'h10'), lic = () => ({id:O.id, hl:O.hl, cod:O.cod, hyse:O.hyse, sei:O.sei, kpk:O.kpk}), v2 = newVesselObj('sjark', S.boat.port, lic()); S.lic = lic(); /* (both closed: a company with a closed boat has none in the open group) */ window.CATCHQ = []; window.__v2 = v2;
          const R = {name:v2.boatName}; R.kg1 = (""" + JIG + """)(); R.q1 = window.CATCHQ.length;
          window.CATCHQ = []; R.kg2 = onVessel(v2, () => { const A = genCrew(); Object.assign(A, {off:false, bi:false}); S.crew = [A]; return (""" + JIG + """)(); }); R.q2 = window.CATCHQ.length; return R; })()"""))
        check(r['kg2'] > 0 and r['q2'] == 0, 'fisken den andre båten tar, går ikke til mannskapet på båten som vises i 3D', r)
        check(r['kg1'] > 0 and r['q1'] > 0, 'fisken båten du følger tar, går fortsatt til 3D-mannskapet', r)
        await pg.wait_for_timeout(200)
        c = json.loads(await J("""(() => { const n = window.__v2.boatName; CFEED.add('torsk', 2.5); onVessel(window.__v2, () => addCatch('sei', 3.2, 2, true, {how:'juksa'}));
          return n; })()"""))
        await pg.wait_for_timeout(600)
        cards = json.loads(await J("CFEED.cards.map(x => ({sp:x.sp, who:x.who || null}))"))
        check(any(x['sp'] == 'sei' and x['who'] == c for x in cards) and any(x['sp'] == 'torsk' and not x['who'] for x in cards),
              'fangstkortet fra den andre båten har navnet hennes, ditt eget har ikke navn', {'cards': cards, 'name': c})
        # the second boat on the chart (Discord 10.12.2026: «er det meningen at man ikke ser den andre båten på kartet?»): a mark with her name
        m = json.loads(await J("(() => { openPlotter(); renderDyn(); const t = [...document.querySelectorAll('#map .lbl-ais.own2')].map(e => e.textContent); return {lbl:t, marks:document.querySelectorAll('#map .boat.own2').length, own:document.querySelectorAll('#map .boat:not(.own2)').length}; })()"))
        check(m['marks'] == 1 and m['lbl'] == [c] and m['own'] >= 0, 'den andre båten står i kartplotteren med navnet sitt', {'kart': m, 'navn': c})
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
