"""The VHF's talk, the sound (steg 207, VHF1; ui/10y-vhf-audio.js, docs/planer/vhf-tale.md V1): after the start nothing of it is made
(no microphone, no context, no chain, no panel); IMA ADPCM gives a 1 kHz tone back with a good signal to noise; an Opus frame is under
160 bytes and a tone sent through Opus and the receiving side comes back at 1 kHz; the VHF's sound lets 1 kHz through and takes away
6 kHz, and its hiss grows with the distance; with the browser's stand-in microphone playing a 1 kHz tone, holding the button sends
frames of 60 ms (about 16 a second), the echo plays them back at 1 kHz, nothing is sent after the release, and the over ends with its
end frame; the same with ADPCM; a release while the microphone is being asked for starts no over; the microphone is let go 20 s after
the last release; the test panel (#vhfekko) has a button of at least 48 px; while the relay asks for ADPCM too (V3), an Opus over sends a frame of
each codec per 60 ms with the same over's number, each codec's frames in order, and only Opus when the ask is taken back. Prints the measures (the time from the press to the first frame
and to the sound, the time a frame costs, the bit rate) and OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, math, os, struct, wave
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'


def tone_wav(path, hz=1000, secs=4, rate=48000):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b''.join(struct.pack('<h', int(12000 * math.sin(2 * math.pi * hz * i / rate))) for i in range(int(secs * rate))))


# the strength of a frequency in the decoded sound at its rate (Goertzel; Opus decodes to 48 kHz, ADPCM to 8 kHz), against two that are not in the tone
GOERTZEL = """(f, list, rate) => { const x = []; for (const a of list) for (const v of a) x.push(v); const N = x.length;
  const g = hz => { const k = 2 * Math.cos(2 * Math.PI * hz / rate); let s1 = 0, s2 = 0; for (let i = 0; i < N; i++){ const s = x[i] + k * s1 - s2; s2 = s1; s1 = s; }
    return Math.sqrt(s1 * s1 + s2 * s2 - k * s1 * s2) / Math.max(1, N); };
  return {n:N, f:g(f), lo:g(f / 2), hi:g(f * 1.7)}; }"""


async def main():
    wav = os.path.join(OUT, 'vhf-tone.wav'); tone_wav(wav)
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-audio-capture=' + wav,
                                           '--autoplay-policy=no-user-gesture-required'])
        pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        st = await pg.evaluate("typeof VHFA === 'undefined' ? null : Object.assign({panel:!!document.getElementById('vhfTest')}, VHFA.state)")
        print(ok(st is not None and not any(st.values())), 'etter oppstarten er ingenting av talen laget (mikrofon, kontekst, koder, lydkjede, panel)', st)
        if st is None:
            print('FEIL VHFA finnes ikke'); print('sidefeil', errs); await br.close(); return

        await pg.evaluate("VHFA.test.T.keep = true")
        # ADPCM: a 1 kHz tone at 8 kHz there and back
        rr = await pg.evaluate("""() => { const T = VHFA.test, N = T.frameBytes; let e = 0, s = 0, len = 0;
          const x = new Float32Array(N * 10); for (let i = 0; i < x.length; i++) x[i] = 0.5 * Math.sin(2 * Math.PI * 1000 * i / 8000);
          // one frame by itself (the state starts at zero), then the error after the first 40 samples, where the step has grown
          const b = T.adpcmEnc(x.subarray(0, N)); len = b.length; const y = T.adpcmDec(b);
          for (let i = 40; i < N; i++){ s += x[i] * x[i]; e += (x[i] - y[i]) * (x[i] - y[i]); }
          return {len, snr:10 * Math.log10(s / Math.max(1e-12, e))}; }""")
        print(ok(rr['len'] == 243 and rr['snr'] > 15), 'ADPCM gir tonen på 1 kHz tilbake (240 byte lyd og 3 byte tilstand per ramme)', {'byte': rr['len'], 'snr_db': round(rr['snr'], 1)})

        # Opus: a 1 kHz tone through WebCodecs, framed, and through the receiving side (VHFA.recv) back to 8 kHz
        o = await pg.evaluate("""async () => { const c = await VHFA.caps(); if (!c.opusEnc || !c.opusDec) return {caps:c};
          const frames = []; let n = 0;
          const enc = new AudioEncoder({output:ch => { const p = new Uint8Array(ch.byteLength); ch.copyTo(p); const b = new Uint8Array(6 + p.length); b[0] = 0x56; b[1] = 1; b[2] = n & 255; b[3] = n >> 8; b[4] = n === 0 ? 1 : 0; b[5] = 7; b.set(p, 6); n++; frames.push(b); }, error:e => frames.push(String(e))});
          enc.configure(VHFA.test.opusCfg()); const N = VHFA.test.frameBytes;
          for (let f = 0; f < 17; f++){ const x = new Float32Array(N); for (let i = 0; i < N; i++) x[i] = 0.5 * Math.sin(2 * Math.PI * 1000 * (f * N + i) / 8000);
            const ad = new AudioData({format:'f32', sampleRate:8000, numberOfFrames:N, numberOfChannels:1, timestamp:f * 60000, data:x}); enc.encode(ad); ad.close(); }
          await enc.flush(); enc.close();
          for (const b of frames) VHFA.recv(b, 'syn', 0);
          await new Promise(r => setTimeout(r, 600));
          return {caps:c, n:frames.length, max:Math.max(...frames.map(b => b.length)), avg:frames.reduce((a, b) => a + b.length, 0) / frames.length}; }""")
        g = await pg.evaluate("(" + GOERTZEL + ")(1000, VHFA.test.T.pcm, VHFA.test.T.rate)")
        print(ok(o.get('n', 0) >= 15 and o.get('max', 999) < 160), 'en Opus-ramme er under 160 byte (60 ms, 12 kbit/s)', {k: (round(v, 1) if isinstance(v, float) else v) for k, v in o.items()})
        print(ok(g['n'] > 6000 and g['f'] > 5 * g['lo'] and g['f'] > 5 * g['hi']), 'tonen sendt gjennom Opus og mottakssiden kommer tilbake på 1 kHz', {k: round(v, 4) for k, v in g.items()})

        # the VHF's sound, rendered offline: 1 kHz through, 6 kHz away; the hiss with the distance
        b = await pg.evaluate("""async () => { const rms = async (hz, d, amp) => { const oc = new OfflineAudioContext(1, 24000, 48000), ch = VHFA.test.chainIn(oc); VHFA.test.setDist(ch, d, 0);
            if (hz){ const o = oc.createOscillator(); o.frequency.value = hz; const g = oc.createGain(); g.gain.value = amp; o.connect(g); g.connect(ch.inG); o.start(); }
            const buf = await oc.startRendering(), x = buf.getChannelData(0); let s = 0; for (let i = 4800; i < x.length; i++) s += x[i] * x[i]; return Math.sqrt(s / (x.length - 4800)); };
          return {k1:await rms(1000, 0, 0.3), k6:await rms(6000, 0, 0.3), n0:await rms(0, 0, 0), n1:await rms(0, 1, 0)}; }""")
        print(ok(b['k6'] < 0.1 * b['k1']), 'VHF-lyden slipper 1 kHz gjennom og tar bort 6 kHz (minst 20 dB)', {k: round(v, 4) for k, v in b.items()})
        print(ok(b['n1'] > 5 * b['n0'] and b['n0'] < 0.02), 'suset vokser med avstanden (svakt nær, sterkt ved kanten)', (round(b['n0'], 4), round(b['n1'], 4)))

        # the microphone (the stand-in plays 1 kHz): hold, release, the echo
        async def over(pref, ms=1500):
            await pg.evaluate("VHFA.loop = true; VHFA.loopDist = 0; VHFA.test.T.pcm = []")
            f0 = await pg.evaluate("VHFA.stats().frames")
            okp = await pg.evaluate("VHFA.ptt(true, %d)" % pref)
            await pg.wait_for_timeout(ms)
            await pg.evaluate("VHFA.ptt(false)")
            await pg.wait_for_timeout(300); s1 = await pg.evaluate("VHFA.stats()")
            await pg.wait_for_timeout(600); s2 = await pg.evaluate("VHFA.stats()")
            gg = await pg.evaluate("(" + GOERTZEL + ")(1000, VHFA.test.T.pcm, VHFA.test.T.rate)")
            return okp, f0, s1, s2, gg
        okp, f0, s1, s2, gg = await over(0)
        n = s1['frames'] - f0
        print('måling (Opus):', {k: s1[k] for k in ('pressToFrame', 'pressToPlay', 'procMsPerFrame', 'kbps', 'maxFrame', 'late')})
        print(ok(okp and s1['codec'] == 1 and 20 <= n <= 30), 'knappen holdt i 1,5 s sender rammer på 60 ms med Opus (rundt 25 og sluttrammen)', {'rammer': n, 'kodek': s1['codec']})
        print(ok(s2['frames'] == s1['frames']), 'ingenting sendes etter at knappen er sluppet', (s1['frames'], s2['frames']))
        print(ok(gg['n'] > 8000 and gg['f'] > 5 * gg['lo'] and gg['f'] > 5 * gg['hi']), 'ekkoet spiller mikrofonens tone tilbake på 1 kHz', {k: round(v, 4) for k, v in gg.items()})
        okp, f0, s1, s2, gg = await over(2)
        print('måling (ADPCM):', {k: s1[k] for k in ('pressToFrame', 'pressToPlay', 'procMsPerFrame', 'kbps', 'maxFrame')})
        print(ok(okp and s1['codec'] == 2 and s1['adpcm'] >= 20 and gg['f'] > 5 * gg['lo']), 'det samme med ADPCM der nettleseren ikke har Opus', {'adpcm': s1['adpcm'], 'f': round(gg['f'], 4)})

        # a release while the microphone is being asked for: no over
        await pg.evaluate("VHFA.micClose()")
        t = await pg.evaluate("(async () => { const p = VHFA.ptt(true); VHFA.ptt(false); await p; await new Promise(r => setTimeout(r, 800)); return VHFA.state; })()")
        print(ok(not t['tx']), 'slipper spilleren før mikrofonen er klar, starter ingen sending', t)

        # pressed, let go and pressed again while the microphone is asked for: one microphone, one over (the control 08.12.2026 found two)
        await pg.evaluate("VHFA.micClose()")
        t = await pg.evaluate("""(async () => { let n = 0; const g = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices), tracks = [];
          navigator.mediaDevices.getUserMedia = async c => { n++; const s = await g(c); tracks.push(...s.getTracks()); return s; };
          const a = VHFA.ptt(true); VHFA.ptt(false); const b = VHFA.ptt(true); const r = [await a, await b];
          await new Promise(r => setTimeout(r, 400)); await VHFA.ptt(false); VHFA.micClose(); navigator.mediaDevices.getUserMedia = g;
          return {asked:n, res:r, live:tracks.filter(t => t.readyState === 'live').length, tx:VHFA.state.tx}; })()""")
        print(ok(t['asked'] == 1 and t['res'] == [False, True] and t['live'] == 0 and not t['tx']), 'trykk, slipp og trykk mens mikrofonen spørres gir én mikrofon og én sending, og den lukkes', t)

        # let go and pressed again at once with Opus (the encoder still flushing): each over keeps its number and its own end
        t = await pg.evaluate("""(async () => { const fr = []; VHFA.loop = false; VHFA.sendTo = b => fr.push([b[5], b[4], b[2] | (b[3] << 8)]);
          await VHFA.ptt(true); await new Promise(r => setTimeout(r, 700)); const rel = VHFA.ptt(false); await VHFA.ptt(true);
          await rel; await new Promise(r => setTimeout(r, 700)); await VHFA.ptt(false); VHFA.sendTo = null; VHFA.loop = true;
          const overs = [...new Set(fr.map(f => f[0]))], per = overs.map(o => fr.filter(f => f[0] === o));
          return {overs:overs.length, ends:per.map(p => p.filter(f => f[1] & 2).length), firsts:per.map(p => p.filter(f => f[1] & 1).length),
            lastIsEnd:per.map(p => !!(p[p.length - 1][1] & 2)), inOrder:per.every(p => p.every((f, i) => f[2] === i))}; })()""")
        print(ok(t['overs'] == 2 and t['ends'] == [1, 1] and t['firsts'] == [1, 1] and t['lastIsEnd'] == [True, True] and t['inOrder']),
              'slipp og nytt trykk med en gang: hver sending har sitt nummer, sin første ramme og sin sluttramme, i rekkefølge', t)

        # ADPCM too while the relay asks for it (steg 209, V3): the same over, one frame of each codec per 60 ms, each codec's numbers
        # rising, one first of each, one end; seen red before VHFA had it (only Opus came)
        t = await pg.evaluate("""(async () => { const run = async dual => { const fr = []; VHFA.loop = false; VHFA.adpcm = dual; VHFA.sendTo = b => fr.push([b[1], b[4], b[2] | (b[3] << 8), b[5]]);
            await VHFA.ptt(true); await new Promise(r => setTimeout(r, 1500)); await VHFA.ptt(false); await new Promise(r => setTimeout(r, 300)); VHFA.sendTo = null;
            const op = fr.filter(f => f[0] === 1 && !(f[1] & 2)), ad = fr.filter(f => f[0] === 2 && !(f[1] & 2)), up = a => a.every((f, i) => !i || f[2] > a[i - 1][2]);
            return {opus:op.length, adpcm:ad.length, overs:new Set(fr.map(f => f[3])).size, ends:fr.filter(f => f[1] & 2).length,
              firsts:[op.filter(f => f[1] & 1).length, ad.filter(f => f[1] & 1).length], inOrder:up(op) && up(ad)}; };
          const a = await run(true), b = await run(false); VHFA.adpcm = false; VHFA.loop = true; return {dual:a, single:b, caps:await VHFA.caps()}; })()""")
        d, sg = t['dual'], t['single']
        print(ok(d['opus'] >= 18 and abs(d['opus'] - d['adpcm']) <= 2 and d['overs'] == 1 and d['ends'] == 1 and d['firsts'] == [1, 1] and d['inOrder'] and sg['adpcm'] == 0 and sg['opus'] >= 18),
              'mens reléet ber om ADPCM i tillegg, sender en Opus-sending én ramme av hver per 60 ms med samme sendingsnummer; ellers bare Opus', t)

        # the page hidden while the button is held: the over ends and the microphone is let go
        t = await pg.evaluate("""(async () => { await VHFA.ptt(true); await new Promise(r => setTimeout(r, 300));
          Object.defineProperty(document, 'hidden', {configurable:true, get:() => true}); document.dispatchEvent(new Event('visibilitychange'));
          await new Promise(r => setTimeout(r, 300)); const s = VHFA.state; delete document.hidden; return s; })()""")
        print(ok(not t['tx'] and not t['mic']), 'skjules siden mens knappen holdes, slutter sendingen og mikrofonen slippes', t)

        # the microphone refused: no over, and the test panel's button says so
        t = await pg.evaluate("""(async () => { const g = navigator.mediaDevices.getUserMedia; navigator.mediaDevices.getUserMedia = () => Promise.reject(new DOMException('no', 'NotAllowedError'));
          const r = await VHFA.ptt(true); navigator.mediaDevices.getUserMedia = g; return {r, tx:VHFA.state.tx, mic:VHFA.state.mic}; })()""")
        print(ok(t['r'] is False and not t['tx'] and not t['mic']), 'nektes mikrofonen, starter ingen sending', t)

        # the microphone let go 20 s after the last release
        await pg.evaluate("VHFA.ptt(true)"); await pg.wait_for_timeout(300); await pg.evaluate("VHFA.ptt(false)")
        m1 = await pg.evaluate("VHFA.state.mic"); await pg.wait_for_timeout(21000); m2 = await pg.evaluate("VHFA.state.mic")
        print(ok(m1 and not m2), 'mikrofonen holdes åpen etter sendingen og slippes etter 20 s', (m1, m2))

        # the test panel
        await pg.evaluate("VHFA.panel()")
        h = await pg.evaluate("document.getElementById('vhfEkPtt').getBoundingClientRect().height")
        print(ok(h >= 48), 'testpanelets knapp er minst 48 px', round(h))
        await pg.screenshot(path=os.path.join(OUT, 'vhf-panel.png'))
        print(ok(errs == []), 'sidefeil', errs)
        await br.close()

asyncio.run(main())
