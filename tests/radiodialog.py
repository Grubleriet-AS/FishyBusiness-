"""The coast radio's message waits while a dialog is up (tilbakemelding #1997; ui/10-rod-acts.js hooks.onRadio): it stood 15 s over the
gift's text at the start and could not be closed. By a dialog already open, one opened over the message, a message kept behind a short
note, and one from the loading screen's queue: the dialog's text is free, and the message comes when the dialog is closed. A toast of
the dialog's own still shows over it. Chart only, no 3D; a narrow phone and both tablet formats."""
import asyncio
from playwright.async_api import async_playwright
from _env import *
def check(ok, msg, got=None): print(('OK   ' if ok else 'FEIL ') + msg + ('' if ok else '  ' + str(got)), flush=True)
NO = 'Kuling på kysten i kveld. Stiv kuling utenfor grunnlinja, sjøen bygger seg opp til fire meter. Små båter bør ligge i havn til i morgen.'
ST = """() => { const e = document.getElementById('toast'), m = document.getElementById('modal'), r = e.getBoundingClientRect(), b = m.querySelector('.box'), q = b && !m.hidden ? b.getBoundingClientRect() : null;
  return {on:e.classList.contains('on'), radio:e.textContent.includes('Kystradio'), text:e.textContent.slice(0, 40), modal:!m.hidden, over:!!q && e.classList.contains('on') && r.left < q.right && r.right > q.left && r.top < q.bottom && r.bottom > q.top}; }"""
# (a window as the gift's, without the message to the inbox shopThanks sends with it: that one's toast is another)
GAVE = """() => modal('<div class="ob shoprc"><h2>En gave fra Det Store Blå</h2><p>Vi har gitt deg dette, og det er levert i spillet:</p><p class="shoprc-it"><b>Haill</b><br>En haill ligger om bord. Den gir dobbel fangst i redskapet i fire timer.</p><p class="note">Bekreftelsen ligger også i Meldinger.</p><div class="btns"><button class="btn p" data-close>Fint!</button></div></div>')"""
CLOSE = "() => document.querySelector('#modal [data-close]').click()"
WAIT = "() => !document.getElementById('modal').hidden && !!document.querySelector('.shoprc')"
RESET = "() => { document.getElementById('modal').hidden = true; toastClear(); }"
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); errs = []
        for w, h in ((360, 740), (800, 1280), (1280, 800)):
            t = f'{w}x{h}: '
            pg = await (await br.new_context(viewport={'width': w, 'height': h})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script("addEventListener('DOMContentLoaded', () => { JUL.off = true; })")
            await boot(pg)
            await pg.evaluate("() => { S.lang = 'no'; }"); await pg.evaluate(RESET); await pg.wait_for_timeout(300)
            # 1 no dialog: heard at once, as before
            await pg.evaluate("no => radio(no, no)", NO); await pg.wait_for_timeout(300)
            s = await pg.evaluate(ST); check(s['on'] and s['radio'], t + 'without a dialog the message shows at once', s)
            # 2 the gift opens over the message
            await pg.evaluate(GAVE); await pg.wait_for_function(WAIT); await pg.wait_for_timeout(300)
            s = await pg.evaluate(ST); check(s['modal'] and not s['on'], t + 'a dialog opened over the message is free of it', s)
            await pg.screenshot(path=f'radiodialog-{w}.jpg', type='jpeg', quality=70)
            await pg.evaluate(CLOSE); await pg.wait_for_timeout(300)
            s = await pg.evaluate(ST); check(s['on'] and s['radio'], t + 'the message comes when the dialog is closed', s)
            await pg.evaluate(RESET); await pg.wait_for_timeout(100)
            # 3 the message comes while the gift is up, and a note of the dialog's own shows
            await pg.evaluate(GAVE); await pg.wait_for_function(WAIT); await pg.evaluate("no => radio(no, no)", NO); await pg.wait_for_timeout(300)
            s = await pg.evaluate(ST); check(s['modal'] and not s['on'], t + 'a message sent while a dialog is up waits', s)
            await pg.evaluate("() => toast('Sjekk nettet')"); await pg.wait_for_timeout(200)
            s = await pg.evaluate(ST); check(s['on'] and not s['radio'], t + 'another toast still shows over the dialog', s)
            await pg.wait_for_timeout(2900); s = await pg.evaluate(ST); check(not s['on'], t + 'the message does not come back after it', s)
            await pg.evaluate(CLOSE); await pg.wait_for_timeout(300)
            s = await pg.evaluate(ST); check(s['on'] and s['radio'], t + 'it comes when the dialog is closed', s)
            # 4 kept behind a short note when the dialog opens
            await pg.evaluate(RESET); await pg.evaluate("no => { radio(no, no); toast('Kort beskjed'); modal('<p>Dialog</p><button data-close>OK</button>'); }", NO); await pg.wait_for_timeout(3000)
            s = await pg.evaluate(ST); check(s['modal'] and not s['on'], t + 'a message kept behind a short note waits too', s)
            await pg.evaluate(CLOSE); await pg.wait_for_timeout(200); await pg.evaluate(RESET); await pg.wait_for_timeout(100)
            # 5 the start: sent under the loading screen, the gift up when it goes
            await pg.evaluate("no => { document.body.classList.add('booting'); radio(no, no); modal('<p>Gave</p><button data-close>OK</button>'); loaderGone(); }", NO); await pg.wait_for_timeout(1200)
            s = await pg.evaluate(ST); check(s['modal'] and not s['on'], t + 'a message from the loading screen waits for the dialog', s)
            await pg.evaluate(CLOSE); await pg.wait_for_timeout(300)
            s = await pg.evaluate(ST); check(s['on'] and s['radio'], t + 'and comes after it', s)
            await pg.context.close()
        await br.close(); print(errs)
asyncio.run(main())
