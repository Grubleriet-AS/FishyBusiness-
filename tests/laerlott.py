"""The share of an ordinary apprentice in the crew exchange (tilbakemelding #1720): it is the agreement's (§ 24.4, apprLot), so the card has
no «Forhandle ned», the card, the hire button, the log and the working agreement say the same share, also for one bargained down in a save
from before; an experienced hand can still be bargained with, and signs on at what was agreed. Without 3D. Prints OK or FEIL."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:500])

SETUP = """(() => { const b = S.boat, q = portById('husoy'); S.tut = 0; S.cash = 1e6; S.lang = 'no'; b.type = 'sjark'; applyVessel(); b.status = 'port'; b.port = 'husoy'; b.pos = {x:q.p.x, y:q.p.y}; b.v = 0; S.plan = null;
  const mk = (id, erf, yrs, ask) => { const c = genCrew(); Object.assign(c, {id, bi:false, yrs, traits:['laerevillig'], until:S.t + 5 * 1440}); c.attr.erf = erf; delete c.lv; crewDerive(c); c.ask = c.share = ask; return c; };
  // a fresh apprentice in his third year, one bargained down to 0.65 before the fix, and an experienced hand
  const old = mk('old', 1, 5, 0.65); old.neg = true; S.crew = []; S.bors = {pool:[mk('ny', 1, 5, 0.75), old, mk('erf', 3, 12, 1)], day:Math.floor((S.t / 60 + 6) / 24)}; PHONE.open('bors');
  return S.bors.pool.slice(0, 3).map(c => c.lv); })()"""
CARD = """id => { const h = document.querySelector('[data-pa=bhire][data-id="' + id + '"]'); return {hire:h && h.innerText, dis:h && h.disabled, card:h && h.closest('.ph-card').innerText, neg:!!document.querySelector('[data-pa=bneg][data-id="' + id + '"]')}; }"""
HIRE = """id => { const n = S.log.length; document.querySelector('[data-pa=bhire][data-id="' + id + '"]').click(); const l = S.log.slice(n).map(x => x.no).join(' | '); return {log:l, on:!!crewById(id)}; }"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
        lv = await pg.evaluate(SETUP); await pg.wait_for_timeout(400)
        check(lv == ['lærling', 'lærling', 'erfaren'], 'two apprentices and an experienced hand in the exchange', lv)
        ny, old, erf = [await pg.evaluate(CARD, i) for i in ('ny', 'old', 'erf')]
        check(ny['hire'] and '0,75 lott' in ny['hire'] and not ny['neg'], 'an apprentice: 0,75 on the button, and no bargaining over the agreement\'s share', ny)
        check(old['hire'] and '0,75 lott' in old['hire'] and '0,65' not in old['card'], 'an apprentice bargained down in an old save: the card and the button say 0,75', old)
        check(erf['neg'] and '1 lott' in erf['hire'], 'an experienced hand can still be bargained with', erf)
        r = await pg.evaluate("""() => { const r0 = Math.random; Math.random = () => 0; const b = document.querySelector('[data-pa=bneg][data-id="erf"]'); if (b) b.click(); Math.random = r0; const c = S.bors.pool.find(x => x.id === 'erf'); return c && c.ask; }""")
        await pg.wait_for_timeout(200); h = await pg.evaluate(HIRE, 'erf')
        check(r == 0.9 and h['on'] and '0,9 lott' in h['log'], 'the hand signs on at the 0,9 agreed', [r, h])
        await pg.evaluate("S.crew = []; PHONE.render()"); await pg.wait_for_timeout(200); h = await pg.evaluate(HIRE, 'old')
        await pg.evaluate("PHONE.open('mannskap')"); await pg.wait_for_timeout(400)
        a = await pg.evaluate("[...document.querySelectorAll('.crewc, .ph-card')].map(e => e.innerText).join(' | ')")
        check(h['on'] and '0,75 lott' in h['log'] and '0,75 lott' in a and '0,65' not in h['log'] + a, 'the log and the working agreement say the same 0,75', [h, a[:300]])
        print('sidefeil', errs); await br.close()

asyncio.run(main())
