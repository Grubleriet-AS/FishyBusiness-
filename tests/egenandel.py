"""How much one pays oneself for a boat (18.12.2026, code- on Discord: «Bør rettes opp i at man selv kan bestemme egenandel»; the purchase
had emptied the savings; ui/phone/10-fartoy.js ownPickRow, core/03-simulation.js deal's pick). In the box «Før du kjøper» the buyer picks
«Minst mulig», «Halvparten» or «Alt jeg kan» (the default, as before); the box keeps asking while one picks, and the purchase takes the
loan the choice gives and leaves the rest of the money. Fewer than three landing notes: no choice. Screenshots of the box in both formats
(KYST_SHOT=1). Prints OK or FEIL per check."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _env import boot
from playwright.async_api import async_playwright

def ok(c): return 'OK  ' if c else 'FEIL'

# the lic tab of the boat market at the yard, the offer `o` on the boat `k`; cash in the account and the savings
SHEET = """(([cash, spare, k, o, notes]) => { S.cash = cash; bankS().spare = spare; S.sales = notes ? [{}, {}, {}] : []; S.fm = {n:99, kr:9e6, b:true}; S.loan = null; S.loanIN = null; S.inUsed = true;
  renderActs(); DOCK.open('fartoy'); const dr = document.getElementById('drawerBody'), tap = s => { const e = dr.querySelector(s); if (e) e.click(); return !!e; };
  tap('[data-pa=mksel]:not([data-k])'); tap('[data-pa=mktab][data-s=lic]'); return tap('[data-pa=mksel][data-k=' + o + ']') || tap('[data-pa=mksel][data-k=' + k + '][data-o=' + o + ']'); })"""
BTN = "document.getElementById('drawerBody').querySelector('[data-pa=buylic][data-ti=\"0\"]')"

async def main():
    shot = os.environ.get('KYST_SHOT') == '1'
    async with async_playwright() as p:
        br = await p.chromium.launch(); errs = []
        for w, h in ([(1280, 800), (800, 1280)] if shot else [(1280, 800)]):
            pg = await br.new_page(viewport={'width': w, 'height': h})
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
            await boot(pg)
            await pg.evaluate(SHEET, [1000000, 7000000, 'kyst15', 'h14', True])
            r = await pg.evaluate("""(() => { const q = () => """ + BTN + """, dr = document.getElementById('drawerBody'); if (!q() || q().disabled) return {no:true};
              q().click(); const row = () => dr.querySelector('[data-ownpick]'), on = () => { const b = row() && row().querySelector('button.on'); return b ? b.dataset.v : null; };
              const first = {row:!!row(), on:on(), txt:row() ? row().textContent : ''};
              row().querySelector('[data-v="0"]').click(); const box = dr.querySelector('[data-boatconfirm]');
              const picked = {box:!!box, on:on(), txt:row() ? row().textContent : '', label:q().textContent};
              return {first, picked}; })()""")
            if r.get('no'):
                print('FEIL', 'the buy button for the fleet is missing or grey', r); continue
            print(ok(r['first']['row'] and r['first']['on'] == '1' and 'Alt jeg kan' in r['first']['txt']), 'the box asks how much one pays, «Alt jeg kan» chosen at first', r['first'])
            print(ok(r['picked']['box'] and r['picked']['on'] == '0' and r['picked']['label'].startswith('Bekreft kjøp') and 'Du betaler' in r['picked']['txt']),
                  'a pick keeps the box asking, «Minst mulig» chosen', r['picked'])
            if shot:
                await pg.evaluate("document.querySelector('[data-boatconfirm]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
                os.makedirs('tmp', exist_ok=True); await pg.screenshot(path='tmp/egenandel-%dx%d.png' % (w, h))
            b = await pg.evaluate("""(() => { const O = LIC_OFFERS.find(o => o.k === 'h14'), price = VESSELS[O.ves].price + licValue(O), x = deal(price, 0, innOK(), 0), sp0 = bankS().spare, c0 = S.cash;
              """ + BTN + """.click(); return {loan:S.loan ? Math.round(S.loan.bal) : 0, want:Math.round(x.bankL), own:Math.round(x.own), eq:Math.round(x.eqNeed), left:Math.round(Math.max(0, S.cash) + bankS().spare), had:Math.round(c0 + sp0), fleet:S.fleet.length}; })()""")
            print(ok(b['loan'] == b['want'] and b['own'] == b['eq'] and abs(b['left'] - (b['had'] - b['own'])) <= 2 ),
                  'the purchase lends what «Minst mulig» gives, the rest of the money stays, and the choice is back to «Alt jeg kan»', b)
            # the next purchase starts at «Alt jeg kan» again
            await pg.evaluate(SHEET, [1000000, 7000000, 'kyst15', 'h14', True])
            again = await pg.evaluate("(() => { const q = " + BTN + "; if (!q || q.disabled) return null; q.click(); const b = document.querySelector('#drawerBody [data-ownpick] button.on'); return b ? b.dataset.v : null; })()")
            print(ok(again == '1'), 'after a purchase the choice is back to «Alt jeg kan»', again)
            if not shot or (w, h) == (800, 1280):
                # fewer than three landing notes: no choice in the box
                await pg.evaluate(SHEET, [4e7, 0, 'kyst15', 'h14', False])
                n = await pg.evaluate("(() => { const q = " + BTN + "; if (!q || q.disabled) return {no:true}; q.click(); return {row:!!document.querySelector('#drawerBody [data-ownpick]'), box:!!document.querySelector('#drawerBody [data-boatconfirm]')}; })()")
                print(ok(n.get('box') and not n.get('row')), 'fewer than three landing notes: the box has no choice', n)
            await pg.close()
        print(ok(errs == []), 'page errors', errs[:3])
        await br.close()

asyncio.run(main())
