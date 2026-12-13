"""The round weight on the landing note (tilbakemelding #1215): the hold counts the catch in round weight, and the note and the deck log
weigh the gutted fish without head and guts (product weight, round weight / uh). A sjark with 6.5 t round in the hold got a note of 4.7 t
with nothing saying why, so it looked as if fish had gone missing. Now the note and the deck log say the round weight too, as in the hold,
when it is not the same as the weight on the lines."""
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
        land = """(hold) => { S.tut = 0; S.lang = 'no'; const q = PORTS.filter(x => x.mottak).sort((a, c) => dist(a.p, S.boat.pos) - dist(c.p, S.boat.pos))[0]; S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; S.crew = [];
          S.hold = hold; const inHold = Math.round(holdTotal()); sell(); const d = document.createElement('div'); d.innerHTML = portSlip();
          const rows = [...d.querySelectorAll('tr')].map(tr => tr.textContent), bk = document.createElement('div'); bk.innerHTML = bookSales().slice(-1)[0];
          return {inHold, fmtHold:fmt(inHold, 0), rows:rows.filter(t => /Rund vekt|^Totalt|^Sum/i.test(t)), book:[...bk.querySelectorAll('.bk-row')].map(x => x.textContent).filter(t => /Sum fangst/.test(t))}; }"""
        # 4000 kg cod and 2500 kg haddock gutted aboard: 6500 kg round in the hold, about 4452 kg without head and guts on the lines
        r = json.loads(await pg.evaluate("JSON.stringify((" + land + ")([{sp:'torsk', cls:SPECIES.torsk.ref, kg:4000, n:800, bled:true, iced:true, hr:0, fresh:80, gut:true, hook:true}, {sp:'hyse', cls:SPECIES.hyse.ref, kg:2500, n:900, bled:true, iced:true, hr:0, fresh:80, gut:true, hook:true}]))"))
        rv = [t for t in r['rows'] if 'Rund vekt' in t]
        check(r['inHold'] == 6500 and len(rv) == 1 and r['fmtHold'] in rv[0], 'sluttseddelen sier rund vekt, den samme som i lasterommet, når fisken er sløyd', r)
        check(len(r['book']) == 1 and r['fmtHold'] in r['book'][0] and 'rund' in r['book'][0], 'dekksdagboka sier rund vekt ved summen', r['book'])
        # all of it round (the boat lands round): the lines are the round weight already, and no extra row
        o = json.loads(await pg.evaluate("JSON.stringify((" + land + ")([{sp:'torsk', cls:SPECIES.torsk.ref, kg:800, n:160, bled:true, iced:true, hr:0, fresh:80, gut:false, rund:true, hook:true}]))"))
        check(not [t for t in o['rows'] if 'Rund vekt' in t] and o['book'] and 'rund' not in o['book'][0], 'rund fisk: ingen ekstra rad, vekta på linjene er alt rund vekt', o)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
