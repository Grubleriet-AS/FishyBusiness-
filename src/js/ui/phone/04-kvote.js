  // the Kvote app: your quotas, the open group's season, the stocks, and the market for rights (core/03d-quota.js)
  // (KM3: Marked is Kvotemarkedet, kvMkt in 04b-kvotemarked.js; what stood here is its first tab, Registeret, kvReg below)
  // (Jonas 16.11.2026: «Legg prisene fra salgslaget og landingene inn i en annen app» → «Kvote»: Priser and Landinger are tabs here,
  // drawn by salg('pris') and salg('land') in 09-vaer-post-salg-redning.js; the app 'salg' is Toppliste)
  // ---- the stages (steg 152, K4 of docs/planer/regler-i-klartekst.md; Jonas 25.11.2026, V1 A: every app stands, what is in them follows
  // the stage). stShow(n): what belongs to stage n is shown first once the player is there (rmStage, core/03l-room.js; the highest
  // reached is kept in S.settings.rmMax, so nothing shown once goes away), or always with «Vis alt» in the settings. What is not shown
  // first lies under «Mer» on the same page: nothing is hidden for good, no app and no action is locked, and a warning is never staged.
  // (the tests play with vis1 in the address, as with «Vis alt» on: tests/_env.py)
  const stNow = () => { const st = S.settings || (S.settings = {}), n = Math.max(rmStage(), st.rmMax || 0); if (n !== st.rmMax) st.rmMax = n; return n; };
  const stAll = () => S.settings && S.settings.rmAll != null ? !!S.settings.rmAll : /vis1/.test(location.hash);
  const stShow = n => stAll() || stNow() >= n;
  // «Mer»: the rest of a page, folded. The fold says what is in it; opening it is told to the funnel once a page a session (K5)
  const ST_MER = new Set(), cap1 = s => s.charAt(0).toUpperCase() + s.slice(1);
  // (the pages are drawn anew at every change, so an open fold is kept open by its key until it is closed or the session ends)
  const ST_OPEN = new Set();
  function stMer(key, label, html){ if (!html) return ''; return '<details class="ph-mer" data-mer="' + key + '"' + (ST_OPEN.has(key) ? ' open' : '') + '><summary>' + label + '</summary>' + html + '</details>'; }
  document.addEventListener('toggle', e => { const d = e.target, k = d && d.dataset && d.dataset.mer; if (!k || !d.classList.contains('ph-mer')) return; if (d.open) ST_OPEN.add(k); else ST_OPEN.delete(k);
    if (d.open && !ST_MER.has(k)){ ST_MER.add(k); if (typeof cloudEv === 'function') try { cloudEv('mer_open', {k}); } catch (x){} } }, true);   // (the funnel, K5: once a page a session; the phone and the drawer)
  function kvote(){ const all = ['mine', 'pris', 'land', 'open', 'stock', 'mkt'], t = all.includes(sub.kvote) ? sub.kvote : 'mine', H = S.t / 60;
    // the tabs: the season of the shared quota and the stocks from the day the player has a quota of their own, the market from blad B; before
    // that they lie under «Mer» on Mine kvoter (and a tab that is open stays a tab)
    const need = {open:3, stock:3, mkt:2}, tabs = [['mine', 'Mine kvoter', 'My quotas'], ['pris', 'Priser', 'Prices'], ['land', 'Landinger', 'Landings'], ['open', rmTermL('open')[0].replace(/^./, c => c.toUpperCase()).replace(' for småbåter', ''), 'The shared quota'], ['stock', 'Bestand', 'Stock'], ['mkt', 'Marked', 'Market']].filter(x => kvNorsk() || !need[x[0]]);
    const top = subs('kvote', tabs.filter(x => !need[x[0]] || stShow(need[x[0]]) || x[0] === t));
    const later = tabs.filter(x => need[x[0]] && !stShow(need[x[0]]) && x[0] !== t);
    if (t === 'pris' || t === 'land') return top + salg(t);
    if (t === 'mine' && !kvNorsk()) return top + '<div class="ph-c">' + kvLand(H) + '<h4 style="margin:4px 2px 6px">' + L('Papirer', 'Papers') + '</h4>' + papKv() + (rederiOpen() ? '' : papBiz()) + '</div>';
    // Mine kvoter: the quota first (it stood under the papers), then blad B, the next thing to reach; the other papers and, before stage 3,
    // the tabs not shown yet, under «Mer»
    if (t === 'mine'){ const kvRem = !!((S.kv || {}).log || [])[0] && !S.kv.log[0].ok, pap = papPermit() + papZlic() + (kvRem ? '' : papKv()) + (rederiOpen() ? '' : papBiz()),   /* (a remark from the coast guard is never folded) */ go = later.map(x => '<button class="ph-btn alt" data-pa="sub" data-s="' + x[0] + '">' + L(x[1], x[2]) + ' ›</button>').join('');
      const kf = kvFull(H), kt = kvTi(H, !!kf);
      return top + '<div class="ph-c">' + kf + kt[0] + '</div>' + salg('kvote') + '<div class="ph-c">' + kvSor() + kt[1] +   /* (KV1's card when the cod quota is full stands first, never folded) */ '<p class="ph-note"><button type="button" class="ic-more" data-pa="open" data-a="handbok" data-hbid="mer-kvote">' + L('Mer kvote, steg for steg ›', 'More quota, step by step ›') + '</button></p>' + '<h4 style="margin:4px 2px 6px">' + L('Papirer', 'Papers') + '</h4>' + papBladB() + (kvRem ? papKv() : '') + (stShow(3) ? pap : stMer('papirer', L('Mer: de andre papirene', 'More: the other papers'), pap)) + (go ? stMer('faner', L('Mer: sesongen, bestanden og markedet', 'More: the season, the stocks and the market'), '<div class="ph-btncol">' + go + '</div>') : '') + '</div>'; }
    return top + '<div class="ph-c">' + (t === 'open' ? kvOpen(H) : t === 'stock' ? kvStock(H) : kvMkt(H)) + '</div>'; }
  const kvConf = q => q.conf > 0.5 ? '<div class="ph-card"><h4>' + L('Inndratt i år', 'Confiscated this year') + '</h4>' + kv(L('Fisk over kvoten eller bifangstgrensen', 'Fish over the quota or the bycatch limit'), fmt(q.conf, 0) + ' kg') + kv(L('Verdi', 'Value'), kr(Math.round(q.confKr))) + HJQ.hvorfor('inndratt') + '</div>' : '';
  // the quotas on a coast with a system of its own (VK3 del b): what its rulebook counts, a card each (01f-land.js kvote.maalere)
  function kvLand(H){ const M = rmMeters(H).filter(r => isFinite(r.limit)), t1 = kg => fmt(kg / 1000, 2) + ' t';
    return (M.length ? M.map(r => '<div class="ph-card kv-land"><h4>' + spName(r.sp) + ' ' + yearH(H) + '</h4>' + kv(L('Levert', 'Landed'), t1(r.used)) + '<div class="qbar"><i style="width:' + Math.min(100, r.used / Math.max(1, r.limit) * 100).toFixed(1) + '%"></i></div>' +
      (r.aboard ? kv(L('Om bord', 'Aboard'), t1(r.aboard)) : '') + kv(L('Kvoten din', 'Your quota'), t1(r.limit)) + kv(L('Igjen', 'Left'), '<b>' + t1(r.left) + '</b>') + '</div>').join('')
      : '<div class="ph-card kv-land"><h4>' + L('Ingen kvoter', 'No quotas') + '</h4><p class="ph-note">' + L('Du kan levere alt du fisker på denne kysten.', 'You may land all you catch on this coast.') + '</p></div>') + kvConf(quotaState()); }
  // KV1 (steg 148, 25.11.2026): the open group's cod quota is full. Most of the first week's wishes were about this («må vente», «kjøpe
  // mer kvote»): the card says what is open now and when the next things come, with the dates, at the top of Mine kvoter. Nothing here is
  // a promise: a raise on 1 May or 1 June comes only when the group cannot take its quota (qyStep)
  function kvFull(H){
    // the cod aboard counts, as in the warning in the log (05-vessels.js fish): the card is there when the log sends the player here
    if (S.lic) return kvFullLic(H); if (access() !== 'open') return ''; const lim = codLimitNow(H), q = quotaState(), ab = Math.max(0, S.hold.filter(x => x.sp === 'torsk').reduce((a, x) => a + x.kg, 0) - sorCodAboard());
    if (!isFinite(lim) || lim - q.torsk - ab > 25) return '';
    const y = yearH(H), d = doyH(H), Y = qyAt(H), pct = ffPct(H), F = S.fm || {n:0, kr:0, b:false}, landed = lim - q.torsk <= 25, nextFF = pct ? null : ffPlan(y).find(x => x[0] > d && x[1] > 0);
    // (the saithe has a cap in the open group from 2027, steg 298: what is left of it, and then the 20 % of a landing, 03l-room.js landConf)
    const sm = openSeiMax(H), sl = sm - (q.sei || 0), seiFull = sl <= 25, rows = !isFinite(sm) ? [[L('Hyse og sei', 'Haddock and saithe'), L('fritt fiske', 'free fishing')]]
      : [[L('Hyse', 'Haddock'), L('fritt fiske', 'free fishing')], [L('Sei', 'Saithe'), seiFull ? L('bifangst, inntil 20 % av landingen', 'bycatch, up to 20 % of the landing') : L('igjen på kvoten ', 'left on the quota ') + fmt(sl / 1000, 1) + ' t']];
    if (!landed) rows.unshift([L('Torsk om bord', 'Cod aboard'), fmt(ab, 0) + ' kg · ' + L('igjen på kvoten ', 'left on the quota ') + fmt(Math.max(0, lim - q.torsk), 0) + ' kg']);
    if (Y.stop == null && Y.free == null){ const nx = [doyOf(y, 5, 1), doyOf(y, 6, 1)].find(x => x > d); if (nx != null) rows.push([L('Maksimalkvoten kan bli økt', 'The maximum quota may be raised'), dayStr(hOfDoy(y, nx))]); }
    if (pct) rows.push([L('Ferskfiskordningen', 'Fresh-fish scheme'), L('nå: ', 'now: ') + Math.round(pct * 100) + L(' % torsk av det du lander fersk', ' % cod of what you land fresh')]);
    else if (nextFF) rows.push([L('Ferskfiskordningen', 'Fresh-fish scheme'), L('fra ', 'from ') + dayStr(hOfDoy(y, nextFF[0])) + ' · ' + Math.round(nextFF[1] * 100) + ' %']);
    rows.push([L('Ny kvote', 'New quota'), dayStr(hOfDoy(y + 1, 0))]);
    rows.push([L('Blad B', 'Blad B'), F.b ? L('ført', 'entered') : fmt(F.n, 0) + ' / ' + BLADB.days + L(' landingsdager · ', ' landing days · ') + kr(F.kr) + ' / ' + kr(BLADB.kr)]);
    // what happens to cod landed now: within the fresh-fish share of the week's fresh landings it is outside the quota, the rest is confiscated
    const now = pct ? L((landed ? 'Kvoten er brukt opp' : 'Torsken om bord fyller kvoten') + '. Torsk innenfor ferskfiskordningen, ' + Math.round(pct * 100) + ' % av det du lander fersk hver uke, går utenom kvoten; torsk ut over det blir inndratt. ', (landed ? 'The quota is used up' : 'The cod aboard fills the quota') + '. Cod within the fresh-fish scheme, ' + Math.round(pct * 100) + ' % of what you land fresh each week, is outside the quota; cod beyond that is confiscated. ')
      : L('Torsk ut over kvoten blir inndratt ved levering, og det er ikke lov å ha torsk som bifangst ut over kvoten. Fisk hyse' + (seiFull ? '' : ', sei') + ' og andre arter til torsken åpner igjen. ', 'Cod beyond the quota is confiscated at the landing, and cod may not be a bycatch beyond the quota. Fish haddock' + (seiFull ? '' : ', saithe') + ' and other species until the cod opens again. ') +
        (nextFF ? L('Når ferskfiskordningen starter, kan en del av det du lander fersk hver uke, være torsk utenom kvoten. ', 'When the fresh-fish scheme starts, a share of what you land fresh each week may be cod outside the quota. ') : '');
    return '<div class="ph-card papc" id="kvFull"><div class="pap-h" style="background:#a8432f">' + (landed ? L('Torskekvoten er full', 'The cod quota is full') : L('Torsken om bord fyller kvoten', 'The cod aboard fills the quota')) + '</div>' + rows.map(([a, b]) => kv(a, b)).join('') +
      '<p class="ph-note">' + now + L('Vil du fiske mer torsk hele året, trenger du en båt med hjemmel i lukket gruppe: den har sin egen fartøykvote. Det krever blad B.', 'To fish more cod all year you need a boat with a right in the closed group: it has a vessel quota of its own. That needs blad B.') + '</p>' +
      '<p class="ph-note">' + L(REL_RULE.long[0], REL_RULE.long[1]) + '</p>' + HJQ.hvorfor('kvotefull') +   // («Hvorfor?», OV5)
      (typeof LAG2 !== 'undefined' && LAG2.kvBtn ? LAG2.kvBtn() : '') +   // (Fiskarlag 2 FL4b: the lag's agreements on other species, ui/10x-lag.js)
      '<button class="ph-btn alt" data-pa="sub" data-s="mkt">' + L('Se hjemlene i Marked', 'See the rights in Market') + '</button></div>';
  }
  // steg 162 (V2 of docs/planer/vederlag-tilsiktet.md): the rule for the compensation in two sentences and its source (core/05-vessels.js
  // TI_RULE). [at the top, further down]: at the top with the warning when a catch where the boat lies now would be taken on purpose, or
  // under KV1's card when a quota is full or such catch is aboard; else further down, shown from stage 3 and under «Mer» before that
  function kvTi(H, full){
    const p = S.boat.status === 'idle' || S.boat.status === 'fishing' ? S.boat.pos : null, w = p ? tiWarn(tiHere(p, H)) : null, ab = S.hold.some(x => x.ti);
    const card = '<div class="ph-card" id="kvTi"><h4>' + L('Vederlag for fangst over kvoten', 'Compensation for catch over the quota') + '</h4>' + (w ? '<p class="ti-box">' + L(w[0], w[1]) + '</p>' : '') +
      '<p class="ph-note">' + L(TI_RULE[0], TI_RULE[1]) + '</p><p class="ph-note">' + L('Forskrift om inndraging av fangst, ', 'The regulation on confiscation of catch, ') + TI_REF + ' · <a href="' + TI_URL + '" target="_blank" rel="noopener">' + L('kilde', 'source') + '</a></p></div>';
    if (w || full || ab) return [card, ''];
    return ['', stShow(3) ? card : stMer('vederlag', L('Mer: vederlag for fangst over kvoten', 'More: compensation for catch over the quota'), card)];
  }
  // KV2 (steg 171, 30.11.2026): the same card for the closed group's vessel quota (22 of 71 players there had filled it after 3.8 days,
  // and three quarters of what they landed after was still cod, confiscated). What is left of haddock and saithe (the maximum quota, then
  // 30 and 20 % of each landing as bycatch, J-187-2026 §§ 18 and 19; 03l-room.js landConf), the fresh-fish scheme and the new year, and a
  // way to the gear that takes little cod (Fiskeguiden › Redskap). Not for an ocean permit: no bycatch of cod there, and its own page
  function kvFullLic(H){
    const l = S.lic; if (!l || l.hav || (typeof HAVLIC !== 'undefined' && HAVLIC[l.id])) return '';
    // (the 10 % against the next year, steg 298: the card is there when the quota itself is taken, as the strip counts it, and says what may be
    // landed over it. ten: what is left of the 10 %)
    const lim = codQuotaNow(H), over = codOver(l, H), q = quotaState(), ab = Math.max(0, S.hold.filter(x => x.sp === 'torsk').reduce((a, x) => a + x.kg, 0) - sorCodAboard());
    if (!isFinite(lim) || !(lim + over > 0) || lim - q.torsk - ab > 25) return '';
    const ten = clamp(lim + over - q.torsk, 0, over), T = v => fmt(v / 1000, 1);
    const y = yearH(H), d = doyH(H), pct = ffPct(H), landed = lim - q.torsk <= 25, nextFF = pct ? null : ffPlan(y).find(x => x[0] > d && x[1] > 0), LQ = licQ(l, H);
    const left = (sp, share) => { const m = LQ[sp] ? LQ[sp][0] : 0, r = m - (q[sp] || 0); return !isFinite(m) ? L('fritt fiske', 'free fishing') : r > 25 ? L('igjen på kvoten ', 'left on the quota ') + fmt(r / 1000, 1) + ' t' : L('bifangst, inntil ' + share + ' % av landingen', 'bycatch, up to ' + share + ' % of the landing'); };
    const rows = [[L('Hyse', 'Haddock'), left('hyse', 30)], [L('Sei', 'Saithe'), left('sei', 20)]];
    if (!landed) rows.unshift([L('Torsk om bord', 'Cod aboard'), fmt(ab, 0) + ' kg · ' + L('igjen på kvoten ', 'left on the quota ') + fmt(Math.max(0, lim - q.torsk), 0) + ' kg']);
    if (pct) rows.push([L('Ferskfiskordningen', 'Fresh-fish scheme'), L('nå: ', 'now: ') + Math.round(pct * 100) + L(' % torsk av det du lander fersk', ' % cod of what you land fresh')]);
    else if (nextFF) rows.push([L('Ferskfiskordningen', 'Fresh-fish scheme'), L('fra ', 'from ') + dayStr(hOfDoy(y, nextFF[0])) + ' · ' + Math.round(nextFF[1] * 100) + ' %']);
    { const cv = codOverKg(l, H, q); rows.push(cv > 25 ? [L('Fisket over, trekkes neste år', 'Fished over, taken next year'), T(cv) + ' / ' + T(over) + ' t'] : [L('Kan fiske over, trekkes neste år', 'May fish over, taken next year'), T(over) + ' t']); }
    rows.push([L('Ny kvote', 'New quota'), dayStr(hOfDoy(y + 1, 0))]);
    const now = (pct ? L((landed ? 'Fartøykvoten er brukt opp' : 'Torsken om bord fyller fartøykvoten') + '. Torsk innenfor ferskfiskordningen, ' + Math.round(pct * 100) + ' % av det du lander fersk hver uke, går utenom kvoten. ', (landed ? 'The vessel quota is used up' : 'The cod aboard fills the vessel quota') + '. Cod within the fresh-fish scheme, ' + Math.round(pct * 100) + ' % of what you land fresh each week, is outside the quota. ')
      : L((landed ? 'Fartøykvoten er brukt opp. ' : 'Torsken om bord fyller fartøykvoten. '), (landed ? 'The vessel quota is used up. ' : 'The cod aboard fills the vessel quota. '))) +
      (ten > 25 ? L('Du kan lande inntil ' + T(ten) + ' tonn over kvoten, og det trekkes fra kvoten neste år. Torsk ut over det blir inndratt ved levering. ', 'You may land up to ' + T(ten) + ' t over the quota, and it is taken off next year\'s. Cod beyond that is confiscated at the landing. ')
        : L('De 10 prosentene du kan fiske over mot neste års kvote, er også brukt, og mer torsk blir inndratt ved levering. ', 'The 10% you may fish over against next year\'s quota is used too, and more cod is confiscated at the landing. ')) +
      (nextFF ? L('Når ferskfiskordningen starter, kan en del av det du lander fersk hver uke, være torsk utenom kvoten. ', 'When the fresh-fish scheme starts, a share of what you land fresh each week may be cod outside the quota. ') : '') +
      L('Redskapet og dypet avgjør hvor mye torsk som følger med: flytegarn der seien står, hyseline der hysa står og bankline på dypt vann tar minst.', 'The gear and the depth decide how much cod comes along: floating nets where the saithe stand, haddock line where the haddock stand and bank line in deep water take least.');
    return '<div class="ph-card papc" id="kvFull"><div class="pap-h" style="background:#a8432f">' + (landed ? L('Torskekvoten er full', 'The cod quota is full') : L('Torsken om bord fyller kvoten', 'The cod aboard fills the quota')) + '</div>' + rows.map(([a, b]) => kv(a, b)).join('') +
      '<p class="ph-note">' + now + '</p><p class="ph-note">' + L(REL_RULE.long[0], REL_RULE.long[1]) + '</p>' + HJQ.hvorfor('kvotefull') + '<div class="ph-btncol">' + (typeof LAG2 !== 'undefined' && LAG2.kvBtn ? LAG2.kvBtn() : '') + '<button class="ph-btn" data-pa="open" data-a="guide" data-s="red">' + L('Redskap som tar lite torsk', 'Gear that takes little cod') + '</button>' +
      '<button class="ph-btn alt" data-pa="sub" data-s="mkt">' + L('Se Kvotemarkedet', 'See the quota market') + '</button></div></div>';
  }
  // Ø10c: the caps south of 62° N (core/03d-quota.js SORQ): the open group's 3 tonnes of cod in the North Sea and the jig exception's 3 tonnes
  // in the Skagerrak, what is landed on them this year, what is aboard from there and what is left. Shown to the boat that lies south of
  // 62° N or has landed on a cap this year
  function kvSor(){ if (!kvNorsk()) return ''; let p = null; try { p = ruCtx().p; } catch (e){} const q = quotaState(), south = !!p && LL(p).lat < 62;
    if (!south && !(q.nsjo > 0) && !(q.skag4 > 0)) return '';
    const kg = v => fmt(Math.round(v), 0) + ' kg', ab = sorAb, acc = sorAcc(), h = [];
    h.push('<div class="ph-card"><h4>' + L('Torsk sør for 62° N', 'Cod south of 62° N') + '</h4><p class="ph-note"><b>' + L('Nordsjøen, ' + rmTerm('open', true), 'The North Sea, ' + rmTerm('open', true)) + '</b> ' + L('(vest for Lindesnes, fjordene også)', '(west of Lindesnes, the fjords too)') + '</p>');
    if (acc === 'none') h.push('<p class="ph-note">' + L(sorWhy(acc)[0] + '. Torsk kan bare være bifangst, høyst 15 % av fangsten.', sorWhy(acc)[1] + '. Cod may only be a bycatch, at most 15% of the catch.') + '</p>');
    else h.push(kv(cap1(rmTerm('max', true)), kg(SORQ.nsjo.max)) + kv(L('Landet', 'Landed'), kg(q.nsjo || 0)) + (ab('nsjo') > 0.5 ? kv(L('Om bord derfra', 'Aboard from there'), kg(ab('nsjo'))) : '') + kv(L('Igjen', 'Left'), kg(sorLeft('nsjo'))) +
      '<p class="ph-note">' + L('2 tonn har du uansett. Når kvoten er fisket, kan torsk bare være bifangst, høyst 15 % av fangsten derfra, og resten inndras: du får 20 % i vederlag for det som ikke var tilsiktet.', '2 tonnes are guaranteed. When the quota is fished, cod may only be a bycatch, at most 15% of the catch from there, and the rest is confiscated: you get 20% as compensation for what was not intended.') + '</p>');
    if (BOAT.len < 11 && (bladB() || q.skag4 > 0)) h.push('<p class="ph-note"><b>' + L('Skagerrak utenfor grunnlinjen, juksa 1. april–30. juni', 'The Skagerrak outside the baseline, jig 1 April–30 June') + '</b></p>' + kv(L('Tak i år', 'Cap this year'), kg(SORQ.skag4.max)) + kv(L('Landet', 'Landed'), kg(q.skag4 || 0)) + (ab('skag4') > 0.5 ? kv(L('Om bord derfra', 'Aboard from there'), kg(ab('skag4'))) : '') + kv(L('Igjen', 'Left'), kg(Math.max(0, SORQ.skag4.max - (q.skag4 || 0) - ab('skag4')))) +
      '<p class="ph-note">' + L('Ellers er torsk der bare bifangst, høyst 5 %.', 'Otherwise cod there is only a bycatch, at most 5%.') + '</p>');
    h.push('<p class="ph-note">' + L('Innenfor grunnlinjen øst for Lindesnes er det ingen kvote på torsk (i Oslofjorden er torsk forbudt). Kilde: forskrift om regulering av fisket etter torsk i Nordsjøen og Skagerrak i 2026.', 'Inside the baseline east of Lindesnes there is no quota for cod (in the Oslo fjord cod is banned). Source: the regulation of the cod fishery in the North Sea and the Skagerrak in 2026.') + '</p></div>');
    return h.join(''); }
  const MNS = () => S.lang === 'no' ? ['januar','februar','mars','april','mai','juni','juli','august','september','oktober','november','desember'] : ['January','February','March','April','May','June','July','August','September','October','November','December'];
  const doyStr = (y, d) => { const t = new Date(Date.UTC(y, 0, 1 + d)); return t.getUTCDate() + (S.lang === 'no' ? '. ' : ' ') + MNS()[t.getUTCMonth()]; };
  function kvOpen(H){
    const y = yearH(H), d = doyH(H), Y = qyAt(H), O = yearQuota(y).open, pl = wshOpen(y), got = Y.c + Y.me + pl, h = [], add = openMaxAdd(H);
    const st = Y.stop != null && d >= Y.stop ? L('Stoppet ' + doyStr(y, Y.stop) + '. Bare de garanterte kvotene gjelder.', 'Stopped on ' + doyStr(y, Y.stop) + '. Only the guaranteed quotas apply.')
      : Y.stop != null ? L('Stopp varslet til ' + doyStr(y, Y.stop) + '.', 'Stop announced for ' + doyStr(y, Y.stop) + '.')
      : Y.free != null ? L('Fritt fiske siden ' + doyStr(y, Y.free) + '.', 'Free fishing since ' + doyStr(y, Y.free) + '.') : L('Fisket på maksimalkvotene er åpent.', 'Fishing on the maximum quotas is open.');
    h.push('<div class="ph-card"><h4>' + L('Åpen gruppe ', 'Open group ') + y + '</h4>' + kv(L('Gruppekvote, torsk', 'Group quota, cod'), fmt(O.Q, 0) + ' t') + kv(L('Herav til ferskfiskordningen', 'Of which for the fresh-fish scheme'), fmt(O.ff, 0) + ' t') +
      kv(L('Fisket så langt', 'Fished so far'), fmt(got, 0) + ' t · ' + Math.round(got / Math.max(1, O.Q - O.ff) * 100) + ' %') + '<div class="qbar"><i style="width:' + Math.min(100, got / Math.max(1, O.Q - O.ff) * 100).toFixed(1) + '%"></i></div>' +
      kv(L('Båter som fisker', 'Boats fishing'), L('ca. ', 'about ') + fmt(Math.round(Y.n / 50) * 50, 0)) + kv(L('Du har landet', 'You have landed'), fmt(Y.me, 2) + ' t') + (WSH.y === y && WSH.boats ? kv(L('Andre spillere har landet', 'Other players have landed'), fmt(pl, 2) + ' t · ' + WSH.boats + L(' båter', ' boats')) : '') + '<p class="ph-note">' + st + '</p></div>');
    h.push('<div class="ph-card"><h4>' + L('Kvoter per båt, torsk', 'Quotas a boat, cod') + '</h4><table class="ph-tbl"><tr><th>' + L('Lengde', 'Length') + '</th><th class="n">' + L('Maks', 'Max') + '</th><th class="n">' + L('Garantert', 'Guaranteed') + '</th></tr>' +
      [L('under 8 m', 'under 8 m'), '8–9,99 m', L('10 m og over', '10 m and over')].map((n, i) => '<tr><td>' + n + '</td><td class="n">' + (isFinite(add) ? fmt(O.max[i] + add, 1) + ' t' : L('fritt', 'free')) + '</td><td class="n">' + fmt(O.guar[i], 1) + ' t</td></tr>').join('') + '</table>' +
      (Y.log.filter(e => e[1] === 'raise').length ? '<p class="ph-note">' + Y.log.filter(e => e[1] === 'raise').map(e => L('Økt med ' + fmt(e[2], 1) + ' t ' + doyStr(y, e[0]) + '.', 'Raised by ' + fmt(e[2], 1) + ' t on ' + doyStr(y, e[0]) + '.')).join(' ') + '</p>' : '') + '</div>');
    const ff = ffPlan(y, 'open').filter(e => e[0] <= d), pct = ffPct(H, 'open');   // (the open group's own shares, whatever group the player's boat is in: J-209-2026 § 25)
    h.push('<div class="ph-card"><h4>' + L('Ferskfiskordningen ', 'Fresh-fish scheme ') + y + '</h4>' + kv(L('Tillegg nå', 'Allowance now'), pct ? Math.round(pct * 100) + ' %' : L('ikke i gang', 'not running')) +
      ff.map(([d0, p]) => kv(doyStr(y, d0), p ? Math.round(p * 100) + ' %' : L('stoppet', 'stopped'))).join('') + '</div>');
    h.push('<p class="ph-note">' + L('Rundt 2 100 båter deler gruppekvoten i åpen gruppe. Når den er beregnet oppfisket, stopper Fiskeridirektoratet fisket på maksimalkvotene med en ukes varsel i Kystposten. Blir mye stående igjen, økes maksimalkvotene, og om høsten kan det bli fritt fiske. Fangsten din teller med.', 'About 2,100 boats share the open group\'s quota. When it is estimated fished, the Directorate stops fishing on the maximum quotas with a week\'s notice in the Coast Post. If much is left, the maximum quotas are raised, and in the autumn fishing can be made free. Your catch counts.') + '</p>');
    h.push('<p class="ph-note">' + L('I tillegg til kvoten etter lengden kommer kystfiskeordningen (' + fmt(O.kyst, 1) + ' tonn for dem med hjemsted i Finnmark, Nord-Troms og enkelte kommuner i Troms og Nordland) og alderstillegget (' + fmt(O.alder, 1) + ' tonn for fiskere på 30 år eller yngre). Torsk kan ikke være bifangst ut over kvoten.', 'On top of the quota by length come the coastal-fishing scheme (' + fmt(O.kyst, 1) + ' tonnes for those whose home is in Finnmark, northern Troms and some municipalities in Troms and Nordland) and the age addition (' + fmt(O.alder, 1) + ' tonnes for fishers of 30 or younger). Cod may not be a bycatch beyond the quota.') + '</p>');   // (KV1: J-161-2026 §§ 21–23)
    return h.join('');
  }
  function kvStock(H){
    const y = yearH(H), d = doyH(H), h = [], NM = {torsk:L('Skrei (nordøstarktisk torsk)', 'Skrei (Northeast Arctic cod)'), hyse:L('Hyse', 'Haddock'), sei:L('Sei nord for 62° N', 'Saithe north of 62° N'), blakveite:L('Blåkveite (nordøstarktisk)', 'Greenland halibut (Northeast Arctic)')};
    for (const sp of ['torsk', 'hyse', 'sei', 'blakveite']){ const P = STOCK[sp], yrs = []; for (let k = Math.max(2014, y - 12); k <= y; k++) if (k > 2026 || P.tac[k] != null) yrs.push(k);   // the years with a known total quota
      const rows = yrs.map(k => ({y:k, ...stockYear(sp, k), ssb:k <= 2026 && !P.ssb[k] ? null : stockYear(sp, k).ssb}));
      const nx = stockYear(sp, y + 1), advOut = d >= doyOf(y, 6, 26), tacOut = d >= doyOf(y, 10, 17);
      const mx = Math.max(...rows.map(r => Math.max(r.ssb || 0, r.tac)), P.Bpa) * 1.1, W = 300, Hh = 110, bx = i => 20 + i * (W - 30) / rows.length, sy = v => Hh - 14 - v / mx * (Hh - 24);
      let g = '<svg viewBox="0 0 ' + W + ' ' + Hh + '" width="100%" style="display:block">';
      rows.forEach((r, i) => { g += '<rect x="' + (bx(i) + 2) + '" y="' + sy(r.tac) + '" width="' + ((W - 30) / rows.length - 4) + '" height="' + (Hh - 14 - sy(r.tac)) + '" fill="#9aa7b4" opacity="0.6"/>'; if (i % 2 === 0 || i === rows.length - 1) g += '<text x="' + (bx(i) + 2) + '" y="' + (Hh - 2) + '" font-size="8" fill="#789">' + String(r.y).slice(2) + '</text>'; });
      const pts = rows.map((r, i) => r.ssb ? (bx(i) + (W - 30) / rows.length / 2) + ',' + sy(r.ssb) : null).filter(Boolean);
      if (pts.length > 1) g += '<polyline points="' + pts.join(' ') + '" fill="none" stroke="#2f7fd0" stroke-width="2"/>';
      g += '<line x1="20" x2="' + (W - 10) + '" y1="' + sy(P.Bpa) + '" y2="' + sy(P.Bpa) + '" stroke="#c9a227" stroke-dasharray="4 3"/><line x1="20" x2="' + (W - 10) + '" y1="' + sy(P.Blim) + '" y2="' + sy(P.Blim) + '" stroke="#b8402f" stroke-dasharray="4 3"/></svg>';
      const last = rows[rows.length - 1];
      h.push('<div class="ph-card"><h4>' + NM[sp] + '</h4>' + g + '<p class="ph-note">' + L('Blå linje: gytebestand. Grå søyler: totalkvote. Gul strek: B<sub>pa</sub>, rød strek: B<sub>lim</sub>.', 'Blue line: spawning stock. Grey bars: total quota. Yellow: B<sub>pa</sub>, red: B<sub>lim</sub>.') + '</p>' +
        (last.ssb ? kv(L('Gytebestand ', 'Spawning stock ') + y, fmt(last.ssb, 0) + ' t') : '') + kv(L('Totalkvote ', 'Total quota ') + y, fmt(last.tac, 0) + ' t') +
        (advOut ? kv(L('Kvoteråd ', 'Advice ') + (y + 1), fmt(nx.adv, 0) + ' t') : '') + (tacOut ? kv(L('Totalkvote ', 'Total quota ') + (y + 1), fmt(nx.tac, 0) + ' t') : '') + '</div>'); }
    h.push('<p class="ph-note">' + L('Historikken er fra Havinstituttet (kvoteråd, juni 2026). Fra 2027 regner spillet med en enkel bestandsmodell: årsklassene varierer, og fiske over rådet holder bestanden nede. Kvoterådet kommer i juni, totalkvoten i oktober og reguleringen i desember. Kvotene i Norge følger totalkvoten.', 'The history is from the Ocean Institute (advice, June 2026). From 2027 the game uses a simple stock model: year classes vary, and fishing above the advice holds the stock back. The advice comes in June, the total quota in October and the regulation in December. Norway\'s quotas follow the total quota.') + '</p>');
    return h.join('');
  }
  function kvReg(H){
    const y = yearH(H), R = npcReg(), h = [], lic = S.lic, NO = {u7:'under 7 m', h7:'7–7,9 m', h8:'8–8,9 m', h9:'9–9,9 m', h10:'10–10,9 m', h14:'14–14,9 m', h20:'20–20,9 m'};
    h.push('<div class="ph-card"><h4>' + L('Deltakeradganger i lukket gruppe', 'Participation rights in the closed group') + '</h4><table class="ph-tbl"><tr><th>' + L('Hjemmel', 'Quota length') + '</th><th class="n">' + L('Eiere', 'Owners') + '</th><th class="n">' + L('Til salgs', 'For sale') + '</th></tr>' +
      Object.keys(REGN).map(id => { const sl = regSeller(id, H); return '<tr><td>' + NO[id] + '</td><td class="n">' + fmt(R[id] || 0, 0) + '</td><td class="n">' + ((R[id] || 0) > 0 ? sl.name.split(' ')[0] + ', ' + sl.home : '–') + '</td></tr>'; }).join('') + '</table>' +
      '<p class="ph-note">' + L('Antallet hjemler er fast. Du kommer inn ved å kjøpe av en som går ut, så for hver hjemmel du kjøper, er det én eier mindre. Kjøp under Båthandel → Med kvoterett.', 'The number of rights is fixed. You get in by buying from someone who leaves, so for every right you buy there is one owner fewer. Buy under Boat market → With a quota right.') + '</p></div>');
    // the ocean permits (H1 of docs/planer/havsteget.md): one per group with a quota factor, in the same register; one NPC ship of the kind
    // leaves the sea for each a player holds, and the permit comes with the ocean vessel in Båthandel → Havfiske
    { const NM = {torsk:['torsk', 'cod'], hyse:['hyse', 'haddock'], sei:['sei', 'saithe'], sild:['NVG-sild', 'NVG herring'], snokrabbe:['snøkrabbe', 'snow crab'], snabeluer:['snabeluer', 'beaked redfish'], blakveite:['blåkveite', 'Greenland halibut']};
      const q1 = (id, sp) => { const v = havQ({id}, H)[sp], n = Array.isArray(v) ? v[0] : v; return n === Infinity ? L('uten fartøykvote', 'no vessel quota') : fmt(n / 1000, 0) + ' t'; };
      h.push('<div class="ph-card"><h4>' + L('Havtillatelser ', 'Ocean permits ') + y + '</h4><table class="ph-tbl"><tr><th>' + L('Tillatelse', 'Permit') + '</th><th class="n">' + L('Eiere', 'Owners') + '</th><th>' + L('Kvote per faktor 1,00', 'Quota per factor 1.00') + '</th></tr>' +
        Object.keys(HAVLIC).map(id => '<tr><td>' + L(HAVLIC[id].no, HAVLIC[id].en) + '</td><td class="n">' + fmt(R[id] || 0, 0) + '</td><td>' + Object.keys(HAVLIC[id].q26).map(sp => L(NM[sp][0], NM[sp][1]) + ' ' + q1(id, sp)).join(', ') + ((HAVLIC[id].ves1 || []).length ? L('; hvert fartøy ', '; each vessel ') + HAVLIC[id].ves1.map(sp => L(NM[sp][0], NM[sp][1]) + ' ' + fmt(havVesT(sp, H), 0) + ' t').join(', ') : '') + '</td></tr>').join('') + '</table>' +
        '<p class="ph-note">' + L('Antallet tillatelser er som i virkeligheten. Hver havbåt trenger en, og den følger med båten fra en eier som går ut, med kvotefaktorene hans og til kvotenes verdi. Fartøykvoten er kvotefaktorene ganger kvoten per faktor for året. For hver tillatelse en spiller eier, er ett skip av samme slag borte fra havet.', 'The number of permits is as in life. Each ocean vessel needs one, and it comes with the vessel from an owner who leaves, with his quota factors and at the quotas\' value. The vessel quota is the quota factors times the year\'s quota per factor. For each permit a player holds, one ship of the same kind is gone from the sea.') + '</p></div>'); }
    const A = lic && HJ[lic.id];
    if (A && A.grp !== 'u11'){ const own = A.kf, tot = own + (lic.extra || 0), cap = STRUCT.cap[A.grp], same = Object.keys(HJ).filter(id => HJ[id].grp === A.grp && (R[id] || 0) > 0);
      h.push('<div class="ph-card"><h4>' + L('Strukturkvote', 'Structure quota') + '</h4>' + kv(L('Kvotefaktor, egen', 'Quota factor, own'), fmt(own, 4)) + kv(L('Med struktur', 'With structure'), fmt(tot, 4) + ' · ' + L('tak ', 'cap ') + cap + '×') +
        (lic.st || []).map(s => kv(L('Struktur fra ', 'Structured from ') + NO[s.id], fmt(s.kf, 4) + ' · ' + L('til ', 'until ') + s.until)).join('') +
        same.map(id => { const ok = structRoom(lic, id) && !S.boat.sale, pr = structPrice(id, H); return '<button class="ph-btn" data-pa="struct" data-id="' + id + '"' + (ok ? '' : ' disabled') + '>' + L('Kjøp og strukturer hjemmel ', 'Buy and structure a right of ') + NO[id] + ' · ' + kr(pr) + '</button>'; }).join('') +
        '<p class="ph-note">' + L('Du kjøper en hjemmel i samme gruppe. Båten den hørte til, meldes ut av registeret, og du får kvotefaktoren minus 10 %. Strukturkvoten varer i 20 år. Kvotetaket er ' + cap + ' ganger egen kvote.', 'You buy a right in the same group. The boat it belonged to is struck off the register, and you get its quota factor less 10 %. The structure quota lasts 20 years. The cap is ' + cap + ' times your own quota.') + '</p></div>'); }
    const u11 = S.fleet.filter(v => { const l = vget(v, 'lic'); return l && HJ[l.id] && HJ[l.id].grp === 'u11'; });
    if (u11.length >= 2){ const [a, b] = u11, la = vget(a, 'lic'), lb = vget(b, 'lic'), ok = twoOK(la, lb, y) && !mbSale(a) && !mbSale(b);
      h.push('<div class="ph-card"><h4>' + L('Særlig kvoteordning (under 11 m)', 'Special scheme (under 11 m)') + '</h4><button class="ph-btn" data-pa="two" data-a="' + a.id + '" data-b="' + b.id + '"' + (ok ? '' : ' disabled') + '>' + L('Fisk kvoten til «' + vget(b, 'boatName') + '» med «' + vget(a, 'boatName') + '»', 'Fish the quota of «' + vget(b, 'boatName') + '» with «' + vget(a, 'boatName') + '»') + '</button>' +
        '<p class="ph-note">' + L('Begge båtene må ha vært dine siden i fjor. Den ene hjemmelen oppgis, og båten selges. Den andre båten fisker begge kvotene. Ingen av dem kan være i et kvotesamarbeid i år.', 'Both boats must have been yours since last year. One right is given up and that boat is sold. The other boat fishes both quotas. Neither may be in a quota cooperation this year.') + '</p></div>'); }
    // (FL4b part B: with a member of the fiskarlag, ui/10x-lag.js: the state stands here, and the app has the rest)
    const mco = lic && lic.coop && lic.coop.y === y && lic.coop.srv != null ? lic.coop : null, lnt = lic && lic.lent && lic.lent.y === y ? lic.lent : null, lgOn = typeof LAG2 !== 'undefined' && LAG2.inLag();
    if (A && A.grp === 'u11' && (mco || lnt)){ const pn = n => n ? peerName(n) : L('et medlem', 'a member');
      h.push('<div class="ph-card"><h4>' + L('Kvotesamarbeid (§ 31)', 'Quota cooperation (§ 31)') + '</h4>' +
        (mco ? kv(L('Du fisker kvoten til', 'You fish the quota of'), pn(mco.name)) + kv(L('Fisket på den', 'Fished on it'), fmt(mco.used || 0, 0) + ' ' + L('av', 'of') + ' ' + fmt(mco.end ? mco.used || 0 : mco.kg || 0, 0) + ' kg') + kv(L('Eierens andel', 'The owner’s share'), Math.round(COOP.share * 100) + ' %') + (mco.end ? '<p class="ph-note">' + L('Samarbeidet er avsluttet.', 'The cooperation is over.') + '</p>' : '')
          : kv(L('Kvoten din', 'Your quota'), lnt.end ? L('samarbeidet er avsluttet', 'the cooperation is over') : lnt.taken ? L('fiskes av ', 'fished by ') + pn(lnt.name) : L('tilbudt laget', 'offered to the club')) + kv(L('Fisket på den', 'Fished on it'), fmt(lnt.used || 0, 0) + ' ' + L('av', 'of') + ' ' + fmt(lnt.q || 0, 0) + ' kg') +
            (lnt.end ? '' : '<p class="ph-note">' + L('Båten med hjemmelen ligger til kai så lenge det varer.', 'The boat with the right lies in port while it lasts.') + '</p>')) +
        '<button class="ph-btn alt lg-kvb" data-pa="lgCo">' + L('Åpne i Fiskarlag-appen', 'Open in the Fiskarlag app') + '</button><p class="ph-note">' + L('Kilde: ', 'Source: ') + COOP.law + '</p></div>'); }
    else if (A && A.grp === 'u11'){ const o = coopOffer(H), ok = coopOK(lic, y) && S.crew.length + 1 < BOAT.crewMax && atTrade() && !S.boat.sale, c = lic.coop && lic.coop.y === y ? lic.coop : null;
      h.push('<div class="ph-card"><h4>' + L('Kvotesamarbeid (§ 31)', 'Quota cooperation (§ 31)') + '</h4>' + (c ? kv(L('Samarbeid med', 'Cooperating with'), c.name + ' · ' + NO[c.id]) + kv(L('Hans andel', 'His share'), Math.round(COOP.share * 100) + ' %')
        : kv(L('Tilbud', 'Offer'), o.name + ', ' + o.home + ' · ' + NO[o.id]) + '<button class="ph-btn" data-pa="coop"' + (ok ? '' : ' disabled') + '>' + L('Inngå kvotesamarbeid', 'Enter a quota cooperation') + '</button>') +
        '<p class="ph-note">' + L('To båter under 11 m med ulike eiere. Begge eierne må være om bord, så han mønstrer på hos deg. Hans båt ligger til kai resten av året, og han får halvparten av verdien av det som landes på hans kvote. Du må ha hatt hjemmelen siden i fjor.', 'Two boats under 11 m with different owners. Both owners must be aboard, so he signs on with you. His boat lies still for the rest of the year, and he gets half the value of what is landed on his quota. You must have had the right since last year.') + '</p>' + (lgOn && !c ? '<button class="ph-btn alt lg-kvb" data-pa="lgCo">' + L('Kvotesamarbeid med et medlem i laget', 'Quota cooperation with a member of the club') + '</button>' : '') + '</div>'); }
    return h.join('');
  }
