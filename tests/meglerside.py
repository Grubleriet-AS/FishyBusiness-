"""Kystmegleren and Kvote → Marked with many listings (issue #1083; ui/10s-broker.js, ui/10t-kvotemarked.js, ui/phone/13c-megler.js,
ui/phone/04b-kvotemarked.js). The server is stubbed in the page with 45 boats and 45 rights for sale. Each list shows 20 and «Vis flere»
(20 more), and a new tab or sort starts at 20 again. An answer from the broker that changes nothing draws nothing again: not the open
app (the patch notes here), not on the ledger's tick; a changed list draws the broker's page, and never an app that shows no listings.
Prints OK or FEIL per check."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


FAKE = """(() => { const F = {boats:[], rights:[], calls:[]}, iso = ms => new Date(ms).toISOString(), now = Date.now(), y = yearH(S.t / 60);
  const yard = PORTS.find(p => portKind(p) === 'verft') || PORTS[0];
  for (let i = 0; i < 45; i++) F.boats.push({id:100 + i, type:i % 2 ? 'sjark' : 'snekke', name:'Båt ' + i, vessel:{type:i % 2 ? 'sjark' : 'snekke', name:'Båt ' + i, built:2009, engH:100, svcAt:0, foul:0, damage:0, equip:{}, lic:null},
    value:900000, lic_kr:0, start:500000, buynow:null, top:null, bids:0, port:yard.id, x:yard.p.x, y:yard.p.y, at:iso(now - i * 6e4), until:iso(now + (i + 2) * 36e5), seller:'Andre ' + i, mine:false, top_me:false});
  for (let i = 0; i < 45; i++){ const it = {kind:'right', id:'h14', hl:HJ.h14.hl, flen:14.99, st:[], landY:y, used:{torsk:0, hyse:0, sei:0}, y};
    F.rights.push({id:300 + i, type:null, name:'Hjemmel ' + HJ.h14.hl, vessel:{}, value:kmTakst(it), lic_kr:0, start:Math.round(kmTakst(it) * 0.8), buynow:null, top:null, bids:0, port:'', x:null, y:null,
      at:iso(now - i * 6e4), until:iso(now + (i + 2) * 36e5), seller:'Andre ' + i, mine:false, top_me:false, kind:'right', item:it}); }
  F.rpc = async (fn, a) => { F.calls.push(fn);
    if (fn === 'listings_get') return {now:iso(Date.now()), list:(a && a.kind === 'km' ? F.rights : F.boats).slice(), mine:[], bids:[], sold:[]};
    if (fn === 'broker_pending') return [];
    return null; };
  return F; })()"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800}, has_touch=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate("(() => { window.FAKE = " + FAKE + "; window._real = cloudRpc; window.cloudRpc = FAKE.rpc; CLOUD.on = true; CLOUD.user = {id:'me', email:'me@x.no'}; CLOUD.guest = false; MBC._st.off = false; MBC._st.at = 0;"
                          " window.NREND = 0; const r0 = PHONE.render; PHONE.render = () => { NREND++; return r0(); }; })()")
        # Kystmegleren: 20, then 40, then all 45 and no button; a new sort starts at 20 again
        mg = await pg.evaluate("""(async () => { const w = () => new Promise(r => setTimeout(r, 150)), n = () => document.querySelectorAll('#phone .mg-card[data-pa=mgsel]').length, more = () => document.querySelector('#phone [data-pa=mgmore]');
          PHONE.show(true); PHONE.open('nett'); await w(); const bk = document.querySelector('#phone .mkback[data-s=home]'); if (bk) bk.click(); document.querySelector('#phone .net-tile[data-s=megler]').click(); await MBC.load(true); await w();
          const r = {n0:n(), b0:!!more()}; if (more()) more().click(); await w(); r.n1 = n(); if (more()) more().click(); await w(); r.n2 = n(); r.b2 = !!more();
          PHONE.dact('nett', 'mgsort', {s:'cheap'}); await w(); r.n3 = n(); return r; })()""")
        check(mg == {'n0': 20, 'b0': True, 'n1': 40, 'n2': 45, 'b2': False, 'n3': 20}, 'Kystmegleren viser 20 båter og «Vis flere» (20 til), og en ny sortering begynner på 20', mg)
        # Kvote → Marked, the rights: the same
        km = await pg.evaluate("""(async () => { const w = () => new Promise(r => setTimeout(r, 150)), n = () => document.querySelectorAll('#phone .kx-card[data-pa=kmsel]').length, more = () => document.querySelector('#phone [data-pa=kmmore]');
          PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mkt'}); await w(); PHONE.dact('kvote', 'kmtab', {s:'hjem'}); await KMC.load(true); await w();
          const r = {n0:n(), b0:!!more()}; if (more()) more().click(); await w(); r.n1 = n(); PHONE.dact('kvote', 'kmtab', {s:'hjem'}); await w(); r.n2 = n(); return r; })()""")
        check(km == {'n0': 20, 'b0': True, 'n1': 40, 'n2': 20}, 'Kvote → Marked viser 20 hjemler og «Vis flere», og fanen på nytt begynner på 20', km)
        # an answer that changes nothing: no app drawn again, with the patch notes open; not on the ledger's tick either
        same = await pg.evaluate("""(async () => { PHONE.open('patch'); await new Promise(r => setTimeout(r, 150)); NREND = 0;
          MBC._st.at = 0; await MBC.load(true); await KMC.load(true); await MBC.sync(); return {renders:NREND, app:PHONE.app}; })()""")
        check(same == {'renders': 0, 'app': 'patch'}, 'svar som ikke endrer noe, tegner ikke den åpne appen (patchnotes) på nytt', same)
        # a changed list: not the patch notes; the broker's page, once
        ch = await pg.evaluate("""(async () => { NREND = 0; FAKE.boats.push(Object.assign({}, FAKE.boats[0], {id:999, name:'Ny båt'})); await MBC.load(true); const r = {patch:NREND};
          PHONE.open('nett'); await new Promise(r => setTimeout(r, 150)); NREND = 0; FAKE.boats.push(Object.assign({}, FAKE.boats[0], {id:998, name:'Enda en'})); await MBC.load(true); r.nett = NREND;
          NREND = 0; await MBC.load(true); r.again = NREND; return r; })()""")
        check(ch == {'patch': 0, 'nett': 1, 'again': 0}, 'en endret liste tegner meglersiden én gang, ikke patchnotes, og samme svar igjen ingenting', ch)
        # an open page keeps itself fresh (the check of PR #1089): the tick's sync with an empty ledger asks for the list again when it
        # is older than 30 s and draws the page if it changed; and Rederi (your own boats' bids) is drawn by a changed list
        fr = await pg.evaluate("""(async () => { PHONE.open('nett'); await new Promise(r => setTimeout(r, 150)); NREND = 0;
          FAKE.boats.push(Object.assign({}, FAKE.boats[0], {id:997, name:'Fersk båt'})); MBC._st.at = Date.now() - 31000; MBC._st.last = 0;
          await MBC.sync(); await new Promise(r => setTimeout(r, 300)); const r = {got:!!MBC.byId(997), drawn:NREND};
          PHONE.open('rederi'); await new Promise(r => setTimeout(r, 150)); NREND = 0; FAKE.boats.push(Object.assign({}, FAKE.boats[0], {id:996, name:'Enda fersk'}));
          await MBC.load(true); r.rederi = NREND; return r; })()""")
        check(fr == {'got': True, 'drawn': 1, 'rederi': 1}, 'en åpen meglerside henter lista på nytt ved tikket (tom hovedbok) og tegnes når den er endret; Rederi tegnes av en endret liste', fr)
        # the time left goes on while the page stands (Codex on PR #1089: drawn only on a change, «Slutter om» stood still): five minutes on
        # the broker's clock, and every time field shows five minutes less within the tick, with no page drawn again
        tk = await pg.evaluate("""(async () => { PHONE.open('nett'); await new Promise(r => setTimeout(r, 300)); const f = () => [...document.querySelectorAll('#phone .mg-card[data-pa=mgsel], #phone .kx-card[data-pa=kmsel]')].map(e => (/lutter om ([^·]+)/.exec(e.textContent) || [])[1] || '');
          const t0 = f(); NREND = 0; MBC._st.skew += 3e5; await new Promise(r => setTimeout(r, 16000)); const t1 = f(); MBC._st.skew -= 3e5;
          const mins = t => t.map(x => { const m = /(?:(\\d+) t )?(\\d+) min/.exec(x); return m ? (+(m[1] || 0)) * 60 + +m[2] : null; });
          const a = mins(t0), b = mins(t1), k = a.map((x, i) => i).filter(i => a[i] != null && b[i] != null); return {n:t0.length, nmin:k.length, diff:[...new Set(k.map(i => a[i] - b[i]))], drawn:NREND, eks:[t0[0], t1[0]]}; })()""")
        check(tk['n'] >= 20 and tk['nmin'] >= 5 and tk['diff'] == [5] and tk['drawn'] == 0, 'tiden til budfristen går mens meglersiden står: fem minutter senere viser hvert felt fem minutter mindre, uten at siden tegnes på nytt', tk)
        tq = await pg.evaluate("""(async () => { PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mkt'}); PHONE.dact('kvote', 'kmtab', {s:'hjem'}); await new Promise(r => setTimeout(r, 300)); const f = () => [...document.querySelectorAll('#phone .mg-card[data-pa=mgsel], #phone .kx-card[data-pa=kmsel]')].map(e => (/lutter om ([^·]+)/.exec(e.textContent) || [])[1] || '');
          const t0 = f(); NREND = 0; MBC._st.skew += 3e5; await new Promise(r => setTimeout(r, 16000)); const t1 = f(); MBC._st.skew -= 3e5;
          const mins = t => t.map(x => { const m = /(?:(\\d+) t )?(\\d+) min/.exec(x); return m ? (+(m[1] || 0)) * 60 + +m[2] : null; });
          const a = mins(t0), b = mins(t1), k = a.map((x, i) => i).filter(i => a[i] != null && b[i] != null); return {n:t0.length, nmin:k.length, diff:[...new Set(k.map(i => a[i] - b[i]))], drawn:NREND, eks:[t0[0], t1[0]]}; })()""")
        check(tq['n'] >= 20 and tq['nmin'] >= 5 and tq['diff'] == [5] and tq['drawn'] == 0, 'tiden til budfristen går mens Kvote → Marked står: fem minutter senere viser hvert felt fem minutter mindre, uten at siden tegnes på nytt', tq)
        await pg.evaluate("(() => { window.cloudRpc = window._real; CLOUD.on = false; CLOUD.user = null; })()")
        check(errs == [], 'ingen sidefeil', errs)
        await b.close()

asyncio.run(main())
