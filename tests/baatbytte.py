"""Two wishes from Discord (14.12.2026, docs/systemer/handel-og-steder.md «Båtkjøpet bekreftes»; ui/phone/10-fartoy.js, 13c-megler.js,
14-act.js, core/03l-room.js rmBuy):
 1. A boat bought without a quota (Ecv: «kjøpte stor båt uten kvote») is said plainly in «Før du kjøper»: cod, haddock and saithe only as
    bycatch, what she earns on, and that a trade-in gives back 70 % of the hull. For the trade-in and for the fleet.
 2. The right moved to the new boat at a trade-in (Otilie: «bytte inn til samme båt og beholde kvota»): a third choice «Flytt til den nye
    båten» beside «Følger innbyttebåten» and «Behold som ledig hjemmel». The right, its structure quota and this year's catch on it end on
    the new boat in one purchase; the trade-in is the hull. A boat the length rule stops cannot be chosen, and says why.
Prints OK or FEIL per check."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _env import boot
from playwright.async_api import async_playwright

def ok(c): return 'OK  ' if c else 'FEIL'

# the boat market's sheet for the hull `k` at the yard where she lies (every tab is tried until the card is there)
SHEET = """(async (k) => { const w = () => new Promise(r => setTimeout(r, 120)); PHONE.show(false); renderActs(); DOCK.open('fartoy:marked'); await w();
  const dr = document.getElementById('drawerBody'), tap = s => { const e = dr.querySelector(s); if (e) e.click(); return !!e; };
  tap('[data-pa=mksel]:not([data-k])'); await w();
  const tabs = [...dr.querySelectorAll('[data-pa=mktab]')].map(e => e.dataset.s);
  for (const t of tabs){ tap('[data-pa=mktab][data-s=' + t + ']'); await w(); if (tap('[data-pa=mksel][data-k=' + k + ']:not([data-o])')){ await w(); return true; } }
  return false; })"""

# the company's own boat, an open-group sjark or one with the right h10 and its structure quota, 3.2 t of cod landed on it this year
SETUP = """((lic) => { const y = yearH(S.t / 60); S.boat.type = 'sjark'; applyVessel(); S.boat.status = 'port'; S.boat.berth = 'main'; S.cash = 9e6; S.loan = null; S.loanIN = null;
  S.sales = S.sales.length >= 3 ? S.sales : [{}, {}, {}]; S.fm = {n:99, kr:9e6, b:true}; S.licFree = []; S.order = null; S.hold = [];
  S.fleet = S.fleet.filter(v => v.id === S.cur); S.lic = null;
  if (lic){ const L = {id:'h10', hl:HJ.h10.hl, kpk:260, since:y - 2, from:'Ola, Husøy', st:[{id:'h10', kf:0.4, from:y - 1, until:y + 19}]}; licExtra(L); S.lic = L; S.quota = {y, torsk:3200, hyse:0, sei:0}; }
  storeVessel(curVessel()); })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await boot(pg)
        # the hulls: one of 11 m or more without a right (Ecv), and for the move one the right h10 may go to and one the length rule stops
        K = await pg.evaluate("""(() => { const ks = Object.keys(VESSELS).filter(k => { const V = VESSELS[k]; return !V.lock && V.cls !== 'hav' && k !== 'sjark'; });
          return {big:ks.find(k => VESSELS[k].len >= 11 && VESSELS[k].len < 15)}; })()""")
        print(ok(K['big']), 'the setup: a hull of 11 m or more', K)
        # 1. Ecv: the trade-in and the fleet, a big boat without a right. The first tap shows «Før du kjøper», and it says it plainly
        await pg.evaluate(SETUP, False); sh = await pg.evaluate(SHEET, K['big']); print(ok(sh), 'the sheet opens at the yard where she lies', sh)
        e1 = await pg.evaluate("""(async () => { const dr = document.getElementById('drawerBody'), w = () => new Promise(r => setTimeout(r, 120)), R = {};
          for (const ti of ['1', '0']){ const b = dr.querySelector('[data-pa=buy][data-ti="' + ti + '"]'); if (!b){ R[ti] = null; continue; } b.click(); await w();
            const box = dr.querySelector('[data-boatconfirm]'), n = box && box.querySelector('[data-noacc]'); R[ti] = {box:!!box, txt:n ? n.textContent : null, type:S.boat.type}; }
          return R; })()""")
        for ti, nm in (('1', 'the trade-in'), ('0', 'the fleet')):
            r = e1.get(ti) or {}; t = r.get('txt') or ''
            print(ok(r.get('box') and 'bifangst' in t and 'lange' in t and 'kveite' not in t and 'uer' not in t and 'Kvotemarkedet' in t and '70 %' in t and r.get('type') == 'sjark'),
                  'Ecv, ' + nm + ': «Før du kjøper» says no quota, bycatch only, what she earns on, the quota market and 70 % back, and nothing is bought on the first tap', {'txt': t[:200], 'type': r.get('type')})
        # a boat that keeps her access says nothing of it: the right h10 on her, the hull h10 may go to with the right moved
        await pg.evaluate(SETUP, True)
        K2 = await pg.evaluate("""(() => { const it = kmPack({v:curVessel(), kind:'right'}, S.t / 60), ks = Object.keys(VESSELS).filter(k => { const V = VESSELS[k]; return !V.lock && V.cls !== 'hav' && k !== 'sjark' && !V.isNew; });
          return {fits:ks.find(k => VESSELS[k].len < 11 && !kmLenWhy(it, VESSELS[k].len)), stops:ks.find(k => kmLenWhy(it, VESSELS[k].len))}; })()""")
        print(ok(K2['fits'] and K2['stops']), 'the hulls: one the right h10 may go to, one the length rule stops', K2)
        # 2. Otilie: «Flytt til den nye båten» on a hull the right may go to
        await pg.evaluate(SHEET, K2['fits'])
        m1 = await pg.evaluate("""(async () => { const dr = document.getElementById('drawerBody'), w = () => new Promise(r => setTimeout(r, 120)), tap = s => { const e = dr.querySelector(s); if (e) e.click(); return !!e; };
          const v = curVessel(), full = mbValue(v), lk = mbLicKr(v), R = {full, lk, price:VESSELS[S.boat.type].price};
          const ch = dr.querySelector('.ti-lic [data-pa=mbti][data-s=move]'); R.chip = ch ? {txt:ch.innerText, dis:ch.disabled} : null; if (!ch) return R;
          tap('.ti-lic [data-pa=mbti][data-s=move]'); await w(); R.on = (dr.querySelector('.ti-lic .chip-b.on') || {}).innerText || '';
          R.chg = (dr.querySelector('.chg[data-chg]') || {dataset:{}}).dataset.chg || null; R.chgTxt = (dr.querySelector('.chg[data-chg]') || {}).textContent || '';
          const c0 = S.cash, d0 = debt(), n0 = S.msgs.length; tap('[data-pa=buy][data-ti="1"]'); await w(); const box = dr.querySelector('[data-boatconfirm]'); R.noacc = !!(box && box.querySelector('[data-noacc]'));
          tap('[data-pa=buy][data-ti="1"]'); await w();
          R.type = S.boat.type; R.lic = S.lic ? {id:S.lic.id, st:(S.lic.st || []).length} : null; R.fu = !!(S.lic && S.lic.fu); R.torsk = S.quota && S.quota.torsk; R.free = (S.licFree || []).length;
          R.paid = Math.round(c0 - S.cash + debt() - d0); R.newPrice = VESSELS[S.boat.type].price;
          R.log = S.log.slice(-8).map(l => l.no).filter(t => /hjemmel|Hjemmel|kvot/i.test(t)).join(' | '); R.msgs = S.msgs.slice(n0).map(m => m.no.slice(0, 80));
          const e = document.querySelector('#buyMoment .bm-skip'); if (e) e.click(); DOCK.close(); return R; })()""")
        c = m1.get('chip') or {}
        print(ok(c and not c.get('dis') and 'Flytt til den nye båten' in c.get('txt', '')), 'the third choice «Flytt til den nye båten» is there and can be chosen', c)
        print(ok('Flytt til den nye båten' in m1.get('on', '') and m1.get('chg') == 'lukket' and not m1.get('noacc') and 'selgeren' not in m1.get('chgTxt', '')),
              'chosen, the card says she keeps her own quota after, and «Før du kjøper» has no warning', {k: m1.get(k) for k in ('on', 'chg', 'noacc')})
        print(ok(m1.get('type') == K2['fits'] and m1.get('lic') == {'id': 'h10', 'st': 1} and m1.get('torsk') == 3200 and m1.get('free') == 0 and not m1.get('fu')),
              'bought: the new boat has the right with its structure quota and the 3.2 t landed on it this year; no free right is left, and no free right\'s two-year promise on it', {k: m1.get(k) for k in ('type', 'lic', 'torsk', 'free', 'fu')})
        print(ok(abs(m1.get('paid', 0) - (m1.get('newPrice', 0) - (m1.get('full', 0) - m1.get('lk', 0)))) <= 2), 'the trade-in is the hull: the right is not sold with her', {k: m1.get(k) for k in ('paid', 'newPrice', 'full', 'lk')})
        print(ok('flyttet til' in m1.get('log', '') and not any('står uten båt' in t for t in m1.get('msgs', []))), 'the log says the right was moved, and no message says it stands without a boat', {'log': m1.get('log', '')[:200], 'msgs': m1.get('msgs')})
        # 3. the length rule: the hull the right may not go to, the choice is grey and says why
        await pg.evaluate(SETUP, True); await pg.evaluate(SHEET, K2['stops'])
        m2 = await pg.evaluate("""(() => { const ch = document.querySelector('#drawerBody .ti-lic [data-pa=mbti][data-s=move]'); return ch ? {txt:ch.innerText, dis:ch.disabled} : null; })()""")
        print(ok(m2 and m2['dis'] and 'Flytt til den nye båten' in m2['txt'] and len(m2['txt'].split('\n')) > 1), 'the length rule: the choice is grey and says why', m2)
        print('sidefeil', errs)
        await br.close()

asyncio.run(main())
