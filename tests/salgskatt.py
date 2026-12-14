"""The tax account at the landing (Discord 11.12.2026: «hvorfor fikk jeg bare 3 tusen kroner av 300kg fisk???»; another player: «sjekk
skattekontoen»). The landing note ended at «Til kassa», and the cash went up by less: the set-aside for the tax (and the regular
savings) went to their accounts unseen. Now the note says what went to the tax account and what is left on the current account, and the
deck log says it once with where to look."""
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
        r = json.loads(await pg.evaluate("""JSON.stringify((() => { S.tut = 0; const q = PORTS.filter(x => x.mottak).sort((a, c) => dist(a.p, S.boat.pos) - dist(c.p, S.boat.pos))[0]; S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; S.crew = [];
          S.bank = null; const B = bankS(); B.auto = false; B.pct = 0.3; B.spPct = 0; const sk0 = B.skatt, c0 = S.cash, n0 = S.log.length;
          S.hold = [{sp:'sei', cls:SPECIES.sei.ref, kg:300, n:60, bled:true, iced:true, hr:0, fresh:80, gut:true, hook:true}];
          sell(); const ls = S.lastSale, d = document.createElement('div'); d.innerHTML = portSlip(); const slip = d.textContent;
          return {sk:Math.round(bankS().skatt - sk0), cash:Math.round(S.cash - c0), total:ls.total, rec:ls.skatt || null, slip:slip.slice(slip.indexOf('Til kassa') >= 0 ? slip.indexOf('Til kassa') : Math.max(0, slip.length - 240)),
            log:S.log.slice(n0).map(x => x.no).filter(x => /skattekonto/i.test(x))}; })())"""))
        check(r['sk'] > 0 and abs(r['sk'] - 0.3 * (r['sk'] + r['cash'])) <= 2, 'salget setter av 30 % av det som går til kassa på skattekontoen, og resten går til brukskontoen', r)
        check(r['rec'] and r['rec'][0] == r['sk'], 'salget husker beløpet som gikk til skattekontoen', r['rec'])
        check('skattekontoen' in r['slip'] and 'brukskontoen' in r['slip'], 'sluttseddelen sier hva som ble satt av til skattekontoen og hva som står igjen på brukskontoen', r['slip'][-260:])
        check(len(r['log']) == 1 and 'Bank' in r['log'][0], 'dekksdagboka sier det én gang, og hvor man ser kontoen', r['log'])
        # more set aside than the tax: the automatic set-aside gives some back, and the note says it and reckons the current account with it
        f = json.loads(await pg.evaluate("""JSON.stringify((() => { const B = bankS(); B.auto = true; B.pct = 0; B.skatt = taxOwed() + 50000; const sk0 = B.skatt, c0 = S.cash;
          S.hold = [{sp:'sei', cls:SPECIES.sei.ref, kg:100, n:20, bled:true, iced:true, hr:0, fresh:80, gut:true, hook:true}]; sell(); const d = document.createElement('div'); d.innerHTML = portSlip(); const t = d.textContent;
          return {back:Math.round(sk0 - bankS().skatt), cash:Math.round(S.cash - c0), rec:S.lastSale.skatt, said:/Tilbake fra skattekontoen/.test(t), tail:t.slice(t.indexOf('Til kassa'))}; })())"""))
        check(f['back'] > 0 and f['rec'][0] == -f['back'] and f['said'] and ('Bygd › Bank' in r['log'][0]), 'penger tilbake fra skattekontoen står på sluttseddelen, og dagboka viser til Bygd › Bank på kaia', f)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
