"""Leppetest (S5, steg 193, 03.12.2026; docs/planer/arter-i-sor.md S5): the wrasse in its own pots, played through the game's own
functions near Egersund in August 2027. The wrasse pots are bought on a boat without crab-pot room and set whatever the rig, with the
open group's delivery agreement the first time; a day later they are hauled: the wrasse is sorted into its three kinds as lots whose
kilos are their pieces times the kind's weight, the year's quota counts the pieces, and the landing pays them by the piece (dead ones
nothing). The rules: closed season (§ 4), the quota (§ 3), 100 pots to and with Agder (§ 16), no bait. Needs the whole coast in the
build (release.py, game.py, node build.mjs).
"""
import asyncio, json
from _env import GAME_TUT, boot
from playwright.async_api import async_playwright
URL = GAME_TUT + ',vis1#notut,no3d'
ok = lambda c: 'OK  ' if c else 'FEIL'
JS = r"""async () => { const R = {}, H = (y, m, d, h) => (Date.UTC(y, m, d, h) - EPOCH) / 3.6e6;
  S.tut = 0; S.cash = 1e7; S.settings.autoOn = false; S.mult = 1; if (typeof DYN !== 'undefined') DYN.on = false;
  const b = S.boat; b.type = 'snekke'; applyVessel(); S.pgear = newPGear(); S.hold = []; S.sets = []; b.rig = 'juksa';
  // a harbour with a tackle shop in Rogaland, and the best wrasse place within 10 km of Egersund
  const c = P(58.45, 5.95); await mapNeed(c, 22); S.t = Math.round(H(2027, 7, 15, 6) * 60);
  const shop = PORTS.find(q => q.p && Math.abs(natLL(q.p).lat - 58.6) < 0.6 && natLL(q.p).lon < 6.5 && (() => { b.port = q.id; b.status = 'port'; b.pos = {...q.p}; try { return portServices(q, berthKind(b)).butikk; } catch (e){ return false; } })());
  R.shop = shop ? (typeof shop.name === 'string' ? shop.name : shop.name.no) : null;
  R.capSnekke = lepCap(); R.gateSnekke = buyGate('pot', 'lep'); R.gateCrab = !!buyGate('pot', 'big'); R.capHav = lepCap('autoliner');
  R.buy = buyGear('pot', 'lep', 60); R.buyOver = !!buyGear('pot', 'lep', lepCap()); R.aboard = lepAboard();
  // the buoy sets go with the wrasse pots too (kitMax), and one condition for all the pots: a new pot is weighed by all of them
  R.kit = buyGear('kit', 0, 2); R.kits = S.pgear.kits.n; S.pgear.potc.cond = 0.5; buyGear('pot', 'lep', 1); R.cond = S.pgear.potc.cond; S.pgear.pots.lep -= 1; S.pgear.potc.cond = 1;
  let best = null, bv = -1; for (let gy = -10; gy <= 10; gy++) for (let gx = -10; gx <= 10; gx++){ const p = {x:c.x + gx, y:c.y + gy}; try { if (isLand(p)) continue; const d = depthF(p); if (d < 4 || d > 30) continue; const v = density('leppefisk', p, S.t / 60); if (v > bv){ bv = v; best = p; } } catch (e){} }
  b.status = 'idle'; b.port = null; b.pos = {...best}; b.heading = 1.2; b.gop = null;
  const ch = setChoices(); R.choice = ch.filter(x => x.lep).map(x => x.lbl[0]);
  R.set = startSet('teine', {pot:'lep', n:50}); for (let i = 0; i < 600 && b.gop; i++) step();
  R.sets = S.sets.filter(isLepSet).map(s => [s.n, s.pot, !!s.bait]); R.reg = S.lepReg && S.lepReg.y; R.logAgree = (S.log || []).some(l => /Leveringsavtale for leppefisk/.test(JSON.stringify(l)));
  // § 16 and § 3 and § 4, asked of the rules at the same place
  const p = {...b.pos}, kc = P(58.1, 7.95); await mapNeed(kc, 10); let ag = null; for (let r = 0; r < 60 && !ag; r++) for (let k = 0; k < 12 && !ag; k++){ const q = {x:kc.x + Math.cos(k * 0.52) * r * 0.1, y:kc.y + Math.sin(k * 0.52) * r * 0.1}; try { if (!isLand(q) && depthF(q) > 8 && depthF(q) < 30) ag = q; } catch (e){} }
  R.agder = hummerAgder(ag); R.r100 = (gearRules('teine', {pot:'lep', n:60}, ag) || [''])[0];
  { const q = quotaState(), q0 = q.lep; q.lep = LEP.q; R.rQuota = (gearRules('teine', {pot:'lep', n:5}, p) || [''])[0]; q.lep = q0; }
  { const t0 = S.t; S.t = Math.round(H(2027, 10, 5, 12) * 60); R.rClosed = (gearRules('teine', {pot:'lep', n:5}, p) || [''])[0]; S.t = t0; }
  // a day in the sea, then the haul
  for (let i = 0; i < 24 * 60; i++) step();
  const s = S.sets.find(isLepSet); if (!s) return R; R.soakN = Math.round(((s && s.acc.leppefisk) || {}).n || 0); R.midD = Math.round(depthF(setMid(s)));
  const cs0 = crewSay; R.said = 0; crewSay = (...a) => { R.said++; return cs0(...a); };
  b.pos = {...s.a}; b.status = 'idle'; R.haul = startHaul(s.id); for (let i = 0; i < 900 && b.gop; i++) step(); crewSay = cs0;
  const L = S.hold.filter(x => x.sp === 'leppefisk'); R.lots = L.map(x => [x.cls, x.n, +(x.kg / x.n).toFixed(3)]);
  R.n = L.reduce((a, x) => a + x.n, 0); R.quota = quotaState().lep; R.back = lepAboard();
  R.logHaul = (S.log || []).map(l => JSON.stringify(l)).filter(l => /Leppefisk: /.test(l)).slice(-1)[0] || '';
  // the landing: by the piece at the plant (a dead lot pays nothing)
  const pl = PORTS.find(q => q.mottak && q.p && Math.hypot(q.p.x - c.x, q.p.y - c.y) < 15); b.status = 'port'; b.port = pl.id; b.pos = {...pl.p};
  if (L.length > 1){ L[L.length - 1].fresh = 20; R.deadN = L[L.length - 1].n; }
  const exp = L.reduce((a, x) => a + ((x.fresh || 0) < KC.dead ? 0 : x.kg * clsPrice(pl, 'leppefisk', x.cls, S.t / 60, false)), 0), c0 = S.cash; sell();
  const sale = S.sales[S.sales.length - 1]; R.saleLn = sale ? sale.d.ln.filter(r => r[0] === 'leppefisk').map(r => [r[1], r[6], r[5]]) : [];
  R.saleSum = R.saleLn.reduce((a, r) => a + r[2], 0); R.exp = Math.round(exp); R.perPiece = R.saleLn.filter(r => r[2] > 0).map(r => +(r[2] / r[1]).toFixed(1));
  return R; }"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1100, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, URL)
        r = await pg.evaluate(JS); print(json.dumps(r, ensure_ascii=False))
        for k in ['soakN', 'haul', 'lots', 'n', 'quota', 'back', 'logHaul', 'said', 'saleLn', 'saleSum', 'exp', 'perPiece']: r.setdefault(k, None if k in ('haul',) else ([] if k in ('lots', 'saleLn', 'perPiece') else ('' if k == 'logHaul' else -1)))
        print(ok(r['shop'] and r['capSnekke'] >= 60 and r['gateSnekke'] is None and r['gateCrab'] and r['capHav'] == 0), 'the snekke has room for wrasse pots but none for crab pots; the ocean vessel none', [r['shop'], r['capSnekke'], r['capHav']])
        print(ok(r['buy'] is None and r['aboard'] == 60 and r['buyOver']), 'the wrasse pots are bought, never over her room', r['aboard'])
        print(ok(r['kit'] is None and r['kits'] == 2 and 0.5 < r['cond'] < 0.52), 'buoy sets for the wrasse pots, and a new pot does not mend the others (one condition, weighed by all)', [r['kit'], r['kits'], r['cond']])
        print(ok(len(r['choice']) == 1 and '50 leppefiskteiner' in r['choice'][0] and 'uten agn' in r['choice'][0]), 'Set offers a string of 50 wrasse pots without bait while she is rigged for the jig', r['choice'])
        print(ok(r['set'] is None and r['sets'] == [[50, 'lep', False]] and r['reg'] == 2027 and r['logAgree']), 'the string goes out without bait, and the delivery agreement is sent the first time (§ 3)', [r['set'], r['sets'], r['reg']])
        print(ok(r['agder'] and '100 teiner' in r['r100'] and 'kvoten' in r['rQuota'].lower() and 'stengt' in r['rClosed'] and '12. juli 2028' in r['rClosed']), 'the rules: 100 pots in Agder (§ 16), the quota taken (§ 3), the closed season with the next opening (§ 4: November 2027, so July 2028)', [r['r100'][:60], r['rQuota'][:60], r['rClosed'][:80]])
        w = {0: 0.045, 1: 0.024, 2: 0.266}
        print(ok(r['haul'] is None and r['soakN'] >= 0 and r['n'] > 100 and all(abs(x[2] - w[x[0]]) < 1e-3 for x in r['lots']) and r['quota'] == r['n'] and r['back'] == 60 and 'stk. beholdt' in r['logHaul'] and r['said'] >= 1), 'the haul sorts the wrasse into its kinds at their weights, the quota counts the pieces, the pots come back', [r['n'], r['quota'], r['lots'][:4], r['logHaul'][:160]])
        print(ok(abs(r['saleSum'] - r['exp']) <= len(r['saleLn']) + 1 and all(12 <= x <= 60 for x in r['perPiece']) and any(x[2] == 0 for x in r['saleLn'])), 'the landing pays by the piece (about 17 kr, ballan about 40, by the plant and the week), a dead lot nothing', [r['saleSum'], r['exp'], r['perPiece']])
        print(ok(errs == []), 'page errors', errs[:3])
        await br.close()
asyncio.run(main())
