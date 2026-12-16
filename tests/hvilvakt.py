"""Tilbakemelding #1379: «Hvil» on a crew member at sea on a sjark with a bunk free said «ingen ledig køye nå». The rest on order waits
on deck there because nobody else aboard is awake (you in your bunk, asleep, or ashore; core/04-crew.js bunkCtx), and the message must
say that, not that the bunks are full. The toast after the tap (ui/05b-work.js wk-rest) and the line on the crew card, on the plastsjark (two berths): one hand with
you in the bunk or asleep (a bunk free, nobody else awake), two hands with you in the bunk (the bunks full: the old message is right),
and one hand with you up (to the bunk). Without 3D, one format (no layout change). Prints OK or FEIL."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:500])
    if not c: bad.append(msg)

# the plastsjark at sea fishing, n hands at 60; me: 'up', 'koye' (you resting in your bunk) or 'sove' (you asleep). Orders a rest for each
# hand in turn by the button's own action and returns the toasts and where each one is
RUN = """(([n, me]) => { const b = S.boat, hp = portById('husoy'); S.tut = 0; S.lang = 'no'; S.me = S.cur; b.type = 'plastsjark'; applyVessel();
  S.crew = []; for (let i = 0; i < n; i++){ const c = Object.assign(genCrew(), {bi:false, biDays:null, off:false, fatigue:60, morale:62, traits:[], age:35, yrs:10, homePort:'husoy', home:'Husøy', hiredT:S.t - 30 * 1440});
    for (const k in c.attr) c.attr[k] = 3; for (const k in c.gear) c.gear[k] = 3; delete c.opp; delete c.mate; delete c.sk; c.known = [true, true]; S.crew.push(c); }
  S.cevt = null; S.myPost = null; S.jobs = []; b.status = 'fishing'; b.port = null; b.pos = {x:hp.p.x - 2, y:hp.p.y - 3}; b.gop = null; b.anch = false; S.plan = null; S.ops = null;
  S.rest = me === 'koye' ? {w:'koye', t0:S.t} : null; S.sleep = me === 'sove' ? {until:S.t + 600} : null; toast._keep = null;
  const out = []; for (const c of S.crew){ WORK.act('wk-rest', {id:c.id}); out.push({toast:document.getElementById('toast').textContent, bunk:c.bunk || null}); }
  refreshAll(); DOCK.open('arbeid'); const rows = {}; for (const e of document.querySelectorAll('#drawerBody .wk-p')){ const nm = e.querySelector('.wk-name[data-id]'); if (nm) rows[nm.dataset.id] = (e.querySelector('.wk-now') || {}).textContent || ''; }
  out.forEach((o, i) => o.row = rows[S.crew[i].id] || ''); S.rest = null; S.sleep = null; return out; })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 1280, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
        for me in ('koye', 'sove'):
            r = await pg.evaluate(RUN, [1, me])
            check(r[0]['bunk'] is None and 'ledig køye' not in r[0]['toast'] and 'våken' in r[0]['toast'], 'én om bord, du %s: en køye er ledig, men noen må være våken, og meldingen sier det' % me, r)
            check('ledig køye' not in r[0]['row'] and 'våken' in r[0]['row'], 'én om bord, du %s: linja på kortet sier det samme' % me, r)
        r = await pg.evaluate(RUN, [2, 'koye'])
        check(r[0]['bunk'] == 'ord' and r[1]['bunk'] is None and 'ingen ledig køye' in r[1]['toast'] and 'ingen ledig køye' in r[1]['row'], 'to om bord, du i køya: den første i den andre køya, den andre får «ingen ledig køye»', r)
        r = await pg.evaluate(RUN, [1, 'up'])
        check(r[0]['bunk'] == 'ord' and 'går til køya' in r[0]['toast'], 'én om bord, du oppe: han går til køya', r)
        check(errs == [], 'sidefeil []', errs)
        await br.close()
    print('FEIL: %d' % len(bad) if bad else 'OK alt')

asyncio.run(main())
