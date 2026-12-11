"""The VHF's microphone refused (klynge:806cc138; ui/10y-vhf-audio.js): a player who says no to the microphone (or whose browser
settings say no, NotAllowedError, iOS) is not a fault in the game and is not sent to the error log; the press starts no over, as before.
A microphone that fails for another reason (NotReadableError: the phone's microphone busy) is still caught as a fault.
Prints OK or FEIL per check."""
from _env import boot
import asyncio
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

# the error trap's hand-off taken over for the check: what it would send to the cloud, kept here
TRY = """(async (name) => {
  const T = window.DSB_ERRTRAP, to0 = T.to, got = [];
  T.to = (msg, src, stack, kind) => got.push([String(msg), src, kind]);
  const g = navigator.mediaDevices.getUserMedia;
  navigator.mediaDevices.getUserMedia = () => Promise.reject(new DOMException('The request is not allowed', name));
  let r = null; try { r = await VHFA.ptt(true); } finally { navigator.mediaDevices.getUserMedia = g; T.to = to0; }
  return {r, tx:VHFA.state.tx, mic:VHFA.state.mic, got:got.filter(e => /vhf mic/.test(e[0]))};
})"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        t = await pg.evaluate(TRY, 'NotAllowedError')
        print(ok(t['r'] is False and not t['tx'] and not t['mic']), 'nektes mikrofonen, starter ingen sending', t)
        print(ok(not t['got']), 'et nei til mikrofonen går ikke til feillista', t['got'])
        t = await pg.evaluate(TRY, 'NotReadableError')
        print(ok(t['r'] is False and len(t['got']) == 1 and t['got'][0][2] == 'warn'), 'en mikrofon som feiler av en annen grunn, fanges fortsatt', t['got'])
        print('sidefeil', errs)
        await br.close()

asyncio.run(main())
