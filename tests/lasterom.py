"""The hold's room in the built game (Magnus 14.12.2026): gutted fish fills the hold by its gutted weight and the ice on it takes its room,
on every boat; the hold's bar under Om bord › Last and the status box's gauge show the fish and the ice as two parts, with the round weight
beside them; the orders say they count round weight. Screenshots of Om bord › Last in both formats go to tmp/ (KYST_SHOTS=0 leaves them)."""
from _env import boot
import asyncio, json, os
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.environ.get('KYST_SHOTS', '1') != '0'


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:400]), flush=True)


SETUP = """(() => { S.tut = 0; S.lang = 'no'; S.crew = []; S.boat.type = 'sjark'; applyVessel(); S.boat.gutAboard = undefined; S.boat.ice = 1500;
  S.settings.ice = true; S.settings.gut = true;
  S.hold = [{sp:'torsk', cls:SPECIES.torsk.ref, kg:3000, n:600, bled:true, iced:true, hr:0, fresh:90, gut:true, hook:true},
            {sp:'hyse', cls:SPECIES.hyse.ref, kg:700, n:300, bled:true, iced:true, hr:0, fresh:90, gut:true, hook:true}];
  return true; })()"""


async def run(pg, tag, w, h):
    await pg.set_viewport_size({'width': w, 'height': h})
    await pg.evaluate(SETUP)
    r = json.loads(await pg.evaluate("""JSON.stringify((() => {
      const HF = holdFmt(), want = 3000 / SPECIES.torsk.uh * 1.3 + 700 / SPECIES.hyse.uh * 1.3;
      DOCK.close(); DOCK.open('beholdning:last'); const d = document.getElementById('drawerBody'), t = d.textContent;
      const bar = d.querySelector('.hbar'), parts = bar ? [...bar.querySelectorAll('i')].map(i => [i.className, parseFloat(i.style.width)]) : [];
      return {load:HF.load, want, round:HF.round, ice:HF.ice, fish:/Fisk\\s/.test(t) && /Is\\s/.test(t), roundRow:t.includes('Rund vekt') && t.includes(fmt(3700, 0)),
        why:t.includes('Kvoten, prisen og bestillingene regnes i rund vekt'), gutWhy:t.includes('tar mindre plass i rommet'), parts}; })())"""))
    check(abs(r['load'] - r['want']) < 1 and abs(r['round'] - 3700) < 1e-6, tag + ': rommet fylles av sløyd vekt og isen, kvoten ser rund vekt', r)
    check(r['fish'] and r['roundRow'] and r['why'] and r['gutWhy'], tag + ': Om bord › Last sier fisk, is og rund vekt, og hintene forklarer plassen', r)
    check(len(r['parts']) == 2 and r['parts'][1][0] == 'ice' and r['parts'][0][1] > r['parts'][1][1] > 0, tag + ': linja har fisk og is som to deler', r['parts'])
    if SHOTS:
        os.makedirs(os.path.join(ROOT, 'tmp'), exist_ok=True)
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(ROOT, 'tmp', 'lasterom-' + tag + '.png'))
    g = json.loads(await pg.evaluate("""JSON.stringify((() => { DOCK.close(); S.settings.hudFull = true; S.boat.status = 'fishing'; renderHud();
      const i = document.querySelector('#hud .g-hold i'); return i ? i.getAttribute('style') : null; })())"""))
    check(bool(g) and '--vi:' in g, tag + ': statusboksens lastemåler har isen som egen del', g)
    o = json.loads(await pg.evaluate("""JSON.stringify((() => { S.boat.status = 'port'; const q = PORTS.filter(x => x.mottak).sort((a, c) => dist(a.p, S.boat.pos) - dist(c.p, S.boat.pos))[0]; S.boat.port = q.id; S.boat.pos = {...q.p};
      const O = ordState(); O.offers = [{id:802, cust:CUSTOMERS[1].id, port:S.boat.port, sp:'sei', kg:60, left:60, q:'A', prem:0.2, bonus:900, offerUntil:S.t + 600, days:2}];
      DOCK.close(); DOCK.open('oppdrag'); const t = document.getElementById('drawerBody').textContent; O.offers = []; DOCK.close(); return {wants:t.includes('60 kg sei, rund vekt'), note:t.includes('Bestillingene teller rund vekt')}; })())"""))
    check(o['wants'] and o['note'], tag + ': bestillingen sier rund vekt, og lista forklarer det', o)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 800, 'height': 1280})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await run(pg, 'staaende', 800, 1280)
        await run(pg, 'liggende', 1280, 800)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
