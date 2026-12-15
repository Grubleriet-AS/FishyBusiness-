"""Setting line (tilbakemelding #1315): while the line is set (HUD «Setter line 0/12»), Om bord › Mannskap og drift said the crew stood at
«Haling» and the queue line «haling 0/12». The station is the same (core/13-work.js workAssign: the same people at the hauler pay the
gear out, roles 'sett' and 'lang'), but the chip, the queue line and the station's sheet name the work being done: «Setting» while she sets,
«Haling» while she hauls. Without 3D. Prints OK or FEIL."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:500])
    if not c: bad.append(msg)

# a sjark at sea with two hands, the line going out (op 'set', 0 of 12), Om bord › Mannskap og drift open
SETUP = """(([op, lang]) => { const b = S.boat, hp = portById('husoy'); S.tut = 0; S.lang = lang; S.me = S.cur; b.type = 'sjark'; applyVessel();
  S.crew = []; for (let i = 0; i < 2; i++){ const c = Object.assign(genCrew(), {bi:false, biDays:null, off:false, fatigue:20, morale:62, traits:[], age:35, yrs:10, homePort:'husoy', home:'Husøy', hiredT:S.t - 30 * 1440});
    for (const k in c.attr) c.attr[k] = 3; for (const k in c.gear) c.gear[k] = 3; delete c.opp; delete c.mate; delete c.sk; c.known = [true, true]; S.crew.push(c); }
  S.crew.forEach(c => crewLife(c)); S.cevt = null; S.myPost = null; S.jobs = []; S.hold = [];
  b.status = 'fishing'; b.port = null; b.pos = {x:hp.p.x - 2, y:hp.p.y - 3}; b.deckStop = false; S.plan = null; S.ops = null;
  b.gop = {op, kind:'line', s:{}, n:12, done:0, prog:0, a:b.pos, b:b.pos, fishAfter:0, hooksPer:0, auto:false};
  S.t = Math.floor(S.t / 1440) * 1440 + 1440 + 10 * 60; refreshAll(); DOCK.open('arbeid');
  const d = document.getElementById('drawerBody'), chips = [...d.querySelectorAll('.wk-dk')].map(e => e.textContent), card = [...d.querySelectorAll('.ph-card')].find(e => e.querySelector('.wk-dks'));
  const wait = card ? [...card.querySelectorAll('.ph-note')].map(e => e.textContent).find(t => /^(Venter|Waiting)/.test(t)) || '' : '';
  const st = workAssign().filter(p => p.st === 'haling').map(p => p.role); b.gop = null; return {chips, wait, st}; })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 800, 'height': 1280}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
        r = await pg.evaluate(SETUP, ['set', 'no'])
        check(r['st'] and set(r['st']) <= {'sett', 'lang'}, 'setting: those at the hauler pay the line out (roles sett/lang)', r)
        check(any(c.startswith('Setting') for c in r['chips']) and not any(c.startswith('Haling') for c in r['chips']), 'setting: the chip in «På dekk nå» says «Setting», not «Haling»', r)
        check('setting 0/12' in r['wait'] and 'haling' not in r['wait'], 'setting: the queue line says «setting 0/12», not «haling 0/12»', r)
        r = await pg.evaluate(SETUP, ['set', 'en'])
        check(any(c.startswith('Set') for c in r['chips']) and 'set 0/12' in r['wait'].lower() and 'haul' not in r['wait'].lower(), 'setting (en): «Set» on the chip and in the queue line', r)
        r = await pg.evaluate(SETUP, ['haul', 'no'])
        check(any(c.startswith('Haling') for c in r['chips']) and 'haling 0/12' in r['wait'], 'hauling: the chip and the queue line still say «Haling»', r)
        check(errs == [], 'sidefeil ' + json.dumps(errs[:3]), errs)
        await br.close()
    print('FERDIG', 'FEIL' if bad else 'OK', len(bad))

asyncio.run(main())
