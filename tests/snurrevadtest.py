"""The cast of the Danish seine on the game's clock with the game closed, and its save in the edition before (steg 279, SN2). LITE.

  python3 tests/snurrevadtest.py                 a cast begun, the game closed for 50 game minutes and opened: the cast is where the clock
                                                 is; closed for five game hours more: it is done, once, and the catch is aboard
  python3 tests/snurrevadtest.py --old <dist>    also: the save from the middle of a cast is opened in the build in <dist> (the release
                                                 before, which does not know b.kast), played there, saved and opened in this one again

The numbers of the cast itself are in tests/unit/snurrevad.test.mjs; here it is the real chart, the real start and the save."""
import asyncio, json, os, sys, threading, functools
OLD = os.path.abspath(sys.argv[sys.argv.index('--old') + 1]) if '--old' in sys.argv else None
from _env import GAME, BASE, _Srv, _Quiet, boot
from playwright.async_api import async_playwright
ok = lambda c: 'OK  ' if c else 'FEIL'
W = GAME + '#world'
# a 15-metre boat with four men on the ground off Myre, a cast begun, and the clock put `m` game minutes back: the time the game was closed
START = """(m => { TAB.held = true; S.lang = 'no'; S.settings.manual = false; const b = S.boat; b.type = 'kyst15'; applyVessel(); b.port = null; b.anch = null; b.status = 'idle'; b.plan = null; S.plan = null; b.fuel = 400; S.hold = [];
  S.crew = Array.from({length:4}, () => Object.assign(genCrew(), {off:false, bi:false, morale:70, fatigue:5})); S.t = worldT() - m; b.pos = P(%s, %s); return mapNeed(b.pos, 4); })(%d)"""
KAST = "(() => { SNK.bom = SNK.hull = 0; const b = S.boat; let r = 'ingen kurs'; for (let i = 0; i < 12 && r; i++){ r = snvStart(i * Math.PI / 6); if (r) r = r.k + ': ' + r.no; } save(); return {r, st:b.kast && b.kast.st, saved:!!(load().boat.kast)}; })()"
SEE = "({t:S.t, w:worldT(), st:S.boat.status, k:S.boat.kast, l:S.boat.kastL, hold:S.hold.reduce((a, x) => a + x.kg, 0), sp:[...new Set(S.hold.map(x => x.sp))], left:CATCH_LEFT, ops:S.log.filter(x => /[Kk]ast/.test(x.no)).map(x => x.no).slice(0, 4)})"
RAW = "localStorage.getItem('kystfiske_v2')"
FAILED = "/Spillet startet ikke|Kartet lastet ikke/.test((document.getElementById('modal') || {}).innerText || '')"


async def ferdig(pg):
    await pg.wait_for_function("typeof S !== 'undefined' && S && SIMREADY && CATCH_LEFT === 0 && worldT() - S.t <= 2 && S.t - worldT() < 5", timeout=90000)
    return await pg.evaluate(SEE)


# open the save `raw` in a fresh browser at `url`, as if `m` game minutes had gone since it was made
async def aapne(br, url, raw, errs, bom=True):
    ctx = await br.new_context(viewport={'width': 1000, 'height': 760}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.add_init_script("if (!localStorage.getItem('kystfiske_v2')) localStorage.setItem('kystfiske_v2', %s);" % json.dumps(raw))
    if bom: await pg.add_init_script("addEventListener('DOMContentLoaded', () => { try { SNK.bom = SNK.hull = 0; } catch (e){} });")
    await pg.goto(url); return ctx, pg


async def lag(br, m, errs):
    ctx = await br.new_context(viewport={'width': 1000, 'height': 760}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await boot(pg, W); await pg.evaluate(START % (69.12, 14.35, m)); r = await pg.evaluate(KAST); raw = await pg.evaluate(RAW); await ctx.close()
    return r, raw


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); errs = []
        r, raw = await lag(br, 50, errs); print(ok(not r['r'] and r['st'] == 'tau' and r['saved']), 'kastet er begynt på feltet utenfor Myre og ligger i lagringen', r, flush=True)
        ctx, pg = await aapne(br, W, raw, errs); a = await ferdig(pg); k = a['k'] or {}
        print(ok(k and k.get('st') in ('hiv', 'sekk') and abs(a['t'] - k['t0'] - 50) < 8 and a['st'] == 'fishing'), 'spillet lukket i 50 minutter: kastet er der klokka er', {'st': k.get('st'), 'min': a['t'] - k.get('t0', 0), 'status': a['st']}, flush=True)
        # the page closed in the middle and opened five hours later
        raw2 = await pg.evaluate("(() => { TAB.held = true; S.t -= 300; const b = S.boat; if (b.kast) b.kast.t0 -= 300; if (b.fishUntil) b.fishUntil -= 300; save(); return %s; })()" % RAW); await ctx.close()
        ctx, pg = await aapne(br, W, raw2, errs); c = await ferdig(pg); L = c['l'] or {}
        print(ok(not c['k'] and 60 <= L.get('min', 0) <= 160 and L.get('kg', 0) > 0 and abs(c['hold'] - L['kg']) < 0.05 * L['kg'] + 2 and c['st'] in ('idle', 'adrift')), 'lukket i fem timer til: ett kast er ferdig, fangsten er om bord, og hun ligger stille', {'min': L.get('min'), 'kg': L.get('kg'), 'om bord': round(c['hold']), 'status': c['st'], 'logg': c['ops']}, flush=True)
        await ctx.close()
        if OLD:
            srv = _Srv(('127.0.0.1', 0), functools.partial(_Quiet, directory=OLD)); threading.Thread(target=srv.serve_forever, daemon=True).start()
            old = W.replace(BASE, 'http://127.0.0.1:%d/' % srv.server_port)
            for navn, spill in (('en halv time', 0), ('fire og en halv time', 240)):
                e1 = []; r, raw = await lag(br, 30, e1)
                ctx, pg = await aapne(br, old, raw, e1, False); o = await ferdig(pg); kjent = await pg.evaluate("typeof snvStart"); feil = await pg.evaluate(FAILED)
                # play on there: `spill` game minutes, on the old edition's own step
                q = await pg.evaluate("(n => { TAB.held = true; for (let i = 0; i < n; i++) step(); S.t = worldT(); save(); return {k:S.boat.kast, st:S.boat.status, raw:%s}; })(%d)" % (RAW, spill)); await ctx.close()
                ctx, pg = await aapne(br, W, q['raw'], e1); n = await ferdig(pg)
                print(ok(kjent == 'undefined' and not feil and o['k'] and q['k']), 'utgaven før åpner lagringen midt i kastet, og kastet står urørt i lagringen etter ' + navn, {'status': q['st']}, flush=True)
                if not spill:
                    k = n['k'] or {}; print(ok(k and n['st'] == 'fishing'), 'åpnet i den nye igjen: kastet fortsetter', {'st': k.get('st'), 'f': k.get('f')}, flush=True)
                    v = await pg.evaluate("(() => { TAB.held = true; let i = 0; for (; i < 400 && S.boat.kast; i++) step(); return {i, l:S.boat.kastL}; })()"); print(ok(v['l'] and v['l']['kg'] > 0 and v['i'] < 200), '… og blir ferdig med fangst', {'min': v['i'], 'kg': v['l'] and v['l']['kg']}, flush=True)
                else:   # (the next minute of the clock sees that she is not at it any more)
                    n = await pg.evaluate("(() => { TAB.held = true; step(); return %s; })()" % SEE); print(ok(not n['k'] and n['st'] != 'fishing' and any('avbrutt' in x for x in n['ops'])), 'var fisket ferdig i utgaven før, er kastet avbrutt i den nye, og dekksdagboka sier det', {'status': n['st'], 'logg': n['ops'][:2]}, flush=True)
                print(ok(not e1), 'ingen sidefeil på veien', e1[:3], flush=True); await ctx.close()
        print(ok(not errs), 'ingen sidefeil', errs[:3]); await br.close()
asyncio.run(main())
