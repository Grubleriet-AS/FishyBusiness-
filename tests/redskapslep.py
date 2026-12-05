from _env import GAME, boot
# Gear work stopped after the boat has left the string (tilbakemelding #391): a line set at sea came to lie over land. A set or a haul
# is paused while the engine has stopped (risk in 05-vessels.js: b.prev keeps 'fishing', b.gop stays); another player tows her in
# (ui/10o-ptow.js: status 'ptow', the boat moved behind the tower, then dock), and dock stops the gear work (gopAbort). gopAbort cut
# the string where the boat was, which was the harbour by then: the rest of the line went from the grounds to the quay, over land.
# The cut belongs on the string itself, where the work had come to. Run with KYST_LITE=1 (no 3D needed).
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
JS = r"""async (op) => {
  S.tut = 0; S.cash = 1e7; S.settings.autoOn = false;
  const b = S.boat; b.type = 'snekke'; applyVessel(); S.equip.linehaler = true; b.rig = 'line';
  const q = portById('botnhamn'); await mapNeed(q.p, MAPD.simR);
  // a spot on open water some 2 km off the plant, with room for the string to the north-west
  let p = null; for (let r = 1.5; r < 5 && !p; r += 0.25) for (let k = 0; k < 24 && !p; k++){ const t = k / 24 * 2 * Math.PI, c = {x:q.p.x + Math.cos(t) * r, y:q.p.y + Math.sin(t) * r};
    await mapNeed(c, MAPD.simR); if (!isLand(c) && depthF(c) > 20 && setGeomExact(c, 5.5, lineKm('hyse', 4 * LINE_KINDS.hyse.hooks))) p = c; }
  S.sets = []; S.pgear = newPGear(); S.pgear.lines.hyse.n = 6; S.pgear.lines.hyse.baited = 6; S.pgear.kits.n = 4;
  b.status = 'idle'; b.port = null; b.pos = {...p}; b.gop = null; b.anch = null; S.plan = null; b.heading = 5.5;
  const R = {};
  let why = startSet('line', {lk:'hyse', n:4}, 0); if (why) return {why};
  const A = {...b.gop.a}, B = {...b.gop.b};
  if (op === 'haul'){ for (let i = 0; i < 600 && b.gop; i++) step(); R.set = S.sets.length;
    b.status = 'idle'; for (let i = 0; i < 2; i++) step(); b.pos = {...B};
    const s = S.sets[0]; why = startHaul(s.id, false, 0); if (why) return {why}; }
  // two tubs and a bit of the third: then the engine stops in the sea (risk), as it can while she works the gear
  for (let i = 0; i < 2000 && b.gop && b.gop.done < 2; i++) step(); for (let i = 0; i < 4 && b.gop; i++) step();
  R.done = b.gop ? b.gop.done : null; R.prog = b.gop ? Math.round(b.gop.prog * 100) / 100 : null;
  b.prev = b.status; b.status = 'engine'; b.engineUntil = S.t + 600;
  // another player tows her in to the plant: as ui/10o-ptow.js does it (status 'ptow', behind the tower, at the quay 'idle' and dock)
  b.status = 'ptow'; b.fishUntil = null; S.plan = null; b.pos = {x:q.p.x + 0.05, y:q.p.y + 0.05};
  b.status = 'idle'; dock(q.id);
  R.gop = !!b.gop; R.st = b.status;
  const s = S.sets.find(x => x.kind === 'line');
  if (!s) return Object.assign(R, {none:true});
  R.n = s.n;
  // both ends on the string as it was laid (metres off the line A-B), and the string clear of land
  R.offA = Math.round(segDist(s.a, A, B) * 1000); R.offB = Math.round(segDist(s.b, A, B) * 1000);
  R.clear = legClear(s.a, s.b); R.endsSea = !isLand(s.a) && !isLand(s.b);
  R.km = Math.round(dist(s.a, s.b) * 100) / 100; R.full = Math.round(dist(A, B) * 100) / 100;
  return R; }"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg = await (await br.new_context(viewport={'width':1100, 'height':800})).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        for op in ['set', 'haul']:
            r = await pg.evaluate(JS, op)
            print(op + ':', json.dumps(r, ensure_ascii=False))
            good = r.get('offA') is not None and r['offA'] <= 1 and r['offB'] <= 1 and r['clear'] and r['endsSea'] and not r['gop']
            print(ok(good), op + ': gear work stopped after a tow to the quay leaves the string where it was laid, clear of land (ends within 1 m of the line)')
        print('sidefeil:', errs)
        await br.close()

asyncio.run(main())
