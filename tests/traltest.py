"""The tow of the bottom trawl on the game's clock with the game closed, its save in the edition before, and what the screen says (steg 32a, H4a). LITE.

  python3 tests/traltest.py                 a tow begun on Nordkappbanken, the game closed for two and a half game hours and opened: the tow is
                                            where the clock is; closed for eight game hours more: the haul is aboard, once; then «Sett ut» and
                                            «Hal» from the screen, and the reason when the line is no
  python3 tests/traltest.py --old <dist>    also: the save from the middle of a tow is opened in the build in <dist> (the release before, which
                                            does not know b.slep), played there, saved and opened in this one again

The numbers of the tow itself are in tests/unit/trawltow.test.mjs; here it is the real chart, the real start and the save. (After
tests/snurrevadtest.py, the Danish seine's.)"""
import asyncio, json, os, sys, threading, functools
OLD = os.path.abspath(sys.argv[sys.argv.index('--old') + 1]) if '--old' in sys.argv else None
from _env import GAME, BASE, _Srv, _Quiet, boot
from playwright.async_api import async_playwright
ok = lambda c: 'OK  ' if c else 'FEIL'
W = GAME + '#world'
# the freezer trawler on Nordkappbanken with the clock put `m` game minutes back: the time the game was closed
START = """(m => { TAB.held = true; S.lang = 'no'; S.settings.manual = false; const b = S.boat; b.type = 'bunntral'; applyVessel(); b.port = null; b.anch = null; b.status = 'idle'; b.plan = null; S.plan = null; b.fuel = 400000; S.hold = []; S.tut = 0;
  S.lic = {id:'tral', hav:true, kf:2.5, since:2026}; S.t = worldT() - m; b.pos = P(%s, %s); return mapNeed(b.pos, 40); })(%d)"""
SLEP = "(() => { TRW.hekt = [0, 0]; const b = S.boat, to = trwAim(); const r = trwStart(to); save(); return {r:r && r.k + ': ' + r.no, st:b.slep && b.slep.st, saved:!!(load().boat.slep)}; })()"
SEE = "({t:S.t, w:worldT(), st:S.boat.status, k:S.boat.slep, l:S.boat.slepL, hold:S.hold.reduce((a, x) => a + x.kg, 0), n:S.log.filter(x => /Halet er om bord/.test(x.no)).length, left:CATCH_LEFT, ops:S.log.filter(x => /[Tt]rål|Hal|slep/.test(x.no)).map(x => x.no).slice(0, 4)})"
RAW = "localStorage.getItem('kystfiske_v2')"
FAILED = "/Spillet startet ikke|Kartet lastet ikke/.test((document.getElementById('modal') || {}).innerText || '')"
BAR = "(document.querySelector('#setBar') || {}).innerText || ''"
KNAPP = "[...document.querySelectorAll('.dk-b')].map(x => x.innerText.split('\\n')[0])"


async def ferdig(pg):
    await pg.wait_for_function("typeof S !== 'undefined' && S && SIMREADY && CATCH_LEFT === 0 && worldT() - S.t <= 2 && S.t - worldT() < 5", timeout=90000)
    return await pg.evaluate(SEE)


# open the save `raw` in a fresh browser at `url`, as if `m` game minutes had gone since it was made
async def aapne(br, url, raw, errs, bom=True):
    ctx = await br.new_context(viewport={'width': 1000, 'height': 760}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.add_init_script("if (!localStorage.getItem('kystfiske_v2')) localStorage.setItem('kystfiske_v2', %s);" % json.dumps(raw))
    if bom: await pg.add_init_script("addEventListener('DOMContentLoaded', () => { try { TRW.hekt = [0, 0]; } catch (e){} });")
    await pg.goto(url); return ctx, pg


async def lag(br, m, errs):
    ctx = await br.new_context(viewport={'width': 1000, 'height': 760}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await boot(pg, W); await pg.evaluate(START % (72.3, 26.5, m)); r = await pg.evaluate(SLEP); raw = await pg.evaluate(RAW); await ctx.close()
    return r, raw


async def lukket(br):
    errs = []; r, raw = await lag(br, 150, errs); print(ok(not r['r'] and r['st'] == 'skyt' and r['saved']), 'slepet er begynt på Nordkappbanken og ligger i lagringen', r, flush=True)
    ctx, pg = await aapne(br, W, raw, errs); a = await ferdig(pg); k = a['k'] or {}
    print(ok(k.get('st') == 'slep' and abs(a['t'] - k['t0'] - 150) < 8 and a['st'] == 'fishing' and k['u'] > 60 and k['km'] > 3), 'spillet lukket i to og en halv time: slepet er der klokka er', {'st': k.get('st'), 'min': a['t'] - k.get('t0', 0), 'slept': k.get('u'), 'km': round(k.get('km', 0), 1), 'status': a['st']}, flush=True)
    # the page closed in the middle and opened eight hours later
    raw2 = await pg.evaluate("(() => { TAB.held = true; S.t -= 480; const b = S.boat; if (b.slep) b.slep.t0 -= 480; if (b.fishUntil) b.fishUntil -= 480; save(); return %s; })()" % RAW); await ctx.close()
    ctx, pg = await aapne(br, W, raw2, errs); c = await ferdig(pg); L = c['l'] or {}
    print(ok(not c['k'] and 240 <= L.get('min', 0) <= 420 and L.get('kg', 0) > 0 and abs(c['hold'] - L['kg']) < 0.05 * L['kg'] + 10 and c['n'] == 1 and c['st'] in ('idle', 'adrift')), 'lukket i åtte timer til: ett hal er om bord, med fangsten, og hun ligger stille', {'min': L.get('min'), 'kg': L.get('kg'), 'om bord (rund)': round(c['hold']), 'hal i dagboka': c['n'], 'status': c['st'], 'logg': c['ops']}, flush=True)
    await ctx.close(); print(ok(not errs), 'ingen sidefeil', errs[:3], flush=True)


async def skjerm(br):
    errs = []; ctx = await br.new_context(viewport={'width': 1000, 'height': 760}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); await boot(pg, W)
    # west of Troms on the shelf edge: the way out over the edge is deeper than 1 000 m
    await pg.evaluate(START % (70.6, 17.2, 0)); await pg.evaluate("(() => { TRW.hekt = [0, 0]; for (let i = 0; i < 3; i++) step(); refreshAll(); renderActs(); })()"); kn = await pg.evaluate(KNAPP)
    print(ok('Sett ut trålen' in kn), '«Sett ut trålen» står over skjermen på feltet', kn, flush=True)
    await pg.evaluate("trwSetStart(); (() => { const p = S.boat.pos; SETM.to = {x:p.x - 24, y:p.y + 3}; setModeFrame(); renderSetBar(); })()"); await pg.wait_for_function("mapReadyAt(SETM.to)", timeout=30000); await pg.evaluate("TRWC.key = null; renderSetBar()"); bar = await pg.evaluate(BAR); av = await pg.evaluate("(() => { const g = document.querySelector('[data-sb=go]'); g.click(); return g.classList.contains('off') && !S.boat.slep; })()")
    print(ok('Dypere enn 1000 m' in bar and av), 'linja ut over egga: nei med grunnen, og «Sett ut» gjør ingenting', bar.split('\n'), flush=True)
    # the end moved to where the chart is not in yet: the bar says so and does not stop, and puts itself right when the chart comes (Codex on #984, 23.12.2026)
    v = await pg.evaluate("""(async () => { const p = S.boat.pos, near = new Set(mapSimPacks(p, 0.5)), o = {}, say = q => { try { setAim(q); return document.querySelector('#setBar').innerText; } catch (e){ return 'FEIL ' + e.message; } };
        o.far = say({x:p.x - 900, y:p.y - 300}); let end = null, pk = []; for (let i = 0; i < 24 && !pk.length; i++){ const a = i * Math.PI / 12; end = {x:p.x + Math.sin(a) * 24, y:p.y - Math.cos(a) * 24}; pk = mapSimPacks(end, 0).filter(x => x.buf && !near.has(x)); }
        const fetch0 = mapFetch, ids = pk.map(x => x.file); let slipp; const vent = new Promise(r => slipp = r); mapFetch = async (x, ...a) => { if (ids.includes(x.file)) await vent; return fetch0(x, ...a); };
        await Promise.all(pk.map(mapDrop)); o.n = pk.length; o.wait = say(end); mapFetch = fetch0; slipp(); await mapNeed(end, 0.5); await new Promise(r => setTimeout(r, 2500)); o.after = document.querySelector('#setBar').innerText; return o; })()""")
    print(ok('For langt' in v['far']), 'enden trukket langt ut i hav der kartet ikke er lastet: linja sier at det er for langt', v['far'].split('\n'), flush=True)
    print(ok(v['n'] > 0 and 'Kartet er ikke lastet' in v['wait']), 'enden der kartet ikke er lastet ennå: linja sier det, og stopper ikke', v['n'], v['wait'].split('\n'), flush=True)
    print(ok('Kartet er ikke lastet' not in v['after'] and 'm dyp' in v['after'] and '––' not in v['after']), '… og retter seg selv når kartet er lastet', v['after'].split('\n'), flush=True)
    await pg.evaluate("SETM.to = trwAim(); renderSetBar()"); bar = await pg.evaluate(BAR); await pg.evaluate("document.querySelector('[data-sb=go]').click()"); s = await pg.evaluate("S.boat.slep && [S.boat.slep.st, S.boat.status, document.body.classList.contains('setmode')]")
    print(ok(s == ['skyt', 'fishing', False] and 'nautiske mil' in bar), 'forslaget langs egga går: slepet er i gang med ett trykk', s, bar.split('\n')[0], flush=True)
    await pg.evaluate("(() => { for (let i = 0; i < 100; i++) step(); refreshAll(); renderActs(); })()"); kn = await pg.evaluate(KNAPP); st = await pg.evaluate("[S.boat.slep && S.boat.slep.st, trwText()[0]]")
    print(ok('Hal trålen' in kn and 'Sett ut trålen' not in kn and st[0] == 'slep' and st[1].startswith('Sleper på')), 'under slepet: «Hal trålen», og hva hun gjør', st, kn, flush=True)
    v = await pg.evaluate("(() => { [...document.querySelectorAll('.dk-b')].find(x => x.innerText.startsWith('Hal trålen')).click(); const st = S.boat.slep.st; let i = 0; while (S.boat.slep && i++ < 200) step(); refreshAll(); return {st, i, kg:S.boat.slepL && S.boat.slepL.kg, kort:trwCard()}; })()")
    print(ok(v['st'] == 'hal' and 20 < v['i'] < 150 and v['kg'] > 0 and 'Siste hal' in v['kort'] and 'Under minstemålet' in v['kort']), '«Hal» tar den inn, og siste hal står i Om bord', {'min': v['i'], 'kg': v['kg']}, flush=True)
    # the gear shop: the spares for the trawler, and not a word of them to another boat (whose shop opens as before)
    v = await pg.evaluate("""(() => { const b = S.boat, q = portById('botnhamn'), o = {}; b.status = 'port'; b.port = 'botnhamn'; b.pos = {x:q.p.x, y:q.p.y};
        for (const t of ['bunntral', 'sjark']){ b.type = t; applyVessel(); PHONE.open('utstyrb'); const h = document.getElementById('drawerBody').innerHTML; o[t] = [h.includes('Reservetrål'), h.includes('Reservedører'), h.includes('Drivanker')]; } PHONE.close && PHONE.close(); return o; })()""")
    print(ok(v == {'bunntral': [True, True, True], 'sjark': [False, False, True]}), 'utstyrsbutikken: reservetrål og reservedører til tråleren, og de andre båtene ser dem ikke', v, flush=True)
    await ctx.close(); print(ok(not errs), 'ingen sidefeil', errs[:3], flush=True)


async def gammel(br, old, navn, spill):
    e1 = []; r, raw = await lag(br, 60, e1); ctx, pg = await aapne(br, old, raw, e1, False); o = await ferdig(pg); kjent = await pg.evaluate("typeof trwStart"); feil = await pg.evaluate(FAILED)
    # play on there: `spill` game minutes, on the old edition's own step
    q = await pg.evaluate("(n => { TAB.held = true; for (let i = 0; i < n; i++) step(); S.t = worldT(); save(); return {k:S.boat.slep, st:S.boat.status, type:S.boat.type, raw:%s}; })(%d)" % (RAW, spill)); await ctx.close()
    ctx, pg = await aapne(br, W, q['raw'], e1); n = await ferdig(pg)
    print(ok(kjent == 'undefined' and not feil and o['k'] and q['k'] and q['type'] == 'bunntral'), 'utgaven før åpner lagringen midt i slepet, og slepet står urørt i lagringen etter ' + navn, {'status': q['st']}, flush=True)
    if not spill:
        k = n['k'] or {}; print(ok(k and n['st'] == 'fishing'), 'åpnet i den nye igjen: slepet fortsetter', {'st': k.get('st'), 'f': k.get('f')}, flush=True)
        v = await pg.evaluate("(() => { TAB.held = true; let i = 0; for (; i < 600 && S.boat.slep; i++) step(); return {i, l:S.boat.slepL}; })()"); print(ok(v['l'] and v['l']['kg'] > 0 and v['i'] < 450), '… og blir ferdig med fangst', {'min': v['i'], 'kg': v['l'] and v['l']['kg']}, flush=True)
    else:   # (the next minute of the clock sees that she is not at it any more)
        n = await pg.evaluate("(() => { TAB.held = true; step(); return %s; })()" % SEE); print(ok(not n['k'] and n['st'] != 'fishing' and any('avbrutt' in x for x in n['ops'])), 'var fisket ferdig i utgaven før, er slepet avbrutt i den nye, og dekksdagboka sier det', {'status': n['st'], 'logg': n['ops'][:2]}, flush=True)
    print(ok(not e1), 'ingen sidefeil på veien', e1[:3], flush=True); await ctx.close()


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); jobs = [lukket(br), skjerm(br)] if not os.environ.get('KYST_TRAL_ONE') else [skjerm(br)]
        if OLD:
            srv = _Srv(('127.0.0.1', 0), functools.partial(_Quiet, directory=OLD)); threading.Thread(target=srv.serve_forever, daemon=True).start()
            old = W.replace(BASE, 'http://127.0.0.1:%d/' % srv.server_port); jobs += [gammel(br, old, 'en time', 0), gammel(br, old, 'elleve timer', 600)]
        await asyncio.gather(*jobs); await br.close()
asyncio.run(main())
