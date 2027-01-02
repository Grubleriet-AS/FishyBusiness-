"""«Selg nå» to the broker when the company owes money (tilbakemelding #2237): a boat's sale first pays off the company's loans, also when
none of them was for that boat. The question before the sale says in kroner what goes to the loans and what reaches the account, and a
message in Meldinger says the same after it. Before, the question only said that the money «first pays off the loans», and a sale that
went whole to the loans left no line in the bank's statement and no message. Without 3D. Prints OK/FEIL lines."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['KYST_LITE'] = '1'
from _env import boot
from playwright.async_api import async_playwright

bad = []
def check(c, what, got=None):
    print('OK  ' if c else 'FEIL', what, '' if c else json.dumps(got, ensure_ascii=False)[:600])
    if not c: bad.append(what)

# the amount stands in the text as a whole («0 kr» is not found in «154 350 kr»)
has = lambda t, x: re.search(r'(?<!\d)(?<!\d\s)' + re.escape(x) + r'(?![\d,])(?!\s\d)' if x.startswith('NOK') else r'(?<!\d)(?<!\d\s)' + re.escape(x), t) is not None

# sells a boat with the loans given (shares of what the broker pays) through the real button in Rederi; yes: what the player answers
SELL = """(async ([a, b, yes]) => { const v = newVesselObj('snekke', S.boat.port), val = mbQuick(v), asked = []; vget(v, 'boat').status = 'port';
  const loan = x => x ? {bal:Math.round(val * x), rate:0.069, pay:1000, next:S.t + 43200} : null; S.loan = loan(a); S.loanIN = loan(b); S.cash = 100000;
  const d0 = debt(), m0 = S.msgs.length; window.confirm = q => { asked.push(q); return yes; };
  PHONE.show(true); PHONE.open('rederi'); PHONE.render(); document.querySelector('#phone [data-pa=vsell][data-id="' + v.id + '"]').click(); await new Promise(r => setTimeout(r, 200));
  const R = {q:asked.join('|'), n:asked.length, val, gone:!vesselById(v.id), cash:Math.round(S.cash - 100000), loans:Math.round(d0 - debt()),
    msgs:S.msgs.slice(m0).filter(m => m.from === 'Kystmegleren').map(m => S.lang === 'no' ? m.no : m.en)};
  R.krVal = kr(val); R.krLoans = kr(R.loans); R.krCash = kr(R.cash); R.expLoans = kr(Math.min(val, d0)); R.expCash = kr(val - Math.min(val, d0));
  if (!yes) S.fleet.splice(S.fleet.indexOf(v), 1); return R; })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width':800, 'height':1280}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        sell = lambda *a: pg.evaluate(SELL + '(' + json.dumps(a) + ')')
        for lang in ('no', 'en'):
            await pg.evaluate("l => { S.lang = l; }", lang)
            for a, b, what in ((2, 0, 'hele summen til lånet'), (0.3, 0, 'en del til lånet'), (0.3, 0.3, 'to lån')):
                r = await sell(a, b, True)
                check(r['gone'] and r['loans'] + r['cash'] == r['val'] and r['loans'] > 0, lang + ', ' + what + ': hver krone er på kontoen eller betalt på lånene', r)
                check(r['n'] == 1 and has(r['q'], r['expLoans']) and has(r['q'], r['expCash']), lang + ', ' + what + ': spørsmålet sier beløpet til lånene og til kontoen', r)
                check(len(r['msgs']) == 1 and all(has(r['msgs'][0], r[k]) for k in ('krVal', 'krLoans', 'krCash')), lang + ', ' + what + ': meldingen etterpå sier det samme', r)
                if lang == 'no' and a == 2:
                    for nm, w, h in (('staaende', 800, 1280), ('liggende', 1280, 800)):
                        await pg.set_viewport_size({'width':w, 'height':h})
                        await pg.evaluate("() => { PHONE.show(true); PHONE.open('meld'); PHONE.render(); }"); await pg.wait_for_timeout(700)
                        await pg.screenshot(path='salgslaan_%s.jpg' % nm, type='jpeg', quality=70)
            r = await sell(0, 0, True)
            check(r['cash'] == r['val'] and len(r['msgs']) == 1 and r['krVal'] in r['msgs'][0] and not any(w in r['q'] + r['msgs'][0] for w in ('lån', 'loan')), lang + ', uten lån: alt på kontoen, og ingen ord om lån', r)
            r = await sell(2, 0, False)
            check(not r['gone'] and r['cash'] == 0 and r['loans'] == 0 and not r['msgs'], lang + ', nei til spørsmålet: ingenting solgt og ingen melding', r)
        check(not errs, 'ingen sidefeil', errs)
        await br.close()
    print('FEIL: %d' % len(bad) if bad else 'ALT OK')
    sys.exit(1 if bad else 0)
asyncio.run(main())
