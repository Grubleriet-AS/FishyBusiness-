  // the Regler app (R3 of the rules plan, 05.10.2026): «Her og nå» answers «can I fish here?» for your boat, gear and target where she is,
  // with every species and gear in a grid; «Sjekk» asks the same for any species, gear, length, month and place (the boat, the middle of
  // the chart or a port); «Lær mer» tells the rules plainly. All of it from rulesAt() in core/03e-rules.js
  const RU_SPR = [['torsk', 'Torsk', 'Cod'], ['hyse', 'Hyse', 'Haddock'], ['sei', 'Sei', 'Saithe'], ['lange', 'Lyr, lange, brosme', 'Pollack, ling, tusk'], ['kveite', 'Kveite', 'Halibut'], ['blakveite', 'Blåkveite', 'Greenland halibut'], ['uer', 'Uer', 'Redfish'], ['krabbe', 'Kongekrabbe', 'King crab']];
  const RU_GR = [['juksa', 'Juksa', 'Jig'], ['line', 'Line', 'Line'], ['garn', 'Garn', 'Nets'], ['teiner', 'Teiner', 'Pots']];
  const ruMark = v => v === 'no' ? '✕' : v === 'warn' ? '!' : '✓';
  const ruBadge = v => '<span class="rv rv-' + v + '">' + ruMark(v) + ' ' + (v === 'no' ? L('Nei', 'No') : v === 'warn' ? L('Ja, men', 'Yes, but') : L('Ja', 'Yes')) + '</span>';
  function ruList(r){ const it = r.items.filter(i => i.v !== 'info'); if (!it.length) return '<p class="ph-note">' + L('Ingen særlige regler her for dette. Kvoten og minstemålene gjelder som ellers.', 'No special rules here for this. Your quota and the minimum sizes hold as always.') + '</p>';
    return it.map(i => '<div class="ru-it ru-' + i.v + '"><b>' + ruMark(i.v) + '</b><span>' + L(i.no, i.en) + '<small>' + i.ref + (i.url ? ' · <a href="' + i.url + '" target="_blank" rel="noopener">' + L('kilde', 'source') + '</a>' : '') + '</small></span></div>').join('') +
      (r.items.some(i => i.v === 'info') ? '<p class="ph-note">' + r.items.filter(i => i.v === 'info').map(i => L(i.no, i.en)).join(' ') + ' ' + L('Det gjelder ikke redskapet ditt.', 'It does not concern your gear.') + '</p>' : ''); }
  const ruWhere = p => RB.sted(p).map(([k, v, sm]) => kv(L(...k), L(...v) + (sm ? '<small>' + L(...sm) + '</small>' : ''))).join('');   // (the country's own rows; Norway's in core/03e-rules.js)
  // the grid: every species with every gear, for your boat here today
  function ruGrid(p, len, H, hand){
    return '<table class="ph-tbl ru-grid"><tr><th></th>' + RU_GR.map(g => '<th>' + L(g[1], g[2]) + '</th>').join('') + '</tr>' + RU_SPR.map(([sp, no, en]) => '<tr><td>' + L(no, en) + '</td>' + RU_GR.map(([g]) => {
      if ((sp === 'krabbe') !== (g === 'teiner')) return '<td class="ru-na">–</td>';
      const r = rulesAt({p, H, len, gear:g, sp, hand}); return '<td><button class="ru-c rv-' + r.v + '" data-pa="ruchk" data-k="pick" data-v="' + sp + ':' + g + '">' + ruMark(r.v) + '</button></td>'; }).join('') + '</tr>').join('') + '</table>'; }
  function ruChk(){ const c = Object.assign({sp:'torsk', gear:S.boat.rig || 'juksa', len:BOAT.len, where:'boat', port:null, month:null}, S.ruChk || {});
    if (c.pick){ const [sp, g] = String(c.pick).split(':'); c.sp = sp; c.gear = g; c.pick = null; } return c; }
  function ruHere(){ const q = ruCtx(), r = ruNow(), H = S.t / 60;
    // (steg 162: where a catch now would be taken on purpose over the quota, as the echo sounder's field says it)
    const tw = S.boat.status === 'idle' || S.boat.status === 'fishing' ? tiWarn(tiHere(S.boat.pos, H)) : null;
    return '<div class="ph-card"><h4>' + L('Kan jeg fiske her?', 'Can I fish here?') + ' ' + ruBadge(r.v) + '</h4><p class="ph-note">' + L('For ', 'For ') + S.boatName + ' (' + fmt(BOAT.len, 1) + ' m) ' + L('med ', 'with ') +
      L(...(RU_GR.find(g => g[0] === q.gear) || RU_GR[0]).slice(1)).toLowerCase() + (q.sp === 'kveite' ? L(', etter kveite', ', for halibut') : '') + ', ' + dayStr(H) + '.</p>' + ruList(r) + (tw ? '<div class="ru-it ru-warn"><b>!</b><span>' + L(tw[0], tw[1]) + '<small>' + TI_REF + ' · <a href="' + TI_URL + '" target="_blank" rel="noopener">' + L('kilde', 'source') + '</a></small></span></div>' : '') + '</div>' +
      '<div class="ph-card"><h4>' + L('Alle arter og redskap her i dag', 'Every species and gear here today') + '</h4>' + ruGrid(q.p, q.len, H, q.hand) + '<p class="ph-note">' + L('Trykk på en rute for å se hvorfor.', 'Tap a square to see why.') + '</p></div>' +
      '<div class="ph-card"><h4>' + L('Hvor du er', 'Where you are') + '</h4>' + ruWhere(q.p) + '</div>' +
      '<p class="ph-note">' + L(...ORD.kilde()) + ' ' + L('Kartplotteren viser det samme som et lag: rødt der du ikke kan fiske, gult der det er grenser.', 'The chart plotter shows the same as a layer: red where you may not fish, yellow where there are limits.') + '</p>'; }
  function ruCheck(){ const c = ruChk(), y = yearH(S.t / 60), H = c.month == null ? S.t / 60 : (Date.UTC(y, c.month, 15, 12) - EPOCH) / 36e5;
    const near = PORTS.slice().sort((a, b) => dist(a.p, S.boat.pos) - dist(b.p, S.boat.pos)).slice(0, 6);
    const p = c.where === 'chart' ? {x:view.cx, y:view.cy} : c.where === 'port' && c.port && portById(c.port) ? portById(c.port).p : ruCtx().p;
    const chip = (k, v, label, on) => '<button class="' + (on ? 'on' : '') + '" data-pa="ruchk" data-k="' + k + '" data-v="' + v + '">' + label + '</button>';
    const lens = [[BOAT.len, L('Din båt', 'Your boat') + ' ' + fmt(BOAT.len, 1) + ' m'], [9, L('under 11 m', 'under 11 m')], [13, '11–14,99 m'], [18, '15–20,99 m'], [24, '21–27,99 m'], [30, L('28 m og over', '28 m and over')]];
    const r = rulesAt({p, H, len:c.len, gear:c.gear, sp:c.sp, hand:c.gear === 'juksa' && !(S.equip && S.equip.jukse > 0)});
    return '<div class="ph-card"><h4>' + L('Art', 'Species') + '</h4><div class="ru-chips">' + RU_SPR.map(([k, no, en]) => chip('sp', k, L(no, en), c.sp === k)).join('') + '</div>' +
      '<h4>' + L('Redskap', 'Gear') + '</h4><div class="ru-chips">' + RU_GR.map(([k, no, en]) => chip('gear', k, L(no, en), c.gear === k)).join('') + '</div>' +
      '<h4>' + L('Båtlengde', 'Boat length') + '</h4><div class="ru-chips">' + lens.map(([v, t]) => chip('len', v, t, Math.abs(c.len - v) < 0.01)).join('') + '</div>' +
      '<h4>' + L('Når', 'When') + '</h4><div class="ru-chips">' + chip('month', 'null', L('I dag', 'Today'), c.month == null) + MNS().map((m, i) => chip('month', i, m.slice(0, 3), c.month === i)).join('') + '</div>' +
      '<h4>' + L('Hvor', 'Where') + '</h4><div class="ru-chips">' + chip('where', 'boat', L('Der båten er', 'Where the boat is'), c.where === 'boat') + chip('where', 'chart', L('Midt i kartet', 'The middle of the chart'), c.where === 'chart') +
        near.map(q => chip('port', q.id, q.name, c.where === 'port' && c.port === q.id)).join('') + '</div></div>' +
      '<div class="ph-card"><h4>' + L('Svar', 'Answer') + ' ' + ruBadge(r.v) + '</h4>' + ruList(r) + ruWhere(p) + '</div>' +
      '<p class="ph-note">' + L('«Midt i kartet» er midten av kartplotteren: flytt kartet dit du vil fiske, og kom tilbake hit.', '«The middle of the chart» is the middle of the chart plotter: move the chart to where you want to fish, and come back here.') + '</p>'; }
  // the rules told plainly, each with its source: the country's own cards (RB.laer, Norway's in core/03e-rules.js)
  // (OV2: the list is the handbook's too, PHONE.laer, so its search finds each rule, and a press opens the card here by its id rl-<i>)
  const ruLaerT = () => RB.laer();
  function ruLearn(){ const T = ruLaerT();
    // (steg 152) four are every boat's; the rest (the baseline and the bigger boats' lines, Lofoten, the ocean, the south) under «Mer» until stage 4
    const card = r => { const [hn, he, tn, te, ref, url] = r; return '<div class="ph-card" id="rl-' + T.indexOf(r) + '"><h4>' + L(hn, he) + '</h4><p>' + L(tn, te) + '</p>' + (stShow(3) ? '<p class="ph-note">' + ref + ' · <a href="' + url + '" target="_blank" rel="noopener">' + L('kilde', 'source') + '</a></p>' : '<details class="whylaw"><summary>' + L('Loven bak', 'The law behind') + '</summary><p class="ph-note">' + ref + ' · <a href="' + url + '" target="_blank" rel="noopener">' + L('kilde', 'source') + '</a></p></details>') + '</div>'; };
    if (stShow(4)) return T.map(card).join('');
    const first = T.filter(r => r[6]), rest = T.filter(r => !r[6]);   // (Norway: the fjord lines, the minimum sizes, the closed seasons, the closed fields, live fish and catch over the quota)
    return first.map(card).join('') + (rest.length ? stMer('regler', L(...(RB.laer.mer || ['Mer', 'More'])), rest.map(card).join('')) : ''); }
  function regler(){ const t = ['her', 'sjekk', 'laer'].includes(sub.regler) ? sub.regler : 'her';
    const top = subs('regler', [['her', 'Her og nå', 'Here and now'], ['sjekk', 'Sjekk', 'Check'], ['laer', 'Lær mer', 'Learn']]);
    // the disclaimer under every tab (docs/lansering.md D12): the rules are a game's, simplified, and nobody official stands behind them
    const fine = '<p class="ph-note">' + L('Reglene i spillet er forenklet og kan være utdaterte. Til ekte fiske gjelder ' + ordG('tilsyn', 0) + ' regler (' + ORD.nett + '). Spillet er ikke laget av eller sammen med ' + ORD.tilsyn[0] + ', ' + ORD.salgslag[0] + ' eller ' + ORD.kart[0] + '.',
      'The rules in the game are simplified and may be out of date. For real fishing ' + ordG('tilsyn', 1) + ' rules apply (' + ORD.nett + '). The game is not made by or with ' + ORD.tilsyn[1] + ', ' + (kvNorsk() ? ORD.salgslag[0] : ORD.salgslag[1]) + ' or ' + ORD.kart[1] + '.') + '</p>';
    return top + '<div class="ph-c">' + (t === 'her' ? ruHere() : t === 'sjekk' ? ruCheck() : ruLearn()) + fine + '</div>'; }
