"""Leppelast (tilbakemelding #1622, 20.12.2026): the wrasse pots are hauled by hand, without a pot hauler (startHaul, S5), but a string
of them in the sea became crab pots when the game was loaded again: the boot's old fix from 08.10.2026 (the small pots became the big
ones) set pot 'big' on every set of pots in the sea, so after a reload «Trekk» said «Teiner kan ikke trekkes for hånd. Du trenger en
teinehaler». Checked on a sjark rigged for the jig with no hauler aboard: a string of wrasse pots set, the game saved and loaded again;
the string is still wrasse pots and is hauled. A save where the boot had already made the wrasse string crab pots (no bait on it, as
the wrasse pots never have) gets its wrasse pots back; a string of crab pots with bait stays crab pots, and an old one of small pots
still becomes big ones.
"""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright
ok = lambda c: 'OK  ' if c else 'FEIL'
SETUP = r"""async () => { const R = {}, H = (y, m, d, h) => (Date.UTC(y, m, d, h) - EPOCH) / 3.6e6;
  S.tut = 0; S.cash = 1e7; S.settings.autoOn = false; S.mult = 1; if (typeof DYN !== 'undefined') DYN.on = false;
  const b = S.boat; b.type = 'sjark'; applyVessel(); S.pgear = newPGear(); S.hold = []; S.sets = []; b.rig = 'juksa';
  for (const k of Object.keys(EQUIP)) if (EQUIP[k].fit && EQUIP[k].fit.rig) S.equip[k] = false;   // no hauler aboard
  S.t = Math.round(H(2027, 7, 15, 6) * 60);
  let p = null; const c = {...b.pos}; await mapNeed(c, 10);
  for (let r = 1; r < 80 && !p; r++) for (let k = 0; k < 16 && !p; k++){ const q = {x:c.x + Math.cos(k * 0.39) * r * 0.1, y:c.y + Math.sin(k * 0.39) * r * 0.1}; try { if (!isLand(q) && depthF(q) > 5 && depthF(q) < 30) p = q; } catch (e){} }
  b.status = 'idle'; b.port = null; b.pos = {...p}; b.heading = 1.2; b.gop = null;
  S.pgear.pots.lep = 50; S.pgear.kits.n = 2;
  R.set = startSet('teine', {pot:'lep', n:50}); for (let i = 0; i < 900 && b.gop; i++) step();
  R.before = S.sets.map(s => [s.pot, s.n, !!s.bait]); R.hauler = hasHauler('teine');
  save(); SAVE_OFF = true; window.removeEventListener('pagehide', save);
  // the same save as a copy where the boot had already turned the wrasse string into crab pots, a string of crab pots with bait, and one
  // of the old small pots
  const o = JSON.parse(localStorage.getItem(KEY)), s0 = o.sets[0];
  o.sets.push(Object.assign({}, s0, {id:'s-gone', pot:'big'}), Object.assign({}, s0, {id:'s-crab', pot:'big', bait:'makrell'}), Object.assign({}, s0, {id:'s-small', pot:'small', bait:'makrell'}));
  localStorage.setItem(KEY, JSON.stringify(o));
  return R; }"""
AFTER = r"""() => { const R = {}, b = S.boat; S.settings.autoOn = false; if (typeof DYN !== 'undefined') DYN.on = false;
  R.pots = Object.fromEntries(S.sets.map(s => [s.id.startsWith('s-') ? s.id : 'lep', s.pot])); R.hauler = hasHauler('teine');
  const s = S.sets.find(x => !x.id.startsWith('s-')); b.status = 'idle'; b.port = null; b.gop = null; b.pos = {...s.a};
  R.haul = startHaul(s.id); R.gop = b.gop ? [b.gop.op, b.gop.lep] : null;
  return R; }"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 1100, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, GAME + ',no3d')
        r = await pg.evaluate(SETUP); print(json.dumps(r, ensure_ascii=False))
        print(ok(r['set'] is None and r['before'] == [['lep', 50, False]] and not r['hauler']), 'a string of 50 wrasse pots set from a sjark with no pot hauler', r['before'])
        await pg.reload(); await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY === true", timeout=90000)
        a = await pg.evaluate(AFTER); print(json.dumps(a, ensure_ascii=False))
        print(ok(a['pots'].get('lep') == 'lep'), 'after a reload the string is still wrasse pots', a['pots'])
        print(ok(a['haul'] is None and a['gop'] == ['haul', True] and not a['hauler']), 'and it is hauled by hand, with no pot hauler aboard', [a['haul'], a['gop']])
        print(ok(a['pots'].get('s-gone') == 'lep'), 'a wrasse string the boot had already made crab pots (no bait) is wrasse pots again', a['pots'])
        print(ok(a['pots'].get('s-crab') == 'big' and a['pots'].get('s-small') == 'big'), 'crab pots with bait stay crab pots, and the old small pots still become big ones', a['pots'])
        print(ok(errs == []), 'page errors', errs[:3])
        await br.close()
asyncio.run(main())
