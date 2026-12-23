"""The boat purchase confirmed (28.11.2026, docs/systemer/handel-og-steder.md «Båtkjøpet bekreftes»; ui/phone/10-fartoy.js boatBtn): the
first tap on a boat's buy button buys nothing and shows «Før du kjøper» with the loans, the monthly payment and «cannot be undone»; the
second tap buys. The card says where a 21 m boat may not fish (lenArea), «too little equity» is explained in figures, and a loan that
gets nothing new keeps its own monthly payment in the sum. Since 01.12.2026 (Julian on Discord: «hvis jeg selger kvota mi, får jeg 9 mill,
trenger jeg da mer egenkapital …»): «the bank lends no more» in figures, the bank's loan paid down by any amount, the balance's line «Verdien
av rederiet», what is missing when the debt is over the limit already, the amount from the field the player wrote in, and the quota sale saying the money goes to the account and the loan stays. Prints OK or FEIL per check."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _env import boot
from playwright.async_api import async_playwright

def ok(c): return 'OK  ' if c else 'FEIL'

# the lic tab of the boat market on the boat at the yard in Finnsnes, the offer with the right `o` on the boat `k`
SHEET = """(([cash, k, o, inUsed]) => { S.cash = cash; S.sales = S.sales.length >= 3 ? S.sales : [{}, {}, {}]; S.fm = {n:99, kr:9e6, b:true}; if (inUsed) S.inUsed = true; else delete S.inUsed;
  renderActs(); DOCK.open('fartoy'); const dr = document.getElementById('drawerBody'), tap = s => { const e = dr.querySelector(s); if (e) e.click(); return !!e; };
  tap('[data-pa=mksel]:not([data-k])'); tap('[data-pa=mktab][data-s=lic]'); return tap('[data-pa=mksel][data-k=' + o + ']') || tap('[data-pa=mksel][data-k=' + k + '][data-o=' + o + ']'); })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await boot(pg)
        # 1. the first tap asks and buys nothing, the second buys
        await pg.evaluate(SHEET, [3e6, 'kyst15', 'h14', False])
        r1 = await pg.evaluate("""(() => { const dr = document.getElementById('drawerBody'), q = () => dr.querySelector('[data-pa=buylic][data-ti="1"]'), t0 = S.boat.type, c0 = S.cash;
          const before = {box:!!dr.querySelector('[data-boatconfirm]'), label:q().textContent}; q().click();
          const box = dr.querySelector('[data-boatconfirm]'), after = {type:S.boat.type, paid:c0 - S.cash, box:!!box, txt:box ? box.textContent : '', label:q().textContent};
          q().click(); return {before, after, bought:S.boat.type !== t0, type:S.boat.type}; })()""")
        print(ok(not r1['before']['box'] and 'Bekreft' not in r1['before']['label']), 'before a tap: no box, the button says buy', r1['before'])
        print(ok(r1['after']['type'] != 'kyst15' and r1['after']['paid'] == 0 and r1['after']['box'] and r1['after']['label'].startswith('Bekreft kjøp')
                 and 'Lån:' in r1['after']['txt'] and 'i måneden' in r1['after']['txt'] and 'Kjøpet kan ikke angres' in r1['after']['txt'] and 'Kystfondet' in r1['after']['txt']),
              'the first tap buys nothing: the box with the loans, the monthly payment, Kystfondet and «cannot be undone», the button «Bekreft kjøp»', r1['after'])
        print(ok(r1['bought'] and r1['type'] == 'kyst15'), 'the second tap buys', {'type': r1['type']})
        # 2. where a 21 m boat may not fish, now and after; too little equity in figures, with the top-up used
        await pg.evaluate("(() => { S.boat.type = 'skiff'; applyVessel(); S.lic = null; S.loan = null; S.loanIN = null; S.fleet.forEach(v => { if (v.id !== S.cur) v.lic = null; }); })()")
        await pg.evaluate(SHEET, [200000, 'kyst21', 'h20', True])
        r2 = await pg.evaluate("""(() => { const dr = document.getElementById('drawerBody'), a = [...dr.querySelectorAll('[data-area]')].map(e => e.textContent), e = dr.querySelector('[data-eqdetail]');
          return {area:a, eq:e ? e.textContent : null}; })()""")
        print(ok(r2['area'] and all('fjordlinjene' in t and 'grunnlinjen' in t for t in r2['area'])), 'the card says where the 21 m boat may not fish', r2['area'][:1])
        print(ok(r2['eq'] and 'Slik er det regnet' in r2['eq'] and '20 %' in r2['eq'] and 'Du trenger' in r2['eq'] and 'brukt' in r2['eq']), 'too little equity in figures, and the top-up is used', r2['eq'])
        # 3. a loan that gets nothing new keeps its payment (the kontroll 28.11.2026): Kystfondet's loan, no new top-up (it is used), the
        # bank lends the rest over 15 years; the sum is that annuity plus the old loan's own 7 777 kr, not the old balance over ten years
        await pg.evaluate("(() => { S.loanIN = {bal:500000, rate:0.089, pay:7777, next:S.t + 9999}; S.loan = null; })()"); await pg.evaluate(SHEET, [8e6, 'kyst21', 'h20', True])
        r3 = await pg.evaluate("""(() => {
          const O = LIC_OFFERS.find(o => o.k === 'h20'), price = VESSELS[O.ves].price + licValue(O), x = deal(price, mbValue(curVessel()), innOK());
          const r = LOANS.loan.rate / 12, ann = Math.round(x.bankL * r / (1 - Math.pow(1 + r, -180))), want = kr(ann + 7777), wrong = kr(ann + Math.round(500000 * 0.089 / 12 / (1 - Math.pow(1 + 0.089 / 12, -120))));
          const dr = document.getElementById('drawerBody'), q = () => dr.querySelector('[data-pa=buylic][data-ti="1"]'); if (!q() || q().disabled) return {why:x.why, ok:x.ok};
          q().click(); const box = dr.querySelector('[data-boatconfirm]'), t = box ? box.textContent : ''; return {ok:x.ok, inL:x.inL, bankL:x.bankL, want, wrong, has:t.includes(want), hasWrong:t.includes(wrong)}; })()""")
        print(ok(r3.get('has') and not r3.get('hasWrong')), 'the monthly payment: the new bank loan plus the old Kystfondet loan\'s own payment', r3)
        # 4. the bank lends no more, in figures (01.12.2026): a loan far over the fleet, money enough for the equity; the debt after and the
        # limit the card states are deal()'s own, and what is missing is the difference (the last card: for the fleet, no trade-in)
        await pg.evaluate("(() => { S.loanIN = null; S.loan = {bal:9e6, rate:0.069, pay:80000, next:S.t + 9999}; })()"); await pg.evaluate(SHEET, [8e6, 'kyst21', 'h20', True])
        r4 = await pg.evaluate("""(() => { const O = LIC_OFFERS.find(o => o.k === 'h20'), price = VESSELS[O.ves].price + licValue(O), x = deal(price, 0, innOK());
          const fv = S.fleet.reduce((a, v) => a + vesselValue(v), 0) + price, after = debt() - x.payoff + x.loanNeed, lim = fv * 0.8 + (x.inn ? price * INN : 0);
          const E = [...document.querySelectorAll('#drawerBody [data-capdetail]')], e = E[E.length - 1]; return {why:x.why, txt:e ? e.textContent : null, after:kr(after), lim:kr(fv * 0.8), miss:kr(Math.ceil((after - lim) / 1000) * 1000)}; })()""")
        t4 = r4['txt'] or ''
        print(ok(r4['why'] == 'cap' and 'Slik er det regnet' in t4 and r4['after'] in t4 and r4['lim'] in t4 and ('Du mangler ' + r4['miss']) in t4 and 'hjelper ikke' in t4),
              'the bank lends no more: the fleet with the new boat, 80 % of it, the debt after and what is missing, and that paying down with your own money does not help', r4)
        # a debt over the limit already (the kontroll 01.12.2026): what is missing is the less of the two ways, here what makes the loan
        # needless, and with that much more in the account deal() says yes
        # (the money is 1 095 000 kr short of the boat with the right, reckoned from the price: a right follows the year's quota, steg 298)
        await pg.evaluate("(() => { S.loan.bal = 6e7; })()"); await pg.evaluate(SHEET, [await pg.evaluate("(() => { const O = LIC_OFFERS.find(o => o.k === 'h20'); return VESSELS[O.ves].price + licValue(O) - 1.095e6; })()"), 'kyst21', 'h20', True])
        r4c = await pg.evaluate("""(() => { const O = LIC_OFFERS.find(o => o.k === 'h20'), price = VESSELS[O.ves].price + licValue(O), x = deal(price, 0, innOK());
          const fv = S.fleet.reduce((a, v) => a + vesselValue(v), 0) + price, after = debt() + x.loanNeed, lim = fv * 0.8 + (x.inn ? price * INN : 0), m = Math.ceil(Math.min(after - lim, x.loanNeed - 5000) / 1000) * 1000;
          const E = [...document.querySelectorAll('#drawerBody [data-capdetail]')], t = E.length ? E[E.length - 1].textContent : ''; const c0 = S.cash; S.cash = c0 + m; const y = deal(price, 0, innOK()); S.cash = c0;
          return {why:x.why, over:debt() > lim, has:t.includes('Du mangler ' + kr(m)), m, okAfter:y.ok, sumWas:kr(Math.ceil((after - lim) / 1000) * 1000), hasSum:t.includes('Du mangler ' + kr(Math.ceil((after - lim) / 1000) * 1000))}; })()""")
        print(ok(r4c['why'] == 'cap' and r4c['over'] and r4c['has'] and not r4c['hasSum'] and r4c['okAfter']), 'a debt over the limit already: «Du mangler» is what makes the loan needless, and with it the purchase goes', r4c)
        # «Neste mål»: with the equity there and the debt too large, the bar is not full and the line says so (the next right, the smallest, at 1,5 mill. kr: the equity is there, a loan is needed, and 60 mill. kr of debt is too much; a second boat, so the first steps of the ladder are past)
        await pg.evaluate("(() => { S.loan.bal = 6e7; if (S.fleet.length < 2) newVesselObj('sjark', S.boat.port, null); })()"); await pg.evaluate(SHEET, [1.5e6, 'kyst21', 'h20', True])
        r4b = await pg.evaluate("""(() => { const t = document.getElementById('drawerBody').textContent, w = [...document.querySelectorAll('#drawerBody .qbar i')].map(i => parseFloat(i.style.width));
          return {line:/men gjelda ville blitt for stor/.test(t), widths:w}; })()""")
        print(ok(r4b['line'] and all(x <= 95.0 for x in r4b['widths'][:1])), '«Neste mål»: the debt would be too large, and the bar for the boat is not full', r4b)
        # 5. the bank: any amount paid down, and the balance says «Verdien av rederiet» with the savings in it
        r5 = await pg.evaluate("""(() => { S.cash = 5e5; bankS().spare = 2e5; S.loan = {bal:9e6, rate:0.069, pay:80000, next:S.t + 9999}; DOCK.close && DOCK.close(); DOCK.open('bank');
          const dr = document.getElementById('drawerBody'), inp = dr.querySelector('#repayKr_loan'), b0 = S.loan.bal, c0 = S.cash; if (!inp) return {inp:false};
          inp.value = '123000'; dr.querySelector('[data-pa=repay][data-k=loan]').click(); const one = {bal:b0 - S.loan.bal, cash:c0 - S.cash};
          const inp2 = document.querySelector('#drawerBody #repayKr_loan'); inp2.value = '99999999'; document.querySelector('#drawerBody [data-pa=repay][data-k=loan]').click(); const two = {bal:b0 - (S.loan ? S.loan.bal : 0), cash:S.cash};
          PHONE.dact('bank', 'sub', {s:'regnskap'}); DOCK.redraw(); const t = document.getElementById('drawerBody').textContent;
          return {inp:true, one, two, worth:/Verdien av rederiet/.test(t), spare:/Sparekonto/.test(t), bok:/Båtene \(bokført\)/.test(t) && t.includes(kr(Math.abs(companyWorth().worth))), note:/pengene på kontoen og sparekontoen, og et innbytte/.test(t)}; })()""")
        print(ok(r5.get('inp') and r5['one'] == {'bal': 123000, 'cash': 123000} and r5['two']['cash'] < 1 and r5['two']['bal'] == 500000 and r5['worth'] and r5['spare'] and r5['note'] and r5['bok']),
              'the bank: 123 000 kr paid down, then no more than the account holds; the balance says «Verdien av rederiet» with the savings, at book value (companyWorth)', r5)
        # the Bank page open in the drawer and then in the phone (the kontroll 01.12.2026): the amount written in the phone is the one paid
        r5b = await pg.evaluate("""(() => { S.cash = 5e5; S.loan = {bal:9e6, rate:0.069, pay:80000, next:S.t + 9999}; PHONE.dact('bank', 'sub', {s:'konto'}); DOCK.close && DOCK.close(); DOCK.open('bank'); DOCK.close && DOCK.close();
          PHONE.show(true, 'bank'); PHONE.render(); const f = document.querySelector('#phone #repayKr_loan'), all = document.querySelectorAll('[id="repayKr_loan"]').length; if (!f) return {f:false, all};
          f.value = '200000'; f.dispatchEvent(new Event('input', {bubbles:true})); const b0 = S.loan.bal; document.querySelector('#phone [data-pa=repay][data-k=loan]').click(); const paid = b0 - S.loan.bal; PHONE.show(false); return {f:true, all, paid}; })()""")
        print(ok(r5b.get('f') and r5b['paid'] == 200000), 'the Bank page in the drawer, then in the phone: the 200 000 kr written in the phone is paid', r5b)
        # 6. the quota sale: with a loan, the form says the money goes to the account and the loan stays; sold to the register, the loan is as it was
        await pg.evaluate("""(() => { DOCK.close && DOCK.close(); S.cash = 1e6; S.loan = {bal:4e6, rate:0.069, pay:40000, next:S.t + 9999}; const y = yearH(S.t / 60), l = {id:'h14', hl:HJ.h14.hl, since:y - 2, landY:y}; licExtra(l);
          const v = newVesselObj('kyst15', S.boat.port, l); vget(v, 'boat').status = 'port'; v.boatName = 'Salgsbåt'; window._sv = v.id;
          PHONE.show(true); PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mkt'}); PHONE.dact('kvote', 'kmsel', {}); PHONE.dact('kvote', 'kmput0', {}); PHONE.dact('kvote', 'kmtab', {s:'dine'}); PHONE.render();
          const b = document.querySelector('#phone [data-pa=kmput][data-k=' + _sv + ']'); if (b) b.click(); })()""")
        await pg.wait_for_timeout(200)
        r6 = await pg.evaluate("""(() => { const e = document.querySelector('#phone [data-kxloan]'), t = e ? e.textContent : null, q = document.querySelector('#phone [data-pa=kmquick]'), c0 = S.cash, b0 = S.loan.bal;
          if (q && !q.disabled) q.click(); return {txt:t, debt:kr(4e6), sold:!vget(vesselById(_sv), 'lic'), got:S.cash - c0, loan:S.loan ? S.loan.bal - b0 : null}; })()""")
        t6 = r6['txt'] or ''
        print(ok(r6['debt'] in t6 and 'står som før' in t6 and 'teller pengene på kontoen fullt som egenkapital' in t6 and r6['sold'] and r6['got'] > 0 and r6['loan'] == 0),
              'the quota sale: the form says the loan stays and the money counts as equity; sold to the register, the money in the account and the loan as it was', r6)
        # 4. a trade-in to a boat with room for fewer reels (Jonas 02.12.2026: «Betal dem tilbake»): kyst21 with eight reels at tier 3 for a
        # sjark that takes five; the box says three go ashore and what they are paid back with, and the purchase pays it (price and tiers)
        r4 = await pg.evaluate("""(() => { S.boat.type = 'kyst21'; applyVessel(); S.lic = null; S.loan = null; S.loanIN = null; S.equip.jukse = 8; S.equip.jukseLv = 3; S.jobs = []; S.cash = 1e6; S.sales = [{}, {}, {}];
          const T = EQUIP.jukseLv.tiers, each = EQUIP.jukse.price + T[1].kr + T[2].kr, mx = VESSELS.sjark.jukseMax;
          renderActs(); DOCK.open('fartoy'); const dr = document.getElementById('drawerBody'); const q = () => dr.querySelector('[data-pa=buy][data-k=sjark][data-ti="1"]');
          const tap = sel => { const e = dr.querySelector(sel); if (e) e.click(); return !!e; };
          tap('[data-pa=mksel]:not([data-k])'); tap('[data-pa=mktab][data-s=open]'); tap('[data-pa=mksel][data-k=sjark]:not([data-o])');
          if (!q()) return {none:true, tabs:[...dr.querySelectorAll('[data-pa]')].slice(0, 12).map(e => e.dataset.pa + ':' + (e.dataset.k || e.dataset.s || ''))};
          q().click(); const box = dr.querySelector('[data-boatconfirm]'), txt = box ? box.textContent : '', label = q().textContent, pay = [...dr.querySelectorAll('.ph-note')].map(e => e.textContent).find(t => t.includes('i bytte:')) || '';
          const x = deal(VESSELS.sjark.price, mbValue(curVessel())), c0 = S.cash; q().click();
          return {neg:x.cost < 0 && txt.includes('Du får ' + kr(-x.cost)) && !txt.includes('−') && !txt.includes('du betaler alt selv') && label.includes('du får') && pay.includes('du får') && !pay.includes('−'), label, pay:pay.slice(0, 80), has:txt.includes((8 - mx) + ' tas i land') && txt.includes(kr((8 - mx) * each)), type:S.boat.type, n:S.equip.jukse, mx, got:Math.round(S.cash - c0), want:Math.round((8 - mx) * each - x.cost)}; })()""")
        print(ok(r4.get('neg')), 'a trade-in worth more than the new boat: the box and the button say what she gets, not a minus', {k: r4.get(k) for k in ('neg', 'label', 'pay')})
        print(ok(r4.get('has') and r4.get('type') == 'sjark' and r4.get('n') == r4.get('mx') and r4.get('got') == r4.get('want')), 'trade-in to the sjark: the box says three reels go ashore and their price with the tiers, and the purchase pays it', {k: r4.get(k) for k in ('has', 'type', 'n', 'mx', 'got', 'want', 'none', 'tabs')})
        print(ok(not errs), 'no page errors', errs[:3])
        await br.close()
asyncio.run(main())
