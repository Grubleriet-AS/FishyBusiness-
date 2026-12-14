"""Own saithe as bait at sea (Discord 14.12.2026, Simon on «Vendela»: bank line, 18 tubs not baited, every bait 0 kg, 78 kg of saithe in
the hold: «eg har sei i lasten, tenkt man kun bruk det?»). Own saithe could become bait only at a fish plant before the landing, and the
baiting page did not say so; Jonas 14.12.2026 chose «Også til sjøs». Now the baiting page has «Bruk … kg sei fra lasten som agn» at sea
too; the saithe counts on the quota as own use, as before."""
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
        r = json.loads(await pg.evaluate("""JSON.stringify((() => { S.tut = 0; const bt = S.boat, G = GROUNDS[0]; bt.status = 'idle'; bt.port = null; bt.pos = {...G.p}; bt.v = 0; bt.rig = 'line'; S.plan = null;
          const P = S.pgear; P.lines.bank.n = 18; P.lines.bank.baited = 0; P.lines.bank.bt = {}; P.bait = {}; S.crew = [Object.assign(genCrew(), {off:false, bi:false})];
          S.hold = [{sp:'sei', cls:SPECIES.sei.ref, kg:78, n:20, bled:true, iced:true, hr:0, fresh:90, gut:true, hook:true}]; const q0 = quotaState().sei || 0;
          // (Om bord › Redskap, the card in Simon's picture: «Bankline · 18 stamper», «Egn med»)
          const Q = s => document.querySelector('#drawerBody ' + s) || document.querySelector('#phone ' + s);
          PHONE.open('redskap'); PHONE.dact('redskap', 'egnui', {lk:'bank', m:'egn'}); DOCK.redraw(); PHONE.render(); const R = {chooser:!!Q('.egc')};
          const own = Q('[data-pa=grown]'); R.btn = own ? own.textContent : null;
          if (own) own.click(); DOCK.redraw(); PHONE.render();
          R.bait = Math.round(baitOf(P).sei || 0); R.hold = Math.round(S.hold.reduce((a, x) => a + (x.sp === 'sei' ? x.kg : 0), 0)); R.quota = Math.round((quotaState().sei || 0) - q0);
          const go = Q('[data-pa=gregn][data-m=self]'); R.go = go ? [go.dataset.b, go.disabled] : null;
          // no button with too little saithe for one tub, nor when the bait chosen is aboard (the independent check 14.12.2026)
          P.lines.bank.baited = 0; P.lines.bank.bt = {}; P.bait = {}; S.hold = [{sp:'sei', cls:SPECIES.sei.ref, kg:2, n:1, bled:true, iced:true, hr:0, fresh:90, gut:true, hook:true}];
          PHONE.dact('redskap', 'egnui', {lk:'bank', m:'egn'}); DOCK.redraw(); R.few = !!Q('[data-pa=grown]');
          P.bait = {makrell:60}; S.hold[0].kg = 78; PHONE.dact('redskap', 'egnui', {lk:'bank', m:'egn'}); DOCK.redraw(); R.mak = [!!Q('[data-pa=grown]')];
          DOCK.close(); PHONE.show(false); return R; })())"""))
        check(r['btn'] and 'sei' in r['btn'].lower(), 'til sjøs har egnesiden en knapp for sei fra lasten', r)
        check(r['bait'] > 0 and r['bait'] + r['hold'] == 78 and r['quota'] == r['bait'], 'seien går fra lasten til agnet og teller på kvoten som eget bruk', r)
        check(r['go'] and r['go'][0] == 'sei' and not r['go'][1], 'egningen med sei er valgt og kan startes', r['go'])
        check(r['few'] is False and r['mak'][0] is False, 'ingen knapp med for lite sei til én stamp, eller når makrellen om bord rekker', [r['few'], r['mak']])
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
