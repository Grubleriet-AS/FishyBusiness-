// ---------- Fiskarlag 2, FL3: the agreements between a lag and the fish plants (steg 200; docs/planer/fiskarlag-2.md; Jonas 07.12.2026:
// the agreements lie «hos de forskjellige fiskemottakene», and a good lag is to pay when «alle drar i samme retning») ----------
// The numbers and the rules, pure: the server has the same table (supabase/migrations/20261207230000_lag2_avtale.sql lag2_avt_kg,
// lag2_avt_pct, lag2_avtale_f; tests/unit/lag.test.mjs reads that file and holds the two together), counts what is landed and says
// what each member gets. The app is ui/10x-lag.js.
//  * an agreement is one species to one plant inside a real week, in one of three sizes: 3, 10 and 30 tonnes of cod with 4, 7 and 10 %
//    bonus (Jonas' choice V6, 07.12.2026), the other species by their price (f: saithe twice the kilos, halibut half). Measured in
//    production 07.12.2026: a player landed 0.7 tonnes a week at her best plant of one species in the median, 11.5 at the 90th percentile.
//  * filled, with three members or more who each landed their share of it (5 % of the agreement, 500 kg at the most), it gives the
//    whole per cent of the value of each member's kilos that counted; from 60 % half of it; under that nothing, and nothing is lost.
//    The bonus is for the agreed kilos: the landings count in the order they came until the agreement is full (the server counts).
//  * the independent control 07.12.2026 found that the plants' species were not sorted by what they take most of (mk.sp is {kg,
//    months}, not a list), that the register's 'krabbe' (the brown crab) was read as the game's king crab, and that «in season» held
//    for the week's first day only (a real week is 42 days in the game): all three are put right here.
//  * FL6 (steg 204, Jonas 08.12.2026): a fourth size, «Hovedleverandør», 60 tonnes of cod with 12 %, for a lag on level 3 or higher
//    with the plant (LAG_REP below). The first three are offered to every lag (sizes).
const LAG_AVT = {kg:[3000, 10000, 30000, 60000], pct:[4, 7, 10, 12], sizes:3,
  f:{torsk:1, hyse:1.5, sei:2, lyr:2, lange:2.5, brosme:2.5, uer:2, kveite:0.5, breiflabb:1, makrell:2, krabbe:0.1, taskekrabbe:2, sjokreps:0.2, hummer:0.1},
  half:0.6, min:3, max:3, season:0.7, pick:2, top:3, share:0.05, shareMax:500, days:42};
const lagAvtKg = (sp, size) => LAG_AVT.f[sp] && LAG_AVT.kg[size - 1] ? Math.round(LAG_AVT.kg[size - 1] * LAG_AVT.f[sp]) : null;
const lagAvtPct = size => LAG_AVT.pct[size - 1] || null;
// what a member must have landed herself to count as one of the three
const lagAvtMin = kg => Math.min(LAG_AVT.shareMax, Math.round(kg * LAG_AVT.share));
// the share of the per cent a finished agreement gives: got kilos of kg, landed by n members
const lagAvtF = (got, n, kg) => !(n >= LAG_AVT.min) || !(kg > 0) ? 0 : got >= kg ? 1 : got >= LAG_AVT.half * kg ? 0.5 : 0;
// a member's bonus: the per cent of the value she landed on the agreement herself, by the share f
const lagAvtTillegg = (meKr, pct, f) => Math.round(Math.max(0, +meKr || 0) * (+pct || 0) / 100 * (+f || 0));
const lagHash = s => { let h = 7; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
// the game's months a real week touches (gh: the game's hour when it began; the game's clock runs six times the real one, so the
// week is 42 days there): two months, now and then three
function lagMonths(gh){ const out = []; for (let d = 0; d <= LAG_AVT.days; d += 7){ const m = gDate(gh + d * 24).getUTCMonth(); if (!out.includes(m)) out.push(m); } return out; }
// the register's names for the species a plant takes in are the sales notes': its 'krabbe' is the brown crab and 'kongekrabbe' the king
// crab, which is the game's 'krabbe' (as ui/08c-start.js reads them)
const lagRegSp = k => k === 'krabbe' ? 'taskekrabbe' : k === 'kongekrabbe' ? 'krabbe' : k;
// what a plant offers the lags in week w: up to two species, each in the three sizes. The species are drawn from the three the plant
// takes in most of (its own landings, mk.sp by kilos; cod, haddock and saithe where the game has no such list: an agreement for a
// species hardly anyone lands there cannot be filled), that are in season in every month the week touches (av at 0.7 or more) and
// have a size in the table, by the week and the plant: everyone sees the same, and a plant changes from week to week. months: the
// game's months of the week (lagMonths), or one month. A place that is not a fish plant offers nothing
// lvl: the lag's level with the plant (LAG_REP): the per cent has the level's points in it, and from level 3 the fourth size is offered.
// Without it: the three sizes on the plain terms
function lagTilbud(port, w, months, lvl){
  if (!port || !port.mottak) return [];
  const ms = (Array.isArray(months) ? months : [months]).map(m => ((m | 0) % 12 + 12) % 12);
  const fit = s => !!(SPECIES[s] && !SPECIES[s].npc && LAG_AVT.f[s] && (!SPECIES[s].av || ms.every(m => SPECIES[s].av[m] >= LAG_AVT.season)));
  const kgOf = v => (v && (v.kg != null ? v.kg : v[0])) || 0;
  const own = port.mk && port.mk.sp ? Object.entries(port.mk.sp).map(([k, v]) => [lagRegSp(k), kgOf(v)]).filter(e => e[1] > 0 && fit(e[0])).sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)).map(e => e[0]).slice(0, LAG_AVT.top) : [];
  const pool = own.length ? own : ['torsk', 'hyse', 'sei'].filter(fit);
  return pool.map(sp => [lagHash(w + ':' + port.id + ':' + sp), sp]).sort((a, b) => a[0] - b[0] || (a[1] < b[1] ? -1 : 1)).slice(0, LAG_AVT.pick)
    .map(([, sp]) => ({sp, sizes:lagSizes(lvl).map(size => ({size, kg:lagAvtKg(sp, size), pct:lagAvtPctAt(size, lvl)}))}));
}

// ---------- FL6: the lag's standing with each plant, and «Fast leverandør» (steg 204; supabase/migrations/20261208060000_lag2_rep.sql
// has the same numbers, lag2_rep_at, lag2_rep_add and lag2_fast_close, and tests/unit/lag.test.mjs holds the two together; Jonas'
// choices 08.12.2026) ----------
//  * a lag has a level from 1 to 5 with each plant, by the agreements it has filled there, ever (two a week at the most count, as a
//    plant offers two species a week: the server counts): 3, 8, 15 and 25 give level 2 to 5.
//    It never sinks: nothing is taken away for being away, or for an agreement that is not filled. The size of the lag does not enter.
//  * each level from level 2 gives one percentage point more bonus on an agreement signed there (+4 at the most), written on the
//    agreement when it is signed. From level 3 the fourth size can be signed.
//  * the fast leverandør of a plant is the lag that filled most agreements there in a season of the league, in three of its four
//    weeks or more; it stands by the plant the whole next season.
const LAG_REP = {at:[3, 8, 15, 25], add:1, max:4, hoved:3, weeks:3};
const lagRepLvl = n => 1 + LAG_REP.at.filter(a => (+n || 0) >= a).length;
const lagRepNext = n => { const a = LAG_REP.at.find(a => a > (+n || 0)); return a == null ? null : a; };
const lagRepAdd = lvl => Math.min(LAG_REP.max, Math.max(0, ((lvl | 0) || 1) - 1) * LAG_REP.add);
const lagAvtPctAt = (size, lvl) => lagAvtPct(size) == null ? null : lagAvtPct(size) + lagRepAdd(lvl);
const lagSizes = lvl => LAG_AVT.kg.map((_, i) => i + 1).filter(z => z <= LAG_AVT.sizes || ((lvl | 0) || 1) >= LAG_REP.hoved);
// rows: one for each lag at one plant in a season, {lag, n (agreements filled), weeks (in how many weeks), kg, born}. The lag that is
// the plant's fast leverandør, or null: most filled with three weeks or more, then most kilos, then the oldest lag
function lagFast(rows){
  const ok = (rows || []).filter(r => r.weeks >= LAG_REP.weeks && r.n > 0).sort((a, b) => b.n - a.n || (b.kg || 0) - (a.kg || 0) || (a.born || 0) - (b.born || 0) || (a.lag < b.lag ? -1 : 1));
  return ok.length ? ok[0].lag : null;
}

// ---------- FL4: the lag's week (steg 201; supabase/migrations/20261207235000_lag2_uke.sql has the same numbers, lag2_uke_pts,
// lag2_uke_step, lag2_uke_hours and lag2_uke_kr, and tests/unit/lag.test.mjs holds the two together) ----------
//  * each member gives points for what she lands in the week, anywhere on the coast, against her own boat: 1 point for each per cent
//    of five full holds, 100 at the most. A small boat and a trawler that both land five holds give the same, and one who has not
//    landed gives 0: nobody pulls the lag down. Measured in production 07.12.2026: half of the players landed 1.4 holds or more in
//    a week, a quarter 5.7 or more, so a typical member gives about 50 points.
//  * three steps for the lag: 300, 800 and 1 500 points. When the week is over each member with 20 points or more gets a prize for
//    the step reached: a share of what her boat earns in an hour (the missions' curve, turCapOf in 09g-turer.js), in step with her
//    own points. With 100 points it is a quarter, a half and a whole hour: about 5, 10 and 20 % of what five holds bring.
const LAG_UKE = {loads:5, cap:100, steps:[300, 800, 1500], min:20, hours:[0.25, 0.5, 1], holdMin:500};
const lagPoeng = (kg, hold) => Math.min(LAG_UKE.cap, Math.floor(Math.max(0, +kg || 0) * 100 / (LAG_UKE.loads * Math.max(LAG_UKE.holdMin, +hold || 0))));
const lagTrinn = pts => LAG_UKE.steps.filter(s => pts >= s).length;
const lagUkeKr = (hold, step, pts) => !(pts >= LAG_UKE.min) || !LAG_UKE.hours[step - 1] ? 0
  : Math.round(turCapOf(Math.max(100, +hold || 0)) * LAG_UKE.hours[step - 1] * Math.min(pts, LAG_UKE.cap) / 100 / 100) * 100;

// ---------- FL5: the league of the lags (steg 203; supabase/migrations/20261208030000_lag2_liga.sql has the same numbers, lag2_liga_pts,
// lag2_liga_hours and lag2_liga_kr, and tests/unit/lag.test.mjs holds the two together; Jonas' choices L1 and L2, 07.12.2026) ----------
//  * a season is four real weeks. A lag's league points of a week are the sum of its ten members with most points (1 000 at the most)
//    and 100, 200 or 300 for each agreement filled, by its size (400 for the fourth, FL6): a lag of twelve can measure itself against one of thirty.
//  * divisions of twenty lags, a ladder; the three best go up and the three last down, and nothing else is lost.
//  * the members of the three best lags of a division get 2, 1 and 0.5 hours of what their boat earns, in step with their own points in
//    the season (400 give all of it, under 20 nothing).
const LAG_LIGA = {weeks:4, top:10, cap:1000, avt:[100, 200, 300, 400], div:20, move:3, hours:[2, 1, 0.5], min:20, full:400, per:3};
// pts: each member's points of the week; sizes: the sizes (1–3) of the agreements filled
const lagLigaPoeng = (pts, sizes) => Math.min(LAG_LIGA.cap, (pts || []).map(v => Math.max(0, +v || 0)).sort((a, b) => b - a).slice(0, LAG_LIGA.top).reduce((a, b) => a + b, 0))
  + (sizes || []).reduce((a, z) => a + (LAG_LIGA.avt[z - 1] || 0), 0);
const lagLigaSesong = w => Math.floor(w / LAG_LIGA.weeks);
const lagLigaKr = (hold, place, pts) => !(pts >= LAG_LIGA.min) || !LAG_LIGA.hours[place - 1] ? 0
  : Math.round(turCapOf(Math.max(100, +hold || 0)) * LAG_LIGA.hours[place - 1] * Math.min(pts, LAG_LIGA.full) / LAG_LIGA.full / 100) * 100;
// the places of a division that give a prize: one for each three lags in it, three at the most (a division of one or two gives none)
const lagLigaPremier = n => Math.min(LAG_LIGA.move, Math.floor(Math.max(0, +n || 0) / LAG_LIGA.per));
// a closed division: rows [{id, div, place, pts}] of one season, nd the lowest division. Who goes up (1) and down (-1), as the server
// says it before the holes are filled: up from a place among the three first with points, not from the top; down from among the three
// last, not from the lowest division, and never one of the three first
function lagLigaFlytt(rows, nd){
  const n = {}; for (const r of rows) n[r.div] = (n[r.div] || 0) + 1;
  return rows.map(r => ({id:r.id, mv:r.div > 1 && r.place <= LAG_LIGA.move && r.pts > 0 ? 1 : r.div < nd && r.place > LAG_LIGA.move && r.place > n[r.div] - LAG_LIGA.move ? -1 : 0}));
}

// ---------- FL5: the lag's records (steg 203; supabase/migrations/20261208050000_lag2_rec.sql lag2_rec_cap has the same ceilings, and
// tests/unit/lag.test.mjs holds the two together) ----------
// The largest fish of each species among the members. The records lie in each player's own save (09b-records.js), so the game tells
// the server its own (lag2_rec_put), and the server takes no weight over the species' ceiling: five standard deviations over the
// middle fish of the species' size curve (sampleFish in 03-simulation.js; the skrei's curve for cod), never over the weight a fish is
// let go at (maxKg, the halibut), rounded up to a whole kilo. A fish over it has not come from the game's own sea.
const LAG_REC = {sd:5};
function lagRecCap(sp){ const s = SPECIES[sp]; if (!s || s.npc || !s.size) return null;
  const top = z => z[0] * Math.exp(z[1] * LAG_REC.sd), c = Math.max(top(s.size), s.skreiSize ? top(s.skreiSize) : 0);
  return Math.ceil(s.maxKg ? Math.min(c, s.maxKg) : c); }

// ---------- FL7: «Be laget» (steg 205; supabase/migrations/20261208070000_lag2_help.sql has the same numbers, lag2_help_qty,
// lag2_help_kr, lag2_help_max and lag2_help_pts, and tests/unit/lag.test.mjs holds the two together; Jonas' choices 08.12.2026) ----------
//  * a member asks her lag for ice, bait or the mending of nets; up to three others give one part each: 200 kg of ice or 20 kg of bait
//    from the giver's own stock, or mending worth 600 kr at the net loft's price, which is work and costs the giver nothing.
//  * the ceilings are the server's: three asks a day, ten parts a day from one giver, and 4 000 kr of value a day to the one who asks
//    (a quarter of the median landing, 16 600 kr, measured in production 08.12.2026). Never kroner, gear or anything bought.
//  * the giver gets 2 points a part, 20 a week at the most, in the step of the lag's week (not in the league).
//  * the stocks lie in each player's save: the giver's part is taken out of hers before the server is asked and put back if it says
//    no (S.lgHp.out), and the one who asked fetches hers in two steps (S.lgHp.upto). What does not fit aboard waits (S.lgHp.pend).
const LAG_HELP = {qty:{is:200, agn:20, bot:600}, kr:{is:300, agn:400, bot:600}, cap:4000, asks:3, per:3, gifts:10, pts:2, ptsMax:20};
const lagHelpPts = n => Math.min(LAG_HELP.ptsMax, LAG_HELP.pts * Math.max(0, n | 0));
// how much better a string of n nets gets for kr of mending (the net loft takes GPRICE.bot kr a net for each tenth)
const lagHelpBot = (kr, n) => !(n > 0) ? 0 : Math.max(0, +kr || 0) / (GPRICE.bot * n) * 0.1;
function lagHelpState(){ const H = S.lgHp || (S.lgHp = {}); H.upto = +H.upto || 0; H.out = Array.isArray(H.out) ? H.out : []; H.pend = H.pend || {};
  H.pend.is = +H.pend.is || 0; H.pend.bot = +H.pend.bot || 0; H.pend.agn = H.pend.agn && typeof H.pend.agn === 'object' ? H.pend.agn : {}; return H; }
// what the boat she is aboard has for one part: 'is', the bait she has most of, 'bot' (mending is work), or null
function lagHelpHave(kind){
  if (kind === 'bot') return 'bot';
  if (kind === 'is') return (S.boat.ice || 0) >= LAG_HELP.qty.is ? 'is' : null;
  if (kind !== 'agn' || !S.pgear) return null;
  const B = baitOf(S.pgear); let best = null; for (const k in B) if (BAITS[k] && B[k] >= LAG_HELP.qty.agn && (best == null || B[k] > B[best])) best = k; return best;
}
// the giver's part out of her stock (dir -1) or back (dir 1); false when she does not have it
function lagHelpMove(kind, sub, dir){
  if (kind === 'bot') return true;
  if (kind === 'is'){ const q = LAG_HELP.qty.is; if (dir < 0 && (S.boat.ice || 0) < q) return false; S.boat.ice = Math.max(0, (S.boat.ice || 0) + dir * q); return true; }
  if (kind === 'agn' && S.pgear && BAITS[sub]){ const B = baitOf(S.pgear), q = LAG_HELP.qty.agn; if (dir < 0 && (B[sub] || 0) < q) return false; B[sub] = Math.max(0, (B[sub] || 0) + dir * q); return true; }
  return false;
}
// a part she got is written in what waits for her (rows: the server's, [{kind, sub, qty}])
function lagHelpGot(rows){ const P = lagHelpState().pend;
  for (const r of rows || []){ const q = Math.max(0, Math.min(2000, +r.qty || 0)); if (r.kind === 'is') P.is += q; else if (r.kind === 'bot') P.bot += q; else if (r.kind === 'agn' && BAITS[r.sub]) P.agn[r.sub] = (P.agn[r.sub] || 0) + q; } }
// what waits is put aboard the boat she is on as far as it fits: the ice to the room's ceiling, the bait as it is, and the mending on
// the string aboard that is worst off, up to what it can be mended to. Returns what went aboard: {is, agn, bot (kr), nets}
function lagHelpPut(){
  const H = lagHelpState(), P = H.pend, b = S.boat, pg = S.pgear, out = {is:0, agn:0, bot:0, nets:0};
  if (P.is > 0 && b){ const kg = Math.max(0, Math.min(P.is, Math.floor((BOAT.iceCap || 0) - (b.ice || 0)))); if (kg > 0){ b.ice = (b.ice || 0) + kg; P.is -= kg; out.is = kg; } }
  if (pg){ const B = baitOf(pg); for (const k in P.agn){ const kg = P.agn[k]; if (kg > 0 && BAITS[k]){ B[k] = (B[k] || 0) + kg; out.agn += kg; } delete P.agn[k]; } }
  for (let i = 0; i < 6 && P.bot > 0 && pg; i++){
    const l = (pg.nets || []).filter(x => x.n > 0 && x.cond < nMax(x) - 0.001).sort((a, c) => a.cond - c.cond)[0]; if (!l) break;
    const per = GPRICE.bot * l.n / 0.1, d = Math.min(nMax(l) - l.cond, P.bot / per), used = Math.min(P.bot, Math.ceil(d * per));
    l.cond = careRound(Math.min(nMax(l), l.cond + d)); P.bot -= used; out.bot += used; out.nets += l.n;
  }
  return out;
}

// ---------- FL8: fadder and recruitment (steg 206; supabase/migrations/20261208080000_lag2_fadder.sql has the same numbers, lag2_fad_max,
// and the milestones by chapter, lag2_ach_ch; tests/unit/lag.test.mjs holds the two together; Jonas' choices 08.12.2026) ----------
//  * the link into a lag (?lag=<code>, ui/10f-cloud.js): a new account that comes by it and has landed fish gives the one who shared it
//    5 points in the step of the lag's week, five a week at the most. Honour and points, never kroner or luck.
//  * a member with ten years of sea time takes apprentices. The fadder sees which milestones of «Første uke på sjøen» the apprentice
//    has taken (the ticks only, after the apprentice is told, and she can turn it off), gets 5 points when a chapter is complete
//    (three a week at the most), and gives the first ice and bait from her own stock through the ledger of «Be laget».
//  * a lag gets 100 points a week of it at the most.
const LAG_FAD = {vpts:5, vweek:5, fpts:5, fweek:3, lag:100, years:10, cap:3, days:14};
function lagFadState(){ const F = S.lgFad || (S.lgFad = {}); F.out = Array.isArray(F.out) ? F.out : []; F.sent = typeof F.sent === 'string' ? F.sent : ''; return F; }
// what the apprentice's game says to the server: the ids of the milestones taken, and nothing else
const lagFadTicks = () => ACH.filter(a => achDone(a.id)).map(a => a.id).sort();
// the fadder's view of an apprentice's ticks (d: the ids): the chapters that are open, each {ch, n, of, left:[the milestones not taken;
// a hidden one is null]}
function lagFadCh(d){
  const has = new Set(Array.isArray(d) ? d : []), out = [];
  for (let ch = 0; ch < ACH_CH.length; ch++){
    const all = ACH.filter(a => a.ch === ch), n = all.filter(a => has.has(a.id)).length;
    if (ch > 0 && out[ch - 1].n < ACH_OPEN) break;
    out.push({ch, n, of:all.length, left:all.filter(a => !has.has(a.id)).map(a => a.hid ? null : a)});
  }
  return out;
}
// the first ice and bait: what the fadder has for it aboard (the bait she has most of), or null; and out of her stock (dir -1) or back
function lagFadHave(){ const sub = lagHelpHave('agn'); return lagHelpHave('is') && sub ? sub : null; }
function lagFadMove(sub, dir){
  if (dir > 0){ lagHelpMove('is', '', 1); lagHelpMove('agn', sub, 1); return true; }
  if (!lagHelpMove('is', '', -1)) return false;
  if (!lagHelpMove('agn', sub, -1)){ lagHelpMove('is', '', 1); return false; }
  return true;
}

// ---------- the rest of FL4b: the lag's quotas (steg 209; supabase/migrations/20261208100000_lag2_kvote.sql; Jonas 08.12.2026:
// «Medlemmet slår det på») ----------
// What a member who chooses to shows her lag: the quotas of the boat she follows, from the meters every other screen reads (rmMeters,
// core/03l-room.js): a species, the kilos left and the limit. Only what is a quota of hers (the open group's, a vessel quota, a maximum
// quota), never a bycatch cap or the caps south of 62° N, and nothing without a limit. One row a species.
const LAG_KV_KINDS = ['open', 'vessel', 'max'];
function lagKvRows(H){
  let M = []; try { M = rmMeters(H); } catch (e){ M = []; }
  const out = [], seen = {};
  for (const r of M){
    if (!LAG_KV_KINDS.includes(r.kind) || r.state === 'none' || !isFinite(r.limit) || !(r.limit > 0) || seen[r.sp]) continue;
    seen[r.sp] = 1; out.push({sp:r.sp, left:Math.max(0, Math.round(isFinite(r.left) ? r.left : 0)), limit:Math.round(r.limit)});
  }
  return out;
}
// is her quota of this species full (what «Avtaler» says by an offer)? False for a species she has no quota of
function lagKvFull(sp, H){
  let M = []; try { M = rmMeters(H); } catch (e){ return false; }
  return M.some(r => r.sp === sp && LAG_KV_KINDS.includes(r.kind) && isFinite(r.limit) && r.limit > 0 && r.state === 'full');
}
function lagKvState(){ const K = S.lgKv || (S.lgKv = {}); K.on = !!K.on; K.sent = typeof K.sent === 'string' ? K.sent : ''; return K; }
