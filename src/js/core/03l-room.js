// ===== Handlingsrommet: one layer between the rules and the screen (steg 149, K1 of docs/planer/regler-i-klartekst.md) =====
// The rules are where they were: the group a boat fishes in (access, 03-simulation.js), the quotas (03d-quota.js), the places and the
// gear (03e-rules.js), what is confiscated at a landing (landConf, below), what a purchase needs (deal, kmBuyWhy, mbMoveWhy). This
// file owns no rule and no state. It only reads, and gives the screen finished answers to the player's three questions:
//   rmMeters(H)       how much have I left?          a row for each quota or cap that binds the boat now
//   rmBuy(offer)      what does this purchase change? the group and this year's cod before and after, and who loses access
//   rmWhy(code, ctx)  why can I not?                  a sentence, how to mend it, and the law behind it
// with rmNow() (the rules where the boat is, with her group and quota laid on top), rmStage() (how far the player has come, which
// decides what is shown first, never what is allowed) and rmTerm() (the plain word for a term of the trade, RM_TERMS).
// K2–K4 draw from these; nothing on the screen asks them yet.
const RM = {near:0.8, half:0.5};   // a meter turns yellow at 80 %; half the quota is where the HUD starts to show it (K2). Start values

// what the sales organisation confiscates of the hold if it is landed now (cod beyond the fresh-fish allowance and the quota, bycatch
// over its limits): the share of each species. Apart from sell() so the quay can show it before you land (R4); q is not changed
// the compensation for landing what is confiscated (Jonas 11.11.2026: «Dette må inn. Jeg vet at fiskere utnytter seg av slikt regelverk
// bevist, så det er realistisk»): forskrift om inndraging av fangst og bruk av inndregne midlar (FOR-2010-03-12-390) § 3, «Vederlaget
// skal setjast til 20 % av verdien av meirfangsten eller den ulovlege fangsten», given when the catch «ikkje var tilsikta». Since steg 161
// (V1 of docs/planer/vederlag-tilsiktet.md) the game tells intent by its own rule: a lot that came aboard when the quota for the species was
// full and the species was the main one where it was taken is marked (x.ti, 05-vessels.js catchIntent), and gets no compensation; the rest
// of what is confiscated gets it as before. § 3 third paragraph leaves out the catch over the quota of mackerel, Norwegian spring-spawning
// herring and king crab, among others (Lovdata, read 27.11.2026): the game confiscates mackerel over the open group's 10 t (makLimit), and
// that gets no compensation (CONF_NOPAY; before steg 161 it got 20 %). On the landing note as a row of its own, and in the total
const CONF_PAY = 0.2;
const CONF_NOPAY = ['makrell', 'sild', 'krabbe'];
// the part of a species' confiscation that was taken on purpose (steg 161): the marked kilos are the first to be confiscated, valued at
// what a kilo of the confiscation is worth (the sales organisation takes the same share of every lot, so the kilos are what tells).
// conf {kg, kr}: what is confiscated of the species; ti {kg}: its marked kilos aboard. Returns {kg, kr}, never more than what is confiscated
function confTi(conf, ti){
  if (!conf || !ti || !(conf.kg > 0) || !(ti.kg > 0)) return {kg:0, kr:0};
  const kg = Math.min(conf.kg, ti.kg);
  return {kg, kr:(conf.kr || 0) * kg / conf.kg};
}
// the compensation for a landing: CONF_PAY of the value confiscated that was not taken on purpose, and none for the species § 3 leaves
// out (CONF_NOPAY). conf is {sp:{kg, kr}}, ti {sp:{kg}}. Returns {ved, tiKg, tiKr, by:{sp:ved}} (kr unrounded)
function confPay(conf, ti){
  let tiKg = 0, tiKr = 0, pay = 0; const by = {};
  for (const sp in conf){ const c = conf[sp], m = confTi(c, ti && ti[sp]); tiKg += m.kg; tiKr += m.kr;
    by[sp] = RB.kvote.vederlag(sp) * Math.max(0, (c.kr || 0) - m.kr); pay += by[sp]; }
  return {ved:pay, tiKg, tiKr, by};
}
function landConf(H, q, acc){ const R = RB.kvote.inndras(H, q, acc); return R.tiKg ? R : confFill(R); }
// another country's answer filled out to what the landing reads (ui/08-actions.js sell): the cod kept counts in the year's landed cod, and
// nothing goes on Norway's allowances, caps and bycatch
function confFill(R){
  const by = R.confBy || {}, tiKg = {}; let cod = 0, all = 0; for (const x of S.hold){ all += x.kg; if (x.sp === 'torsk') cod += x.kg; if (x.ti) tiKg[x.sp] = (tiKg[x.sp] || 0) + x.kg; }
  return Object.assign({saleKg:all, codKg:cod, so:{hyse:0, sei:0}, confBy:by, codFF:0, codQ:cod * (1 - (by.torsk || 0)), codConf:0, byCod:0, bkOk:0, zConf:0, zBy:{}, sConf:0, sBy:{}, sOk:{}, tiKg}, R);
}
function landConfNo(H, q, acc){
  const kgOf = sp => S.hold.filter(x => x.sp === sp).reduce((a, x) => a + x.kg, 0), wk = weekOfH(H), ffTot = q.ffW === wk ? q.ffTot : 0, ffCod = q.ffW === wk ? q.ffCod : 0;
  // the fresh-fish allowance counts fish only (assumed: shellfish do not count), and fresh fish only (J-187-2026 § 25: the fresh landings;
  // fish frozen aboard is not fresh)
  const saleKg = S.hold.reduce((a, x) => a + (SPECIES[x.sp].shell || SPECIES[x.sp].ocean || x.frozen || (x.sp === 'hyse' && x.cls === 2) ? 0 : grade(x.fresh) === 'V' ? 0 : x.kg), 0);
  // Ø10b: the cod taken where it may only be a bycatch (the Skagerrak outside the baseline, 5 % of what was taken there; 05-vessels.js
  // bycConf) is confiscated first, whatever the quota says; the rest of the cod goes on as before
  // Ø10c: the cod taken where it goes on a cap south of 62° N (the North Sea's open group, the jig exception in the Skagerrak: 3 tonnes
  // each, 03d-quota.js sorConf) is counted against that cap and not against the quota north of 62° N; over the cap it may be a bycatch
  // (15 % and 5 % of the catch from there), and the rest is confiscated
  const codAll = kgOf('torsk'), Z = bycConf(), SQ = sorConf(S.boat.byc, codAll - Z.kg, q, sorAcc()), codKg = Math.max(0, codAll - Z.kg - SQ.cod), confBy = {};   // share of each species that is confiscated
  let codFF = 0, codQ = 0, codConf = 0, byCod = 0, so = {hyse:0, sei:0};   // (so: haddock and saithe from south of 62° N, on no quota)
  if (acc === 'none'){
    // no access (J-209-2026 § 35): cod, haddock and saithe together at most 10 % of the landing, cut back evenly, and at most 2 t of cod a year
    const ths = codKg + kgOf('hyse') + kgOf('sei'), f = ths > 0 ? Math.min(1, BYCATCH.share * holdTotal() / ths) : 1;
    byCod = Math.min(codKg * f, Math.max(0, BYCATCH.cod - (q.byCod || 0))); codConf = codKg - byCod;
    if (f < 1){ confBy.hyse = 1 - f; confBy.sei = 1 - f; }
  } else {
    // cod: the fresh-fish allowance first, then the quota; the rest is confiscated by the sales organisation
    const pct = ffPct(H), ffAllow = pct ? Math.max(0, pct * (ffTot + saleKg) - ffCod) : 0, codFresh = S.hold.reduce((a, x) => a + (x.sp === 'torsk' && !x.frozen ? x.kg : 0), 0) * (codAll > 0 ? codKg / codAll : 1);
    codFF = Math.min(codFresh, ffAllow); codQ = Math.min(codKg - codFF, codRoom(H)); codConf = codKg - codFF - codQ;
    // the closed group's haddock and saithe: the maximum quota, then up to 30 % haddock and 20 % saithe as bycatch in each landing
    // (J-187-2026 §§ 18 and 19); the rest is confiscated
    // an ocean permit (H2a): no bycatch of cod or haddock beyond the vessel quota, and saithe without a gillnet-saithe permit (the
    // conventional vessels, havSeiBy) only as bycatch, 25 % of the landing (J-187-2026 § 14; the 50 % while the gillnet-saithe fishery is open is not in the game)
    if (acc === 'lukket' && S.lic.hav){ const LQ = licQ(S.lic, H), all = holdTotal();
      for (const [sp, share] of [['hyse', 0], ['sei', havSeiBy(S.lic)]]){ const k = kgOf(sp), cap = LQ[sp] && isFinite(LQ[sp][0]) ? Math.max(0, LQ[sp][0] - q[sp]) : 0, ok = Math.min(k, Math.max(cap, share * all)); if (k > 0 && ok < k - 0.01) confBy[sp] = 1 - Math.max(0, ok) / k; } }
    // (steg 298) and the open group's saithe, which has a maximum quota from 2027, with 20 % after it (J-254-2026 § 27). What was taken
    // south of 62° N is on none of them (sorThs)
    else { const LQ = acc === 'lukket' ? licQ(S.lic, H) : {hyse:[Infinity], sei:[openSeiMax(H)]}, all = holdTotal(); so = sorThs();
      for (const [sp, share] of [['hyse', 0.3], ['sei', 0.2]]){ const k = kgOf(sp), ok = Math.min(k, so[sp] + Math.max(0, LQ[sp][0] - (q[sp] || 0), share * all)); if (k > 0 && ok < k - 0.01) confBy[sp] = 1 - ok / k; } }
  }
  if (codAll > 0 && codConf + Z.kg + SQ.kg > 0.001) confBy.torsk = Math.min(1, (codConf + Z.kg + SQ.kg) / codAll);
  // ling and tusk for vessels of 28 m and over (J-128-2026 and the proposal for 2027, 03d-quota.js lbShare): ling at most 35 % of the
  // landing all year, tusk free until the group quota is taken and then at most 15 %
  if (BOAT.len >= 28 && acc !== 'none') for (const sp of ['lange', 'brosme']){ const k = kgOf(sp), sh = lbShare(sp, H); if (k > 0 && sh < 1){ const ok = Math.min(k, sh * holdTotal()); if (ok < k - 0.01) confBy[sp] = 1 - ok / k; } }
  // snow crab (H3a, H3b): the live crab first on the extra quota, then everything on the vessel quota with the flexibility (round weight,
  // 10e-krabbefabrikk.js snoLandQ); the rest is confiscated
  { const k = kgOf('snokrabbe'); if (k > 0){ const conf = acc === 'lukket' && S.lic && S.lic.id === 'krab' ? snoLandQ(H, q).conf : k; if (conf > 0.01) confBy.snokrabbe = Math.min(1, conf / k); } }
  // Greenland halibut: the maximum quota in the direct fishery, otherwise at most 7 % of the week's landings (03d-quota.js bkAllow)
  // the mackerel (MK1): the open group's 10 t a year for a boat under 13 m with the owner aboard (03d-quota.js makLimit); the rest is
  // confiscated
  { const k = kgOf('makrell'); if (k > 0){ const ok = Math.max(0, makLimit(acc) - (q.makrell || 0)); if (ok < k - 0.01) confBy.makrell = 1 - ok / k; } }
  // beaked redfish (steg 32a): the trawler's vessel quota (03d-quota.js havVes); without one it is confiscated
  { const k = kgOf('snabeluer'); if (k > 0){ const ok = Math.max(0, (acc === 'lukket' && havVes(S.lic, 'snabeluer', H) || 0) - (q.snabeluer || 0)); if (ok < k - 0.01) confBy.snabeluer = 1 - ok / k; } }
  const bkKg = kgOf('blakveite'), bkOk = bkKg > 0 ? bkAllow(H, bkKg, holdTotal()) : 0;
  if (bkKg > 0 && bkOk < bkKg - 0.01) confBy.blakveite = 1 - bkOk / bkKg;
  // the kilos of each species aboard that were taken on purpose over the quota (steg 161, x.ti): confiscated without compensation
  const tiKg = {}; for (const x of S.hold) if (x.ti) tiKg[x.sp] = (tiKg[x.sp] || 0) + x.kg;
  return {saleKg, codKg, so, confBy, codFF, codQ, codConf, byCod, bkOk, zConf:Z.kg, zBy:Z.by, sConf:SQ.kg, sBy:SQ.by, sOk:SQ.ok, tiKg};
}

// what landConf would confiscate more of a species if one more fish of kg went in the hold now (relLive, #341). Asked with the fish in the
// hold and in the bycatch count for a moment, so the fresh-fish allowance, the quota and every share in landConf count it as they would
// at the landing; the hold and the count are as they were after
function confMore(sp, kg, H, how){
  const b = S.boat, q = quotaState(), acc = access(), byc = b.byc ? JSON.stringify(b.byc) : null;
  const conf = () => (landConf(H, q, acc).confBy[sp] || 0) * S.hold.reduce((a, x) => a + (x.sp === sp ? x.kg : 0), 0);
  const before = conf(); bycAdd(sp, kg, how || 'juksa'); S.hold.push({sp, cls:SPECIES[sp].ref, kg, n:1, bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, hook:true});   // (bycAdd first, as addCatch: it clears a count left from an emptied hold)
  try { return conf() - before; } finally { S.hold.pop(); if (byc) b.byc = JSON.parse(byc); else delete b.byc; }
}
// would a live fish of sp taken on the jig now go back to the sea: relLive's own test (02-species-gear.js), without the line's chance of
// a dead fish. The status box and the quota warning say «slippes ut» only when it is so (south of 62° N a cap with room takes the cod)
const RELP = 10;
function relNow(sp, H){ if (SPECIES[sp].shell) return false; try { return confMore(sp, RELP, H == null ? S.t / 60 : H, 'juksa') > RELP / 2; } catch (e){ return false; } }

// ---- the stage (plan 4.2): 1 the open group, 2 blad B reached, 3 a right in the company, 4 a coastal vessel, several boats or a
// structure quota, 5 an ocean permit. Derived from what the save already holds, and from what stays (blad B, the company, the types
// owned), so it does not fall when a boat is sold. Nothing is stored
function rmStage(){
  const fleet = S.fleet || [], lics = fleet.map(v => vget(v, 'lic')).filter(Boolean), cls = t => (VESSELS[t] || {}).cls;
  const types = (S.owned || []).concat(fleet.map(v => (vget(v, 'boat') || {}).type));
  if (types.some(t => cls(t) === 'hav') || lics.some(l => l.hav)) return 5;
  if (types.some(t => cls(t) === 'kyst') || fleet.length > 1 || lics.some(l => (l.st && l.st.length) || l.two)) return 4;
  if (S.company || lics.length || (S.licFree && S.licFree.length)) return 3;
  return (kvNorsk() ? bladB() : fmInit().b) ? 2 : 1;   // (a country without the register: the same landings, counted from the landing notes)
}

// ---- the open group's cod limit now for a boat of this length (codLimitNow for a boat that is not the bound one)
function rmOpenLimit(len, H){
  const y = yearH(H), O = yearQuota(y).open, g = len < 8 ? 0 : len < 10 ? 1 : 2, sd = codStopDoy(y), open = sd == null || doyH(H) < sd;
  // (with the additions every open-group boat of the company has, KV1: the coastal-fishing scheme by the home harbour and the age addition)
  return (open ? (O.max[g] + openMaxAdd(H)) * 1000 : O.guar[g] * 1000) + openAdd(H).sum;
}

// ---- the meters: a row for each quota or cap that binds the bound boat now.
//   sp      the species
//   kind    open (the open group's maximum or guaranteed quota), vessel (a vessel quota), max (a maximum quota), by (no access: the
//           year's cap on cod as bycatch; why says which: 'owner' when the open-group boat is out without her owner, else 'access'),
//           nsjo, skag4 (the caps south of 62° N)
//   used    landed on it this year; aboard: in the hold now and counted on it; limit, left (what may still be landed on it; Infinity
//           for no limit)
//   conf    what of the species aboard would be confiscated if she landed now (landConf: the fresh-fish allowance and the bycatch
//           shares are in it, so it is the truth where used + aboard against the limit is only the meter)
//   state   ok, near (from RM.near), full (what is aboard does not fit, or nothing is left), none (not a quota of hers: bycatch only)
// A vessel whose permit has no cod (the snow crab vessel) gets no cod row. The ocean permits' other species (herring) have no row yet
function rmMeters(H){ return RB.kvote.maalere(H == null ? S.t / 60 : H); }
function rmMetersNo(H){
  H = H == null ? S.t / 60 : H;
  const q = quotaState(), acc = access(), y = yearH(H), kgOf = sp => (S.hold || []).reduce((a, x) => a + (x.sp === sp ? x.kg : 0), 0), out = [];
  let C = null; try { C = landConf(H, q, acc); } catch (e){ C = null; }
  // (the cod: what the quota or the bycatch share confiscates, codConf. The cod confiscated on the caps south of 62° N and as bycatch in
  // the Skagerrak is not the quota's: it stands on the caps' own rows, so the quota is never called full for it)
  const conf = sp => !C ? 0 : sp === 'torsk' ? C.codConf || 0 : C.confBy[sp] ? C.confBy[sp] * kgOf(sp) : 0;
  const row = (sp, kind, used, aboard, limit, extra) => { const tot = used + aboard, over = (extra && extra.over) || 0, left = Math.max(0, limit - used);
    out.push(Object.assign({sp, kind, used, aboard, limit, left, conf:conf(sp),
      state:!isFinite(limit) ? 'ok' : tot >= limit + over - 0.5 ? 'full' : kind === 'by' ? 'none' : tot >= RM.near * limit ? 'near' : 'ok'}, extra || {})); };
  const codAb = C ? C.codKg : Math.max(0, kgOf('torsk') - sorCodAboard());   // (the cod from the caps south of 62° N is not on this quota)
  if (acc === 'none') row('torsk', 'by', q.byCod || 0, codAb, BYCATCH.cod, {share:BYCATCH.share, why:!S.lic && S.cur === openVesselId() ? 'owner' : 'access'});
  // (over, steg 298: the 10 % she may fish against the next year's quota. It is not a part of «left»: the row is yellow while she fishes on
  // it, and full only when it is taken too)
  else { const l = codLimits(H), over = acc === 'lukket' ? codOver(S.lic, H) : 0, lim = codLimitNow(H) - over; if (lim > 0) row('torsk', acc === 'open' ? 'open' : 'vessel', q.torsk || 0, codAb, lim, {max:l.max, guar:l.guar, over, stopped:!codOpen(H), ff:ffPct(H)}); }
  if (acc === 'lukket'){ const LQ = licQ(S.lic, H);
    for (const sp of ['hyse', 'sei']){ const lim = LQ[sp] && LQ[sp][0]; if (lim > 0 && isFinite(lim)) row(sp, 'max', q[sp] || 0, kgOf(sp) - (C ? C.so[sp] : 0), lim, {guar:LQ[sp][1]}); } }
  // the open group's saithe (steg 298: 30 t from 2027), once she has some
  if (acc === 'open'){ const lim = openSeiMax(H), ab = kgOf('sei') - (C ? C.so.sei : 0); if (isFinite(lim) && (ab > 0.5 || (q.sei || 0) > 0.5)) row('sei', 'max', q.sei || 0, ab, lim, {guar:yearQuota(y).open.seiG * 1000}); }
  // Greenland halibut: the maximum quota in the direct fishery; outside it only a bycatch (7 % of the week's landings), so not a quota of hers then
  { const ab = kgOf('blakveite'), used = bkUsed(H); if (ab > 0.5 || used > 0.5){ const direct = bkDirect(H, BOAT.len); row('blakveite', havVes(S.lic, 'blakveite', H) != null ? 'vessel' : 'max', used, ab, bkMine(H), {direct}); if (!direct && out[out.length - 1].state !== 'full') out[out.length - 1].state = 'none'; } }
  { const Q = snoQuota(H); if (Q){ row('snokrabbe', 'vessel', q.snokrabbe || 0, kgOf('snokrabbe'), Q.max); out[out.length - 1].left = snoRoom(H); } }
  // beaked redfish: the trawler's vessel quota, once she has some (steg 32a)
  { const v = havVes(S.lic, 'snabeluer', H), ab = kgOf('snabeluer'); if (acc === 'lukket' && v != null && (ab > 0.5 || (q.snabeluer || 0) > 0.5)) row('snabeluer', 'vessel', q.snabeluer || 0, ab, v); }
  // the caps south of 62° N: what is left is sorRoom's (nothing when another of the company's boats has the North Sea's open-group place)
  { const sa = sorAcc(); for (const k of ['nsjo', 'skag4']){ const ab = sorAb(k), used = q[k] || 0;
      if (ab > 0.5 || used > 0.5){ row('torsk', k, used, ab, SORQ[k].max, {conf:(C && C.sBy && C.sBy[k]) || 0}); const r = out[out.length - 1]; r.left = sorRoom(k, q, sa); if (r.left <= 0 && r.state !== 'full') r.state = SORQ[k].open && sa === 'none' ? 'none' : 'full'; } } }
  return out;
}

// ---- the rules where the boat is (ruNow), with her group and her cod quota laid on top. ruNow is not changed: it knows the place, the
// gear and the length, not the group north of 62° N, so a boat without access got «✓ Lov her». {v, items, top}: top is what the
// status line says first. «Full» is said when cod taken now would be confiscated: not while the fresh-fish allowance still takes it
// the bound boat's cod row (her quota, or the bycatch cap without access), kept for the game minute and until the hold, the landings, the
// right or who is aboard changes: the status box and the rules line ask it at every drawing
let RM_COD = {k:'', r:null};
function rmCod(H){
  const q = S.quota || {}, hold = S.hold || [], l = S.lic, byc = (S.boat || {}).byc || {};
  const k = [S.cur, Math.floor(S.t), hold.length, Math.round(hold.reduce((a, x) => a + x.kg, 0)), Math.round(q.torsk || 0), Math.round(q.byCod || 0), l ? l.id + ':' + (l.extra || 0) + ':' + (l.coop ? l.coop.y : '') : '', (S.fleet || []).filter(v => vget(v, 'lic')).length, S.tripOwner, (S.boat || {}).type,
    Object.keys(byc).map(z => z + Math.round((byc[z] || {}).cod || 0)).join(',')].join('|');
  if (RM_COD.k !== k || H != null){ let r = null; try { r = rmMeters(H).find(x => x.sp === 'torsk' && (x.kind === 'by' || x.kind === 'open' || x.kind === 'vessel')) || null; } catch (e){ r = null; } if (H != null) return r; RM_COD = {k, r}; }
  return RM_COD.r;
}
// relNow('torsk') for the status box, kept with rmCod's row (a new key there clears it)
function rmRel(){ rmCod(); if (RM_COD.rel == null) RM_COD.rel = relNow('torsk'); return RM_COD.rel; }
const RM_NOW = {
  acc:{k:'rmacc', v:'warn', no:'Bare bifangst: båten har ingen kvote', en:'Bycatch only: the boat has no quota', short:['Bare bifangst', 'Bycatch only']},
  owner:{k:'rmowner', v:'warn', no:'Bare bifangst: du er ikke om bord', en:'Bycatch only: you are not aboard', short:['Bare bifangst', 'Bycatch only']},
  full:{k:'rmfull', v:'warn', no:'Torskekvoten er full', en:'The cod quota is full'}};
function rmNow(H){
  let r = {v:'ok', items:[]}; try { r = ruNow() || r; } catch (e){}
  const extra = [];
  try { const m = rmCod(H);
    if (m && m.kind === 'by') extra.push(m.why === 'owner' ? RM_NOW.owner : RM_NOW.acc);
    else if (m && m.state === 'full' && (!m.ff || m.conf > 0.5)) extra.push(RM_NOW.full); } catch (e){}
  const items = (r.items || []).concat(extra), rank = {no:2, warn:1, ok:0}, v = extra.length && rank[r.v] < 1 ? 'warn' : r.v;
  return {v, items, top:items.find(i => i.v === 'no') || extra[0] || items.find(i => i.v === v && i.v !== 'ok') || null};
}

// ---- the warnings at sea (steg 150, K2): what is new to say about the quotas now, each once. A species' quota at 80 % (once a year),
// and full (once a game day): «full» is said when what is aboard would be confiscated, or when nothing is left and no fresh-fish
// allowance runs; a maximum quota for haddock or saithe that is fished is «near» until something would be confiscated (30 % and 20 % of
// a landing may still be bycatch). Kept in S.codWarn, the vessel's own (before, the minute of the last warning: one log line a day for
// cod alone, and none at all while the fresh-fish scheme ran). Returns [{sp, lvl (1 near, 2 full), t:[no, en]}] and marks them said
function rmWarn(H){
  H = H == null ? S.t / 60 : H; const y = yearH(H), day = Math.floor(H / 24), out = [];
  let W = S.codWarn; if (!W || typeof W !== 'object' || W.y !== y) W = S.codWarn = {y, near:{}, full:{}};
  const t1 = kg => fmtC(kg / 1000, 1) + ' t', NM_Q = {torsk:'Torskekvoten', hyse:'Hysekvoten', sei:'Seikvoten', blakveite:'Blåkveitekvoten', snokrabbe:'Snøkrabbekvoten'}, nm = sp => [NM_Q[sp] || SPECIES[sp].no + 'kvoten', 'The ' + SPECIES[sp].en.toLowerCase() + ' quota'];
  for (const r of rmMeters(H)){ if (!['open', 'vessel', 'max'].includes(r.kind) || r.state === 'none' || !isFinite(r.limit)) continue;
    const lvl = r.conf > 0.5 ? 2 : r.state === 'full' && r.kind !== 'max' && !r.ff ? 2 : r.state === 'near' || r.state === 'full' ? 1 : 0, n = nm(r.sp), lc = [SPECIES[r.sp].no.toLowerCase(), SPECIES[r.sp].en.toLowerCase()];
    if (lvl === 2 && W.full[r.sp] !== day){ W.full[r.sp] = day; W.near[r.sp] = 1;
      const live = relNow(r.sp, H);   // (only when relLive would let a live one go now)
      out.push({sp:r.sp, lvl, t:r.conf > 0.5 ? [n[0] + ' er full. ' + fmtC(r.conf, 0) + ' kg ' + lc[0] + ' om bord får du bare 20 % for (inndratt).' + (live ? ' Levende ' + lc[0] + ' du tar på juksa og line nå, slippes ut igjen.' : ''), n[1] + ' is full. For ' + fmtC(r.conf, 0) + ' kg of the ' + lc[1] + ' aboard you get only 20% (confiscated).' + (live ? ' Live ' + lc[1] + ' you take on the jig and line now goes back to the sea.' : '')]
        : live ? [n[0] + ' er full. Levende ' + lc[0] + ' du tar på juksa og line nå, slippes ut igjen; annen ' + lc[0] + ' blir inndratt ved levering.', n[1] + ' is full. Live ' + lc[1] + ' you take on the jig and line now goes back to the sea; other ' + lc[1] + ' is confiscated at the landing.']
        : [n[0] + ' er full. ' + SPECIES[r.sp].no + ' du tar nå, får du bare 20 % for (inndratt).', n[1] + ' is full. For ' + lc[1] + ' you take now you get only 20% (confiscated).']}); }
    else if (lvl === 1 && !W.near[r.sp]){ W.near[r.sp] = 1;
      out.push({sp:r.sp, lvl, t:[n[0] + ': ' + t1(Math.max(0, r.limit - r.used - r.aboard)) + ' igjen av ' + t1(r.limit) + ' når det som er om bord, er levert.', n[1] + ': ' + t1(Math.max(0, r.limit - r.used - r.aboard)) + ' left of ' + t1(r.limit) + ' once what is aboard is landed.']}); } }
  return out;
}

// ---- what a purchase changes, worked out without changing anything (no vessel is bound: it reads the boats' own fields). offer:
//   {kind:'lic', id (the right), type (the boat it comes with), ti, keep}  the yard's boat with a right, traded in (ti) or for the fleet
//   {kind:'hull', type, ti, keep}                                          the yard's boat without one
//   {kind:'right', id, st, used, y, v}                                     a right put on the boat v (the quota market; st its structure quotas, used what is landed on it in year y)
//   {kind:'boat', type, lic, quota}                                        a boat for the fleet from the broker: her right and her quota object as packed (mbPack), or none
// keep: the right the traded-in boat has stays in the company as a free right (KM4). Gives {now, after, loses, seller, lost, why}: now
// and after are {acc, limit, used, left} for the boat it is about (now is null for a boat new to the fleet, after is null with why when
// it cannot be done); loses is the boat that loses her place in the open group, by id; seller the kilos of this year's cod already
// fished on the right (§ 29); lost says the traded-in boat's right goes with her. It follows what the purchases do (14-act.js buy and
// buylic, kmApply, the broker's settlement in 09k-market.js), also where that is not what one would wish (see the last line of noLic)
function rmBuy(offer, H){
  H = H == null ? S.t / 60 : H; if (!offer || !kvNorsk()) return null;
  const y = yearH(H), fleet = S.fleet || [], ov = openVesselId(), cur = curVessel();
  const lenOf = v => (VESSELS[vget(v, 'boat').type] || {}).len || 0, qOf = v => { const q = vget(v, 'quota'); return q && q.y === y ? q : {}; };
  const st = (acc, limit, used) => ({acc, limit, used, left:Math.max(0, limit - used)});
  // a boat as she is now: access() and codLimitNow for a boat that is not the bound one (a right's own quota: the 10 % over it, codFlex, is
  // taken off next year's and is not part of what a purchase gives)
  const nowOf = v => { const l = vget(v, 'lic'), q = qOf(v);
    if (l) return st('lukket', licQ(l, H, lenOf(v)).torsk, q.torsk || 0);
    return v.id === ov && vget(v, 'tripOwner') !== false ? st('open', rmOpenLimit(lenOf(v), H), q.torsk || 0) : st('none', BYCATCH.cod, q.byCod || 0); };
  // a right on a boat of this length, with its structure quotas: the vessel quota, and what is fished on it (given, or the seller's share)
  const licAfter = (lic, len, used) => { const l = {id:lic.id, st:(lic.st || []).map(x => ({...x}))}; if (lic.two && HJ[lic.two]) l.two = lic.two; licExtra(l);
    const lim = licQ(l, H, len).torsk, u = used != null ? used : Math.round(lim * sellerCod(lic.id, H)); return {after:st('lukket', lim, u), seller:u}; };
  // the company's open-group boat once the purchase is done (openVesselId on the fleet as it will be): sub = {v, type, lic} the boat
  // traded in with her new type and whether she has a right then; add = {type, lic} a boat new to the fleet, last in it
  const openAfter = (sub, add) => { const rows = fleet.map(v => sub && v === sub.v ? {id:v.id, len:(VESSELS[sub.type] || {}).len, lic:sub.lic} : {id:v.id, len:lenOf(v), lic:!!vget(v, 'lic')});
    if (add) rows.push({id:'+', len:(VESSELS[add.type] || {}).len, lic:add.lic}); if (rows.some(r => r.lic)) return null; const r = rows.find(x => x.len < 11); return r ? r.id : null; };
  // the owner's open-group cod this year (§ 29): what the open boat has landed, and what was kept when she left the group
  const kept = () => S.openUsed && S.openUsed.y === y ? S.openUsed.torsk || 0 : 0;
  let R;
  if (offer.kind === 'lic' || (offer.kind === 'boat' && offer.lic && HJ[offer.lic.id])){
    const V = VESSELS[offer.type] || {}, ti = offer.kind === 'lic' && !!offer.ti, bq = offer.kind === 'boat' ? (offer.quota && offer.quota.y === y ? offer.quota.torsk || 0 : 0) : null;
    R = licAfter(offer.kind === 'lic' ? {id:offer.id} : offer.lic, V.len, bq);   // (the broker's boat comes with her own quota object, mbUnpack: what was landed on her, or nothing)
    R.now = ti ? nowOf(cur) : null; R.loses = ov && !(ti && ov === cur.id) ? ov : null; if (ti) R.lost = !!vget(cur, 'lic') && !offer.keep; }
  else if (offer.kind === 'right'){ const v = offer.v, V = v && VESSELS[vget(v, 'boat').type]; if (!v || !V) return null;
    R = licAfter(offer, V.len, offer.used ? (offer.y === y ? offer.used.torsk || 0 : 0) : null); R.now = nowOf(v); R.loses = ov && ov !== v.id ? ov : null; }
  else if (offer.kind === 'hull' || offer.kind === 'boat'){ const V = VESSELS[offer.type] || {}, ti = offer.kind === 'hull' && !!offer.ti, hav = V.cls === 'hav';
    if (!ti && !hav && V.len < 11 && !fleet.some(x => vget(x, 'lic'))) R = {after:null, why:'open', now:null, loses:null};   // (one boat in the open group; the yard and mbBuyWhy say the same)
    // (14.12.2026, Otilie on Discord) the right moved to the new boat at the trade-in: she has it after, with this year's catch on it; the
    // second quota from the special scheme falls away as at any move (mbMove)
    else if (ti && offer.move && vget(cur, 'lic')){ const l = vget(cur, 'lic'); R = licAfter({id:l.id, st:l.st}, V.len, qOf(cur).torsk || 0); R.seller = null; R.now = nowOf(cur); R.loses = null; R.lost = false; }   // (the catch is yours, no seller)
    else if (hav){ R = {after:{acc:'lukket', hav:true, limit:null, used:0, left:null}, now:ti ? nowOf(cur) : null, loses:ov && !(ti && ov === cur.id) ? ov : null}; if (ti) R.lost = !!vget(cur, 'lic') && !offer.keep; }
    else { const had = ti && !!vget(cur, 'lic'), oa = openAfter(ti ? {v:cur, type:offer.type, lic:false} : null, ti ? null : {type:offer.type, lic:false}), isOpen = ti ? oa === cur.id : oa === '+';
      if (!isOpen) R = {after:st('none', BYCATCH.cod, ti ? qOf(cur).byCod || 0 : 0)};
      else { // she is the open-group boat afterwards. Her cod this year: her own when she was it already; coming from a right, what the
        // owner kept (buy: freshQuota and openUsedLoad), and with the right kept as a free right also what was landed on it this year
        // (mbMove puts it with the owner's; § 29, also from a boat of 11 m or more since 26.11.2026)
        const u = !had ? Math.max(cur.id === ov ? qOf(cur).torsk || 0 : 0, kept()) : !offer.keep ? kept() : Math.max(kept(), qOf(cur).torsk || 0);
        R = {after:st('open', rmOpenLimit(V.len, H), u)}; }
      R.now = ti ? nowOf(cur) : null; R.loses = null; if (ti) R.lost = had && !offer.keep; } }
  else return null;
  if (R.seller == null) R.seller = null; if (R.loses == null) R.loses = null;
  return R;
}

// ---- the words (plan 4.5, V3 A; Jonas 25.11.2026: «Vi må gjerne bytte ut ord til noe som er mer forståelig for brukerne … mens det
// enda ivaretar autensiteten»): the plain word first, the trade's own word in brackets the first time on a page. One table, so a word
// is changed in one place. [plain, term] in Norwegian and in English; the English are proposals
const RM_TERMS = {
  open:{no:['felleskvoten for småbåter', 'åpen gruppe'], en:['the small boats\' shared quota', 'the open group']},
  closed:{no:['egen kvote', 'lukket gruppe'], en:['a quota of your own', 'the closed group']},
  right:{no:['kvoterett', 'hjemmel'], en:['quota right', 'participation right']},
  max:{no:['taket ditt i år', 'maksimalkvote'], en:['your cap this year', 'maximum quota']},
  guar:{no:['det du har uansett', 'garantert kvote'], en:['what you have in any case', 'guaranteed quota']},
  vessel:{no:['båtens kvote', 'fartøykvote'], en:['the boat\'s quota', 'vessel quota']},
  factor:{no:['kvotens størrelse', 'kvotefaktor'], en:['the size of the quota', 'quota factor']},
  access:{no:['lov til å fiske torsk, hyse og sei for salg', 'adgang'], en:['leave to fish cod, haddock and saithe for sale', 'access']},
  conf:{no:['får du ikke betalt for', 'inndratt'], en:['you are not paid for', 'confiscated']},
  bladb:{no:['yrkesfisker', 'blad B'], en:['professional fisher', 'blad B']},
  fresh:{no:['høsttillegget for fersk fisk', 'ferskfiskordningen'], en:['the autumn allowance for fresh fish', 'the fresh-fish scheme']},
  struct:{no:['kvote slått sammen fra en annen båt', 'strukturkvote'], en:['a quota merged from another boat', 'structure quota']},
  skipper:{no:['skipper om bord', 'høvedsmann'], en:['skipper aboard', 'master']}};
// the plain word, with the term in brackets when first is true; [no, en]
function rmTermL(key, first){ const T = RM_TERMS[key]; if (!T) return [key, key]; return ['no', 'en'].map(l => first ? T[l][0] + ' (' + T[l][1] + ')' : T[l][0]); }
function rmTerm(key, first){ const t = rmTermL(key, first); return S && S.lang === 'en' ? t[1] : t[0]; }

// ---- why can I not? One table for the reasons a purchase or a move can give: the words deal() (notes, eq, cap), kmBuyWhy and kmWhy
// (km.*), mbMoveWhy (mv.*) and mbBuyWhy (mb.*) return, the trade-in with fish in the hold (hold), and where and when boats are bought.
// Each: a sentence [no, en], how to mend it (fix: [no, en] and the app that has it), and the law behind it (law) where there is one.
// ctx fills the figures in: {n, of, left, need, boat, len}; notes reads the landings itself when they are not given
const RM_WHY = {
  notes:{t:['Banken vil se tre leveringer før den låner ut. Du har {n}.', 'The bank wants to see three landings before it lends. You have {n}.'], fix:['Lever fangst {left} ganger til.', 'Land a catch {left} more times.']},
  eq:{t:['Du har for lite egenkapital til dette kjøpet. Banken krever {need}.', 'You have too little equity for this purchase. The bank asks for {need}.'], fix:['Spar opp, eller bytt inn båten din.', 'Save up, or trade in your boat.'], app:'bank'},
  cap:{t:['Banken låner ikke mer: all gjeld må holde seg innenfor 80 % av verdien på flåten.', 'The bank lends no more: all debt has to stay within 80% of the fleet\'s value.'], fix:['Ha mer egne penger, bytt inn en båt, eller velg en rimeligere båt.', 'Bring more of your own money, trade in a boat, or choose a cheaper one.'], app:'bank'},   // (not «pay down loans», 01.12.2026: paid with the money you have, the purchase needs as much more loan, deal)
  cash:{t:['Du har ikke nok penger til dette.', 'You do not have the money for this.'], app:'bank'},
  bladb:{t:['Du må være yrkesfisker (blad B) for å eie en kvoterett. Du har {n} av {of} dager med levering.', 'You must be a professional fisher (blad B) to own a quota right. You have {n} of {of} days with a landing.'], fix:['Lever fangst med deg om bord til du er der.', 'Land catches with you aboard until you are there.'], app:'kvote', sub:'mine', law:'Deltakerloven § 6'},
  hold:{t:['Lever fangsten før du bytter inn «{boat}». Det som ligger i rommet, følger ikke med til den nye båten.', 'Land the catch before you trade in the «{boat}». What is in the hold does not go with you to the new boat.'], fix:['Gå til et mottak og lever.', 'Go to a fish plant and land it.']},
  yard:{t:['Båter kjøpes og selges på verftet.', 'Boats are bought and sold at the yard.'], fix:['Seil til et verft.', 'Sail to a yard.']},
  order:{t:['Verftet har alt en bestilling fra deg.', 'The yard already has an order from you.']},
  sale:{t:['«{boat}» har noe til salgs. Vent til salget er over.', 'The «{boat}» has something for sale. Wait until the sale is over.']},
  open:{t:['Rederiet kan bare ha én båt på felleskvoten for småbåter (åpen gruppe).', 'The company can only have one boat on the small boats\' shared quota (the open group).'], fix:['Bytt inn båten din, eller kjøp en båt med kvoterett.', 'Trade in your boat, or buy a boat with a quota right.'], law:'Deltakerforskriften (J-66-2026)'},
  'km.gone':{t:['Den er ikke til salgs lenger.', 'It is no longer for sale.']},
  'km.own':{t:['Dette er din egen.', 'This one is your own.']},
  'km.how':{t:['En kvote slått sammen fra en annen båt kan bare legges til en båt som alt har kvoterett.', 'A quota merged from another boat can only be added to a boat that already has a quota right.']},
  'km.boat':{t:['Velg en av båtene dine først.', 'Choose one of your boats first.']},
  'km.type':{t:['En havbåt kan ikke ta en kvoterett for kysten.', 'An ocean vessel cannot take a coastal quota right.']},
  'km.listed':{t:['Den båten ligger til salgs.', 'That boat is for sale.']},
  'km.haslic':{t:['Den båten har alt en kvoterett. Der kan en ny bare slås sammen med den.', 'That boat already has a quota right. A new one can only be merged with it there.']},
  'km.len':{t:['Kvoteretten hører til båter under {len} m og kan ikke flyttes til en båt på {len} m eller mer.', 'The quota right belongs to boats under {len} m and cannot be moved to a boat of {len} m or more.'], law:'Kvoteforskriften for kystflåten § 6'},
  'km.nolic':{t:['Båten har ingen kvoterett å slå den sammen med.', 'The boat has no quota right to merge it with.']},
  'km.group':{t:['Kvoter kan bare slås sammen innenfor samme lengdegruppe, og bare fra 11 m og opp.', 'Quotas can only be merged within the same length group, and only from 11 m up.'], law:'Kvoteforskriften for kystflåten § 9'},
  'km.cap':{t:['Båten har ikke plass til mer: det er et tak på hvor mye kvote én båt kan samle.', 'The boat has no room for more: there is a cap on how much quota one boat can gather.'], law:'Kvoteforskriften for kystflåten § 12'},
  'km.none':{t:['Båten har ingen kvoterett.', 'The boat has no quota right.']},
  'km.hav':{t:['Havtillatelsene selges sammen med båten, på verftet.', 'The ocean permits are sold with the vessel, at the yard.']},
  'km.two':{t:['Den andre kvoten fra den særlige ordningen kan ikke selges. Den faller bort.', 'The second quota from the special scheme cannot be sold. It falls away.'], law:'Kvoteforskriften kap. 2 § 6'},
  'km.sea':{t:['Båten må ligge i havn.', 'The boat must lie in port.']},
  'km.busy':{t:['Båten losser. Vent til hun er ferdig.', 'The boat is landing. Wait until she is done.']},
  'km.drift':{t:['Ingen fangst er levert på kvoteretten i år eller de to årene før.', 'No catch has been landed on the quota right this year or the two before.']},
  'km.coop':{t:['Kvoteretten er i kvotesamarbeid i år.', 'The quota right is in a quota cooperation this year.'], law:'J-209-2026 § 31'},
  'km.hold':{t:['Lever fangsten først. Det som ligger i rommet, må være levert før kvoteretten flyttes eller legges ut.', 'Land the catch first. What is in the hold must be landed before the quota right is moved or put out.'], fix:['Gå til et mottak og lever.', 'Go to a fish plant and land it.']},
  'km.ops':{t:['Slå av driftsplanen på båten først.', 'Switch the boat\'s operating plan off first.'], app:'plan'},
  'km.many':{t:['Du har alt tre ting til salgs. Vent til en av dem er solgt.', 'You already have three things for sale. Wait until one of them is sold.']},
  'hav.none':{t:['Registeret har ingen slik tillatelse igjen å selge.', 'The register has no such permit left to sell.']},
  'mb.aboard':{t:['Du er om bord. Gå om bord i en annen båt før hun selges.', 'You are aboard. Go aboard another boat before she is sold.'], app:'rederi'},
  'mb.only':{t:['Rederiet må ha en båt igjen.', 'The company must keep a boat.']},
  'mb.gear':{t:['Hun har redskap i sjøen. Ta det opp først.', 'She has gear in the sea. Take it up first.']},
  'mb.del':{t:['Hun er underveis med en skipper fra megleren.', 'She is under way with a skipper from the broker.']},
  'km.short':{t:['Kvoten har under ett år igjen.', 'The quota has under a year left.']},
  'mv.order':{t:['Båten byttes inn. Vent til det er gjort.', 'The boat is being traded in. Wait until that is done.']},
  'mv.same':{t:['Kvoteretten står alt på den båten.', 'The quota right is already on that boat.']},
  'mv.tolisted':{t:['Båten den skulle til, ligger til salgs.', 'The boat it would go to is for sale.']},
  'mb.open':{t:['Rederiet kan bare ha én båt på felleskvoten for småbåter (åpen gruppe).', 'The company can only have one boat on the small boats\' shared quota (the open group).'], fix:['Kjøp en båt med kvoterett, eller selg båten din først.', 'Buy a boat with a quota right, or sell your boat first.'], law:'Deltakerforskriften (J-66-2026)'}};
// mbMoveWhy and mbBuyWhy share the quota market's words where they mean the same
for (const k of ['gone', 'none', 'hav', 'listed', 'sea', 'busy', 'coop', 'drift', 'two', 'short', 'boat', 'type', 'haslic', 'len', 'hold', 'ops']) RM_WHY['mv.' + k] = RM_WHY['km.' + k];
for (const k of ['listed', 'type', 'sea', 'busy', 'hold', 'ops', 'many', 'coop']) RM_WHY['mb.' + k] = RM_WHY['km.' + k];   // (coop: the passive boat of a quota cooperation, mbWhy)
RM_WHY['mb.order'] = RM_WHY['mv.order'];
for (const k of ['gone', 'own']) RM_WHY['mb.' + k] = RM_WHY['km.' + k];
RM_WHY['mb.bladb'] = RM_WHY['km.bladb'] = RM_WHY.bladb; RM_WHY['mb.cash'] = RM_WHY['km.cash'] = RM_WHY.cash;
// {code, t:[no, en], fix:[no, en]|null, app, sub, law} with the figures filled in, or null for a code the table does not have
function rmWhy(code, ctx){
  const W = code && RM_WHY[code]; if (!W) return null;
  const c = Object.assign({}, ctx); if (code === 'notes'){ if (c.n == null) c.n = (S.sales || []).length; if (c.left == null) c.left = Math.max(0, 3 - c.n); }
  const fill = s => s.replace(/\{(\w+)\}/g, (m, k) => c[k] != null ? c[k] : '');
  return {code, t:W.t.map(fill), fix:W.fix ? W.fix.map(fill) : null, app:W.app || null, sub:W.sub || null, law:W.law || null};
}
