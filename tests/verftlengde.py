"""The small yard's 21 m on every way to it (steg 326; Codex' control of #1131, 30.12.2026: a trawler was delivered to Avaldsnes småbåtverft, paid
for, and moved on at the next start). In the game: Rederi offers the delivery to the nearest yard that takes her and says why, a boat of 21 m or less
goes to the small yard as before; the broker's form lays her at a yard that takes her; off the small yard «Fortøy» stands greyed with why for the
trawler and is there for the coaster; and a save from before, with her lying there and a delivery on its way, is put right at the start.
Pictures in both formats (verftlengde_*.png). The rules themselves: tests/unit/verft.test.mjs. Prints OK or FEIL."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


SET = """(async () => { const sm = PORTS.find(p => p.name === 'Avaldsnes småbåtverft'), big = portById(yardFor('bunntral', sm.id)), far = PORTS.find(p => p.stor && p.id !== big.id && !placeWhy(p, 'bunntral') && dist(p.p, sm.p) > 60);
  await mapNeed(sm.p, 3); S.tut = 0; S.cash = 2e7; S.home = S.home || HOME0; const b = S.boat; b.status = 'port'; b.port = sm.id; b.berth = 'main'; b.pos = {...sm.p}; S.plan = null;
  const T = newVesselObj('bunntral', far.id), K = newVesselObj('kyst21', far.id); for (const v of [T, K]) vget(v, 'boat').status = 'port'; window.V = {T:T.id, K:K.id, sm:sm.id, big:big.id, far:far.id}; return {sm:sm.name, big:big.name, far:far.name}; })()"""
KNAPPER = """(id => { const q = [...document.querySelectorAll('#phone [data-pa=mgdel][data-id=' + id + ']')]; return {to:q.map(b => b.dataset.to), tx:q.map(b => b.textContent), note:q[0] ? [...q[0].parentElement.querySelectorAll('.ph-note')].map(e => e.textContent).join(' ') : ''}; })"""
KAI = """(async ty => { PHONE.show(false); const b = S.boat, sm = portById(V.sm); b.type = ty; applyVessel(); b.status = 'idle'; b.port = null; b.pos = {x:sm.p.x, y:sm.p.y}; S.plan = null; refreshAll(); await new Promise(r => setTimeout(r, 900));
  const e = document.querySelector('#dock [data-dk=fortoy], .dk-b[data-dk=fortoy], .dk-b[data-id=fortoy]') || [...document.querySelectorAll('.dk-b')].find(x => /Fortøy/.test(x.textContent)); return e ? {off:e.classList.contains('off'), tx:e.textContent.trim() + ' · ' + (e.dataset.why || '')} : null; })"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg); n = await pg.evaluate(SET); print(json.dumps(n, ensure_ascii=False)); V = await pg.evaluate('window.V')
        await pg.evaluate("PHONE.show(true); PHONE.open('rederi')"); await pg.wait_for_timeout(500)
        t, k = await pg.evaluate(KNAPPER + "(V.T)"), await pg.evaluate(KNAPPER + "(V.K)")
        check(V['big'] in t['to'] and V['sm'] not in t['to'] and any(n['big'] in x for x in t['tx']), 'Rederi leverer tråleren til verftet som tar henne, ikke til småbåtverftet du ligger ved', t)
        check('21 m' in t['note'] and n['big'] in t['note'], 'og sier hvorfor over knappen', t['note'])
        check(V['sm'] in k['to'] and not k['note'], 'båten på 21 m leveres til småbåtverftet som før', k)
        for w, h, nm in ((1280, 800, 'liggende'), (800, 1280, 'staaende')):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.evaluate("PHONE.open('rederi')"); await pg.wait_for_timeout(300)
            await pg.evaluate("(() => { const q = document.querySelector('#phone [data-pa=mgdel][data-id=' + V.T + ']'); q.closest('details').open = true; q.scrollIntoView({block:'center'}); })()"); await pg.wait_for_timeout(300)
            f = await pg.evaluate("(() => { const d = document.getElementById('phone').getBoundingClientRect(), a = [...document.querySelectorAll('#phone details[open] .mg-own *')].map(e => e.getBoundingClientRect()); return {seen:a.filter(q => q.width).length, out:a.filter(q => q.width && (q.right > d.right + 1 || q.left < d.left - 1)).length}; })()")
            check(f['seen'] >= 3 and f['out'] == 0, 'og alt får plass bak «⋯», ' + nm, f); await pg.screenshot(path='verftlengde_%s.png' % nm)
        await pg.set_viewport_size({'width': 1280, 'height': 800})
        d = await pg.evaluate("""(() => { const c0 = S.cash; document.querySelector('#phone [data-pa=mgdel][data-id=' + V.T + '][data-to=' + V.big + ']').click(); const D = mktState().del[0], paid = c0 - S.cash; const H = D.H1; mktHour(H); return {to:D.to, paid, port:vget(vesselById(V.T), 'boat').port}; })()""")
        check(d['to'] == V['big'] and d['paid'] > 0 and d['port'] == V['big'], 'hun er levert der hun kan bli', d)
        y = await pg.evaluate("(() => { const sm = portById(V.sm); return [mbYardNear(sm.p, 'bunntral').id, mbYardNear(sm.p, 'kyst21').id]; })()")
        check(y == [V['big'], V['sm']], 'Kystmegleren legger hver av dem ved et verft som tar henne', y)
        a = []
        for ty in ('bunntral', 'kyst21'):
            a.append(await pg.evaluate(KAI + "('%s')" % ty))
            if ty == 'bunntral': await pg.screenshot(path='verftlengde_kai.png')
        check(a[0] and a[0]['off'] and '21 m' in a[0]['tx'], 'ved småbåtverftet står «Fortøy» grå med grunnen for tråleren', a[0]); check(a[1] and not a[1]['off'], 'og er der for båten på 21 m', a[1])
        # a save from before the rule: the trawler lies there, another is on her way there
        s = await pg.evaluate("""(() => { const q = portById(V.sm), T = vget(vesselById(V.T), 'boat'), b = S.boat; b.type = 'skiff'; applyVessel(); b.status = 'port'; b.port = V.sm; b.pos = {...q.p}; T.port = V.sm; T.status = 'port'; T.pos = {...q.p};
          mktState().del = [{vid:V.T, from:V.sm, to:V.far, H1:S.t / 60 + 500, kr:5000}, {vid:V.K, from:V.far, to:V.sm, H1:S.t / 60 + 500, kr:5000}]; save(); return true; })()""")
        keep = json.dumps(V); await pg.reload(); await pg.wait_for_function("typeof S !== 'undefined' && !!S.boat && typeof G3 !== 'undefined'", timeout=60000); await pg.wait_for_timeout(2500)
        r = await pg.evaluate("(() => { window.V = %s; const D = (S.mkt && S.mkt.del) || [], f = id => D.find(d => d.vid === id) || {}; return {T:vget(vesselById(V.T), 'boat').port, me:S.boat.port, from:f(V.T).from, to:f(V.T).to, K:f(V.K).to}; })()" % keep)
        check(r == {'T': V['big'], 'me': V['sm'], 'from': V['big'], 'to': V['far'], 'K': V['sm']}, 'en lagring fra før: tråleren er flyttet, og leveringen hennes går fra det nye stedet', r)
        print('sidefeil', errs); await b.close()

asyncio.run(main())
