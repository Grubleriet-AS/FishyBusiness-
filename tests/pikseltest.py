"""Low on a big screen and the lanterns' arcs (15.11.2026; tilbakemelding #112, #113 and #116).

Low draws fewer pixels a step at a time when the frame rate stays under 26 (view3d/00-head.js pxTick, QUAL.pxK): a step that does not
lift the frame rate by 8 % within 6 s is taken back and no more are tried; a step that helps stays, and pxK goes back up after 10 s
over 45. Nothing happens above Low. The canvas follows pxK (18-setup.js resize). The lanterns' arcs (22-docks-air.js lampArc) fade
over a few degrees at their edges instead of switching, so a boat that rolls a degree does not blink them on and off.
Without the graphics card (25.12.2026, #1804; ui/11b-watchdog.js softApply): the browser draws on the processor, and the game goes to Low
with half the pixels at the start, also when Ultra is chosen; the choice and the resolution come back with the card, and on another
device; the player is told once a day, with the steps in Settings. Prints OK/FEIL lines; 3D with GAME3D_MIN (logic, no picture)."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

PX = """(() => { const D = G3._debug, Q = D.QUAL, P = D.pxs, keep = {fix:Q.fix, lvl:Q.lvl, k:Q.pxK}, R = {};
  const reset = () => { Q.pxK = 1; Object.assign(P, {bad:0, good:0, tryAt:0, fps0:0, prev:1, no:false}); };
  let t = performance.now() + 1e6; const run = (fps, s) => { for (let i = 0; i < s * 10; i++){ t += 100; D.qualTick(0.1, fps, t); } return +Q.pxK.toFixed(4); };
  try {
    Q.fix = false; G3.quality('low'); Q.lvl = 0;
    reset(); R.noHelp = [run(20, 6), run(20, 7), P.no, run(20, 8)];          // a step, no gain: back to 1, and no more tried
    reset(); R.helps = [run(20, 6), run(24, 7), P.no, run(24, 7), run(30, 7)]; // a step that helps stays; a second one is tried
    reset(); Q.pxK = 0.5625; R.up = [run(50, 11), run(50, 11), run(50, 11)]; // well over 45: back up a step every 10 s, to 1
    reset(); R.floor = []; for (let i = 0; i < 6; i++){ run(20, 5.2); R.floor.push(run(25, 6.1)); }   // each step helps (20 to 25 b/s): down to the floor
    reset(); G3.quality('high'); Q.lvl = 2; R.high = run(10, 20);            // not above Low
  } finally { G3.quality('low'); Q.fix = keep.fix; }
  return R; })()"""

ARC = """(() => { const D = G3._debug, arc = (th, lp, lk) => { const a = th * Math.PI / 180, R = 1000, M = new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, -R * Math.sin(a) - lp[0], -lp[1], R * Math.cos(a) - lp[2], 1]); return +D.lampArc(M, lp, lk).toFixed(3); };
  const sb = [1, 2, 0], po = [-1, 2, 0], st = [0, 2, 3], R = {};
  R.sb = [90, 112, 114, 116, -0.5, -2, -3.5].map(th => arc(th, sb, 'side')); R.po = [-90, -114, 0.5, 2, 3.5].map(th => arc(th, po, 'side'));
  R.st = [180, 120, 111, 108, -111].map(th => arc(th, st, 'stern')); R.mast = arc(30, [0, 5, 0], 'masthead');
  let jump = 0; for (const [lp, lk] of [[sb, 'side'], [po, 'side'], [st, 'stern']]){ let prev = arc(-180, lp, lk); for (let th = -179.9; th <= 180; th += 0.1){ const v = arc(th, lp, lk); jump = Math.max(jump, Math.abs(v - prev)); prev = v; } }
  R.jump = +jump.toFixed(3); return R; })()"""

WARP = 'ANGLE (Microsoft, Microsoft Basic Render Driver (0x0000008C) Direct3D11 vs_5_0 ps_5_0, D3D11)'
CARD = 'ANGLE (NVIDIA, NVIDIA GeForce RTX 5060 Ti (0x00002D04) Direct3D11 vs_5_0 ps_5_0, D3D11)'
SOFT = """([warp, card]) => { const Q = G3._debug.QUAL, keep = Q.fix, R = {}, st = S.settings;
  const now = () => ({lvl:G3.quality().lvl, q:st.q3d || 'auto', was:st.q3dWas || null, res:G3.gfx().res, mark:!!localStorage.getItem('dsb_soft')});
  try { Q.fix = false; localStorage.removeItem('dsb_soft'); delete st.q3dWas;   // (what the start above left)
    G3.quality('ultra'); G3.gfx({res:0.8});
    R.how = softApply(warp); R.soft = now(); softApply(warp); R.again = now();
    save(); R.saved = JSON.parse(localStorage.getItem(KEY)).settings.q3dWas || null;
    G3.quality('high'); R.byHand = now(); G3.quality('low');
    R.howBack = softApply(card); R.back = now(); R.twice = softApply(card);
    G3.quality('ultra'); softApply(warp); G3.quality('mid'); softApply(card); R.own = now();
    localStorage.removeItem('dsb_soft'); st.q3d = 'low'; st.q3dWas = 'mid'; softApply('another device'); R.other = now();
    G3.quality('low'); R.low = [softApply(warp), now()]; softApply(card); R.lowBack = now(); G3.gfx({res:1}); R.none = softApply('');
  } finally { G3.quality('auto'); G3.gfx({res:1}); Q.fix = keep; }
  return R; }"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await br.new_context(viewport={'width': 1300, 'height': 900})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN.replace(',no3d', '') + ',soft1')
        await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive && G3.isActive()", timeout=180000)
        await pg.wait_for_timeout(1500)
        # without the graphics card: this browser has none, and #soft1 lets the start ask (the tests keep their level else)
        b = await pg.evaluate("({on:SOFTG.on, q:S.settings.q3d, was:S.settings.q3dWas, res:G3.gfx().res, gpu:cloudGpu()})")
        print(ok(b['on'] and b['q'] == 'low' and b['was'] == 'auto' and b['res'] == 0.5), 'a start without the graphics card goes to Low with half the pixels, and keeps what was chosen', b)
        # told once, with the steps behind the button
        await pg.evaluate("(() => { softKeep({...softMark(), at:0, n:0}); S.tut = 0; document.getElementById('modal').hidden = true; toastClear(); softTell('soft'); })()")
        await pg.wait_for_function("document.querySelector('#toast .tst-btn')", timeout=20000)
        t = await pg.evaluate("document.getElementById('toast').innerText"); await pg.evaluate("document.querySelector('#toast .tst-btn').click()"); await pg.wait_for_timeout(500)
        c = await pg.evaluate("({card:(document.getElementById('softCard') || {}).innerText || '', steps:document.querySelectorAll('#softCard li').length, first:!!document.querySelector('#phView .st-tabs + #softCard')})")
        n = await pg.evaluate("""(() => { const on = () => { PHONE.show(false); toastClear(); softTell('soft'); return document.getElementById('toast').classList.contains('on'); };
          const day = on(), back = () => softKeep({...softMark(), at:0}); back(); const two = on(); back(); const three = on(); back(); return {day, two, three, four:on()}; })()""")
        print(ok('skjermkortet' in t and c['steps'] == 4 and 'Auto' in c['card'] and c['first'] and n == {'day': False, 'two': True, 'three': True, 'four': False}), 'the player is told once a day, three times in all, and the button opens the steps first on the graphics page', [t, c, n])
        f = await pg.evaluate(SOFT, [WARP, CARD]); print(json.dumps(f))
        print(ok(f['how'] == 'soft' and f['soft'] == f['again'] == {'lvl': 0, 'q': 'low', 'was': 'ultra', 'res': 0.5, 'mark': True} and f['saved'] == 'ultra'), 'Ultra chosen by hand gives way too, once, and the choice is kept in the save', f['soft'])
        print(ok(f['byHand']['lvl'] == 2), 'a level the player picks while the card is away holds for that page', f['byHand'])
        print(ok(f['howBack'] == 'back' and f['back']['lvl'] >= 2 and f['back']['q'] == 'ultra' and f['back']['was'] is None and f['back']['res'] == 0.8 and not f['back']['mark'] and f['twice'] is None), 'the card is back: Ultra and the resolution as the player had them, and nothing more the next time', f['back'])
        print(ok(f['own']['q'] == 'mid' and f['own']['was'] is None and not f['own']['mark']), 'a level the player picked while the card was away is the one that stays when it is back', f['own'])
        print(ok(f['other']['q'] == 'mid' and f['other']['was'] is None), 'the same game on another device gets its level back', f['other'])
        print(ok(f['low'][0] == 'soft' and f['low'][1]['was'] is None and f['lowBack']['q'] == 'low' and f['none'] is None), 'a player on Low stays there, and a browser that does not name its card is left alone', [f['low'], f['lowBack']])
        await pg.evaluate("(() => { SOFTG.on = false; toastClear(); })()")
        r = await pg.evaluate(PX); print(json.dumps(r))
        print(ok(r['noHelp'][0] == 0.75 and r['noHelp'][1] == 1 and r['noHelp'][2] is True and r['noHelp'][3] == 1), 'Low under 26 b/s: a step to 0.75, no gain in 6 s, back to 1 and no more tried', r['noHelp'])
        print(ok(r['helps'][0] == 0.75 and r['helps'][1] == 0.75 and r['helps'][2] is False and r['helps'][3] == 0.5625), 'a step that lifts the frame rate 8 % stays, and the next is tried', r['helps'])
        print(ok(r['up'] == [0.75, 1, 1]), 'over 45 b/s for 10 s: a step back up, to 1 at most', r['up'])
        print(ok(min(r['floor']) >= 0.5 and r['floor'][:3] == [0.75, 0.5625, 0.5] and r['floor'][-1] == 0.5), 'never under half the pixels', r['floor'])
        print(ok(r['high'] == 1), 'above Low nothing changes', r['high'])
        # the canvas follows pxK on Low (1300 x 900 is under px0, so only pxK lowers it); pxs.no keeps SwiftShader's own slow frames out
        d = await pg.evaluate("""(async () => { const D = G3._debug, Q = D.QUAL, keep = Q.fix; Q.fix = false; G3.quality('low'); Q.lvl = 0; D.pxs.no = true;
          const w = () => new Promise(r => setTimeout(r, 6000)); Q.pxK = 1; await w(); const a = D.dpr; Q.pxK = 0.5; await w(); const b = D.dpr; Q.pxK = 1; Q.fix = keep; const cv = [...document.querySelectorAll('canvas')].sort((x, y) => y.width * y.height - x.width * x.height)[0].getBoundingClientRect(); return [+a.toFixed(3), +b.toFixed(3), Q.lvl, Math.round(D.fps), Math.round(cv.width * cv.height)]; })()""")
        print(ok(d[0] > 0.99 and abs(d[1] - min(1, (2.1e6 * 0.5 / d[4]) ** 0.5)) < 0.02 and d[1] < 0.99), 'the canvas on Low: full pixels at pxK 1, sqrt(px0 x pxK / area) at 0.5', d)
        a = await pg.evaluate(ARC); print(json.dumps(a))
        print(ok(a['sb'] == [1, 1, 0.5, 0, 1, 0.5, 0] and a['po'] == [1, 0.5, 1, 0.5, 0]), 'the side lights: full in the arc, fading over 3 degrees aft and from 1 to 3 degrees across the bow', a['sb'], a['po'])
        print(ok(a['st'] == [1, 1, 0.5, 0, 0.5]), 'the stern light: full in its 135 degrees, fading over 3 degrees at the edges', a['st'])
        print(ok(a['mast'] == 1), 'the masthead light is not cut by lampArc', a['mast'])
        print(ok(a['jump'] <= 0.06), 'no jump at the edges: at most 0.06 per 0.1 degree', a['jump'])
        print(ok(not errs), 'side errors', errs[:3])
        await br.close()

asyncio.run(main())
