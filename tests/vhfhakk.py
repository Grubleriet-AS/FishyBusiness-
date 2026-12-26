"""The VHF's talk whole while the game is drawn (tilbakemelding #1746; ui/10y-vhf-audio.js): the microphone's blocks are taken on the
page's main thread, which the 3D view keeps busy 30-50 ms at a time on many machines. A block not taken before the next is full is
written over: as many frames were sent as before, but the voice in them was torn. The browser's stand-in microphone plays a 1 kHz tone;
the button is held while the main thread is kept busy, and the sound in the frames sent is looked at 10 ms at a time: a tone that is
whole keeps its phase from piece to piece, a torn one jumps. The busy times are the test's own, so no 3D view is drawn (no3d): a test in
none of tests/run.py's lists runs with it, and the test machine's software renderer held the page for a second or more at a time, far past
the 30-50 ms meant here (red in the gate 23.12.2026, with the main thread «0 ms» busy as well). Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, math, os, struct, wave
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'


def tone_wav(path, hz=1000, secs=4, rate=48000):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b''.join(struct.pack('<h', int(12000 * math.sin(2 * math.pi * hz * i / rate))) for i in range(int(secs * rate))))


# ADPCM, so the sound can be read straight from the frames sent (80 samples at 8 kHz are 10 ms, ten whole periods of the tone)
SEND = """async busy => { const raw = [], wait = ms => new Promise(r => setTimeout(r, ms)); VHFA.loop = false;
  VHFA.sendTo = b => { if (b[1] === 2 && b.length > 6) raw.push(b.slice(6)); };
  await VHFA.ptt(true, 2); await wait(400); raw.length = 0; const t0 = performance.now();
  while (performance.now() - t0 < 3000){ const a = performance.now(); while (performance.now() - a < busy); await wait(4); }
  await VHFA.ptt(false); VHFA.sendTo = null;
  const x = []; for (const b of raw) for (const v of VHFA.test.adpcmDec(b)) x.push(v);
  const M = 80, end = x.length - VHFA.test.frameBytes, ph = [];   // (without the last frame, filled with silence)
  for (let o = 0; o + M <= end; o += M){ let c = 0, s = 0; for (let i = 0; i < M; i++){ c += x[o + i] * Math.cos(2 * Math.PI * i / 8); s += x[o + i] * Math.sin(2 * Math.PI * i / 8); } ph.push(Math.atan2(s, c)); }
  let jumps = 0; for (let i = 1; i < ph.length; i++){ const d = ph[i] - ph[i - 1]; if (Math.abs(Math.atan2(Math.sin(d), Math.cos(d))) > 0.3) jumps++; }
  return {frames:raw.length, pieces:ph.length, jumps}; }"""


async def main():
    wav = os.path.join(OUT, 'vhf-hakk.wav'); tone_wav(wav)
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-audio-capture=' + wav,
                                           '--autoplay-policy=no-user-gesture-required'])
        pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d'))
        # (up to three jumps in three seconds are let through: the stand-in's own file starts over, and the machine the test runs on may stall)
        for busy in (0, 30, 50):
            t = await pg.evaluate(SEND, busy)
            print(ok(t['pieces'] > 200 and t['jumps'] <= 3), 'hovedtråden opptatt %d ms om gangen: stemmen som sendes, er hel' % busy, t)
        print(ok(errs == []), 'sidefeil', errs)
        await br.close()

asyncio.run(main())
