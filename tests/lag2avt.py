"""Fiskarlag 2 FL3, the agreements with the fish plants (steg 200; ui/10x-lag.js, core/09r-lag.js, supabase/migrations/
20261207230000_lag2_avtale.sql, docs/planer/fiskarlag-2.md): the tab «Avtaler» in the Fiskarlag app. A lag has an agreement at a plant
in Finnmark and signs one on Vestlandet, and the landing page at each says how far it is. The bonus written down for a member is
fetched in two steps and booked once: an answer lost on the way loses nothing and books nothing twice. This week's agreements show how
far they are, how many have landed their share and what the member's own share gives; last week's say how they ended; the plants'
offers are the ones the core draws for the week (in season the whole week, the same for all), listed where the boat lies, where the
lag has an agreement or lands most, and the nearest, or by a search for a plant, a species or a part of the coast; the formann signs
with two taps (the plant's place goes along, and the page says before the tap that it cannot be undone), a member wishes and takes
the wish back; a closed week offers nothing to sign and the landing page says nothing of the agreement; the plant's board opens under
the plant; «Vis mottaket i kartet» opens the chart on it; after a landing the page says what went on the agreement; a player in no
lag sees the supplier of the week at the plant, the plant's board in the app, and a bonus she has to fetch from a lag she has left;
nothing of it on the first trip; an agreement filled and a bonus to fetch are said once; Kystposten's story has the lag's name.
Everything to tap is 48 px. A mock stands in for the database. Pictures in both formats (lag2-avtaler-*.png, lag2-tilbud-*.png,
lag2-levering-*.png).
FL6 (steg 204; supabase/migrations/20261208060000_lag2_rep.sql): the lag's standing with the plants has a card on «Avtaler» (level 1
everywhere to begin with; then the level, its points, what the next level takes, and where the lag is the fast leverandør), the
plant's offers have the level's points and from level 3 the fourth size («Hovedleverandør»), which the formann signs; a new level and
«fast leverandør» are said once; the plant's board has the fast leverandør first and the supplier of the week by the kilos; and a
player in no lag sees the fast leverandør on the landing page and on the plant's board at a plant in the south, in the middle and in
the north, in both formats (lag2-omdomme-*.png, lag2-fast-<sor|midt|nord>-*.png, lag2-fastlev-<…>-*.png). Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, json, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

MOCK = """(() => { const b = S.boat; window.__calls = []; window.__real = cloudRpc; window.__c0 = {on:CLOUD.on, user:CLOUD.user}; window.__doneFail = 0;
  // a fish plant in Finnmark (north of 70° N), where the boat is put at the quay, and one on Vestlandet
  const plants = PORTS.filter(p => p.mottak), here = plants.filter(p => landsdel(p.p) === 'nord' && natLL(p.p).lat > 70.2).sort((x, y) => (x.name < y.name ? -1 : 1))[0], far = plants.filter(p => landsdel(p.p) === 'vest').sort((x, y) => (x.name < y.name ? -1 : 1))[0];
  b.port = here.id; b.status = 'port'; b.pos = {x:here.p.x, y:here.p.y};
  const now = Math.round(Date.now() / 1000);
  const DB = window.__DB = {here:here.id, far:far.id, rank:2, lag:{id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:4, cap:30, reg:'nord'},
    members:[{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:2, me:true, on:true, st:'port', days:0, land:false}],
    A:{lag:true, w:48, from:now - 3 * 86400, to:now + 3 * 86400 + 5 * 3600, now, gh:S.t / 60, rank:2, left:2, open:true,
       due:[{id:71, port:far.id, sp:'hyse', w:47, pct:4, kr:12600, name:'Nordavind'}],
       cur:[{id:21, port:here.id, sp:'sei', size:2, kg:20000, pct:7, min:500, auto:false, hit:false, got:6400, n:4, me_kg:1000, me_kr:20000}],
       prev:[{id:12, port:here.id, sp:'lyr', size:1, kg:6000, pct:4, got:2000, n:3, f:0}],
       wishes:[], ports:[{port:far.id, kg:9000}], rep:[]},
    top:{}};
  DB.top[here.id] = [{id:5, name:'Havsula', col:2, kg:12400, n:6, mine:false}, {id:9, name:'Nordavind', col:3, kg:6400, n:4, mine:true}];
  window.cloudRpc = async (fn, a) => { __calls.push([fn, a]);
    if (fn === 'lag2_get') return DB.lag ? {lag:DB.lag, rank:DB.rank, members:DB.members, asks:[], invs:[]} : {lag:null, inv:[], asked:[]};
    if (fn === 'lag2_avtale_get') return DB.lag ? JSON.parse(JSON.stringify(Object.assign({}, DB.A, {rank:DB.rank}))) : {lag:false, due:JSON.parse(JSON.stringify(DB.A.due))};
    if (fn === 'lag2_avtale_sign'){ if (!DB.A.open) return 'late'; if (DB.A.left < 1) return 'full';
      DB.A.cur.push({id:30 + DB.A.cur.length, port:a.p_port, sp:a.p_sp, size:a.p_size, kg:lagAvtKg(a.p_sp, a.p_size), pct:lagAvtPctAt(a.p_size, ((DB.A.rep || []).find(q => q.port === a.p_port) || {lvl:1}).lvl), min:lagAvtMin(lagAvtKg(a.p_sp, a.p_size)), auto:false, hit:false, got:0, n:0, me_kg:0, me_kr:0}); DB.A.left--; return 'ok'; }
    if (fn === 'lag2_avtale_wish'){ DB.A.wishes = a.p_port ? [{port:a.p_port, sp:a.p_sp, size:a.p_size, n:1, mine:true}] : []; return 'ok'; }
    if (fn === 'lag2_avtale_claim'){ const x = DB.A.due.find(q => q.id === a.p_id); return x ? {ok:true, kr:x.kr} : {ok:false, why:'paid'}; }
    if (fn === 'lag2_avtale_done'){ if (__doneFail > 0){ __doneFail--; throw new Error('rpc lag2_avtale_done 503'); } DB.A.due = DB.A.due.filter(q => q.id !== a.p_id); return 'ok'; }
    if (fn === 'lag2_mottak_top') return DB.top[a.p_port] || [];
    if (fn === 'lag2_find') return []; if (fn === 'lag2_of') return {};
    if (fn === 'friend_code') return 'ABC234'; if (fn === 'friends_get') return {code:'ABC234', friends:[], in:[], out:[]};
    return 'ok'; };
  window.__w = ms => new Promise(f => setTimeout(f, ms)); window.__txt = () => document.getElementById('phView').innerText;
  window.__tap = sel => { const el = document.querySelector(sel); if (!el) return false; el.click(); return true; };
  window.__took = () => { const t = document.getElementById('toast'); return t ? t.textContent : ''; };
  window.__fn = n => __calls.filter(c => c[0] === n).map(c => c[1]);
  window.__sync = async () => { LAG2._G.at = 0; LAG2.fetch(true); await __w(150); LAG2._G.av.at = 0; LAG2.avFetch(true); await __w(200); PHONE.render(); await __w(60); };
  return {here:here.name, hereId:here.id, hereLat:Math.round(natLL(here.p).lat * 10) / 10, far:far.name, farId:far.id, farReg:landsdel(far.p), mottak:!!here.mottak && !!far.mottak}; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        P = await pg.evaluate(MOCK); ev = pg.evaluate
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, n))
        print(ok(P['mottak'] and P['hereLat'] > 70.2 and P['farReg'] == 'vest'), 'the boat lies at a fish plant in Finnmark, and the other plant is on Vestlandet', P)

        # the formann: the tab, the bonus to fetch, last week's, this week's agreement, the offers
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length; CLOUD.on = true; CLOUD.user = {id:'user_x', email:'x@y.no'}; S.lgSeen = {hint:1}; S.lgPaid = {};
          PHONE.show(true); PHONE.open('lag'); await __sync(); R.tabs = [...document.querySelectorAll('.lg-tabs button')].map(b => b.textContent);
          __tap('[data-pa="lgTab"][data-t="avt"]'); await __w(250); const t = __txt(); R.page = t.slice(0, 900);
          R.claimCard = /Hyse til /.test(t) && /Tillegg fra avtalen \\(Fiskarlaget Nordavind\\): 4 % av det du leverte på den/.test(t) && /Hent tillegget · 12\\s600 kr/.test(t);
          R.lost = /Lyr til /.test(t) && /forrige uke/.test(t) && /Avtalen ble ikke fylt: 2 tonn av 6 tonn\\. Ingenting er tapt/.test(t);
          R.week = /Ukas avtaler/.test(t) && /Uka går til søndag kl\\. 20: 3 døgn og \\d+ timer igjen/.test(t) && /minst tre medlemmer har levert sin del/.test(t);
          R.cur = /Sei til /.test(t) && /Middels · \\+7 %/.test(t) && /6,4 tonn av 20 tonn · mangler 13,6 tonn/.test(t) && /4 av minst tre medlemmer har levert sin del \\(500 kg hver\\)/.test(t)
            && /Du har levert 1 tonn\\. Tillegget ditt når avtalen er fylt: 1\\s400 kr, og mer for hvert kilo du leverer til den er fylt/.test(t) && /En tegnet avtale står uka ut og kan ikke angres/.test(t);
          R.bar = document.querySelector('.lg-avt .lg-bar div').style.width;
          R.msgs = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').map(m => m.no.slice(0, 44)); await __sync(); R.once = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').length;
          // the offers: the plant where the boat lies first, then the one the lag lands most at; what each offers is what the core draws
          const cards = [...document.querySelectorAll('.lg-offer')]; R.ports = cards.map(c => c.querySelector('b').textContent).slice(0, 3);
          const A = LAG2._G.av.d, want = pid => lagTilbud(portById(pid), A.w, lagMonths(A.gh)).map(o => o.sp);
          const got = c => [...c.querySelectorAll('.lg-sp b')].map(e => e.textContent);
          R.offers = [got(cards[0]), want(__DB.here).map(s => SPECIES[s].no), got(cards[1]), want(__DB.far).map(s => SPECIES[s].no)];
          R.where = /du ligger her/.test(cards[0].innerText) && / nm unna · Vestlandet/.test(cards[1].innerText) && /Lagene som leverer her denne uka/.test(cards[0].innerText);
          R.sizes = [...cards[1].querySelectorAll('.lg-sizes')].map(z => [...z.querySelectorAll('button')].map(b => b.dataset.pa + ':' + b.dataset.z)).slice(0, 1);
          const hs = [...document.querySelectorAll('#phView .ph-btn, #phView .ph-sub button, #phView input')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0); R.minH = Math.min(...hs); R.nH = hs.length;
          return R; })()""")
        print(ok(r['tabs'][:3] == ['Laget', 'Kanal', 'Avtaler · 1'] and r['claimCard'] and r['lost'] and r['week'] and r['cur'] and r['bar'] == '32%'),
              'the tab «Avtaler» counts the bonus to fetch; the bonus with the lag\'s name; last week\'s agreement that was not filled, with nothing lost; this week\'s with the bar, what is missing, who has landed her share and the member\'s own bonus', [r['tabs'], r['bar'], r['page'][:400]])
        print(ok(len(r['msgs']) == 1 and r['once'] == 1), 'a bonus to fetch is said in a message, once', [r['msgs'], r['once']])
        print(ok(r['ports'][:2] == [P['here'], P['far']] and r['offers'][0] == r['offers'][1] and r['offers'][2] == r['offers'][3] and len(r['offers'][3]) >= 1 and r['where'] and r['sizes'] == [['lgSign:1', 'lgSign:2', 'lgSign:3']]),
              'the offers: where the boat lies, then where the lag lands most (with the distance and the part of the coast); each plant offers what the core draws for the week, in three sizes the formann can sign', [r['ports'], r['offers'], r['sizes']])
        print(ok(r['minH'] >= 48 and r['nH'] >= 12), 'everything to tap on the tab is at least 48 px', [r['minH'], r['nH']])
        await ev("document.getElementById('phView').scrollTop = 0"); await shot('lag2-avtaler-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-avtaler-liggende.png')
        await ev("document.querySelector('.lg-offer').scrollIntoView()"); await pg.wait_for_timeout(150); await shot('lag2-tilbud-liggende.png')
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200)
        await ev("document.querySelector('.lg-offer').scrollIntoView()"); await pg.wait_for_timeout(150); await shot('lag2-tilbud-staaende.png')

        # the bonus: booked once, also when the word that it is booked does not get through; then signing on Vestlandet, the board, the chart
        r = await ev("""(async () => { const R = {}, c0 = S.cash, l0 = (S.ledger || []).length, m0 = S.msgs.length;
          __doneFail = 99; __calls.length = 0; __tap('[data-pa="lgClaim"]'); await __w(500); R.claim = __fn('lag2_avtale_claim'); R.cash1 = S.cash - c0; R.done1 = __fn('lag2_avtale_done').length;
          R.led = (S.ledger || []).slice(l0).map(x => [x.no || x.t || '', x.kr || x.sum || 0]).slice(0, 3); R.paid = S.lgPaid[71];
          // (the server still lists it: a second tap books nothing more, and the next look says it is booked)
          R.still = !!document.querySelector('[data-pa="lgClaim"]'); if (R.still){ __tap('[data-pa="lgClaim"]'); await __w(500); } R.cash2 = S.cash - c0;
          __doneFail = 0; __calls.length = 0; await __sync(); R.done3 = __fn('lag2_avtale_done'); await __sync(); R.cash3 = S.cash - c0; R.gone = !document.querySelector('[data-pa="lgClaim"]') && !/Avtaler · 1/.test(__txt());
          R.msg = S.msgs.slice(m0).filter(m => /utbetalt/.test(m.no)).map(m => m.no);
          const btn = () => [...document.querySelectorAll('.lg-offer')][1].querySelector('[data-pa="lgSign"][data-z="1"]'), sp = btn().dataset.sp, port = btn().dataset.port;
          __calls.length = 0; btn().click(); await __w(80); R.sign1 = __fn('lag2_avtale_sign').length; R.armed = /Trykk igjen: står uka ut/.test([...document.querySelectorAll('.lg-offer')][1].innerText);
          btn().click(); await __w(400); R.sign2 = __fn('lag2_avtale_sign'); const q = portById(port); R.xy = R.sign2.length === 1 && Math.abs(R.sign2[0].p_x - q.p.x) < 1e-6 && Math.abs(R.sign2[0].p_y - q.p.y) < 1e-6 && R.sign2[0].p_port === __DB.far && R.sign2[0].p_sp === sp && R.sign2[0].p_size === 1;
          const t = __txt(); R.after = new RegExp(SPECIES[sp].no + ' til ' + q.name).test(t) && /Tegnet: /.test([...document.querySelectorAll('.lg-offer')][1].innerText) && /Du kan tegne 1 til denne uka/.test(t);
          __calls.length = 0; __tap('.lg-offer [data-pa="lgTop"]'); await __w(300); R.top = __fn('lag2_mottak_top'); const bd = document.querySelector('.lg-top');
          R.board = !!bd && /Fiskarlaget Havsula/.test(bd.innerText) && /ukas leverandør/.test(bd.innerText) && /12,4 tonn · 6 båter/.test(bd.innerText) && /Fiskarlaget Nordavind/.test(bd.innerText) && bd.querySelectorAll('li.me').length === 1;
          // the landing page at the plant on Vestlandet has the agreement signed there
          const far = portById(__DB.far), b = S.boat, keep = {port:b.port, pos:b.pos}; b.port = far.id; b.pos = {x:far.p.x, y:far.p.y}; __DB.top[far.id] = [];
          LAG2.dockLine(far); await __w(250); R.dockFar = LAG2.dockLine(far).replace(/<[^>]+>/g, ''); b.port = keep.port; b.pos = keep.pos;
          // search: a part of the coast, and a species
          const find = async q => { document.getElementById('lgAQ').value = q; __tap('[data-pa="lgAFind"]'); await __w(120); return [...document.querySelectorAll('.lg-offer')].map(c => [c.querySelector('.fr-row small').textContent, [...c.querySelectorAll('.lg-sp b')].map(e => e.textContent)]); };
          const fv = await find('vestlandet'); R.findReg = fv.length >= 2 && fv.every(c => /Vestlandet/.test(c[0])); const fs = await find('lyr'); R.findSp = fs.length >= 1 && fs.every(c => c[1].includes('Lyr')); R.findNone = (await find('qqqq')).length === 0 && /Fant ingen mottak for det søket/.test(__txt()); await find('');
          __tap('.lg-avt [data-pa="lgPort"]'); await __w(200); const h = portById(__DB.here); R.chart = document.body.classList.contains('vplot') && Math.abs(view.cx - h.p.x) < 0.01 && Math.abs(view.cy - h.p.y) < 0.01 && !PHONE.isOpen();
          PHONE.show(true); PHONE.open('lag'); await __w(100); return R; })()""")
        print(ok(r['claim'] == [{'p_id': 71}] and r['cash1'] == 12600 and r['paid'] == 12600 and r['done1'] >= 1 and r['still'] and r['cash2'] == 12600 and r['done3'] == [{'p_id': 71}] and r['cash3'] == 12600 and r['gone'] and len(r['msg']) == 1 and len(r['led']) == 1 and r['led'][0][1] == 12600),
              'the bonus is booked once (12 600 kr in the cash and the ledger); when the word that it is booked does not get through, a second tap books nothing more, and the next look says it', [r['claim'], r['cash1'], r['done1'], r['still'], r['cash2'], r['done3'], r['cash3'], r['led'], r['msg']])
        print(ok(r['sign1'] == 0 and r['armed'] and r['xy'] and r['after']), 'signing on Vestlandet takes a second tap, sends the plant, the species, the size and the plant\'s place, and the agreement stands on the tab', [r['sign1'], r['sign2'], r['after']])
        print(ok(r['top'] == [{'p_port': P['hereId']}] and r['board']), 'the lags that land at the plant open under it: by kilos, the first the supplier of the week, your own marked', [r['top'], r['board']])
        print(ok('På lagets avtale' in r['dockFar'] and '0 tonn av' in r['dockFar'] and '+4 %' in r['dockFar']), 'the landing page at the plant on Vestlandet has the agreement signed there', r['dockFar'])
        print(ok(r['findReg'] and r['findSp'] and r['findNone']), 'the search finds plants by a part of the coast and by a species they offer, and says when there are none', [r['findReg'], r['findSp'], r['findNone']])
        print(ok(r['chart']), '«Vis mottaket i kartet» opens the chart on the plant')

        # FL4b A (steg 202): the cod quota is full: from the card in the Kvote app to the lag's agreements on other species in two taps.
        # The cod north of 62° N is set aside (the lag's agreement on cod here in Finnmark); the cod at the plant on Vestlandet stays,
        # for south of 62° N it counts on other caps
        r = await ev("""(async () => { const R = {}, H = S.t / 60, q = quotaState(), lim = codLimitNow(H); R.lim = isFinite(lim) && lim > 0; const q0 = JSON.stringify(S.quota);
          R.before = [LAG2.codFull(), LAG2.kvBtn().includes('data-pa="lgKv"')]; q.torsk = lim; const q1 = JSON.stringify(S.quota); window.__kv = {q0, q1};
          __DB.A.cur.push({id:22, port:__DB.here, sp:'torsk', size:1, kg:3000, pct:4, min:150, auto:false, hit:false, got:900, n:1, me_kg:0, me_kr:0}, {id:23, port:__DB.far, sp:'torsk', size:1, kg:3000, pct:4, min:150, auto:false, hit:false, got:0, n:0, me_kg:0, me_kr:0}); await __sync();
          PHONE.show(true); PHONE.open('kvote'); await __w(250); const card = document.getElementById('kvFull'), b = card ? card.querySelector('[data-pa="lgKv"]') : null; if (card) card.scrollIntoView();
          R.card = !!card && /Torskekvoten er full/.test(card.innerText) && !!b && /Lagets avtaler på andre arter/.test(b.textContent); R.btnH = b ? Math.round(b.getBoundingClientRect().height) : 0;
          const cr = card ? card.getBoundingClientRect() : null, br = b ? b.getBoundingClientRect() : null; R.inside = !!cr && !!br && br.left - cr.left >= 8 && cr.right - br.right >= 8; return R; })()""")
        await shot('lag2-kvotekort-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render(); document.getElementById('kvFull').scrollIntoView()"); await pg.wait_for_timeout(250); await shot('lag2-kvotekort-liggende.png')
        hK = await ev("Math.round(document.querySelector('#kvFull [data-pa=\"lgKv\"]').getBoundingClientRect().height)")
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200)
        r.update(await ev("""(async () => { const R = {};
          document.querySelector('#kvFull [data-pa="lgKv"]').click(); await __w(350); const t = __txt();   // (the first tap)
          R.open = PHONE.app === 'lag' && !!document.querySelector('.lg-tabs button.on[data-t="avt"]') && /Avtaler på andre arter enn torsk/.test(t) && /Torskekvoten din er full\\./.test(t) && /Laget har også 1 avtale på torsk\\./.test(t) && t.indexOf('Avtaler på andre arter enn torsk') < t.indexOf('Ukas avtaler');
          const cards = [...document.querySelectorAll('.lg-avt')].map(c => c.querySelector('.fr-row b').textContent); R.cur = cards;
          R.noCod = cards.some(c => /^Sei til /.test(c)) && !cards.some(c => c === 'Torsk til ' + portById(__DB.here).name) && cards.some(c => c === 'Torsk til ' + portById(__DB.far).name);
          const offs = [...document.querySelectorAll('.lg-offer')].map(c => [c.querySelector('.fr-row b').textContent, [...c.querySelectorAll('.lg-sp b')].map(e => e.textContent)]);
          R.offers = offs.length >= 1 && offs.every(o => !o[1].includes('Torsk') || LL(PORTS.find(p => p.name === o[0]).p).lat < 62); R.nOff = offs.length; return R; })()"""))
        await ev("document.getElementById('phView').scrollTop = 0"); await shot('lag2-kvote-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-kvote-liggende.png'); await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200)
        r.update(await ev("""(async () => { const R = {}, q0 = __kv.q0, q1 = __kv.q1;
          __tap('.lg-avt [data-pa="lgPort"]'); await __w(200); R.second = document.body.classList.contains('vplot') && !PHONE.isOpen();   // (the second tap: the plant of the agreement on the chart)
          PHONE.show(true); PHONE.open('lag'); await __w(150);
          // a search shows everything, the cod too, marked where the quota is full
          document.getElementById('lgAQ').value = 'torsk'; __tap('[data-pa="lgAFind"]'); await __w(150); const hit = [...document.querySelectorAll('.lg-offer')].map(c => [c.querySelector('.fr-row b').textContent, c.querySelector('.lg-sp') ? [...c.querySelectorAll('.lg-sp')].map(e => e.innerText) : []]);
          R.search = hit.length >= 1 && hit.every(h => h[1].some(x => /^Torsk/.test(x))); R.mark = hit.filter(h => LL(PORTS.find(p => p.name === h[0]).p).lat >= 62).every(h => h[1].some(x => /^Torsk · torskekvoten din er full|^Torsk .*torskekvoten din er full/.test(x))) && hit.some(h => LL(PORTS.find(p => p.name === h[0]).p).lat >= 62);
          document.getElementById('lgAQ').value = ''; __tap('[data-pa="lgAFind"]'); await __w(120);
          __tap('[data-pa="lgKvAll"]'); await __w(200);
          R.all = [...document.querySelectorAll('.lg-avt')].some(c => c.querySelector('.fr-row b').textContent === 'Torsk til ' + portById(__DB.here).name) && !document.querySelector('.lg-kv');
          // the view does not hang on: a tab ends it, and so do ten minutes
          __tap('#kvFull'); PHONE.open('kvote'); await __w(200); document.querySelector('#kvFull [data-pa="lgKv"]').click(); await __w(250); R.on1 = !!document.querySelector('.lg-kv'); LAG2._G.otherAt = Date.now() - 601000; PHONE.render(); await __w(120); R.off10 = !document.querySelector('.lg-kv');
          R.same = JSON.stringify(S.quota) === q1; S.quota = JSON.parse(q0); __DB.A.cur = __DB.A.cur.filter(x => x.id !== 22 && x.id !== 23); await __sync(); R.after = LAG2.codFull(); return R; })()"""))
        print(ok(r['lim'] and r['before'] == [False, True] and r['card'] and r['btnH'] >= 48 and hK >= 48 and r['inside'] and r['open'] and r['noCod'] and r['offers'] and r['second']),
              'the card «Torskekvoten er full» has «Lagets avtaler på andre arter» (48 px in both formats, inside the card): one tap opens «Avtaler» with the cod north of 62° N set aside (the lag\'s agreement on saithe, the cod on Vestlandet, and the plants\' other species), a second shows the plant on the chart', [r['before'], r['card'], r['btnH'], hK, r['inside'], r['open'], r['cur'], r['nOff'], r['second']])
        print(ok(r['search'] and r['mark'] and r['all'] and r['on1'] and r['off10'] and r['same'] and r['after'] is False),
              'a search shows the cod too, marked «torskekvoten din er full» at the plants north of 62° N; «Vis alle avtaler og tilbud» brings the cod back; the view ends by itself after ten minutes; S.quota is as it was', [r['search'], r['mark'], r['all'], r['on1'], r['off10'], r['same'], r['after']])

        # a member wishes and takes it back; a closed week has nothing to sign or wish for
        r = await ev("""(async () => { const R = {}; __DB.rank = 0; __tap('[data-pa="lgTab"][data-t="avt"]'); await __sync(); const b = () => [...document.querySelectorAll('.lg-offer')].map(c => c.querySelector('[data-pa="lgWish"]')).filter(Boolean)[0];
          R.wishBtn = !!b() && !document.querySelector('[data-pa="lgSign"]') && /Trykk på en størrelse for å ønske den/.test(__txt()); const d = Object.assign({}, b().dataset);
          __calls.length = 0; b().click(); await __w(400); R.wish = __fn('lag2_avtale_wish'); R.on = !!document.querySelector('.lg-size.on') && /1 ønske/.test(document.querySelector('.lg-size.on').innerText);
          __calls.length = 0; document.querySelector('.lg-size.on').click(); await __w(400); R.unwish = __fn('lag2_avtale_wish'); R.off = !document.querySelector('.lg-size.on');
          R.d = [d.port, +d.z];
          __DB.A.open = false; __DB.rank = 2; await __sync(); const t = __txt();
          R.closed = !document.querySelector('[data-pa="lgSign"]') && !document.querySelector('[data-pa="lgWish"]') && /Nye avtaler kan tegnes fra mandag kl\\. 06/.test(t) && document.querySelectorAll('.lg-size[disabled]').length >= 3 && !/og mer for hvert kilo/.test(t);
          R.dockClosed = LAG2.dockLine(portById(__DB.here)).replace(/<[^>]+>/g, '');
          S.lastSale = {port:__DB.here, t:S.t, lines:[{sp:'sei', kg:1200, kr:24000}], total:24000}; R.slipClosed = LAG2.slipLine(); S.lastSale = null;
          __DB.A.open = true; return R; })()""")
        print(ok(r['wishBtn'] and len(r['wish']) == 1 and r['wish'][0]['p_port'] == r['d'][0] and r['wish'][0]['p_size'] == r['d'][1] and r['on'] and r['unwish'] == [{'p_port': None}] and r['off']),
              'a member wishes for a size with one tap, the board sees the count, and the same tap takes the wish back', [r['wish'], r['unwish']])
        print(ok(r['closed'] and 'På lagets avtale' not in r['dockClosed'] and r['slipClosed'] == ''), 'when the week\'s agreements are closed there is nothing to sign or wish for, the app says when the next week opens, and the landing page says nothing of the agreement', [r['dockClosed'], r['slipClosed']])

        # FL6: the lag's standing with the plants. Level 1 everywhere to begin with; then nine filled at the plant here (level 3, +2, six to
        # level 4, the fast leverandør) and two on Vestlandet: the card, the offers with the level's points and the fourth size, the
        # messages (once), signing «Hovedleverandør», the board with the fast leverandør first, and the landing page
        r = await ev("""(async () => { const R = {}, here = portById(__DB.here), m0 = S.msgs.length;
          PHONE.open('lag'); __tap('[data-pa="lgTab"][data-t="avt"]'); await __sync(); let t = __txt();
          const A0 = LAG2._G.av.d, signed = __DB.A.cur.filter(x => x.port === __DB.here).map(x => x.sp), free = lagTilbud(here, A0.w, lagMonths(A0.gh), 3).filter(o => !signed.includes(o.sp));
          const zs = () => { const z = [...document.querySelectorAll('.lg-offer')][0].querySelector('.lg-sizes'); return z ? [...z.querySelectorAll('button')].map(b => b.innerText.replace(/\\s+/g, ' ').trim()) : []; };
          R.free = free.map(o => o.sp); R.start = /Lagets omdømme hos mottakene/.test(t) && /Nivå 1 av 5 hos alle mottak\\. 3 fylte avtaler hos samme mottak gir nivå 2/.test(t) && /Omdømmet synker aldri/.test(t); R.z1 = zs();
          __DB.A.rep = [{port:__DB.here, n:9, lvl:3, add:2, next:15, fast:true}, {port:__DB.far, n:2, lvl:1, add:0, next:3, fast:false}];
          __DB.top[__DB.here] = [{id:9, name:'Nordavind', col:3, kg:6400, n:4, mine:true, fast:true}, {id:5, name:'Havsula', col:2, kg:12400, n:6, mine:false, fast:false}];
          LAG2._G.topAt = {}; LAG2._G.top = {}; LAG2._G.topOpen = null; await __sync(); t = __txt(); R.z3 = zs();
          R.card = /Nivå 3 av 5 · \\+2 prosentpoeng/.test(t) && /Mot nivå 4: 1 av 7 fylte avtaler · 9 fylt i alt/.test(t) && /Fast leverandør denne sesongen/.test(t) && /Mot nivå 2: 2 av 3 fylte avtaler · 2 fylt i alt/.test(t) && !/hos alle mottak/.test(t);
          R.bars = [...document.querySelectorAll('.lg-omdr .lg-bar div')].map(e => e.style.width);
          const c0 = [...document.querySelectorAll('.lg-offer')][0]; R.offer = /Lagets omdømme her: Nivå 3 av 5 · \\+2 prosentpoeng/.test(c0.innerText) && /Fast leverandør/.test(c0.innerText) && !/Lagets omdømme her/.test([...document.querySelectorAll('.lg-offer')][2] ? [...document.querySelectorAll('.lg-offer')][2].innerText : '');
          R.want = free.length ? free[0].sizes.map(z => z.pct + ':' + z.kg) : []; R.wantOk = !free.length || (free[0].sizes.length === 4 && free[0].sizes[0].pct === 6 && free[0].sizes[3].pct === 14 && free[0].sizes[3].kg === lagAvtKg(free[0].sp, 4));
          R.msgs = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').map(m => m.no); await __sync(); R.once = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').length;
          const hs = [...document.querySelectorAll('#phView .ph-btn, #phView .ph-sub button, #phView input')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0); R.minH = Math.min(...hs);
          document.querySelector('.lg-omd').scrollIntoView(); return R; })()""")
        await shot('lag2-omdomme-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render(); document.querySelector('.lg-omd').scrollIntoView()"); await pg.wait_for_timeout(250); await shot('lag2-omdomme-liggende.png')
        hL = await ev("Math.min(...[...document.querySelectorAll('#phView .lg-size')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0))")
        await ev("document.querySelector('.lg-offer').scrollIntoView()"); await pg.wait_for_timeout(150); await shot('lag2-hovedlev-liggende.png')
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render(); document.querySelector('.lg-offer').scrollIntoView()"); await pg.wait_for_timeout(200); await shot('lag2-hovedlev-staaende.png')
        r2 = await ev("""(async () => { const R = {}, here = portById(__DB.here), c = () => [...document.querySelectorAll('.lg-offer')][0], b4 = () => c().querySelector('[data-pa="lgSign"][data-z="4"]');
          R.has4 = !!b4(); if (R.has4){ const sp = b4().dataset.sp; __calls.length = 0; b4().click(); await __w(80); b4().click(); await __w(400); R.sign = __fn('lag2_avtale_sign').map(a => [a.p_port === __DB.here, a.p_sp === sp, a.p_size]);
            const t = __txt(); R.signed = new RegExp(SPECIES[sp].no + ' til ' + here.name).test(t) && /Hovedleverandør · \\+14 %/.test(t); }
          __calls.length = 0; __tap('.lg-offer [data-pa="lgTop"]'); await __w(300); const bd = document.querySelector('.lg-top'), li = bd ? [...bd.querySelectorAll('li')].map(e => e.innerText.replace(/\\s+/g, ' ')) : [];
          R.board = li; R.boardOk = /Fast leverandør er laget som fylte flest avtaler her forrige sesong/.test(document.querySelector('.lg-fastn') ? document.querySelector('.lg-fastn').innerText : '') && li.length === 2 && /Fiskarlaget Nordavind fast leverandør/.test(li[0]) && !/ukas leverandør/.test(li[0]) && /Fiskarlaget Havsula ukas leverandør/.test(li[1]) && bd.querySelectorAll('li.fast').length === 1;
          __DB.top[__DB.here][0].kg = 0; __DB.top[__DB.here][0].n = 0; LAG2._G.topAt = {}; LAG2._G.top = {}; LAG2.dockLine(here); await __w(300); R.dock = LAG2.dockLine(here).replace(/<[^>]+>/g, ''); R.none = /ikke levert denne uka/.test(document.querySelector('.lg-top li').innerText);
          R.dockOk = /Fast leverandør her: Fiskarlaget Nordavind \\(laget ditt\\)/.test(R.dock) && /Ukas leverandør her: Fiskarlaget Havsula \\(12,4 tonn\\)/.test(R.dock) && R.dock.indexOf('Fast leverandør her') < R.dock.indexOf('Ukas leverandør her');
          __DB.top[__DB.here] = [{id:5, name:'Havsula', col:2, kg:12400, n:6, mine:false}, {id:9, name:'Nordavind', col:3, kg:6400, n:4, mine:true}]; __DB.A.cur = __DB.A.cur.filter(x => x.size !== 4); LAG2._G.topAt = {}; LAG2._G.top = {}; LAG2._G.topOpen = null; await __sync(); return R; })()""")
        r.update(r2)
        print(ok(r['start'] and all('Hovedleverandør' not in z for z in r['z1']) and len(r['z1']) in (0, 3)), 'the lag\'s standing: level 1 of 5 with every plant to begin with, three filled at the same plant give level 2, and the plant offers three sizes', [r['start'], r['z1'], r['free']])
        print(ok(r['card'] and r['bars'] == ['14%', '67%'] and r['offer']), 'the card has each plant with the agreements filled, the level, its points, what the next level takes and «Fast leverandør denne sesongen»; the plant\'s offers say the level', [r['card'], r['bars'], r['offer']])
        print(ok(r['wantOk'] and (not r['free'] or (len(r['z3']) == 4 and r['z3'][3].startswith('Hovedleverandør') and '+14 %' in r['z3'][3] and '+6 %' in r['z3'][0])) and r['minH'] >= 48 and hL >= 48),
              'on level 3 the plant offers two percentage points more and the fourth size, «Hovedleverandør», and everything to tap is 48 px in both formats', [r['z3'], r['want'], r['minH'], hL])
        print(ok(len(r['msgs']) == 2 and r['once'] == 2 and r['msgs'][0].startswith('Laget har nådd nivå 3 hos ' + P['here'] + ': nye avtaler der gir 2 prosentpoeng mer i tillegg') and '«Hovedleverandør»' in r['msgs'][0] and r['msgs'][1].startswith('Laget er fast leverandør hos ' + P['here'])),
              'a new level (with what it gives) and «fast leverandør» are said in a message, once each', [r['msgs'], r['once']])
        print(ok((not r['free'] and not r['has4']) or (r['has4'] and r['sign'] == [[True, True, 4]] and r['signed'])), 'the formann signs «Hovedleverandør» with two taps, and the agreement stands with the size\'s 12 % and the level\'s 2', [r['has4'], r.get('sign'), r.get('signed')])
        # one who joins a lag that has a standing already gets no row of messages for it: the first look is not news
        r3 = await ev("""(async () => { const m0 = S.msgs.length, id0 = __DB.lag.id; __DB.lag.id = 77; S.lgSeen = {hint:1}; await __sync(); const n1 = S.msgs.slice(m0).filter(m => /nivå|fast leverandør/.test(m.no)).length;
          __DB.A.rep[1] = {port:__DB.far, n:3, lvl:2, add:1, next:8, fast:false}; await __sync(); const n2 = S.msgs.slice(m0).filter(m => /Laget har nådd nivå 2/.test(m.no)).length; __DB.A.rep[1] = {port:__DB.far, n:2, lvl:1, add:0, next:3, fast:false}; __DB.lag.id = id0; await __sync(); return [n1, n2]; })()""")
        print(ok(r3 == [0, 1]), 'a new member of a lag with a standing gets no messages for what the lag has already, and one for the next level it reaches', r3)
        print(ok(r['boardOk'] and r['none'] and r['dockOk']), 'the plant\'s board has the fast leverandør first (also with nothing landed this week) and the supplier of the week by the kilos; the landing page says both', [r['board'], r['dock']])

        # the landing page at the plant, and the note after the landing; an agreement filled is said once
        r = await ev("""(async () => { const R = {}, here = portById(__DB.here), m0 = S.msgs.length; await __sync();
          __calls.length = 0; LAG2._G.topAt = {}; LAG2._G.top = {}; let d = LAG2.dockLine(here); await __w(300); d = LAG2.dockLine(here); R.dock = d.replace(/<[^>]+>/g, '');
          R.dockOk = /På lagets avtale: Sei, 6,4 tonn av 20 tonn, \\+7 % når den er fylt/.test(R.dock) && /Ukas leverandør her: Fiskarlaget Havsula \\(12,4 tonn\\)/.test(R.dock) && !/Fiskarlag-appen/.test(R.dock);
          R.topOnce = __fn('lag2_mottak_top').length; R.notPlant = LAG2.dockLine({id:'x', mottak:false}) === '' && LAG2.dockLine(null) === '';
          S.hold.push({sp:'sei', kg:480, cls:1, n:100, fresh:100, bled:true, iced:true, hr:0}); R.aboard = /Du har 480 kg om bord/.test(LAG2.dockLine(here).replace(/<[^>]+>/g, ''));
          try { const pg = landPage(); R.inPage = /På lagets avtale/.test(pg) && pg.indexOf('På lagets avtale') < pg.indexOf('data-act="sell"'); } catch (e){ R.inPage = 'err ' + e.message; }
          const tv = S.tut ? S.tut.v : undefined; S.tut = Object.assign(S.tut || {}, {v:2}); R.firstTrip = LAG2.dockLine(here); if (tv === undefined) delete S.tut.v; else S.tut.v = tv;
          PHONE.open('lever'); await __w(150); return R; })()""")
        await shot('lag2-levering-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-levering-liggende.png'); await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(200)
        r2 = await ev("""(async () => { const R = {}, here = portById(__DB.here), m0 = S.msgs.length; S.hold.pop();
          S.lastSale = {port:here.id, t:S.t, lines:[{sp:'sei', kg:1200, kr:24000}, {sp:'torsk', kg:300, kr:15000}], total:39000}; const sl = LAG2.slipLine().replace(/<[^>]+>/g, '');
          R.slip = sl; R.slipOk = /Levert på lagets avtale: 1\\s200 kg sei\\. Tillegget på 7 % kommer når avtalen er fylt og uka er omme/.test(sl) && !/torsk/.test(sl);
          S.lastSale.t = S.t - 500; R.slipOld = LAG2.slipLine(); S.lastSale.t = S.t;
          __DB.A.cur[0].hit = true; __DB.A.cur[0].got = 20500; await __sync(); R.hitMsg = S.msgs.slice(m0).filter(m => /Laget har fylt avtalen: sei til /.test(m.no)).length; await __sync(); R.hitOnce = S.msgs.slice(m0).filter(m => /Laget har fylt avtalen/.test(m.no)).length;
          PHONE.open('lag'); __tap('[data-pa="lgTab"][data-t="avt"]'); await __w(150); const t = __txt();
          R.hitCard = /20,5 tonn av 20 tonn · fylt/.test(t) && /Avtalen er fylt, så det som leveres nå, gir ikke mer tillegg/.test(t); R.hitDock = /Avtalen er fylt\\./.test(LAG2.dockLine(here).replace(/<[^>]+>/g, '')); R.hitSlip = LAG2.slipLine(); S.lastSale = null;
          // a player in no lag, who has a bonus to fetch from the lag she has left: the bonus, the supplier of the week at the plant, and the plant's lags in the app
          __DB.lag = null; __DB.A.due = [{id:72, port:__DB.far, sp:'sei', w:47, pct:7, kr:3500, name:'Nordavind'}]; await __sync(); const n = LAG2.dockLine(here).replace(/<[^>]+>/g, '');
          R.noLag = /Ukas leverandør her: Fiskarlaget Havsula/.test(n) && /Lagene står i Fiskarlag-appen på telefonen/.test(n) && !/På lagets avtale/.test(n);
          PHONE.open('lag'); await __w(300); const tn = __txt(); R.noLagApp = /Hent tillegget · 3\\s500 kr/.test(tn) && /Stift et lag/.test(tn) && /Lagene som leverer i /.test(tn) && /Fiskarlaget Havsula/.test(tn) && /ukas leverandør/.test(tn);
          const c0 = S.cash; __tap('[data-pa="lgClaim"]'); await __w(500); R.noLagClaim = S.cash - c0;
          // Kystposten
          const st = pressStory({kind:'avt', d:{lag:'Nord<b>avind', port:here.id, sp:'sei', kg:60000, n:5}, x:here.p.x, y:here.p.y, gh:S.t / 60});
          R.story = !!st && st.h[0] === 'Fiskarlaget Nordbavind fylte avtalen med mottaket i ' + here.name && /5 medlemmer leverte 60 tonn sei/.test(st.ing[0]) && st.big === true && pressStory({kind:'avt', d:{lag:'', port:here.id, sp:'sei', kg:1, n:3}, x:0, y:0, gh:0}) === null;
          return R; })()""")
        r.update(r2)
        print(ok(r['dockOk'] and r['topOnce'] == 1 and r['notPlant'] and r['aboard'] and r['inPage'] is True and r['firstTrip'] == ''), 'the landing page at the plant in Finnmark says how far the lag\'s agreement is, what you have aboard of it, and who leads the plant\'s board (asked for once), above «Lever»; nothing of it on the first trip', [r['dock'], r['topOnce'], r['inPage'], r['firstTrip']])
        print(ok(r['slipOk'] and r['slipOld'] == ''), 'after the landing the page says what went on the agreement, for a few hours', r['slip'])
        print(ok(r['hitMsg'] == 1 and r['hitOnce'] == 1 and r['hitCard'] and r['hitDock'] and r['hitSlip'] == ''), 'an agreement the lag has filled is said in a message, once; the card and the landing page say it is filled, and that what is landed now gives no more bonus', [r['hitMsg'], r['hitOnce'], r['hitCard'], r['hitDock']])
        print(ok(r['noLag'] and r['noLagApp'] and r['noLagClaim'] == 3500), 'a player in no lag sees the supplier of the week at the plant and the plant\'s lags in the app, and fetches a bonus from the lag she has left', [r['noLag'], r['noLagApp'], r['noLagClaim']])
        print(ok(r['story']), 'Kystposten\'s story of a large agreement filled has the lag\'s name (signs that could be code taken out) and no player\'s')
        # FL6, a player in no lag: «Fast leverandør» on the landing page and on the plant's board, at a plant in the south, in the middle
        # and in the north, in both formats
        seen = []
        for reg in ('sor', 'midt', 'nord'):
            q = await ev("""(async reg => { const p = PORTS.filter(x => x.mottak && landsdel(x.p) === reg).sort((a, b) => (a.name < b.name ? -1 : 1))[0], b = S.boat; if (!p) return null;
              b.port = p.id; b.status = 'port'; b.pos = {x:p.p.x, y:p.p.y}; __DB.lag = null; __DB.A.due = [];
              __DB.top[p.id] = [{id:31, name:'Storegga', col:4, kg:0, n:0, mine:false, fast:true, liga:{div:1, place:2, pts:900, s:12}}, {id:5, name:'Havsula', col:2, kg:8200, n:3, mine:false, fast:false}];
              LAG2._G.topAt = {}; LAG2._G.top = {}; await __sync(); LAG2.dockLine(p); await __w(300); const d = LAG2.dockLine(p).replace(/<[^>]+>/g, '');
              if (!S.hold.some(h => h.sp === 'sei')) S.hold.push({sp:'sei', kg:480, cls:1, n:100, fresh:100, bled:true, iced:true, hr:0});
              let inPage = false; try { inPage = /Fast leverandør her/.test(landPage()); } catch (e){ inPage = 'err ' + e.message; }
              PHONE.show(true); PHONE.open('lag'); await __w(300); const t = __txt(), li = [...document.querySelectorAll('.lg-top li')].map(e => e.innerText.replace(/\\s+/g, ' '));
              const bd = document.querySelector('.lg-top'); if (bd) bd.scrollIntoView();
              return {reg, name:p.name, lat:Math.round(natLL(p.p).lat * 10) / 10, dock:d, inPage, li, noLag:/Stift et lag/.test(t),
                ok:/Fast leverandør her: Fiskarlaget Storegga/.test(d) && !/laget ditt/.test(d) && /Ukas leverandør her: Fiskarlaget Havsula \\(8,2 tonn\\)\\. Lagene står i Fiskarlag-appen på telefonen/.test(d) && li.length === 2 && /Fiskarlaget Storegga fast leverandør/.test(li[0]) && /ikke levert denne uka/.test(li[0]) && /Fiskarlaget Havsula ukas leverandør/.test(li[1])}; })""", reg)
            seen.append(q)
            if not q: continue
            await shot('lag2-fast-%s-staaende.png' % reg)
            await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render(); document.querySelector('.lg-top') && document.querySelector('.lg-top').scrollIntoView()"); await pg.wait_for_timeout(250); await shot('lag2-fast-%s-liggende.png' % reg)
            await ev("PHONE.open('lever')"); await pg.wait_for_timeout(250); await shot('lag2-fastlev-%s-liggende.png' % reg)
            await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-fastlev-%s-staaende.png' % reg)
        print(ok(len(seen) == 3 and all(q and q['ok'] and q['inPage'] is True and q['noLag'] for q in seen) and seen[0]['lat'] < 62 and seen[2]['lat'] > 65 and len(set(q['name'] for q in seen if q)) == 3),
              'a player in no lag sees the plant\'s fast leverandør on the landing page and first on the plant\'s board, at a plant in the south, in the middle and in the north', [(q['reg'], q['name'], q['lat'], q['ok'], q['inPage'], q['dock'][:160], q['li']) if q else None for q in seen])
        await ev("(() => { window.cloudRpc = __real; CLOUD.on = __c0.on; CLOUD.user = __c0.user; PHONE.show(false); })()")
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
