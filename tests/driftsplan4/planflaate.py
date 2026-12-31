# Driftsplan 4, D4-1a (docs/planer/driftsplan-4.md, 30.12.2026): companies of 1, 2, 5 and 10 boats on the operations plan, as it is.
#   python3 tests/driftsplan4/planflaate.py tid [--strup 4]        how long 8, 24 and 56 hours away take to play, with 1, 2, 5 and 10 boats, on a
#                                                      processor slowed --strup times (CDP), a bit at a time as the game's tick does it
#   python3 tests/driftsplan4/planflaate.py vanskelig [name ...]   the hard cases, one company a case, with the books checked in each
# Needs the whole coast in the build (KYST_DIST). A line «OK» or «FEIL» is a check of the game as it should be; the red ones are what
# D4-1b mends, and are named in the plan document. tid is run alone, with nothing else on the machine.
import argparse, asyncio, json, os, sys, time
os.environ.setdefault('KYST_LITE', '1')
from playwright.async_api import async_playwright
import _planlab as LAB   # (first: it puts tests/ on the path)
from _env import boot, OUT
ok = lambda c: 'OK  ' if c else 'FEIL'
N = (70.664, 23.68)
def boats(n, **k):   # sjarks with a right, line and nets by turns, at the plants round Hammerfest
    return [dict(t='sjark', rig='line' if i % 2 == 0 else 'garn', la=N[0], lo=N[1], **k) for i in range(n)]

async def tid(p, A, errs):
    print('båter  timer borte  spilldøgn  ventet på skjermen  regnetid  per båt og døgn   (strupet %d×)' % A.strup); rows = []
    for n in (1, 2, 5, 10):
        b, pg = await LAB.page(p, errs, boot); cdp = await pg.context.new_cdp_session(pg)
        made = await pg.evaluate("L => LAB.fleet(L, 5)", boats(n)); why = [m['why'] for m in made if m['why']]
        await pg.evaluate("LAB.count(); storeVessel(curVessel()); window.S0 = JSON.stringify(S)")
        for h in (8, 24, 56):
            await cdp.send('Emulation.setCPUThrottlingRate', {'rate': A.strup})
            r = await pg.evaluate("""async ([h, first]) => { if (!first){ const S1 = JSON.parse(S0); for (const k of Object.keys(S)) if (!(k in S1)) delete S[k]; Object.assign(S, S1); bindVessel(curVessel()); DRBUSY.clear(); DRBUSY_T.clear(); }
              LAB.off(true); const T = await LAB.play(h * 360, 'closed', 5, 3000); return Object.assign(T, {trips:S.fleet.map(v => vget(v, 'ops').stats.sum.trips)}); }""", [h, h == 8])
            await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
            d = h / 4; rows.append(dict(n=n, h=h, strup=A.strup, why=why, **r)); print(f"{n:5} {h:12} {d:10.0f} {r['ms'] / 1000:16.1f} s {r['busy'] / 1000:8.1f} s {r['busy'] / n / d:12.0f} ms   turer {r['trips']}{'  IKKE FERDIG' if r['left'] else ''}{' ' + str(why) if why else ''}", flush=True)
        await b.close()
    json.dump(rows, open(os.path.join(OUT, 'planflaate-tid.json'), 'w'))

def books(R):
    B = R['books']; return ok(abs(B['cash']) < 0.01 and not B['cashErr'] and not B['qErr'] and all(abs(v['fishErr']) < 0.5 and abs(v['odd']) <= 1 for v in R['v']))
def lines(R):
    for v in R['v']: print(f"     {v['id']} {v['t']} {v['rig']:6} turer {v['trips']} levert {v['landed']} kg netto {v['net']} kr, inndratt {v['conf']} kg, borte utenom levering {v['gone']} kg, redskap i sjøen {v['gear']}, nå {v['status']}{' ' + v['wait'] if v['wait'] else ''}{'' if v['on'] else ' AV'}{f' STÅR FAST {v['stillH']} t' if v['stillH'] > 3 else ''} {[s[1] for s in v['stops']]} {[k + '×' + str(n['n']) for k, n in v['notes'].items()][:6]}")

# ---- the hard cases. Each: (what the player sees, the function)
async def diesel(pg):
    """Five boats need diesel, and the money is enough for three."""
    R = await pg.evaluate("""async L => { const made = await LAB.fleet(L, 5); for (const v of S.fleet) withVessel(v, () => { S.boat.fuel = BOAT.fuelCap * 0.06; });
      const need = S.fleet.map(v => withVessel(v, () => Math.round((BOAT.fuelCap - S.boat.fuel) * fuelPrice(portById(S.boat.port), S.t / 60))));
      S.cash = Math.round(need.slice(0, 3).reduce((a, x) => a + x, 0) * 1.02); S.form = 'ENK'; LAB.count(); let low = S.cash; const c0 = S.cash; const st = step; const neg = {}, bk = bookAll; window.bookAll = function(parts, no){ const r = bk.apply(this, arguments); if (S.cash < 0 && r < 0){ const k = String(no).slice(0, 40); (neg[k] = neg[k] || {n:0, kr:0}).n++; neg[k].kr += r; } return r; }; window.step = function(){ const r = st.apply(this, arguments); low = Math.min(low, S.cash); return r; };
      const T = await LAB.play(4 * 1440, 'closed', 5); window.step = st; window.bookAll = bk; return Object.assign(LAB.all(4), {T, neg, need, c0, low:Math.round(low), kk:kkLimit(), made}); }""", boats(5))
    print(f"   trengte {R['need']} kr diesel, hadde {R['c0']} kr, kassakreditt {R['kk']} kr; laveste på konto {R['low']} kr; trukket med minus på konto: {R['neg']}"); lines(R)
    print(books(R), 'regnskapet stemmer', R['books']); print(ok(R['low'] >= -R['kk'] - 1), 'kassa går aldri under det rederiet har lov til å bruke')
    print('   lavest på tanken (L), minutter tom, minutter i drift:', [(v['id'], v['fuelMin'], v['empty'], v['adrift']) for v in R['v']])
    print(ok(not any(v['empty'] or v['adrift'] for v in R['v'])), 'ingen båt var tom for drivstoff ett eneste minutt, før eller etter en levering')
    print(ok(all(v['trips'] > 0 for v in R['v'])), 'alle fem kommer i gang når den første fangsten er solgt')

async def ulikt(pg):
    """Two boats of the same type, one with line and one with nets, each with her own plan."""
    R = await pg.evaluate("""async L => { await LAB.fleet(L, 5); LAB.count(); const K = {}; const st = step; window.step = function(){ const r = st.apply(this, arguments); for (const s of S.sets) (K[s.vid] = K[s.vid] || {})[s.kind] = 1; return r; };
      const T = await LAB.play(5 * 1440, 'closed', 5); window.step = st; return Object.assign(LAB.all(5), {T, K, own:S.fleet.map(v => { const g = vget(v, 'pgear'), o = vget(v, 'ops'); return [o.rig, g.lines.hyse.n, (g.nets || []).reduce((a, x) => a + x.n, 0), S.sets.filter(s => s.vid === v.id).reduce((a, s) => a + s.n, 0)]; })}); }""", boats(2))
    lines(R); ids = [v['id'] for v in R['v']]; print('   redskap satt:', R['K'], ' om bord (rigg, stamper, garn, i sjøen):', R['own'])
    print(books(R), 'regnskapet stemmer', R['books'])
    print(ok(list(R['K'].get(ids[0], {})) == ['line'] and list(R['K'].get(ids[1], {})) == ['garn']), 'hver båt setter bare sitt eget redskap')
    print(ok(all(v['trips'] > 0 for v in R['v'])), 'begge leverer')

async def motor(pg):
    """The engine of one of ten boats stops for two days."""
    R = await pg.evaluate("""async L => { await LAB.fleet(L, 5); LAB.count(); await LAB.play(10 * 60, 'closed', 5); const v = S.fleet[2], b = vget(v, 'boat'), was = b.status; b.prev = b.status === 'port' ? 'idle' : b.status; b.status = 'engine'; b.engineUntil = S.t + 2 * 1440;
      const T = await LAB.play(4 * 1440 - 600, 'closed', 6); return Object.assign(LAB.all(4), {T, was, hit:v.id}); }""", boats(10))
    print('   motoren stoppet på', R['hit'], 'mens hun var', R['was']); lines(R); print(books(R), 'regnskapet stemmer', R['books'])
    print(ok(all(v['trips'] > 0 for v in R['v'] if v['id'] != R['hit'])), 'de ni andre går og leverer')
    h = next(v for v in R['v'] if v['id'] == R['hit']); print(ok(h['trips'] > 0 or h['status'] != 'engine'), 'båten med motorstopp går videre etterpå', [h['status'], h['trips'], h['wait']])

async def bytte(pg):
    """You go to another boat on the page while a plan is being made."""
    R = await pg.evaluate("""async L => { await LAB.fleet(L, 5); LAB.count(); const [a, b] = S.fleet;
      // (the other boat has line gear too, as most players' boats have more than one: then nothing stops the plan from being made with hers)
      LAB.follow(b.id); S.equip.linehaler = true; { const l = S.pgear.lines.hyse; l.n = l.baited = 10; l.bt = {makrell:10}; } LAB.follow(a.id); const c = {...vget(a, 'ops').ring}, bRing = JSON.stringify(vget(b, 'ops').ring), bPl = JSON.stringify(vget(b, 'ops').places.map(q => [q.k, q.n, q.lk])); const out = [];
      // the sea round the ring forgotten, so the making waits for it as on a phone, and the other boat followed in that wait
      for (const ms of [0, 40, 400]){ LAB.follow(a.id); S.ops = null; const o = S.ops = plan3New(c, 'line', {lk:'hyse', bait:'makrell'}); for (const pk of MAPD.packs) if ((pk.kind === 'sim' || pk.kind === 'chart') && pk.buf) await mapDrop(pk);
        const f = window.fetch; window.fetch = async (...x) => { await new Promise(r => setTimeout(r, 250)); return f(...x); };
        const q = new Promise(res => plan3Make(o, e => res(e || null))); await new Promise(r => setTimeout(r, ms)); LAB.follow(b.id); const err = await Promise.race([q, new Promise(r => setTimeout(() => r('ingen svar på 60 s'), 60000))]); window.fetch = f;
        const oa = a.ops, ob = vget(b, 'ops'); out.push({ms, err:Array.isArray(err) ? err[0] : err, a:oa && {rig:oa.rig, made:!!oa.made, building:!!oa.building, k:(oa.places || []).map(q => [q.k, q.n, q.lk])}, arig:a.boat.rig, bmat:b.id === S.cur ? S.crew.map(c => [c.name, !!c.sk, !!c.mate]) : null, bSame:JSON.stringify(ob.ring) === bRing && JSON.stringify(ob.places.map(q => [q.k, q.n, q.lk])) === bPl, brig:S.boat.rig, cur:S.cur === b.id}); }
      return out; }""", boats(2))
    for r in R: print('   byttet etter', r['ms'], 'ms:', json.dumps(r, ensure_ascii=False))
    print(ok(all(r['bSame'] and r['brig'] == 'garn' for r in R)), 'den andre båten beholder planen, plassene og riggen sin')
    print(ok(all(r['a'] and r['a']['made'] and not r['err'] and r['a']['k'] and all(k[2] == 'hyse' and k[1] > 0 for k in r['a']['k'] if k[0] == 'felt') and sum(k[1] for k in r['a']['k']) == 24 for r in R)), 'planen blir laget for båten den ble bestilt for, med hennes 24 stamper')

async def kvote(pg):
    """The quota runs out with the nets in the sea: just under it, and far over the 10 per cent."""
    for left, nm in ((1500, '1 500 kg igjen'), (-1, 'bare 200 kg igjen av fleksen')):
        R = await pg.evaluate("""async ([L, left]) => { await LAB.fleet(L, 5); LAB.count(); await LAB.play(20 * 60, 'closed', 5); const out = mySets().length, H = S.t / 60, q = quotaState(), own = codOwn(S.lic, H), max = codLimitNow(H); q.torsk = left > 0 ? own - left : max - 200; const q0 = q.torsk;
          const T = await LAB.play(6 * 1440, 'closed', 6), z = quotaState(); return Object.assign(LAB.all(7), {T, out, own:Math.round(own), max:Math.round(max), q0:Math.round(q0), q1:Math.round(z.torsk), kvote:LAB.C.v[S.cur].q, said:(S.msgs || []).filter(m => m.t >= S.t - 6 * 1440 && /inndra|over kvoten|kvoten/i.test(String(m.no || m.txt || ''))).length, over:codOverKg(S.lic, S.t / 60, z)}); }""", [boats(2)[1:], left])
        print(f"   {nm}: {R['out']} garnlenker sto ute. Kvote {R['own']} kg, med fleks {R['max']} kg; ført {R['q0']} → {R['q1']} kg"); lines(R); print('   torsken:', {k: round(x) for k, x in (R['kvote'] or {}).items()})
        print(books(R), 'regnskapet og kvoten stemmer', R['books']); print(ok(R['q1'] <= R['max'] + 1), 'aldri mer på kvoten enn kvoten og fleksen')
        v = R['v'][0]; print(f"MÅLT av {v['landed']} kg landet etterpå ble {v['conf']} kg inndratt (valg V5: planen fisker videre når kvoten er tatt), og spilleren fikk beskjed {R['said']} ganger")

async def lukket(pg):
    """The game is closed in the middle of setting, hauling and landing, and opened again."""
    for want, nm in (('set', 'setting'), ('haul', 'trekking'), ('land', 'lossing')):
        await pg.evaluate("""async ([L, want]) => { await LAB.fleet(L, 5); LAB.count(); for (let i = 0; i < 4 * 1440; i++){ await LAB.play(1, 'open', 5 + i); const b = S.boat; if (want === 'land' ? b.land : b.gop && b.gop.op === want && b.gop.done > 0) break; } LAB.off(true); save(); }""", [boats(2), want])
        J = """() => { storeVessel(curVessel()); return JSON.stringify({t:S.t, cash:Math.round(S.cash), hold:S.fleet.map(v => Math.round(vget(v, 'hold').reduce((a, x) => a + x.kg, 0) * 10) / 10), sets:(S.sets || []).map(s => [s.id, s.vid, s.n]), quota:S.fleet.map(v => (vget(v, 'quota') || {}).torsk || 0), nets:S.fleet.map(v => ((vget(v, 'pgear') || {}).nets || []).reduce((a, x) => a + x.n, 0)), tubs:S.fleet.map(v => vget(v, 'pgear').lines.hyse.n), gop:S.fleet.map(v => { const g = vget(v, 'boat').gop; return g ? [g.op, Math.round(g.done * 10) / 10] : null; }), land:S.fleet.map(v => !!vget(v, 'boat').land), on:S.fleet.map(v => !!vget(v, 'ops').on)}); }"""
        a = json.loads(await pg.evaluate(J)); await pg.evaluate("sessionStorage.setItem('labhold', '1')"); await pg.reload()
        await pg.wait_for_function("typeof S !== 'undefined' && S && S.fleet && S.fleet.length > 0 && SIMREADY", timeout=90000); z = json.loads(await pg.evaluate(J)); await LAB.inject(pg)
        diff = {k: (a[k], z[k]) for k in a if a[k] != z[k]}; print(f'   lukket under {nm}: {a["gop"]} lossing {a["land"]}, om bord {a["hold"]} kg'); print(ok(not diff), 'alt er som da spillet ble lukket', diff)
        R = await pg.evaluate("""async () => { LAB.count(); const T = await LAB.play(3 * 1440, 'closed', 9); return Object.assign(LAB.all(3), {T, stuck:S.sets.filter(s => S.t - s.tSet > 72 * 60).length, left:S.sets.filter(s => s.hauling && !S.fleet.some(v => (vget(v, 'boat').gop || {}).sid === s.id)).length}); }""")
        lines(R); print(books(R), 'regnskapet stemmer etterpå', R['books']); print(ok(all(v['trips'] > 0 for v in R['v']) and not R['stuck']), 'begge båtene går videre og leverer, og intet redskap blir glemt', R['stuck'])

async def aarsskifte(pg):
    """New Year while you are away: one boat over her cod quota, one with much left, nets and line in the sea."""
    R = await pg.evaluate("""async L => { const t = Math.round((Date.UTC(2028, 11, 29, 3) - EPOCH) / 6e4); await LAB.fleet(L, 5, t); LAB.count(); const H = S.t / 60, was = S.fleet.map((v, i) => withVessel(v, () => { const q = quotaState(), own = codOwn(S.lic, H); q.torsk = i ? own * 0.5 : own * 1.05; return [Math.round(own), Math.round(q.torsk)]; }));
      const T = await LAB.play(5 * 1440, 'closed', 5), H1 = S.t / 60; return Object.assign(LAB.all(5), {T, was, y:yearH(H1), now:S.fleet.map(v => withVessel(v, () => { const q = quotaState(); return [q.y, Math.round(codOwn(S.lic, H1)), Math.round(codCarry(S.lic, H1)), Math.round(q.torsk)]; })), kv:S.fleet.map(v => LAB.C.v[v.id].q), log:S.log.filter(e => /fleks/i.test(e.no)).map(e => e.no)}); }""", boats(2))
    print('   før (kvote, landet):', R['was'], ' etter (år, kvote, fleks med over, landet):', R['now']); print('  ', R['log'][:4]); lines(R); print(books(R), 'regnskapet og kvoten stemmer', R['books'])
    print(ok(all(x[0] == R['y'] for x in R['now']) and R['now'][0][2] < 0 < R['now'][1][2]), 'overfisket trekkes fra og den ubrukte legges til i det nye året'); print(ok(all(v['trips'] > 0 for v in R['v'])), 'begge båtene går gjennom nyttår')

async def feil(pg):
    """An error in one boat's minute: the others go on, and nothing is paid twice (the plan's own demand, D4-1b)."""
    R = await pg.evaluate("""async L => { await LAB.fleet(L, 5); LAB.count(); await LAB.play(60, 'closed', 5); const bad = S.fleet[1].id, vs = vesselStep, n = {}; window.vesselStep = function(){ n[S.cur] = (n[S.cur] || 0) + 1; if (S.cur === bad){ bookAll({diesel:-1000}, 'Prøvetrekk', 'Test'); throw new Error('prøvefeil'); } return vs.apply(this, arguments); };
      let thrown = 0; for (let i = 0; i < 30; i++){ try { step(); } catch (e){ if (!/prøvefeil/.test(e.message)) throw e; thrown++; } } window.vesselStep = vs;
      return {bad, ids:S.fleet.map(v => v.id), n, thrown, paid:-(LAB.C.v[bad].book.diesel || 0), cur:S.cur}; }""", boats(5))
    print('   minutter spilt per båt av 30:', [R['n'].get(i, 0) for i in R['ids']], ' trukket for båten som feiler:', R['paid'], 'kr')
    print(ok(all(R['n'].get(i, 0) == 30 for i in R['ids'] if i != R['bad'])), 'de andre båtene får alle minuttene sine'); print(ok(R['paid'] <= 1000), 'det som er betalt før feilen, betales ikke om igjen', R['paid'])

async def slutt(pg):
    """How much of the confiscation a skipper could have saved: the same start with four strings of nets in the sea, and the ways to go on."""
    tab = {}
    for left, nm in ((1500, 'ordinær kvote: 1 500 kg igjen'), (0, 'ordinær kvote nettopp tatt, hele fleksen igjen'), (-1, '200 kg igjen av fleksen')):
        for way, wn in (('dagens', 'som i dag: setter på nytt'), ('fleks', 'setter til fleksen er tatt, så ikke mer'), ('ord', 'setter til ordinær kvote er tatt, så ikke mer'), ('vent', 'trekker ved vanlig ståtid, setter ikke'), ('hent', '«Hent redskapet» med en gang')):
            if way == 'ord' and left <= 0: continue   # (it is taken: the same as «vent»)
            RR = []
            for seed in (5, 6):
                RR.append(await pg.evaluate("""async ([L, left, way, seed]) => { await LAB.fleet(L, 5); LAB.count(); await LAB.play(20 * 60, 'closed', 5); const o = S.ops, out = mySets().length, H = S.t / 60, q = quotaState(), own = codOwn(S.lic, H), max = codLimitNow(H); q.torsk = left >= 0 ? own - left : max - 200;
                  // (the day laid as the plan lays it, with nothing set and no string set again: what «lever og vent» would ask of it)
                  const pd = window.planDay; const lim = {vent:() => 0, ord:codQuotaNow, fleks:H => codLimitNow(H)}[way], cod = () => (quotaState().torsk || 0) + S.hold.reduce((a, x) => a + (x.sp === 'torsk' ? x.kg : 0), 0);
                  if (lim) window.planDay = function(){ const D = pd.apply(this, arguments); if (cod() < lim(S.t / 60) - 1) return D; D.steps = D.steps.filter(s => s.k !== 'sett' && s.k !== 'sok'); for (const s of D.steps) if (s.k === 'trekk') s.reset = false; return D; };
                  if (way === 'hent'){ plan2Abort(o); o.fetch = true; o.on = true; o.stop = null; o.held = null; o.hold = 0; o.run = null; o.paused = null; }   // (05d-plan2.js fetch)
                  // (from here on: what the hold has now is with it, as the skipper has it to land)
                  LAB.count(); const h0 = holdTotal(); let sets = 0; const ids = new Set(mySets().map(s => s.id)), st = window.step; window.step = function(){ const r = st.apply(this, arguments); for (const s of mySets()) if (!ids.has(s.id)){ ids.add(s.id); sets++; } return r; };
                  await LAB.play(6 * 1440, 'closed', seed); window.step = st; window.planDay = pd; return Object.assign(LAB.all(6), {out, sets, h0:Math.round(h0), igjen:Math.round(max - q.torsk), fleks:Math.round(Math.max(0, quotaState().torsk - own) - Math.max(0, max - 200 - own) * (left < 0 ? 1 : 0))}); }""", [boats(2)[1:], left, way, seed]))
            v = [r['v'][0] for r in RR]; m = lambda k: sum(x[k] for x in v) / len(v); tab[(left, way)] = m('conf')
            print(f"   {nm:48} {wn:40} landet {m('landed'):6.0f} kg, av neste års kvote {sum(x['fleks'] for x in RR) / len(RR):5.0f}, inndratt {m('conf'):6.0f} ({100 * m('conf') / max(1, m('landed')):.0f} %), netto {m('net'):7.0f} kr, satt på nytt {sum(r['sets'] for r in RR) / len(RR):.0f}, i sjøen til slutt {m('gear'):.1f}, om bord {m('hold1'):.0f} kg", flush=True)
            print('   ', ok(all(books(r) == 'OK  ' for r in RR) and (way not in ('vent', 'hent') or all(r['sets'] == 0 and r['v'][0]['gear'] == 0 for r in RR))), 'regnskapet stemmer' + (', ingenting satt på nytt og ingenting igjen i sjøen' if way in ('vent', 'hent') else ''))
        d = tab[(left, 'dagens')]; print(f"MÅLT {nm}: av {d:.0f} kg inndratt kunne skipperen spart {d - tab[(left, 'vent')]:.0f} kg ved ikke å sette på nytt, og {d - tab[(left, 'hent')]:.0f} kg ved å hente med en gang")

CASES = [('slutt', slutt), ('diesel', diesel), ('ulikt', ulikt), ('motor', motor), ('bytte', bytte), ('kvote', kvote), ('lukket', lukket), ('aarsskifte', aarsskifte), ('feil', feil)]

async def main():
    a = argparse.ArgumentParser(); a.add_argument('hva', choices=['tid', 'vanskelig']); a.add_argument('navn', nargs='*'); a.add_argument('--strup', type=int, default=4); A = a.parse_args(); errs = []
    async with async_playwright() as p:
        if A.hva == 'tid': await tid(p, A, errs)
        else:
            for nm, f in CASES:
                if A.navn and nm not in A.navn: continue
                print(f'== {nm}: {f.__doc__}', flush=True); t = time.time(); b, pg = await LAB.page(p, errs, boot)
                try: await asyncio.wait_for(f(pg), 600)
                except Exception as e: print('FEIL', nm, 'stoppet:', str(e)[:600])
                print(f'   ({time.time() - t:.0f} s)', flush=True); await b.close()
    print('sidefeil', errs[:6])
asyncio.run(main())
