"""The operations plan's place for another boat in the fleet (tilbakemelding #1571, 19.12.2026): the plan of a second boat, opened as her own
page from «Driftsplanen for de andre båtene» (PHONE.dact 'vsel'), and «Velg sted i kartet» there. The page's act runs with her bound
(withVessel in phone/14-act.js), so PLANMAP.open took her id, but every tap after it ran with the boat you follow bound again: the bar
went away and a tap in the sea did nothing. Now the tap sets her ring, the bar names her, and your own boat's plan is untouched.
Real touches through the DevTools protocol, as in driftsplan2map.py. Without 3D, on Senja."""
from _env import boot
import asyncio
from playwright.async_api import async_playwright
ok = lambda c: 'OK  ' if c else 'FEIL'

SETUP = r"""(async () => {
  S.tut = 0; S.settings.lang = 'no'; S.lang = 'no';
  const b = S.boat, HP = portById('husoy'); b.type = 'sjark'; applyVessel(); b.status = 'port'; b.port = 'husoy'; b.pos = {...HP.p}; S.plan = null; S.ops = null; S.draft = []; S.me = S.cur; S.sets = []; S.pins = [];
  S.equip.linehaler = true; S.pgear.kits.n = 6; const LN = S.pgear.lines.hyse; LN.n = 8; LN.baited = 8; LN.bt = {makrell:8};
  await mapNeed(HP.p, 14);
  // a second boat in the fleet, as one bought with her crew: her own plan, none yet
  storeVessel(curVessel()); const v2 = JSON.parse(JSON.stringify(curVessel())); v2.id = 'vF2'; v2.boatName = 'Andrebåt'; v2.ops = null; v2.plan = null; S.fleet.push(v2);
  const sea = []; for (let r = 4; r < 12 && sea.length < 2; r += 0.5) for (let a = 0; a < 24 && sea.length < 2; a++){ const q = {x:HP.p.x + r * Math.sin(a * 0.26), y:HP.p.y - r * Math.cos(a * 0.26)}; try { if (!isLand(q) && depthF(q) > 40 && coastDist(q) > 0.8 && sea.every(z => dist(z, q) > 3)) sea.push(q); } catch (e){} }
  return {sea, cur:S.cur}; })()"""
SCR = "mp => { view.cx = mp.x; view.cy = mp.y; applyView(); renderDyn(); const pt = svg.createSVGPoint(); pt.x = mp.x; pt.y = mp.y; const q = pt.matrixTransform(svg.getScreenCTM()); return {x:q.x, y:q.y}; }"
HER = "() => { const v = vesselById('vF2'), o = vget(v, 'ops'); return {ring:o && o.ring ? {x:o.ring.x, y:o.ring.y} : null, own:!!(S.ops && S.ops.ring), cur:S.cur, bar:!document.getElementById('pmBar').hidden, text:document.getElementById('pmBar').innerText.replace(/\\s+/g, ' '), on:PLANMAP.isOn()}; }"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        ctx = await b.new_context(viewport={'width': 1280, 'height': 800}, has_touch=True)
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        async def tap(x, y):
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y, 'id': 0}]}); await asyncio.sleep(0.05)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await asyncio.sleep(0.25)
        async def settle():
            for _ in range(60):
                if not await pg.evaluate("() => PLANMAP.busy()"): break
                await asyncio.sleep(0.1)
        await boot(pg)
        st = await pg.evaluate(SETUP); sea, cur = st['sea'], st['cur']
        print('oppsett:', len(sea), 'sjøpunkt, egen båt', cur)
        # her own page from the row under your plan, a new plan with the line, «Velg sted i kartet»
        await pg.evaluate("PHONE.dact('drift', 'p2-other', {id:'vF2'}); PHONE.dact('drift', 'p2-new', {}); PHONE.dact('drift', 'p2-g3', {g:'line'}); PHONE.dact('drift', 'p2-row', {k:'sted'}); PHONE.dact('drift', 'p2-map', {})")
        await pg.wait_for_timeout(900)
        r0 = await pg.evaluate(HER)
        print(ok(r0['on'] and r0['bar'] and 'Andrebåt' in r0['text'] and r0['cur'] == cur), 'her «Velg sted i kartet» opens the plotter with the bar for her, your own boat still followed', r0)
        s0 = await pg.evaluate(SCR, sea[0]); await tap(s0['x'], s0['y']); await settle(); r1 = await pg.evaluate(HER)
        R = r1['ring']
        print(ok(R and abs(R['x'] - sea[0]['x']) < 0.1 and abs(R['y'] - sea[0]['y']) < 0.1), 'a tap in the sea sets her ring where the finger was', R)
        print(ok(not r1['own'] and r1['cur'] == cur), 'your own boat\'s plan is untouched, and she is still the one followed', [r1['own'], r1['cur']])
        drawn = await pg.evaluate("() => (document.querySelector('#map g.pm') || {innerHTML:''}).innerHTML.includes('pm-ring')")
        print(ok(drawn and r1['bar'] and 'Ringen ligger' in r1['text']), 'her ring is drawn on the chart and the bar says where it lies', [drawn, r1['text'][:120]])
        s1 = await pg.evaluate(SCR, sea[1]); await tap(s1['x'], s1['y']); await settle(); R2 = (await pg.evaluate(HER))['ring']
        print(ok(R2 and abs(R2['x'] - sea[1]['x']) < 0.1 and abs(R2['y'] - sea[1]['y']) < 0.1), 'another tap moves her ring', R2)
        await pg.evaluate("PLANMAP.close()"); await pg.wait_for_timeout(400)
        print('sidefeil:', errs[:4]); await b.close()
asyncio.run(main())
