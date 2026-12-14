"""A page put away for a minute or two while she sails (tilbakemelding #1246, iOS PWA: the app in the background 1-2 min, and on the
way back nothing had happened). On the world's clock (#world) a gap of up to ten game minutes was stepped as usual, with the
manoeuvring model to move her: the model carries at most twenty real seconds of a stall (dynTick), and where the account was asked
first (cloudWake) none, so the clock went on and she stood where she was left. Now what the model does not carry is caught up with
the minute step, as a longer gap was. KYST_LITE=1 python3 tests/bakgrunnseil.py. Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json, math
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''))


ST = "(() => { const b = S.boat; return {st:b.status, x:b.pos.x * 1000, y:b.pos.y * 1000, v:b.v, t:S.t, w:worldT(), live:dynLive()}; })()"


async def leg(pg):
    # a straight 8 km route on open water west of Senja, at 6 knots, under way on the model
    return await pg.evaluate("""async () => { S.tut = 0; const b = S.boat, c0 = P(69.30, 16.70); await mapNeed(c0, 12);
      const clear = (c, hd, km) => { for (let s = 0; s <= km; s += 0.05) for (const o of [-0.15, 0, 0.15]){ const q = {x:c.x + Math.sin(hd) * s + Math.cos(hd) * o, y:c.y - Math.cos(hd) * s + Math.sin(hd) * o}; if (isLand(q)) return false; } return true; };
      let c = null, hd = 0; for (let r = 0; r <= 10 && !c; r += 0.5) for (let k = 0; k < 16 && !c; k++){ const a = k / 16 * 2 * Math.PI, q = {x:c0.x + Math.sin(a) * r, y:c0.y - Math.cos(a) * r};
        for (let j = 0; j < 8 && !c; j++){ const h = j / 8 * 2 * Math.PI; if (clear(q, h, 8.5)){ c = q; hd = h; } } }
      if (!c) return null;
      b.status = 'idle'; b.port = null; b.pos = {x:c.x, y:c.y}; b.heading = hd * 180 / Math.PI; b.v = 0; b.dyn = null; S.plan = null; S.helm = null; S.draft = []; WX_FORCE = {w:4, d:80};
      const A = {x:c.x + Math.sin(hd) * 8, y:c.y - Math.cos(hd) * 8}; await mapNeed(A, 12);
      S.draft = [{x:A.x, y:A.y, port:null, fish:0}]; S.draftSpeed = 6;
      doAct({dataset:{act:'start'}, disabled:false}); const g = document.getElementById('ruGo'); if (g) g.click();
      return {st:b.status, type:b.type}; }""")


async def away(pg, sec, asked):
    # (expected: the route's 6 knots over the game minutes; she is up to about that speed when the page goes)
    # the page put away: no tick for sec real seconds while the world's clock goes on. asked: the account was asked on the way back
    # (cloudWake, a player logged in), so the first tick after it has no stall of its own (lastWall set to now)
    a = await pg.evaluate(ST)
    await pg.evaluate("([sec, asked]) => { WCLOCK.off += sec * 1000; if (!asked) lastWall -= sec * 1000; }", [sec, asked])
    await pg.wait_for_timeout(1500)
    b = await pg.evaluate(ST)
    d = math.hypot(b['x'] - a['x'], b['y'] - a['y']); gmin = b['t'] - a['t']
    return {'st': b['st'], 'm': round(d), 'expected': round(6 * 1852 / 60 * gmin), 'gmin': gmin, 'behind': round(b['w'] - b['t'], 2), 'v': round(a['v'], 2), 'live0': a['live']}


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await br.new_page(viewport={'width': 1100, 'height': 700}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + ',world')
        await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY", timeout=90000)
        on = await pg.evaluate("WCLOCK.on")
        check(on, 'the world\'s clock is on (#world)')
        for sec, asked, what in ((60, False, 'a minute in the background'), (90, True, 'a minute and a half in the background, the account asked on the way back')):
            r = await leg(pg)
            if not r or r['st'] != 'sailing':
                check(False, 'a straight route on open water west of Senja is under way', r); continue
            for _ in range(40):
                await pg.wait_for_timeout(250); s = await pg.evaluate(ST)
                if s['live'] and s['v'] > 5: break
            o = await away(pg, sec, asked)
            ok = o['st'] == 'sailing' and o['behind'] < 1.5 and o['gmin'] >= sec * 6 / 60 - 1 and 0.8 < o['m'] / max(1, o['expected']) < 1.2
            check(ok, what + ': she has sailed the time away on the world\'s clock', o)
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
