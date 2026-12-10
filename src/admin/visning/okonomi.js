// ---------- the missions' economy (supabase/migrations/20261017120000_turokonomi.sql): each player's income from missions against
// landings (the brake in the game aims at about 30 %), and saves where the cash rose more than the logged landings and missions ----------
let TURE = null;
// ---- the shop closed for new accounts (P5, 10.11.2026, supabase/migrations/20261110170000_shop_gate.sql): the accounts made after
// the switch was turned see «on sale soon» and get no quote; those that were there keep the shop ----------
let SG = null;
async function sgLoad(){ await null; try { SG = DEMO ? {from:null, n:0} : await rpc('admin_shop_gate', {}); } catch (e){ SG = {err:e.message}; } if (TAB === 'penger') render(); }
function sgCard(){
  if (!SG){ sgLoad(); return card('Butikken for nye spillere', '<p class="note">Henter …</p>'); }
  if (SG.err) return card('Butikken for nye spillere', '<p class="note">' + esc(SG.err) + '</p>');
  return card('Butikken for nye spillere', '<p>' + (SG.from ? 'Stengt for kontoer laget etter <b>' + esc(new Date(SG.from).toLocaleString('nb-NO')) + '</b>. Kontoer som holdes ute: <b>' + nf(SG.n, 0) + '</b>. De ser «Snart i salg».'
    : 'Åpen for alle kontoer.') + '</p><button id="sgSw"' + (SG.from ? ' class="p"' : '') + '>' + (SG.from ? 'Åpne butikken for alle' : 'Steng butikken for nye kontoer fra nå') + '</button>',
    'Kontoene som fantes da bryteren ble slått på, beholder butikken og alt de har kjøpt. Velkomstgaven gis som før.');
}
// ---- hops paid for and not made (HO3, 12.11.2026, supabase/migrations/20261112200000_hopp.sql admin_hop_void): the game marked them for
// a refund (hop_void), the player was told the money comes back; refunded at Stripe, shop_refund takes the grant back and it leaves the list
let HV = null;
async function hvLoad(){ await null; try { HV = DEMO ? [] : await rpc('admin_hop_void', {}); } catch (e){ HV = {err:e.message}; } if (TAB === 'penger') render(); }
function hvCard(){
  const t = 'Hopp som ikke ble gjort (refunderes i Stripe)';
  if (!HV){ hvLoad(); return card(t, '<p class="note">Henter …</p>'); }
  if (HV.err) return card(t, '<p class="note">' + esc(HV.err) + '</p>');
  if (!HV.length) return card(t, '<p class="note">Ingen. Et betalt hopp som spillet ikke kunne gjøre, står her til det er refundert.</p>');
  return card(t, table(HV, [['at', 'Merket', v => esc(v ? new Date(v).toLocaleString('nb-NO') : '')], ['kr', 'Kr'], ['min', 'Min'], ['why', 'Hvorfor'], ['session', 'Stripe-økt'], ['pi', 'Betaling']]),
    'Spilleren har fått beskjed om at pengene betales tilbake. Refunder betalingen i Stripe; da tar webhooken tilbake hoppet, og raden forsvinner.');
}
function sgWire(){
  const sw = $('#sgSw'); if (sw) sw.onclick = async () => { const close = !SG.from;
    if (!confirm(close ? 'Stenge butikken for alle kontoer som lages fra nå?' : 'Åpne butikken for alle kontoer, også de som har vært holdt ute?')) return;
    sw.disabled = true; try { SG = DEMO ? {from:close ? new Date().toISOString() : null, n:0} : await rpc('admin_shop_gate_set', {closed:close}); } catch (e){ alert(e.message); } render(); };
}
async function turLoad(){ await null; try { TURE = DEMO ? {share:[], flags:[]} : {share:await rpc('admin_tur_share', {days:Math.min(90, DAYS)}), flags:await rpc('admin_cash_flags', {lim:100})}; } catch (e){ TURE = {err:e.message}; } TURE.days = Math.min(90, DAYS); if (TAB === 'okonomi') render(); }
function turCards(){
  if (!TURE || (TURE.days !== Math.min(90, DAYS) && !TURE.err)){ if (!TURE || !TURE.loading){ TURE = {loading:true, days:-1}; turLoad(); } return card('Oppdrag og fangst', '<p class="note">Henter …</p>'); }
  if (TURE.err) return card('Oppdrag og fangst', '<p class="warn">' + esc(TURE.err) + '</p>', 'Er migreringen supabase/migrations/20261017120000_turokonomi.sql kjørt?');
  const sh = (TURE.share || []).map(r => Object.assign({}, r, {pct:(r.tur + r.fish) > 0 ? r.tur / (r.tur + r.fish) : 0}));
  return card('Oppdrag og fangst per spiller', table(sh, [['player', 'Spiller'], ['boat', 'Båt'], ['tur', 'Oppdrag (kr)', v => nf(v, 0)], ['fish', 'Fangst (kr)', v => nf(v, 0)], ['pct', 'Andel oppdrag', v => pct(v)], ['shown', 'Tavler sett', v => v == null ? '–' : v], ['taken', 'Tatt', v => v == null ? '–' : v], ['done', 'Fullført'], ['dropped', 'Gitt fra seg', v => v == null ? '–' : v], ['due', 'Frist ute', v => v == null ? '–' : v], ['failed', 'Feilet ellers'], ['frac', 'Brukt av fristen', v => v == null ? '–' : pct(v)]]), 'Fra hendelsene (bare spillere som har sagt ja til statistikk). Bremsen i spillet sikter mot rundt 30 % per spilluke; beløp for oppdrag finnes fra 17.10.2026, og tavler sett, gitt fra seg, frist ute og brukt av fristen (snitt for de fullførte) fra 30.10.2026 (migreringen 20261030120000_tur_how.sql).') +
    card('Mistenkelige pengehopp', table(TURE.flags, [['at', 'Tid', v => esc(new Date(v).toLocaleString('nb-NO'))], ['player_id', 'Spiller'], ['cash0', 'Før', v => nf(v, 0)], ['cash1', 'Etter', v => nf(v, 0)], ['delta', 'Økning', v => nf(v, 0)], ['explained', 'Forklart av salg og oppdrag', v => nf(v, 0)], ['game_dt', 'Spillminutter']]), 'En lagring der kassa steg mer enn 300 000 kr og mer enn dobbelt så mye som loggede salg og oppdrag. Bare et flagg: ingenting avvises eller tas fra noen.');
}
// ---------- the sea and the fleet (B4 of docs/planer/bestand-og-flaate.md, supabase/migrations/20261102120000_register.sql): the players'
// share of each group quota (when one passes share_limit, 1 %, the stock and the year's catch should be moved to the server: turn on
// stock_server and lay in the stock rows), the closed group's register (NPC owners left per quota length), and the switch ----------
// the group quotas to measure against, t: 2026 from J-161-2026 § 5 and § 2; 2027 from the game's chain at HI's advice (codChain in
// 03d-quota.js with the total quota at the advice: the agreed one may come up to 8 % over), so a share from 2027 is a little high
const HAVQ = {2026:{'open:torsk':9257, 'lukket:torsk':72945, 'open:hyse':78289, 'lukket:hyse':78289, 'open:sei':150770, 'lukket:sei':150770},
  2027:{'open:torsk':10537, 'lukket:torsk':84738, 'open:hyse':94000, 'lukket:hyse':94000, 'open:sei':114000, 'lukket:sei':114000}};
let HAV = null, HAVY = new Date().getUTCFullYear();
async function havLoad(){ await null; try { HAV = DEMO ? {grp:[{acc:'open', sp:'torsk', t:12.4, n:9}], open_boats:9, reg:{u7:298, h7:280, h8:229, h9:200, h10:162, h14:291, h20:103}, reg_total:{u7:300, h7:280, h8:230, h9:200, h10:162, h14:291, h20:103}, cfg:{stock_server:false, share_limit:0.01}, stock:[]} : await rpc('admin_share', {y:HAVY}); } catch (e){ HAV = {err:e.message}; } if (TAB === 'okonomi') render(); }
function havCards(){
  if (!HAV){ HAV = {loading:true}; havLoad(); return card('Havet og flåten', '<p class="note">Henter …</p>'); }
  if (HAV.loading) return card('Havet og flåten', '<p class="note">Henter …</p>');
  if (HAV.err) return card('Havet og flåten', '<p class="warn">' + esc(HAV.err) + '</p>', 'Er migreringen supabase/migrations/20261102120000_register.sql kjørt?');
  const Q = HAVQ[HAVY] || HAVQ[2027], lim = +(HAV.cfg && HAV.cfg.share_limit) || 0.01, on = !!(HAV.cfg && HAV.cfg.stock_server);
  const rows = (HAV.grp || []).map(r => { const q = Q[r.acc + ':' + r.sp] || 0, sh = q ? r.t / q : 0; return Object.assign({}, r, {q, sh, over:sh >= lim}); });
  const over = rows.filter(r => r.over);
  const reg = Object.keys(HAV.reg_total || {}).map(k => ({id:k, left:(HAV.reg || {})[k], total:HAV.reg_total[k], players:HAV.reg_total[k] - ((HAV.reg || {})[k] || 0)}));
  return card('Spillernes andel av gruppekvoten ' + HAVY, (over.length ? '<p class="warn">Spillerne har passert ' + pct(lim) + ' av gruppekvoten i ' + over.map(r => r.acc + ' ' + r.sp).join(', ') + '. Bestanden og årets fangst bør flyttes til serveren (bryteren under).</p>' : '<p class="note">Under ' + pct(lim) + ' i alle grupper: bestanden kan bli i spillet.</p>') +
      table(rows, [['acc', 'Gruppe', v => v === 'open' ? 'Åpen' : 'Lukket'], ['sp', 'Art'], ['t', 'Spillerne (t)', v => nf(v, 1)], ['q', 'Gruppekvote (t)', v => nf(v, 0)], ['sh', 'Andel', v => pct(v)], ['n', 'Spillere']]) +
      '<p>Aktive spillere i åpen gruppe (90 dager): <b>' + nf(HAV.open_boats, 0) + '</b>; de tar plassen til like mange av flåtens virtuelle båter.</p>',
      'Gruppekvotene ' + (HAVQ[HAVY] ? HAVY : 2027) + (HAVY >= 2027 ? ' er spillets kjede ved rådet (avtalt kvote kan bli inntil 8 % høyere)' : ' er J-161-2026') + '. For hyse og sei er det Norges kvote.') +
    card('Registeret i lukket gruppe', table(reg, [['id', 'Hjemmelslengde', v => ({u7:'under 7 m', h7:'7–7,9 m', h8:'8–8,9 m', h9:'9–9,9 m', h10:'10–10,9 m', h14:'14–14,9 m', h20:'20–20,9 m'})[v] || esc(v)], ['total', 'Hjemler'], ['players', 'Hos spillere'], ['left', 'NPC-eiere igjen']]), 'En spiller uten landing eller kjøp på 90 dager gir plassen tilbake.') +
    card('Bestanden på serveren', '<p>Bryteren: <b>' + (on ? 'på' : 'av') + '</b> <button id="havSw">' + (on ? 'Slå av' : 'Slå på') + '</button></p>' +
      table(HAV.stock, [['sp', 'Art'], ['y', 'År'], ['ssb', 'Gytebestand (t)', v => nf(v, 0)], ['tac', 'Totalkvote (t)', v => nf(v, 0)], ['adv', 'Råd (t)', v => nf(v, 0)]]) +
      '<p><select id="havSp"><option>torsk</option><option>hyse</option><option>sei</option><option>blakveite</option></select> <input id="havY" type="number" value="' + (HAVY + 1) + '" style="width:5em"> ' +
      '<input id="havSsb" type="number" placeholder="gytebestand t" style="width:9em"> <input id="havTac" type="number" placeholder="totalkvote t" style="width:9em"> <input id="havAdv" type="number" placeholder="råd t" style="width:8em"> <button id="havSet">Lagre år</button></p>',
      'Når bryteren er på, bruker alle spill denne bestanden og totalkvoten for årene som står her, i stedet for hver lagrings egen modell. Legg inn årene før den slås på.');
}
// ---------- Kvotemarkedet (KM5, steg 64; supabase/migrations/20261108230000_kvotemarked.sql admin_km and 20261112130000_km5.sql
// admin_km5): the sales a week against the takst, what players bought from players against from the register per group, the hours to
// the first bid, the players' share of the register per group (admin_share above), and the measuring events. Sums only, never who.
// Read it after two real weeks before anything is adjusted (docs/planer/kvotemarkedet.md, KM5)
let KMA = null;
const KM_GRP = {u7:'u11', h7:'u11', h8:'u11', h9:'u11', h10:'u11', h14:'g11', h20:'g15'}, KM_GN = {u11:'under 11 m', g11:'11–14,99 m', g15:'15–20,99 m', g21:'21 m og over'};
const KM_HL = {u7:'under 7 m', h7:'7–7,9 m', h8:'8–8,9 m', h9:'9–9,9 m', h10:'10–10,9 m', h14:'14–14,9 m', h20:'20–20,9 m'};
async function kmaLoad(){ await null; try { KMA = DEMO ? kmaDemo() : {sales:await rpc('admin_km', {weeks:8}), more:await rpc('admin_km5', {weeks:8})}; } catch (e){ KMA = {err:e.message}; } if (TAB === 'okonomi') render(); }
function kmCards(){
  if (!KMA){ KMA = {loading:true}; kmaLoad(); return card('Kvotemarkedet', '<p class="note">Henter …</p>'); }
  if (KMA.loading) return card('Kvotemarkedet', '<p class="note">Henter …</p>');
  if (KMA.err) return card('Kvotemarkedet', '<p class="warn">' + esc(KMA.err) + '</p>', 'Er migreringen supabase/migrations/20261112130000_km5.sql kjørt?');
  const sales = (KMA.sales || []).filter(r => r.kind !== 'boat'), M = KMA.more || {}, wk = v => esc(new Date(v).toLocaleDateString('nb-NO', {day:'numeric', month:'short'}));
  const held = {}; for (const id in (HAV && HAV.reg_total) || {}){ const g = KM_GRP[id]; if (!g) continue; const h = held[g] || (held[g] = {grp:g, total:0, players:0}); h.total += HAV.reg_total[id]; h.players += HAV.reg_total[id] - ((HAV.reg || {})[id] || 0); }
  const grp = (M.grp || []).map(g => Object.assign({held:held[g.grp] ? held[g.grp].players / Math.max(1, held[g.grp].total) : null, mkt:g.players + g.register ? g.players / (g.players + g.register) : null}, g));
  const EVN = {km_put:'Lagt ut', km_bid:'Bud', km_buy:'Kjøp nå', km_quick:'Solgt til registeret', km_view:'Sett på', km_wish:'Ønsket hjemmel', km_move:'Hjemmel flyttet', km_reg:'Kjøpt fra registeret', mb_put:'Båt lagt ut (hjemmelen)'};
  const SUB = {right:'hjemmel', struct:'strukturkvote', free:'til ledig', boat:'til båt', with:'følger med', moved:'flyttet', none:'uten'};
  return card('Kvotemarkedet: salg per uke', table(sales, [['wk', 'Uke', wk], ['kind', 'Vare', v => SUB[v] || esc(v)], ['id', 'Hjemmelslengde', v => KM_HL[v] || esc(v)], ['put', 'Lagt ut'], ['sold', 'Solgt'], ['unsold', 'Ikke solgt'], ['cancelled', 'Trukket'],
      ['median', 'Medianpris', v => nf(v, 0) + ' kr'], ['vs_takst', 'Median mot taksten', v => pct(v)]]),
      'Taksten er spillets (kmTakst med kvoteprisen den dagen). Registeret selger til taksten og kjøper tilbake til 90 %, så hjemlene havner mellom 90 og 100 %; strukturkvotene er ikke bundet av det.') +
    card('Kjøpt fra spillere mot registeret (8 uker)', table(grp, [['grp', 'Gruppe', v => KM_GN[v] || esc(v)], ['players', 'Fra spillere'], ['register', 'Fra registeret'], ['mkt', 'Andel fra spillere', v => pct(v)], ['held', 'Spillernes andel av hjemlene', v => pct(v)]]),
      'Fra registeret er hendelsen km_reg (struktur og båt med hjemmel på verftet), sendt bare fra spillere som har sagt ja til målingen; salgene mellom spillere er alle. Andelen av hjemlene er registeret over (hos spillere mot alle).') +
    card('Tid til første bud', table(M.bid || [], [['wk', 'Uke', wk], ['kind', 'Vare', v => SUB[v] || esc(v)], ['n', 'Avsluttet'], ['none', 'Uten bud'], ['h', 'Median timer til første bud', v => nf(v, 1)]]), 'Fra oppføringen ble lagt ut til første bud eller «Kjøp nå», for oppføringer som er avsluttet.') +
    card('Målingen', table(M.ev || [], [['wk', 'Uke', wk], ['k', 'Hendelse', v => EVN[v] || esc(v)], ['sub', 'Slag', v => SUB[v] || esc(v)], ['n', 'Antall'], ['pc', 'Median % av taksten', v => v == null ? '–' : nf(v, 0) + ' %']]),
      'Hendelsene spillet sender (cloudEv), i prosent av taksten og aldri hvem. Les av etter to ekte uker før noe justeres: volumet, andelen kjøpt av spillere og prisene mot taksten.');
}
function kmaDemo(){
  const w = new Date(Date.now() - 7 * 864e5).toISOString().slice(0, 10), w2 = new Date().toISOString().slice(0, 10);
  return {sales:[{wk:w2, kind:'right', id:'h10', put:3, sold:2, unsold:1, cancelled:0, median:6950000, vs_takst:0.962}, {wk:w2, kind:'struct', id:'h14', put:1, sold:1, unsold:0, cancelled:0, median:3100000, vs_takst:1.05},
      {wk:w, kind:'right', id:'h14', put:2, sold:1, unsold:0, cancelled:1, median:11800000, vs_takst:0.94}],
    more:{grp:[{grp:'g11', players:2, register:5}, {grp:'g15', players:0, register:1}, {grp:'u11', players:2, register:9}],
      bid:[{wk:w2, kind:'right', n:3, none:1, h:5.5}, {wk:w2, kind:'struct', n:1, none:0, h:20}],
      ev:[{wk:w2, k:'km_view', sub:'', n:41, pc:null}, {wk:w2, k:'km_put', sub:'right', n:3, pc:80}, {wk:w2, k:'km_bid', sub:'right', n:6, pc:91}, {wk:w2, k:'km_reg', sub:'right', n:9, pc:null}, {wk:w2, k:'km_quick', sub:'', n:2, pc:90}, {wk:w2, k:'mb_put', sub:'with', n:4, pc:85}]}};
}
function havWire(){
  const sw = $('#havSw'); if (sw) sw.onclick = async () => { sw.disabled = true; try { if (!DEMO) await rpc('admin_cfg_set', {ck:'stock_server', cv:!(HAV.cfg && HAV.cfg.stock_server)}); else HAV.cfg.stock_server = !HAV.cfg.stock_server; HAV = DEMO ? HAV : null; } catch (e){ alert(e.message); } render(); };
  const st = $('#havSet'); if (st) st.onclick = async () => { const v = id => +$(id).value; if (!(v('#havSsb') > 0)) { alert('Gytebestanden mangler.'); return; } st.disabled = true;
    try { if (!DEMO) await rpc('admin_stock_set', {ssp:$('#havSp').value, sy:v('#havY'), sssb:v('#havSsb'), stac:v('#havTac') || 0, sadv:v('#havAdv') || 0}); HAV = DEMO ? HAV : null; } catch (e){ alert(e.message); } render(); };
}
