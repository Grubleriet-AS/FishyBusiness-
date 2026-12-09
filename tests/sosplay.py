"""The distress call's panel (#mobUI.sos, ui/10s-mob.js) and the chart's start button (#rPlay, ui/03b-route.js) on a phone
upright and on its side (tilbakemelding #910): with a route drawn and a call on channel 16, the start button must be reachable, so a
tap in its middle lands on it and not on the panel. The chart is open (vplot); the game runs without 3D (#no3d), as the check is the
page's layout and not the scene. Prints the check lines (OK/FEIL) and the page errors.
"""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

SIZES = ((390, 695), (412, 860), (800, 1280), (1280, 800), (844, 390))

# open water off Senja, the boat lying still with a route drawn, the VHF on board, and a call on channel 16
SETUP = """async () => { PHONE.show(false); if (typeof DOCK !== 'undefined') DOCK.close(); S.jobs = []; S.plan = null; S.mob = null; S.mobs = []; S.sos = null; S.sosT = null;
  S.t = Math.round((Date.UTC(2027, 6, 14, 10, 0) - EPOCH) / 6e4); acc = 0; WX_FORCE = {w:4, d:260};
  const b = S.boat; b.dmg = null; b.damage = 0; b.tow = null; b.anch = null; b.gop = null; S.equip.vhf = true;
  let sea = null; for (let k = 0; k < 60 && !sea; k++){ const a = k / 60 * 2 * Math.PI, q = P(69.33 + Math.cos(a) * 0.05, 17.05 + Math.sin(a) * 0.12); await mapNeed(q, MAPD.simR);
    if (!isLand(q) && depthF(q) > 40 && !inHarbour(q)){ let ok = true; for (let j = 0; j < 8 && ok; j++){ const r = {x:q.x + Math.sin(j / 8 * 2 * Math.PI) * 0.6, y:q.y - Math.cos(j / 8 * 2 * Math.PI) * 0.6}; if (isLand(r) || depthF(r) < 15 || groundCheck(q, r)) ok = false; } if (ok) sea = q; } }
  if (!sea) return {err:'fant ikke åpent hav'};
  b.port = null; b.pos = {x:sea.x, y:sea.y}; b.heading = 0; b.v = 0; b.status = 'idle'; b.dyn = null;
  S.draft = [{x:sea.x + 0.4, y:sea.y - 0.3}, {x:sea.x + 0.9, y:sea.y - 0.2}];
  const Q = sosCall('eng'); if (!Q) return {err:'ingen nødmelding'};
  S.settings.plotter = false; openPlotter(); renderBase(); routeChanged(); MOBUI.draw(true);
  return {boat:Q.boat, k:Q.k}; }"""

PROBE = """() => { const ui = document.getElementById('mobUI'), pl = document.getElementById('rPlay');
  if (!pl || pl.hidden || !ui || ui.hidden) return {ui:!!ui && !ui.hidden, play:!!pl && !pl.hidden};
  const a = pl.getBoundingClientRect(), u = ui.getBoundingClientRect(), x = a.left + a.width / 2, y = a.top + a.height / 2, hit = document.elementFromPoint(x, y);
  return {ui:true, play:true, cls:ui.className, onPlay:!!hit && (hit === pl || pl.contains(hit)), hit:hit ? (hit.id || hit.className || hit.tagName) : null,
    pl:[Math.round(a.left), Math.round(a.top), Math.round(a.right), Math.round(a.bottom)], panel:[Math.round(u.left), Math.round(u.top), Math.round(u.right), Math.round(u.bottom)],
    vh:innerHeight, vw:innerWidth, plot:document.body.classList.contains('vplot')}; }"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await br.new_page(viewport={'width': 390, 'height': 695}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + ',ro0#no3d')
        r = await pg.evaluate(SETUP)
        print('setup:', json.dumps(r, ensure_ascii=False))
        if not r or r.get('err'):
            print('FEIL 0. oppsettet', r); print('errors:', errs); await br.close(); return
        await pg.wait_for_function("document.body.classList.contains('vplot')", timeout=60000)
        for w, h in SIZES:
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(700)
            await pg.evaluate("() => { renderRouteTools(); MOBUI.draw(true); }"); await pg.wait_for_timeout(200)
            q = await pg.evaluate(PROBE)
            ok = q.get('ui') and q.get('play') and q.get('onPlay')
            print(('OK' if ok else 'FEIL') + ' %dx%d: startknappen på kartet kan trykkes mens nødmeldingen står' % (w, h), json.dumps(q, ensure_ascii=False))
        print('errors:', errs)
        await br.close()

if __name__ == '__main__':
    asyncio.run(main())
