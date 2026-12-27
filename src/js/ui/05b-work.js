// ===== the Mannskap page in the drawer (once «Arbeid»): the samhold on top, «På dekk nå» as chips of who stands where, and one card per
// person aboard with what they do and why, how they work, energy and mood, the last thing said and the regular place (Jonas 23.10.2026).
// The crew share the work themselves (core/13-work.js workAssign); you choose the mate. Tap the name for skills, traits and more lines. =====
const WORK = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en, kv = (a, b) => '<div class="ph-kv"><span>' + a + '</span><span>' + b + '</span></div>';
  let card = null;   // the person whose card is open
  let more = null;   // the person whose «⋯» is open (UI 2, U2-7: one main button per person, the rest behind it)
  // the sheet for an order (Mannskapsstyring S4): {id} a person's set job, or {st} who is at a station and who may be set there. The
  // page's own state, as more, so it stays open while the page is drawn anew every tick; shut with the drawer (shut)
  let sheet = null;
  const SHORT = {ror:['Ror', 'Helm'], fiske:['Fiske', 'Fish'], haling:['Haling', 'Haul'], blogg:['Bløgging', 'Bleed'], sort:['Krabbe', 'Crab'], sloy:['Sløying', 'Gut'], is:['Ising', 'Ice'], kokk:['Kokk', 'Cook'],
    egn:['Egning', 'Bait'], strip:['Rensing', 'Strip'], mend:['Bøting', 'Mend'], stell:['Vedlikehold', 'Upkeep'], last:['Last', 'Cargo'], pause:['Pause', 'Break']};
  const sn = k => snoVessel() && (k === 'sloy' || k === 'is') ? (k === 'sloy' ? L('Deling', 'Split') : L('Koking', 'Cook')) : k === 'is' && holdFreezes() ? L('Frysing', 'Freeze') : L(SHORT[k][0], SHORT[k][1]);   // (the snow crab factory, H3b)
  // what is done at a station now: the hauler pays the gear out while she sets (the same station, core/13-work.js roles 'sett' and 'lang';
  // tilbakemelding #1315, «Haling» and «haling 0/12» while the line was set)
  const snNow = k => k === 'haling' && (S.boat.gop && S.boat.gop.op === 'set' || S.boat.slep && S.boat.slep.st === 'skyt') ? L('Setting', 'Set') : sn(k);
  // the first name, with the surname's initial when two aboard share it
  const first = p => { if (!p.c) return L('Du', 'You'); if (p.c.anon) return p.c.name; const n = p.c.name.split(' '); return S.crew.some(c => c !== p.c && c.name.split(' ')[0] === n[0]) ? n[0] + ' ' + n[n.length - 1][0] + '.' : n[0]; };
  const pid = c => c ? c.id : 'me';
  // the stations the gear being worked (else the rig) goes through, in the order the fish goes
  function flowOf(){ const g = S.boat.gop, r = g && g.kind ? (g.kind === 'teine' ? 'teiner' : g.kind) : (VESSELS[S.boat.type] || {}).tral ? 'tral' : rigOf(); return r === 'juksa' ? ['ror', 'fiske', 'sloy', 'is'] : r === 'teiner' ? ['ror', 'haling', 'sort', 'sloy', 'is'] : ['ror', 'haling', 'blogg', 'sloy', 'is']; }
  // the crew's own jobs on the gear now (core/13-work.js JOB_ST): their stations beside the flow, with how far each has come
  const jobSt = () => [...new Set((S.jobs || []).filter(j => crewJob(j) && JOB_ST[j.kind]).map(j => JOB_ST[j.kind]))];
  // what waits at a station: the queue line on its card
  function queue(k){
    const b = S.boat, cg = catchGut(b), ci = catchIce(), g = b.gop; let gut = 0, ice = 0;
    for (const x of S.hold){ if (liveLot(x) || x.iced) continue; if (cg && !x.gut) gut += x.kg; else if (ci) ice += x.kg; }
    if (k === 'ror') return b.status === 'sailing' || b.slep ? fmt(b.v || 0, 0) + ' kn' : '–';
    if (k === 'fiske') return b.status === 'fishing' && !g && S.fsess ? fmt(S.fsess.kg, 0) + ' kg' : '–';
    if (k === 'haling' || k === 'sort') return g ? g.done + '/' + g.n : b.slep && b.slep.st !== 'slep' ? Math.round(b.slep.f * 100) + ' %' : '–';
    if (k === 'blogg') return g && g.op === 'haul' ? L('når fisken kommer', 'as the fish come') : '–';
    if (Object.values(JOB_ST).includes(k)){ const J = (S.jobs || []).filter(j => crewJob(j) && JOB_ST[j.kind] === k); return J.length ? J.map(j => Math.round(jobDone(j) * 100) + ' %' + (j.until != null ? ' · ' + L('ferdig ', 'done ') + hm(j.until / 60) : '')).join(', ') : '–'; }
    if (k === 'sloy') return cg ? fmt(gut, 0) + ' kg' : L('ingen på', 'nobody on it');
    if (k === 'is') return ci ? fmt(ice, 0) + ' kg' : L('ingen på', 'nobody on it');
    // the next meal by its name and hour (Ø8b M3: frokost 06:30, lunsj 12:30, middag 18:30, nattmat 00:30), and the cook at it
    if (k === 'kokk'){ const M = mealState(), f = L('mat ', 'food ') + fmt(foodScore(), 1) + '/5'; if (b.status === 'port' || M.due == null) return f; const nm = mealName(M.due), w = L(nm[0], nm[1]) + ' ' + hm(M.due / 60);
      return (M.cook ? L('lager ', 'making ') + w : S.t > M.due ? '<b class="r2">' + w + L(', for sent', ', late') + '</b>' : w) + ' · ' + f; }
    return '';
  }
  // ---- «På dekk nå» (Jonas 23.10.2026: brikker): who stands where, nothing to tap, and in one line what waits on deck ----
  function deckNow(A){
    const ks = flowOf().concat(jobSt(), ['kokk']).filter((k, i, a) => a.indexOf(k) === i);
    // (a station one can be set to opens the sheet of who stands there and who may be set there, #354; Mannskapsstyring S4)
    const tapSt = k => POST_ST.includes(k) && crewAboard().some(c => !c.anon);
    const chip = k => { const W = A.filter(p => p.st === k).map(first); if (k === 'kokk' && lagOf() && lagSpec().key.includes('kokk')) W.push(L('Kokken i byssa', 'The cook in the galley'));
      const inner = '<b>' + snNow(k) + '</b>' + (W.join(', ') || '–'); return tapSt(k) ? '<button class="wk-dk wk-dkb' + (W.length ? ' on' : '') + (sheet && sheet.st === k ? ' sel' : '') + '" data-pa="wk-st" data-k="' + k + '">' + inner + '</button>' : '<span class="wk-dk' + (W.length ? ' on' : '') + '">' + inner + '</span>'; };
    const wait = ['haling', 'sloy', 'is', 'kokk'].concat(jobSt()).filter((k, i, a) => a.indexOf(k) === i && (k !== 'haling' || S.boat.gop || S.boat.slep)).map(k => [k, queue(k)])
      .filter(([k, q]) => q && q !== '–' && !/^0 kg/.test(q) && q !== L('ingen på', 'nobody on it')).map(([k, q]) => snNow(k).toLowerCase() + ' ' + q);
    // (the reels with nobody at them while the hands see to the tub: said, so it does not look like a fault; core/13-work.js «tub», #900)
    const reelsWait = A.some(p => p.why === 'tub') ? '<p class="ph-note">' + L('Juksamaskinene står til karet er tatt unna. Karet fylles fortere enn det sløyes.', 'The jigging reels wait until the tub is seen to. It fills faster than it is gutted.') + '</p>' : '';
    return '<div class="ph-card"><h4>' + L('På dekk nå', 'On deck now') + '</h4><div class="wk-dks">' + ks.map(chip).join('') + '</div>' + (wait.length ? '<p class="ph-note">' + L('Venter: ', 'Waiting: ') + wait.join(' · ') + '</p>' : '') + reelsWait + '</div>';
  }
  const bar = (v, m, col) => '<div class="qbar"><i style="width:' + clamp(v / m * 100, 0, 100).toFixed(0) + '%;background:' + col + '"></i></div>';
  // energy and mood as small bars without numbers, coloured by how it stands
  const meter = (lbl, v) => '<span class="wk-m"><span>' + lbl + '</span>' + bar(v, 100, v >= 65 ? '#35b37e' : v >= 40 ? '#f2b705' : '#e5484d') + '</span>';
  const badge = (cl, t) => '<span class="wk-b ' + cl + '">' + t + '</span>';
  // the card a tap on the name opens: what they can do, who they are, and more of what they have said
  function personCard(c){
    const g = c.gear, A = c.attr, sk = [['juksa', 'Juksa', 'Jig', g.juksa], ['line', 'Line', 'Line', g.line], ['garn', 'Garn', 'Nets', g.garn], ['teiner', 'Teiner', 'Pots', g.teiner], ['sloy', 'Sløying', 'Gutting', g.sloy], ['is', 'Ising', 'Icing', g.is], ['sort', 'Krabbesortering', 'Crab sorting', g.sort], ['kokk', 'Matlaging', 'Cooking', A.kokk], ['sjo', 'Sjømannskap', 'Seamanship', A.sjo], ['styrke', 'Styrke', 'Strength', A.styrke]];
    return '<div class="wk-card"><div class="wk-sk">' + sk.filter(x => x[3] != null).map(([k, no, en, v]) => '<span>' + L(no, en) + '</span><span class="wk-v">' + fmt(v || 1, 1) + '</span>' + bar(v || 1, 5, '#2f7fc1')).join('') + '</div>' +
      '<p class="ph-note">' + c.age + L(' år · ', ' years · ') + c.traits.filter((t, i) => c.known[i]).map(t => TRAITS[t][S.lang]).join(', ') + ' · ' + L('lærer ', 'learns ') + (ageLearn(c.age) * moraleLearn(c.morale) * (c.traits.includes('laerevillig') ? 2 : 1) >= 1.5 ? L('fort', 'fast') : ageLearn(c.age) * moraleLearn(c.morale) < 0.6 ? L('sakte', 'slowly') : L('jevnt', 'steadily')) + '</p>' +
      ((c.said || []).length > 1 ? '<div class="wk-said">' + c.said.slice(-6, -1).reverse().map(x => '<p>«' + x[S.lang] + '» <span class="ph-note">' + hm(x.t / 60) + '</span></p>').join('') + '</div>' : '') + '</div>';
  }
  // a rest on order waiting on deck with a bunk free: nobody else aboard is awake (you in yours, asleep or ashore; core/04-crew.js
  // bunkCtx), and that is the reason given, not «no bunk free» (tilbakemelding #1379)
  const watchOnly = () => !bunkMeUp() && bunkCtx().A.filter(x => x.sleepW || x.bunk).length + (meAboard() ? 1 : 0) < VESSELS[S.boat.type].berths;
  // one card per person aboard: what and why in one line, how they work, energy and mood, the last thing said, the regular place
  function row(p){
    const c = p.c, id = pid(c), role = c && crewRole(c), why = p.why === 'ordRestWait' && watchOnly() ? L('tar det med ro på dekk: noen må være våken om bord', 'taking it easy on deck: someone must be awake aboard') : workWhyText(p), ef = c && p.st !== 'pause' ? crewEffort(c) : null;
    const tags = c ? (c.sk ? badge('mate', meAboard() ? L('Skipper uten deg', 'Skipper without you') : L('Skipper', 'Skipper')) : '') + (c.mate ? badge('mate', L('Styrmann', 'Mate')) : '') + (c.cut && S.t < c.cut ? badge('cut', L('Skåret seg', 'Cut a hand')) : '') + (p.idle === 'seasick' ? badge('sick', L('Sjøsyk', 'Seasick')) : '') : badge('mate', L('Skipper', 'Skipper'));
    const e = c ? 100 - c.fatigue : (S.energy == null ? 100 : S.energy), last = c && (c.said || []).length ? c.said[c.said.length - 1] : null;
    let h = '<div class="ph-card wk-p"><div class="wk-top">' + (c ? '<button class="wk-name" data-pa="wk-card" data-id="' + id + '">' + c.name + '</button>' : '<b class="wk-name">' + L('Du', 'You') + '</b>') + '<span class="wk-bs">' + tags + '</span></div>';
    h += '<p class="wk-now">' + workDoing(p) + (why && p.why !== 'skipper' ? ' – ' + why : '') + '</p>';
    if (ef) h += '<p class="wk-eff e' + ef.lvl + '">' + ef.text + '</p>';
    // (#801, Mannskapsstyring S3: the two things that pull the effort down most, each with what helps, core/04-crew.js crewDrag)
    { const D = c ? crewDrag(c) : []; if (D.length) h += '<p class="ph-note wk-drag">' + D.map(d => d.tip).join(' · ') + '</p>'; }   // (also on a break: one resting because tired needs the advice most, the kontroll 09.12.2026)
    h += '<div class="wk-ms">' + meter(L('Energi', 'Energy'), e) + (c ? meter(L('Humør', 'Mood'), c.morale) : '') + '</div>';
    if (last) h += '<p class="wk-last">«' + last[S.lang] + '» <span class="ph-note">' + hm(last.t / 60) + '</span></p>';
    if (role) h += '<p class="ph-note">' + L('Pleier å stå på ', 'Usually at ') + sn(role).toLowerCase() + '</p>';
    h += ordRow(p);
    // the skipper runs the boat and the operations plan when you are not aboard, the mate is at the helm when you sleep (13-work.js)
    // (the skipper's card offers no «Gjør til styrmann»: a tap there took the skipper away and the plan went «Ikke klar ennå», GUI review U10)
    // UI 2, U2-7 (docs/planer/ui-2-staaende.md kap. 5, K11): one main button per person and the rest behind «⋯», not two of the same weight.
    // The main one is the post that counts now and that the boat lacks: aboard the mate (at the helm when you sleep; the skipper only runs
    // her when you are not aboard), ashore the skipper; when the boat has that post already, the other one; when she has both, the one
    // that counts now. The mate's card has only «Gjør til skipper». The menu is the page's own state (more), so it stays open while the
    // page is drawn anew every tick (a <details>, as in Rederi, closed again on each redraw)
    if (c && !c.sk){
      const B = (pa, no, en, cl) => '<button class="ph-btn wk-edit' + cl + '" data-pa="' + pa + '" data-id="' + id + '">' + L(no, en) + '</button>';
      const SK = ['wk-sk', 'Gjør til skipper', 'Make skipper'], MT = ['wk-mate', 'Gjør til styrmann', 'Make mate'];
      let opts = c.mate ? [SK] : meAboard() ? [MT, SK] : [SK, MT];
      if (opts.length > 1 && (opts[0] === MT ? crewMate() : crewSkipper()) && !(opts[1] === MT ? crewMate() : crewSkipper())) opts = [opts[1], opts[0]];
      const [m0, ...rest] = opts, open = more === id && rest.length;
      h += '<div class="wk-btns">' + B(m0[0], m0[1], m0[2], ' alt') + (rest.length ? '<button class="wk-more' + (open ? ' on' : '') + '" data-pa="wk-more" data-id="' + id + '" aria-label="' + L('Mer', 'More') + '" aria-expanded="' + !!open + '">⋯</button>' : '') + '</div>' +
        (open ? '<div class="wk-menu">' + rest.map(o => B(o[0], o[1], o[2], ' alt')).join('') + '</div>' : '');
    }
    if (c && card === id) h += personCard(c);
    return h + '</div>';
  }
  // ---- the orders (Mannskapsstyring S4, docs/planer/mannskapsstyring.md; the core: core/13-work.js POST_ST, postOf, ordRest, core/04-crew.js
  // bunkOrd, core/06-services.js jobHeld). Auto is the default: a card with no order says «Jobb: Auto», and nothing else changes for one
  // who never taps. A set job is the first choice where it has work; the helm, the lines, the haul and the cook come before it (V2) ----
  const restOn = c => !!(c && c.ord && c.ord.k === 'hvil');
  const restLbl = () => bunks(S.boat) ? L('Hvil', 'Rest') : L('Ta det med ro', 'Take it easy');
  // the stations the boat has now, in the order the fish goes, then the crew's jobs queued, then the galley
  const postsNow = () => flowOf().concat(jobSt(), ['kokk']).filter((k, i, a) => a.indexOf(k) === i && POST_ST.includes(k));
  function ordRow(p){
    const c = p.c;
    if (!c){   // your own: «Sløye selv» beside «Jukse selv» (#611), with hands aboard to take the helm
      if (!crewAboard().some(x => !x.anon)) return '';
      const on = S.myPost === 'sloy'; return '<div class="wk-ord"><button class="ph-btn alt wk-myp' + (on ? ' set' : '') + '" data-pa="wk-myp" aria-pressed="' + on + '">' + (on ? L('Sløyer selv · slutt', 'Gutting myself · stop') : L('Sløye selv', 'Gut myself')) + '</button></div>'; }
    if (c.anon) return '';
    const id = pid(c), k = c.post && POST_ST.includes(c.post) ? c.post : null, open = sheet && sheet.id === id;
    return '<div class="wk-ord"><button class="ph-btn wk-job' + (k ? ' set' : '') + (open ? ' sel' : '') + '" data-pa="wk-job" data-id="' + id + '" aria-expanded="' + !!open + '">' + L('Jobb: ', 'Job: ') + (k ? sn(k) : 'Auto') + ' ▾</button>' +
      (restOn(c) ? '<button class="ph-btn alt wk-rest set" data-pa="wk-wake" data-id="' + id + '">' + L('Avslutt hvilen', 'End the rest') + '</button>'
        : c.fatigue < ORD_REST.low ? '<button class="ph-btn alt wk-rest" disabled>' + L('Uthvilt', 'Rested') + '</button>'   // (a rest on order ends under ORD_REST.low: nothing to give; the kontroll 09.12.2026)
        : '<button class="ph-btn alt wk-rest" data-pa="wk-rest" data-id="' + id + '">' + restLbl() + '</button>') + '</div>';
  }
  // the sheet from below: a person's set job (Auto and the stations, with the places and who stands there and who is set there), or a
  // station's people (who stands there, and «Sett hit» or «Ta bort» for each of the crew aboard)
  function sheetHtml(A){
    if (!sheet) return '';
    const crew = crewAboard().filter(c => !c.anon), ctx = workCtx(), at = k => A.filter(p => p.st === k).map(first), setTo = k => crew.filter(c => c.post === k).map(c => first({c}));
    const places = k => JOB_ST[k] || ['egn', 'strip', 'mend', 'stell'].includes(k) ? L('jobb i køen', 'a queued job') : (n => n === Infinity ? L('alle plasser', 'room for all') : n + L(n === 1 ? ' plass' : ' plasser', n === 1 ? ' place' : ' places'))(stPlaces(k, ctx));
    const head = t => '<div class="wk-sh-h"><b>' + t + '</b><button class="wk-sh-x" data-pa="wk-shx" aria-label="' + L('Lukk', 'Close') + '">✕</button></div>';
    if (sheet.id){ const c = crewById(sheet.id); if (!c){ sheet = null; return ''; } const cur = c.post && POST_ST.includes(c.post) ? c.post : null;
      const opt = (k, t, s) => '<button class="wk-opt' + ((k || null) === cur ? ' on' : '') + '" data-pa="wk-post" data-id="' + c.id + '" data-k="' + (k || '') + '"><b>' + t + '</b><span>' + s + '</span></button>';
      // (who you are choosing for, at the top: energy, mood and what pulls the effort down; the sheet covers the card, Gemini 09.12.2026)
      const D = crewDrag(c), me = '<div class="wk-ms">' + meter(L('Energi', 'Energy'), 100 - c.fatigue) + meter(L('Humør', 'Mood'), c.morale) + '</div>' + (D.length ? '<p class="ph-note wk-drag">' + D.map(x => x.tip).join(' · ') + '</p>' : '');
      // (a queued job's station goes by the job's own skill, JOB_SKILL: baiting by the line, mending by the nets; the kontroll 09.12.2026)
      const sk = k => { const j = (S.jobs || []).find(x => JOB_ST[x.kind] === k), v = stSkill(c, k, ctx, j ? JOB_SKILL[j.kind] : undefined); return v > 0 ? ' · ' + L('flinkhet ', 'skill ') + fmt(v, 1) + '/5' : ''; };
      return '<div class="wk-sheet" role="dialog">' + head(L('Jobb for ', 'Job for ') + first({c})) + me +
        '<p class="ph-note">' + L('En fast jobb går foran når den har arbeid. Roret, tauene, trekket og maten går foran den, og uten arbeid der hjelper ' + first({c}) + ' til der det trengs.', 'A set job comes first when it has work. The helm, the lines, the haul and the meal come before it, and with no work there ' + first({c}) + ' helps where needed.') + '</p>' +
        opt(null, 'Auto', L('fordeler arbeidet selv', 'shares the work out by themselves')) +
        postsNow().map(k => { const W = at(k), P = setTo(k); return opt(k, sn(k), places(k) + sk(k) + (W.length ? ' · ' + L('står der: ', 'there now: ') + W.join(', ') : '') + (P.length ? ' · ' + L('satt dit: ', 'set to it: ') + P.join(', ') : '')); }).join('') + '</div>'; }
    const k = sheet.st, W = at(k);
    return '<div class="wk-sheet" role="dialog">' + head(snNow(k) + ' · ' + places(k)) + '<p class="ph-note">' + (W.length ? L('Står der nå: ', 'There now: ') + W.join(', ') : L('Ingen står der nå.', 'Nobody there now.')) + '</p>' +
      crew.map(c => { const on = c.post === k; return '<div class="wk-opt-r"><span><b>' + first({c}) + '</b> ' + (c.post && POST_ST.includes(c.post) ? L('fast: ', 'set: ') + sn(c.post).toLowerCase() : 'Auto') + '</span><button class="ph-btn' + (on ? ' alt' : '') + '" data-pa="wk-post" data-id="' + c.id + '" data-k="' + (on ? '' : k) + '">' + (on ? L('Ta bort', 'Remove') : L('Sett hit', 'Set here')) + '</button></div>'; }).join('') + '</div>';
  }
  // «Alle på auto» on top while anyone has an order (and only then)
  function autoCard(){
    const C = (S.crew || []).filter(c => !c.anon && ((c.post && POST_ST.includes(c.post)) || restOn(c))), me = !!myPost() && meAboard(); if (!C.length && !me) return '';   // (that one is yours, on the boat you are aboard)
    const what = c => [c.post && POST_ST.includes(c.post) ? sn(c.post).toLowerCase() : null, restOn(c) ? L('hvil', 'rest') : null].filter(Boolean).join(', ');
    const names = C.map(c => first({c}) + ' (' + what(c) + ')').concat(me ? [L('du', 'you') + ' (' + (myPost() === 'sloy' ? L('sløying', 'gutting') : sn(myPost()).toLowerCase()) + ')'] : []);
    return '<div class="ph-card wk-autoc"><p>' + L('Ordre: ', 'Orders: ') + names.join(', ') + '. ' + L('De andre fordeler arbeidet selv. «Alle på auto» tar bort faste jobber og hvil.', 'The others share the work out by themselves. «All on auto» takes away set jobs and rest.') + '</p><button class="ph-btn" data-pa="wk-auto">' + L('Alle på auto', 'All on auto') + '</button></div>';
  }
  // the crew's own jobs on the gear, each with «Pause» or «Fortsett» (#883): one on pause waits, and does not hold her at the quay
  function jobsCard(){
    const J = (S.jobs || []).map((j, i) => [j, i]).filter(([j]) => crewJob(j) && JOB_ST[j.kind] && j.kind !== 'last'); if (!J.length) return '';
    return '<div class="ph-card"><h4>' + L('Mannskapets jobber', 'The crew\'s jobs') + '</h4>' + J.map(([j, i]) => '<div class="wk-opt-r"><span><b>' + (S.lang === 'no' ? j.no : j.en || j.no) + '</b> ' + Math.round(jobDone(j) * 100) + ' %' + (j.hold ? ' · ' + L('på pause', 'paused') : '') + '</span><button class="ph-btn wk-holdb' + (j.hold ? '' : ' alt') + '" data-pa="wk-hold" data-i="' + i + '" data-k="' + j.kind + '">' + (j.hold ? L('Fortsett', 'Resume') : L('Pause', 'Pause')) + '</button></div>').join('') +
      (J.some(([j]) => j.hold) ? '<p class="ph-note">' + L('En jobb på pause venter på deg, ikke båten på den: avgangen venter ikke på den.', 'A job on pause waits for you, not the boat for it: the departure does not wait for it.') + '</p>' : '') + '</div>';
  }
  // where the boat and the crew are, the samhold, and a short line for each one who is off
  function head(){
    const b = S.boat, at = b.status === 'port', rb = at && typeof isRorbu === 'function' && isRorbu(b.port), shore = meAboard() && typeof resting === 'function' && resting();
    const signed = crewAboard(null, true).length, restingN = signed - crewAboard().length, bn = S.boatName ? '«' + S.boatName + '»' : L('båten', 'the boat'), lie = rb ? L('rorbua', 'the rorbu') : L('naustet', 'the boathouse');
    const where = at ? (shore || rb ? L('Hviler i ', 'Resting in ') + lie : L('Ved kai', 'At the quay')) : L('Til sjøs', 'At sea');
    const tl = signed > restingN ? teamLine() : null;
    return '<div class="ph-card"><h4>' + L('Mannskapet', 'The crew') + '</h4>' + (tl ? '<p class="wk-team t' + tl.lvl + '">' + tl.text + '</p>' : '') +
      '<p class="ph-note">' + (signed ? L(signed + ' mønstret på ', signed + ' signed on ') + bn + ' · ' : '') +
      (restingN ? L(restingN + ' hviler', restingN + ' resting') + ' · ' : '') + where + (meAboard() ? '' : ' · ' + L('du er ikke om bord', 'you are not aboard')) + '</p>' +
      (S.crew.length || lagOf() ? '' : '<p class="ph-note">' + L('Ingen mannskap ennå. Ansett folk under Bygd, Ansett.', 'No crew yet. Hire hands under Village, Hire.') + '</p>') + '</div>';
  }
  // those not on deck, each with why: before, everyone not in crewAboard() was «Fri i dag (biyrke)», also the watch asleep in the bunks
  // round the clock and those travelling or ashore sick (tilbakemelding #498, kyst21, 29.11.2026: «mannskapet har fri fordi de bare er
  // fiskere som biyrke selv om alle står att har det som hovedyrke»)
  function offWhy(c){ const wd = (gDate(S.t / 60).getUTCDay() + 6) % 7;
    if (c.fly) return c.fly.how ? L('På reise hit, framme ', 'Travelling here, there at ') + hm(c.fly.arr / 60) : L('Flyr fra ' + FLY.from + ', på kaia ', 'Flying from ' + FLY.from + ', at the quay ') + hm(c.fly.arr / 60);
    if (c.off && c.offUntil) return L('I land til ', 'Ashore until ') + dayStr(c.offUntil / 60);
    if (c.off) return L('Fri denne turen', 'Off this trip');
    if (c.sleepW) return L('Sover på frivakt til ', 'Asleep, watch below until ') + hm(plan2Watch(S.t / 60).until);   // (06g-plan2.js: the watch changes at the hour it gives)
    // (in a bunk at sea, Mannskapsstyring S3, core/04-crew.js bunkTick: on order, or by Auto when worn out; up again under BUNK.down)
    if (c.bunk) return (c.bunk === 'ord' ? L('Hviler i køya på ordre', 'Resting in the bunk on your order') : L('Hviler i køya til uthvilt', 'Resting in the bunk until rested')) + ' · ' + L('energi ', 'energy ') + Math.round(100 - c.fatigue) + ' %';
    if (c.bi && c.biDays && !c.biDays[wd]) return L('Fri i dag (biyrke)', 'Off today (part-time)');
    return L('Ikke om bord', 'Not aboard'); }
  function offLines(){
    const on = new Set(crewAboard().map(c => c.id)), off = S.crew.filter(c => !on.has(c.id)); if (!off.length) return '';
    return '<div class="ph-card"><h4>' + (off.every(c => c.sleepW && !c.off) ? L('Frivakt', 'Watch below') : off.every(c => c.bunk && !c.off) ? L('I køya', 'In the bunk') : L('Ikke på dekk', 'Not on deck')) + '</h4>' + off.map(c => '<div class="ph-kv"><span><b>' + c.name.split(' ')[0] + '</b></span><span>' + offWhy(c) + '</span></div>' + (c.bunk === 'ord' ? '<button class="ph-btn alt wk-rest" data-pa="wk-wake" data-id="' + c.id + '">' + L('Avslutt hvilen', 'End the rest') + '</button>' : '')).join('') + '</div>';
  }
  function page(){
    if (more && !crewById(more)) more = null;   // (the person whose «⋯» was open has left)
    if (sheet && sheet.id && !crewAboard().some(c => c.id === sheet.id)) sheet = null;   // (or the one whose sheet was open: ashore, in the bunk)
    if (sheet && sheet.st && !postsNow().includes(sheet.st)) sheet = null;   // (or the station: the job done, the gear changed)
    // (the questions from the crew first, with their answers, as in the Mannskap app: Mannskapsstyring S1; PHONE.askCards in ui/phone/)
    const team = crewAboard(), G = lagOf(), h = ['<div class="ph-c wk">', typeof PHONE !== 'undefined' && PHONE.askCards ? PHONE.askCards() : '', autoCard(), head()];
    let A = null; if (team.length || G){ A = workAssign(); h.push(deckNow(A)); if ((VESSELS[S.boat.type] || {}).tral) h.push(trwCard()); h.push(jobsCard()); if (G) h.push(lagCardHtml());
      if (meAboard() && asleep()) h.push('<div class="ph-card wk-p"><div class="wk-top"><b class="wk-name">' + L('Du', 'You') + '</b><span class="wk-bs">' + badge('mate', L('Skipper', 'Skipper')) + '</span></div><p class="wk-now r2">' + L('Sover', 'Asleep') + '</p></div>');
      for (const p of A) if (!(p.c && p.c.anon)) h.push(row(p));   // (the teams are in their card)
      h.push('<p class="ph-note">' + L('Mannskapet fordeler arbeidet selv, etter hva de kan, hva de er vant med, hvor slitne de er og hva som hoper seg opp. Når båten går, står du til rors. Ellers er du på dekk sammen med de andre. Styrmannen tar roret når du sover eller ikke er om bord. Med «Jobb» setter du en av dem til en fast jobb.', 'The crew share the work themselves, by what they can do, what they are used to, how tired they are and what is piling up. Under way you are at the helm; otherwise you are on deck with the others. The mate takes the helm when you sleep or are not aboard. With «Job» you set one of them to a set job.') + '</p>'); }
    h.push(offLines());
    if (!A) sheet = null;
    return h.join('') + (A ? sheetHtml(A) : '') + '</div>';
  }
  const who = id => id === 'me' ? null : crewById(id);
  const REST_H = 8;   // a rest on order is given with an end: until rested (core/13-work.js ORD_REST), eight hours at most (the kontroll of S2)
  function act(a, d){
    if (a === 'wk-card'){ card = card === d.id ? null : d.id; return true; }
    if (a === 'wk-more'){ more = more === d.id ? null : d.id; sheet = null; return true; }
    if (a === 'wk-mate' || a === 'wk-sk') more = null;
    // the orders (Mannskapsstyring S4)
    if (a === 'wk-job'){ sheet = sheet && sheet.id === d.id ? null : {id:d.id}; more = null; return true; }
    if (a === 'wk-st'){ sheet = sheet && sheet.st === d.k ? null : {st:d.k}; more = null; return true; }
    if (a === 'wk-shx'){ sheet = null; return true; }
    if (a === 'wk-post'){ const c = who(d.id); if (!c) return true; const k = d.k && POST_ST.includes(d.k) ? d.k : null; if (k) c.post = k; else delete c.post; if (sheet && sheet.id) sheet = null;
      toast(k ? L(first({c}) + ' har fast jobb: ' + sn(k).toLowerCase() + '.', first({c}) + ' has a set job: ' + sn(k).toLowerCase() + '.') : L(first({c}) + ' er på Auto.', first({c}) + ' is on Auto.')); return true; }
    if (a === 'wk-rest'){ const c = who(d.id); if (!c) return true; if (c.fatigue < ORD_REST.low){ toast(L(first({c}) + ' er uthvilt.', first({c}) + ' is rested.')); return true; } c.ord = {k:'hvil', til:S.t + REST_H * 60}; if (typeof bunkMinute === 'function') bunkMinute();
      const n = first({c}); toast(c.bunk ? L(n + ' går til køya og hviler til uthvilt, høyst ' + REST_H + ' timer.', n + ' goes to the bunk and rests until rested, ' + REST_H + ' hours at most.')
        : S.boat.status === 'port' ? L(n + ' hviler mens dere ligger i havn.', n + ' rests while you lie in port.')
        : S.boat.gop ? L(n + ' går til køya når redskapet er om bord: trekket går foran.', n + ' goes to the bunk when the gear is aboard: the haul comes first.')
        : !bunks(S.boat) ? L(n + ' tar det med ro, men blir ikke uthvilt før dere er i land: det er ingen køyer om bord.', n + ' takes it easy, but will not be rested before you are ashore: there are no bunks aboard.')
        : watchOnly() ? L(n + ' tar det med ro på dekk: en køye er ledig, men noen må være våken om bord, og ingen andre er det nå.', n + ' takes it easy on deck: a bunk is free, but someone must be awake aboard, and nobody else is now.')
        : L(n + ' tar det med ro på dekk: ingen ledig køye nå.', n + ' takes it easy on deck: no bunk free now.')); return true; }
    if (a === 'wk-wake'){ const c = who(d.id); if (!c) return true; delete c.ord; if (c.bunk === 'ord') delete c.bunk; toast(L(first({c}) + ' er tilbake i arbeidet.', first({c}) + ' is back at work.')); return true; }
    if (a === 'wk-myp'){ OWN_POST = null; S.myPost = S.myPost === 'sloy' ? null : 'sloy'; toast(S.myPost ? L('Du står ved sløyebordet. De andre tar roret når båten går.', 'You stand at the gutting table. The others take the helm under way.') : L('Du fordeler arbeidet med de andre igjen.', 'You share the work with the others again.')); return true; }
    if (a === 'wk-auto'){ for (const c of S.crew || []){ delete c.post; if (restOn(c)){ delete c.ord; if (c.bunk === 'ord') delete c.bunk; } } if (meAboard()) S.myPost = OWN_POST = null; sheet = null; toast(L('Alle er på Auto.', 'Everyone is on Auto.')); return true; }
    if (a === 'wk-hold'){ let j = (S.jobs || [])[+d.i]; if (j && d.k && j.kind !== d.k) j = (S.jobs || []).find(x => x.kind === d.k && crewJob(x));   // (the queue moved between the drawing and the tap: by its kind)
      if (!j || !crewJob(j) || j.kind === 'last') return true; j.hold = !j.hold; if (!j.hold) delete j.hold; return true; }
    if (a === 'wk-mate'){ setMate(d.id); const c = who(d.id); if (c) toast(L(c.name.split(' ')[0] + ' er styrmann.', c.name.split(' ')[0] + ' is the mate.')); return true; }
    if (a === 'wk-sk'){ setSkipper(d.id); const c = who(d.id); if (c) toast(L(c.name.split(' ')[0] + ' er skipper når du ikke er om bord.', c.name.split(' ')[0] + ' is the skipper when you are not aboard.')); return true; }
    return false;
  }
  // the drawer shut: the «⋯» shuts with it (10c-dock.js close)
  const shut = () => { more = null; sheet = null; };
  // for your own eyes on deck (10zb-egneoyne.js): the stations of the gear and the crew's jobs without the helm, what each is called, and
  // whether there is work at one now (the same questions as workAssign asks before it gives an order its place, core/13-work.js)
  const has = k => { const c = workCtx(); return ['fiske', 'haling', 'blogg', 'sloy', 'is', 'sort', 'kokk'].includes(k) && !!c[k] || jobsOpen().some(j => JOB_ST[j.kind] === k); };
  return {page, act, shut, posts:postsNow, has, name:k => SHORT[k] ? snNow(k) : ''};
})();
// a line from the crew shows as a toast when you are aboard
hooks.onAnchorAlarm = (kind, n) => { const L = (no, en) => S.lang === 'no' ? no : en; if (typeof SND !== 'undefined' && SND.anchorAlarm) SND.anchorAlarm(); if (typeof G3 !== 'undefined' && G3.anchorAlarm) G3.anchorAlarm(kind);
  if (typeof toast === 'function') toast(kind === 'gale' ? L('ANKERALARM: ankeret slepper i kuling.', 'ANCHOR ALARM: the anchor is dragging in a gale.') : L('ANKERALARM: ankeret slepper (' + n + ').', 'ANCHOR ALARM: the anchor is dragging (' + n + ').')); };
// the bilge (core/16c-hull.js hullMinute): the pump running, the water rising (the alarm every third game minute), the engine room full
hooks.onBilge = (kind, b, left) => { const L = (no, en) => S.lang === 'no' ? no : en, nm = S.fleet && S.fleet.length > 1 ? '«' + S.boatName + '» ' : '';
  if (kind !== 'pump' && typeof SND !== 'undefined' && SND.anchorAlarm) SND.anchorAlarm();
  if (typeof toast === 'function') toast(kind === 'pump' ? L(nm + 'Lensepumpa går. Den holder unna lekkasjen.', nm + 'The bilge pump is running. It keeps up with the leak.') : kind === 'flood' ? L(nm + 'Motorrommet er fullt av vann. Redningsskøyta er ringt etter.', nm + 'The engine room is full of water. The rescue boat is called.') : L('VANN I BÅTEN: ' + nm + 'lensepumpa klarer ikke å holde unna, motorrommet er fullt om ' + left + ' min.', 'WATER IN THE BOAT: ' + nm + 'the bilge pump cannot keep up, the engine room is full in ' + left + ' min.')); };
hooks.onPlantSay = (pid, idx, nm, no, en) => { if (typeof awayQuiet === 'function' && awayQuiet()) return; if (typeof G3 !== 'undefined' && G3.isActive() && G3.sayWorker(pid, idx, nm, no, en)) return; if (typeof toast === 'function') toast(nm + ': «' + (S.lang === 'no' ? no : en) + '»'); };
// a slip or a cut seen on deck in 3D (view3d.js G3.crewFx)
hooks.onCrewFx = (c, kind, o) => typeof G3 !== 'undefined' && G3.isActive() && G3.crewFx ? G3.crewFx(c, kind, o) : false;
hooks.onSay = (c, no, en) => { if (typeof awayQuiet === 'function' && awayQuiet()) return; if (typeof G3 !== 'undefined' && G3.isActive() && G3.say(c, no, en)) return; if (typeof toast === 'function') toast(c.name.split(' ')[0] + ': «' + (S.lang === 'no' ? no : en) + '»'); };
// your energy on screen: the edges darken under 15 %, and asleep the screen is black with a countdown in real time
// an ocean vessel's teams (core/04-crew.js, H2b): the crew aboard, its skill, the watch on now and the crew ashore (the Mannskap page and
// the Mannskap app)
function lagCardHtml(){
    const L = (no, en) => S.lang === 'no' ? no : en, kv = (a, b) => '<div class="ph-kv"><span>' + a + '</span><span>' + b + '</span></div>';
    const G = lagOf(), V = lagSpec(), sh = G.sh[G.on], w = lagWatch(S.t / 60), off = G.sh.filter(x => x !== sh);
    const wk = V.rotD ? Math.round(V.rotD / 7) : 0, onD = G.since != null ? (S.t - G.since) / 1440 : 0, pRef = (OPPG[lottFishery()] || {}).ref || '§ 6';
    return '<div class="ph-card"><h4>' + L('Lagene', 'The teams') + '</h4>' + kv(L('Om bord', 'Aboard'), L('skift ', 'crew ') + lagShName(G.on) + ' · ' + lagN() + L(' mann', ' men') + (meAboard() ? L(' og deg', ' and you') : '')) +
      kv(L('Lag', 'Teams'), L('nøkkelfolk ', 'key people ') + V.key.length + ' · ' + V.teams.map(t => (t.role === 'dekk' ? L('dekk ', 'deck ') : L('fabrikk ', 'factory ')) + t.n).join(' · ')) +
      '<p class="ph-note">' + L('Nøkkelfolk: ', 'Key people: ') + V.key.join(', ') + '.</p>' +
      kv(L('Ferdighet', 'Skill'), fmt(sh.skill, 1) + ' / 5' + (sh.trips ? ' · ' + sh.trips + L(sh.trips === 1 ? ' tur' : ' turer', sh.trips === 1 ? ' trip' : ' trips') : '')) +
      kv(L('Vakt nå', 'Watch now'), w ? L('2. vakt (06–12 og 18–24)', '2nd watch (06–12 and 18–24)') : L('1. vakt (00–06 og 12–18)', '1st watch (00–06 and 12–18)')) +
      off.map(x => kv(L('I land', 'Ashore'), L('skift ', 'crew ') + lagShName(x.i) + ' · ' + fmt(x.skill, 1) + ' / 5')).join('') +
      // (H3b: a vessel whose crews go so many weeks on, VESSELS crew rotD, and the share's paragraph by the fishery: § 6 autoline, § 20 snow crab)
      '<p class="ph-note">' + L('Dekkslaget og fabrikklaget går seks og seks, halvparten av hvert lag på hver vakt. Skipperen og styrmannen har broa hver sin vakt, maskinistene maskinen og kokken byssa. ' + (wk ? 'Skiftene går ' + wk + ' uker på og ' + wk + ' av og bytter ved første levering etter det (skift ' + lagShName(G.on) + ' har vært om bord i ' + fmt(onD, 0) + ' døgn)' : 'Skiftene bytter ved hver levering') + ', og lotten går til skiftet om bord etter ' + pRef + '.',
        'The deck and factory teams go six on, six off, half of each team on each watch. The skipper and the mate have the bridge a watch each, the engineers the engine room and the cook the galley. ' + (wk ? 'The crews go ' + wk + ' weeks on and ' + wk + ' off and change at the first landing after (crew ' + lagShName(G.on) + ' has been aboard for ' + fmt(onD, 0) + ' days)' : 'The crews change at each landing') + ', and the share goes to the crew aboard by ' + pRef + '.') + '</p></div>';
  }
function energyUi(){
  const L = (no, en) => S.lang === 'no' ? no : en, e = S.energy == null ? 100 : S.energy, sl = $('sleep'), vg = $('vign'), zz = asleep();
  vg.style.opacity = zz ? 0 : e < ENERGY.dim ? ((ENERGY.dim - e) / ENERGY.dim * 0.9).toFixed(2) : 0;
  if (zz){
    if (sl.hidden){ sl.hidden = false; requestAnimationFrame(() => sl.classList.add('on')); }
    const al = S.sleep.alarmAt != null, ring = alarmOn();
    $('slHead').textContent = ring ? L('BROVAKTSALARM', 'BRIDGE WATCH ALARM') : al ? L('Du døser av …', 'You are dozing off …') : L('Du sover', 'You are asleep');
    $('slTime').textContent = ring ? L('Trykk ACK for å kvittere', 'Press ACK to acknowledge') : al ? L('Brovaktsalarmen går kl. ', 'The bridge watch alarm goes off at ') + whenTxt(S.sleep.alarmAt) : L('Du våkner kl. ', 'You wake at ') + whenTxt(S.sleep.until);
    $('slAck').hidden = !ring; sl.classList.toggle('alarm', ring);
    const canW = S.t - S.sleep.t0 >= WAKE_MIN; $('slSkip').disabled = !canW; $('slSkip').hidden = al;
    $('slSkip').textContent = canW ? L('Våkn opp (energi ' + Math.round(sleepGain()) + ' %)', 'Wake up (energy ' + Math.round(sleepGain()) + ' %)') : L('Du kan vekke deg kl. ', 'You can wake at ') + whenTxt(S.sleep.t0 + WAKE_MIN);
    const p2In = S.cur === S.me && typeof plan2TakesIn === 'function' && plan2TakesIn();   // (06h-plan2-engine.js plan2MeIn)
    $('slNote').textContent = S.sleep.alone ? (p2In ? L('Driftsplanen tar båten inn på autopiloten.', 'The plan takes the boat in on the autopilot.') : L('Båten ligger og driver med vinden.', 'The boat is drifting with the wind.')) : !crewAboard().length && typeof lagOf === 'function' && lagOf() ? L('Vakta på broa har roret, og lagene arbeider videre.', 'The watch on the bridge has the helm, and the teams work on.') : L('Mannskapet har roret og fortsetter turen.', 'The crew has the helm and carries on with the trip.');
  } else if (!sl.hidden){ sl.classList.remove('on', 'alarm'); sl.hidden = true; }
}
// «ACK»: the alarm is acknowledged and you are awake (15-energy.js alarmAck)
$('slAck').onclick = () => { if (alarmAck()){ save(); panelDirty = true; if (typeof refreshAll === 'function') refreshAll(); } energyUi(); };
// «Våkn opp»: the sleep is broken off with the rest it has given (15-energy.js wakeEarly)
$('slSkip').onclick = () => { if (wakeEarly(false)){ save(); panelDirty = true; if (typeof refreshAll === 'function') refreshAll(); } energyUi(); };
hooks.onLieTo = (W, hs, limW) => { if (typeof toast !== 'function') return; const L = (no, en) => S.lang === 'no' ? no : en;
  toast(L('Uvær: ' + (BOAT.cls === 'hav' ? 'skipet' : 'båten') + ' ligger bi med baugen mot sjøen til det løyer.', 'Storm: the ' + (BOAT.cls === 'hav' ? 'ship' : 'boat') + ' lies to, head to the sea, until it eases.')); };
hooks.onTurnBack = (plan, sea, W, hs, limW, limHs) => { if (typeof toast !== 'function') return; const L = (no, en) => S.lang === 'no' ? no : en, f = x => x.toFixed(1).replace('.', S.lang === 'no' ? ',' : '.');
  toast(!plan ? L('Sjøen er ' + f(hs) + ' m, nær det båten tåler. Hun går i ly til nærmeste kai.', 'The sea is ' + f(hs) + ' m, near what the boat can take. She runs for shelter to the nearest quay.')
    : sea ? L('Sjøen er ' + f(hs) + ' m, over grensen ' + f(limHs) + ' m i driftsplanen. Båten snur mot nærmeste kai.', 'The sea is ' + f(hs) + ' m, over the ' + f(limHs) + ' m limit of the plan. The boat turns to the nearest quay.')
    : L('Vinden er ' + f(W) + ' m/s, over grensen ' + f(limW) + ' m/s i driftsplanen. Båten snur mot nærmeste kai.', 'The wind is ' + f(W) + ' m/s, over the ' + f(limW) + ' m/s limit of the plan. The boat turns to the nearest quay.')
); };
hooks.onEnergy = k => { if (typeof toast !== 'function') return; const L = (no, en) => S.lang === 'no' ? no : en;
  // the bunk on a boat with berths, the nearest rorbu on one without (15-energy.js restTip; Ø8b M1, before «Gå til kai» on both)
  if (k === 'warn'){ const r = restTip(myBoat()); toast(L('Du er sliten (25 %). Arbeidet ditt går tregere. ', 'You are tired (25 %). Your work goes slower. ') + L(r[0], r[1])); }
  if (k === 'nobunk'){ const r = restTip(myBoat()); toast(L(r[0], r[1])); }
  if (k === 'ack') toast(L('Du er våken, men trøtt og døsig. Du kan døse av igjen til du har hvilt deg ut.', 'You are awake, but tired and drowsy. You may doze off again until you have had a proper rest.'));
  if (k === 'wake') toast(L('Du våknet. Energi ' + Math.round(S.energy) + ' %.', 'You woke up. Energy ' + Math.round(S.energy) + ' %.')); };
