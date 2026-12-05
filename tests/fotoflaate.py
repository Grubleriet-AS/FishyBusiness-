"""The lighthouse picture from another of the company's boats (tilbakemelding #353, 05.12.2026; ui/05f-turer.js turFotoUi, turFotoShoot).
The missions are the company's (S.turer, not one vessel's), and the board lists a picture taken on one boat with «Kjør dit» on another,
its card says only to go within 3 km and press the shutter. A picture needs nothing of the boat that took it, so the one bound now
takes it: with a hurtigsjark lying still within 3 km of the light in 3D,
  1. the shutter (#fotoBtn) stands, though the mission was taken on the first boat
  2. in the chart (no 3D) within 1.5 km the card's «Ta bilde» takes it: the mission is done and Kystposten pays
  3. no page errors
python3 tests/fotoflaate.py (3D, GAME3D_MIN). Prints OK or FEIL lines."""
import asyncio, json
from _env import boot, GAME3D_MIN
from playwright.async_api import async_playwright

FAIL = []
def check(ok, what, info=None):
    print(('OK ' if ok else 'FEIL ') + what + ('' if info is None else ' ' + json.dumps(info, ensure_ascii=False)[:600]))
    if not ok: FAIL.append(what)

# the mission taken on the first boat, then a hurtigsjark of the company bound and laid still within a kilometre or so of the light
SETUP = """async () => { const T = turState(), o = {...S.boat.pos}; T.act = []; S.tut = 0;
  let m = null; for (const c of ['kort', 'mid', 'lang', 'kort', 'mid', 'lang']){ m = turFoto(o, c); if (m) break; } if (!m) return {none:true};
  m.lys = null; m.id = ++T.seq; T.board.push(m); const why = turTake(m.id), v1 = S.cur;
  storeVessel(curVessel()); const v2 = newVesselObj('hurtigsjark', S.boat.port || 'finnsnes', null); bindVessel(v2); S.me = S.cur;
  await mapNeed(m.p, 2); const b = S.boat;
  b.status = 'idle'; b.port = null; b.pos = {x:m.p.x, y:m.p.y}; b.v = 0; S.plan = null; save();
  return {id:m.id, why, v1, cur:S.cur, vid:m.vid, type:b.type, fyr:m.fyr.name, d:+dist(b.pos, m.fyr).toFixed(2)}; }"""
RECT = """() => { turFotoUi(); const e = document.getElementById('fotoBtn'), q = e.getBoundingClientRect(), cs = getComputedStyle(e);
  return {g3:G3.isActive(), hidden:e.hidden, shown:!e.hidden && cs.display !== 'none' && q.width > 0}; }"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800}, has_touch=True)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY", timeout=120000)
        st = await pg.evaluate(SETUP)
        check(not st.get('none') and st['why'] is None and st['vid'] == st['v1'] and st['cur'] != st['v1'] and st['d'] <= 1.5,
              'oppdraget tatt på den første båten, en hurtigsjark bundet og stille innen 1,5 km av fyret', st)
        if st.get('none'): print('FEIL ingen fyroppdrag å lage'); FAIL.append('none')
        else:
            if not await pg.evaluate("G3.isActive()"): await pg.evaluate("G3.toggle()")
            await pg.wait_for_timeout(6000)
            r = await pg.evaluate(RECT)
            check(r['g3'] and r['shown'], '1. utløseren står i 3D for fyroppdraget fra den andre båten', r)
            await pg.evaluate("G3.toggle()"); await pg.wait_for_timeout(1500)
            t = await pg.evaluate("""async (id) => { const cash0 = S.cash, card = turCard(turActs().find(m => m.id === id), true);
              await turFotoShoot(id); const T = S.turer, d = T.done.find(x => x.id === id);
              return {g3:G3.isActive(), btn:/data-pa="turfoto"/.test(card), done:!!(d && d.ok), act:T.act.some(x => x.id === id), gain:S.cash - cash0}; }""", st['id'])
            check(not t['g3'] and t['btn'] and t['done'] and not t['act'] and t['gain'] > 0, '2. kortets «Ta bilde» i kartet tar bildet fra den andre båten', t)
        check(errs == [], '3. ingen sidefeil', errs[:3])
        await br.close()
    print('FEIL' if FAIL else 'OK alt', len(FAIL))

asyncio.run(main())
