// ===== The handbook's pages in the game (OV1–OV2, 14.12.2026, docs/planer/handbok-oppslagsverk.md) =====
// The pages are files of their own (src/handbok/<id>.json, LES.md there), laid out by the build as handbok.json beside the page and
// fetched here the first time the handbook is opened: the page itself carries none of it, so the start is no heavier. A number in a
// page's text is a mark, filled in from the game's own data when the page is shown (core/18-fakta.js hbTekst, hbTabell).
// OV2: the search over everything the game explains (the pages, the fish guide, Regler › Lær mer, the item cards and the tips), each
// page shown by its type, and the page a place in the game belongs to (forFlate, for the «?» Magnus builds in steg 244). The app
// around it is HBUI in ui/07c-handbook.js.
const OPPSLAG = (() => {
  let sider = null, laster = null, feilet = false;
  const esc = v => String(v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const li = () => S.lang === 'en' ? 1 : 0, L = (no, en) => S.lang === 'en' ? en : no;
  // the subjects, in the order of the front page
  const EMNE = {kvote:['Kvoter og hjemmel', 'Quotas and quota rights'], redskap:['Redskap', 'Gear'], baater:['Båter', 'Boats'], drift:['Driftsplanen', 'The operations plan'], fisk:['Fisken', 'The fish'],
    mannskap:['Mannskap', 'Crew'], steder:['Steder', 'Places'], okonomi:['Økonomi', 'Money'], sikkerhet:['Sikkerhet og vær', 'Safety and weather'], spillet:['Spillet', 'The game']};
  // «Vanlige spørsmål» on the front page: the pages of type sporsmaal and veivalg, these first in this order (until OV7 gives the
  // numbers of what is read and searched for), the rest after them by title
  // (OV2b, 14.12.2026: in the order a new player meets them on the first trips: the landing, the ice, the hold, the quota)
  // (OV5, 14.12.2026: Autonav's no and the plan's no beside the quota's, the refusals a player meets first)
  // (OV3, 14.12.2026: then the quota, the gear and the boats, in the order a player meets them: the quota full and what is confiscated, the
  // gear, blad B, then changing boat and selling)
  // (OV6, 15.12.2026: finding the fish and the day's energy come early, with the first trips; the plan's questions after its no, in the
  // order a plan meets them (the weather holds her, the soak, the ring, the long route, round the clock); the species, the crew's food
  // and moving them when there are more boats)
  const VANLIGE = ['levere-fisken', 'is-og-kvalitet', 'lasterommet-fullt', 'torskekvoten', 'spilltid', 'hvor-er-fisken', 'ekkoloddet', 'energi-og-hvile',
    'kvota-er-full', 'inndratt', 'autonav-nei', 'driftsplanen-stopper', 'planen-og-vaeret', 'staatid-paa-planen', 'flytte-ringen', 'lang-rute', 'dogndrift',
    'kaste-torsk', 'juksa-garn-eller-line', 'flere-redskap-samtidig', 'garnet-tomt', 'slitasje', 'kveitepilk', 'torsken', 'blaakveite', 'sesonger', 'snokrabbe', 'maten-om-bord', 'blad-b',
    'neste-baat', 'innbytte', 'kvoten-ved-baatbytte', 'selge-eller-bytte-inn', 'flere-baater', 'flytte-mannskap', 'selge-kvoten', 'kystbaaten', 'autoline'];
  // the pages, fetched once (the build's version in the address, so a new build never reads an old copy); a fetch that fails can
  // be tried again, and each failure is told to the error list
  function hent(){
    if (sider) return Promise.resolve(sider); if (laster) return laster;
    feilet = false;
    const v = (document.querySelector('meta[name=dsb-version]') || {}).content || 'dev';
    laster = fetch('handbok.json?v=' + encodeURIComponent(v)).then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(j => { if (!j || !Array.isArray(j.sider)) throw new Error('not the pages'); sider = j.sider; laster = null; dokC = {}; return sider; })
      // (klynge:4e30536c, 21.12.2026: a fetch the network dropped, Safari's «Load failed», was told as «handbok: Load failed», which
      // the noise filter did not know with the prefix, though Chrome's «Failed to fetch» for the same was dropped: the network's own
      // failure is not told; the player's tap tries again, ui/07e-hjelpknapp.js medSider)
      .catch(e => { feilet = true; laster = null; const m = e && e.message || e; try { if (typeof cloudErr === 'function' && !(typeof errNoise === 'function' && errNoise(m))) cloudErr('handbok: ' + m, 'oppslag', '', 'slow'); } catch (e2){} return null; });
    return laster;
  }
  const side = id => (sider || []).find(s => s.id === id) || null;
  const tittel = s => hbTekst(s.tittel[li()], S.lang);
  const emneNavn = k => (EMNE[k] || ['', ''])[li()];
  // the page a place in the game belongs to (the field «flater», a phone app's id or a drawer page's), or null: none has it, or the
  // pages are not fetched yet (hent() first; the build lets one place have one page at most, tools/handbok/sider.mjs)
  const forFlate = f => (sider || []).find(s => (s.flater || []).includes(String(f))) || null;

  // ---- the search (OV2). The words of the search, without the small ones, each matched against the words of a page: the title counts
  // most, then the page's other words (ord), then the text. A word matches its inflections and compounds by the beginning of the word
  // (kvota, kvoten, kvoter; line, lina; båt, båtene) or by its end (spilltimer, timer), so the player's own words find the page.
  // (by language: an English small word can be a Norwegian word that matters, «is» the ice; the kontroll 14.12.2026)
  const SMAA = [new Set(('og i på en et ei er jeg det den de som til av for med å at om hva hvor hvordan hvorfor hvilken hvilke når kan skal må bør vil eller ikke så man meg mitt min mine ' +
    'du deg din har hadde få får seg sin sitt sine noe noen nå da der her bare enn mer mest litt mye mange være blir ble etter før fra inn ut opp ned ja nei uten også hver alle').split(' ')),
    new Set('the a an of to in on at is are do does i my me you your it its how what why when where which can should must will be or not and with for from as by get have has any some there here no yes'.split(' '))];
  // the words of a text in a language (0 no, 1 en; the language of the game by default): lower case, the build's marks and the
  // punctuation out, the small words and the single letters gone
  function ordAv(t, l){
    const S0 = SMAA[l == null ? li() : l];
    return String(t || '').toLowerCase().replace(/\[\[|\]\]|\*\*/g, ' ').split(/[^\p{L}\p{N}]+/u).filter(w => w && !S0.has(w) && (w.length > 1 || /\d/.test(w)));
  }
  // how well a word of the search matches a word of a page: 1 the same, 0.8 another form of it, 0.6 one begins the other, 0.5 one
  // ends the other (a compound), 0 not at all
  function likt(q, w){
    if (q === w) return 1;
    const n = Math.min(q.length, w.length); if (n < 3) return 0;
    let p = 0; while (p < n && q[p] === w[p]) p++;
    if (p >= 3 && q.length - p <= 3 && w.length - p <= 3) return 0.8;
    if (p === n && n >= 4) return 0.6;
    if (n >= 4 && (q.length > w.length ? q.endsWith(w) : w.endsWith(q))) return 0.5;
    return 0;
  }
  const VEKT = [3, 2.5, 1];   // the title, the other words, the text
  // a thing to search: {k, id, felt:[title, other words, text]} as text; the words are read once and kept on it
  function dok(k, id, felt, x){ const d = Object.assign({k, id, felt}, x || {}); d.ord = felt.map(f => ordAv(f)); d.fler = (x && x.fler) || []; return d; }
  // the score of one thing for the words of a search (and the search as it was written, for the other words of several words:
  // «stå ute», «neste båt»)
  function poeng(d, qo, qs){
    let n = 0, treff = 0;
    for (const q of qo){ let best = 0;
      for (let f = 0; f < 3; f++){ const W = d.ord[f]; let b = 0; for (const w of W){ const v = likt(q, w); if (v > b){ b = v; if (b === 1) break; } } if (b * VEKT[f] > best) best = b * VEKT[f]; }
      n += best; if (best >= 0.8) treff++; }
    for (const fr of d.fler) if (qs.includes(' ' + fr + ' ')) n += 3;
    return {n:qo.length > 1 && treff === qo.length ? n * 1.25 : n, dekk:treff / qo.length};
  }
  // the things that match a search, best first: [{d, n}]
  function rang(docs, q){
    const qo = [...new Set(ordAv(q))], qs = ' ' + String(q || '').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ') + ' ';
    if (!qo.length) return [];
    // (a hit is at least one whole word in the text, and at least a quarter of the best: a page that shares one word with a long question
    // does not stand among the answers)
    const r = docs.map(d => Object.assign({d}, poeng(d, qo, qs))).filter(r => r.n >= 1).sort((a, b) => b.n - a.n || (a.d.t || '').localeCompare(b.d.t || ''));
    return r.filter(x => x.n >= 0.25 * r[0].n);
  }
  // every text of a page in one language, with its numbers filled in
  function tekstAv(s, l){
    const t = [];
    for (const b of s.blokker){ if (Array.isArray(b)) t.push(b[l]); else if (b.h) t.push(b.h[l]); else if (b.li) for (const p of b.li) t.push(p[l]); }
    return hbTekst(t.join(' '), l ? 'en' : 'no');
  }
  // the things to search, by language, made once (the pages when they come; the rest once a minute of real time, as the tips'
  // texts can follow the game)
  let dokC = {};
  function sideDok(l){
    const c = dokC['s' + l]; if (c) return c;
    return dokC['s' + l] = (sider || []).map(s => dok('side', s.id, [hbTekst(s.tittel[l], l ? 'en' : 'no'), s.ord[l].join(' '), tekstAv(s, l)],
      {t:hbTekst(s.tittel[l], l ? 'en' : 'no'), fler:s.ord[l].filter(o => / /.test(o)).map(o => o.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim())}));
  }
  function andreDok(l){
    const c = dokC['a' + l]; if (c && Date.now() - c.t < 60000) return c.v;
    const v = [], T = p => p[l];
    // the fish guide: every species and every gear (ui/06f-fishguide.js GUIDE.sok)
    if (typeof GUIDE !== 'undefined' && GUIDE.sok) for (const x of GUIDE.sok()) v.push(dok(x.k, x.id, [T(x.t), (x.ord || [[], []])[l].join(' '), T(x.tekst)], {t:T(x.t)}));
    // Regler › Lær mer (ui/phone/03-regler.js, PHONE.laer)
    if (typeof PHONE !== 'undefined' && PHONE.laer) PHONE.laer().forEach((r, i) => v.push(dok('laer', 'rl-' + i, [l ? r[1] : r[0], '', l ? r[3] : r[2]], {t:l ? r[1] : r[0]})));
    // the item cards the Net's shop has (ui/phone/13b-nettet.js): the gear, the equipment that fits this boat, the clothes
    if (typeof itemCard === 'function' && typeof EQUIP !== 'undefined'){
      const vare = (k, navn, tab, ekstra) => { let fx = ''; try { const f = ICFX[k] && ICFX[k](); fx = f ? f[l] : ''; } catch (e){} v.push(dok('vare', k, [navn, '', fx + ' ' + (ekstra || '')], {t:navn, tab})); };
      for (const [k, no, en] of [['jig', 'Håndjuksa', 'Hand jig'], ['kgear', 'Kveiteutstyr', 'Halibut gear'], ['net', 'Garn', 'Nets'], ['line', 'Line', 'Line'], ['pot', 'Krabbeteiner', 'Crab pots'],
        ['kit', 'Blåsesett: staur, blåse og dregg', 'Buoy set: pole, buoy and anchor'], ['hooks', 'Kroker og juksasett', 'Hooks and jig sets']]) vare(k, l ? en : no, 'gear');
      for (const k of Object.keys(EQUIP)){ const E = EQUIP[k]; if (E.tiers || k === 'antigro' || k === 'motor90' || !E.name || (typeof equipFits === 'function' && S.boat && !equipFits(k, S.boat.type))) continue;
        vare(k, E.name[l ? 'en' : 'no'], 'eq', E.desc ? E.desc[l ? 'en' : 'no'] : ''); }
      if (typeof CLOTHES !== 'undefined') for (const k of ['olje', 'varme']) if (CLOTHES[k]) vare(k, CLOTHES[k][l ? 'en' : 'no'], 'eq', CLOTHES[k].d ? CLOTHES[k].d[l ? 'en' : 'no'] : '');
    }
    dokC['a' + l] = {t:Date.now(), v};
    return v;
  }
  function tipsDok(l){
    if (typeof HB === 'undefined') return [];
    const c = dokC['t' + l]; if (c && Date.now() - c.t < 60000) return c.v;
    const v = HB.map(t => { let x = ''; try { x = l ? t.en : t.no; } catch (e){} return dok('tips', t.id, [t.t[l], '', x], {t:t.t[l]}); });
    dokC['t' + l] = {t:Date.now(), v};
    return v;
  }
  // a search over all of it: {sider, andre, tips} (each [{d, n, dekk}], best first; dekk the share of the search's words the thing has),
  // tom when nothing matched, and ubesvart when no page has more than half the words of the search (what is counted as a search with no answer)
  function sok(q){
    const l = li(), s = rang(sideDok(l), q), a = rang(andreDok(l), q).slice(0, 8), t = rang(tipsDok(l), q).slice(0, 10);
    return {sider:s, andre:a, tips:t, tom:!s.length && !a.length && !t.length, ubesvart:!s.some(x => x.dekk > 0.5)};
  }
  // where each of the other things lives, and how a press opens it there (ui/phone/14-act.js, «open» with data-hbg)
  const HVOR = {art:['Fiskeguiden › Måned', 'Fish guide › Month', 'guide'], redskap:['Fiskeguiden › Redskap', 'Fish guide › Gear', 'guide'], laer:['Regler › Lær mer', 'Rules › Learn', 'regler'],
    vare:['Nettet › Utstyrsbutikken', 'The Net › Tackle shop', 'nett']};
  const sideRad = s => '<button class="hb-s" data-pa="hbside" data-id="' + esc(s.id) + '"><small>' + esc(emneNavn(s.emne)) + '</small>' + esc(tittel(s)) + '</button>';
  const andreRad = d => { const H = HVOR[d.k]; return '<button class="hb-s hb-a" data-pa="open" data-a="' + H[2] + '"' + (d.k === 'laer' ? ' data-s="laer"' : d.k === 'vare' ? ' data-s="shop"' : '') +
    ' data-hbg="' + esc(d.k + '|' + d.id + (d.tab ? '|' + d.tab : '')) + '"><small>' + esc(L(H[0], H[1])) + '</small>' + esc(d.t) + '</button>'; };

  // ---- one page as HTML, by its type: a fakta page as it is written, sideomside with the table first, veivalg with each way (a
  // heading and what follows it) as a card of its own, sporsmaal with the answer (the first paragraph) set apart
  // (a link is a button, which never breaks inside: the bracket and the stop around it are kept on its line, so «(» is not left alone at
  // the end of the line before it; OV6)
  const LNK = /(\(?)\[\[([a-z0-9][a-z0-9-]*)\]\]([).,;:]*)/g;
  function tekst(x){
    return esc(hbTekst(x, S.lang)).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
      .replace(LNK, (m, f, id, e) => { const s = side(id); return s ? '<span class="hb-lw">' + f + '<button class="hb-l" data-pa="hbside" data-id="' + esc(id) + '">' + esc(tittel(s)) + '</button>' + e + '</span>' : f + e; });
  }
  function blokk(b, l, svar){
    if (Array.isArray(b)) return '<p' + (svar ? ' class="hb-svar"' : '') + '>' + tekst(b[l]) + '</p>';
    if (b.h) return '<h5>' + tekst(b.h[l]) + '</h5>';
    if (b.li) return '<ul>' + b.li.map(p => '<li>' + tekst(p[l]) + '</li>').join('') + '</ul>';
    if (b.tabell){ const t = hbTabell(b.tabell, S.lang); if (t) return '<div class="hb-tw"><div class="hb-ts"><table class="hb-tab"><thead><tr>' + t.hode.map(c => '<th>' + esc(c) + '</th>').join('') + '</tr></thead><tbody>' +
      t.rader.map(r => '<tr>' + r.map((c, i) => (i ? '<td>' : '<th>') + esc(c) + (i ? '</td>' : '</th>')).join('') + '</tr>').join('') + '</tbody></table></div></div>'; }
    return '';
  }
  function html(id, svart){
    const s = side(id); if (!s) return '';
    const l = li(), h = ['<div class="ph-card hb-side hb-' + esc(s.type) + '" id="hbs-' + esc(s.id) + '"><small class="hb-emne">' + esc(emneNavn(s.emne)) + '</small><h4>' + tekst(s.tittel[l]) + '</h4>'];
    let B = s.blokker;
    if (s.type === 'sideomside') B = B.filter(b => b.tabell).concat(B.filter(b => !b.tabell));
    if (s.type === 'veivalg'){
      // the text before the first heading, then each way in a card
      let i = 0; while (i < B.length && !B[i].h) h.push(blokk(B[i++], l));
      while (i < B.length){ const v = [blokk(B[i++], l)]; while (i < B.length && !B[i].h) v.push(blokk(B[i++], l)); h.push('<div class="hb-vei">' + v.join('') + '</div>'); }
    } else { let svar = s.type === 'sporsmaal'; for (const b of B){ h.push(blokk(b, l, svar && Array.isArray(b))); if (Array.isArray(b)) svar = false; } }
    if (s.kilde) h.push('<p class="ph-note">' + esc(L('Kilder: ', 'Sources: ')) + s.kilde.map(p => tekst(p[l])).join(' · ') + '</p>');
    const se = (s.se || []).map(side).filter(x => x);
    if (se.length) h.push('<h5>' + esc(L('Se også', 'See also')) + '</h5>' + se.map(x => '<button class="hb-s" data-pa="hbside" data-id="' + esc(x.id) + '">' + esc(tittel(x)) + '</button>').join(''));
    // «Del lenke» (OV4): the page on the web, for a player who wants to send the answer on (del below)
    h.push('<div class="hb-del"><button class="ph-btn sm alt" data-pa="hbdel" data-id="' + esc(s.id) + '">' + esc(L('Del lenke', 'Share link')) + '</button></div>');
    // «Fant du svaret?» once a page a session (counted, OV7 shows it)
    h.push('<div class="hb-svarb">' + (svart ? '<p class="ph-note">' + esc(svart === 'ja' ? L('Takk!', 'Thank you!') : L('Takk. Skriv gjerne hva du lette etter under Tilbakemelding.', 'Thank you. Do write what you looked for under Feedback.')) + '</p>'
      : '<span>' + esc(L('Fant du svaret?', 'Did you find the answer?')) + '</span><button class="ph-btn sm" data-pa="hbsvar" data-id="' + esc(s.id) + '" data-ja="1">' + esc(L('Ja', 'Yes')) + '</button><button class="ph-btn sm" data-pa="hbsvar" data-id="' + esc(s.id) + '" data-ja="0">' + esc(L('Nei', 'No')) + '</button>') + '</div>');
    if (typeof requestAnimationFrame === 'function') requestAnimationFrame(tabeller);
    return h.join('') + '</div>';
  }
  // a wide table (Jonas 14.12.2026: «låse båtnavnet mens man scroller sidelengs»): the first column stands still (CSS, sticky) while the
  // rest is drawn sideways. Here, once the page is in the document: a table wider than its box gets a shade at the edge there is more
  // behind (the right from the start, the left once it is drawn, none at an end), so it is seen that it can be drawn
  function tabeller(){
    for (const w of document.querySelectorAll('.hb-tw')){ const s = w.querySelector('.hb-ts'); if (!s || s.dataset.sett) continue; s.dataset.sett = '1';
      const sett = () => { const over = s.scrollWidth > s.clientWidth + 1; w.classList.toggle('mer-h', over && s.scrollLeft + s.clientWidth < s.scrollWidth - 2); w.classList.toggle('mer-v', over && s.scrollLeft > 2); };
      s.addEventListener('scroll', sett, {passive:true}); sett(); }
  }
  // «Del lenke» (OV4, steg 243): the page's address on the web in the player's language (hbWebUrl, core/00b-game-site.js: the one switch
  // for where the web pages lie, which the build reads too), the test edition's own host there. By the phone's share sheet where there
  // is one, else copied; when neither can be done (no permission, an old browser), the address is shown to be written off. Counted (hbdel)
  function delUrl(id){ const ch = document.querySelector('meta[name=dsb-channel]'); return hbWebUrl(id, S.lang, ch && typeof location !== 'undefined' ? location.host : ''); }
  function del(id){
    const s = side(id); if (!s) return;
    const url = delUrl(id), vis = () => toast(L('Lenka: ', 'The link: ') + url, 9000);
    if (typeof cloudEv === 'function') try { cloudEv('hbdel', {id:String(id)}); } catch (e){}
    const kopier = () => { try { if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(url).then(() => toast(L('Lenka er kopiert: ', 'The link is copied: ') + url, 6000), vis); } catch (e){} vis(); };
    // (a share the player closes is AbortError: nothing more; any other failure copies)
    if (navigator.share) try { return navigator.share({title:tittel(s), url}).catch(e => { if (!e || e.name !== 'AbortError') kopier(); }); } catch (e){}
    kopier();
  }
  // the pages are not here (yet, or the fetch failed): a line that says so
  function venter(){
    return feilet ? '<p class="ph-note hb-ol">' + esc(L('Oppslagssidene kom ikke fram. ', 'The reference pages did not come. ')) + '<button class="ph-btn sm" data-pa="hbhent">' + esc(L('Prøv igjen', 'Try again')) + '</button></p>'
      : '<p class="ph-note hb-ol">' + esc(L('Henter oppslagssidene …', 'Fetching the reference pages …')) + '</p>';
  }
  // the front page's two parts: the common questions, and the subjects with the number of pages each has
  function vanlige(){
    const V = (sider || []).filter(s => s.type === 'sporsmaal' || s.type === 'veivalg'), r = id => { const i = VANLIGE.indexOf(id); return i < 0 ? VANLIGE.length : i; };
    return V.sort((a, b) => r(a.id) - r(b.id) || tittel(a).localeCompare(tittel(b))).map(sideRad).join('');
  }
  function emner(){
    return Object.keys(EMNE).map(k => [k, (sider || []).filter(s => s.emne === k).length]).filter(x => x[1])
      .map(([k, n]) => '<button class="hb-s hb-e" data-pa="hbemne" data-e="' + k + '"><span>' + esc(emneNavn(k)) + '</span><small>' + n + ' ' + esc(n === 1 ? L('side', 'page') : L('sider', 'pages')) + '</small></button>').join('');
  }
  const emneSider = k => (sider || []).filter(s => s.emne === k).sort((a, b) => tittel(a).localeCompare(tittel(b))).map(sideRad).join('');
  // (the pages that match a search, every one for an empty search: the name OV1 had, which ui/07e-hjelpknapp.js reads, Magnus' PR #636)
  const finn = q => String(q || '').trim() ? sok(q).sider.map(r => side(r.d.id)) : (sider || []).slice();
  return {hent, side, html, tittel, sok, del, delUrl, finn, rang, dok, ordAv, likt, forFlate, vanlige, emner, emneSider, emneNavn, venter, sideRad, andreRad, EMNE, VANLIGE,
    klar:() => !!sider, feilet:() => feilet};
})();
