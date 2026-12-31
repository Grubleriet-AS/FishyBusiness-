# Driftsplan 4, D4-1a (docs/planer/driftsplan-4.md, 30.12.2026): does boat number two pay? The company's net over 30 game days with one boat
# and with two, played by the game: the crew's shares, interest, instalments, running costs and the changed access to the quota.
#   python3 tests/driftsplan4/planreder.py [--navn reder] [--dager 30] [--sted nord,sor] [--fro 5,6] [--rigg juksa,line] [--arb 3] [--vei T1,S1]
# The purchase is the game's own reckoning (deal, finance, licStart), with the least of your own money the bank takes. The gear and the hands
# aboard are given, and the gear is priced beside it. Needs the whole coast in the build (KYST_DIST).
# The cod quota of the year is fished in a few days with the best gear, so a month says nothing of the year: --dato 2028-01-02 --dager 360
# plays the year, and the net is shown before and after each boat's quota was taken, never as a payback time.
import argparse, asyncio, json, os, statistics as st, sys, time
os.environ.setdefault('KYST_LITE', '1')
from playwright.async_api import async_playwright
import _planlab as LAB   # (first: it puts tests/ on the path)
from _env import boot, OUT
PLACES = {'sor': (60.393, 5.312), 'midt': (67.285, 14.38), 'nord': (70.664, 23.68)}
# the ways: [what the player reads, the boats [type, a right of her own, you aboard], what is bought: (type, with a right, traded in)]
WAYS = {
 'T0': ('Trebåten alene, åpen gruppe, du om bord', [('trebat', 0, 1)], None),
 'T1': ('Trebåten (du) + plastsjark med rett', [('trebat', 0, 1), ('plastsjark', 1, 0)], ('plastsjark', 1, 0)),
 'T2': ('Plastsjark med rett (du) + trebåten ved kai', [('plastsjark', 1, 1), ('trebat', 0, 0, 'kai')], ('plastsjark', 1, 0)),
 'T3': ('Trebåten byttet i plastsjark med rett (du)', [('plastsjark', 1, 1)], ('plastsjark', 1, 1)),
 'S0': ('Sjarken med rett alene, du om bord', [('sjark', 1, 1)], None),
 'S1': ('Sjarken (du) + plastsjark uten rett', [('sjark', 1, 1), ('plastsjark', 0, 0)], ('plastsjark', 0, 0)),
 'S2': ('Sjarken (skipper) + plastsjark uten rett (du)', [('sjark', 1, 0), ('plastsjark', 0, 1)], ('plastsjark', 0, 0)),
 'S6': ('Som S2, men planen laget før du byttet båt', [('sjark', 1, 0), ('plastsjark', 0, 1)], ('plastsjark', 0, 0)),
 'S3': ('Sjarken byttet i garnsjark, retten med (du)', [('garnsjark', 1, 1)], ('garnsjark', 0, 1)),
 # (what a boat with no right may land all of: the anglerfish, on nets of 360 mm, south of 62° N; north of it closed until 20 May, § 39)
 'S5': ('Sjarken (du) + plastsjark uten rett, breiflabbgarn', [('sjark', 1, 1), ('plastsjark', 0, 0, 'breiflabb')], ('plastsjark', 0, 0)),
 'S4': ('Sjarken (du) + plastsjark med egen rett', [('sjark', 1, 1), ('plastsjark', 1, 0)], ('plastsjark', 1, 0)),
}
JS = """async J => {
  const w0 = performance.now(), base = J.key[0] === 'T' ? 'trebat' : 'sjark'; LAB.fresh(J.seed, Math.round((Date.UTC(...J.date) - EPOCH) / 6e4));
  const M = LAB.plantAt(J.la, J.lo, 'sjark'); S.home = M.id; LAB.seedRnd(5); LAB.boat(base, M.id, true, base === 'sjark'); Math.random = LAB.NAT;
  // the purchase: the least own money the game's own reckoning takes, from the boat she has now, with no debt from before
  let buy = null; if (J.buy){ const [t, lic, ti] = J.buy, R = lic ? LIC_OFFERS.find(o => o.ves === t) : null, price = VESSELS[t].price + (R ? licValue(R) : 0), tv = ti ? vesselValue(curVessel()) - (S.lic ? licValue(S.lic) : 0) : 0, inn = !!R && base === 'trebat';
    const s0 = S.sales; S.sales = Array(Math.max(BANK.notes, s0.length)).fill({}); const x = deal(price, tv, inn, 0); S.sales = s0; if (!x.ok) return {why:'kjøpet: ' + x.why}; const c0 = S.cash; finance(x, lic ? 180 : 120); buy = {price, tradeIn:Math.round(tv), own:Math.round(c0 - S.cash), loan:Math.round(debt()), pay:(S.loan ? S.loan.pay : 0) + (S.loanIN ? S.loanIN.pay : 0)}; }
  const made = [], right = S.lic; let gearKr = 0;
  for (let i = 0; i < J.boats.length; i++){ const [t, lic, me, own] = J.boats[i], kai = own === 'kai', rig = kai ? 'juksa' : own ? 'garn' : J.rig; if (i){ const v = newVesselObj(t, M.id, null); LAB.follow(v.id); }
    LAB.seedRnd(5 + 100 * i); const bought = J.buy && t === J.buy[0]; LAB.boat(t, M.id, !!me, !!lic); if (lic && !bought) S.lic = right; if (lic && bought){ if (J.buy[1]){ const O = LIC_OFFERS.find(o => o.ves === t); S.lic = {id:O.id, hl:O.hl, kpk:O.kpk, cod:O.cod, hyse:O.hyse, sei:O.sei}; licStart(S.lic); } else S.lic = right; }
    S.me = me ? S.cur : J.last && !i ? S.cur : 'ashore'; const n = LAB.gear(rig, 1, own && !kai ? {ty:own, mesh:360} : null); S.boatName = 'Båt ' + (i + 1); Math.random = LAB.NAT;
    if (bought) gearKr += rig === 'juksa' ? n * EQUIP.jukse.price : rig === 'line' ? n * LINE_KINDS.hyse.price + EQUIP.linehaler.price : n * (own ? NETTY[own].price : GPRICE.net) + (S.equip.garnhaler ? EQUIP.garnhaler.price : 0);
    // (each plan is made with you where you will be, but in S6: aboard the first boat while hers is made, and on the other from then on)
    if (kai){ S.crew = []; continue; }   // (she lies at the quay with nobody aboard and no plan: what keeping her costs)
    const pl = await LAB.plan(rig, M.id, null, false); made.push(pl.why || null); if (pl.why || !S.ops) return {why:(i ? 'båt 2: ' : '') + pl.why, buy}; plan2Start(S.ops); }
  { const mi = J.boats.findIndex(b => b[2]); S.me = mi < 0 ? 'ashore' : S.fleet[mi].id; } LAB.follow(S.fleet[0].id); S.energy = 100; LAB.count(); const T = await LAB.play(J.days * 1440, 'closed', J.seed, J.days > 60 ? 1440 : 2880);
  const A = LAB.all(J.days); LAB.off(true); const sum = {}; for (const v of A.v) for (const k in v.book) sum[k] = (sum[k] || 0) + v.book[k];
  return {buy, gearKr, sum, v:A.v, books:A.books, left:T.left, acc:S.fleet.map(v => withVessel(v, () => access())), wall:Math.round(performance.now() - w0)}; }"""

async def main():
    a = argparse.ArgumentParser(); a.add_argument('--navn', default='reder'); a.add_argument('--dager', type=int, default=30); a.add_argument('--sted', default='nord,sor'); a.add_argument('--fro', default='5,6'); a.add_argument('--rigg', default='juksa,line'); a.add_argument('--vei'); a.add_argument('--arb', type=int, default=3); a.add_argument('--dato', default='2028-03-06'); A = a.parse_args(); y, m, d = map(int, A.dato.split('-'))
    jobs = [dict(key=k, sted=s, la=PLACES[s][0], lo=PLACES[s][1], rig=r, seed=f, days=A.dager, date=[y, m - 1, d, 3], boats=w[1], buy=w[2], last=k == 'S6') for s in A.sted.split(',') for r in A.rigg.split(',') for f in map(int, A.fro.split(',')) for k, w in WAYS.items() if (not A.vei or k in A.vei.split(',')) and not (k == 'S5' and s != 'sor')]
    res, errs, it, t0 = [], [], iter(jobs), time.time()
    async with async_playwright() as p:
        async def worker():
            b, pg = await LAB.page(p, errs, boot); pg.set_default_timeout(7.2e6); n = 0
            for J in it:
                if n and n % 12 == 0: await b.close(); b, pg = await LAB.page(p, errs, boot)
                n += 1
                try: r = await asyncio.wait_for(pg.evaluate(JS, J), 7200 if A.dager > 60 else 900)
                except Exception as e: r = {'why': 'KRASJ: ' + str(e)[:300]}; await b.close(); b, pg = await LAB.page(p, errs, boot)
                res.append({**J, **r}); print(f'  {len(res)}/{len(jobs)} etter {time.time() - t0:.0f} s', flush=True) if len(res) % 10 == 0 else None
            await b.close()
        await asyncio.gather(*[worker() for _ in range(min(A.arb, len(jobs)))])
    json.dump(res, open(os.path.join(OUT, f'planreder-{A.navn}.json'), 'w'), ensure_ascii=False)
    bad = [r for r in res if r.get('books') and (abs(r['books']['cash']) > 0.01 or r['books']['cashErr'] or r['books']['qErr'])]
    print('OK  ' if not bad else 'FEIL', 'regnskapet stemmer', [(r['key'], r['sted'], r['books']) for r in bad[:3]]); print('OK  ' if all(not r.get('left') and not r.get('why') for r in res) else 'FEIL', 'alle er spilt til slutten', [(r['key'], r['sted'], r['rig'], r.get('why')) for r in res if r.get('why') or r.get('left')][:6]); print('sidefeil', errs[:5])
    show(res)

def show(res):
    """A line a way, per 30 game days, the mean of the seeds: net = after the shares, running costs and interest, before tax and instalments. Then
    each boat's days by the cod: before the year's ordinary quota, on the 10 % of the next year's, after both, or without a right to it."""
    res = [r for r in res if 'v' in r and not r.get('left')]
    # (the interest is booked with no boat named, so on the one you follow: it is the company's, and stands for itself. The company's net has it.
    # The prize from the skrei festival in March, 3 000-15 000 kr, 'annet', is luck once a year, and is in neither)
    com = lambda v: v['net'] - v['book'].get('annet', 0) - (v.get('red') or {}).get('kr', 0) + (v.get('red') or {}).get('foundKr', 0); own = lambda v: com(v) - sum(v['book'].get(k, 0) for k in ('renter', 'rente', 'regnskap'))
    print('\nkr per 30 spilldøgn                                                     netto (spenn)         per båt            lott    renter  mot én båt   egne penger, redskap, lån')
    for s, r in sorted({(x['sted'], x['rig']) for x in res}):
        N = {}
        for k, w in WAYS.items():
            X = [x for x in res if (x['sted'], x['rig'], x['key']) == (s, r, k)]
            if not X: continue
            D = X[0]['days']; f = 30 / D; net = [sum(com(v) for v in x['v']) * f for x in X]; N[k] = m = st.mean(net); b = X[0]['buy']; base = N.get(k[0] + '0'); av = lambda q: st.mean(x['sum'].get(q, 0) for x in X) * f
            per = '/'.join(f"{st.mean(own(x['v'][i]) for x in X) * f / 1000:.0f}" for i in range(len(X[0]['v'])))
            print(f"{s:5}{r:6} {k} {w[0]:50} {m:9.0f} ({min(net):.0f}–{max(net):.0f})  {per:12} {av('mannskap'):10.0f} {av('renter'):8.0f} {'' if base is None or k[1] == '0' else f'{m - base:+10.0f}':>10}   {'' if not b else f'{b["own"]:.0f}, {X[0]["gearKr"]}, {b["loan"]} (avdrag og renter {b["pay"]}/mnd)'}")
            for i in range(len(X[0]['v'])):
                V = [x['v'][i] for x in X]
                if any(v.get('hyre') for v in V): print(f"        {V[0]['t']}: av mannskapets del er {st.mean(v['hyre'] for v in V) * f:.0f} fast bestmannshyre")
                first = lambda v, p: next((n + 1 for n, z in enumerate(v['dag']) if z[5] in p), None)
                print(f"        {V[0]['t']}: ordinær torskekvote tatt dag {[first(v, (1, 2)) for v in V]}, også fleksen dag {[first(v, (2,)) for v in V]}")
                for p, nm in enumerate(('før ordinær kvote', 'på fleksen', 'kvote og fleks tatt', 'uten kvoterett')):
                    L = [z for v in V for z in v['dag'] if z[5] == p]; day = lambda j: sum(z[j] for z in L) / len(L)
                    if L: print(f"            {nm:20} {len(L) / len(V):5.0f} døgn, per døgn: {day(0):7.0f} kr, levert {day(1):6.0f} kg, sluppet ut {day(2):6.0f}, inndratt {day(3):5.0f}, fiske {day(4) / 60:4.1f} t")
if __name__ == '__main__': asyncio.run(main())
