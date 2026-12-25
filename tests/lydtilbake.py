"""The sound comes back after the phone took it (ui/10e-sound.js; tilbakemelding #1735, 23.12.2026, an iPhone with the game on its home
screen). WebKit can hand the page back a context that says «running» while its clock stands still, or one whose resume() never answers:
neither can happen in Chromium, so the test lays the same behaviour on the game's own context. Expected: a clock that stands is put
right by a suspend and a resume; one that will not be put right, and one that never answers a tap, is replaced by a new one at a tap,
with the layers, the music and the VHF's talk in it; a healthy context is left alone through a stalled main thread and a pause, and a
second tap straight after the first does not replace it. It does not prove what Safari does. Prints OK or FEIL."""
from _env import boot, GAME_TUT
import asyncio
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra != '' else ''))


# lays a fault on the context: the clock stands (heal: until it has been suspended and resumed), or the state is stuck and resume hangs
FAULT = """([kind, heal]) => { const a = window.__A = SND.ac, P = BaseAudioContext.prototype, A = AudioContext.prototype;
  const T = Object.getOwnPropertyDescriptor(P, 'currentTime').get, t0 = T.call(a), n = window.__N = {sus:0, res:0}; let bad = true;
  if (kind === 'clock'){ Object.defineProperty(a, 'currentTime', {configurable:true, get(){ return bad ? t0 : T.call(a); }});
    a.suspend = () => { n.sus++; return A.suspend.call(a); };
    a.resume = () => { n.res++; if (heal) bad = false; return A.resume.call(a); }; }
  else { Object.defineProperty(a, 'state', {configurable:true, get(){ return 'interrupted'; }}); a.resume = () => { n.res++; return new Promise(() => {}); }; } }"""
# one spoken frame (ADPCM) into the VHF: is it played from the game's context as it is now?
TALK = """n => { const P = BaseAudioContext.prototype, o = P.createBufferSource; let c = null; P.createBufferSource = function (){ c = this; return o.call(this); };
  try { const b = new Uint8Array(6 + 3 + VHFA.test.frameBytes / 2); b[0] = 0x56; b[1] = 2; b[5] = n; VHFA.recv(b, 'syn', 0); } finally { P.createBufferSource = o; } return c === SND.ac; }"""
# how it stands: the same context as the one the fault was laid on?, its state, whether its clock moves, and whether the music is in it
HOW = """async () => { const a = SND.ac, t = a.currentTime; await new Promise(r => setTimeout(r, 500));
  return {same:a === window.__A, st:a.state, moves:a.currentTime > t, n:window.__N, mus:!!SND.MUS.out && SND.MUS.out.context === a, old:window.__A.state}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 760})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME_TUT + ',vis1#notut,no3d')
        await pg.wait_for_function("SIMREADY && S.boat.status === 'port'", timeout=60000)
        tap = lambda: pg.evaluate("document.body.dispatchEvent(new Event('touchend', {bubbles:true}))")
        await pg.mouse.click(600, 380); await pg.wait_for_timeout(500)

        talk = [await pg.evaluate(TALK, 1)]
        # healthy: a stalled main thread, a pause and two quick taps
        await pg.evaluate("(() => { const a = window.__A = SND.ac, s = a.suspend; window.__N = {sus:0}; a.suspend = function (){ window.__N.sus++; return s.call(a); }; })()")
        await pg.evaluate("(() => { const t = performance.now(); while (performance.now() - t < 2500){} })()"); await pg.wait_for_timeout(2500)
        await pg.evaluate("AudioContext.prototype.suspend.call(SND.ac)"); await pg.wait_for_timeout(2500); await tap(); await tap(); await pg.wait_for_timeout(500)
        h = await pg.evaluate(HOW)
        check(h['same'] and h['moves'] and h['n']['sus'] == 0, 'en frisk lyd røres ikke av en stopp i hovedtråden, en pause og to raske trykk', h)

        await pg.evaluate("delete SND.ac.suspend"); await pg.evaluate(FAULT, ['clock', True]); await pg.wait_for_timeout(4000); h = await pg.evaluate(HOW)
        check(h['same'] and h['moves'] and h['st'] == 'running' and h['n']['sus'] == 1, 'en lydklokke som står mens lyden sier den går, settes i gang igjen av seg selv', h)

        await pg.evaluate(FAULT, ['clock', False]); await pg.wait_for_timeout(5000); await tap(); await pg.wait_for_timeout(700); h = await pg.evaluate(HOW)
        check(not h['same'] and h['moves'] and h['st'] == 'running' and h['mus'] and h['old'] == 'closed', 'hjelper ikke det, bygges lyden på nytt ved neste trykk, med musikken', h)

        # (the ten seconds between two new ones)
        talk.append(await pg.evaluate(TALK, 2)); await pg.wait_for_timeout(10000)
        await pg.evaluate(FAULT, ['state', False]); await tap(); await pg.wait_for_timeout(300); await tap(); await pg.wait_for_timeout(300); q = await pg.evaluate("SND.ac === window.__A")
        await pg.wait_for_timeout(2500); await tap(); await pg.wait_for_timeout(700); h = await pg.evaluate(HOW)
        check(q and not h['same'] and h['moves'] and h['st'] == 'running' and h['mus'], 'svarer lyden ikke på trykkene på to sekunder, bygges den på nytt (ikke før)', h)
        talk.append(await pg.evaluate(TALK, 3))
        check(all(talk), 'VHF-talen spilles fra den nye lyden, også når den gamle aldri melder seg lukket', talk)
        print('errors:', errs[:5])
        await b.close()


asyncio.run(main())
