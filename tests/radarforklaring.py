"""The radar explained (Discord 10.12.2026: «Hva er egentlig greia med den store radaren? Gjør ho bare alt oransj nesten … Kommer den noe
godt med for fiske? med juksa»): under Innstillinger the radar picture's colours in a line, the item cards and the handbook say what it
shows, and the seabirds over fish have a colour of their own, not the land's orange and not the sounder's green."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:400]), flush=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 800, 'height': 1280})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate("""(() => { S.tut = 0; const b = S.boat; b.type = 'sjark'; applyVessel(); S.equip.radar = true; S.settings.radar = true; openPlotter(); plotSetOpen(true); })()""")
        await pg.wait_for_timeout(500)
        r = json.loads(await pg.evaluate("""JSON.stringify((() => { const leg = document.querySelector('#plotSet .rdleg'), C = RADV.COL, hex = c => parseInt(c.slice(1, 3), 16) + ',' + parseInt(c.slice(3, 5), 16) + ',' + parseInt(c.slice(5, 7), 16);
          const hb = null; return {leg:leg ? leg.textContent : '', sw:leg ? leg.querySelectorAll('.rdk').length : 0, bird:C.bird, land:C.land,
            card:ICFX.radar()[0] + ' | ' + ICFX.radarA()[0]}; })())"""))
        # (OV6, steg 245: the old entry «Elektronikk» is the handbook page src/handbok/elektronikk.json, fetched when the handbook opens)
        await pg.evaluate("OPPSLAG.hent()"); await pg.wait_for_function("OPPSLAG.klar()", timeout=20000)
        r['hb'] = await pg.evaluate("(() => { const s = OPPSLAG.side('elektronikk'); return s ? s.blokker.map(b => Array.isArray(b) ? b[0] : '').join(' ') : ''; })()")
        check(r['sw'] >= 5 and 'land' in r['leg'] and 'sjøfugl' in r['leg'] and 'sammenstøt' in r['leg'], 'under Innstillinger står radarbildets farger: land, båter, fare for sammenstøt, sjøfugl, bøyer', r['leg'])
        rgb = [int(r['bird'][i:i + 2], 16) for i in (1, 3, 5)]
        check(r['bird'] != r['land'] and r['bird'].lower() != '#ffb300' and not (rgb[1] > rgb[0] and rgb[1] > rgb[2]), 'sjøfuglen har sin egen farge, ikke landets oransje, det gamle ravgule eller ekkoloddets grønne', r['bird'])
        check('sjøfugl' in r['card'] and 'nm' in r['card'], 'varekortene sier rekkevidden og at radaren ser sjøfugl over fisk', r['card'])
        check('sjøfugl' in r['hb'] and 'juksa' in r['hb'], 'håndboka sier hva radarbildet viser og hva fuglen betyr for juksa', r['hb'][-300:])
        # (steg 184) the precipitation: its colour in the line, the cards and the handbook say it
        check(r['sw'] >= 6 and 'byger' in r['leg'], 'linja under Innstillinger har fargen for byger, regn og snø', r['leg'])
        check('byger' in r['card'] and 'Byger' in r['hb'], 'varekortene og håndboka sier at radaren viser bygene', [r['card'], r['hb'][-400:]])
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
