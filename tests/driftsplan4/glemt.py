"""D4-1b no. 3: gear in the sea when the plan is made anew (another place, another gear, a new plan after the old was deleted). Before, the
new plan knew only the gear of its own places, so the old strings stood there for good. The gear stands at the first plan's places, a day
old; then the change, and some days on the new one with the game closed (or «Hent redskapet»). What it prints for each: the strings that
stood at the change, how many of them stand at the end and for how long, and what the plan says.
  KYST_LITE=1 KYST_DIST=<bygg> python3 tests/driftsplan4/glemt.py [--dager 3] [--arb 3] [--bare flytt,hent] [--nr 0,4]"""
import argparse, asyncio, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.dirname(__file__))
from playwright.async_api import async_playwright
from _env import boot
import _planlab as LAB

# what: flytt = the ring moved some 8 km, redskap = from nets to line (and back), slett = deleted and a new one made at another place, hent = moved, then «Hent redskapet»
CASES = [('flytt', 'sjark', 'garn', 58.0, 7.45), ('flytt', 'plastsjark', 'line', 63.7, 8.7), ('linetype', 'sjark', 'line', 69.5, 17.3), ('slett', 'kyst15', 'garn', 64.9, 11.2), ('hent', 'sjark', 'garn', 69.5, 17.3), ('hent', 'plastsjark', 'line', 58.0, 7.45),
         # (D4-2, 02.01.2027: the three orders, given at sea with the plan running, tapped in the game's own dialogs)
         ('ordreflytt', 'sjark', 'garn', 58.0, 7.45), ('ordreflytt', 'plastsjark', 'line', 63.7, 8.7), ('ordreflytt', 'teinekat', 'teiner', 69.5, 17.3), ('ordrestopp', 'sjark', 'garn', 69.5, 17.3), ('ordrestopp', 'plastsjark', 'line', 58.0, 7.45), ('ordrestopp', 'kyst15', 'garn', 64.9, 11.2),
         # (the ocean vessels: the plant, the ground the ring is looked for round, and the days)
         ('ordreflytt', 'autoliner', 'line', 62.47, 6.15, 62.9, 5.2, 5), ('ordrestopp', 'autoliner', 'line', 70.3, 19.0, 71.0, 17.0, 5), ('ordreflytt', 'snokrabbe', 'teiner', 70.63, 29.72, 75.0, 34.0, 12), ('ordrestopp', 'snokrabbe', 'teiner', 70.63, 29.72, 75.0, 34.0, 8)]
JS = """async J => { const w0 = performance.now(), F0 = window.FH0 || (window.FH0 = finishHaul), inn = new Set(); let kg = 0; window.finishHaul = function (g){ const r = F0.apply(this, arguments); if (!S.sets.some(s => s.id === g.sid)){ inn.add(g.sid); kg += g.kg || 0; } return r; };   // (inn: the strings hauled to the end; gone from the sea is not enough, a lost one is gone too)
  LAB.fresh(5, Math.round((Date.UTC(2028, 5, 5, 3) - EPOCH) / 6e4));
  const M = LAB.plantAt(J.la, J.lo, J.t); LAB.seedRnd(5); S.home = M.id; LAB.boat(J.t, M.id, false, true); S.me = null; LAB.gear(J.rig); Math.random = LAB.NAT; S.cash = 200000;
  const pl = await LAB.plan(J.rig, M.id, J.gla != null ? P(J.gla, J.glo) : null, J.gla != null); if (pl.why || !S.ops) return {M:M.name, why:pl.why || '?'};
  // the plan runs until she is at sea with gear out; then the button over «Nå», and the order in the dialog
  if (/^ordre/.test(J.what)){ const o = S.ops, mine = () => (S.sets || []).filter(s => s.vid === S.cur && !s.lost), q$ = s => document.querySelector(s), nap = ms => new Promise(r => setTimeout(r, ms)); LAB.count(); plan2Start(o);
    // (to stop: the gear has stood four hours, so there is a catch to land; given at sea, or in port when she does not go out within ten)
    const stood = () => Math.min(...mine().map(s => S.t - s.tSet)), due = () => mine().length && !S.boat.gop && (J.what === 'ordreflytt' ? S.boat.status !== 'port' : stood() >= (S.boat.status !== 'port' ? 240 : 600));
    for (let k = 0; k < 24 * 12 && !due(); k++) await LAB.play(20, 'closed', 5); if (!mine().length) return {M:M.name, why:'satte ingenting'};
    console.log('time satt', Math.round(performance.now() - w0)); const old = mine().map(s => ({id:s.id, kind:s.kind, n:s.n})), at = {st:S.boat.status, sets:old.length}, ring0 = {...o.ring}, t1 = S.t; $('modal').hidden = true; PLAN2UI.act('p2-order', {}); const ask = q$('#modal .box').innerText; let moved = null, movedTo = null; const sagt = [], T0 = window.toast; window.toast = x => { sagt.push(String(x).slice(0, 160)); return T0(x); };
    if (J.what === 'ordrestopp') q$('#p2Home').click();
    else { q$('#p2Move').click(); let ok = false; for (let a = 0; a < 24 && !ok; a++){ const R = Math.max(8, ring0.r * 1.3) + 3 * Math.floor(a / 12), q = {x:ring0.x + R * Math.sin(a * 0.5236), y:ring0.y - R * Math.cos(a * 0.5236)}; try { await mapNeed(q, 8); if (isLand(q) || depthF(q) < 25) continue; } catch (e){ continue; } const w = await new Promise(r => PLAN2UI.ringPut(o, q, r, 1)); ok = !w && !!q$('#p2MoveGo'); }
      if (!ok) return {M:M.name, why:'fant ikke et nytt sted'}; const still = () => o.ring.x === ring0.x && o.ring.y === ring0.y, same = still() && o.on; movedTo = q$('#modal .box').innerText; console.log('time spurt', Math.round(performance.now() - w0), ring0.x.toFixed(1), ring0.y.toFixed(1)); q$('#p2MoveGo').click(); for (let k = 0; k < 600 && still(); k++) await nap(200); moved = [same, !still(), o.on, !!plan2Made(o)]; if (!moved[1]) return {M:M.name, why:'planen ble ikke flyttet', sagt, at, ring0, fraHavn:kmTrue(M.p, ring0)}; }
    console.log('time flyttet', Math.round(performance.now() - w0)); let gone = null, off = null, newSet = null; const near = s => o.places.some(q => q.id === s.fid || String(s.fid).startsWith(q.id + '#'));
    for (let h = 0; h < J.days * 24; h++){ await LAB.play(60, 'closed', 5); const L = mine(); if (gone == null && !old.some(x => L.some(s => s.id === x.id))) gone = Math.round((S.t - t1) / 60); if (newSet == null && L.some(s => near(s) && !old.some(x => x.id === s.id))) newSet = Math.round((S.t - t1) / 60); if (off == null && !o.on) off = Math.round((S.t - t1) / 60); }
    const L = mine(), A = LAB.answer(S.cur, J.days); return {M:M.name, at, ask:ask.split('\\n').filter(Boolean).slice(0, 2), movedTo, moved, old:old.length, igjen:old.filter(x => L.some(s => s.id === x.id)).length, sets:L.length, gone, newSet, off, on:o.on, kg:Math.round(kg), hold:Math.round(holdTotal()), land:A.landed, st:S.boat.status, port:S.boat.port, home:o.home, trukket:old.filter(x => inn.has(x.id)).length, tapt:old.filter(x => (S.sets || []).some(s => s.id === x.id && s.lost)).length, log:(o.log || []).slice(-3).map(e => e.no.slice(0, 90))}; }
  // the gear set at the plan's own places, as its trip leaves it, a day ago; the plan off, the boat at her plant
  const o0 = S.ops, b = S.boat, sets = () => (S.sets || []).filter(s => s.vid === S.cur && !s.lost), kind = {garn:'garn', line:'line'}[J.rig]; let k = 0;
  for (const q of o0.places.filter(q => q.k === 'felt')){ await mapNeed(q, 4); b.status = 'idle'; b.port = null; b.pos = {x:q.x, y:q.y}; const sp = cycleSpec(kind, kind === 'line' ? {lk:q.lk || 'hyse'} : null, q.n); if (!sp) continue; sp.fid = q.id; let why = null; for (let h = 0; h < 360 && !b.gop; h += 30){ b.heading = h; why = startSet(kind, sp, 0); } if (!b.gop) return {M:M.name, why:'satte ikke: ' + why}; const g = b.gop, s = Object.assign(g.s, {id:'g' + k++, vid:S.cur, a:g.a, b:g.b, tSet:S.t - 1440, acc:{}, dead:0, lost:null, rep:false, warn:0}); s.depth = Math.round(depthF(setMid(s))); S.sets.push(s); S.gearLog = (S.gearLog || []).concat([gearLogEntry(s)]); b.gop = null; }
  b.status = 'port'; b.port = M.id; b.pos = {...M.p}; b.fishUntil = null; S.plan = null; LAB.count(); console.log('satt', Math.round(performance.now() - w0));
  const old = sets().map(s => ({id:s.id, kind:s.kind, n:s.n})); if (!old.length) return {M:M.name, why:'ingenting i sjøen'};
  let o = o0, rig = J.rig; const far = async (o) => { for (let a = 0; a < 24; a++){ const R = 8 + 3 * Math.floor(a / 12), q = {x:o0.ring.x + R * Math.sin(a * 0.5236), y:o0.ring.y - R * Math.cos(a * 0.5236)}; try { await mapNeed(q, 8); if (isLand(q) || depthF(q) < 25) continue; } catch (e){ continue; } const w = await new Promise(r => PLAN2UI.ringPut(o, q, r, 1)); if (!w) return true; } return false; };
  if (J.what === 'linetype'){ const L0 = S.pgear.lines; L0.bank = Object.assign({}, L0.bank, {n:8, baited:8, bt:{makrell:8}, cond:1}); S.ops = o = plan3New({x:o0.ring.x, y:o0.ring.y}, 'line', {lk:'bank', bait:'makrell'}); }   // (another rig is refused while gear stands in the sea, rigBlock; another kind of line is not)
  else if (J.what === 'slett'){ plan2Delete(o0); S.ops = o = plan3New({x:o0.ring.x, y:o0.ring.y}, rig, rig === 'line' ? {lk:'hyse', bait:'makrell'} : {}); if (!await far(o)) return {M:M.name, why:'fant ikke et nytt sted'}; }
  else if (!await far(o)) return {M:M.name, why:'fant ikke et nytt sted'};
  const s1 = Math.round((performance.now() - w0) / 1000), e = await new Promise(res => plan3Make(o, x => res(x || null))), s2 = Math.round((performance.now() - w0) / 1000); if (e) return {M:M.name, why:'ny plan: ' + e};
  if (J.what === 'hent'){ o.fetch = true; o.on = true; o.stop = null; o.held = null; o.hold = 0; o.run = null; o.paused = null; } else plan2Start(o);
  console.log('plan', Math.round(performance.now() - w0)); const seen = {}, t1 = S.t, tr = S.stats.trips; let gone = null, off = null;
  for (let h = 0; h < J.days * 6; h++){ const r = await LAB.play(240, 'closed', 5); if (r.left) return {M:M.name, why:'spilles ikke ferdig'}; const w = (S.ops || {}).run && S.ops.run.wait; if (w){ const k = w.no.replace(/[0-9]+[:.,][0-9]+/g, '#'); seen[k] = (seen[k] || 0) + 1; }
    if (gone == null && !old.some(x => sets().some(s => s.id === x.id))) gone = Math.round((S.t - t1) / 60); if (off == null && S.ops && !S.ops.on) off = Math.round((S.t - t1) / 60); }
  const st = old.map(x => sets().find(s => s.id === x.id)).filter(Boolean), A = LAB.answer(S.cur, J.days);
  return {M:M.name, old:old.length, n:old.map(x => x.n), igjen:st.length, timer:st.map(s => Math.round((S.t - s.tSet) / 60)), gone, off, trukket:old.filter(x => inn.has(x.id)).length, tapt:old.filter(x => (S.sets || []).some(s => s.id === x.id && s.lost)).length, turer:S.stats.trips - tr, land:A.landed, book:LAB.books ? LAB.books() : null, sier:Object.entries(seen).sort((a, b) => b[1] - a[1]).slice(0, 5), stop:(S.ops || {}).stop && S.ops.stop.no, err:(S.ops || {}).err, steder:(S.ops || {places:[]}).places.map(p => [p.id, p.k, p.n]), s:[s1, s2, Math.round((performance.now() - w0) / 1000)]}; }"""

async def main():
    a = argparse.ArgumentParser(); a.add_argument('--dager', type=int, default=3); a.add_argument('--arb', type=int, default=3); a.add_argument('--bare'); a.add_argument('--nr'); a.add_argument('--tid', action='store_true'); A = a.parse_args(); errs = []; t0 = time.time()
    async with async_playwright() as p:
        it = iter([c for c in CASES if (not A.bare or c[0] in A.bare.split(',')) and (not A.nr or str(CASES.index(c)) in A.nr.split(','))]); out = []
        async def work():
            b, pg = await LAB.page(p, errs, boot)
            if A.tid: pg.on('console', lambda m: print('  ', m.text[:200], flush=True) if m.text[:4] in ('satt', 'plan', 'time') else None)
            for what, t, rig, la, lo, *hav in it:
                r = await pg.evaluate(JS, dict(what=what, t=t, rig=rig, la=la, lo=lo, days=hav[2] if hav else A.dager, gla=hav[0] if hav else None, glo=hav[1] if hav else None)); out.append((what + ' ' + t, r)); print(what, t, rig, json.dumps(r, ensure_ascii=False)[:1200], flush=True)
            await b.close()
        await asyncio.gather(*[work() for _ in range(A.arb)])
    bad = [k for k, r in out if r.get('igjen') != 0 or r.get('tapt') != 0 or not r.get('old') or r.get('trukket') != r.get('old')]   # (every string from before hauled to the end, and none lost; the kontroll of D4-2, 02.01.2027: a lost one passed)
    print('OK  ' if out and not bad else 'FEIL', 'redskapet som sto i sjøen da planen ble laget på nytt, blir trukket', bad)
    # (the order carried out to its end, not only the gear: landed, home and off; or the plan on and gear set at the new place. The kontroll of D4-2, 02.01.2027)
    stopp = [(k, r) for k, r in out if k.startswith('ordrestopp')]; flytt = [(k, r) for k, r in out if k.startswith('ordreflytt')]
    if stopp: b2 = [(k, r) for k, r in stopp if not (r.get('kg', 0) > 0 and r.get('land', 0) > 0 and r.get('hold') == 0 and r.get('on') is False and r.get('off') is not None and r.get('st') == 'port' and r.get('port') == r.get('home') and r.get('sets') == 0)]; print('FEIL' if b2 else 'OK  ', '«Trekk, lever og stopp»: fangsten er levert, lasterommet tomt, båten ligger hjemme, planen er av og ingenting står ute', [(k, {x: r.get(x) for x in ('why', 'kg', 'land', 'hold', 'on', 'off', 'st', 'port', 'home', 'sets')}) for k, r in b2])
    if flytt: b3 = [(k, r) for k, r in flytt if not (r.get('moved') == [True] * 4 and r.get('on') is True and r.get('newSet') is not None)]; print('FEIL' if b3 else 'OK  ', '«Trekk og flytt»: planen er på og har satt på det nye stedet', [(k, {x: r.get(x) for x in ('why', 'moved', 'on', 'newSet')}) for k, r in b3])
    print('sidefeil', errs[:5], f'{time.time() - t0:.0f} s')
asyncio.run(main())
