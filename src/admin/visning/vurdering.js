// ---------- the judgement of what waits for a person (15.12.2026, Jonas: «et slags varslingspanel i dashboardet … som viser slike
// avgjørelser som må tas, med begrunnelse og vurdering»; supabase/migrations/20261215180000_juks_raffinert.sql, admin_juks_todo) ----------
// Pure functions of the rows admin_juks_todo and admin_ban_list give: no page, no state, so tests/unit/juksvurdering.test.mjs runs
// them as they are. Each answers {lvl, txt, act}: lvl 'bevis' (the books prove it), 'sannsynlig', 'uklart' or 'falsk' (most likely a
// real game); txt the reason in a sentence or two; act the button recommended: 'steng' (close the account), 'fjern' (take the mark
// away), 'la' (let it stand) or 'sett' (seen). The rules come from the marks of 30.11–15.12.2026 (the økt's review that day): a
// break in the books is a proof; the check of the kroner was wrong where the books were whole and little was over; the landings were
// wrong where the account was made just before. A person decides; the page only says what the numbers point to.
const AV_BIG = 1e6;   // kroner: above this a proof that cannot be set back is recommended closed (the money stays in the game)
function avKr(v){ return String(Math.round(+v || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' kr'; }
function avKg(v){ const x = +v || 0; return x >= 10000 ? String(Math.round(x / 100) / 10).replace('.', ',') + ' t' : String(Math.round(x)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' kg'; }
// what was landed and reported on the days after the mark was set (catch_day keeps 30 days)
function avAfter(m){ const d0 = String(m.at || '').slice(0, 10), D = Array.isArray(m.days) ? m.days : [];
  return D.filter(x => String(x.d) > d0).reduce((a, x) => ({l:a.l + (+x.l || 0), c:a.c + (+x.c || 0), n:a.n + 1}), {l:0, c:0, n:0}); }
function avJudge(m, start){
  const d = m.data || {}, others = m.others || [], shadow = m.shadow || [], A = m.audit || null, over = +m.over || 0;
  const booksWhole = !!(A && A.drift != null && !others.includes('bok'));
  const proofAct = (big, restored) => restored ? 'la' : big ? 'steng' : 'la';
  if (m.kind === 'bok'){
    const bs = Array.isArray(d.breaks) ? d.breaks.length : 0, bank = d.bdrift1 != null && d.bdrift0 != null && +d.bdrift1 - +d.bdrift0 > 1000, restored = d.restore === 'ok', none = d.restore === 'none';
    const what = bank && !bs ? 'penger på sparekontoen eller skattekontoen som aldri er bokført der' : bs ? 'kroner i kassa uten postering (brudd i saldorekka)' : 'kassa har steget mer enn det som er bokført';
    // (only 'none' says there is nothing to go back to; with the switch bok_cfg off nothing was tried, and «Sett tilbake» in Juks can)
    return {lvl:'bevis', act:proofAct(over >= AV_BIG && none, restored),
      txt:'Lagringen er endret utenfor spillet: ' + what + ', ' + avKr(over) + '. ' + (restored ? 'Den er satt tilbake av seg selv, og merket går bort når spillet har lagret derfra.'
        : over >= AV_BIG && none ? 'Den kan ikke settes tilbake (ingen bevart lagring fra før), og pengene blir stående i spillet. Anbefaler å stenge kontoen.'
        : !none ? 'Ikke satt tilbake ennå: prøv «Sett tilbake» i fanen Juks, og la merket stå så kontoen holdes ute av listene.'
        : 'Ikke satt tilbake ennå. Beløpet er lite: la merket stå, så holdes kontoen ute av listene.')};
  }
  if (m.kind === 'cash'){
    if (others.includes('bok')) return {lvl:'bevis', act:proofAct(over >= AV_BIG, false), txt:'Regnskapet i lagringen bekrefter det (eget merke «Regnskapet» på samme konto).' + (over >= AV_BIG ? ' Anbefaler å stenge kontoen.' : '')};
    // (the shadow's bank0 is a rule on trial: the bank may have had money before its bookings came, 27.10.2026, so it points, it proves nothing)
    if (shadow.includes('bank0')) return {lvl:'sannsynlig', act:'la', txt:'Revisjonen fant penger på sparekontoen eller skattekontoen som aldri er bokført der (første lesing, regelen prøves). La merket stå og se om spillet ellers ser ekte ut.'};
    const v2 = +d.v === 2, inn = +d['in'] || 0, out = +d.out || 0, cashStill = v2 && Math.abs((+d.cash1 || 0) - (+d.cash0 || 0)) < 1000, bankUp = (+d.bank1 || 0) - (+d.bank0 || 0);
    if (v2 && cashStill && !inn && bankUp > 0.8 * (+d.unexplained || 0) && bankUp > 300000 && !(A && A.bdrift != null))
      return {lvl:'sannsynlig', act:'la', txt:'Pengene kom på sparekontoen eller skattekontoen (' + avKr(bankUp) + ') mens kassa sto stille. Spillet flytter aldri penger dit uten å bokføre det. Revisjonen leser bankkontoene fra 15.12.2026 og svarer ved neste lagring.'};
    if (booksWhole && A.bdrift != null && over < 100000) return {lvl:'falsk', act:'fjern', txt:'Bare ' + avKr(over) + ' over grensa, og regnskapet i lagringen henger sammen, også for bankkontoene. Trolig et ekte spill (for eksempel et båtkjøp med lån rett etter en lang økt).'};
    if (booksWhole && !inn && !out && A.bdrift != null && !shadow.includes('bank0'))
      return {lvl:'falsk', act:'fjern', txt:'Ingen båt kjøpt eller solgt, og både kassa og bankkontoene stemmer med regnskapet i lagringen. Pengene har trolig en forklaring serveren ikke kjenner.'};
    if (over >= 50 * AV_BIG) return {lvl:'sannsynlig', act:'la', txt:avKr(over) + ' uforklart er langt mer enn noe spill tjener. Regnskapet i lagringen er ikke lest ennå.'};
    return {lvl:'uklart', act:'la', txt:(inn ? 'En båt til ' + avKr(inn) + ' kom til; regnskapet viser ikke båtene. ' : '') + (A && A.drift != null ? 'Regnskapet i lagringen henger sammen.' : 'Regnskapet i lagringen er ikke lest ennå.') + ' La merket stå og se igjen.'};
  }
  if (m.kind === 'land' && d.why === 'fleet'){
    // (the mark itself in the account's first hour, and the first landing not from before the account: a guest's merged game can be)
    const made = Date.parse(m.created || ''), first = Date.parse(m.first_land || ''), at = Date.parse(m.at || '');
    if (isFinite(made) && isFinite(first) && isFinite(at) && first >= made - 6e4 && at >= made && at - made < 36e5 && +d.kg <= +d.hold)
      return {lvl:'falsk', act:'fjern', txt:'Kontoen ble laget like før: et spill fra før registreringen sendte leveringene sine på én gang, hver høyst en last. Serveren tar det fra 15.12.2026.'};
    if (+d.kg > +d.hold) return {lvl:'sannsynlig', act:'la', txt:'Én levering på ' + avKg(d.kg) + ' er større enn lasterommet (' + avKg(d.hold) + ').'};
    return {lvl:'uklart', act:'la', txt:'Flere laster enn båten rakk på tida. Kan være et spill som har stått lenge uten nett.'};
  }
  if (m.kind === 'land'){
    const r = (+d.landed4d || 0) / Math.max(+d.caught4d || 0, 1), af = avAfter(m);
    if (r >= 6) return {lvl:'sannsynlig', act:'la', txt:'Leverte ' + avKg(d.landed4d) + ' på fire døgn, men meldte bare ' + avKg(d.caught4d) + ' fangst (' + String(Math.round(r * 10) / 10).replace('.', ',') + ' ganger).'};
    if (af.n && af.l > 0 && af.l <= 2 * af.c + 1000) return {lvl:'falsk', act:'fjern', txt:'Like over grensa (' + String(Math.round(r * 10) / 10).replace('.', ',') + ' ganger meldt fangst), og siden merket har leveringene og fangsten stemt (' + avKg(af.l) + ' mot ' + avKg(af.c) + ').'};
    return {lvl:'uklart', act:'la', txt:'Leverte ' + String(Math.round(r * 10) / 10).replace('.', ',') + ' ganger meldt fangst. ' + (af.n ? 'Etter merket: ' + avKg(af.l) + ' levert mot ' + avKg(af.c) + ' meldt.' : 'Ingen tall fra dagene etter ennå.')};
  }
  if (m.kind === 'lop') return {lvl:'uklart', act:'la', txt:'Kappløpet: se forsøket i fanen Kappløp.'};
  return {lvl:'uklart', act:'la', txt:''};
}
function avJudgeShadow(s){
  const d = s.data || {}, over = +s.over || 0;
  if (s.kind === 'bank0') return {lvl:over >= AV_BIG ? 'sannsynlig' : 'uklart', act:'sett',
    txt:'Revisjonen leste kontoen første gang: ' + avKr(d.bdrift) + ' på sparekontoen og skattekontoen er aldri bokført der, i et spill der regnskapet er helt fra start. Ingen merke er satt: regelen prøves, fordi banken kan ha fått penger før posteringene kom (27.10.2026). Se på kontoen i Juks før noe gjøres.'};
  if (s.kind === 'land3t') return {lvl:'uklart', act:'sett',
    txt:'Den strengere fangstregelen (prøves, gir ingen merke): leverte ' + avKg(d.landed4d) + ' på fire døgn mot ' + avKg(d.caught4d) + ' meldt. Se om den treffer riktig.'};
  return {lvl:'uklart', act:'sett', txt:''};
}
function avJudgeBan(b){
  return {lvl:'bevis', act:'steng', txt:'Nytt brudd i regnskapet etter ' + (+b.strikes || 0) + ' advarsler. Vilkårene sier at et menneske avgjør om kontoen stenges.'};
}
