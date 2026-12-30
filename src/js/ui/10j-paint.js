// ===== THE PAINT SHOP (Malerverkstedet; Jonas 06.10.2026, docs/engasjement.md): a button of its own under Verft. Your own boat lies
// in 3D with the camera turning slowly round her (G3.paintView), and what you choose shows on her at once (vessel3d.js PAINTPRE), before
// anything is paid. The hull's colour costs game money, about 1 % of what the boat costs (at least 1 500 kr), and every boat's first
// colour is free: b.liv.hull is unset until she is painted the first time (a bought boat starts without it). The designs (the stripe
// under the sheer, two-tone, the waterline stripe, the stripe colour and fresh gloss) are bought once for real money and are then yours
// on every boat (S.cos, and the account's entitlements as CLOUD.owned); they can be tried on before they are bought. The paint is the
// boat's (b.liv = {hull, d:{design: colour}}, in the vessel's state), so it follows her through the fleet and into the save. =====
// (a var: the dock, earlier in the same script, asks it on every page it draws, and must find nothing rather than fail before this runs)
var PAINT = (() => {
  const L = (no, en) => S.lang === 'en' ? en : no;
  const DNAME = {ripe:['Ripestripe', 'Sheer stripe', 'En stripe like under rekka, i fargen du velger.', 'A stripe just under the sheer, in the colour you choose.'],
    totone:['Totone', 'Two-tone', 'Den nedre delen av skutesiden i en annen farge.', 'The lower part of the topsides in another colour.'],
    vann:['Vannlinjestripe', 'Boot stripe', 'En stripe langs vannlinja.', 'A stripe along the waterline.'],
    stripe:['Stripefarge', 'Stripe colour', 'Båtens egen stripe i en annen farge.', 'The boat\'s own stripe in another colour.'],
    lakk:['Nylakkert', 'Fresh gloss', 'Blank, nylakkert skutesid som speiler lyset.', 'Glossy, freshly varnished topsides that catch the light.'],
    flagg:['Flagg', 'Flags', 'Alle nasjonene og formene: rektangel, vimpel og splitt.', 'All the nations and shapes: rectangle, pennant and swallowtail.'],
    reg:['Ønskenummer', 'Own number', 'Velg løpenummeret i registreringsmerket selv.', 'Choose the serial number in the registration mark yourself.'],
    logo:['Rederilogo', 'Company logo', 'Logoen på skroget midtskips og som rederiflagg på alle båtene dine. Lag den av et tegn, bokstaver og to farger, eller last opp et eget bilde.',
      'The logo on the hull midships and as the house flag on all your boats. Make it from a sign, letters and two colours, or upload a picture of your own.'],
    julflagg:['Juleflagget', 'The Christmas flag', 'En nisse i flaggstanga til den som åpnet seks luker i romjulskalenderen 2026.', 'A nisse on the flagpole for those who opened six hatches in the Christmas calendar of 2026.'],
    navn:['Navnet', 'The name', 'Skriften og fargen på navnet på styrhuset og hekken. Kjøpt én gang kan du bruke det på alle båtene dine. Registreringsmerket og kallesignalet står i svart eller hvitt, som loven sier.',
      'The lettering and colour of the name on the wheelhouse and the transom. Bought once, you can use it on all your boats. The registration mark and the call sign stay black or white, as the law says.']};
  const LGNAME = {anker:['Anker', 'Anchor'], fisk:['Fisk', 'Fish'], bolge:['Bølger', 'Waves'], stjerne:['Stjerne', 'Star'], ring:['Ring', 'Ring'], kompass:['Kompassrose', 'Compass rose']};
  const LGPIC = {}; const logoPic = L => { if (L && L.kind === 'u') return L.img || ''; const k = logoStr(L); if (!LGPIC[k]){ const cv = document.createElement('canvas'); cv.width = cv.height = 64; logoCanvas(cv, L); LGPIC[k] = cv.toDataURL(); } return LGPIC[k]; };
  const initials = () => String(S.company || S.boatName || 'DSB').split(/\s+/).filter(w => /^[A-Za-zÆØÅæøå]/.test(w)).map(w => w[0].toUpperCase()).join('').slice(0, 3) || 'DSB';
  const esc = t => String(t).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const DNOK = 29, NOK = {flagg:19, reg:29, logo:49, navn:29}, nok = k => NOK[k] || DNOK;
  const SHAPE = {rekt:['Rektangel', 'Rectangle'], vimpel:['Vimpel', 'Pennant'], splitt:['Splitt', 'Swallowtail']};
  // the flags as small pictures for the picker, drawn once
  const FPIC = {}; const fpic = (code, shape) => { const k = code + '|' + shape; if (!FPIC[k]){ const cv = document.createElement('canvas'); cv.width = shape === 'nisse' ? 192 : 64; cv.height = shape === 'nisse' ? 87 : 47; flagCanvas(cv, code, shape); FPIC[k] = cv.toDataURL(); } return FPIC[k]; };
  const flagCh = (b, p) => { const a = flagOf(p), c = flagOf(b.liv); return a.code !== c.code || a.shape !== c.shape; };
  const flagFree = p => { const f = flagOf(p); return f.code === 'NO' && f.shape === 'rekt'; };
  // a flag the player may fly: Norway's rectangle; any nation with the flags; the house flag with the logo; a won flag (the Christmas
  // flag, steg 271) when it is won, with or without the flags (vessel3d.js flagOwn)
  const flagOk = p => flagFree(p) || owned(flagOwn(flagOf(p).code));
  // a won flag is in the picker for the one who has it, and while it can be won (the calendar is running, ui/10ia-romjul.js)
  const wonFlag = k => FLAGS[k] && FLAGS[k][3] ? FLAGS[k][3] : null, flagShown = k => !wonFlag(k) || owned(wonFlag(k).own) || (typeof julForst === 'function' && julForst());
  // the line under a won flag: yours, or how far there is to it (the Christmas flag: the hatches opened of the six, core/03t-tilbud.js
  // julFlagg; it is tried on the boat like any flag and stays on her only when it is won)
  const wonNote = k => { const X = wonFlag(k); if (owned(X.own)) return L('Juleflagget er ditt: du åpnet seks luker i romjulskalenderen. Nissen henger i flaggstanga på alle båtene dine.', 'The Christmas flag is yours: you opened six hatches in the Christmas calendar. The nisse hangs on the flagpole on all your boats.');
    const n = typeof julApnet === 'function' ? julFlagg(julApnet(), julDag(worldNow())).n : 0;
    return L('Juleflagget kan ikke kjøpes. Du får det når du har åpnet ' + JUL.flagg + ' luker i romjulskalenderen i Kaiboden. Du har åpnet ' + n + '.', 'The Christmas flag cannot be bought. It is yours when you have opened ' + JUL.flagg + ' hatches in the Christmas calendar in Kaiboden. You have opened ' + n + '.'); };
  const price = b => Math.max(1500, Math.round((VESSELS[b.type].price || 0) * 0.01 / 100) * 100);
  const cur = b => (b.liv && b.liv.hull) || 'orig';
  const curD = (b, k) => (b.liv && b.liv.d && b.liv.d[k]) || null;
  // the superstructure (paint zone 3) and the decks (zone 4) on the models that have them (the Blender round; Jonas 17.10.2026):
  // b.liv.house and b.liv.deck, each painted for the same price as the hull, and shared with the paint (vessel3d.js livStr 'o:', 'd:')
  const ZONES = [['house', 3, 'Overbygg', 'Superstructure', 'Styrhuset, kahytten og overbygget.', 'The wheelhouse, the cabin and the superstructure.'],
    ['deck', 4, 'Dekk', 'Deck', 'Dekket, rufftaket og lukene.', 'The deck, the trunk top and the hatches.']];
  // (an open boat with her engine box amidships, the wooden one, has no wheelhouse and no deck: the same two zones by their own names)
  const ZOPEN = {house:['house', 3, 'Innredningen', 'The fittings', 'Motorkassa, toftene og karmen langs ripa.', 'The engine box, the thwarts and the coaming along the rail.'],
    deck:['deck', 4, 'Dørken og ripa', 'The floor and the rail', 'Dørken, skvettbordene og plattingen i begge ender.', 'The floorboards, the washboards and the platforms at both ends.']};
  // (and the open aluminium boat with her motor on the stern, 28.12.2026: a console, a bench aft and a casting deck)
  const ZKONS = {house:['house', 3, 'Konsollen og innsida', 'The console and the inside', 'Konsollen, benken akter og innsida av ripa.', 'The console, the bench aft and the inside of the rail.'],
    deck:['deck', 4, 'Dørken og ripa', 'The floor and the rail', 'Dørken, dekket i baugen, plattingene akter og toppen av ripa.', 'The floor, the deck at the bow, the platforms aft and the top of the rail.']};
  const zoneTx = (b, z) => { const g = typeof geoOf === 'function' ? geoOf(b.type) : null; return g && g.open && g.inboard ? ZOPEN[z[0]] || z : g && g.open && g.hand ? ZKONS[z[0]] || z : z; };
  const zoneOk = (b, k) => { const z = ZONES.find(q => q[0] === k); return !!(z && typeof glbZones === 'function' && glbZones(b.type)[z[1]]); };
  const curZ = (b, k) => (b.liv && b.liv[k]) || 'orig';
  // the name's lettering (TP2, vessel3d.js nameStyle): the one being tried against the boat's; a lettering is shown in its own font on its button
  const nsEq = (a, c) => a.f === c.f && a.c === c.c, nsDef = n => n.f === 'b' && n.c === 'auto';
  const NFCSS = {b:'font-family:Archivo,sans-serif;font-weight:700', s:'font-family:Archivo,sans-serif;font-weight:700;font-stretch:75%', a:'font-family:"Source Serif 4",serif;font-weight:600'};
  // a chosen ink that would not read against the paint under some of the boat's names (and is lettered white or black there)
  const inkWeak = (b, n) => n.c !== 'auto' && namePlaces(b.type).some(p => contrastOf(inkRGB(n.c), placeRGB(b.type, p, hullLiv(b))) < NAMEMIN);
  const zoneCost = b => ZONES.filter(z => zoneOk(b, z[0]) && (pre[z[0]] || 'orig') !== curZ(b, z[0])).length * price(b);
  // a thing that is won and not sold (COSWON: the Christmas flag) is never in the save: it is the account's entitlement, told by the
  // server (CLOUD.owned), or with no cloud what the calendar's own hatches say (ui/10ia-romjul.js julFlaggLokal)
  const owned = k => COSWON.includes(k) ? !!((typeof CLOUD !== 'undefined' && (CLOUD.owned || []).includes('des_' + k)) || (typeof julFlaggLokal === 'function' && julFlaggLokal(k)))
    : !!((S.cos && S.cos[k]) || (typeof CLOUD !== 'undefined' && (CLOUD.owned || []).includes('des_' + k)));
  const css = e => e && e[3] ? 'rgb(' + e[3].map(v => Math.round(v * 255)).join(',') + ')' : '';
  const copy = x => { const o = JSON.parse(JSON.stringify(x || {})); o.d = o.d || {}; return o; };
  // a partner's design (core/09l-sponsor.js spPaints, steg 44): free, marked «Samarbeid», looks only. It is worn over the boat's own
  // paint (b.liv.sp), which is under it untouched and comes back when the design is taken off or its agreement ends
  const spList = () => typeof spPaints === 'function' ? spPaints() : [];
  const spNow = L => { const W = typeof spWorn === 'function' ? spWorn(L) : null; return W ? W.id : null; };
  function spCard(b, r){
    const D = r.data || {}, on = spNow(pre) === r.id, now = spNow(b.liv) === r.id, PL = spPaintLiv(r, b.type), url = r.sponsor ? spUrl(r.sponsor.site) : null, nm = L(D.name || (r.sponsor && r.sponsor.name) || 'Design', D.name_en || D.name || (r.sponsor && r.sponsor.name) || 'Design');
    const cols = [PL.hull, PL.house, PL.deck, PL.d.ripe, PL.d.totone, PL.d.vann, PL.d.stripe].filter(Boolean).filter((k, i, a) => a.indexOf(k) === i).map(k => HULLPAL.find(x => x[0] === k));
    return '<div class="ph-card pnt-d pnt-sp" id="pnt-sp' + r.id + '"><h4>' + esc(nm) + '<span class="pnt-own">' + (now ? L('På båten', 'On the boat') : r.ended ? L('Din', 'Yours') : L('gratis', 'free')) + '</span></h4>' +
      (r.ended ? '<p class="ph-note">' + L('Samarbeidet er slutt. Fargene er dine og blir på båten; merket er tatt av.', 'The partnership has ended. The colours are yours and stay on the boat; the mark is taken off.') + '</p>'
        : '<p class="ph-note"><span class="ic-sp-tag">' + L('Samarbeid', 'Partnership') + '</span> ' + L('levert av ', 'supplied by ') + esc(r.sponsor.name) + '. ' +
          L('Bare utseende: fargene og merket på skroget. Båten går, fisker og selger som før.', 'Looks only: the colours and the mark on the hull. The boat sails, fishes and sells as before.') + '</p>') +
      '<div class="pnt-pal sm">' + cols.map(e => '<span class="pnt-sw" title="' + L(e[1], e[2]) + '" style="background:' + css(e) + ';cursor:default"></span>').join('') + '</div>' +
      '<div class="pnt-row"><button class="ph-btn sm' + (on ? ' on' : '') + '" data-pa="pntsp" data-k="' + (on ? '' : r.id) + '">' + (on ? L('Ta av', 'Take off') : r.ended ? L('Bruk igjen', 'Use again') : L('Prøv', 'Try')) + '</button></div>' +
      '<p class="ph-note">' + L('Din egen maling ligger under og er der igjen når du tar av designet.', 'Your own paint is under it, and is there again when you take the design off.') + '</p>' +
      (url ? '<p class="ic-sp-out"><a class="ic-sp-link" href="' + esc(url) + '" target="_blank" rel="noopener sponsored" data-pl="' + r.id + '">' + L('Se hos ' + esc(r.sponsor.name) + ' ↗', 'See at ' + esc(r.sponsor.name) + ' ↗') + '</a> <small>' + L('åpner utenfor spillet', 'opens outside the game') + '</small></p>' : '') + '</div>';
  }

  let pre = null, on = false;
  // the drawer page is open or not: the camera and the paint being tried go with it
  function live(want){
    if (want === on) return; on = want;
    pre = want ? copy(S.boat.liv) : null; PAINTPRE = pre;
    if (typeof G3 !== 'undefined' && G3.paintView) G3.paintView(want);
  }
  const sw = (pa, d, k, sel, now, e) => '<button class="pnt-sw' + (k === sel ? ' on' : '') + (k === now ? ' cur' : '') + (e[3] ? '' : ' orig') + '" data-pa="' + pa + '"' + (d ? ' data-d="' + d + '"' : '') +
    ' data-k="' + k + '" title="' + L(e[1], e[2]) + '" aria-label="' + L(e[1], e[2]) + '"' + (e[3] ? ' style="background:' + css(e) + '"' : '') + '></button>';
  function page(){
    const b = S.boat; if (!pre){ pre = copy(b.liv); PAINTPRE = pre; }
    if (b.status !== 'port') return '<div class="ph-c"><p class="ph-note">' + L('Båten må ligge i havn for å males.', 'The boat must be in port to be painted.') + '</p></div>';
    const c = cur(b), s = pre.hull || 'orig', e = HULLPAL.find(x => x[0] === s) || HULLPAL[0], free = !(b.liv && b.liv.hull), pr = price(b);
    const fCh = flagCh(b, pre) && flagOk(pre), lgCh = pre.logo !== undefined && owned('logo') && logoStr(pre.logo) !== logoStr(S.logo);
    const spCh = spNow(pre) !== spNow(b.liv), nCh = owned('navn') && !nsEq(nameStyle(pre), nameStyle(b.liv));
    const hullCh = s !== c, zc = zoneCost(b), zCh = zc > 0, dCh = DESIGNS.some(k => owned(k) && (pre.d[k] || null) !== curD(b, k)) || fCh || lgCh || spCh || nCh, cost = (hullCh && !free && e[4] !== 'ach' ? pr : 0) + zc, short = cost > spendable();
    const tried = DESIGNS.filter(k => !owned(k) && pre.d[k] && designFits(b.type, k)).concat(!flagOk(pre) && flagOwn(flagOf(pre).code) === 'flagg' ? ['flagg'] : []).concat(!owned('logo') && pre.logo ? ['logo'] : []).concat(!owned('navn') && !nsDef(nameStyle(pre)) ? ['navn'] : []);
    const h = ['<div class="ph-c"><div class="ph-card"><h4>' + L('Skrogfarge', 'Hull colour') + '</h4>' +
      '<p class="ph-note">' + L('Trykk på en farge, så vises den på skroget. Du betaler først når du maler.', 'Tap a colour and it shows on the hull. You pay only when you paint.') + '</p>' +
      '<div class="pnt-pal">' + HULLPAL.filter(palOk).map(x => sw('pntsel', '', x[0], s, c, x)).join('') + '</div>' +
      '<p class="pnt-name"><b>' + L(e[1], e[2]) + '</b>' + (s === c ? ' · ' + L('nå', 'now') : '') + '</p>' +
      '<p class="ph-note">' + (free ? L('Første fargevalg på denne båten er gratis.', 'The first choice of colour on this boat is free.') :
        L('Å male skroget koster ' + kr(pr) + ' for ' + (S.boatName || 'båten') + '.', 'Painting the hull costs ' + kr(pr) + ' for ' + (S.boatName || 'the boat') + '.')) + '</p></div>'];
    // the superstructure and the decks, where the model has them: a palette each, the same price as the hull
    for (const z of ZONES){ if (!zoneOk(b, z[0])) continue; const v = pre[z[0]] || 'orig', now = curZ(b, z[0]), ez = HULLPAL.find(x => x[0] === v) || HULLPAL[0];
      const zt = zoneTx(b, z); h.push('<div class="ph-card"><h4>' + L(zt[2], zt[3]) + '</h4><p class="ph-note">' + L(zt[4], zt[5]) + '</p><div class="pnt-pal">' + HULLPAL.filter(palOk).map(x => sw('pntz', z[0], x[0], v, now, x)).join('') + '</div>' +
        '<p class="pnt-name"><b>' + L(ez[1], ez[2]) + '</b> · ' + (v === now ? L('nå', 'now') : kr(pr)) + '</p></div>'); }
    // the partners' designs, beside the paint shop's own
    for (const r of spList()) if (modelLiv(spPaintLiv(r, b.type))) h.push(spCard(b, r));   // (only a design that gives this boat something)
    { const W = typeof spWorn === 'function' ? spWorn(b.liv) : null; if (W && W.ended) h.push(spCard(b, W)); }   // (an ended one she wears: hers to keep or take off)
    // the designs this boat can wear
    const ks = DESIGNS.filter(k => designFits(b.type, k));
    if (ks.length){
      h.push('<h4 class="pnt-h">' + L('Malingsdesign', 'Paint designs') + '</h4>');
      for (const k of ks){ const N = DNAME[k], v = pre.d[k] || null, has = owned(k);
        h.push('<div class="ph-card pnt-d"><h4>' + L(N[0], N[1]) + '<span class="pnt-own">' + (has ? L('Din', 'Yours') : realKr(DNOK)) + '</span></h4><p class="ph-note">' + L(N[2], N[3]) + '</p>' +
          (k === 'lakk' ? '<div class="pnt-row"><button class="ph-btn sm' + (v ? ' on' : '') + '" data-pa="pntd" data-d="lakk" data-k="' + (v ? '' : '1') + '">' + (v ? L('På', 'On') : L('Prøv', 'Try')) + '</button></div>'
            : '<div class="pnt-pal sm">' + HULLPAL.filter(x => x[3] && palOk(x)).map(x => sw('pntd', k, x[0], v, curD(b, k), x)).join('') +
              '<button class="pnt-sw off' + (v ? '' : ' on') + '" data-pa="pntd" data-d="' + k + '" data-k="" title="' + L('Av', 'Off') + '" aria-label="' + L('Av', 'Off') + '">' + L('Av', 'Off') + '</button></div>') +
          (!has && v ? '<button class="ph-btn" data-pa="pntbuy" data-d="' + k + '">' + shopLabel(DNOK) + '</button>' + shopFine() : '') + '</div>'); }
    }
    // the flag at the stern: Norway's in a rectangle as she came, any nation and shape when the flags are yours
    { const f = flagOf(pre), has = owned('flagg'), N = DNAME.flagg;
      h.push('<div class="ph-card pnt-d"><h4>' + L(N[0], N[1]) + '<span class="pnt-own">' + (has ? L('Dine', 'Yours') : realKr(nok('flagg'))) + '</span></h4><p class="ph-note">' + L(N[2], N[3]) + '</p>' +
        '<div class="pnt-flags">' + ((pre.logo !== undefined ? pre.logo : S.logo) ? '<button class="pnt-fl' + (f.code === 'LOGO' ? ' on' : '') + '" data-pa="pntf" data-k="LOGO" title="' + L('Rederiflagg', 'House flag') + '" aria-label="' + L('Rederiflagg', 'House flag') + '"><img alt="" src="' + logoPic(pre.logo !== undefined ? pre.logo : S.logo) + '"></button>' : '') + Object.keys(FLAGS).filter(flagShown).sort((a, c) => !!wonFlag(c) - !!wonFlag(a)).map(k => { const X = wonFlag(k), lock = X && !owned(X.own);   // (a won flag first, where it is seen)
          return '<button class="pnt-fl' + (X ? ' won' : '') + (k === f.code ? ' on' : '') + (lock ? ' laas' : '') + '" data-pa="pntf" data-k="' + k + '" title="' + L(FLAGS[k][0], FLAGS[k][1]) + '" aria-label="' + L(FLAGS[k][0], FLAGS[k][1]) + (lock ? L(' (ikke vunnet)', ' (not won)') : '') + '"><img alt="" src="' + fpic(k, X ? X.shape : 'rekt') + '"></button>'; }).join('') + '</div>' +
        '<p class="pnt-name"><b>' + (f.code === 'LOGO' ? L('Rederiflagg', 'House flag') : L(FLAGS[f.code][0], FLAGS[f.code][1])) + '</b></p>' +
        (wonFlag(f.code) ? '<p class="pnt-won">' + wonNote(f.code) + '</p>' : '') +   // (right under its name, before anything of the flags that are sold)
        (wonFlag(f.code) ? '' : '<div class="pnt-row">' +   // (a won flag has one shape, its own, which is none of these)
        FLAGSHAPES.map(k => '<button class="ph-btn sm' + (k === f.shape ? ' on' : '') + '" data-pa="pntfs" data-k="' + k + '"' + (k === 'splitt' && f.code === 'NO' ? ' disabled' : '') + '>' + L(SHAPE[k][0], SHAPE[k][1]) + '</button>').join(' ') + '</div>') +
        (f.code === 'NO' ? '<p class="ph-note">' + L('Det norske splittflagget er statsflagget og brukes bare av staten.', 'The Norwegian swallow-tailed flag is the state\'s flag and is flown only by the state.') + '</p>' : '') +
        (!has && !flagFree(pre) && flagOwn(f.code) === 'flagg' ? '<button class="ph-btn" data-pa="pntbuy" data-d="flagg">' + shopLabel(nok('flagg')) + '</button>' + shopFine() : '') + '</div>'); }
    // the name's lettering and colour (TP2): three letterings and an ink, tried on the boat before it is bought; an ink that would not
    // read on some of her names is lettered white or black there, and says so
    if (namePlaces(b.type).length){ const has = owned('navn'), N = DNAME.navn, n = nameStyle(pre), now = nameStyle(b.liv), nm = esc(String(S.boatName || L('Navnet', 'The name')).slice(0, 14).toUpperCase());
      const inks = [['auto', 'Automatisk', 'Automatic', null]].concat(Object.keys(NAMEINK).map(k => [k, NAMEINK[k][0], NAMEINK[k][1], NAMEINK[k][2]]), HULLPAL.filter(x => x[3] && palOk(x) && !NAMEINK[x[0]]));
      const ie = inks.find(x => x[0] === n.c) || inks[0];
      h.push('<div class="ph-card pnt-d" id="pnt-navn"><h4>' + L(N[0], N[1]) + '<span class="pnt-own">' + (has ? L('Din', 'Yours') : realKr(nok('navn'))) + '</span></h4><p class="ph-note">' + L(N[2], N[3]) + '</p>' +
        '<div class="pnt-row pnt-nfs">' + Object.keys(NAMEFONT).map(f => '<button class="ph-btn sm pnt-nf' + (f === n.f ? ' on' : '') + '" data-pa="pntnf" data-k="' + f + '" aria-label="' + L(NAMEFONT[f][0], NAMEFONT[f][1]) + '"><span style=\'' + NFCSS[f] + '\'>' + nm + '</span><small>' + L(NAMEFONT[f][0], NAMEFONT[f][1]) + '</small></button>').join('') + '</div>' +
        '<div class="pnt-pal sm">' + inks.map(x => x[0] === 'auto' ? '<button class="pnt-sw off' + (n.c === 'auto' ? ' on' : '') + (now.c === 'auto' ? ' cur' : '') + '" data-pa="pntnc" data-k="auto" title="' + L(x[1], x[2]) + '" aria-label="' + L(x[1], x[2]) + '">' + L('Auto', 'Auto') + '</button>' : sw('pntnc', '', x[0], n.c, now.c, x)).join('') + '</div>' +
        '<p class="pnt-name"><b>' + L(NAMEFONT[n.f][0], NAMEFONT[n.f][1]) + ' · ' + L(ie[1], ie[2]) + '</b>' + (nsEq(n, now) ? ' · ' + L('nå', 'now') : '') + '</p>' +
        (n.c === 'auto' ? '<p class="ph-note">' + L('Automatisk: svart eller hvitt, det som leses best mot malingen.', 'Automatic: black or white, whichever reads best against the paint.') + '</p>'
          : inkWeak(b, n) ? '<p class="ph-note r2">' + L('Fargen leses dårlig mot malingen der noe av navnet står. Der males det svart eller hvitt.', 'The colour reads poorly against the paint where some of the name is. There it is lettered black or white.') + '</p>' : '') +
        (!has && !nsDef(n) ? '<button class="ph-btn" data-pa="pntbuy" data-d="navn">' + shopLabel(nok('navn')) + '</button>' + shopFine() : '') + '</div>'); }
    // the registration mark: as the home harbour's municipality gives it, or with a number of one's own
    { const r = regOf(b), has = owned('reg');
      if (r) h.push('<div class="ph-card pnt-d"><h4>' + L('Registreringsmerke', 'Registration mark') + '<span class="pnt-own">' + (has ? L('Ditt', 'Yours') : realKr(nok('reg'))) + '</span></h4>' +
        '<p class="pnt-mark">' + regText(r) + '</p><p class="ph-note">' + L('Fylke, løpenummer og kommune, malt på begge sider ved baugen (ervervstillatelsesforskriften §§ 22–23). Med ønskenummer velger du løpenummeret selv, så lenge det ikke er en ekte båts.',
          'County, serial number and municipality, painted on both sides near the bow (ervervstillatelsesforskriften §§ 22–23). With your own number you choose the serial number yourself, as long as it is not a real boat\'s.') + '</p>' +
        '<div class="pnt-row"><input id="pntNum" class="pnt-num" type="number" inputmode="numeric" min="1" max="9999" value="' + r.n + '" aria-label="' + L('Løpenummer', 'Serial number') + '"> ' +
        '<button class="ph-btn sm" data-pa="pntreg">' + (has ? L('Bruk nummeret', 'Use the number') : shopLabel(nok('reg'))) + '</button></div>' + (has ? '' : shopFine()) + '</div>'); }
    // the company logo (all the company's boats): made, or a picture of one's own; shown to the others, so the admin may take it away
    { const has = owned('logo'), lg = pre.logo !== undefined ? pre.logo : S.logo, N = DNAME.logo, g = lg && lg.kind === 'g' ? lg : {kind:'g', sym:'anker', txt:initials(), c1:'marine', c2:'hvit'};
      const pal = (d, now) => '<div class="pnt-pal sm">' + HULLPAL.filter(x => x[3] && palOk(x)).map(x => sw('pntlgc', d, x[0], now, null, x)).join('') + '</div>';
      h.push('<div class="ph-card pnt-d"><h4>' + L(N[0], N[1]) + '<span class="pnt-own">' + (has ? L('Din', 'Yours') : realKr(nok('logo'))) + '</span></h4><p class="ph-note">' + L(N[2], N[3]) + '</p>' +
        '<div class="pnt-logos">' + Object.keys(LOGOSYM).map(k => '<button class="pnt-lg' + (lg && lg.kind === 'g' && lg.sym === k ? ' on' : '') + '" data-pa="pntlg" data-k="' + k + '" title="' + L(LGNAME[k][0], LGNAME[k][1]) + '" aria-label="' + L(LGNAME[k][0], LGNAME[k][1]) + '"><img alt="" src="' + logoPic(Object.assign({}, g, {sym:k})) + '"></button>').join('') + '</div>' +
        '<div class="pnt-row"><input id="pntLogoTxt" class="pnt-num" maxlength="3" value="' + esc(g.txt || '') + '" aria-label="' + L('Bokstaver', 'Letters') + '"> <button class="ph-btn sm" data-pa="pntlgt">' + L('Bruk bokstavene', 'Use the letters') + '</button></div>' +
        '<p class="ph-note">' + L('Bunnfarge', 'Ground') + '</p>' + pal('c1', g.c1) + '<p class="ph-note">' + L('Tegn og bokstaver', 'Sign and letters') + '</p>' + pal('c2', g.c2) +
        '<div class="pnt-row"><label class="ph-btn sm pnt-up">' + L('Last opp eget bilde', 'Upload a picture') + '<input id="pntLogoFile" type="file" accept="image/*" hidden></label>' + (lg ? ' <button class="ph-btn sm" data-pa="pntlgoff">' + L('Uten logo', 'No logo') + '</button>' : '') + '</div>' +
        '<p class="ph-note">' + L('Et opplastet bilde ser alle som er i nærheten av båten din. Er det støtende, kan det bli tatt bort, og da får du beskjed om hvorfor og kan velge et nytt uten å betale igjen.',
          'Everyone near your boat sees an uploaded picture. If it is offensive it may be taken away; you are then told why and may choose a new one without paying again.') + '</p>' +
        (!has && lg ? '<button class="ph-btn" data-pa="pntbuy" data-d="logo">' + shopLabel(nok('logo')) + '</button>' + shopFine() : '') + '</div>'); }
    h.push('<div class="ph-card pnt-go">' + (tried.length ? '<p class="ph-note">' + L('Du prøver ' + tried.map(k => DNAME[k][0].toLowerCase()).join(' og ') + '. Kjøp designet for å beholde det.',
        'You are trying ' + tried.map(k => DNAME[k][1].toLowerCase()).join(' and ') + '. Buy the design to keep it.') + '</p>' : '') +
      '<button class="ph-btn" data-pa="pntgo"' + (!hullCh && !zCh && !dCh || short ? ' disabled' : '') + '>' + (hullCh || zCh ? L(zCh ? 'Mal båten' : 'Mal skroget', zCh ? 'Paint the boat' : 'Paint the hull') + ' · ' + (cost ? kr(cost) : L('gratis', 'free')) :
        dCh ? L('Bruk designet', 'Use the design') : L('Båten har denne malingen', 'The boat has this paint')) + '</button>' +
      (short ? '<p class="ph-note r2">' + L('Du har ikke nok penger.', 'You do not have enough money.') + '</p>' : '') + '</div></div>');
    return h.join('');
  }
  // what the paint shop puts on: the hull (paid for when it changes) and the designs that are yours
  function apply(b){
    const s = pre.hull || 'orig', d = {}; for (const k of DESIGNS) if (owned(k) && pre.d[k] && designFits(b.type, k)) d[k] = pre.d[k];
    const liv = {}; if (s !== cur(b) || (b.liv && b.liv.hull)) liv.hull = s; if (Object.keys(d).length) liv.d = d;
    for (const z of ZONES){ const v = pre[z[0]]; if (zoneOk(b, z[0]) && v && v !== 'orig' && palRGB(v)) liv[z[0]] = v; }
    { const W = typeof spWorn === 'function' ? spWorn(pre) : null; if (W){ liv.sp = W.id; liv.spd = spPaintData(W.data); } }   // (with its colours: they stay on her when the agreement ends, Jonas 12.11.2026 «Fargene blir»)
    const f = flagOf(flagOk(pre) ? pre : b.liv); if (f.code !== 'NO' || f.shape !== 'rekt') liv.flag = {c:f.code, s:f.shape};
    if (pre.logo !== undefined && owned('logo')) logoSet(pre.logo);
    { const n = nameStyle(owned('navn') ? pre : b.liv); if (n.f !== 'b') liv.nf = n.f; if (n.c !== 'auto') liv.nc = n.c; }   // (the name's lettering as tried when it is the player's; else as she has it, so a repaint where the purchase is not yet known keeps it)
    if (Object.keys(liv).length) b.liv = liv; else delete b.liv;
  }
  function act(a, d){
    const b = S.boat; if (!pre) pre = copy(b.liv);
    if (a === 'pntsp'){ if (d.k === '' || d.k == null){ delete pre.sp; delete pre.spd; PAINTPRE = pre; return true; } const r = typeof spPaintOf === 'function' ? spPaintOf(d.k) : null, nm = {nf:pre.nf, nc:pre.nc}; pre = copy(b.liv);
      for (const k of ['nf', 'nc']){ if (nm[k]) pre[k] = nm[k]; else delete pre[k]; }   // (the name's lettering being tried stays: it is not part of the design)
      if (!r){ if (spNow(b.liv) !== +d.k) return false; PAINTPRE = pre; return true; }   // (an ended design she wears: put back on the try as she has it)
      pre.sp = r.id; pre.spd = spPaintData(r.data); PAINTPRE = pre; return true; }   // (from the boat's own paint: a colour chosen before is not left under the design to be paid for unseen)
    if (a === 'pntsel'){ if (!HULLPAL.some(x => x[0] === d.k && palOk(x))) return false; pre.hull = d.k; delete pre.sp; delete pre.spd; PAINTPRE = pre; return true; }   // (the own paint is what is being chosen: a partner's design being tried goes off, so the choice shows)
    if (a === 'pntz'){ if (!zoneOk(b, d.d) || !HULLPAL.some(x => x[0] === d.k && palOk(x))) return false; if (d.k === 'orig') delete pre[d.d]; else pre[d.d] = d.k; delete pre.sp; delete pre.spd; PAINTPRE = pre; return true; }
    if (a === 'pntd'){ const k = d.d; if (!DESIGNS.includes(k)) return false;
      if (!d.k) delete pre.d[k]; else if (k === 'lakk') pre.d[k] = 1; else if (HULLPAL.some(x => x[0] === d.k && x[3])) pre.d[k] = d.k; else return false;
      delete pre.sp; delete pre.spd; PAINTPRE = pre; return true; }
    if (a === 'pntf'){ if ((!FLAGS[d.k] && d.k !== 'LOGO') || !flagShown(d.k)) return false; const f = flagOf(pre), X = wonFlag(d.k);   // (a won flag has its own shape; leaving it, the rectangle again, which Norway's needs to be free)
      pre.flag = {c:d.k, s:X ? X.shape : wonFlag(f.code) || (d.k === 'NO' && f.shape === 'splitt') ? 'rekt' : f.shape}; PAINTPRE = pre; return true; }
    if (a === 'pntfs'){ if (!FLAGSHAPES.includes(d.k)) return false; const f = flagOf(pre); if ((f.code === 'NO' && d.k === 'splitt') || wonFlag(f.code)) return false; pre.flag = {c:f.code, s:d.k}; PAINTPRE = pre; return true; }
    if (a === 'pntlg' || a === 'pntlgc' || a === 'pntlgt'){ const cur0 = pre.logo !== undefined ? pre.logo : S.logo, g = Object.assign({kind:'g', sym:'anker', txt:initials(), c1:'marine', c2:'hvit'}, cur0 && cur0.kind === 'g' ? cur0 : {});
      if (a === 'pntlg'){ if (!LOGOSYM[d.k]) return false; g.sym = d.k; }
      else if (a === 'pntlgc'){ if (!['c1', 'c2'].includes(d.d) || !palRGB(d.k)) return false; g[d.d] = d.k; }
      else { const el = document.getElementById('pntLogoTxt'); g.txt = String(el ? el.value : '').toUpperCase().replace(/[^A-ZÆØÅ]/g, '').slice(0, 3); }
      pre.logo = g; delete pre.sp; delete pre.spd; PAINTPRE = pre; return true; }
    if (a === 'pntnf'){ if (!NAMEFONT[d.k]) return false; if (d.k === 'b') delete pre.nf; else pre.nf = d.k; PAINTPRE = pre; return true; }
    if (a === 'pntnc'){ if (d.k !== 'auto' && !NAMEINK[d.k] && !HULLPAL.some(x => x[0] === d.k && x[3] && palOk(x))) return false; if (d.k === 'auto') delete pre.nc; else pre.nc = d.k; PAINTPRE = pre; return true; }
    if (a === 'pntlgoff'){ pre.logo = null; if (flagOf(pre).code === 'LOGO') pre.flag = {c:'NO', s:'rekt'}; PAINTPRE = pre; return true; }
    if (a === 'pntreg'){ const r = regOf(b), el = document.getElementById('pntNum'), n = el ? Math.round(+el.value) : 0; if (!r) return false;
      if (!(n >= 1 && n <= 9999)){ toast(L('Velg et nummer fra 1 til 9999.', 'Choose a number from 1 to 9999.')); return false; }
      if (n === r.n) return false;
      if (regUsed(r.f, r.k, n)){ toast(L(r.f + '-' + n + '-' + r.k + ' er en ekte båt. Velg et annet nummer.', r.f + '-' + n + '-' + r.k + ' is a real boat. Choose another number.')); return false; }
      if (owned('reg')){ regSet(n); return false; }
      S.cosWant = Object.assign({}, S.cosWant, {reg:n}); payBuy('des_reg', () => { giveCos('reg'); if (typeof DOCK !== 'undefined') DOCK.render(); }); return true; }
    if (a === 'pntbuy'){ const k = d.d; if (!COS.includes(k) || owned(k)) return false;
      S.cosWant = Object.assign({}, S.cosWant, {[k]:k === 'flagg' ? Object.assign({}, pre.flag) : k === 'logo' ? pre.logo || null : k === 'navn' ? {nf:pre.nf, nc:pre.nc} : pre.d[k] || 1});   // what to put on when it comes back from the payment
      if (k === 'logo' && flagOf(pre).code === 'LOGO') S.cosWant.logoFlag = Object.assign({}, pre.flag);   // (the house flag tried with it, 07.11.2026)
      payBuy('des_' + k, () => { giveCos(k); const was = pre; pre = copy(S.boat.liv); if (k === 'logo' && was && flagOf(was).code === 'LOGO') pre.flag = was.flag; PAINTPRE = pre; if (typeof DOCK !== 'undefined'){ DOCK.render(); DOCK.redraw(); } });
      return true; }
    if (a === 'pntgo'){
      if (b.status !== 'port') return false; const s = pre.hull || 'orig', free = !(b.liv && b.liv.hull) || (HULLPAL.find(x => x[0] === s) || [])[4] === 'ach', zc = zoneCost(b), cost = (s !== cur(b) && !free ? price(b) : 0) + zc; if (cost > spendable()) return false;
      const was = cur(b), sp0 = spNow(b.liv); if (cost) book('verft', -cost, 'Maling', 'Paint');
      apply(b); if (spNow(b.liv) != null && spNow(b.liv) !== sp0 && !spWorn(b.liv).ended && typeof cloudEv === 'function') cloudEv('sp_look', {pl:spNow(b.liv)}); pre = copy(b.liv); PAINTPRE = pre;
      if (s !== was){ const e = HULLPAL.find(x => x[0] === s);
        log((S.boatName || 'Båten') + ' er malt ' + (s === 'orig' ? 'tilbake i originalfargen' : e[1].toLowerCase()) + (cost ? ' for ' + fmt(cost) + ' kr' : '') + '.',
          (S.boatName || 'The boat') + ' is painted ' + (s === 'orig' ? 'back in her original colour' : e[2].toLowerCase()) + (cost ? ' for NOK ' + fmt(cost) : '') + '.'); }
      else if (zc) log((S.boatName || 'Båten') + ' er malt' + (cost ? ' for ' + fmt(cost) + ' kr' : '') + '.', (S.boatName || 'The boat') + ' is painted' + (cost ? ' for NOK ' + fmt(cost) : '') + '.');
      else log((S.boatName || 'Båten') + ' har fått ny maling.', (S.boatName || 'The boat') + ' has new paint.');
      return true;
    }
    return false;
  }
  // a picture chosen for the logo: made 256 × 256 (contained, the rest clear) and small enough to share (WebP, else PNG; about 45 kB at
  // most as text), then tried on the boat like the rest
  function upload(file){
    if (!file || !/^image\//.test(file.type)) return; const fr = new FileReader();
    fr.onload = () => { const im = new Image(); im.onload = () => { const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d'), k = Math.min(256 / im.naturalWidth, 256 / im.naturalHeight), w = im.naturalWidth * k, h = im.naturalHeight * k;
        g.drawImage(im, (256 - w) / 2, (256 - h) / 2, w, h); let url = cv.toDataURL('image/webp', 0.85); if (!/^data:image\/webp/.test(url) || url.length > 58000) url = cv.toDataURL('image/webp', 0.6);
        if (!/^data:image\/webp/.test(url)) url = cv.toDataURL('image/png'); if (url.length > 58000){ cv.width = cv.height = 160; cv.getContext('2d').drawImage(im, 0, 0, 160, 160); url = cv.toDataURL('image/png'); }
        if (url.length > 58000){ toast(L('Bildet er for stort. Prøv et enklere bilde.', 'The picture is too big. Try a simpler one.')); return; }
        if (!pre) pre = copy(S.boat.liv); pre.logo = {kind:'u', img:url}; delete pre.sp; delete pre.spd; PAINTPRE = pre; if (typeof DOCK !== 'undefined') DOCK.redraw(); };
      im.src = fr.result; };
    fr.readAsDataURL(file);
  }
  if (typeof document !== 'undefined') document.addEventListener('change', e => { if (e.target && e.target.id === 'pntLogoFile') upload(e.target.files && e.target.files[0]); });
  return {page, act, live, price, owned, DNAME, nok};
})();
// the company's logo is set (yours once bought): a picture goes to the shared world first (logo_put; one per player, the admin may take
// it away), without the cloud (the artifact, the tests) it stays on this device
async function logoSet(L){
  if (!L){ S.logo = null; return; }
  if (L.kind === 'u' && typeof CLOUD !== 'undefined' && CLOUD.on && CLOUD.user && !(typeof isGuest === 'function' && isGuest())){
    try { const v = await cloudRpc('logo_put', {img:L.img}); L = Object.assign({}, L, {ver:+v || 1}); }
    catch (e){ toast(S.lang === 'en' ? 'The picture could not be put up just now. Try again later.' : 'Bildet kunne ikke legges ut akkurat nå. Prøv igjen senere.'); return; } }
  S.logo = L; save();
}
// on start: a picture the admin has taken away is gone from the boats, and the player is told why (the logo is still theirs)
async function logoCheck(){
  if (!S.logo || S.logo.kind !== 'u' || typeof CLOUD === 'undefined' || !CLOUD.on || !CLOUD.user) return;
  let r = null; try { r = await cloudRpc('logo_mine', {}); } catch (e){ return; }
  if (r && r.removed){ S.logo = null; if (S.boat.liv && S.boat.liv.flag && S.boat.liv.flag.c === 'LOGO') S.boat.liv.flag = {c:'NO', s:'rekt'};
    msg('Malerverkstedet', 'Logoen din er tatt bort' + (r.reason ? ': ' + r.reason : '.') + ' Du kan laste opp et nytt bilde i Malerverkstedet uten å betale igjen.', 'Your logo has been taken away' + (r.reason ? ': ' + r.reason : '.') + ' You can upload a new picture in the paint shop without paying again.'); save(); }
}
// The paid designs are the account's entitlements on the server and nothing else (HS4, 11.11.2026, docs/planer/haill-saldo.md): the
// save's own list (S.cos) is written over with them at every claim (ui/10i-shop.js srvApply, shop_state's owned), so a design written
// into the save is gone. Where there is no cloud the list is the game's own, as before. (What is earned in the game, the hull colour
// of chapter 3, is not here: it stays in the save. Paint already on a boat is only seen on this device: the others see what the
// account owns, Ø6 funn 5)
function cosSrv(owned){
  const c = {}; for (const id of owned || []) if (typeof id === 'string' && id.slice(0, 4) === 'des_' && COS.includes(id.slice(4))) c[id.slice(4)] = 1;
  S.cos = c;
}
// a design is yours (the shop's grant, ui/10i-shop.js shopGive, or a test): on every boat from now on, and on this one at once if it was
// being tried when it was bought
function giveCos(k){
  if (typeof CLOUD !== 'undefined' && CLOUD.on && Array.isArray(CLOUD.owned) && COS.includes(k) && !CLOUD.owned.includes('des_' + k)) CLOUD.owned.push('des_' + k);   // (the account's own list too, until the server is asked again)
  if (!COS.includes(k)) return null; S.cos = Object.assign({}, S.cos, {[k]:1});
  const want = S.cosWant && S.cosWant[k], b = S.boat; if (S.cosWant) delete S.cosWant[k];
  if (want && k === 'reg') regSet(want);
  else if (k === 'logo' && want){ logoSet(want); const lf = S.cosWant && S.cosWant.logoFlag; if (lf){ b.liv = Object.assign({}, b.liv, {flag:lf}); delete S.cosWant.logoFlag; } }
  else if (want && k === 'navn'){ const n = nameStyle(want); b.liv = Object.assign({}, b.liv); delete b.liv.nf; delete b.liv.nc; if (n.f !== 'b') b.liv.nf = n.f; if (n.c !== 'auto') b.liv.nc = n.c; }
  else if (want && k === 'flagg' && want.c){ b.liv = Object.assign({}, b.liv, {flag:{c:want.c, s:want.s || 'rekt'}}); }
  else if (want && designFits(b.type, k)){ b.liv = Object.assign({}, b.liv); b.liv.d = Object.assign({}, b.liv.d, {[k]:want}); }
  const N = PAINT.DNAME[k]; log('Du har nå «' + N[0] + '» i Malerverkstedet.', 'You now have «' + N[1] + '» in the paint shop.');
  return S.lang === 'en' ? N[1] : N[0];
}
// a number of one's own in the boat's registration mark, set at once. Two players may wear the same (Jonas 07.11.2026: «om du betaler
// penger for registreringsnummeret så skal du få ha hva du vil, det er jo egentlig bare kosmetisk»), so the shared world is not asked:
// reg_claim (20261007100000_designs.sql) said «too many» for good after ten numbers and was asked only after the payment. Only a real
// vessel's number is refused (regUsed, before this is called)
function regSet(n){
  const b = S.boat, r = regOf(b); if (!r) return false; const mark = r.f + '-' + n + '-' + r.k;
  b.reg = {f:r.f, n, k:r.k}; log((S.boatName || 'Båten') + ' har fått registreringsmerket ' + mark + '.', (S.boatName || 'The boat') + ' now carries the registration mark ' + mark + '.');
  save(); if (typeof DOCK !== 'undefined') DOCK.render(); return true;
}
