"""The boat's name through the word filter at the christening (CB5, steg 250; Jonas 14.12.2026, A: «Ja, i et eget steg»): the cards that
name the boat ask the server (boat_name_check, supabase/migrations/20261215120000_cb5_batnavn.sql; the filter itself is tested in
sqltest) before the name is painted on. A name it refuses keeps the card open with a note under the field and the boat unnamed; another
name is painted on and the card closes. The card «Døp båten» (nameNudge), the player-name card with the boat's field (nameAsk: the boat
is asked about before the player's name is taken), and the fleet in the Rederi app. Without the cloud the name goes straight through as
before. The company's name in the Rederi app the same way. Both formats, with a picture of the note. Prints OK or FEIL per check, the page errors last."""
import asyncio, json
from playwright.async_api import async_playwright
from _env import *

def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))

# the server as the test plays it: the names with «Fitta» or «.no» refused, the rest let through; every call counted
STUB = """() => { window.__calls = []; CLOUD.on = true; CLOUD.user = {id:'t'}; CLOUD.guest = false;
  window.cloudRpc = async (fn, a) => { __calls.push([fn, a && (a.name || '')]);
    if (fn === 'boat_name_check') return /fitta|\\.no$/i.test(a.name) ? 'bad' : 'ok';
    if (fn === 'name_claim') return 'ok'; if (fn === 'name_free') return true; return null; }; }"""
WAIT = 'new Promise(r => setTimeout(r, 300))'

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + ',ro0')
        keep = await pg.evaluate("() => { window.__keep = {on:CLOUD.on, user:CLOUD.user, guest:CLOUD.guest, rpc:cloudRpc}; return true; }")
        await pg.evaluate(STUB)
        # the card «Døp båten» in both formats: a refused name stays on the card with the note; a plain one is painted on
        for W, H, tag in [(1280, 800, 'liggende'), (800, 1280, 'staaende')]:
            await pg.set_viewport_size({'width': W, 'height': H}); await pg.wait_for_timeout(300)
            r = await pg.evaluate("""async () => { document.getElementById('modal').hidden = true; boatUnnamed(); S.landN = 3; S.nameNudgeN = 0; NAME_ASKED = false;
              nameNudge(true); await new Promise(r => setTimeout(r, 3000)); const shown = !document.getElementById('modal').hidden && !!document.getElementById('nmGo');
              document.getElementById('nmBoat').value = 'Fitta'; document.getElementById('nmGo').click(); await %s;
              const n = document.getElementById('nmBoatNote'), q = n.getBoundingClientRect();
              return {shown, open:!document.getElementById('modal').hidden, note:n.textContent, bad:n.classList.contains('bad'), unnamed:!!S.unnamed, mark:S.boatName,
                      seen:q.height > 0 && q.top >= 0 && q.bottom <= innerHeight, asked:__calls.filter(c => c[0] === 'boat_name_check').map(c => c[1])}; }""" % WAIT)
            await pg.screenshot(path=os.path.join(OUT, 'batnavn-%s.png' % tag))
            check(r['shown'] and r['open'] and r['bad'] and 'går ikke' in r['note'] and r['unnamed'] and r['seen'] and 'Fitta' in r['asked'],
                  tag + ': et båtnavn serveren avviser, blir ikke malt på; kortet står med beskjeden under feltet', r)
            g = await pg.evaluate("""async () => { document.getElementById('nmBoat').value = 'Havbris'; document.getElementById('nmGo').click(); await %s;
              return {open:!document.getElementById('modal').hidden, name:S.boatName, unnamed:!!S.unnamed}; }""" % WAIT)
            check(not g['open'] and g['name'] == 'Havbris' and not g['unnamed'], tag + ': et vanlig navn blir malt på, og kortet lukkes', g)
        # the player-name card with the boat's field: the boat is asked about first, and the player's name is not taken while it is refused
        a = await pg.evaluate("""async () => { document.getElementById('modal').hidden = true; boatUnnamed(); S.user = null; __calls.length = 0; nameAsk();
          await new Promise(r => setTimeout(r, 4500)); const shown = !!document.getElementById('nmBoat2');
          document.getElementById('nmUser').value = 'Havfisker77'; document.getElementById('nmBoat2').value = 'Fisk.no'; document.getElementById('nmUserGo').click(); await %s;
          const n = document.getElementById('nmBoat2Note'), first = {open:!document.getElementById('modal').hidden, note:n && n.textContent, unnamed:!!S.unnamed, user:S.user, claimed:__calls.some(c => c[0] === 'name_claim')};
          document.getElementById('nmBoat2').value = 'Sea Spray'; document.getElementById('nmUserGo').click(); await %s;
          return {shown, first, open:!document.getElementById('modal').hidden, name:S.boatName, user:S.user}; }""" % (WAIT, WAIT))
        check(a['shown'] and a['first']['open'] and 'går ikke' in (a['first']['note'] or '') and a['first']['unnamed'] and not a['first']['claimed'] and not a['first']['user']
              and not a['open'] and a['name'] == 'Sea Spray' and a['user'] == 'Havfisker77',
              'brukernavnkortet: et båtnavn som avvises, holder kortet åpent før brukernavnet tas; et vanlig navn tar begge', a)
        await pg.evaluate("() => { if (typeof NAME_ASK !== 'undefined' && NAME_ASK){ clearInterval(NAME_ASK.iv); NAME_ASK = null; } document.getElementById('modal').hidden = true; }")
        # the fleet in the Rederi app: a refused name is not set (a toast says why), another is
        f = await pg.evaluate("""async () => { const seen = [], t0 = window.toast; window.toast = (m, ms) => { seen.push(m); return t0(m, ms); }; S.company = 'Nordlys Rederi'; boatChristen('Havbris'); PHONE.open('rederi'); window.prompt = () => 'Fitta II';
          document.querySelector('[data-pa="vname"]').click(); await %s; const bad = {name:S.boatName, toast:seen.join(' | ')};
          window.prompt = () => 'Nordstjerna'; PHONE.render(); document.querySelector('[data-pa="vname"]').click(); await %s; window.toast = t0; return {bad, name:S.boatName}; }""" % (WAIT, WAIT))
        check(f['bad']['name'] == 'Havbris' and 'går ikke' in f['bad']['toast'] and f['name'] == 'Nordstjerna', 'rederi-appen: et nytt navn som avvises, settes ikke; et vanlig settes', f)
        # the company's name the same way (Jonas 15.12.2026: «Ja, i samme PR»): a refused one is not set, another is. Every toast is
        # counted, for the Kystposten line of the boat named just before can come over the refusal while it is read (15.12.2026)
        c = await pg.evaluate("""async () => { const seen = [], t0 = window.toast; window.toast = (m, ms) => { seen.push(m); return t0(m, ms); }; S.form = 'ENK'; S.company = 'Nordlys Rederi'; PHONE.open('rederi'); window.prompt = () => 'Fitta Fiskeri';
          document.querySelector('[data-pa="coname"]').click(); await %s; const bad = {name:S.company, toast:seen.join(' | ')};
          window.prompt = () => 'Havbris Fiskeri'; PHONE.render(); document.querySelector('[data-pa="coname"]').click(); await %s; window.toast = t0; return {bad, name:S.company}; }""" % (WAIT, WAIT))
        check(c['bad']['name'] == 'Nordlys Rederi' and 'går ikke' in c['bad']['toast'] and c['name'] == 'Havbris Fiskeri', 'rederi-appen: et rederinavn som avvises, settes ikke; et vanlig settes', c)
        # the company founded with a purchase, its name typed but not yet answered: asked again when founded, refused, the default name
        fo = await pg.evaluate("""async () => { const b = S.boat, Y = PORTS.find(q => q.sted === 'verft'); b.status = 'port'; b.port = Y.id; b.pos = {...Y.p}; S.lic = null; S.crew = []; S.hold = [];
          S.fm = Object.assign(S.fm || {}, {b:true}); S.cash = 3e7; S.loan = null; S.loanIN = null; S.company = null; boatChristen('Havbris');
          const i = document.createElement('input'); i.id = 'coName'; i.value = 'Fitta Fiskeri'; i.hidden = true; document.body.appendChild(i);
          (PHONE.dact('rederi', 'buylic', {id:'h7', ti:'0'}), PHONE.dact('rederi', 'buylic', {id:'h7', ti:'0'})); const first = S.company; await %s; i.remove();
          return {first, name:S.company, toast:(document.getElementById('toast') || {}).textContent || ''}; }""" % WAIT)
        check(fo['first'] == 'Fitta Fiskeri' and fo['name'] == 'Havbris Fiskeri' and 'går ikke' in fo['toast'], 'et rederi som stiftes med et navn serveren avviser, får standardnavnet og en beskjed', fo)
        # Codex on #714 (15.12.2026): the answer is for the boat the name was asked for. Another boat followed while the server answers is
        # not named; the player is told, and the boat asked for keeps her mark
        sw = await pg.evaluate("""async () => { boatUnnamed(); const was = S.boatName, cur0 = S.cur; const slow = cloudRpc;
          cloudRpc = (fn, a) => new Promise(r => setTimeout(() => r(slow(fn, a)), 200)); let said = '';
          boatChristenAsk('Sjøsprøyt', w => { said = w; }); S.cur = 'annen-båt'; await new Promise(r => setTimeout(r, 600));
          const out = {name:S.boatName, unnamed:!!S.unnamed, was, said}; S.cur = cur0; cloudRpc = slow; return out; }""")
        check(sw['name'] == sw['was'] and sw['unnamed'] and 'byttet båt' in sw['said'], 'en annen båt fulgt mens serveren svarer, får ikke navnet, og spilleren får vite det', sw)
        # without the cloud: the card names her at once, as before
        o = await pg.evaluate("""async () => { PHONE.show && PHONE.show(false); CLOUD.on = false; cloudRpc = __keep.rpc; document.getElementById('modal').hidden = true; boatUnnamed(); S.landN = 3; NAME_ASKED = false;
          nameNudge(true); await new Promise(r => setTimeout(r, 3000)); document.getElementById('nmBoat').value = 'Fitta'; document.getElementById('nmGo').click();
          return {name:S.boatName, open:!document.getElementById('modal').hidden}; }""")
        check(o['name'] == 'Fitta' and not o['open'], 'uten skyen døpes båten med en gang, som før (serveren vasker navnet for de andre)', o)
        await pg.evaluate("() => { Object.assign(CLOUD, {on:__keep.on, user:__keep.user, guest:__keep.guest}); }")
        print('sidefeil', errs)
        await br.close()
asyncio.run(main())
