"""The gear work's progress on a phone (Discord 14.12.2026: a player set the line from his phone, saw nothing happen and stopped it; on
the narrow strip line 1 is cut and line 3 gave the synchronous roll instead of the work). While gear is set or hauled, the status strip has
a thin progress bar (`.gopbar`, the share of the string done, gopFrac in core/10-gear.js), and line 3 says the work before a yellow warning
(the roll, the rules' «!»), but not before a red one (a red roll, the rules' ✕). Line, nets and pots on the phone upright (390×844), line
on its side (844×390). Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

URL = GAME + '#notut,no3d,ro0'


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


# a boat idle at sea off Senja with the gear for one kind aboard, and the setting started as «Sett ut» starts it
SETUP = r"""async (kind) => {
  const b = S.boat; S.cash = 2e6; S.sets = [];
  // a sjark for line and nets; for pots the smallest boat that can be rigged for them (the sjark cannot)
  b.type = kind === 'teine' ? Object.keys(VESSELS).filter(k => (VESSELS[k].rigs || []).includes('teiner') && !VESSELS[k].sno).sort((x, y) => VESSELS[x].len - VESSELS[y].len)[0] : 'sjark'; applyVessel();
  const p = portById('botnhamn').p; await mapNeed(p, MAPD.simR);
  let q = null; for (let r = 1; r < 12 && !q; r += 0.5) for (let a = 0; a < 24 && !q; a++){ const c = {x:p.x + Math.sin(a / 24 * 2 * Math.PI) * r, y:p.y - Math.cos(a / 24 * 2 * Math.PI) * r}; try { if (!isLand(c) && depthF(c) > 80 && depthF(c) < 300) q = c; } catch (e){} }
  S.plan = null; b.status = 'idle'; b.port = null; b.pos = q; b.v = 0; b.gop = null;
  const pg = S.pgear; pg.kits.n = 4;
  b.rig = kind === 'garn' ? 'garn' : kind === 'line' ? 'line' : 'teiner';
  if (!crewAboard().length) S.crew.push(Object.assign(genCrew(), {bi:false, off:false, fatigue:0}));   // (nets need two aboard)
  if (kind === 'line'){ const L = pg.lines.bank; L.n = 3; L.baited = 3; btOf(L).makrell = 3; }
  if (kind === 'garn') pg.nets.push({id:'nF', mesh:156, ty:'bunn', n:6, cond:1, max:1});
  if (kind === 'teine'){ pg.pots[potK()] = 20; baitOf(pg).makrell = 50; }
  refreshAll();
  const c = setChoices().find(c => c.kind === kind); if (!c) return {err:'no choice', rig:rigOf(), ch:setChoices()};
  // the best heading from here: the first that setWhy lets go
  setModeStart(c); let ok = null; for (let a = 0; a < 36 && !ok; a++){ SETM.hdg = a / 36 * 2 * Math.PI; if (!setWhy()) ok = a; }
  if (ok == null){ const w = setWhy(); setModeEnd(false); return {err:'no heading', why:w}; }
  setModeEnd(true);
  return {gop:!!b.gop, n:b.gop && b.gop.n};
}"""

READ = r"""() => { const e = document.querySelector('#hud .gopbar b'), l3 = document.querySelector('#hud .st.nx');
  return {bar:e ? parseFloat(e.style.width) : null, l3:l3 ? l3.textContent : null, l3cls:l3 ? l3.className : null, frac:S.boat.gop ? +((S.boat.gop.done + (S.boat.gop.prog || 0)) / S.boat.gop.n).toFixed(3) : null, strip:document.body.classList.contains('hudstrip')}; }"""

# a yellow roll and a red one on line 3, as motionHere gives them in a beam sea
ROLL = r"""(lvl) => { if (!window.__mh){ window.__mh = motionHere; window.__hr = hudRules; }
  hudRules = lvl === 2 ? () => ({v:'ok', items:[]}) : window.__hr;   // (the red roll alone: a yellow rule stands before the roll on line 3, as before)
  motionHere = (H, b) => { const M = window.__mh(H, b); return lvl ? {...M, M:{...M.M, roll:0.25, heel:0}, state:{lvl, why:'res'}} : M; }; renderHud(); }"""


async def run(br, w, h, kinds):
    ctx = await br.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=w < 900)
    pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg, URL)
    tag = '%dx%d' % (w, h)
    for kind in kinds:
        r = await pg.evaluate(SETUP, kind)
        if not r.get('gop'): check(False, '%s %s: the setting started' % (tag, kind), r); continue
        # (a game minute at a time: a few tubs of line go out in minutes, a string of pots in a quarter of an hour)
        STEP = "(lim) => { const g = S.boat.gop, f0 = g ? (g.done + (g.prog || 0)) / g.n : 0; for (let i = 0; i < 60; i++){ step(); const h = S.boat.gop; if (!h || (h.done + (h.prog || 0)) / h.n >= f0 + lim) break; } refreshAll(); renderHud(); }"
        await pg.evaluate(STEP, 0.05); await pg.wait_for_timeout(300); a = await pg.evaluate(READ)
        await pg.evaluate(STEP, 0.15); await pg.wait_for_timeout(300); b = await pg.evaluate(READ)
        check(a['bar'] is not None and b['bar'] is not None and b['bar'] > a['bar'] and abs(b['bar'] - b['frac'] * 100) < 1.5, '%s %s: the progress bar grows with the work' % (tag, kind), [a, b])
        if b['frac'] is None: check(False, '%s %s: still setting after the steps' % (tag, kind), b); continue
        await pg.evaluate(ROLL, 1); y = await pg.evaluate(READ)
        work = 'Setter' in (y['l3'] or '') or 'Setting' in (y['l3'] or '')
        check(work, '%s %s: line 3 says the work over a yellow roll' % (tag, kind), y)
        await pg.evaluate(ROLL, 2); rd = await pg.evaluate(READ)
        if rd['strip']: check('rulling' in (rd['l3'] or '').lower() or 'roll' in (rd['l3'] or '').lower(), '%s %s: a red roll still stands on line 3' % (tag, kind), rd)
        await pg.evaluate(ROLL, 0)
        if rd['strip']:
            await pg.evaluate("() => { window.__hr2 = hudRules; hudRules = () => ({v:'no', items:[{v:'no', short:['Stengt her', 'Closed here']}]}); renderHud(); }")
            x = await pg.evaluate(READ); await pg.evaluate("() => { hudRules = window.__hr2; renderHud(); }")
            check((x['l3'] or '').startswith('✕'), '%s %s: a red rule (✕) still stands on line 3' % (tag, kind), x)
        await pg.screenshot(path='framdrift-%s-%s.png' % (tag, kind))
        await pg.evaluate("() => { gopAbort('stop'); refreshAll(); renderHud(); }"); await pg.wait_for_timeout(200)
        check((await pg.evaluate(READ))['bar'] is None, '%s %s: no bar when nothing is set or hauled' % (tag, kind))
    check(errs == [], '%s: page errors' % tag, errs)
    await ctx.close()


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        await run(br, 390, 844, ['line', 'garn', 'teine'])
        await run(br, 844, 390, ['line'])
        await br.close()

asyncio.run(main())
