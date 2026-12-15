// ---------- the marks (HS5, supabase/migrations/20261110160000_cheat_flags.sql and 20261127120000_cheat_worth.sql, docs/planer/haill-saldo.md) ----------
// A save whose kroner rose more than the server's own numbers explain, or landings above what the fleet can have caught or the
// account has reported as catch. Nothing is refused or deleted and the player is told nothing. With the switch on, an open mark
// keeps the account out of the leaderboards, the fiskarlag's goal, the week's push and the open group's sum, while it sees itself.
// «Fjern merket» takes it in again; «La stå» says it is seen and stays. Everything from the players goes through esc().
let JK = null;
function jkDemo(){ const t = h => new Date(Date.now() - h * 36e5).toISOString();
  return {on:false, open:2, rows:[
    {id:3, who:'a1b2c3d4e5', name:'Havfisker88', boat:'Havbris', guest:false, kind:'cash', over:1085000, n:1, at:t(5), last:t(5), cleared:null, kept:null, data:{v:2, base:'prev', cash0:15000, cash1:415000, bank0:120000, bank1:120000, debt0:5000000, debt1:4000000, w0:-4865000, w1:-3465000, 'in':0, out:0, rise:1400000, hours:0.02, land:0, ledger:0, cap:300, bucket:14700, unexplained:1385000, day:1385000, first:false, market:false, types0:'trebat', types1:'trebat'}},
    {id:2, who:'f6e7d8c9b0', name:'', boat:'<i>Storfangst</i>', guest:false, kind:'land', over:23000, n:3, at:t(30), last:t(26), cleared:null, kept:t(20), data:{why:'fleet', kg:9000, hold:500, had:0}},
    {id:1, who:'0a9b8c7d6e', name:'Nordavind', boat:'Nordlys', guest:false, kind:'land', over:500, n:1, at:t(90), last:t(90), cleared:t(80), kept:null, data:{why:'catch', landed4d:3500, caught4d:0, hold:500}}]}; }
// (steg 176, 20261130150000_bokrevisjon.sql: the server's audit of the books in the saves, admin_bok; null on a database without the file)
async function jkLoad(){ await null; try { JK = DEMO ? (JK || jkDemo()) : await rpc('admin_cheat_list', {lim:300}); } catch (e){ JK = {err:e.message}; }
  if (JK && !JK.err && !JK.bok) try { JK.bok = DEMO ? {on:false, saves:882, read:871, waiting:9, unread:2, last:new Date(Date.now() - 12e4).toISOString(), marks:0, back:1, back_open:0} : await rpc('admin_bok', {}); } catch (e){ JK.bok = null; }
  // (steg 180, 20261201170000_utestenging.sql and 20261201200000_utestenging_admin.sql: the warnings and the closings; null without them)
  if (JK && !JK.err && !JK.ban) try { JK.ban = DEMO ? jkBanDemo() : await rpc('admin_ban_list', {}); } catch (e){ JK.ban = null; }
  if (TAB === 'juks') render(); }
function jkBanDemo(){ const t = m => new Date(Date.now() - m * 6e4).toISOString();
  return {cfg:{auto:false, max_strikes:2, strike_days:365, keep_days:730, from_at:'infinity'}, strikes:[{who:'a1b2c3d4e5', n:3, seen:2, last:t(40)}],
    bans:[{id:2, who:'a1b2c3d4e5', name:'Havfisker88', status:'forslag', at:t(40), reason:{strikes:3}, strikes:3, note:null, refund:[{id:'cs_1', name:'Haill × 3', kr:99, paid:t(3000), pi:'pi_123', left:0.667, back:66, what:'delvis'}, {id:'cs_2', name:'Malingsdesign: totone', kr:29, paid:t(4000), pi:'pi_124', left:0, back:0, what:'varig'}]},
      {id:1, who:'0a9b8c7d6e', name:'', status:'opphevet', at:t(9000), set_at:t(8990), ended_at:t(8000), reason:{by:'admin'}, strikes:0, note:'Feil merke', refund:[]}]}; }
function jkWhy(r){ const d = r.data || {}, kr = v => nf(+v || 0, 0) + ' kr', kg = v => nf(+v || 0, 0) + ' kg';
  if (r.kind === 'ban') return 'Kontoen er stengt (se «Advarsler og stengning» over). «Fjern merket» opphever stengningen.';
  // HS5b (27.11.2026, 20261127120000_cheat_worth.sql): the mark is on what the company is worth, the current account with the savings
  // and the tax account less the loans; a mark from before it (no d.v) has only the cash and reads as it did
  if (r.kind === 'cash' && +d.v === 2){ const ch = (a, b) => +a === +b ? kr(a) : kr(a) + ' → ' + kr(b);
    return 'Kasse og konti minus lån ' + kr(d.w0) + ' → ' + kr(d.w1) + ' på ' + nf(+d.hours || 0, 1) + ' t (kassa ' + ch(d.cash0, d.cash1) + ', sparekonto og skattekonto ' + ch(d.bank0, d.bank1) + ', lån ' + ch(d.debt0, d.debt1) + ')' +
      (+d['in'] ? '. Ny båt teller ' + kr(d['in']) : '') + (+d.out ? '. Solgt båt eller hjemmel forklarer ' + kr(d.out) : '') + '. Forklart ellers: landinger ' + kr(d.land) + ', megler og kvotemarked ' + kr(d.ledger) + ', tak etter flåten ' + kr(+d.cap + (+d.bucket || 0)) +
      '. Uforklart ' + kr(d.unexplained) + ', siste døgn ' + kr(d.day) + (d.first ? '. Kontoens første lagring' : d.base === 'hist' ? '. Mot en bevart lagring' : d.base === 'kept' ? '. Mot den siste lagringen som kunne leses' : d.base === 'new' ? '. Mot et nytt spill' : '') + (d.market ? '. Båt fra megleren siden sist' : '') +
      '. ' + esc(d.types0 || '') + (d.types1 !== d.types0 ? ' → ' + esc(d.types1 || '') : ''); }
  if (r.kind === 'cash') return 'Kassa ' + kr(d.cash0) + ' → ' + kr(d.cash1) + ' på ' + nf(+d.hours || 0, 1) + ' t. Forklart: landinger ' + kr(d.land) + ', megler og kvotemarked ' + kr(d.ledger) + ', tak etter flåten ' + kr(d.cap) +
    (+d.sale ? ', solgt båt ' + kr(d.sale) : '') + (+d.equity ? '. Større flåte teller ' + kr(d.equity) : '') + (d.unexplained != null ? '. Uforklart ' + kr(d.unexplained) + ', siste døgn ' + kr(d.day) : '') + (d.first ? '. Kontoens første lagring' : '') + '. ' + esc(d.type0 || '') + (d.type1 !== d.type0 ? ' → ' + esc(d.type1 || '') : '') + ', ' + (+d.fleet1 || 1) + ' båt' + ((+d.fleet1 || 1) > 1 ? 'er' : '');
  // the race (KL3, admin_lop): the check that failed (LP_FLAG in the tab Kappløp), the leg and the numbers behind it
  // steg 159 (20261130120000_cheat_shared.sql): a game from before HS5b; the mark goes away with the first save from an updated game
  // steg 176: the audit of the books (supabase/functions/save-audit): the breaks in the chain of balances, and how much the cash less
  // everything booked has risen since the last whole save
  if (r.kind === 'bok'){ const bs = Array.isArray(d.breaks) ? d.breaks : [], rise = d.drift0 != null && d.drift1 != null ? +d.drift1 - +d.drift0 : null;
    return 'Regnskapet i lagringen stemmer ikke: ' + (bs.length ? nf(+d.n || bs.length, 0) + ' brudd i saldorekka (' + bs.map(x => (+x.jump > 0 ? '+' : '') + kr(x.jump)).join(', ') + (+d.n > bs.length ? ' …' : '') + ')' : 'ingen brudd i saldorekka') +
      (rise != null ? '. Kassa minus alt som er bokført, har gått fra ' + kr(d.drift0) + ' til ' + kr(d.drift1) : '. Første lagring som er lest for kontoen') + '. Kassa i lagringen: ' + kr(d.cash) + '. ' +
      // (15.12.2026, 20261215180000_juks_raffinert.sql: the savings and the tax account, and what is booked to them, should sum to 0)
      (d.bdrift0 != null && d.bdrift1 != null && +d.bdrift1 - +d.bdrift0 > 1000 ? 'Sparekontoen og skattekontoen har ' + kr(+d.bdrift1 - +d.bdrift0) + ' mer enn det som er bokført til dem (fra ' + kr(d.bdrift0) + ' til ' + kr(d.bdrift1) + '). ' : '') +
      (d.restore === 'ok' ? 'Satt tilbake til den siste lagringen der regnskapet stemte; merket går bort når spillet har lagret en hel lagring fra den. Skriver spillet den gamle tilbake, settes den tilbake igjen.' : d.restore === 'none' ? 'Ikke satt tilbake: kontoen har ingen bevart lagring fra før bruddet.' : 'Ikke satt tilbake.'); }
  if (r.kind === 'old') return 'Lagringen kom uten konti, lån og båttyper (et spill fra før 28.11.2026, eller et sammendrag spillet ikke fikk regnet ut), så kronene kan ikke sjekkes. Kontoen er ute av listene til den har lagret med et oppdatert spill; merket går bort av seg selv da. Kiloene teller som før i fiskarlaget, kvoten og prisene.';
  if (r.kind === 'lop') return 'Kappløpet, forsøket ' + esc(d.rid || '') + ' (' + esc(d.vtype || '') + '): ' + esc(LP_FLAG[d.k] || d.k || '') + (d.leg != null ? ', etappe ' + (+d.leg + 1) : '') +
    (d.k === 'fast' && d.h != null ? '. Seilt på ' + nf(+d.h, 2) + ' t, minst ' + nf(+d.min_h, 2) + ' t med ' + nf(+d.vmax, 1) + ' kn × trim ' + nf(+d.trim, 2) : '') +
    (d.k === 'fast' && d.least != null ? '. Tida ' + nf(+d.min, 0) + ' min, minst ' + nf(+d.least, 0) + ' min' : '') +
    (d.k === 'trk' && d.km != null ? '. ' + nf(+d.km, 1) + ' km på ' + nf(+d.h, 2) + ' t' : '') + '. «Fjern merket» setter forsøkene tilbake på tavla.';
  if (d.why === 'catch') return 'Landet ' + kg(d.landed4d) + ' på fire døgn, meldt fangst ' + kg(d.caught4d) + ' (lasten ' + kg(d.hold) + ')';
  return 'Landet ' + kg(d.kg) + ', lasten er ' + kg(d.hold) + ', og flåten kunne ha tatt ' + nf(+d.had || 0, 1) + ' laster siden sist'; }
VIEW.juks = () => {
  if (!JK){ jkLoad(); return '<p class="note">Henter …</p>'; }
  if (JK.err) return card('Juks', '<p class="warn">' + esc(JK.err) + '</p>', 'Er migreringen supabase/migrations/20261110160000_cheat_flags.sql kjørt?');
  const rows = JK.rows || [], open = rows.filter(r => !r.cleared), when = v => v ? esc(new Date(v).toLocaleString('nb-NO')) : '';
  return '<div class="grid">' + kpi('Kontoer med merke', nf(JK.open == null ? new Set(open.map(r => r.who)).size : JK.open, 0), nf(open.filter(r => !r.kept && r.kind !== 'old').length, 0) + ' ikke sett på') +
      kpi('Ute av topplistene', JK.on ? 'På' : 'Av', JK.on ? 'en konto med merke er ute' : 'merkene skrives bare') + '</div>' +
    '<div class="card"><button id="jkR">Oppdater</button> <button id="jkSw"' + (JK.on ? '' : ' class="p"') + '>' + (JK.on ? 'Slå av: la kontoer med merke stå i topplistene' : 'Slå på: hold kontoer med merke ute av topplistene') + '</button>' +
      '<p class="note">Et merke skrives når kassa, sparekontoen og skattekontoen minus lånene stiger mer enn serverens egne tall forklarer (landingene, megleren, kvotemarkedet, en båt eller hjemmel som er solgt, og et tak per time etter flåten) med over 300 000 kr på et døgn, eller når en konto lander mer enn flåten kan ha tatt eller har meldt som fangst. For kronene teller en ny båt som penger som må ha vært der; penger flyttet mellom kontoene, et lån og et avdrag er ikke en økning, og en lagring fra et spill som ikke er oppdatert ennå, sjekkes ikke for kroner; fra 6.12.2026 får kontoen da merket «Utdatert spill», som bare holder den ute av listene og går bort av seg selv ved første lagring fra et oppdatert spill (du varsles ikke om det, og det telles ikke over). Lagringen og landingen tas imot som før, ingenting slettes, og spilleren får ingen beskjed. Med bryteren på er en konto med merke ute av topplistene, fiskarlagets mål, «Ukas beste fisker», summen for åpen gruppe og prisene og fangsten andre ser på mottakene og feltene, men ser seg selv som før. «Fjern merket» tar kontoen inn igjen. «La stå» betyr at du har sett på det, og kontoen blir ute.</p></div>' +
    (JK.bok ? '<div class="card"><b>Regnskapet i lagringene</b> <button id="jkBok"' + (JK.bok.on ? '' : ' class="p"') + '>' + (JK.bok.on ? 'Slå av: bare merk, ikke sett tilbake' : 'Slå på: sett tilbake av seg selv') + '</button>' +
      '<p class="note">Serveren leser regnskapet inne i hver lagring hvert femte minutt: saldorekka skal henge sammen, og kassa minus alt som er bokført, skal aldri stige. Et brudd er et merke av typen «Regnskapet», uansett beløp. ' +
      (JK.bok.on ? 'Bryteren er på: lagringen settes tilbake til den siste bevarte fra før bruddet av seg selv, spilleren får beskjed på skjermen, og merket går bort når spillet har lagret derfra.' : 'Bryteren er av: et brudd merkes bare, og «Sett tilbake» på merket setter den ene kontoen tilbake. De bevarte lagringene fra etter bruddet tas da bort, og lagringen som byttes ut, tas vare på.') +
      ' Lest: ' + nf(+JK.bok.read || 0, 0) + ' av ' + nf(+JK.bok.saves || 0, 0) + ' lagringer, ' + nf(+JK.bok.waiting || 0, 0) + ' venter' + (+JK.bok.unread ? ', ' + nf(+JK.bok.unread, 0) + ' kunne ikke leses' : '') + (JK.bok.last ? ', sist ' + when(JK.bok.last) : ', aldri kjørt (er Edge Function save-audit ute?)') +
      '. Satt tilbake: ' + nf(+JK.bok.back || 0, 0) + (+JK.bok.back_open ? ' (' + nf(+JK.bok.back_open, 0) + ' venter på at spillet lagrer)' : '') + '.</p></div>' : '') +
    jkBanCard(when) +
    (rows.length ? card('Merkene', '<table><tr><th>Konto</th><th>Hva</th><th>Over</th><th>Ganger</th><th>Sist</th><th></th></tr>' + rows.map(r => '<tr class="jkrow' + (r.cleared ? ' jkoff' : '') + '"><td>' + esc(r.who) +
        (r.name || r.boat ? '<br><span class="note">' + esc(r.name || '') + (r.name && r.boat ? ' · ' : '') + (r.boat ? '«' + esc(r.boat) + '»' : '') + (r.guest ? ' (gjest)' : '') + '</span>' : '') + '</td><td>' + (r.kind === 'cash' ? 'Kronene' : r.kind === 'bok' ? 'Regnskapet' : r.kind === 'lop' ? 'Kappløpet' : r.kind === 'old' ? 'Utdatert spill' : r.kind === 'ban' ? 'Stengt' : 'Landingene') + '</td><td>' +
        (r.kind === 'old' || r.kind === 'ban' ? '–' : nf(+r.over || 0, 0) + (r.kind === 'cash' || r.kind === 'bok' ? ' kr' : r.kind === 'lop' ? ' min' : ' kg')) + '</td><td>' + nf(+r.n || 1, 0) + '</td><td class="note">' + when(r.last) + '</td><td>' +
        (r.cleared ? '<span class="note">Fjernet ' + when(r.cleared) + '</span>' : r.kind === 'old' ? '<span class="note">Går bort av seg selv</span>' : (r.kept ? '<span class="warn">Står, sett ' + when(r.kept) + '</span> ' : '<button data-jkkeep="' + (+r.id) + '">La stå</button> ') + (r.kind === 'bok' && (r.data || {}).restore !== 'ok' ? '<button data-jkback="' + (+r.id) + '">Sett tilbake</button> ' : '') + (r.kind === 'bok' && JK.ban && !(JK.ban.bans || []).some(b => b.who === r.who && b.status === 'aktiv') ? '<button data-jkban="' + esc(r.who) + '">Steng kontoen</button> ' : '') + '<button data-jkclr="' + (+r.id) + '">Fjern merket</button>') + '</td></tr><tr class="jkd' + (r.cleared ? ' jkoff' : '') + '"><td colspan="6" class="note">' + jkWhy(r) + '</td></tr>').join('') + '</table>',
        'Kontoen vises med den offentlige ID-en (den samme som under Brukernavn). «Over» er det største som er sett mens merket har stått, og «Ganger» hvor mange lagringer eller landinger som gikk over.')
      : '<p class="note">Ingen merker.</p>');
};
// steg 180: the warnings, the proposals to close, the closed accounts and what each is to be paid back (paid back in Stripe by hand;
// the webhook marks the purchase refunded)
function jkBanCard(when){
  const B = JK.ban; if (!B) return '';
  const c = B.cfg || {}, fromSet = c.from_at && c.from_at !== 'infinity', bans = B.bans || [], open = bans.filter(b => b.status === 'forslag' || b.status === 'aktiv');
  const st = {forslag:'<span class="warn">Forslag</span>', aktiv:'<b>Stengt</b>', avvist:'Avvist', opphevet:'Opphevet', utlopt:'Utløpt'};
  const refund = b => { const r = (b.refund || []).filter(x => x.what !== 'brukt'); if (!r.length) return '<span class="note">' + (b.gone ? 'Kontoen er slettet, og kjøpene står uten konto: finn betalingene i Stripe.' : 'Ingen betalte kjøp å refundere.') + '</span>';
    const sum = r.reduce((a, x) => a + (+x.back || 0), 0);
    return '<table><tr><th>Kjøp</th><th>Betalt</th><th>Pris</th><th>Igjen</th><th>Tilbake</th><th></th></tr>' + r.map(x => '<tr><td>' + esc(x.name || x.product || '') + '</td><td class="note">' + when(x.paid) + '</td><td>' + nf(+x.kr || 0, 0) + ' kr</td><td>' +
      (x.what === 'varig' ? 'varig (beholdes)' : x.what === 'refundert' ? 'refundert ' + nf(+(x.done || {}).kr || 0, 0) + ' kr ' + when((x.done || {}).at) : nf((+x.left || 0) * 100, 0) + ' %') + '</td><td><b>' + nf(+x.back || 0, 0) + ' kr</b></td><td>' +
      (x.pi && +x.back > 0 ? '<a href="https://dashboard.stripe.com/payments/' + encodeURIComponent(x.pi) + '" target="_blank" rel="noopener">Refunder i Stripe</a> <button data-bnback="' + esc(x.id) + '" data-bnkr="' + (+x.back) + '">Merk som refundert</button>' : '') + '</td></tr>').join('') +
      '</table><p class="note">Til sammen ' + nf(sum, 0) + ' kr, regnet fra da kontoen ble stengt. Refunder beløpet i Stripe, og trykk så «Merk som refundert» (Stripe merker bare en refusjon av hele prisen selv). En trim kjøpt oppå en som gikk, regnes her fra da den ble startet, så den kan stå for lavt. Kosmetikk beholdes.</p>'; };
  return '<div class="card"><b>Advarsler og stengning</b> <span class="note">(steg 180)</span>' +
    '<p class="note">Hvert nytt brudd i regnskapet er én advarsel når spilleren har fått den forrige; lagringen settes tilbake og spillet sier «advarsel 1 av ' + nf(+c.max_strikes || 0, 0) + '». Beviset etter siste advarsel gir et forslag her; du stenger eller avviser. En stengt konto kan ikke lagre i skyen eller skrive til det som deles, er ute av listene, og annonsene og budene går tilbake. En advarsel teller i ' + nf(+c.strike_days || 0, 0) + ' dager, en stengning står i ' + nf(+c.keep_days || 0, 0) + ' dager.</p>' +
    '<p>' + (fromSet ? 'Advarslene telles fra <b>' + when(c.from_at) + '</b>.' : '<span class="warn">Advarslene telles ikke ennå:</span> sett datoen vilkårene gjelder fra (15. januar 2027 etter varselet).') +
      ' <label>Fra <input type="date" id="jkFrom" value="' + (fromSet ? esc(new Date(c.from_at).toLocaleDateString('sv-SE', {timeZone:'Europe/Oslo'})) : '2027-01-15') + '"></label> <button id="jkFromSet">Sett datoen</button>' +
      ' · Et menneske stenger alltid (vilkårene § 10, GDPR art. 22).</p>' +
    (open.length ? '<table><tr><th>Konto</th><th>Status</th><th>Advarsler</th><th>Når</th><th></th></tr>' + open.map(b => '<tr><td>' + esc(b.who) + (b.name ? '<br><span class="note">' + esc(b.name) + '</span>' : '') + (b.gone ? '<br><span class="note">kontoen er slettet</span>' : '') + '</td><td>' + (st[b.status] || esc(b.status)) +
        (b.note ? '<br><span class="note">' + esc(b.note) + '</span>' : '') + (b.reason && b.reason.why === 'epost' ? '<br><span class="warn">Samme e-post som den stengte kontoen ' + esc(b.reason.who || '') + '</span>' : '') +
        (b.status === 'aktiv' ? '<br><span class="note">' + (b.hmac ? 'E-posten står på sperrelista' : 'E-posten er ikke på sperrelista ennå') + '</span>' : '') + '</td><td>' + nf(+b.strikes || 0, 0) + '</td><td class="note">' + when(b.set_at || b.at) + '</td><td>' +
        (b.status === 'forslag' ? '<button class="p" data-bnset="' + (+b.id) + '">Steng</button> <button data-bnno="' + (+b.id) + '">Avvis</button>' : '<button data-bnlift="' + (+b.id) + '">Opphev</button>') + '</td></tr><tr><td colspan="5">' + refund(b) + '</td></tr>').join('') + '</table>'
      : '<p class="note">Ingen forslag eller stengte kontoer.</p>') +
    (bans.length > open.length ? '<p class="note">Avsluttet: ' + bans.filter(b => !open.includes(b)).map(b => esc(b.who) + ' ' + (st[b.status] || esc(b.status)).replace(/<[^>]+>/g, '') + ' ' + when(b.ended_at)).join(' · ') + '</p>' : '') +
    ((B.strikes || []).length ? '<p class="note">Advarsler som teller: ' + B.strikes.map(x => esc(x.who) + ' ' + nf(+x.n, 0) + ' (sett ' + nf(+x.seen, 0) + ')').join(' · ') + '</p>' : '') + '</div>';
}
function jkWire(){
  const bnAct = (sel, key, fn, args, ask, need) => document.querySelectorAll(sel).forEach(b => b.onclick = async () => { const why = ask ? prompt(ask) : ''; if (ask && why === null) return; if (need && !String(why).trim()){ alert('Skriv begrunnelsen.'); return; } b.disabled = true;
    try { if (!DEMO){ const r = await rpc(fn, args(+b.dataset[key], why)); if (r === false) alert('Det er gjort allerede, eller raden finnes ikke lenger.'); } JK = DEMO ? JK : null; render(); } catch (e){ b.disabled = false; alert(e.message); } });
  bnAct('[data-bnset]', 'bnset', 'admin_ban_set', (id, why) => ({bid:id, ok:true, why:why || null}), 'Steng kontoen? Skriv begrunnelsen. Spilleren ser den i spillet og kan klage:', true);
  document.querySelectorAll('[data-bnback]').forEach(b => b.onclick = async () => { const v = prompt('Hvor mange kroner er refundert i Stripe for dette kjøpet?', b.dataset.bnkr); if (v === null) return; const kr = Math.round(+String(v).replace(',', '.'));
    if (!(kr >= 0)){ alert('Skriv et beløp i kroner.'); return; } b.disabled = true;
    try { if (!DEMO){ const r = await rpc('admin_ban_refunded', {pid_:b.dataset.bnback, kr}); if (r === false) alert('Kjøpet er merket allerede, eller kontoen er ikke stengt.'); } JK = DEMO ? JK : null; render(); } catch (e){ b.disabled = false; alert(e.message); } });
  bnAct('[data-bnno]', 'bnno', 'admin_ban_set', (id, why) => ({bid:id, ok:false, why:why || null}), 'Avvise forslaget? Skriv gjerne hvorfor:');
  bnAct('[data-bnlift]', 'bnlift', 'admin_ban_lift', (id, why) => ({bid:id, why:why || null}), 'Oppheve stengningen? Skriv hvorfor:');
  document.querySelectorAll('[data-jkban]').forEach(b => b.onclick = async () => { const why = prompt('Steng kontoen ' + b.dataset.jkban + ' nå? Skriv begrunnelsen. Spilleren ser den i spillet og kan klage:'); if (!why) return; b.disabled = true;
    try { if (!DEMO){ const r = await rpc('admin_ban_new', {who:b.dataset.jkban, why}); if (!r || !r.ok) alert(r && r.why === 'already' ? 'Kontoen er stengt allerede.' : 'Fant ikke kontoen.'); } JK = DEMO ? JK : null; render(); } catch (e){ b.disabled = false; alert(e.message); } });
  const fs = $('#jkFromSet'); if (fs) fs.onclick = async () => { const v = $('#jkFrom').value; if (!v || !confirm('Telle advarsler fra ' + v + '? Gjør det først når vilkårene som sier det, gjelder.')) return; fs.disabled = true;
    try { if (!DEMO) await rpc('admin_ban_cfg', {from_at:new Date(v + 'T00:00:00').toISOString()}); else JK.ban.cfg.from_at = v; /* (midnight where the admin is: Norway) */ JK = DEMO ? JK : null; render(); } catch (e){ fs.disabled = false; alert(e.message); } };
  if ($('#jkR')) $('#jkR').onclick = () => { JK = null; render(); };
  const sw = $('#jkSw'); if (sw) sw.onclick = async () => { if (!JK.on && !confirm('Slå på? Kontoer med et merke som ikke er fjernet, blir da borte fra topplistene for alle andre.')) return;
    sw.disabled = true; try { if (!DEMO) await rpc('admin_cfg_set', {ck:'cheat_on', cv:!JK.on}); else JK.on = !JK.on; JK = DEMO ? JK : null; } catch (e){ alert(e.message); } render(); };
  const act = (sel, key, fn, demo) => document.querySelectorAll(sel).forEach(b => b.onclick = async () => { b.disabled = true;
    try { if (!DEMO) await rpc(fn, {fid:+b.dataset[key]}); else demo(JK.rows.find(r => r.id === +b.dataset[key])); JK = DEMO ? JK : null; render(); } catch (e){ b.disabled = false; alert(e.message); } });
  act('[data-jkkeep]', 'jkkeep', 'admin_cheat_keep', r => { r.kept = new Date().toISOString(); });
  const bk = $('#jkBok'); if (bk) bk.onclick = async () => { if (!JK.bok.on && !confirm('Slå på? Da settes en lagring med brudd i regnskapet tilbake av seg selv, uten at du ser på den først.')) return;
    bk.disabled = true; try { if (!DEMO){ await rpc('admin_bok_set', {on_:!JK.bok.on}); JK = null; } else JK.bok.on = !JK.bok.on; } catch (e){ alert(e.message); } render(); };
  document.querySelectorAll('[data-jkback]').forEach(b => b.onclick = async () => { if (!confirm('Sette lagringen tilbake til den siste bevarte fra før bruddet? Det spilleren har gjort siden, går tapt.')) return; b.disabled = true;
    try { const r = DEMO ? 'ok' : await rpc('admin_bok_restore', {fid:+b.dataset.jkback}); if (r !== 'ok') alert(r === 'none' ? 'Kontoen har ingen bevart lagring fra før bruddet. Den kan ikke settes tilbake herfra.' : 'Merket finnes ikke lenger.'); JK = DEMO ? JK : null; render(); } catch (e){ b.disabled = false; alert(e.message); } });
  act('[data-jkclr]', 'jkclr', 'admin_cheat_clear', r => { r.cleared = new Date().toISOString(); JK.open = new Set(JK.rows.filter(x => !x.cleared).map(x => x.who)).size; });
}
