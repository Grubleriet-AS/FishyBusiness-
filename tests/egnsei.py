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
          // mackerel and herring from the hold too (Jonas 14.12.2026: «Makrell og sild»): mackerel counts on its quota, herring has no quota meter
          P.bait = {}; P.lines.bank.baited = 0; P.lines.bank.bt = {}; const qm0 = quotaState().makrell || 0;
          S.hold = [{sp:'makrell', cls:SPECIES.makrell.ref, kg:40, n:80, bled:true, iced:true, hr:0, fresh:90, gut:false, hook:true}, {sp:'sild', cls:SPECIES.sild.ref, kg:30, n:120, bled:true, iced:true, hr:0, fresh:90, gut:false, hook:true}];
          PHONE.dact('redskap', 'egnui', {lk:'bank', m:'egn'}); DOCK.redraw(); R.more = [...document.querySelectorAll('#drawerBody [data-pa=grown]')].map(e => e.dataset.k).sort();
          const bm = Q('[data-pa=grown][data-k=makrell]'); if (bm) bm.click(); R.mak2 = [Math.round(baitOf(P).makrell || 0), Math.round((quotaState().makrell || 0) - qm0)];
          R.sild = baitFromHold('sild', 20); R.sildBait = Math.round(baitOf(P).sild || 0);
          // (Jonas 14.12.2026: «Sperr agn fra sei og makrell over kvoten») the mackerel quota full: no mackerel to bait, and the page says why; with
          // a closed-group saithe quota a kilo from full: at most that kilo
          P.bait = {}; const qq = quotaState(), mk0 = qq.makrell, sei0 = qq.sei; qq.makrell = makLimit(access());
          S.hold = [{sp:'makrell', cls:SPECIES.makrell.ref, kg:40, n:80, bled:true, iced:true, hr:0, fresh:90, gut:false, hook:true}];
          PHONE.dact('redskap', 'egnui', {lk:'bank', m:'egn'}); DOCK.redraw(); R.makFull = [!!Q('[data-pa=grown][data-k=makrell]'), /makrellkvoten/i.test((document.getElementById('drawerBody') || {}).textContent || ''), baitFromHold('makrell', 10)];
          qq.makrell = mk0; const O = LIC_OFFERS.find(o => o.id === 'h10'), lic0 = S.lic; S.lic = {id:O.id, hl:O.hl, cod:O.cod, hyse:O.hyse, sei:O.sei, kpk:O.kpk};
          const LS = licQ(S.lic, S.t / 60).sei; R.seiCap = LS && LS[0]; if (LS && isFinite(LS[0])) qq.sei = LS[0] - 1;
          S.hold = [{sp:'sei', cls:SPECIES.sei.ref, kg:40, n:10, bled:true, iced:true, hr:0, fresh:90, gut:true, hook:true}]; R.seiGot = Math.round(baitFromHold('sei', 30) * 10) / 10;
          qq.sei = sei0; S.lic = lic0;
          // (steg 298) saithe from south of 62° N is on no quota: the page has no line of it counting, as it has for saithe from the north, and the
          // quota is not touched
          const byc0 = S.boat.byc, note = () => { PHONE.dact('redskap', 'egnui', {lk:'bank', m:'egn'}); DOCK.redraw(); return [!!Q('[data-pa=grown][data-k=sei]'), /sei fra lasten teller/i.test((document.getElementById('drawerBody') || {}).textContent || '')]; };
          P.bait = {}; S.hold = [{sp:'sei', cls:SPECIES.sei.ref, kg:78, n:20, bled:true, iced:true, hr:0, fresh:90, gut:true, hook:true}]; delete S.boat.byc; R.nord = note();
          S.boat.byc = {nsjo:{kg:78, cod:0, hyse:0, sei:78}}; R.sor = note(); const s1 = qq.sei || 0; R.sor.push(Math.round(baitFromHold('sei', 20)), Math.round((qq.sei || 0) - s1)); if (byc0) S.boat.byc = byc0; else delete S.boat.byc;
          DOCK.close(); PHONE.show(false); return R; })())"""))
        check(r['btn'] and 'sei' in r['btn'].lower(), 'til sjøs har egnesiden en knapp for sei fra lasten', r)
        check(r['bait'] > 0 and r['bait'] + r['hold'] == 78 and r['quota'] == r['bait'], 'seien går fra lasten til agnet og teller på kvoten som eget bruk', r)
        check(r['go'] and r['go'][0] == 'sei' and not r['go'][1], 'egningen med sei er valgt og kan startes', r['go'])
        check(r['few'] is False and r['mak'][0] is False, 'ingen knapp med for lite sei til én stamp, eller når makrellen om bord rekker', [r['few'], r['mak']])
        check(r['more'] == ['makrell', 'sild'] and r['mak2'][0] > 0 and r['mak2'][1] == r['mak2'][0], 'makrell og sild fra lasten kan også bli agn; makrellen teller på makrellkvoten', [r['more'], r['mak2']])
        check(r['sild'] == 20 and r['sildBait'] == 20, 'sild fra lasten blir agn (ingen kvotemåler for sild)', [r['sild'], r['sildBait']])
        check(r['makFull'] == [False, True, 0], 'makrellkvoten full: ingen knapp for makrell, siden sier hvorfor, og ingenting blir agn', r['makFull'])
        check(r['seiCap'] and r['seiGot'] == 1, 'seikvoten i lukket gruppe ett kilo fra full: bare det kiloet kan bli agn', [r['seiCap'], r['seiGot']])
        check(r['nord'] == [True, True] and r['sor'] == [True, False, 20, 0], 'sei fra nord sier at den teller på kvoten; sei tatt sør for 62° N sier det ikke, og teller ikke', [r['nord'], r['sor']])
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
