  const tradeIn = () => mbValue(curVessel()) - (tiKeepOn() ? mbLicKr(curVessel()) : 0);   // (KM4: without the second quota, and without the right when it is kept; 13c-megler.js)
  // what a purchase costs (deal() in core/03-simulation.js): the trade-in pays off the loans first, then the bank and Innovasjon Norge
  const whyText = x => x.why === 'notes' ? L('Banken vil se tre sluttsedler først.', 'The bank wants to see three landing notes first.') : x.why === 'eq' ? L('For lite egenkapital.', 'Too little equity.') : x.why === 'cap' ? L('Banken låner ikke mer: all gjeld skal ligge innenfor 80 % av verdien på flåten.', 'The bank lends no more: all debt has to stay within 80% of the fleet\'s value.') : '';
  // (a trade-in worth more than the new boat: what she gets back, not a minus, 02.12.2026)
  const payNote = (x, no, en, loanNo, loanEn) => '<p class="ph-note">' + L(no, en) + (x.cost >= 0 ? kr(x.cost) : L('du får ', 'you get ') + kr(-x.cost)) + (x.payoff ? ' · ' + L('innbyttet innfrir først ', 'the trade-in first pays off ') + kr(x.payoff) + L(' av gjelda', ' of the debt') : '') +
    (x.loanNeed ? ' · ' + L(loanNo || 'lån ', loanEn || 'loan ') + kr(x.bankL) + (x.inL > 0 && x.inn ? ' + Kystfondet ' + kr(x.inL) : '') + ', ' + L('egenkapital ', 'equity ') + kr(x.eqNeed) : '') + '</p>';   // (why not is the box's under the button, whyBox, steg 151: it stood here too, in other words)
  // what the yard says of a hull: on another coast without the sentence on Norway's closed group
  const vDesc = V => kvNorsk() ? V.desc[S.lang] : V.desc[S.lang].replace(/ [^.]*(?:lukket gruppe|closed-group)[^.]*\./, '');
  const accessText = v => { const lic = vget(v, 'lic'); return !kvNorsk() ? L('etter reglene på denne kysten', 'by the rules of this coast') : lic ? rmTerm('closed', true) + L(', kvoterett ', ', quota right ') + lic.hl : v.id === openVesselId() ? rmTerm('open', true) + L(', når du selv er om bord', ', when you are aboard yourself') : L('ingen kvote: torsk, hyse og sei bare som bifangst', 'no quota: cod, haddock and saithe only as bycatch'); };
  // ---- the boat purchase confirmed (28.11.2026, Jonas: «Vi må heller fikse grunnen til at spillere kjøper feil båt og ønsker
  // refunderinger»; Aron was refused one boat for equity and bought another for 13 mill. kr two minutes later, with one tap). The first
  // tap on a boat's buy button asks: the button reads «Bekreft kjøp · kr», and over it what the purchase does to the money (the loans, the
  // monthly payment after it, the equity) and where she may not fish, and that it cannot be undone. The second tap within BOAT_CONFIRM_MS
  // buys (14-act.js buy, buylic; 13c-megler.js mgbuy). key: one per button, so the other buttons on the sheet are not confirmed by it
  const BOAT_CONFIRM_MS = 30000;
  // how much of one's own money goes into a boat purchase (18.12.2026, code- on Discord; a slider at Jonas's word the same day): 1 all one
  // has (the default, as before), 0 the least the bank asks, between them in thousandths of the span (deal's pick). Chosen in the box over
  // the button, back to 1 after a purchase (14-act.js buy, buylic)
  let ownPick = 1;
  // the slider and what it leaves: what goes in, the loan, and what stands in the account and the savings after (finance's order: the loan
  // to the account, the account pays, the savings what it lacks). While it is dragged only the figures change (ownPickLive below); let go,
  // the hidden button sends ownpick and the box is drawn again with the monthly payment; − and + move a tenth of the span
  const ownLeft = own => { let cash = S.cash - own, sp = bankS().spare; if (cash < 0 && sp > 0){ const m = Math.min(-cash, sp); sp -= m; cash += m; } return [Math.round(cash), Math.round(sp)]; };
  function ownPickRow(x){
    if (!(x.ownMax - x.ownMin >= 1000)) return '';
    const v = Math.round(ownPick * 1000), [cash, sp] = ownLeft(x.own), step = d => Math.round(Math.min(1, Math.max(0, ownPick + d)) * 1000) / 1000;
    return '<li data-ownpick="1"><div class="ph-mix"><label for="ownPickR">' + L('Hvor mye betaler du selv?', 'How much do you pay yourself?') + '<small>' + L('Fra ' + kr(x.ownMin) + ' (det banken krever) til ' + kr(x.ownMax) + ' (alt du kan)', 'From ' + kr(x.ownMin) + ' (what the bank asks) to ' + kr(x.ownMax) + ' (all you can)') + '</small></label>' +
      '<div class="range step2"><button class="sb" data-pa="ownpick" data-v="' + step(-0.1) + '" aria-label="' + L('Mindre', 'Less') + '">−</button><input id="ownPickR" type="range" min="0" max="1000" step="1" value="' + v + '" data-omin="' + Math.round(x.ownMin) + '" data-omax="' + Math.round(x.ownMax) + '" data-cost="' + Math.round(x.cost) + '"><button class="sb" data-pa="ownpick" data-v="' + step(0.1) + '" aria-label="' + L('Mer', 'More') + '">+</button></div></div>' +
      '<button hidden data-pa="ownpick" data-ownset="1" data-v="' + ownPick + '"></button>' +
      L('Du betaler <b data-op="own">' + kr(x.own) + '</b> selv og låner <b data-op="loan">' + kr(x.loanNeed) + '</b>. Igjen etter kjøpet: <span data-op="cash">' + kr(cash) + '</span> på kontoen og <span data-op="sp">' + kr(sp) + '</span> på sparekontoen. Mer lån gir høyere terminbeløp; lånet kan betales ned i Bank når du vil.',
        'You pay <b data-op="own">' + kr(x.own) + '</b> yourself and borrow <b data-op="loan">' + kr(x.loanNeed) + '</b>. Left after the purchase: <span data-op="cash">' + kr(cash) + '</span> in the account and <span data-op="sp">' + kr(sp) + '</span> in the savings. More loan means a higher monthly payment; the loan can be paid down in Bank whenever you like.') + '</li>';
  }
  // the figures while the slider moves (the same rounding as deal: whole thousands between the ends), and the choice sent when it is let go
  function ownPickLive(e){
    const r = e.target; if (!r || r.id !== 'ownPickR') return; const li = r.closest('[data-ownpick]'); if (!li) return;
    const p = +r.value / 1000, lo = +r.dataset.omin, hi = +r.dataset.omax, own = p <= 0 ? lo : p >= 1 ? hi : Math.min(hi, Math.max(lo, Math.round((lo + p * (hi - lo)) / 1000) * 1000)), [cash, sp] = ownLeft(own);
    const put = (k, t) => { const el = li.querySelector('[data-op=' + k + ']'); if (el) el.textContent = t; };
    put('own', kr(own)); put('loan', kr(Math.max(0, +r.dataset.cost - own))); put('cash', kr(cash)); put('sp', kr(sp));
    if (e.type === 'change'){ const b = li.querySelector('[data-ownset]'); if (b){ b.dataset.v = String(p); b.click(); } }
  }
  document.addEventListener('input', ownPickLive, true); document.addEventListener('change', ownPickLive, true);
  const boatPendOn = key => !!(shopPend && shopPend.k === key && Date.now() - shopPend.t <= BOAT_CONFIRM_MS);
  // the monthly payment once the purchase is done: the bank's loan (what is left after the trade-in paid down, plus the new) over the
  // purchase's years, Kystfondet's over 10 (takeLoan: the payment is the annuity of the whole balance over the new term)
  const annuity = (bal, rate, n) => bal > 0 ? Math.round(bal * rate / 12 / (1 - Math.pow(1 + rate / 12, -n))) : 0;
  function boatMonthly(x, months){
    let p = x.payoff || 0; const b0 = S.loan ? S.loan.bal : 0, i0 = S.loanIN ? S.loanIN.bal : 0, pb = Math.min(b0, p); p -= pb; const pi = Math.min(i0, p);
    // (a loan that gets nothing new keeps its payment: payDown does not work it out again, only takeLoan does)
    const bank = x.bankL > 0 ? annuity(b0 - pb + x.bankL, LOANS.loan.rate, months) : b0 - pb > 0.5 ? S.loan.pay : 0, inL = x.inn ? x.inL || 0 : 0;
    return bank + (inL > 0 ? annuity(i0 - pi + inL, LOANS.loanIN.rate, 120) : i0 - pi > 0.5 ? S.loanIN.pay : 0);
  }
  // the box over the button while it asks: the money and the water, then «cannot be undone»
  const noAccLi = offer => { const R = offer ? buyRes(offer) : null; if (!R || !R.after || R.after.acc !== 'none' || R.after.hav) return '';
    return '<li data-noacc="1"><b>' + L('Hun får ingen kvote', 'She gets no quota') + '</b>' + L(': torsk, hyse og sei kan bare være bifangst, høyst ' + Math.round(BYCATCH.share * 100) + ' % av hver levering og ' + fmt(BYCATCH.cod / 1000, 0) + ' t torsk i året. Hun kan fiske arter uten kvote, som lange og brosme, og ta turoppdrag' + (offer.keep ? ', eller få kvote ved å sette den ledige hjemmelen din på henne (Rederi)' : ', eller få kvote med en kvoterett (hjemmel) kjøpt i Kvotemarkedet') + '. Bytter du henne inn igjen, får du 70 % av prisen.', ': cod, haddock and saithe can only be bycatch, at most ' + Math.round(BYCATCH.share * 100) + '% of each landing and ' + fmt(BYCATCH.cod / 1000, 0) + ' t of cod a year. She can fish species without a quota, such as ling and tusk, and take charter trips' + (offer.keep ? ', or get a quota by putting your free right on her (Company)' : ', or get one with a quota right bought in the quota market') + '. Traded in again, she gives back 70% of the price.') + '</li>'; };
  // offer (buyRes): a boat with no quota after the purchase says so here, what she earns on and what a trade-in gives back (14.12.2026,
  // Ecv on Discord: «kjøpte stor båt uten kvote»; the card «Dette endrer seg» said it, but not over the button)
  // (steg 326) where she is handed over, when this small yard does not take her
  const yardTo = type => { const at = S.boat.status === 'port' && S.boat.port, id = at ? yardFor(type, at) : at; if (id === at) return ''; const q = portById(id);
    return '<li>' + L('Småbåtverftet her tar båter opp til ' + YARD_SMALL + ' m. Hun leveres ved ' + q.name + ', ' + fmt(dist(q.p, portById(at).p) / NM, 0) + ' nm herfra.', 'The small yard here takes boats up to ' + YARD_SMALL + ' m. She is handed over at ' + q.name + ', ' + fmt(dist(q.p, portById(at).p) / NM, 0) + ' nm from here.') + '</li>'; };
  function boatConfirmBox(x, type, months, offer){
    const V = VESSELS[type] || {}, area = typeof lenArea === 'function' ? lenArea(V.len || 0) : [], m = x.loanNeed ? boatMonthly(x, months) : 0;
    return '<div class="ph-card chg chg-bad" data-boatconfirm="' + type + '"><h4>' + L('Før du kjøper', 'Before you buy') + '</h4><ul class="ph-list">' +
      // (a trade-in worth more than the new boat: what she gets, not «Du betaler −5 150 000 kr», 02.12.2026)
      '<li>' + (x.cost >= 0 ? L('Du betaler ', 'You pay ') + kr(x.cost) : L('Du får ', 'You get ') + kr(-x.cost) + L(' i mellomlegg', ' back')) + (x.payoff ? L(' (innbyttet innfrir først ' + kr(x.payoff) + ' av gjelda di)', ' (the trade-in first pays off ' + kr(x.payoff) + ' of your debt)') : '') + '.</li>' +
      (x.loanNeed ? '<li>' + L('Lån: ', 'Loans: ') + kr(x.bankL) + L(' fra Kystbanken', ' from Kystbanken') + (x.inn && x.inL > 0 ? L(' og ' + kr(x.inL) + ' fra Kystfondet', ' and ' + kr(x.inL) + ' from Kystfondet') : '') + '. ' + L('Terminbeløp etter kjøpet: om lag ' + kr(m) + ' i måneden.', 'Monthly payment after the purchase: about ' + kr(m) + '.') + '</li>' + ownPickRow(x) : ownPickRow(x) + '<li>' + (x.cost >= 0 ? L('Ingen lån: du betaler alt selv.', 'No loans: you pay it all yourself.') : L('Ingen lån.', 'No loans.')) + '</li>') +
      (x.inn && x.inL > 0 ? '<li>' + L('Toppfinansieringen fra Kystfondet gis bare én gang, på den første båten med egen kvote. Den brukes nå.', 'Kystfondet\'s top-up is given once only, on the first boat with a quota of your own. It is used now.') + '</li>' : '') +
      area.map(a => '<li>' + L(a.no, a.en) + ' <span class="ph-note">(' + a.ref + ')</span></li>').join('') +
      // (02.12.2026) on a trade-in, the reels she has no room for go ashore and are paid back (switchVessel)
      ((x.tiNet + x.payoff) > 0 && reelsOver(type) > 0 ? '<li>' + L('Den nye båten har plass til ' + (V.jukseMax || 0) + ' juksamaskiner. ' + reelsOver(type) + ' tas i land og betales tilbake med ' + kr(equipKr('jukse') * reelsOver(type)) + '.', 'The new boat has room for ' + (V.jukseMax || 0) + ' jigging reels. ' + reelsOver(type) + ' go ashore and are paid back with ' + kr(equipKr('jukse') * reelsOver(type)) + '.') + '</li>' : '') +
      noAccLi(offer) + yardTo(type) +
      '<li><b>' + L('Kjøpet kan ikke angres.', 'The purchase cannot be undone.') + '</b></li></ul></div>';
  }
  // a boat's buy button: the first tap asks (the box over it and «Bekreft kjøp · kr»), the second buys
  function boatBtn(key, attrs, label, x, type, months, cls, dis, offer){
    const on = !dis && boatPendOn(key);
    return (on ? boatConfirmBox(x, type, months, offer) : '') + '<button class="ph-btn' + (on ? ' p' : cls || '') + '" ' + attrs + ' data-bk="' + key + '"' + (dis ? ' disabled' : '') + '>' + (on ? L('Bekreft kjøp · ', 'Confirm purchase · ') + (x.cost >= 0 ? kr(x.cost) : L('du får ', 'you get ') + kr(-x.cost)) : label) + '</button>';
  }
  // why the bank says too little equity, in figures (the same sum as deal() in core/03-simulation.js): the share of the price it asks,
  // what the trade-in counts for once it has paid off the debt, what you have in the account and the savings, and the top-up
  function eqDetail(x, price, ti){
    if (x.why === 'cap') return capDetail(x, price, ti);
    if (x.why !== 'eq') return '';
    const have = Math.max(0, S.cash) + bankS().spare, pct = Math.round((x.inn ? 0.2 - INN : 0.2) * 100), used = !x.inn && S.inUsed;
    return '<p class="ph-note" data-eqdetail="1">' + L('Slik er det regnet: banken vil ha ' + pct + ' % av prisen (' + kr(price * pct / 100) + ') i egenkapital.', 'How it is counted: the bank wants ' + pct + '% of the price (' + kr(price * pct / 100) + ') in equity.') +
      (ti ? ' ' + (x.payoff ? L('Innbyttet er verdt ' + kr(ti) + ', men går først til å innfri ' + kr(x.payoff) + ' av gjelda di, så det teller ' + kr(x.tiNet) + '.', 'The trade-in is worth ' + kr(ti) + ', but first pays off ' + kr(x.payoff) + ' of your debt, so it counts ' + kr(x.tiNet) + '.') : L('Innbyttet teller ' + kr(x.tiNet) + '.', 'The trade-in counts ' + kr(x.tiNet) + '.')) : '') +
      ' ' + L('Du trenger ' + kr(x.eqMin) + ' (egenkapitalen og 5 000 kr som blir stående på kontoen) og har ' + kr(have) + ' i kassa og på sparekontoen (skattekontoen teller ikke).', 'You need ' + kr(x.eqMin) + ' (the equity and 5 000 kr left in the account) and have ' + kr(have) + ' in the account and the savings (the tax account does not count).') +
      (used ? ' ' + L('Toppfinansieringen fra Kystfondet er brukt: den gis bare på den første båten med egen kvote.', 'Kystfondet\'s top-up is used: it is given only on the first boat with a quota of your own.') :
        !x.inn && S.fleet.some(v => vget(v, 'lic')) ? ' ' + L('Toppfinansieringen fra Kystfondet gis bare på den første båten med egen kvote, og rederiet har alt en.', 'Kystfondet\'s top-up is given only on the first boat with a quota of your own, and the company has one already.') : '') + '</p>';
  }
  // why the bank says it lends no more, in figures (01.12.2026, Julian on Discord; the same sum as deal()): the fleet with the new boat and
  // without the trade-in, 80 % of it (and Kystfondet's top-up), the debt the purchase would leave, and what is missing: the more money in
  // the account it takes for deal() to say yes
  function capDetail(x, price, ti){
    const fv = S.fleet.reduce((a, v) => a + vesselValue(v), 0) - ti + price, top = x.inn ? price * INN : 0, lim = fv * 0.8 + top, after = debt() - x.payoff + x.loanNeed, miss = Math.max(0, Math.ceil(Math.min(after - lim, x.loanNeed - 5000) / 1000) * 1000);   // (the less of: what brings the debt under the limit, and what makes the loan needless, deal; the kontroll 01.12.2026: a debt over the limit already gave the sum of both)
    return '<p class="ph-note" data-capdetail="1">' + L('Slik er det regnet: med den nye båten' + (ti ? ' og uten innbyttet' : '') + ' er flåten verdt ' + kr(fv) + '. Banken lar all gjeld være høyst 80 % av det, ' + kr(fv * 0.8) + (top ? ', og Kystfondet kan legge til ' + kr(top) : '') + '. Etter kjøpet ville gjelda vært ' + kr(after) + '.', 'How it is counted: with the new boat' + (ti ? ' and without the trade-in' : '') + ' the fleet is worth ' + kr(fv) + '. The bank keeps all debt within 80 % of that, ' + kr(fv * 0.8) + (top ? ', and Kystfondet can add ' + kr(top) : '') + '. After the purchase the debt would be ' + kr(after) + '.') +
      (miss ? ' ' + L('Du mangler ' + kr(miss) + ': ha så mye mer på kontoen eller sparekontoen, bytt inn en båt, eller velg en rimeligere båt. (Å betale ned lånet med pengene du har, hjelper ikke her: da trenger kjøpet like mye mer lån.)', 'You are ' + kr(miss) + ' short: have that much more in the account or the savings, trade in a boat, or choose a cheaper one. (Paying down the loan with the money you have does not help here: the purchase then needs as much more loan.)') : '') + '</p>';
  }
  // ---- «Dette endrer seg» (steg 151, K3 of docs/planer/regler-i-klartekst.md): what a purchase changes, from rmBuy (core/03l-room.js),
  // over the button that makes it. The group, this year's cod before and after with what the seller has fished, who may fish on the
  // quota, whether it can be stopped, and the boat that loses her place in the open group. The yard, the broker and the quota market
  // draw the same card. The words are rmTerm's: the plain one first, the trade's in brackets the first time on the card
  function buyRes(offer){ try { return rmBuy(offer); } catch (e){ return null; } }
  // foot: the price and the button it belongs to, inside the card (Gemini 25.11.2026: two cards and two buttons, and which button was whose
  // was not plain); without a card the foot stands alone
  function buyCard(offer, head, foot){
    const R = buyRes(offer); if (!R || !R.after) return foot || '';
    const t1 = kg => fmt(kg / 1000, 1) + ' t', seen = {}, tm = k => { const f = !seen[k]; seen[k] = 1; return rmTerm(k, f); };
    const grp = a => a.hav ? L('havtillatelse', 'ocean permit') : a.acc === 'open' ? tm('open') : a.acc === 'lukket' ? tm('closed') : L('ingen kvote', 'no quota');
    const cod = (a, seller) => a.hav ? L('etter tillatelsen', 'by the permit') : a.acc === 'none' ? L('bare bifangst: høyst 10 % av hver levering og 2 t i året', 'bycatch only: at most 10% of each landing and 2 t a year') : !isFinite(a.limit) ? L('fritt fiske nå', 'free fishing now')
      : t1(a.left) + L(' igjen av ', ' left of ') + t1(a.limit) + (seller > 0.5 ? L(' (selgeren har fisket ' + t1(seller) + ')', ' (the seller has fished ' + t1(seller) + ')') : '');
    const who = a => a.acc === 'none' ? '–' : a.acc === 'open' ? L('bare når du er om bord', 'only with you aboard') : L('båten, også med leid skipper', 'the boat, with a hired skipper too');
    const stop = a => a.acc === 'none' || a.hav ? '–' : a.acc === 'open' ? L('ja, når felleskvoten er fisket', 'yes, when the shared quota is fished') : L('nei', 'no');
    const N = R.now, A = R.after, rows = [[L('Kvote', 'Quota'), grp], [L('Torsk i år', 'Cod this year'), (a, s) => cod(a, s)], [L('Hvem kan fiske på den', 'Who may fish on it'), who], [L('Kan stoppes i år', 'Can be stopped this year'), stop]];
    const gone = !!R.lost && A.acc !== 'lukket', takes = A.acc === 'none', h = ['<div class="ph-card chg' + (takes || gone ? ' chg-bad' : '') + '" data-chg="' + A.acc + '"><h4>' + (head || L('Dette endrer seg', 'This changes')) + '</h4>'];
    if (takes) h.push('<p class="chg-warn"><b>' + L('Uten ' + tm('right') + ' kan hun bare ta torsk, hyse og sei som bifangst: høyst 10 % av hver levering. Resten får du bare 20 % for.', 'Without a ' + tm('right') + ' she can only take cod, haddock and saithe as bycatch: at most 10% of each landing. For the rest you get only 20%.') + '</b></p>');
    h.push('<table class="tbl chgt"><thead><tr><th></th>' + (N ? '<th>' + L('Nå', 'Now') + '</th>' : '') + '<th>' + (N ? L('Etter kjøpet', 'After the purchase') : L('Den nye båten', 'The new boat')) + '</th></tr></thead><tbody>' +
      rows.map(([lbl, f]) => '<tr><td>' + lbl + '</td>' + (N ? '<td>' + f(N, 0) + '</td>' : '') + '<td>' + f(A, R.seller || 0) + '</td></tr>').join('') +
      // (28.11.2026: where she may not fish, by her length, lenArea in core/03e-rules.js; Julian's 21 m boat could not fish inside the fjord lines)
      (() => { const ln = N ? (VESSELS[offer.v ? vget(offer.v, 'boat').type : S.boat.type] || {}).len || 0 : 0, la = offer.type ? (VESSELS[offer.type] || {}).len || 0 : offer.v ? (VESSELS[vget(offer.v, 'boat').type] || {}).len || 0 : 0, an = lenArea(ln), aa = lenArea(la);
        if (!an.length && !aa.length) return ''; const txt = a => a.length ? a.map(x => L(x.no, x.en)).join(' ') : L('ingen grenser etter lengden', 'no limits by her length');
        return '<tr data-area="' + aa.length + '"><td>' + L('Hvor hun ikke kan fiske', 'Where she may not fish') + '</td>' + (N ? '<td>' + txt(an) + '</td>' : '') + '<td' + (aa.length && !an.length ? ' class="chg-warn"' : '') + '>' + txt(aa) + '</td></tr>'; })() +
      '</tbody></table>');
    if (gone) h.push('<p class="chg-warn"><b>' + L('«' + S.boatName + '» har ' + tm('right') + ', og den følger innbyttebåten.', 'The «' + S.boatName + '» has a ' + tm('right') + ', and it goes with the boat traded in.') + '</b>' + (!mbMoveWhy({v:curVessel()}, {free:true}) ? L(' Velg «Behold som ledig hjemmel» over (kvoteretten blir i rederiet uten båt) hvis du vil ha den med videre.', ' Choose «Keep as a free right» above if you want to keep it.') : '') + '</p>');
    if (R.loses){ const o = vesselById(R.loses), nm = o ? vget(o, 'boatName') : ''; h.push('<p class="chg-warn" data-loses="' + R.loses + '">' + L('«' + nm + '» mister plassen på ' + tm('open') + ': et rederi med egen kvote kan ikke ha en båt der. Hun kan fortsatt fiske kveite, krabbe og annet enn torsk, hyse og sei.', 'The «' + nm + '» loses her place on ' + tm('open') + ': a company with a quota of its own can have no boat there. She can still fish halibut, crab and anything but cod, haddock and saithe.') + '</p>'); }
    return h.join('') + (foot || '') + '</div>';
  }
  // a purchase that takes the quota from the boat traded in is not the sheet's main button (the red card and a bright button pulled two ways)
  const buyBad = offer => { const R = buyRes(offer); return !!(R && R.after && (R.after.acc === 'none' || (R.lost && R.after.acc !== 'lukket'))); };
  // the question before a purchase that takes access from the boat traded in: she had a quota and has none after, or her right goes with
  // the old boat and no new one comes. null when there is nothing to ask
  function buyAsk(offer){
    const R = buyRes(offer); if (!R || !R.after || !R.now) return null;
    if (R.after.acc === 'none' && R.now.acc !== 'none') return L('Etter dette kjøpet har «' + S.boatName + '» ingen kvote: torsk, hyse og sei kan bare være bifangst, høyst 10 % av hver levering. Kjøpe likevel?', 'After this purchase the «' + S.boatName + '» has no quota: cod, haddock and saithe can only be bycatch, at most 10% of each landing. Buy anyway?');
    if (R.lost && R.after.acc !== 'lukket') return L('Kvoteretten (hjemmelen) på «' + S.boatName + '» følger innbyttebåten og er borte etter kjøpet. Kjøpe likevel?', 'The quota right on the «' + S.boatName + '» goes with the boat traded in and is gone after the purchase. Buy anyway?');
    return null;
  }
  // why a grey button is grey (rmWhy): the sentence, how to mend it with the way there, and the law behind it for the one who asks
  const WHY_SEEN = new Set();
  function whyBox(code, ctx){
    const W = code ? rmWhy(code, ctx) : null; if (!W) return '';
    // (for the funnel, K5: which reasons the players meet, once a code a session; never who or what boat)
    if (!WHY_SEEN.has(code)){ WHY_SEEN.add(code); if (typeof cloudEv === 'function') try { cloudEv('why_shown', {code}); } catch (e){} }
    return '<div class="whybox" data-why="' + code + '"><p><b>' + L(W.t[0], W.t[1]) + '</b>' + (W.fix ? ' ' + L(W.fix[0], W.fix[1]) : '') + '</p>' +
      (W.app ? '<button class="ph-btn alt" data-pa="open" data-a="' + W.app + '"' + (W.sub ? ' data-s="' + W.sub + '"' : '') + '>' + (W.app === 'bank' ? L('Til banken', 'To the bank') : W.app === 'kvote' ? L('Se papirene', 'See the papers') : L('Åpne', 'Open')) + '</button>' : '') +
      (W.law ? '<details class="whylaw"><summary>' + L('Loven bak', 'The law behind') + '</summary><p>' + W.law + '</p></details>' : '') + '</div>';
  }
  // the same sentence as one line, for the places that have a line and no room for a box (a chip's small text, a button's data-why): the
  // quota market's and the broker's own words stood there, so the same reason read differently from place to place. null for a word
  // rmWhy has not, or one whose figures the caller does not have (the length rule keeps the callers' own line with the length in it)
  function whyLine(code){ if (/\.len$/.test(code)) return null; const W = rmWhy(code, {n:Math.min((S.fm || {}).n || 0, BLADB.days), of:BLADB.days, boat:S.boatName}); return W ? L(W.t[0], W.t[1]) + (W.fix ? ' ' + L(W.fix[0], W.fix[1]) : '') : null; }
  // the yard's buttons: the first thing in the way, as rmWhy's word
  const yardWhy = (x, ti) => !atKind('verft') ? 'yard' : S.order ? 'order' : ti && tiLocked(curVessel()) ? 'sale' : ti && tiHoldWhy() ? 'hold' : !x.ok ? (x.why || 'cash') : null;
  const yardCtx = x => ({n:(S.sales || []).length, need:kr(x.eqMin), boat:S.boatName});
  // why the boat you follow cannot be traded in now, or null (steg 148b, T2): what is in her hold does not go with her to the new boat. Before,
  // the catch followed the trade-in and was landed on the new boat's access, more than the new hold takes when she is smaller. The same
  // rule as for a right that is moved or put out (mbMoveWhy, kmPutWhy). The sheets and the purchases (14-act.js buy, buylic) ask it
  const tiHoldWhy = () => (S.hold || []).some(x => x.kg > 0.5) ? L('Lever fangsten før du bytter inn «' + S.boatName + '». Det som ligger i rommet, følger ikke med til den nye båten.', 'Land the catch before you trade in the «' + S.boatName + '». What is in the hold does not go with you to the new boat.') : null;
  const tiLocked = v => !!(S.order && S.order.vid !== null && (S.order.vid || S.cur) === v.id) || !!mbSale(v);   // (or put out for sale at Kystmegleren, B1)
  // the ladder in «Neste mål»: the hand jig, the first jigging machine, blad B, the entry boat with a closed-group right, the next right
  // up (to the 14.99 m and 21 m coastal vessels with theirs), and the ocean fleet. The two next steps are shown. The ladder is the fleet's, not the boat you
  // follow: a step is passed when the fleet has reached it or a step above it (Jonas 07.11.2026: with an ocean vessel and two sjarks the
  // home screen still asked for the first jigging machine, which an ocean vessel cannot carry, and then for the old wooden snekke with
  // a right under 7 m). The hand jig and the jigging machine are for the first boat alone; with an ocean vessel in the fleet the ladder
  // is climbed, and «Neste mål» goes away once the company is an AS
  function goals(){
    const steps = [], F = S.fm || {n:0, kr:0}, cls = v => VESSELS[vget(v, 'boat').type].cls;
    const hav = S.fleet.some(v => cls(v) === 'hav'), past = S.fleet.length > 1 || S.fleet.some(v => cls(v) !== 'open' || vget(v, 'lic'));
    if (!past && !S.boat.gear) steps.push({n:L('Håndjuksa med pilk og markkroker', 'Hand jig with pilk and fly hooks'), need:PRICE.gear, a:'fiske'});
    if (!past && (BOAT.jukseMax || 0) > 0 && (S.equip.jukse || 0) < 1) steps.push({n:L('Første juksamaskin', 'First jigging machine'), need:equipKr('jukse'), a:'utstyrb'});   // (what the shop takes for a reel at the boat's tier, OPP2)
    if (kvNorsk() && !hav && !bladB()) steps.push({n:L('Blad B i fiskermanntallet', 'Blad B of the fishermen\'s register'), pc:Math.min(F.n / BLADB.days, F.kr / BLADB.kr, 1), a:'papers',
      txt:fmt(Math.min(F.n, BLADB.days), 0) + ' / ' + BLADB.days + L(' landingsdager med deg om bord · ', ' landing days with you aboard · ') + kr(Math.min(F.kr, BLADB.kr)) + ' / ' + kr(BLADB.kr)});
    const ids = LIC_OFFERS.map(O => O.id).filter((x, i, a) => a.indexOf(x) === i);   // the rights in order (several boats share h10)
    const top = Math.max(-1, ...S.fleet.map(v => vget(v, 'lic')).filter(Boolean).map(l => ids.indexOf(l.id))), O = LIC_OFFERS.find(x => x.id === ids[top + 1]);
    if (O && !hav && kvNorsk()){ const pr = VESSELS[O.ves].price + licValue(O), x = deal(pr, tradeIn(), innOK()); steps.push({n:O[S.lang], need:x.eqMin, bank:true, cap:x.why === 'cap', a:'fartoy', price:pr}); }
    // (a coast without Norway's rights, VK3 del b: the next boat up is the cheapest that is longer than the fleet's longest)
    if (!kvNorsk()){ const len = Math.max(...S.fleet.map(v => (VESSELS[vget(v, 'boat').type] || {}).len || 0)), c = Object.keys(VESSELS).filter(k => ['open', 'kyst'].includes(VESSELS[k].cls) && !VESSELS[k].lock && VESSELS[k].len > len).sort((a, b) => VESSELS[a].price - VESSELS[b].price)[0];
      if (c){ const x = deal(VESSELS[c].price, tradeIn()); steps.push({n:VESSELS[c].name[S.lang], need:x.eqMin, bank:true, cap:x.why === 'cap', a:'fartoy', price:VESSELS[c].price}); } }
    // (steg 148b, T7: the 14.99 m coastal vessel at her hull's price stood here as a step of its own. Without a right she may only take cod,
    // haddock and saithe as bycatch, so the ladder led a newcomer to a boat without access; the rights above reach her with h14)
    // the company (Jonas 09.10.2026): the Rederi app opens with it; after the boats, so the ladder comes first
    if (S.form !== 'AS') steps.push({n:L('Stift Rederi AS', 'Found a limited company'), need:TAX.as.capital + TAX.as.fee, a:'bank', txt:L('Et AS betaler 22 % av overskuddet og fører regnskap. Som ENK betaler du personskatt, som blir høyere når overskuddet vokser. Skattekortet i banken viser begge. Aksjekapital og gebyr: ', 'A company pays 22 % of the profit and keeps books. As ENK you pay personal tax, which grows with the profit. The tax card in the bank shows both. Share capital and fee: ') + kr(TAX.as.capital + TAX.as.fee)});
    // the ocean fleet: the cheapest ocean vessel that can be bought, hull and permit (havPrice, as the buy pays it), for the fleet. It
    // stood as «Havfiske, kommer når kartet utvides vestover» until the autoliner could be bought (Havsteget H2)
    if (!hav && kvNorsk()){ const H = S.t / 60, c = Object.keys(VESSELS).filter(k => VESSELS[k].cls === 'hav' && !VESSELS[k].lock).map(k => [k, typeof havPrice === 'function' ? havPrice(k, H) : VESSELS[k].price]).sort((a, b) => a[1] - b[1])[0];
      if (c){ const x = deal(c[1], 0); steps.push({n:VESSELS[c[0]].name[S.lang], need:x.eqMin, bank:true, cap:x.why === 'cap', a:'fartoy', price:c[1]}); } }
    // one tier between the boats (OPP4 of docs/planer/oppgraderinger.md): with one boat in the fleet, the cheapest tier not bought (the
    // knives and the gaff, the deck gear's tiers and the propeller: the ladders marked tier) that costs under a tenth of the next
    // boat in the ladder comes before her. The yard's rebuilds and the jigging machines are not tiers here
    if (S.fleet.length === 1){ const nb = steps.findIndex(x => x.price > 0), lim = nb >= 0 ? steps[nb].price / 10 : 0;
      const c = nb >= 0 && ladders().filter(x => x.tier && x.nx && !x.nx.busy && x.nx.kr < lim).sort((a, b) => a.nx.kr - b.nx.kr)[0];
      if (c) steps.splice(nb, 0, {n:c.nx.n + ' (' + L('trinn ', 'tier ') + c.nx.lv + ')', need:c.nx.kr, a:c.pg}); }
    return steps.slice(0, 2).map(x => Object.assign(x, {pc:x.pc != null ? x.pc : Math.min(x.cap ? 0.95 : 1, (x.bank ? eqCash() : Math.max(0, S.cash)) / Math.max(1, x.need))}));   // (cap, 01.12.2026: the equity is there, but the bank says the debt would be too large; the bar is not full)
  }
  function goalsCard(){
    const g = goals(); if (!g.length) return '';
    return '<div class="ph-card"><h4>' + L('Neste mål', 'Next goals') + '</h4>' + g.map(x => '<p style="margin:6px 0 2px"><b>' + x.n + '</b><br><small>' + (x.txt || (x.bank ? L('Egenkapital banken krever: ', 'Equity the bank wants: ') : L('Pris: ', 'Price: ')) + kr(x.need) + (x.bank && S.sales.length < 3 ? ' · ' + L('og tre sluttsedler', 'and three landing notes') : '') + (x.cap ? ' · ' + L('men gjelda ville blitt for stor', 'but the debt would be too large') : '')) + '</small></p><div class="qbar"><i style="width:' + (x.pc * 100).toFixed(1) + '%"></i></div>' +
      (x.a === 'papers' ? '<button class="ph-btn" data-pa="papers">' + L('Se papirene', 'See the papers') + '</button>' : x.lock || x.pc < 1 ? '' : x.a !== 'fartoy' ? '<button class="ph-btn" data-pa="open" data-a="' + x.a + '">' + (x.a === 'bank' ? L('Til banken', 'To the bank') : L('Til butikken', 'To the shop')) + '</button>' : '<button class="ph-btn" data-pa="sub" data-s="marked">' + L('Se markedet', 'See the market') + '</button>')).join('') + '</div>';
  }
  // ---- «Båten og utstyret» (OPP4 of docs/planer/oppgraderinger.md, 07.11.2026; Jonas: «én side for båten og utstyret»: «enig»): every
  // ladder of the boat you follow as one line, with dots (●●○: the step aboard of the steps there are; the first is what she has without
  // a purchase), what is aboard, and the next step with its price, where it is bought and what it does in the player's own numbers (kg an
  // hour at the table, minutes a tub or a net, knots, litres an hour). What does not suit the boat is not there (null); what is full has
  // all its dots filled. A ladder: {k, n, lv, max, cur, at:'butikk'|'verft', pg (the page it is bought on), tier, nx}; nx is the next
  // step {n, lv, kr, fx}, {busy} while it is being fitted or built, or null when full; tier marks the upgrades in tiers (OPP1–OPP3), which
  // «Neste mål» reads. The propeller (OPP3), the haulers' tiers, the line setter and the net chute (OPP2) are one entry each in LADDERS
  // (a tiered item in EQUIP gets its line from tierLad by itself)
  const pct = x => Math.round(x * 100) + ' %', fx1 = x => fmt(x, x < 10 ? 1 : 0);
  const busyOf = (kind, k) => (S.jobs || []).some(j => j.kind === kind && (k == null || j.k === k || j.u === k));
  // what a unit of passive gear takes to haul now (core/10-gear.js gopUnitMin): as if the boat hauled it here this minute, with the people
  // aboard, their strength and the cold. With nobody aboard who could, one person at full strength (live: false); pots need a hauler (NaN)
  // (once per kind for a drawing of the page: kitCard keeps them in HN while it draws)
  let HN = null;
  function haulNow(kind){
    if (HN && HN[kind]) return HN[kind];
    const r = haulNow0(kind); if (HN) HN[kind] = r; return r;
  }
  function haulNow0(kind){
    const b = S.boat, G = GEAR[kind], H = S.t / 60, hs = hsWork(b.pos, H), g = {kind, op:'haul', hooksPer:kind === 'line' ? LINE_KINDS.hyse.hooks : 0};
    if (kind === 'teine' && !hasHauler('teine')) return {m:NaN, live:false};
    const keep = [b.gop, b.status, b.deckStop]; let m = Infinity;
    try { b.gop = g; b.status = 'fishing'; b.deckStop = false; m = gopUnitMin(g, H, hs); } catch (e){ m = Infinity; } finally { [b.gop, b.status, b.deckStop] = keep; }
    if (isFinite(m)) return {m, live:true};
    return {m:(kind === 'line' ? G.haul * g.hooksPer : G.haul) * (hasHauler(kind) ? 1 : G.hand) * upgSum(kind === 'line' ? -hookX('haul') : 0) * (1 + coldPen(H, hs)), live:false};
  }
  const UNIT = {line:['min/stamp', 'min/tub'], garn:['min/garn', 'min/net'], teine:['min/teine', 'min/pot']};
  const unitTxt = (kind, m) => isFinite(m) ? fx1(m) + ' ' + L(UNIT[kind][0], UNIT[kind][1]) : L('kan ikke trekkes', 'cannot be hauled');
  // a tiered item (EQUIP tiers: the knives and the gaff, OPP1): the tier aboard, the next tier's price for this boat and its numbers
  function tierLad(k, pg, fxOf){
    const E = EQUIP[k]; if (!E || !E.tiers || !equipFits(k, S.boat.type)) return null;
    const lv = equipLv(k), T = E.tiers[lv - 1], N = E.tiers[lv];
    return {k, n:E.name[S.lang], lv, max:E.tiers.length, cur:T[S.lang], at:'butikk', pg, tier:true, nx:N ? {n:N[S.lang], lv:lv + 1, kr:tierKr(k, lv + 1), get fx(){ return fxOf(T, N); }} : null};   // (fx when the line is drawn: Neste mål reads only the price)
  }
  // an item bought once (EQUIP without tiers): the base it replaces as the first dot, the item as the second
  function oneLad(k, base, pg, fx, nm){
    const E = EQUIP[k]; if (!E || !equipFits(k, S.boat.type)) return null; const have = !!S.equip[k], at = EQ_YARD(k) ? 'verft' : 'butikk';
    return {k, n:nm || E.name[S.lang], lv:have ? 2 : 1, max:2, cur:have ? E.name[S.lang] : base, at, pg, nx:have ? null : busyOf('fit', k) ? {busy:true} : {n:E.name[S.lang], lv:2, kr:E.price, get fx(){ return fx(); }}};
  }
  // (the gain on a line is short, in the player's own numbers: Jonas 07.11.2026 on the first version, «Det er jo nesten umulig å skjønne
  // hva som skjer på denne siden når det er så mye tekst … Det må gjøres mer intuitivt»; the long story is on the item's card and in the
  // Håndboka)
  const LADDERS = [
    // the knives: kg an hour a person at the table (DECK.gut × the tier, knifeX)
    () => tierLad('kniv', 'fiske', (T, N) => { const kg = t => fmt(DECK.gut * 60 * upgSum(t.gut), 0); return kg(T) + ' → ' + kg(N) + L(' kg/t ved bordet', ' kg/h at the table'); }),
    // the gaff: the fish over the rail (its share of the base, crewSlip)
    () => tierLad('hott', 'fiske', (T, N) => '−' + pct(N.rail) + L(' fisk over ripa', ' fish over the rail') + (VESSELS[S.boat.type].rigs.includes('line') ? L(', −' + pct(N.haul) + ' linetrekk', ', −' + pct(N.haul) + ' line hauling') : '')),
    // the jig: the hand jig as the first dot, then the machines up to what she takes (jukseMax)
    () => { const V = VESSELS[S.boat.type], mx = V.jukseMax || 0; if (!mx || !vesselJigs()) return null; const gear = !!S.boat.gear, n = Math.min(S.equip.jukse || 0, mx);
      const cur = n ? n + ' ' + L(n === 1 ? 'juksamaskin' : 'juksamaskiner', n === 1 ? 'jigging reel' : 'jigging reels') : gear ? L('Håndjuksa', 'Hand jig') : L('Ingen juksa', 'No jig');
      const nx = !gear ? {n:L('Håndjuksa', 'Hand jig'), lv:1, kr:PRICE.gear, fx:L('fisk for hånd', 'fish by hand')} : n >= mx ? null : busyOf('fit', 'jukse') ? {busy:true}
        : {n:L('Juksamaskin nr. ' + (n + 1), 'Jigging reel no. ' + (n + 1)), lv:n + 2, kr:equipKr('jukse'), fx:L('maskin ' + (n + 1) + ' av ' + mx + ', ' + fmt(JIG.machine / JIG.hand, 0) + '× håndjuksa', 'reel ' + (n + 1) + ' of ' + mx + ', ' + fmt(JIG.machine / JIG.hand, 0) + '× a hand jig')};
      return {k:'jukse', ic:n ? 'jukse' : 'jig', n:L('Juksa', 'Jigging'), lv:(gear ? 1 : 0) + n, max:1 + mx, cur, at:'butikk', pg:!gear ? 'fiske' : 'utstyrb', nx}; },
    // the haulers that suit her: by hand as the first dot (pots cannot be hauled by hand), the minutes a unit takes now and with it
    ...['linehaler', 'garnhaler', 'teinehaler'].map(h => () => { const V = VESSELS[S.boat.type], kind = {linehaler:'line', garnhaler:'garn', teinehaler:'teine'}[h];
      if (!V.haulers.includes(h)) return null; if (EQUIP[h].tiers) return tierLad(h, 'utstyrb', () => '');
      return oneLad(h, kind === 'teine' ? L('Ingen haler', 'No hauler') : L('For hånd', 'By hand'), 'utstyrb', () => { const now = haulNow(kind).m, H = S.t / 60;
        const with1 = isFinite(now) ? now / GEAR[kind].hand : GEAR[kind].haul * (1 + coldPen(H, hsWork(S.boat.pos, H)));   // (pots: one at the hauler at full strength)
        return (isFinite(now) ? fx1(now) + ' → ' : L('trekker teiner, ', 'hauls pots, ')) + unitTxt(kind, with1); }); }),
    // the deck gear's tiers (OPP2): items of their own (linehalerLv … with `of`, the item they are tiers of), a line each where that item
    // is aboard and the tiers suit her, the gain as the card in Fiskeutstyr says it (icTierLine, without its «Trinn n:»)
    ...['linehalerLv', 'garnhalerLv', 'teinehalerLv', 'linesetterLv', 'jukseLv', 'juksesett'].map(k => () => { const E = EQUIP[k]; if (!E || !E.tiers || (E.of && !S.equip[E.of])) return null;
      const x = tierLad(k, 'fiske', (T, N) => String(icTierLine(k, E.tiers.indexOf(N) + 1)[S.lang === 'no' ? 0 : 1]).replace(/^(Trinn|Tier) \d+: /, '')); if (x && !ICPIC[k] && E.of) x.ic = E.of; return x; }),   // (the picture: the item's own)
    // the engine: the yard's two steps (ENGUP), the top speed without trim; an outboard has the 90 hp outboard instead
    () => { const b = S.boat, V = VESSELS[b.type];
      if (V.outboard) return oneLad('motor90', V.engine[S.lang], 'utstyr', () => fmt(V.vmax, 1) + ' → ' + fmt(EQUIP.motor90.boost.vmax, 0) + ' kn, +' + pct(EQUIP.motor90.boost.lph / V.lph - 1) + ' diesel', L('Motor', 'Engine'));
      const lv = b.engLv || 0, st = ENGUP[lv], P0 = powerX(b), P1 = st ? 1 + st.p : P0;
      return {k:'motor', n:L('Motor', 'Engine'), lv:1 + lv, max:1 + ENGUP.length, cur:Math.round(V.hp * P0) + ' hk', at:'verft', pg:'utstyr',
        nx:!st ? null : busyOf('eng') ? {busy:true} : {n:Math.round(V.hp * P1) + ' hk', lv:lv + 2, kr:upPrice(st.pc, st.min), fx:fmt(BOAT.vmax, 1) + ' → ' + fmt(boatWith({engLv:lv + 1}).vmax, 1) + ' kn, +' + pct(0.4 * (P1 - P0)) + ' diesel'}}; },   // (fuelK × (1 + 0,4·(P − 1)), applyVessel)
    // the propeller (OPP3, PROPUP): the one she came with as the first dot and the yard's three steps; a tier, so «Neste mål» takes it
    // (nx.lv: the yard's step, 1–3, as its card and the receipt say). The gain: the top speed and the litres an hour at her cruising speed
    () => { const b = S.boat, V = VESSELS[b.type]; if (!propFits(V)) return null; const lv = propLvOf(b), st = PROPUP[lv];
      return {k:'prop', n:L('Propell', 'Propeller'), lv:1 + lv, max:1 + PROPUP.length, cur:lv ? PROPUP[lv - 1][S.lang] : L('Som levert', 'As delivered'), at:'verft', pg:'utstyr', tier:true,
        nx:!st ? null : busyOf('prop') ? {busy:true} : {n:st[S.lang], lv:lv + 1, kr:upPrice(st.pc, st.min), get fx(){ const N = boatWith({propLv:lv + 1}), l0 = fuelLph(N.at, 0), d = x => fmt(x, x < 10 ? 1 : 0);
          return fmt(BOAT.vmax, 1) + ' → ' + fmt(N.vmax, 1) + ' kn, ' + d(l0) + ' → ' + d(N.lph) + L(' l/t ved ', ' l/h at ') + fmt(N.at, 1) + ' kn'; }}}; },
    // the hold (HOLDUP), or an open boat's tubs (core/07f-kar.js); not the ocean fleet's tanks
    () => { const b = S.boat, V = VESSELS[b.type]; if (V.cls === 'hav') return null; const lv = b.holdLv || 0, steps = karSteps(b.type), st = lv < steps ? HOLDUP[lv] : null, kar = !!V.kar;
      const kg = l => kar ? karN(b.type, l) * TUB_KG : Math.round(V.holdCap * (l ? HOLDUP[l - 1].x : 1));
      return {k:'hold', n:kar ? L('Fiskekar', 'Fish tubs') : L('Lasterom', 'Hold'), lv:1 + lv, max:1 + steps, cur:fmt(kg(lv), 0) + ' kg', at:'verft', pg:'utstyr',
        nx:!st ? null : busyOf('hold') ? {busy:true} : {n:fmt(kg(lv + 1), 0) + ' kg', lv:lv + 2, kr:upPrice(st.pc, st.min), fx:fmt(kg(lv), 0) + ' → ' + fmt(kg(lv + 1), 0) + ' kg'}}; },
    // the yard's other rebuilds (UPGS) that suit her, step by step
    ...Object.keys(UPGS).map(u => () => { const b = S.boat, V = VESSELS[b.type], U = UPGS[u]; if (!U.fit(V)) return null;
      const all = U.steps.filter(st => !st.minLen || V.len >= st.minLen), lv = Math.min(upgLv(b, u), all.length), cur = lv ? U.steps[lv - 1] : null, st = upgNext(b, u);
      const fx = {cabin:s => '−' + pct(1 - s.fat) + L(' trøtthet', ' tiredness'), galley:s => L('måltid på ' + s.cook + ' min', 'meals in ' + s.cook + ' min'), dry:s => '−' + pct(1 - s.cold) + L(' kulde', ' cold'),
        insul:s => '−' + pct(1 - s.ice) + L(' is', ' ice'), tank:s => fmt(V.fuelCap * (cur ? cur.x : 1), 0) + ' → ' + fmt(V.fuelCap * s.x, 0) + ' L', stab:s => '−' + pct(1 - s.sea) + L(' fartstap i sjø', ' speed lost in a sea'),
        gut:s => fmt(s.gut, 0) + L(' kg/t sløying', ' kg/h gutting'), ice:s => fmt(s.maker, 0) + L(' kg is i døgnet', ' kg of ice a day')}[u];
      return {k:u, n:U[S.lang], lv:1 + lv, max:1 + all.length, cur:cur ? cur[S.lang] : L('Som levert', 'As delivered'), at:'verft', pg:'utstyr',
        nx:!st ? null : busyOf('upg', u) ? {busy:true} : {n:st[S.lang], lv:lv + 2, kr:upPrice(st.pc, st.min), fx:fx ? fx(st) : ''}}; }),
    // the sounder: the basic one every boat has, the CHIRP, and the sonar where it fits (from 10 m)
    () => { const t = S.boat.type, son = equipFits('sonar', t), have = ['chirp', 'sonar'].filter(k => S.equip[k] && equipFits(k, t)), next = ['chirp'].concat(son ? ['sonar'] : []).find(k => !S.equip[k]);
      const FX = {chirp:L('ser fisken 0,75 nm rundt', 'sees the fish 0.75 nm around'), sonar:L('ser fisken 1,5 nm rundt', 'sees the fish 1.5 nm around')};
      return {k:'ekko', ic:have.includes('sonar') || next === 'sonar' ? 'sonar' : 'chirp', n:L('Ekkolodd', 'Sounder'), lv:1 + have.length, max:son ? 3 : 2, cur:have.length ? have.map(k => EQUIP[k].name[S.lang]).join(' + ') : L('Enkelt ekkolodd', 'Basic sounder'), at:'butikk', pg:'utstyrb',
        nx:!next ? null : busyOf('fit', next) ? {busy:true} : {n:EQUIP[next].name[S.lang], lv:2 + have.length, kr:EQUIP[next].price, fx:FX[next]}}; },
    // the antifouling coat (the yard): the hull fouls three times as slowly (core/03-simulation.js foulHour)
    // (3× as the item card says, ICFX.antigro; foulHour's factor is 0.3)
    () => oneLad('antigro', L('Uten bunnstoff', 'No bottom paint'), 'utstyr', () => L('gror 3× saktere', 'fouls 3× slower'), L('Bunnstoff', 'Bottom paint'))
  ];
  // (a ladder of one step, such as a wooden boat's one tub that cannot be more, has nothing to buy and does not stand)
  function ladders(){ const out = []; for (const f of LADDERS){ const x = f(); if (x && x.max > 1) out.push(x); } return out; }
  // the pictures: the item cards' (ui/05a-itemcard.js ICPIC) where there is one, and a few small ones here for the yard's rebuilds
  const BU_IC = {
    motor:'<rect x="16" y="12" width="30" height="18" rx="3" fill="' + IC_C.mid + '"/><path d="M20 12V7h6v5M30 12V7h6v5M46 18h6v6h-6" fill="' + IC_C.soft + '"/><circle cx="24" cy="21" r="3" fill="#fff"/><circle cx="36" cy="21" r="3" fill="#fff"/>' + IC_DECK,
    prop:'<path d="M6 22h20" stroke="' + IC_C.mid + '"/><path d="M32 18c-3-7 0-12 5-11s2 8-5 11zM35 25c7 1 10 6 7 9s-8 0-7-9zM29 24c-5 6-11 6-12 2s5-6 12-2z" fill="' + IC_C.yel + '"/><circle cx="32" cy="22" r="4" fill="#fff"/>',
    hold:'<path d="M10 14h44v18H10z" fill="#fff"/><path d="M10 14l6-6h32l6 6"/><path d="M20 23c4-4 10-4 14 0-4 4-10 4-14 0zM34 23l5-3v6z" fill="' + IC_C.blu + '"/>' + IC_DECK,
    cabin:'<path d="M10 16h44v6H10zM10 28h44v6H10z" fill="' + IC_C.soft + '"/><path d="M10 10v26M54 10v26"/><rect x="12" y="13" width="10" height="3" rx="1.5" fill="#fff"/>',
    galley:'<path d="M18 18h28v12a6 6 0 0 1-6 6H24a6 6 0 0 1-6-6z" fill="' + IC_C.mid + '"/><path d="M14 18h36M26 8c-2 3 2 4 0 7M34 8c-2 3 2 4 0 7" stroke="' + IC_C.soft + '"/>',
    dry:'<path d="M14 10h36"/><path d="M22 10l-6 6 3 4 3-2v14h12V18l3 2 3-4-6-6" fill="' + IC_C.yel + '"/><path d="M44 22c3 2 3 5 0 7M50 20c4 3 4 8 0 11" stroke="' + IC_C.red + '"/>',
    insul:'<path d="M12 12h40v22H12z" fill="#fff"/><path d="M16 16h32v14H16z" fill="' + IC_C.ice + '"/><path d="M26 20l3 3-3 3M34 20l3 3-3 3" stroke="' + IC_C.blu + '"/>',
    tank:'<rect x="18" y="8" width="28" height="28" rx="4" fill="' + IC_C.soft + '"/><path d="M18 22h28v10a4 4 0 0 1-4 4H22a4 4 0 0 1-4-4z" fill="' + IC_C.org + '"/><path d="M46 14h6v8"/>',
    stab:'<path d="M8 28c6-6 12-6 18 0s12 6 18 0 8-4 12-2" stroke="' + IC_C.blu + '"/><path d="M16 22h32l-4-10H20z" fill="#fff"/><path d="M32 22v8M28 30h8" />',
    gut:'<rect x="12" y="14" width="40" height="16" rx="3" fill="' + IC_C.soft + '"/><circle cx="22" cy="22" r="4" fill="#fff"/><circle cx="42" cy="22" r="4" fill="#fff"/><path d="M26 22h12" stroke="' + IC_C.red + '"/>' + IC_DECK,
    ice:'<path d="M14 20h36v14H14z" fill="' + IC_C.ice + '"/><path d="M32 6v10M27 8l5 4 5-4M24 26l4-3 4 3 4-3 4 3" stroke="' + IC_C.blu + '"/>'};
  const buPic = x => { const k = x.ic || x.k, a = k === 'ice' ? 'icemaker' : k; if (icHas(a)) return icPic(a); return BU_IC[k] ? icSvg(BU_IC[k]) : ICPIC[k] ? ICPIC[k] : ICPIC.box; };
  const AT = {butikk:['Utstyrsbutikken', 'The tackle shop'], verft:['Verftet', 'The yard']};
  const dots = x => '<span class="bu-d" role="img" aria-label="' + L('trinn ' + x.lv + ' av ' + x.max, 'step ' + x.lv + ' of ' + x.max) + '">' + '●'.repeat(Math.max(0, x.lv)) + '<i>' + '○'.repeat(Math.max(0, x.max - x.lv)) + '</i></span>';
  function kitCard(){ HN = {}; try { return kitCard0(); } finally { HN = null; } }
  function kitCard0(){
    const Ls = ladders(), b = S.boat; if (!Ls.length) return '';
    const got = Ls.reduce((a, x) => a + Math.max(0, x.lv), 0), all = Ls.reduce((a, x) => a + x.max, 0);
    const h = ['<div class="ph-card bu-card"><div class="bu-h"><h4>' + L('Båten og utstyret', 'The boat and her gear') + '</h4><button type="button" class="bu-q" data-pa="open" data-a="handbok" data-hbid="baaten-og-utstyret" aria-label="' + L('Slik leser du siden', 'How to read the page') + '">?</button></div>' +
      '<div class="bu-sum"><span>«' + S.boatName + '»</span><span>' + got + L(' av ', ' of ') + all + L(' trinn', ' steps') + '</span></div><div class="qbar"><i style="width:' + (got / Math.max(1, all) * 100).toFixed(0) + '%"></i></div>'];
    // what can be bought first, the cheapest at the top; then what is on its way; what is full last
    const rank = x => !x.nx ? 2e12 : x.nx.busy ? 1e12 : x.nx.kr;
    for (const at of ['butikk', 'verft']){ const G = Ls.filter(x => x.at === at).sort((a, c) => rank(a) - rank(c)), A = AT[at]; if (!G.length) continue;
      // where it is bought: here, or the nearest with Autonav there (core/06c-steder.js placesNear)
      const here = atKind(at), n = here ? null : placesNear(b.pos, at, 1)[0];
      h.push('<div class="bu-at" data-at="' + at + '"><span><b>' + L(A[0], A[1]) + '</b><small>' + (here ? L('Du er her', 'You are here') : n ? L('Nærmeste: ', 'Nearest: ') + n.pt.name + ' · ' + fmt(n.d / NM, 1) + ' nm' : '–') + '</small></span>' +
        (!here && n ? '<button class="ph-btn alt" data-pa="goplace" data-id="' + n.pt.id + '">' + L('Autonav dit', 'Autonav there') + '</button>' : '') + '</div>');
      for (const x of G){ const nx = x.nx;
        // the price: at the place a button to the page it is bought on, away only the price; on its way, or full with a tick
        const pr = !nx ? '<span class="bu-pr ok" role="img" aria-label="' + L('Fullt', 'Full') + '">✓</span>' : nx.busy ? '<span class="bu-pr off">' + (at === 'verft' ? L('På verftet', 'At the yard') : L('Monteres', 'Being fitted')) + '</span>'
          : here ? '<button class="bu-pr' + (nx.kr > spendable() ? ' dim' : '') + '" data-pa="open" data-a="' + x.pg + '">' + kr(nx.kr) + '</button>' : '<span class="bu-pr off">' + kr(nx.kr) + '</span>';
        h.push('<div class="bu-l' + (nx ? '' : ' full') + '" data-lad="' + x.k + '" data-lv="' + x.lv + '" data-max="' + x.max + '"><div class="bu-ic">' + buPic(x) + '</div><div class="bu-tx"><div class="bu-n"><b>' + x.n + '</b>' + dots(x) + '</div><small>' +
          (!nx ? x.cur : nx.busy ? nx.n || x.cur : nx.fx || nx.n) + '</small></div>' + pr + '</div>'); }
    }
    // the waste and the time, as numbers before a purchase: the fish lost over the rail this week on this boat (core/14-crewlife.js railWeek;
    // the company's in all, S.stats.lostRail, under it), and the minutes a tub of line takes to haul today (gopUnitMin)
    const R = (S.stats || {}).lostRail, wk = railWeek(), V = VESSELS[b.type], tiles = [];
    if (equipFits('hott', b.type)) tiles.push('<div data-num="rail"><b>' + wk.n + ' ' + L('fisk', 'fish') + '</b><span>' + L('tapt over ripa denne uka', 'lost over the rail this week') + (R && R.n > wk.n ? L(' · ' + R.n + ' i alt', ' · ' + R.n + ' in all') : '') + '</span></div>');
    const rg = rigOf(), kind = {line:'line', garn:'garn', teiner:'teine'}[rg] || (V.rigs.includes('line') ? 'line' : null);
    if (V.cls !== 'hav' && kind){ const u = haulNow(kind); tiles.push('<div data-num="' + kind + '"><b>' + (isFinite(u.m) ? fx1(u.m) + ' min' : '–') + '</b><span>' + L({line:'per stamp line i dag', garn:'per garn i dag', teine:'per teine i dag'}[kind], {line:'a tub of line today', garn:'a net today', teine:'a pot today'}[kind]) +
      (!isFinite(u.m) ? L(' (trenger haler)', ' (needs a hauler)') : !u.live ? L(' (én person)', ' (one person)') : '') + '</span></div>'); }
    if (tiles.length) h.push('<div class="bu-num">' + tiles.join('') + '</div>');
    h.push('</div>'); return h.join('');
  }
  // ---- the boat market: tabs for the open group, boats with a closed-group right, the coastal fleet over 11 m and the ocean fleet;
  // a card per boat with its side view, and a spec sheet with the buttons. Until the company owns a closed-group vessel, an open-group
  // boat is only bought by trading in the one you have: a company can have one vessel in the open group (deltakerforskriften)
  let mkSel = null, minSheet = false;   // the market's chosen boat; the spec sheet open on «Min båt»
  const hasLic = () => S.fleet.some(v => vget(v, 'lic'));
  // the group: with a right (O) the boat goes into the closed group on the right's quota length, whatever her own length (a 31 ft boat with an
  // 8–8.9 m right is the usual thing along the coast); without one, the open group's class by her actual length
  const grpText = (V, O) => O ? rmTerm('closed', true) + L(', kvoterett ' + O.hl + ' (faktisk lengde ' + fmt(V.len, 2) + ' m)', ', quota right of ' + O.hl + ' (actual length ' + fmt(V.len, 2) + ' m)') : V.cls === 'hav' ? L('havfiske, konsesjon', 'ocean, licence') : V.len >= 11 ? L('ingen kvote uten kvoterett (11 m og mer)', 'no quota without a quota right (11 m and more)') : rmTerm('open', true) + (V.len < 8 ? L(', under 8 m', ', under 8 m') : V.len < 10 ? ', 8–9,99 m' : ', 10–10,99 m');
  const tn = n => n >= 10000 ? fmt(n / 1000, n >= 100000 ? 0 : 1) + ' t' : fmt(n, 0) + ' kg';
  function mkCard(k, O){
    const V = VESSELS[k], price = O ? V.price + licValue(O) : V.cls === 'hav' && typeof havPrice === 'function' ? havPrice(k, S.t / 60) : V.price, mine = S.boat.type === k && !O, tag = V.lock ? L('kommer', 'coming') : O ? O.hl : V.isNew ? L('nybygg', 'new build') : L('brukt', 'used');
    return '<button class="ph-card vcard' + (mine ? ' mine' : '') + '" data-pa="mksel" data-k="' + k + '"' + (O ? ' data-o="' + O.k + '"' : '') + '><span class="vpic">' + vesselSVG(k) + '</span><span class="vtx">' + (mine ? '<em class="v-mine">' + L('Din båt', 'Your boat') + '</em>' : '') + '<b>' + (O ? O[S.lang] : V.name[S.lang]) + '</b><small>' + fmt(V.len, 2) + ' × ' + fmt(V.beam, 1) + ' × ' + fmt(V.draft, 1) + ' m · ' + tn(V.holdCap) + '</small><span class="vpr">' + kr(price) + ' <i>' + tag + '</i></span></span></button>';
  }
  function market(){
    const tab = sub.marked || 'open', h = [];
    if (mkSel) return sheet(mkSel.k, mkSel.o ? LIC_OFFERS.find(x => x.k === mkSel.o) : null);
    if (mbPutSel){ const v = vesselById(mbPutSel); if (v) return mbForm(v).replace(/^<div class="ph-c">/, '<div>'); mbPutSel = null; }   // «Legg ut til salgs» from the yard (B1)
    if (mgSel){ const Lx = MBC.byId(mgSel); if (Lx) return mgSheet(Lx).replace(/^<div class="ph-c">/, '<div>'); }   // a used boat opened from «Båter til salgs her» (M4, B)
    // (D3: the boats first. Used boats lying at this quay are boats too and stay on top; with none, «Båter til salgs her» and its way
    // to Kystmegleren come after the list, and so does «Neste mål», fartoy())
    // (the card always stands after the list, so nothing jumps when the broker's list comes in; the line on top says how many lie here)
    const mgh = mgHere(), usedN = atKind('verft') ? MBC.list().filter(x => x.port === S.boat.port).length : 0;
    if (atKind('verft')) h.push('<p class="ph-note st-fit">' + (usedN ? L('Brukte båter ved denne kaia: ' + usedN + ' (nederst på siden). Flere hos', 'Used boats at this quay: ' + usedN + ' (at the bottom of the page). More at') : L('Brukte båter fra andre spillere:', 'Used boats from other players:')) + ' <button type="button" class="ic-more" data-pa="open" data-a="nett" data-s="megler">' + L('Kystmegleren ›', 'Kystmegleren ›') + '</button></p>');   // (the way to the broker stays within reach above the list)
    // (steg 152) the tabs in plain words, and the coastal and the ocean fleet under «Mer» until the player has a quota of their own (the
    // coastal fleet) or a coastal vessel (the ocean); a tab that is open stays a tab
    const tabNeed = {kyst:kvNorsk() ? 3 : 2, hav:4}, tabAll = [['open', 'Småbåter', 'Small boats'], ['lic', 'Med kvoterett', 'With a quota right'], ['kyst', 'Kystflåten', 'Coastal fleet'], ['hav', 'Havfiske', 'Ocean']].filter(x => kvNorsk() || (x[0] !== 'lic' && x[0] !== 'hav')), tabLater = tabAll.filter(x => tabNeed[x[0]] && !stShow(tabNeed[x[0]]) && x[0] !== tab);
    h.push('<div class="ph-sub mk">' + tabAll.filter(x => !tabLater.includes(x)).map(([k, no, en]) => '<button class="' + (tab === k ? 'on' : '') + '" data-pa="mktab" data-s="' + k + '">' + L(no, en) + '</button>').join('') + '</div>' +
      (tabLater.length ? stMer('baater', L('Mer: større båter', 'More: bigger boats'), '<div class="ph-btncol">' + tabLater.map(([k, no, en]) => '<button class="ph-btn alt" data-pa="mktab" data-s="' + k + '">' + L(no, en) + ' ›</button>').join('') + '</div>') : ''));
    const bn = '«' + S.boatName + '»', ti = tradeIn();
    if (tab === 'open'){
      h.push('<p class="ph-note">' + (!kvNorsk() ? L('Båter under 11 m.', 'Boats under 11 m.') : L('Båter under 11 m, som fisker på ' + rmTerm('open', true) + '. Rederiet kan ha én båt der, så du bytter opp ved å gi ' + bn + ' i bytte (' + kr(ti) + '). Neste båt du kjøper til flåten, er en båt med ' + rmTerm('right', true) + '.', 'Boats under 11 m. The company can have one boat in the open group, so you trade up by trading in ' + bn + ' (' + kr(ti) + '). The next boat you buy for the fleet is one with a closed-group right.')) + '</p>');
      for (const [k, V] of Object.entries(VESSELS)) if (V.cls === 'open') h.push(mkCard(k));
    } else if (tab === 'lic'){
      h.push('<p class="ph-note">' + L('Båter med ' + rmTerm('right', true) + ': da har båten ' + rmTerm('closed', true) + ', som er din hele året og ikke stoppes. Prisen er båten pluss kvoten til kvoteprisen nå, ' + kpkAt(S.t / 60) + ' kr/kg torsk (den følger torskeprisen og kvoteutsiktene). Du må være ' + rmTerm('bladb', true) + '.', 'Boats with a closed-group right and a fixed cod quota. The price is the boat plus the quota at the quota price now, ' + kpkAt(S.t / 60) + ' kr/kg of cod (it follows the cod price and the quota outlook). Needs registration on blad B of the fishermen\'s register.') + '</p>');
      for (const O of LIC_OFFERS) h.push(mkCard(O.ves, O));
    } else if (tab === 'kyst'){
      h.push('<p class="ph-note">' + (!kvNorsk() ? L('Kystbåter fra 11 m.', 'Coastal vessels from 11 m.') : L('Kystbåter fra 11 m, her uten ' + rmTerm('right', true) + '. Uten den kan de bare ta torsk, hyse og sei som bifangst, høyst 10 % av leveringen. De samme båtene selges med kvoterett under «Med kvoterett».', 'Coastal vessels from 11 m, here without a right. Without a closed-group right they can only take cod, haddock and saithe as bycatch, at most 10% of the landing. The same vessels are sold with a right under «With a right».')) + '</p>');
      for (const [k, V] of Object.entries(VESSELS)) if (V.cls === 'kyst') h.push(mkCard(k));
    } else {
      h.push('<p class="ph-note">' + L('Havfiskefartøy fra 28 m. Hver båt trenger en tillatelse som sier hvor stor kvoten er (kvotefaktorer), og den følger med båten til kvotens verdi. Autolineren kan kjøpes; de som er merket «kommer», kan ses, men ikke kjøpes ennå. Tillatelsene og kvotene står i Kvote-appen under Marked.', 'Ocean vessels from 28 m. Each needs a permit with quota factors, and it comes with the vessel at the quota\'s value. The autoliner can be bought; those marked «coming» can be looked at, but not bought yet. The permits and quotas are in the Quota app under Market.') + '</p>');
      for (const [k, V] of Object.entries(VESSELS)) if (V.cls === 'hav') h.push(mkCard(k));
    }
    if (!atKind('verft')) h.push('<p class="ph-note">' + L('Båter kjøpes og selges på verftet.', 'Vessels are bought and sold at the yard.') + '</p>' + nearHint('verft'));
    h.push(mgh);
    return h.join('');
  }
  // the spec sheet: eight sections with the same rows for every boat (Jonas 17.10.2026, docs/batplan.md del 5). A row that does not
  // apply says «ingen», «–» or «ikke på denne båten»; it is never left out, so two boats side by side read alike
  const NOTHERE = () => L('ikke på denne båten', 'not on this boat');
  function specSecs(k, O){
    const V = VESSELS[k], price = O ? V.price + licValue(O) : V.cls === 'hav' && typeof havPrice === 'function' ? havPrice(k, S.t / 60) : V.price, no = L('ingen', 'none'), ja = L('ja', 'yes'), yn = x => x ? ja : L('nei', 'no'), upto = n => n ? L('inntil ', 'up to ') + fmt(n, 0) : no, nm = q => EQUIP[q].name[S.lang];
    const holdTxt = {dekk:L('dekkslast i kasser og kar, ', 'deck load in boxes and tubs, '), rom:L('lasterom med is, ', 'a hold with ice, '), frys:L('fryseri, ', 'freezer hold, '), rsw:L('RSW-tanker, ', 'RSW tanks, ')}[V.hold.kind] + tn(V.holdCap) + ' (' + fmt(V.hold.m3, V.hold.m3 < 10 ? 1 : 0) + ' m³)';
    const house = {open:L('åpen båt', 'open boat'), hardtop:L('hardtopp over styreplassen', 'a hardtop over the helm'), hus:L('styrhus', 'wheelhouse')}[V.fac.house], galley = {none:no, plate:L('kokeplate', 'a hotplate'), bysse:L('bysse', 'a galley')}[V.fac.galley];
    const hull = {tre:L('tre', 'wood'), alu:L('aluminium', 'aluminium'), glassfiber:L('glassfiber', 'fibreglass'), 'stål':L('stål', 'steel')}[V.hullMat];
    const elec = ['plotter', 'vhf', 'ais', 'chirp', 'sonar', 'brovakt'], stdE = elec.filter(q => V.std.includes(q)), fitE = elec.filter(q => !V.std.includes(q) && equipFits(q, k));
    const upRows = Object.keys(UPGS).map(u => kv(UPGS[u][S.lang], UPGS[u].fit(V) ? ja : NOTHERE()));
    return [
      [L('Generelt', 'General'), [kv(L('Pris', 'Price'), kr(price)), kv(L('Nypris', 'New price'), V.priceNew ? kr(V.priceNew) : '–'), kv(L('Byggeår', 'Built'), V.isNew ? L('nybygg, levert med en gang', 'new build, delivered at once') : V.year),
        kv(L('Lengde', 'Length'), fmt(V.len, 2) + ' m'), kv(L('Bredde', 'Beam'), fmt(V.beam, 1) + ' m'), kv(L('Dypgående', 'Draft'), fmt(V.draft, 1) + ' m'), kv(L('Vekt (deplasement)', 'Weight (displacement)'), fmt(V.disp, V.disp < 10 ? 1 : 0) + ' t'),
        kv(L('Skrog', 'Hull'), hull), ...(kvNorsk() ? [kv(L('Gruppe', 'Group'), grpText(V, O)), kv(L('Fjordlinja', 'Fjord line'), V.len >= 15 ? L('kan ikke fiske innenfor', 'may not fish inside') : L('kan fiske innenfor', 'may fish inside'))] : [])]],
      [L('Last', 'Cargo'), [kv(L('Fangsten', 'The catch'), holdTxt), kv(L('Is', 'Ice'), V.iceCap ? tn(V.iceCap) : V.hold.kind === 'frys' || V.hold.kind === 'rsw' ? L('trengs ikke', 'not needed') : no), kv(L('Ismaskin', 'Ice machine'), V.iceMaker ? tn(V.iceMaker) + L(' i døgnet', ' a day') : no),
        kv(L('Frakt på dekk', 'Freight on deck'), tn(V.deckCargo)), kv(L('Bløggekar', 'Bleeding tub'), tn(V.tubCap)), kv(L('Leveres i', 'Landed in'), V.land === 'tub' ? L('kar', 'tubs') : L('kasser', 'boxes'))]],
      [L('Maskin og drift', 'Engine and running'), [kv(L('Motor', 'Engine'), V.engine[S.lang]), kv(L('Fart', 'Speed'), L('marsj ', 'cruise ') + fmt(V.vcruise, 1) + ' · ' + L('topp ', 'top ') + fmt(V.vmax, 1) + ' kn'), kv(L('Forbruk i marsj', 'Burn at cruise'), fmt(V.lph, V.lph < 10 ? 1 : 0) + ' l/t'),
        kv(L('Tank', 'Tank'), fmt(V.fuelCap, 0) + ' L ' + (V.diesel ? 'diesel' : L('bensin', 'petrol'))), kv(L('Rekkevidde', 'Range'), fmt(V.range, 0) + ' nm'), kv(L('Service', 'Service'), L('hver ', 'every ') + V.svcH + L(' timer, ', ' hours, ') + kr(V.svcCost))]],
      [L('Sjø', 'Sea'), [kv(L('Tåler', 'Handles'), L('bølger til ', 'waves up to ') + fmt(V.risk[0], 1) + ' m, ' + L('vind til ', 'wind up to ') + Math.round(V.risk[2]) + ' m/s'), kv(L('Skrogtype', 'Hull type'), V.planing ? L('planende', 'planing') : L('deplasement', 'displacement')), kv(L('Kan ankre', 'Can anchor'), ja), kv(L('Døgndrift (2+2-vakt)', 'Round the clock (2+2 watch)'), yn(V.cls === 'hav' || !plan2WatchWhy({house:!!V.watch, bunks:V.berths || 0, crewMax:V.crewMax || 0}, 4)))]],   // (14.12.2026: the plan's own test, room and a bunk for four, core/06g-plan2.js; V.watch alone said «ja» for the plastsjark and the used speed sjark, which the plan refuses)
      [L('Folk om bord', 'People aboard'), [kv(L('Mannskap', 'Crew'), V.crew ? V.crew.key.length + L(' nøkkelfolk + lag på ', ' key people + teams of ') + V.crew.teams.map(t => t.n).join(' + ') : L('du + ', 'you + ') + V.crewMax), kv(L('Nøkkelfolk', 'Key people'), V.crew ? V.crew.key.join(', ') : '–'),
        kv(L('Lugarer', 'Cabins'), V.cabins || no), kv(L('Køyer', 'Berths'), V.berths || no), kv(L('Styreplass', 'Helm'), house), kv(L('Ly over arbeidsdekket', 'Shelter over the deck'), yn(V.fac.shelter)), kv(L('Bysse', 'Galley'), galley), kv(L('Toalett', 'Toilet'), yn(V.fac.wc)), kv(L('Tørkerom', 'Drying room'), yn(V.fac.dry)), kv(L('Messe', 'Mess'), yn(V.fac.mess))]],
      [L('Redskap og dekk', 'Gear and deck'), [kv(L('Rigger', 'Rigs'), V.rigs.length ? V.rigs.map(r => RIGS[r][S.lang]).join(', ') : L('trål og not', 'trawl and seine')), kv(L('Juksamaskiner', 'Jigging reels'), upto(V.jukseMax)), kv(L('Garn', 'Nets'), upto(V.gearMax.garn)), kv(L('Linestamper', 'Line tubs'), upto(V.gearMax.stamp)),
        kv(L('Autoline', 'Autoline'), V.autoHooks ? fmt(V.autoHooks, 0) + L(' kroker', ' hooks') : no), kv(L('Teiner', 'Pots'), upto(V.gearMax.teine)), kv(L('Halere som passer', 'Haulers that fit'), V.haulers.length ? V.haulers.map(nm).join(', ') : no),
        kv(L('Ved sløyebordet', 'At the gutting table'), V.stations.table), kv(L('Ved haleren', 'At the hauler'), V.stations.hauler), kv(L('Kran', 'Crane'), V.crane ? fmt(V.crane, 0) + ' t' : no), kv(L('Sløyemaskin', 'Gutting machine'), V.gutMachine ? fmt(V.gutMachine, 0) + ' kg/t' : no)]],
      [L('Elektronikk', 'Electronics'), [kv(L('Følger med', 'Comes with'), stdE.length ? stdE.map(nm).join(', ') : no), kv(L('Kan monteres', 'Can be fitted'), fitE.length ? fitE.map(nm).join(', ') : no)]],
      [L('Oppgraderinger på verftet', 'Upgrades at the yard'), upRows.concat([kv(L('Større lasterom', 'A larger hold'), V.cls !== 'hav' ? ja : NOTHERE()), kv(L('Større motor', 'A bigger engine'), !V.outboard ? ja : NOTHERE()), kv(L('Bedre propell', 'A better propeller'), propFits(V) ? L('ja, tre trinn', 'yes, three steps') : NOTHERE())])]];
  }
  function sheet(k, O){
    const V = VESSELS[k], bn = '«' + S.boatName + '»', ti = tradeIn(), free = atKind('verft') && !S.order, price = O ? V.price + licValue(O) : V.cls === 'hav' && typeof havPrice === 'function' ? havPrice(k, S.t / 60) : V.price, mine = S.boat.type === k && !O, h = [];
    const sec = (t, rows) => '<div class="vsec"><h5>' + t + '</h5>' + rows.filter(Boolean).join('') + '</div>';
    h.push('<button class="ph-btn alt mkback" data-pa="mksel">‹ ' + L('Tilbake til listen', 'Back to the list') + '</button>');
    h.push('<div class="ph-card vsheet"><h4>' + (O ? O[S.lang] : V.name[S.lang]) + '</h4><div class="vbig">' + vesselSVG(k) + '</div><p>' + vDesc(V) + '</p>');
    const secs = specSecs(k, O); h.push(sec(secs[0][0], secs[0][1]));
    if (O){ const yearly = Math.round(O.cod * avgPrice('torsk', S.t / 60, 7) / 1000) * 1000;
      h.push(sec(cap1(rmTerm('right', true)), [kv(L('Kvoterettens lengde (hjemmelslengde)', 'The right\'s length'), O.hl), kv(L('Faktisk lengde', 'Actual length'), fmt(V.len, 2) + ' m'), kv(L('Torsk, ', 'Cod, ') + rmTerm('vessel', true), fmt(O.cod / 1000, 3) + ' t'), kv(L('Hyse, tak / har uansett', 'Haddock, cap / in any case'), tq(O.hyse[0], 1) + ' / ' + tq(O.hyse[1], 1)),
        kv(L('Sei, tak / har uansett', 'Saithe, cap / in any case'), tq(O.sei[0], 1) + ' / ' + tq(O.sei[1], 1)), kv(L('Kvotefleks på torsken', 'Quota flexibility on the cod'), L('inntil ', 'up to ') + Math.round(COD_FLEX * 100) + L(' % til og fra neste år', '% to and from the next year')), kv(L('Kvotepris', 'Quota price'), O.kpk + ' kr/kg · ' + kr(licValue(O))), kv(L('Torsk per år', 'Cod a year'), L('ca. ', 'about ') + kr(yearly))])); }
    // an ocean vessel: the permit that comes with her, its vessel quota this year and how many the register has left (H1 of the ocean step)
    const hid = V.cls === 'hav' && typeof havLicFor === 'function' ? havLicFor(k) : null;
    if (hid){ const P = HAVLIC[hid], O = havOffer(hid, S.t / 60), Q = havQ(O), y = yearH(S.t / 60), G = havGroup(hid, y), t1 = n => n === Infinity ? L('ingen fartøykvote', 'no vessel quota') : fmt(n / 1000, 0) + ' t', NM = {torsk:['Torsk', 'Cod'], hyse:['Hyse', 'Haddock'], sei:['Sei', 'Saithe'], sild:['NVG-sild', 'NVG herring'], snokrabbe:['Snøkrabbe', 'Snow crab']};
      // (H3a) the snow crab permit: the same vessel quota for all (no quota factor), the extra quota for live crab, and its value by what the
      // fishery bears (snoLicValue)
      const SY = hid === 'krab' ? snoYear(y) : null, SV = SY ? snoLicValue(y) : null;
      h.push(sec(L('Tillatelse', 'Permit'), [kv(L('Tillatelse', 'Permit'), L(P.no, P.en)), kv(L('Selger', 'Seller'), O.from), P.flat ? kv(L('Kvote', 'Quota'), L('lik for alle ' + HREG[hid] + ' tillatelsene', 'the same for all ' + HREG[hid] + ' permits')) : kv(L('Kvotefaktor', 'Quota factor'), fmt(O.kf, 2) + ' · ' + L('snittet ', 'the mean ') + fmt(HAVKF[hid], 2)),
        ...Object.keys(P.q26).map(sp => kv(L(NM[sp][0], NM[sp][1]) + ' ' + y, t1(Array.isArray(Q[sp]) ? Q[sp][0] : Q[sp]) + ' · ' + L('gruppa ', 'the group ') + fmt(G[sp], 0) + ' t')),
        ...(P.ves1 || []).map(sp => kv(SPECIES[sp][S.lang] + ' ' + y, fmt(havVesT(sp, S.t / 60), 0) + ' t · ' + L('lik for alle fartøy', 'the same for every vessel'))),
        HAVREG[hid] ? kv(L('Kvotefleks på torsken', 'Quota flexibility on the cod'), L('inntil ', 'up to ') + Math.round(COD_FLEX * 100) + L(' % til og fra neste år', '% to and from the next year')) : '',
        ...(SY ? [kv(L('Tilleggskvote for levende', 'Extra quota for live crab'), fmt(SY.tq, 0) + ' t'), kv(L('Kvotefleks', 'Quota flexibility'), SY.flex ? L('inntil ', 'up to ') + Math.round(SY.flex * 100) + L(' % til neste år', '% to the next year') : L('ingen på fartøynivå', 'none for the vessel'))] : []),
        SV ? kv(L('Tillatelsens verdi', 'The permit\'s value'), kr(SV.v) + ' · ' + L('driftsresultat før avskrivninger ', 'earnings before depreciation ') + fmt(SV.ebitda, 1) + L(' MNOK i året × ' + SNOV.yrs + ' år', ' MNOK a year × ' + SNOV.yrs + ' years')) : kv(L('Kvoteverdi', 'Quota value'), kr(havValue(O)) + ' · ' + L('skroget ', 'the hull ') + kr(V.price)),
        kv(L('Ledige i registeret', 'Left in the register'), fmt(npcReg()[hid] || 0, 0) + ' ' + L('av', 'of') + ' ' + HREG[hid]), kv(L('Kilde', 'Source'), P.src)])); }
    for (const [t, rows] of secs.slice(1)) h.push(sec(t, rows));
    // buying
    if (!V.lock && !mine && free) h.push(tiLicRow(k, !!O));   // (KM4: the right follows the boat traded in, or is kept as a free right; 13c-megler.js)
    if (V.lock) h.push('<p class="ph-note">' + (hid ? L('Kan ikke kjøpes ennå. Prisen er skroget og kvotene: ' + HAVLIC[hid].no.toLowerCase() + ' med selgerens kvote (kvotefaktorene) følger med båten. Det krever blad B.', 'Cannot be bought yet. The price is the hull and the quotas: the ' + HAVLIC[hid].en.toLowerCase() + ' with the seller\'s quota factors comes with her. It needs blad B.') : L('Kommer snart til verftet. Du kan se henne i 3D nå.', 'Coming to the yard soon. You can see her in 3D now.')) + '</p>');
    else if (hid && !mine && havLicWhy(k)) h.push('<p class="ph-note"><b>' + L(havLicWhy(k)[0], havLicWhy(k)[1]) + '</b></p>');
    else if (mine) h.push('<p class="ph-note">' + L(bn + ' er en slik båt.', bn + ' is one of these.') + '</p>');
    else if (O){ const mineO = S.lic && S.lic.id === O.id && S.boat.type === O.ves, inn = innOK(), A = deal(price, ti, inn, ownPick), B = deal(price, 0, inn, ownPick), F = S.fm || {n:0, kr:0}, bb = bladB();
      if (mineO) h.push('<p class="ph-note">' + L(bn + ' har denne kvoteretten.', bn + ' has this quota right.') + '</p>');
      else if (!bb) h.push(whyBox('bladb', {n:Math.min(F.n, BLADB.days), of:BLADB.days}) + '<p class="ph-note">' + L('Du har også levert for ' + kr(F.kr) + ' av ' + kr(BLADB.kr) + ' som kreves.', 'You have also landed for ' + kr(F.kr) + ' of the ' + kr(BLADB.kr) + ' needed.') + '</p>');
      else h.push((inn ? '<p class="ph-note">' + L('Første båt med egen kvote: Kystfondet toppfinansierer ' + Math.round(INN * 100) + ' % med et risikolån (8,9 %, 10 år), så du trenger bare ' + Math.round((0.2 - INN) * 100) + ' % egenkapital.', 'First boat in the closed group: Kystfondet tops up ' + Math.round(INN * 100) + '% with a risk loan (8.9%, 10 years), so you only need ' + Math.round((0.2 - INN) * 100) + '% equity.') + '</p>' : '') + buyCard({kind:'lic', id:O.id, type:O.ves, ti:true, keep:tiKeepOn()}, L('Dette endrer seg med ' + bn + ' i bytte', 'This changes with ' + bn + ' traded in'), payNote(A, 'Mellomlegg med ' + bn + ' i bytte: ', 'To pay with ' + bn + ' traded in: ', 'lån over 15 år ', '15-year loan ') + boatBtn('lic:' + O.k + ':1', 'data-pa="buylic" data-ti="1" data-id="' + O.k + '"', L('Kjøp og bytt inn ' + bn, 'Buy, trading in ' + bn), A, O.ves, 180, A.ok ? ' p' : '', !!yardWhy(A, true)) + whyBox(yardWhy(A, true), yardCtx(A)) + eqDetail(A, price, ti)) +
        buyCard({kind:'lic', id:O.id, type:O.ves, ti:false}, L('Til flåten: den nye båten', 'For the fleet: the new boat'),
        payNote(B, 'Til flåten, uten innbytte: ', 'For the fleet, no trade-in: ', 'lån over 15 år ', '15-year loan ') + boatBtn('lic:' + O.k + ':0', 'data-pa="buylic" data-ti="0" data-id="' + O.k + '"', L('Kjøp til flåten', 'Buy for the fleet'), B, O.ves, 180, '', !!yardWhy(B, false)) + whyBox(yardWhy(B, false), yardCtx(B)) + eqDetail(B, price, 0)));
      // the first closed-group boat founds the company (until then the player fishes in his own name)
      if (bb && !mineO && !S.company) h.push('<div class="ph-card"><h4>' + L('Rederiet', 'The company') + '</h4><p class="ph-note">' + L('En båt med kvoterett eies av et rederi. Det opprettes når du kjøper, med navnet her.', 'A boat with a closed-group right is owned by a company. It is founded when you buy, with the name here.') + '</p>' +
        '<label class="ph-kv"><span>' + L('Navn', 'Name') + '</span><input id="coName" maxlength="28" autocomplete="off" value="' + String(coDraft != null ? coDraft : coDefault()).replace(/"/g, '') + '"></label></div>');
      }   // (the note that the open-group boat loses her place stood here; the card «Dette endrer seg» says it now, steg 151)
    // (an ocean vessel's price is the hull and the permit, havPrice, as the buy itself pays it; the hull alone was shown before, H2e 06.11.2026)
    else { const A = deal(price, ti, false, ownPick), B = deal(price, 0, false, ownPick), verb = V.isNew ? L('Bestill', 'Order') : L('Kjøp', 'Buy'), openOnly = kvNorsk() && V.len < 11 && !hasLic();
      const tiO = {kind:'hull', type:k, ti:true, keep:tiKeepOn(), move:tiMoveOn(k)};
      h.push(buyCard(tiO, L('Dette endrer seg med ' + bn + ' i bytte', 'This changes with ' + bn + ' traded in'), payNote(A, 'Mellomlegg med ' + bn + ' i bytte: ', 'To pay with ' + bn + ' traded in: ') + boatBtn('hull:' + k + ':1', 'data-pa="buy" data-ti="1" data-k="' + k + '"', verb + L(' og bytt inn ' + bn, ', trading in ' + bn), A, k, 120, buyBad(tiO) ? '' : ' p', !!yardWhy(A, true), tiO) + whyBox(yardWhy(A, true), yardCtx(A)) + eqDetail(A, price, ti)));
      { const lv = swapLeaves(k); if (lv.length) h.push('<p class="ph-note">' + L('Ved innbytte passer ikke dette utstyret den nye båten. Det følger med ' + bn + ' og betales ikke: ', 'With the trade-in this equipment does not suit the new vessel. It goes with ' + bn + ' and is not paid for: ') + lv.map(q => L(EQUIP[q].name.no, EQUIP[q].name.en)).join(', ') + '.</p>'); }
      // (the tiers bought are the boat's and go with her; the new one has tier 1, OPP4)
      { const tl = swapTiers(); if (tl.length) h.push('<p class="ph-note" data-swaptier="' + tl.join(',') + '">' + L('Trinnene er båtens og følger med ' + bn + ' ved innbytte: ', 'The tiers are the boat\'s and go with ' + bn + ' at the trade-in: ') + tl.map(q => L(EQUIP[q].name.no + ' trinn ' + equipLv(q), EQUIP[q].name.en + ' tier ' + equipLv(q))).join(', ') + L('. De regnes ikke i innbytteprisen, og den nye har trinn 1.' + (S.boat && reelsOver(k) > 0 ? ' Juksamaskinene som tas i land, betales tilbake med trinnene.' : ''), '. They are not counted in the trade-in price, and the new one has tier 1.' + (S.boat && reelsOver(k) > 0 ? ' The jigging reels taken ashore are paid back with their tiers.' : '')) + '</p>'); }
      // (the yard's work is the hull's and goes with her too: the propeller, the engine, the hold and the rebuilds, OPP3; switchVessel)
      { const ob = S.boat, yw = [propLvOf(ob) ? L('propell trinn ' + propLvOf(ob), 'propeller step ' + propLvOf(ob)) : '', ob.engLv ? L('større motor', 'a bigger engine') : '', ob.holdLv ? L('lasterommet', 'the hold') : '', ob.upg && Object.keys(ob.upg).length ? L('ombyggingene', 'the rebuilds') : ''].filter(Boolean);
        if (yw.length) h.push('<p class="ph-note" data-swapyard="1">' + L('Verftets arbeid er skrogets og følger med ' + bn + ': ', 'The yard\'s work is the hull\'s and goes with ' + bn + ': ') + yw.join(', ') + L('. Det regnes ikke i innbytteprisen, og den nye er som levert.', '. It is not counted in the trade-in price, and the new one is as delivered.') + '</p>'); }
      if (openOnly) h.push('<p class="ph-note">' + L('Til flåten, uten innbytte:', 'For the fleet, no trade-in:') + '</p>' + whyBox('open', {}));
      else h.push(buyCard({kind:'hull', type:k, ti:false}, L('Til flåten: den nye båten', 'For the fleet: the new boat'), payNote(B, 'Til flåten, uten innbytte: ', 'For the fleet, no trade-in: ') + boatBtn('hull:' + k + ':0', 'data-pa="buy" data-ti="0" data-k="' + k + '"', verb + L(' til flåten', ' for the fleet'), B, k, 120, '', !!yardWhy(B, false), {kind:'hull', type:k, ti:false}) + whyBox(yardWhy(B, false), yardCtx(B)) + eqDetail(B, price, 0)) + (hid ? '<p class="ph-note">' + L('Prisen er skroget og kvotene: ' + HAVLIC[hid].no.toLowerCase() + ' med selgerens kvote (kvotefaktorene) følger med båten, og hun fisker på fartøykvoten.', 'The price is the hull and the quotas: the ' + HAVLIC[hid].en.toLowerCase() + ' with the seller\'s quota factors comes with her, and she fishes on the vessel quota.') + '</p>' : '')); }   // (the note «uten hjemmel …» is the card's now)
    // the admin can take any vessel into the fleet for free, the locked ocean fleet too, anywhere, to test her (Jonas 30.10.2026)
    if (typeof adminOk === 'function' && adminOk()) h.push('<button class="ph-btn alt" data-pa="adminbuy" data-k="' + k + '">' + L('Admin: ta gratis til flåten', 'Admin: take into the fleet for free') + '</button>');
    if (vesselSpec(k)) h.push('<button class="ph-btn alt" data-pa="mk3d" data-k="' + k + '">' + L('Se båten i 3D', 'See her in 3D') + '</button>');
    h.push('</div>'); return h.join('');
  }
  // tab0: one tab without the tab row (the boat market in the yard, the boat in the inventory)
  function fartoy(tab0){
    const b = S.boat, V = VESSELS[b.type], s0 = tab0 || sub.fartoy || 'min', h = [tab0 ? '' : subs('fartoy', [['min', 'Min båt', 'My vessel'], ['marked', 'Marked', 'Market']]), '<div class="ph-c">' + (tab0 === 'min' || s0 !== 'min' ? '' : goalsCard())];   // (D3: in the market the goals stand after the boats)
    if (s0 === 'min'){
      h.push(kitCard());   // «Båten og utstyret» first (OPP4)
      h.push('<div class="ph-card"><h4>«' + S.boatName + '»' + (meAboard() ? ' ⚓' : '') + '</h4><p class="ph-note">' + L('Adgang: ', 'Access: ') + accessText(curVessel()) + '</p>' + (S.fleet.length > 1 ? '<button class="ph-btn alt" data-pa="open" data-a="rederi">' + L('Hele flåten i Rederi-appen', 'The whole fleet in the Company app') + '</button>' : '') + '</div>');
      const svcLeft = V.svcH - ((b.engH || 0) - (b.svcAt || 0)), svcPct = clamp(1 - svcLeft / V.svcH, 0, 1), cls = svcPct > 0.9 ? 'bad' : svcPct > 0.7 ? 'warn' : '';
      const bar = (a, c, k) => '<div class="ph-bar"><i class="' + (k || '') + '" style="width:' + Math.round(clamp(a / c, 0, 1) * 100) + '%"></i></div>';
      const sec = (t, rows) => '<div class="vsec"><h5>' + t + '</h5>' + rows.filter(Boolean).join('') + '</div>';
      h.push('<div class="ph-card vsheet"><h4>' + V.name[S.lang] + '</h4>' + (minSheet ? specSecs(b.type).map(([t, rows]) => sec(t, rows)).join('') :
        kv(L('Lengde', 'Length'), fmt(V.len, 2) + ' m') + kv(L('Toppfart', 'Top speed'), fmt(BOAT.vmax, 1) + ' kn') + kv(L('Tåler', 'Handles'), L('bølger til ', 'waves up to ') + fmt(BOAT.risk[0], 1) + ' m ' + L('trygt', 'safely'))) + '<button class="ph-btn alt" data-pa="minsheet">' + (minSheet ? L('Skjul databladet', 'Hide the spec sheet') : L('Hele databladet', 'The whole spec sheet')) + '</button></div>');
      const HF = holdFmt();
      h.push('<div class="ph-card"><h4>Status</h4>' + kv(L('Drivstoff', 'Fuel'), fmt(b.fuel, 0) + ' / ' + BOAT.fuelCap + ' L') + bar(b.fuel, BOAT.fuelCap, b.fuel < BOAT.fuelCap * 0.2 ? 'bad' : '') + (BOAT.iceCap > 0 ? kv(L('Is', 'Ice'), fmt(b.ice, 0) + ' / ' + BOAT.iceCap + ' kg') + bar(b.ice, BOAT.iceCap) : '') + kv(L('Last', 'Hold'), HF.txt + (HF.fz ? ' ' + L('produkt', 'product') : '')) + holdBar(HF, 'ph-bar') + (HF.ice > 0.5 ? kv(L('Fisk og is', 'Fish and ice'), HF.fish + ' · ' + HF.iceTxt) : '') + (HF.round > 0.5 ? kv(L('Rund vekt', 'Round weight'), HF.rnd) : '') +   // (one hold for every boat, 14.12.2026)
        (snoTanks() ? kv(L('Tankene', 'The tanks'), fmt(tankLoad() / 1000, 1) + ' / ' + fmt(tankCap() / 1000, 0) + ' t ' + L('levende', 'live')) + bar(tankLoad(), tankCap()) : '') +   // (the live snow crab, H3b)
        kv(L('Motortimer', 'Engine hours'), fmt(b.engH || 0, 0) + ' t') + kv(L('Neste service', 'Next service'), svcLeft > 0 ? L('om ', 'in ') + fmt(svcLeft, 0) + ' t' : '<span class="r2">' + L('forfalt', 'overdue') + '</span>') + bar(svcPct, 1, cls) +
        (vesselJigs() ? kv(L('Juksa', 'Jig line'), b.gear ? L('i orden', 'fine') : '<span class="r2">' + L('ingen, kjøp juksa i butikken', 'none, buy a jig in the shop') + '</span>') : '') + '<button class="ph-btn" data-pa="open" data-a="verksted">' + L('Til verkstedet', 'To the workshop') + '</button></div>');
      // an ocean vessel's trip (H2b, 04-crew.js tripLeft): how long she has been out, and the days each of the fuel, the bait, the hooks
      // and the hold last at the trip's pace so far
      if (BOAT.cls === 'hav'){ const R = tripLeft(b), pg = S.pgear, dd = v => v == null ? '–' : !isFinite(v) || v > 99 ? L('over 99 døgn', 'over 99 days') : fmt(v, v < 10 ? 1 : 0) + L(' døgn', ' days'), wc = v => v != null && v < TRIPX.warn ? ' class="r2"' : '';
        const row = (k, lbl, v, extra) => '<div class="ph-kv"><span>' + lbl + '</span><span' + wc(v) + '>' + (extra ? extra + ' · ' : '') + dd(v) + '</span></div>';
        // (H3b) the snow crab vessel: live or frozen for the trip, the bait for the pots, the tanks and how long the crab has been in them
        const sno = snoVessel(), lv = snoLive(), mode = sno && snoTanks() ? '<div class="ph-row2"><button class="ph-btn' + (lv ? ' alt' : '') + '" data-pa="snomode" data-m="frys">' + L('Fryste klør', 'Frozen clusters') + (lv ? '' : ' ✓') + '</button><button class="ph-btn' + (lv ? '' : ' alt') + '" data-pa="snomode" data-m="lev">' + L('Levende krabbe', 'Live crab') + (lv ? ' ✓' : '') + '</button></div>' : '';
        const tankRows = sno && (lv || R.tankAge != null) ? (lv ? row('tank', L('Plass i tankene', 'Room in the tanks'), R.tank, fmt(tankLoad() / 1000, 1) + ' / ' + fmt(tankCap() / 1000, 0) + ' t') : '') + (R.tankAge != null ? kv(L('Eldste krabbe i tankene', 'Oldest crab in the tanks'), dd(R.tankAge) + (R.tankDead > 1 ? ' · ' + fmt(R.tankDead, 0) + L(' kg døde', ' kg dead') : '')) : '') : '';
        h.push('<div class="ph-card"><h4>' + L('Turen', 'The trip') + '</h4>' + mode + (b.status !== 'port' ? kv(L('Ute', 'At sea'), dd(R.d)) : '') +
          (R.prov != null ? row('prov', L('Proviant', 'Provisions'), R.prov) : '') + row('fuel', L('Drivstoff til fisket', 'Fuel for the fishing'), R.fuel) + (R.bait != null ? row('bait', L('Agn', 'Bait'), R.bait, fmt(baitKg(pg) / 1000, 1) + ' t') + (R.hooks != null ? row('hooks', L('Kroker til krokbyttet', 'Hooks for the hook change'), R.hooks, fmt(pg.hooks || 0, 0)) : '') : '') +
          tankRows + row('hold', L('Plass i lasterommet', 'Room in the hold'), R.hold) + (R.home ? kv(L('Nærmeste mottak', 'Nearest plant'), R.home.pt.name + ' · ' + dd(R.home.days)) : '') +
          '<p class="ph-note">' + L('Døgnene er regnet etter turen så langt, og drivstoffet holder av det som trengs for å gå til mottaket. Provianten fylles for ' + provDays() + ' døgn når båten går fra kai. ' + (sno ? 'En tur med fryste klør varer gjerne om lag 20 døgn, og en med levende krabbe 8–9 døgn: krabben holder seg best om den leveres to–tre døgn etter siste trekk. Bare levende krabbe går på tilleggskvoten.' : 'En tur med autoline varer gjerne 6–7 uker.'),
            'The days are reckoned by the trip so far, and the fuel keeps back what she needs to steam to the plant. The provisions are filled for ' + provDays() + ' days when she casts off. ' + (sno ? 'A trip with frozen clusters usually lasts about 20 days, and one with live crab 8–9 days: the crab keeps best when it is landed two or three days after the last haul. Only live crab goes on the extra quota.' : 'An autoline trip usually lasts 6–7 weeks.')) + '</p></div>'); }
      // the echo sounder and the sonar say when they are switched off on the chart plotter
      const off = k => (k === 'chirp' && S.settings.echo === false) || (k === 'sonar' && S.settings.sonar === false) ? L(' (av)', ' (off)') : '';
      const eq = Object.keys(EQUIP).filter(k => EQUIP[k].multi ? S.equip[k] > 0 : S.equip[k]).map(k => EQUIP[k].name[S.lang] + (EQUIP[k].multi ? ' × ' + S.equip[k] : EQUIP[k].tiers ? ' (' + L('trinn ', 'tier ') + equipLv(k) + ')' : '') + off(k));
      h.push('<div class="ph-card"><h4>' + L('Utstyr om bord', 'Equipment on board') + '</h4><p>' + ['GPS'].concat(S.equip.chirp ? [] : [L('Enkelt ekkolodd', 'Basic sounder') + (S.settings.echo === false ? L(' (av)', ' (off)') : '')]).concat(eq).join(', ') + '</p><h4 style="margin-top:8px">' + L('Mannskap', 'Crew') + '</h4><p>' + (lagOf() ? (meAboard() ? L('Deg (skipper) og ', 'You (skipper) and ') : '') + L('skift ', 'crew ') + lagShName(lagOf().on) + ' · ' + lagN() + L(' mann', ' men') : [L('Deg (skipper)', 'You (skipper)')].concat(S.crew.map(c => c.name)).join(', ') + ' · ' + L('plass til ', 'room for ') + (V.crewMax + 1)) + '</p></div>');
      if (S.order) h.push('<div class="ph-card"><h4>' + L('Bestilt', 'On order') + '</h4><p>' + VESSELS[S.order.type].name[S.lang] + '</p>' + '<p class="ph-note">' + L('Byttes så snart båten den skal erstatte, ligger i havn.', 'Swapped as soon as the vessel it replaces lies in port.') + '</p></div>');
    } else { h.push(market()); h.push(goalsCard()); }
    h.push('</div>'); return h.join('');
  }
  // --- the company: the fleet at a glance and what needs you. The vessel apps work on the vessel picked at the top (default: the one you follow)
