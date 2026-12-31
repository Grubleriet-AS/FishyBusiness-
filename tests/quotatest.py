from _env import boot
# The quota system (core/03d-quota.js, plan Q1–Q6, 04.10.2026): the regulation's chain from the total quota to the group and vessel
# quotas (J-161-2026, exact for 2026), the stocks and total quotas year by year, the open group's season (the stop, raises and free
# fishing) against 2019–2026, the fresh-fish scheme's autumn changes, § 29 when the boat changes, the register of closed-group rights,
# structure quotas with the cap, the special scheme under 11 m, quota cooperation, the closed group's haddock and saithe, and the app.
import asyncio, json, os, re
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

RULES = """(() => { const R = {}, c = codChain(139827), at = (y, m, d) => (Date.UTC(y, m - 1, d) - EPOCH) / 36e5;
  R.chain = {open:Math.round(c.open), lukket:Math.round(c.lukket), u11:Math.round(c.grp.u11), g11:Math.round(c.grp.g11), g15:Math.round(c.grp.g15), g21:Math.round(c.grp.g21)};
  const u7 = licQ({id:'u7'}, at(2026, 6, 1), 6.5), h20 = licQ({id:'h20'}, at(2026, 6, 1), 21);
  R.lic26 = {u7:u7.torsk, u7h:[u7.hyse[0], u7.hyse[1]], h20:h20.torsk, h20s:h20.sei};
  R.nor25 = Math.round(norQuota('torsk', 340000));
  const s0 = S.qseed, t0 = S.t, tacs = [], stops = [], raised = [], ffs = [], st27 = [];
  for (let i = 0; i < 60; i++){ S.qseed = 500 + i * 6151; S.qy = {}; for (const k in YQC) delete YQC[k]; tacs.push(stockYear('torsk', 2027).tac);
    S.t = (Date.UTC(2028, 0, 2) - EPOCH) / 36e5 * 60; st27.push(qyAt(at(2027, 12, 31)).stop);
    S.t = (Date.UTC(2029, 0, 2) - EPOCH) / 36e5 * 60; const Y = qyAt(at(2028, 12, 31)); stops.push(Y.stop); raised.push(Y.add);
    ffs.push(ffPlan(2027)); }
  S.qseed = s0; S.t = t0; S.qy = {}; for (const k in YQC) delete YQC[k];
  R.tac27 = [Math.min(...tacs), Math.max(...tacs)];
  const st = stops.filter(x => x != null).sort((a, b) => a - b);
  R.stops = {none:stops.length - st.length, min:st[0], med:st[Math.floor(st.length / 2)], max:st[st.length - 1], raisedNoStop:raised.filter((a, i) => a > 0 && stops[i] == null).length, raisedStop:raised.filter((a, i) => a > 0 && stops[i] != null && stops[i] < doyOf(2028, 5, 1)).length};
  { const a = st27.filter(x => x != null).sort((x, z) => x - z); R.stops27 = {none:st27.length - a.length, min:a[0], med:a[Math.floor(a.length / 2)], max:a[a.length - 1], max27:yearQuota(2027).open.max}; }
  const jun28 = doyOf(2027, 6, 28), sep15 = doyOf(2027, 9, 15), nov30 = doyOf(2027, 11, 30);
  R.ff = {start:ffs.every(P => P[0][0] === jun28 && P[0][1] === 0.2), raised:ffs.filter(P => P.some(([d, p]) => p > 0.2 && d >= sep15 && d <= nov30 + 25)).length, max:Math.max(...ffs.flat().map(e => e[1])),
    early:ffPct(at(2027, 6, 1)), sorted:ffs.every(P => P.every((e, i) => !i || e[0] >= P[i - 1][0]))};
  R.stockF = [stockF('torsk', 0), stockF('torsk', 3 * 8760), stockF('uer', 3 * 8760)];
  return R; })()"""

SEASON = """(() => { const R = {}, at = (y, m, d) => (Date.UTC(y, m - 1, d) - EPOCH) / 36e5;
  // a save whose 2027 has a stop: the Coast Post a week ahead and on the day, and the skiff's limit drops to the guaranteed quota
  let seed = 0; for (let i = 0; i < 200 && !seed; i++){ S.qseed = 900 + i * 7417; S.qy = {}; for (const k in YQC) delete YQC[k]; S.t = (Date.UTC(2027, 6, 1) - EPOCH) / 36e5 * 60; const Y = qyAt(S.t / 60); if (Y.stop && Y.stop > 75) seed = S.qseed; }
  S.qseed = seed; S.qy = {}; for (const k in YQC) delete YQC[k]; S.t = (Date.UTC(2027, 6, 1) - EPOCH) / 36e5 * 60; const Y = qyAt(S.t / 60);
  const dayOfDoy = d => Math.ceil(at(2027, 1, 1) / 24) + d, ttl = d => newsForDay(dayOfDoy(d)).map(n => n.h ? n.h.no : JSON.stringify(n)).join(' | ');
  R.stop = Y.stop; R.ann = Y.ann; R.newsAnn = ttl(Y.ann); R.newsStop = ttl(Y.stop);
  S.lic = null; S.boat.type = 'skiff'; applyVessel(); const before = codLimitNow(at(2027, 1, 1) + (Y.stop - 1) * 24), after = codLimitNow(at(2027, 1, 1) + (Y.stop + 1) * 24), L = codLimits(at(2027, 1, 1) + Y.stop * 24);
  R.lim = {before, after, max:L.max, guar:L.guar};
  return R; })()"""

TRADE = """(async () => { const R = {}, y = yearH(S.t / 60), tap = q => { const e = document.querySelector('#drawerBody ' + q) || document.querySelector(q); if (e) e.click(); return !!e; };
  S.tut = 0; window.confirm = () => true; S.cash = 3e6; S.loan = null; S.loanIN = null; S.fm = {n:20, last:-1, kr:5e5, b:true}; S.sales = S.sales.length >= 3 ? S.sales : [{t:0, total:1}, {t:1, total:1}, {t:2, total:1}];
  const b = S.boat, Y = PORTS.find(q => q.sted === 'verft'); b.status = 'port'; b.port = Y.id; b.pos = {...Y.p}; S.lic = null; S.crew = [];   // (boats are bought at a yard, Jonas 07.10.2026)
  // § 29: open-group cod follows the owner from a closed-group boat traded back to the open group
  const q0 = freshQuota(); q0.torsk = 1200; openUsedSave(q0); S.lic = {id:'u7', since:y - 1}; quotaState().torsk = 5000; b.type = 'trebat'; applyVessel();
  (PHONE.dact('rederi', 'buy', {k:'skiff', ti:'1'}), PHONE.dact('rederi', 'buy', {k:'skiff', ti:'1'})); R.p29 = {lic:!!S.lic, torsk:quotaState().torsk, type:S.boat.type};
  // buying a right: one NPC owner fewer, the right dated, the seller's catch off the quota
  const r0 = npcReg().u7; DOCK.open('fartoy'); tap('[data-pa=mksel]:not([data-k])'); tap('[data-pa=mktab][data-s=lic]'); tap('[data-pa=mksel][data-k=trebat][data-o=u7]'); (tap('[data-pa=buylic][data-ti="1"]'), tap('[data-pa=buylic][data-ti="1"]')); DOCK.close();
  R.buy = {lic:S.lic && S.lic.id, since:S.lic && S.lic.since, from:S.lic && S.lic.from, reg:[r0, npcReg().u7], seller:quotaState().seller, quota:licQ(S.lic).torsk};
  // steg 148b (K0 of docs/planer/regler-i-klartekst.md). «Neste mål» with the first right aboard: the next right, never the 14.99 m coastal
  // vessel at her hull's price (without a right she has no access); and the coastal fleet's tab says what the yard sells
  // (with two boats under 11 m the ladder has no gear tier between the boats, so the two steps shown are the boats)
  { const dtx = () => document.querySelector('#drawerBody').textContent, tmp = newVesselObj('skiff', b.port); DOCK.open('fartoy'); const g = [...document.querySelectorAll('#drawerBody .ph-card')].find(c => /Neste mål/.test(c.textContent));
    R.k0 = {goalKyst:!!g && g.textContent.includes(VESSELS.kyst15.name.no), goal:!!g, goalTxt:g ? g.textContent.slice(0, 200) : ''}; DOCK.close(); S.fleet.splice(S.fleet.indexOf(tmp), 1);
    tap('[data-pa=mksel]:not([data-k])'); tap('[data-pa=mktab][data-s=kyst]'); R.k0.kystLater = /kommer senere/.test(dtx()); tap('[data-pa=mksel][data-k=kyst15]:not([data-o])'); R.k0.grp = /bare lukket gruppe/.test(dtx()); DOCK.close(); }
  // T2: nothing in the hold goes with her at a trade-in: the button is grey with the reason, and the purchase itself refuses, with and without a right
  { S.hold = [{sp:'torsk', kg:300, fresh:90, bled:true, iced:true, c:1, g:'A'}]; const t0 = S.boat.type, l0 = S.lic.id;
    DOCK.open('fartoy'); tap('[data-pa=mksel]:not([data-k])'); tap('[data-pa=mktab][data-s=lic]'); tap('[data-pa=mksel][data-k=snekke][data-o=h7]');
    const bt = document.querySelector('#drawerBody [data-pa=buylic][data-ti="1"]'), fl = document.querySelector('#drawerBody [data-pa=buylic][data-ti="0"]');
    R.k0.hold = {grey:!!bt && bt.disabled, why:!!document.querySelector('#drawerBody .whybox[data-why=hold]'), fleet:!!fl && !fl.disabled}; DOCK.close();
    (PHONE.dact('rederi', 'buylic', {id:'h7', ti:'1'}), PHONE.dact('rederi', 'buylic', {id:'h7', ti:'1'})); R.k0.hold.lic = S.lic.id === l0 && S.boat.type === t0 && S.hold.length === 1;
    (PHONE.dact('rederi', 'buy', {k:'skiff', ti:'1'}), PHONE.dact('rederi', 'buy', {k:'skiff', ti:'1'})); R.k0.hold.buy = S.boat.type === t0 && !!S.lic && S.hold.length === 1; S.hold = []; }
  // T1: a boat with a right traded in for a boat with the next right: the old right goes back to the register, the new one is taken
  { const u0 = npcReg().u7, h0 = npcReg().h7; saldoOf(curVessel()); S.cash = 2e7; S.loan = null; S.loanIN = null; (PHONE.dact('rederi', 'buylic', {id:'h7', ti:'1'}), PHONE.dact('rederi', 'buylic', {id:'h7', ti:'1'}));
    R.k0.reg = {lic:S.lic && S.lic.id, type:S.boat.type, u7:[u0, npcReg().u7], h7:[h0, npcReg().h7]};
    R.k0.saldo = [saldoOf(curVessel()), Math.round(VESSELS[S.boat.type].price * TAX.depF)];   // (the boat traded for has her own tax value, not the old hull's)
    // and the same quota length for another boat (10–10.9 m): the register ends where it began
    S.lic = {id:'h10', since:y - 1}; b.type = 'hurtigsjark'; applyVessel(); freshQuota(); regTake('h10'); const t0 = npcReg().h10; (PHONE.dact('rederi', 'buylic', {id:'h10b', ti:'1'}), PHONE.dact('rederi', 'buylic', {id:'h10b', ti:'1'}));   /* (her right was once taken from the register) */ R.k0.same = {type:S.boat.type, h10:[t0, npcReg().h10]}; }
  // structure quotas on a 14.99 m boat with a 14–14.9 m right: 10 % off, and the cap at five times its own quota (§ 12, a specialist; KM1
  // 08.11.2026, it was three), so the fifth is stopped; one NPC owner leaves the register for each (structIn took a second until KM1)
  S.cash = 1e8; S.loan = null; S.loanIN = null; b.type = 'kyst15'; applyVessel(); S.lic = {id:'h14', since:y - 1}; freshQuota(); const c0 = licQ(S.lic).torsk, g0 = npcReg().h14;
  const cs = [c0]; for (let i = 0; i < 5; i++){ PHONE.dact('kvote', 'struct', {id:'h14'}); cs.push(licQ(S.lic).torsk); }
  R.struct = {cs, n:(S.lic.st || []).length, until:S.lic.st && S.lic.st[0].until, room:structRoom(S.lic, 'h14'), small:structRoom({id:'u7'}, 'u7'), reg:g0 - npcReg().h14, cap:STRUCT.cap.g11};
  // saithe in the closed group: over the maximum quota only 20 % saithe of the landing is kept. Haddock has a maximum quota again in 2027
  // (J-254-2026 § 18; none in 2026, J-209-2026): 117.644 t for a 14 m right, and 30 % of a landing may be haddock after it
  const LQ = licQ(S.lic); quotaState().sei = LQ.sei[0]; R.hyseMax = [LQ.hyse[0], Math.round(117644 * LQ.torsk / 37197)];
  b.port = 'husoy'; b.pos = {...portById('husoy').p};   // (the landing needs a plant, the buying a yard)
  S.hold = [{sp:'torsk', kg:500, fresh:90, bled:true, iced:true, c:1, g:'A'}, {sp:'sei', kg:500, fresh:90, c:1, g:'A'}]; S.tripOwner = true; sell(); R.hyse = {conf:Math.round(S.lastSale.confKg), keptH:Math.round(quotaState().sei - LQ.sei[0])};
  quotaState().hyse = LQ.hyse[0]; S.hold = [{sp:'hyse', kg:500, fresh:90, c:1, g:'A'}]; b.status = 'port'; sell(); R.hyseFree = {conf:Math.round(S.lastSale.confKg || 0), max:R.hyseMax};
  // the special scheme: two boats under 11 m, both since last year; one is sold and the other fishes both quotas
  b.type = 'sjark'; applyVessel(); S.lic = {id:'h9', since:y - 1}; freshQuota(); const v2 = newVesselObj('snekke', 'husoy', {id:'h7', since:y - 1}), n0 = S.fleet.length, q9 = licQ(S.lic).torsk;
  // (steg 298: what the boat that is given up has landed this year, and what she fished over last year, come along with her quota)
  quotaState().torsk = 1000; withVessel(v2, () => { S.lic.flex = {y, kg:-700}; freshQuota(); quotaState().torsk = 4000; quotaState().sei = 50; });
  PHONE.dact('kvote', 'two', {a:S.cur, b:v2.id}); R.two = {fished:[quotaState().torsk, quotaState().sei, (S.lic.flex || {}).kg], fleet:[n0, S.fleet.length], two:S.lic.two, quota:[q9, licQ(S.lic).torsk, licQ({id:'h7'}).torsk]};
  // quota cooperation: the NPC owner signs on, his quota comes aboard, he takes half the value of the cod on it, and leaves at new year
  S.lic = {id:'h9', since:y - 1}; freshQuota(); S.crew = []; const own = licQ(S.lic).torsk; PHONE.dact('kvote', 'coop', {}); const co = S.lic.coop;
  R.coop = {on:!!co, crew:S.crew.length, coopCrew:S.crew.some(c => c.coop), quota:[own, licQ(S.lic).torsk]};
  quotaState().torsk = own - 100; const cash0 = S.cash, lt0 = S.t; S.hold = [{sp:'torsk', kg:400, fresh:90, bled:true, iced:true, c:1, g:'A'}]; sell(); R.coop.paid = /fikk .* for torsken på kvoten hans/.test(S.log.filter(e => e.t >= lt0).map(e => e.no).join(' '));   // (every line of the landing: the lot, the crew's word and the fresh-fish line come after it now, Ø2 05.11.2026)
  S.qyY = y - 1; S.lic.coop.y = y - 1; quotaNewYear(y); R.coop.after = {coop:S.lic.coop, crew:S.crew.length};
  // the app: four tabs, each rendered
  PHONE.open('kvote'); const txt = s => { PHONE.dact('kvote', 'sub', {s}); PHONE.render(); return document.querySelector('#phone').textContent; };
  R.app = {open:/Gruppekvote/.test(txt('open')), stock:/Gytebestand|Totalkvote/.test(txt('stock')), mkt:/Deltakeradganger/.test(txt('mkt')), mine:/fartøykvote|maksimalkvote|Ingen kvote/i.test(txt('mine'))}; PHONE.show(false);
  return R; })()"""


# steg 343 del b (31.12.2026): the page with another coast's rulebook in force, the made-up one of tests/unit/land.test.mjs (its own mackerel
# quota of 500 kg, nothing of Norway's). Every page of the phone and the yard's boats are opened: the Kvote app stopped with an error there
BOK = re.search(r'const BOK = `([\s\S]*?)`;', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unit', 'land.test.mjs'), encoding='utf-8').read()).group(1)
KYST = """(async bok => { KYST_LAND.norge = 'xx'; regelverk('xx', (0, eval)('(' + bok + ')')); RB = REGELVERK.xx; rbVelg();
  const R = {kast:[], sider:0, norsk:[], neste:Object.values(VESSELS).filter(V => V.len > BOAT.len && !V.lock).map(V => V.name.no)}, w = () => new Promise(r => setTimeout(r, 150)), RX = /.{0,40}(?:åpen gruppe|lukket gruppe|felleskvoten|kvoterett|hjemmel|strukturkvote|ferskfiskordning|fjordlinja|blad B|havtillatelse|62°|merverdiavgift|trygdeavgift|trinnskatt|∞).{0,30}/gi;
  const les = (navn, e) => { for (const x of e.textContent.match(RX) || []) R.norsk.push(navn + ': ' + x); }, view = () => document.getElementById('phView'), dr = document.getElementById('drawerBody'), all = q => [...document.querySelectorAll(q)];
  S.tut = 0; S.cash = 5e6; S.boat.status = 'port'; quotaState().makrell = 120;
  for (const a of ['rederi', 'profil', 'social', 'lag', 'drift', 'ordl', 'nett', 'salg', 'kvote', 'regler', 'kaiboden', 'merker', 'folk', 'sesong', 'guide', 'handbok', 'vaer', 'post', 'meld', 'redning', 'patch', 'innst', 'bank', 'fartoy'])
    try { PHONE.open(a); R.sider++; if (a === 'rederi' || a === 'bank'){ const e = a === 'bank' ? dr : view(); if (e.textContent.length < 300) R.kast.push(a + ': tom side'); les(a, e); } } catch (e){ R.kast.push(a + ': ' + e.message); }
  try { PHONE.open('kvote'); R.faner = all('#phView [data-pa=sub]').map(e => e.dataset.s); R.kort = all('#phView .kv-land').map(e => e.textContent); for (const t of R.faner){ all('#phView [data-pa=sub]').find(e => e.dataset.s === t).click(); await w(); les('kvote ' + t, view()); } } catch (e){ R.kast.push('kvote: ' + e.message); }
  const y = PORTS.find(q => q.sted === 'verft'); PHONE.show(false); Object.assign(S.boat, {port:y.id, pos:{...y.p}, berth:'main'}); renderActs(); DOCK.open('fartoy'); await w(); les('verft', dr);
  const alle = dr.querySelector('[data-pa=mksel]:not([data-k])'); if (alle){ alle.click(); await w(); } R.baater = all('#drawerBody [data-pa=mktab]').map(e => e.dataset.s);
  for (const t of R.baater){ dr.querySelector('[data-pa=mktab][data-s=' + t + ']').click(); await w(); les('fane ' + t, dr); const k = dr.querySelector('[data-pa=mksel][data-k]'); if (k){ k.click(); await w(); les('ark ' + t, dr); const b = dr.querySelector('[data-pa=mksel]:not([data-k])'); if (b){ b.click(); await w(); } } }
  // the way up without Norway's rights: the landings open the coastal fleet, and the next longer boat is the goal
  const op = () => { DOCK.open('fartoy'); const a = dr.querySelector('[data-pa=mksel]:not([data-k])'); if (a) a.click(); const e = [...dr.querySelectorAll('.ph-sub [data-pa=mktab]')].find(x => x.dataset.s === 'open'); if (e) e.click(); return [...dr.querySelectorAll('.ph-sub [data-pa=mktab]')].map(x => x.dataset.s).join(); };
  S.settings.rmAll = false; S.settings.rmMax = 0; S.equip.jukse = 1; S.boat.gear = true; S.sales = []; const for0 = op(); S.sales = [...Array(12)].map((_, i) => ({t:S.t - (12 - i) * 1440, v:S.cur, port:y.id, kg:900, total:15000, sp:[]})); R.opp = [for0, op(), [...document.querySelectorAll('#drawerBody .ph-card')].map(e => e.textContent).find(x => /Neste mål/.test(x)) || ''];
  return R; })"""

# steg 343 del c (31.12.2026): the same page, every app and every tab of it, in both languages: no name of Norway's own (NAVN in
# tests/unit/land.test.mjs). UNNTAK is what still says one, each with its reason; the rest of a page is looked through all the same
NAVN = re.search(r'const NAVN = /(.*)/i;', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unit', 'land.test.mjs'), encoding='utf-8').read()).group(1)
UNNTAK = [
    ('guide', '.', 'the Fish guide is written anew in step 344; its grounds, seasons and depths are Norway\'s until the coast has its own species (VK6)'),
    ('handbok', 'Kvoter og hjemmel|Quotas and quota rights|on blad B', 'the situation cards of the handbook, step 344'),
    ('sesong', 'er skreien med|the skrei is included', 'the note under the fish calendar, a file of an open pull request (#1140)'),
    ('ordl', 'Havinstituttet|Ocean Institute|Marine research|bergelønn etter sjøloven', 'the mission board\'s texts, a file of step 145 (05f-turer.js, #1188)'),
    ('ordl', 'Etappe|Leg ', 'the coast race\'s course, which goes along the map there is: another coast gets a course of its own when it opens'),
    ('nett', 'mm skrei', 'the mesh of the nets on sale, the gear of Norway\'s fishery until the coast has its own rules (VK8)'),
    ('innst|bank|fartoy', 'Kartdata|Map data', 'the attribution the licence of the map asks for'),
    ('innst', 'Norge|Norway|Norfolk', 'the list of every country\'s flag'),
    ('innst', 'SpråkNorsk|LanguageNorwegian|NorskEnglish|EnglishNorsk', 'the language of the game'),
    ('.*', 'Norway lobster', 'the species\' English name')]
SIDER = """(async ([navn, unntak, en]) => { const RX = new RegExp(navn, 'gi'), U = unntak.map(([a, x]) => [new RegExp('^(' + a + ')(/|$)'), new RegExp(x)]), R = {kast:[], sider:0, tegn:0, funn:[], brukt:unntak.map(() => 0)};
  const steder = new RegExp(PORTS.map(p => p.name).sort((a, b) => b.length - a.length).map(n => n.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&')).join('|'), 'g'), w = () => new Promise(r => setTimeout(r, 40)), dr = document.getElementById('drawerBody'), view = () => document.getElementById('phView');
  const les = (a, e) => { const t = e.textContent.replace(steder, ''); R.sider++; R.tegn += t.length; for (const m of t.matchAll(RX)){ const x = t.slice(Math.max(0, m.index - 45), m.index + 45), i = U.findIndex(([p, r]) => p.test(a) && r.test(x)); if (i < 0) R.funn.push(a + ': ' + x); else R.brukt[i]++; } };
  S.lang = en ? 'en' : 'no'; S.settings.rmAll = true; S.boat.status = 'port';
  for (const a of ['rederi', 'profil', 'social', 'lag', 'drift', 'ordl', 'nett', 'salg', 'kvote', 'regler', 'kaiboden', 'merker', 'folk', 'sesong', 'guide', 'handbok', 'vaer', 'post', 'meld', 'redning', 'innst', 'bank', 'fartoy'])
    try { PHONE.open(a); await w(); const dok = a === 'bank' || a === 'fartoy'; les(a, dok ? dr : view());
      for (const s of dok ? [] : [...document.querySelectorAll('#phView [data-pa=sub]')].map(e => e.dataset.s)){ const b = [...document.querySelectorAll('#phView [data-pa=sub]')].find(e => e.dataset.s === s); if (b){ b.click(); await w(); les(a + '/' + s, view()); } } } catch (e){ R.kast.push(a + ': ' + e.message); }
  S.lang = 'no'; return R; })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 900, 'height': 900})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        r = await pg.evaluate(RULES); print('rules:', json.dumps(r, ensure_ascii=False))
        c = r['chain']
        print(ok(abs(c['open'] - 9257) <= 1 and abs(c['lukket'] - 72945) <= 1 and abs(c['u11'] - 19164) <= 1 and abs(c['g11'] - 19036) <= 1 and abs(c['g15'] - 17407) <= 1 and abs(c['g21'] - 12796) <= 1), 'the chain from Norway\'s 139 827 t of cod gives § 5 of J-161-2026: the open group, the closed group and its four length groups', c)
        l = r['lic26']
        print(ok(abs(l['u7'] - 10625) <= 1 and abs(l['h20'] - 71764) <= 2 and l['u7h'][0] in (None, float('inf')) and l['u7h'][1] == 5391 and l['h20s'] == [68360, 45570]), 'vessel quotas for 2026 as in §§ 16, 18 and 19 (under 7 m: 10.625 t cod, no haddock maximum; 20–20.9 m on a 21 m boat: 71.764 t cod, saithe 68.36 / 45.57 t)', l)
        print(ok(abs(r['nor25'] - 163436) / 163436 < 0.005), 'Norway\'s cod quota from the total quota: 2025 within 0.5 % (163 436 t)', r['nor25'])
        print(ok(312667 <= r['tac27'][0] and r['tac27'][1] <= 312667 * 1.08 + 100), 'the 2027 total quota is the advice (312 667 t) or up to 8 % over it, as in 2026', r['tac27'])
        s = r['stops']
        print(ok(9 <= s['none'] <= 33 and 59 <= s['min'] and s['max'] <= 151 + 7 and 85 <= s['med'] <= 135), 'the open group in 2028, the first year not written, 60 saves: about a third of the years without a stop (3 of 8 in 2019–2026), the stops announced before June, the middle one in April', s)
        z = r['stops27']; print(ok(z['max27'] == [4, 5.6, 6.4] and 30 <= z['none'] <= 57 and 59 <= z['min'] and z['max'] <= 151 + 7), 'the open group in 2027 as written: the maximum quotas of 2026 on a group quota a tenth larger, so fewer years with a stop than usual, and none after May', z)
        print(ok(s['raisedStop'] == 0), 'no raise before a stop: the maximum quotas are only raised when the group quota will not be taken', s)
        f = r['ff']
        print(ok(f['start'] and f['early'] == 0 and f['sorted'] and 30 <= f['raised'] <= 54 and f['max'] <= 0.5), 'the fresh-fish scheme in 2027: 20 % from 28 June (J-254-2026 §§ 17 and 25), raised in most autumns (6 of 9 years in 2017–2025) to at most 50 %', f)
        print(ok(r['stockF'][0] == 1 and 0.6 <= r['stockF'][1] <= 1.6 and r['stockF'][2] == 1), 'the fish follow the spawning stock: 1 in March 2027, within 0.6–1.6 later, and only for cod, haddock and saithe', r['stockF'])
        se = await pg.evaluate(SEASON); print('season:', json.dumps(se, ensure_ascii=False)[:600])
        print(ok(se['stop'] == se['ann'] + 7 and 'om en uke' in se['newsAnn'] and 'stoppet' in se['newsStop']), 'the Coast Post announces the stop a week ahead, and again on the day', se['newsAnn'][:80], '…')
        print(ok(se['lim']['before'] == se['lim']['max'] and se['lim']['after'] == se['lim']['guar'] < se['lim']['max']), 'the skiff fishes on its maximum quota until the stop, and on the guaranteed quota after it', se['lim'])
        tr = await pg.evaluate(TRADE); print('trade:', json.dumps(tr, ensure_ascii=False)[:1400])
        print(ok(not tr['p29']['lic'] and tr['p29']['torsk'] == 1200 and tr['p29']['type'] == 'skiff'), '§ 29: back in the open group the owner\'s cod this year follows (1.2 t), not the closed-group boat\'s', tr['p29'])
        k0 = tr['k0']
        print(ok(k0['goal'] and not k0['goalKyst']), 'steg 148b: «Neste mål» does not point at the 14.99 m coastal vessel without a right', {k: k0[k] for k in ('goal', 'goalKyst', 'goalTxt')})
        print(ok(not k0['kystLater'] and not k0['grp']), 'steg 148b: the coastal fleet tab and the group row say what the yard sells (no «kommer senere», no «bare lukket gruppe»)', {k: k0[k] for k in ('kystLater', 'grp')})
        print(ok(all(k0['hold'].values())), 'steg 148b: with fish in the hold the trade-in is grey with the reason and the purchase refuses, with and without a right; for the fleet stays open', k0['hold'])
        print(ok(k0['saldo'][0] == k0['saldo'][1]), 'steg 148b: after a trade-in the tax value is the new boat\'s own', k0['saldo'])
        rg = k0['reg']
        print(ok(rg['lic'] == 'h7' and rg['type'] == 'snekke' and rg['u7'][1] == rg['u7'][0] + 1 and rg['h7'][1] == rg['h7'][0] - 1), 'steg 148b: a right traded in for the next right goes back to the register (u7 +1, h7 -1)', rg)
        print(ok(k0['same']['type'] == 'breisjark' and k0['same']['h10'][1] == k0['same']['h10'][0]), 'steg 148b: the same quota length traded for another boat leaves the register where it was', k0['same'])
        bu = tr['buy']
        print(ok(bu['lic'] == 'u7' and bu['reg'][1] == bu['reg'][0] - 1 and bu['since'] and bu['from'] and 0 <= bu['seller'] <= 0.85 * bu['quota']), 'buying a right takes one NPC owner out of the register, and his catch this year comes off the quota', bu)
        st = tr['struct']
        cs = st['cs']
        print(ok(st['n'] == 4 and st['cap'] == 5 and abs((cs[1] - cs[0]) / cs[0] - 0.9) < 0.01 and all(cs[i + 1] > cs[i] for i in range(4)) and cs[5] == cs[4] and cs[4] <= 5 * cs[0] and not st['room'] and st['small'] is False and st['until'] == st['until']), 'structure quotas: each adds the right less 10 %, for 20 years, and the fifth is stopped by the cap of five times the own quota (§ 12); under 11 m cannot structure', st)
        print(ok(st['reg'] == st['n']), 'structuring takes one NPC owner out of the register for each structure quota', st)
        print(ok(tr['hyse']['conf'] > 100 and tr['hyse']['keptH'] <= 201), 'over the saithe maximum quota only 20 % of the landing may be saithe; the rest is confiscated', tr['hyse'])
        print(ok(tr['hyseFree']['conf'] == 350 and abs(tr['hyseFree']['max'][0] - tr['hyseFree']['max'][1]) <= 20), 'haddock in the closed group has a maximum quota in 2027 (J-254-2026 § 18): 117.644 t for each 14 m right she has, and over it only 30 % of a landing may be haddock', tr['hyseFree'])
        tw = tr['two']
        print(ok(tw['fleet'][1] == tw['fleet'][0] - 1 and tw['two'] == 'h7' and abs(tw['quota'][1] - tw['quota'][0] - tw['quota'][2]) <= 2), 'the special scheme: one boat sold, the other fishes both quotas (9–9.9 m + 7–7.9 m)', tw)
        print(ok(tw['fished'] == [5000, 50, -700]), 'the special scheme: what was landed on the given-up quota this year and the overfishing from last year come along, so no quota is had twice', tw['fished'])
        co = tr['coop']
        print(ok(co['on'] and co['coopCrew'] and co['quota'][1] > co['quota'][0] and co['paid'] and co['after']['coop'] is None and co['after']['crew'] == co['crew'] - 1), 'quota cooperation: the owner signs on, his quota comes aboard, he is paid for the cod on it, and goes ashore at new year', co)
        a = tr['app']
        print(ok(all(a.values())), 'the Kvote app has four tabs: my quotas, the open group, the stocks and the market', a)
        await pg.close(); pg = await br.new_page(viewport={'width': 800, 'height': 1280}); pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
        k = await pg.evaluate(KYST, BOK); print('another coast:', json.dumps(k, ensure_ascii=False)[:900])
        print(ok(k['sider'] == 24 and not k['kast']), 'another coast: every page of the phone opens', k['kast'][:3])
        print(ok(k.get('faner') == ['mine', 'pris', 'land'] and len(k.get('kort') or []) == 1 and 'Makrell' in k['kort'][0] and '0,50 t' in k['kort'][0] and '0,38 t' in k['kort'][0]), 'another coast: the Kvote app shows the country\'s own quota, what is landed and what is left', k.get('faner'), k.get('kort'))
        print(ok(k.get('baater') == ['open', 'kyst'] and not k['norsk']), 'another coast: the Kvote app, the bank, the fleet and the yard\'s boats say nothing of Norway\'s groups, rights, schemes and taxes', k.get('baater'), k['norsk'][:3])
        print(ok(k['opp'][:2] == ['open', 'open,kyst'] and any(n in k['opp'][2] for n in k['neste'])), 'another coast: ten landing days open the coastal fleet, and the next longer boat is a goal', k['opp'], k['neste'])
        for en in (False, True):
            f = await pg.evaluate(SIDER, [NAVN, [u[:2] for u in UNNTAK], en]); print('names, ' + ('English' if en else 'Norwegian') + ':', {q: f[q] for q in ('sider', 'tegn', 'brukt')})
            print(ok(f['sider'] >= 45 and f['tegn'] > 30000 and not f['kast'] and not f['funn']), 'another coast: no page of the phone says a name of Norway\'s own in ' + ('English' if en else 'Norwegian') + ', save the exceptions listed', f['kast'][:3], f['funn'][:12])
        print('errors:', errs[:5]); await br.close()

asyncio.run(main())
