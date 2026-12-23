"""Leppetest (S5, steg 193, 03.12.2026; docs/planer/arter-i-sor.md S5): the wrasse in its own pots, played through the game's own
functions near Egersund in August 2027. The wrasse pots are bought on a boat without crab-pot room and set whatever the rig, with the
open group's delivery agreement the first time; a day later they are hauled: the wrasse is sorted into its three kinds as lots whose
kilos are their pieces times the kind's weight, the year's quota counts the pieces, and the landing pays them by the piece (dead ones
nothing). The rules: closed season (§ 4), the quota (§ 3), 100 pots to and with Agder (§ 16). Since 23.12.2026 she takes as many on deck
as there is room for (lepDeck: 12 on the snekke), so two strings of 12 are set, the second bought when the first is out, each with crab in
the bait bags. Needs the whole coast in the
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
  R.deck = lepDeck(); R.buy = buyGear('pot', 'lep', 12); R.buyOver = (buyGear('pot', 'lep', 1) || [''])[0]; R.aboard = lepAboard();
  // the buoy sets go with the wrasse pots too (kitMax), and one condition for all the pots: a new pot is weighed by all of them
  R.kit = buyGear('kit', 0, 2); R.kits = S.pgear.kits.n; S.pgear.potc.cond = 0.5; S.pgear.pots.lep = 11; buyGear('pot', 'lep', 1); R.cond = S.pgear.potc.cond; S.pgear.potc.cond = 1;
  let best = null, bv = -1; for (let gy = -10; gy <= 10; gy++) for (let gx = -10; gx <= 10; gx++){ const p = {x:c.x + gx, y:c.y + gy}; try { if (isLand(p)) continue; const d = depthF(p); if (d < 3 || d > 10) continue; const v = density('leppefisk', p, S.t / 60); if (v > bv){ bv = v; best = p; } } catch (e){} }
  b.status = 'idle'; b.port = null; b.pos = {...best}; b.heading = 1.2; b.gop = null;
  // without bait, and with crab and shrimp aboard: a string of all twelve and half of one, with each bait there is enough of
  const bt = baitOf(S.pgear); for (const k of Object.keys(bt)) bt[k] = 0; const lepCh = () => setChoices().filter(x => x.lep); R.choice0 = lepCh().map(x => x.lbl[0]);
  bt.krabbe = 5; bt.reke = 1; R.choice = lepCh().map(x => x.lbl[0]);
  R.set = startSet('teine', lepCh()[0].spec); for (let i = 0; i < 600 && b.gop; i++) step();
  // the deck is clear: twelve more fetched, and set as a string of its own a little further on
  R.kr1 = +bt.krabbe.toFixed(2); { const st = b.status, po = b.pos; b.status = 'port'; b.port = shop.id; R.buy2 = buyGear('pot', 'lep', 12); b.status = 'idle'; b.port = null; b.pos = po; }
  R.set2 = startSet('teine', lepCh()[0].spec); for (let i = 0; i < 600 && b.gop; i++) step(); R.kr2 = +bt.krabbe.toFixed(2);
  R.sets = S.sets.filter(isLepSet).map(s => [s.n, s.pot, s.bait || null]); R.what = setWhat(S.sets.find(isLepSet)); R.reg = S.lepReg && S.lepReg.y; R.logAgree = (S.log || []).some(l => /Leveringsavtale for leppefisk/.test(JSON.stringify(l)));
  // § 16 and § 3 and § 4, asked of the rules at the same place
  const p = {...b.pos}, kc = P(58.1, 7.95); await mapNeed(kc, 10); let ag = null; for (let r = 0; r < 60 && !ag; r++) for (let k = 0; k < 12 && !ag; k++){ const q = {x:kc.x + Math.cos(k * 0.52) * r * 0.1, y:kc.y + Math.sin(k * 0.52) * r * 0.1}; try { if (!isLand(q) && depthF(q) > 8 && depthF(q) < 30) ag = q; } catch (e){} }
  S.pgear.kits.n += 1;   // (both sets of buoys are out with the two strings)
  R.agder = hummerAgder(ag); S.pgear.pots.lep = 80; R.r96 = (gearRules('teine', {pot:'lep', n:76}, ag) || [''])[0]; R.r100 = (gearRules('teine', {pot:'lep', n:77}, ag) || [''])[0]; S.pgear.pots.lep = 0;   // (24 in the sea: 100 are allowed, 101 not)
  { const q = quotaState(), q0 = q.lep; q.lep = LEP.q; R.rQuota = (gearRules('teine', {pot:'lep', n:5}, p) || [''])[0]; q.lep = q0; }
  { const t0 = S.t; S.t = Math.round(H(2027, 10, 5, 12) * 60); R.rClosed = (gearRules('teine', {pot:'lep', n:5}, p) || [''])[0]; S.t = t0; }
  // a day in the sea, then the haul
  for (let i = 0; i < 24 * 60; i++) step();
  const L2 = S.sets.filter(isLepSet); if (!L2.length) return R; R.soakN = Math.round(L2.reduce((a, s) => a + ((s.acc.leppefisk || {}).n || 0), 0)); R.midD = L2.map(s => Math.round(depthF(setMid(s))));
  const cs0 = crewSay; R.said = 0; crewSay = (...a) => { R.said++; return cs0(...a); };
  R.haul = []; for (const s of L2){ b.pos = {...s.a}; b.status = 'idle'; R.haul.push(startHaul(s.id)); for (let i = 0; i < 900 && b.gop; i++) step(); } crewSay = cs0;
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
# the chart, where the player draws the string out from the boat (03d-setmode.js; Codex' finding on #986): the same length, least depth and
# name as the set itself, at three places along the coast with 2.3-4.5 m of water at the end
KART = r"""async () => { const b = S.boat, R = []; S.t = Math.round((Date.UTC(2027, 6, 15, 10) - EPOCH) / 6e4);
  for (const [nm, la, lo] of [['Egersund', 58.45, 5.95], ['Austevoll', 60.05, 5.1], ['Grimstad', 58.33, 8.6]]){ const c = P(la, lo); await mapNeed(c, 14); let hit = null;
    for (let r = 0; r < 9000 && !hit; r++){ const a = r * 2.399963, q = 0.1 * Math.sqrt(r), p = {x:c.x + q * Math.cos(a), y:c.y + q * Math.sin(a)};
      try { if (isLand(p) || depthF(p) < 3 || depthF(p) > 12) continue; for (let k = 0; k < 8 && !hit; k++){ const h = k * Math.PI / 4, G = setGeomExact(p, h, 0.08, 2); if (G && depthF(G.b) >= 2.3 && depthF(G.b) <= 4.5) hit = [p, h]; } } catch (e){} }
    if (!hit){ R.push([nm, 'no place']); continue; }
    S.pgear = newPGear(); S.pgear.kits.n = 4; S.pgear.pots.lep = 10; S.hold = []; S.sets = []; S.lepQ = undefined; b.status = 'idle'; b.port = null; b.v = 0; b.gop = null; b.pos = {...hit[0]}; b.heading = hit[1]; baitOf(S.pgear).krabbe = 5;
    setModeStart(setChoices().find(x => x.lep)); SETM.hdg = hit[1]; const why = setWhy(), km = setKm(), lbl = setLabelNow(); baitOf(S.pgear).krabbe = 0; const lbl0 = setLabelNow(); baitOf(S.pgear).krabbe = 5; setModeEnd(true);
    R.push([nm, why, Math.round(km * 1000), b.gop ? Math.round(1000 * dist(b.gop.a, b.gop.b)) : null, lbl, lbl0]); if (SETM) setModeEnd(false); b.gop = null; b.status = 'idle'; }
  return R; }"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1100, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, URL)
        r = await pg.evaluate(JS); print(json.dumps(r, ensure_ascii=False))
        for k in ['soakN', 'haul', 'lots', 'n', 'quota', 'back', 'logHaul', 'said', 'saleLn', 'saleSum', 'exp', 'perPiece']: r.setdefault(k, None if k in ('haul',) else ([] if k in ('lots', 'saleLn', 'perPiece') else ('' if k == 'logHaul' else -1)))
        print(ok(r['shop'] and r['capSnekke'] >= 60 and r['gateSnekke'] is None and r['gateCrab'] and r['capHav'] == 0), 'the snekke has room for wrasse pots but none for crab pots; the ocean vessel none', [r['shop'], r['capSnekke'], r['capHav']])
        print(ok(r['deck'] == 12 and r['buy'] is None and r['aboard'] == 12 and 'på dekk om gangen' in r['buyOver']), 'the wrasse pots are bought, never over the room on deck, and the shop says why', [r['deck'], r['aboard'], r['buyOver']])
        print(ok(r['kit'] is None and r['kits'] == 2 and 0.53 < r['cond'] < 0.55), 'buoy sets for the wrasse pots, and a new pot does not mend the others (one condition, weighed by all)', [r['kit'], r['kits'], r['cond']])
        print(ok(r['choice0'] == ['12 leppefiskteiner · uten agn', '10 leppefiskteiner · uten agn'] and r['choice'] == ['12 leppefiskteiner · krabbe', '10 leppefiskteiner · krabbe', '10 leppefiskteiner · reke']), 'Set offers a string of the wrasse pots with the bait there is enough of, without when there is none, while she is rigged for the jig', [r['choice0'], r['choice']])
        print(ok(r['set'] is None and r['buy2'] is None and r['set2'] is None and r['sets'] == [[12, 'lep', 'krabbe']] * 2 and 'krabbe' in r['what'] and abs(r['kr1'] - 3.8) < 0.01 and abs(r['kr2'] - 2.6) < 0.01 and r['reg'] == 2027 and r['logAgree']), 'the strings go out with 0.1 kg of crab a pot, twelve more are fetched when the deck is clear, and the delivery agreement is sent the first time (§ 3)', [r['set'], r['buy2'], r['set2'], r['sets'], r['what'], r['kr1'], r['kr2'], r['reg']])
        print(ok(r['agder'] and '100 teiner' in r['r100'] and '100 teiner' not in r['r96'] and 'kvoten' in r['rQuota'].lower() and 'stengt' in r['rClosed'] and '12. juli 2028' in r['rClosed']), 'the rules: 100 pots in Agder (§ 16), the quota taken (§ 3), the closed season with the next opening (§ 4: November 2027, so July 2028)', [r['r100'][:60], r['rQuota'][:60], r['rClosed'][:80]])
        w = {0: 0.045, 1: 0.024, 2: 0.266}
        print(ok(r['haul'] == [None, None] and r['soakN'] >= 0 and r['n'] > 72 and all(abs(x[2] - w[x[0]]) < 1e-3 for x in r['lots']) and r['quota'] == r['n'] and r['back'] == 24 and 'stk. beholdt' in r['logHaul'] and r['said'] >= 1), 'the haul sorts the wrasse into its kinds at their weights, the quota counts the pieces, the pots come back', [r['n'], r['quota'], r['lots'][:4], r['logHaul'][:160]])
        print(ok(abs(r['saleSum'] - r['exp']) <= len(r['saleLn']) + 1 and all(12 <= x <= 60 for x in r['perPiece']) and any(x[2] == 0 for x in r['saleLn'])), 'the landing pays by the piece (about 17 kr, ballan about 40, by the plant and the week), a dead lot nothing', [r['saleSum'], r['exp'], r['perPiece']])
        k = await pg.evaluate(KART); print(ok(len(k) == 3 and all(x[1:] == [None, 80, 80, '10 leppefiskteiner · krabbe', '10 leppefiskteiner · uten agn'] for x in k)), 'drawn on the chart the string is as long as it is set, goes out on 2-5 m of water, and has its own name', k)
        print(ok(errs == []), 'page errors', errs[:3])
        await br.close()
asyncio.run(main())
