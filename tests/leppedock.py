"""Leppedock (tilbakemelding #1620, 20.12.2026): the wrasse pots are sold as hauled by hand, with no pot hauler and no rig (buyGate,
S5), and Set offers them whatever the rig (setChoices). The dock's «Redskap» button did not: on a boat rigged for the jig with no
hauler aboard it was not there at all, and its «Sett ut» said «Båten er rigget for juksa. Rigg om til … teiner» (which needs the pot
hauler) before it looked at the choices. Checked on a havsjark rigged for the jig with only wrasse pots aboard, lying still at sea,
and as a guard that a jig boat with nothing to set still gets no Gear button.
"""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright
ok = lambda c: 'OK  ' if c else 'FEIL'
JS = r"""async () => { const R = {};
  S.tut = 0; S.cash = 1e7; S.settings.autoOn = false; if (typeof DYN !== 'undefined') DYN.on = false;
  const b = S.boat; b.type = 'sjark'; applyVessel(); S.pgear = newPGear(); S.hold = []; S.sets = []; b.rig = 'juksa';
  for (const k of Object.keys(EQUIP)) if (EQUIP[k].fit && EQUIP[k].fit.rig) S.equip[k] = false;   // no hauler aboard
  R.cap = lepCap(); R.hauler = hasHauler('teine') || hasHauler('line') || hasHauler('garn'); R.jig = rigJig();
  let p = null; const c = {...b.pos}; await mapNeed(c, 10);
  for (let r = 1; r < 80 && !p; r++) for (let k = 0; k < 16 && !p; k++){ const q = {x:c.x + Math.cos(k * 0.39) * r * 0.1, y:c.y + Math.sin(k * 0.39) * r * 0.1}; try { if (!isLand(q) && depthF(q) > 5 && depthF(q) < 30) p = q; } catch (e){} }
  b.status = 'idle'; b.port = null; b.pos = {...p}; b.heading = 1.2; b.gop = null;
  const gearOf = () => { DOCK.render(); const it = DOCK.items().find(x => x.id === 'redskap'); return it ? {menu:it.menu || null, off:it.off ? it.off[0] : null} : null; };
  R.none = gearOf();   // nothing to set: no button, as before
  S.pgear.pots.lep = 60; S.pgear.kits.n = 2;
  R.lep = gearOf();
  const fan = (DOCK.items('redskap') || []).find(x => x.id === 'settut'); R.fan = fan ? {menu:fan.menu || null, off:fan.off ? fan.off[0] : null} : null;
  const sub = DOCK.items('settut') || []; R.sub = sub.map(x => [x.lbl[0], !!x.off, !!x.act]);
  return R; }"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1100, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, GAME + ',no3d')
        r = await pg.evaluate(JS); print(json.dumps(r, ensure_ascii=False))
        print(ok(r['cap'] > 0 and not r['hauler'] and r['jig']), 'the havsjark has room for wrasse pots, no hauler, and is rigged for the jig', [r['cap'], r['hauler'], r['jig']])
        print(ok(r['none'] is None), 'nothing aboard to set and nothing in the sea: no Gear button', r['none'])
        print(ok(r['lep'] is not None and r['lep']['menu'] == 'redskap' and not r['lep']['off']), 'wrasse pots aboard: the Gear button opens its fan', r['lep'])
        print(ok(r['fan'] is not None and r['fan']['menu'] == 'settut' and not r['fan']['off']), '«Sett ut» in the fan opens the choices, not «rigged for the jig»', r['fan'])
        print(ok(any('leppefiskteiner' in x[0] and not x[1] and x[2] for x in r['sub'])), 'Set offers the string of wrasse pots', r['sub'])
        print(ok(errs == []), 'page errors', errs[:3])
        await br.close()
asyncio.run(main())
