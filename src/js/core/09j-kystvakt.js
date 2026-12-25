// ===== Kystvakta: the inspection at the quay or on the field (Oppdrag 2 V1, 30.10.2026; docs/planer/oppdrag-2.md, docs/systemer/kvoter-og-regler.md 5.30) =====
// At most once a game week the coast guard comes alongside, never in the first week and never in a gale, and asks what the rules engine
// (03e-rules.js) already knows for the place, the gear in the sea and the catch aboard. Nothing is asked that the Regler app would not have
// told you first: «Kan jeg fiske her?» is the answer. A clean check is one sentence, «Kontrollert» in the papers and a smaller chance of the
// next one for two weeks; a remark gets the rule read out with its source, and exactly the consequence the game has today (the cod and the
// bycatch beyond the rule are confiscated at the landing, ui/08-actions.js). No fine (V-A A). Measured in the event kv_check.
const KV = {p:0.5, pAfterOk:0.25, okFor:14 * 1440, gale:13.9, visitMin:30, minLand:3, nets:80, hooks:5000, keep:10, off:0.5, clear:3, gap:{kai:1.5, sjo:6}};
// the coast guard's two ships (tools/boats/kv.py, steg 100, valg 30 V1 C, Jonas 10.11.2026): the 47 m one at the quay and along the coast
// (the inner coast guard), the 93 m one at sea aboard an ocean vessel (the outer coast guard, as at Svalbard and on the banks); each
// model's own length and beam, and the 93 m one's RIB (V2 A). KV.gap is the clear water between her hull and the boat's (m): rafted on
// fenders at the quay, a few metres off at sea; docs/skipsmodeller/kystvakt-grunnlag.md kap. 4
const KVS = {kyst:{t:'kv47', L:47.2, B:10.3}, hav:{t:'kv90', L:93.0, B:16.6, rib:{L:8.5, B:3.0}}};
// the RIB's stages through the check at sea (minutes from the visit's start, together KVH.visitMin): lowered from the davit (2), across
// to the vessel (6), alongside her port side while the inspectors are aboard (74), back (6), hoisted in (2); the times are assumed
// the source each code cites, for Kystposten's story (the story carries the codes only, 09h-press.js; the texts stay in rulesAt)
const KV_REF = {skagby:'FOR-2025-12-19-2805 § 5', nsjo3:'FOR-2025-12-19-2805 §§ 4 og 5', skag3:'FOR-2025-12-19-2805 §§ 4 og 5', gyte18:'J-229-2025 § 2', opp19:'J-99-2026 § 2', kvoteh:'J-209-2026 § 14', seiby:'J-209-2026 § 14', lby:'J-128-2026', bby:'J-128-2026', f49:'Høstingsforskriften § 49', f26:'Høstingsforskriften § 26', f26b:'Høstingsforskriften § 26', f31:'Høstingsforskriften § 31', f33:'Høstingsforskriften § 33', f33a:'Høstingsforskriften § 33a', f18:'Høstingsforskriften § 18', kv40:'Høstingsforskriften § 40', j32b:'J-209-2026 § 32', j32c:'J-209-2026 § 32', henn:'J-209-2026 § 32', borg:'J-209-2026 § 32', kvote:'J-209-2026', byc:'Deltakerforskriften', stengt:'J-melding om stengt felt', gyte:'Forskrift om fredningsområder for kysttorsk', null:'Oslofjordforskriften', oslo:'Oslofjordforskriften', oslog:'Oslofjordforskriften', lopp:'Verneforskriften for Lopphavet', bk1000:'Forskrift om bunnredskap', kc2:'J-136-2026', kc10:'J-138-2026', skag:'Torskeforskriften for Nordsjøen og Skagerrak § 1',
  sk0:'J-237-2025 § 2', sk1:'J-237-2025 § 1', sk2:'J-237-2025 § 1', sk3:'J-237-2025 § 5', sk5:'J-237-2025 § 5', skq:'J-237-2025 §§ 3 og 4', sk7:'Høstingsforskriften § 28', f28:'Høstingsforskriften § 28', f66:'Høstingsforskriften § 66', f29:'Høstingsforskriften § 29 og vedlegg 3f', f18s:'Høstingsforskriften § 18', f25:'Høstingsforskriften § 25', f47s:'Høstingsforskriften §§ 46 og 47', f51s:'Høstingsforskriften § 51', sv58:'Høstingsforskriften § 58', vme:'Forskrift om sårbare marine økosystemer', vmen:'Forskrift om sårbare marine økosystemer'};
// ---- the check at sea aboard an ocean vessel (H2e of docs/planer/havsteget-h2-autoline.md, 06.11.2026): the inspectors come over by the
// ship's boat while she lies off, and look at the position of the gear against høstingsforskriften § 26 and J-187-2026 § 32 along the whole
// line, the marking (§§ 66 and 68), the catch against the vessel quota (J-187-2026 § 14: no bycatch of cod or haddock beyond it), the
// bycatch of saithe (§ 14: 25 % in each catch and of the landed catch), ling and tusk (J-128-2026 and the proposal for 2027: 35 % ling,
// 15 % tusk after the stop), and a sample of the last catch for the minimum sizes (§ 47) and the admixture (§ 49). The texts of §§ 47,
// 49, 50, 51, 66 and 68 were read on Lovdata 06.11.2026 (last amended FOR-2026-10-02-1999); § 14 in J-187-2026 on fiskeridir.no.
const KVH = {visitMin:90, side:0.18, gapMin:30, step:1.0, minFish:20, minHaul:100, keep:3};
const KVRIB = [['ned', 2], ['ut', 6], ['side', 74], ['inn', 6], ['opp', 2]];
// the RIB's stage min minutes into the check: {ph, f} (f the stage's own 0..1); 'davit' before and after; pure, for tests/unit
function kvRib(min){ if (!(min >= 0)) return {ph:'davit', f:0}; let a = 0; for (const [ph, d] of KVRIB){ if (min < a + d) return {ph, f:(min - a) / d}; a += d; } return {ph:'davit', f:1}; }
// § 47 and the length–weight curve are the fishing's own (MIN47, min47Cm, lwKg and minKgAt in 02-species-gear.js, steg 59, 10.11.2026), so
// the sample measures by the same minimum sizes the catch is sorted by. The species sampled are the ones § 49 counts (kvMix); ling and
// tusk have none, and the halibut and the redfish are not in the admixture rules the sample is for
const KV47 = {torsk:MIN47.torsk, hyse:MIN47.hyse, sei:MIN47.sei, blakveite:MIN47.blakveite};
const kvCmKg = lwKg;
const kvMinCm = min47Cm;
// one fish as it comes up, counted in the haul's sample (10-gear.js landFish): [measured, under the minimum size] per species, with the
// minimum for the place where the gear stood worked out once per haul
function kvSampleFish(g, sp, w, p){ const mk = g.msK || (g.msK = {}); if (mk[sp] == null) mk[sp] = minKgAt(sp, p);
  const m = g.ms || (g.ms = {}), r = m[sp] || (m[sp] = [0, 0]); r[0]++; if (w < mk[sp]) r[1]++; }
// a haul done (or stopped) is a catch of its own: its sample and its kilos by species, the last few kept for the coast guard
// (H3e) a snow crab haul keeps its sorting (landSno's tally, 10d-snokrabbe.js) for the sample of §§ 47 and 51 and J-237-2025 § 5
function kvHaulKeep(g, s){ if (!g || !(g.spKg || g.ms || g.snoS)) return; const L = S.kvHaul || (S.kvHaul = []), m = setMid(s), so = g.snoS;
  L.unshift({t:S.t, vid:S.cur, x:+m.x.toFixed(3), y:+m.y.toFixed(3), kind:s.kind, lk:s.lk || null, ms:g.ms || {}, kg:g.spKg || (so ? {snokrabbe:so.kg || 0} : {}), sno:so ? kvSnoTally(so) : undefined}); while (L.length > KVH.keep) L.pop(); }
const kvSnoTally = so => ({n:so.n || 0, kept:so.kept || 0, rel:so.rel || 0, small:so.small || 0, fem:so.fem || 0, soft:so.soft || 0, dead:so.dead || 0, uk:so.uk || 0, ro:so.ro || 0, rd:so.rd || 0});
// § 49: the share under the minimum size allowed in number in each catch. North of 62° N: 15 % of cod, haddock and saithe together with
// trawl and conventional gear (fourth paragraph), 20 % when fishing haddock by line in statistics area 03 (fifth), 20 % cod when fishing
// cod with jig and line within 4 nm of the baseline (seventh: «er det tillat å ha til sammen 20 % torsk under minstemål i antall i de
// enkelte fangster»; read on Lovdata 10.11.2026; the haddock and saithe then by the fourth on their own, an interpretation: the text does
// not say whether the cod under the seventh still counts in the fourth's 15 % of the three together), 15 % Greenland halibut (ninth); elsewhere
// 10 % of each species (first). Returns the worst against its limit, or null with too few fish to say
function kvMix(ms, p, gear, most){
  const n62 = LL(p).lat >= 62, c3 = ['torsk', 'hyse', 'sei'], out = [], cnt = sp => (ms[sp] || [0, 0]);
  const j7 = n62 && (gear === 'juksa' || gear === 'line') && most === 'torsk' && blNm(p) < 4;
  if (j7){ const c = cnt('torsk'), hs = ['hyse', 'sei'], n = hs.reduce((a, sp) => a + cnt(sp)[0], 0), u = hs.reduce((a, sp) => a + cnt(sp)[1], 0);
    if (c[0]) out.push({sp:'torsk', n:c[0], u:c[1], lim:0.20, led:'sjuende'}); if (n) out.push({sp:'hysei', n, u, lim:0.15, led:'fjerde'}); }
  if (n62){ const n = c3.reduce((a, sp) => a + cnt(sp)[0], 0), u = c3.reduce((a, sp) => a + cnt(sp)[1], 0), lim = gear === 'line' && most === 'hyse' && ruHom(p) === '03' ? 0.20 : 0.15;
    if (n && !j7) out.push({sp:'thsei', n, u, lim, led:lim === 0.20 ? 'femte' : 'fjerde'});
    const b = cnt('blakveite'); if (b[0]) out.push({sp:'blakveite', n:b[0], u:b[1], lim:0.15, led:'niende'}); }
  else for (const sp of c3.concat('blakveite')){ const r = cnt(sp); if (r[0]) out.push({sp, n:r[0], u:r[1], lim:0.10, led:'første'}); }
  const all = out.reduce((a, o) => a + o.n, 0); if (all < KVH.minFish) return all ? {few:true, n:all} : null;
  for (const o of out) o.pct = o.u / o.n;
  return out.sort((a, b) => (b.pct - b.lim) - (a.pct - a.lim))[0];
}
// is the boat you follow an ocean vessel (a permit from the ocean register on her)
const kvHav = () => !!(S.lic && S.lic.hav);
// the points along a string the inspectors check the position at: both ends and about every kilometre between (a 6.5 km lenke may have
// one end inside a line its middle is outside)
function kvAlong(a, b){ const d = dist(a, b), n = Math.max(1, Math.ceil(d / KVH.step)), out = []; for (let i = 0; i <= n; i++) out.push({x:a.x + (b.x - a.x) * i / n, y:a.y + (b.y - a.y) * i / n}); return out; }
const kvJoin = (a, and) => a.length > 1 ? a.slice(0, -1).join(', ') + ' ' + and + ' ' + a[a.length - 1] : a[0];
const kvAt = p => typeof coordStr === 'function' ? coordStr(p) : (q => q.lat.toFixed(3) + '° N ' + q.lon.toFixed(3) + '° Ø')(LL(p));
// § 68 for one string outside the baselines: an end buoy with a pole at each end (two flags and two lights in the west, one of each in
// the east), the buoys at most one nautical mile apart, so a string longer than that has buoys between; all of them carry the
// registration mark (§ 66). The autoline system's poles and buoys (5.66 and 5.67 in docs/systemer/redskap.md) are made so: counted here
function kvMarks(s){ const km = s.kind === 'line' && isAuto(s.lk) ? lineKm('auto', s.hooks || 0) : dist(s.a, s.b) / gridScale(setMid(s)); return {ends:2, mid:Math.max(0, Math.ceil(km / 1.852) - 1), km}; }
function kvHavCheck(b, sets, H, len, add, most){
  const R = {pts:0, ends:0, mid:0, sample:null, haulKg:0, reg:null}, f = fmtC, nm = p => f(blNm(p), 1), isSno = s => s.kind === 'teine' && !!(POTS[s.pot] || {}).sno;
  const SNO = sets.some(isSno) || (b.gop && b.gop.sno) || (typeof snoVessel === 'function' && snoVessel());
  // the position: every point along each string against the blocking rules for line with a baiting machine; the set going out now as far as it has gone
  // (H3e) a snow crab string is asked for the snow crab's own rules along it (J-237-2025 §§ 1 and 5: the shelf, 12 nm, the close season;
  // § 58 and the vulnerable ecosystems at Svalbard), the pots in the sea counted for the close season
  const lines = sets.map(s => ({a:s.a, b:s.b, gear:s.kind === 'teine' ? 'teiner' : s.kind, egn:s.kind === 'line' && isAuto(s.lk), sno:isSno(s)}));
  if (b.gop && b.gop.op === 'set' && b.gop.a) lines.push({a:b.gop.a, b:{...b.pos}, gear:b.gop.kind === 'teine' ? 'teiner' : b.gop.kind, egn:!!b.gop.auto, sno:!!b.gop.sno});
  // the remark says where: with the distance from the baseline for the rules that are distances from it, the place alone for the areas
  const WD = /^(f26|f26b|j32c|j32b|sk1)$/, WP = /^(sk2|sv58|vme|vmen)$/;
  for (const L of lines) for (const p of kvAlong(L.a, L.b)){ R.pts++; let r = null; try { r = rulesAt({p, H, len, gear:L.gear, sp:L.sno ? 'snokrabbe' : most, egn:L.egn}); } catch (e){}
    if (r) for (const it of r.items) if (it.block && it.v === 'no'){ const d = WD.test(it.k), w = d || WP.test(it.k), at = (L.sno ? ' Lenka ved ' : ' Lina ved ') + kvAt(p), atEn = (L.sno ? ' The string at ' : ' The line at ') + kvAt(p);
      const where = at + (d ? ' står ' + nm(p) + ' nm fra grunnlinja.' : '.'), whereEn = atEn + (d ? ' is ' + nm(p) + ' nm from the baseline.' : '.');
      add(it.k, it.no + (w ? where : ''), it.en + (w ? whereEn : ''), it.ref, it.url); } }
  // the marking: counted for what is said (the poles and buoys come with the system, and every buoy carries the mark)
  for (const s of sets){ const m = kvMarks(s); R.ends += m.ends; R.mid += m.mid; }
  try { const rg = regOf(b); R.reg = rg && rg.f ? rg.f + '-' + rg.n + '-' + rg.k : null; } catch (e){}
  if (SNO){ R.sno = kvSnoCheck(b, sets.filter(isSno), H, add); return R; }   // a snow crab vessel: no fish quota, bycatch or § 49 to ask about
  // the catch against the vessel quota: cod and haddock aboard with what is landed this year, no bycatch beyond it (§ 14 third paragraph)
  const kgOf = sp => (S.hold || []).filter(x => x.sp === sp).reduce((a, x) => a + x.kg, 0), tot = (S.hold || []).reduce((a, x) => a + x.kg, 0), q = quotaState();
  let LQ = null; try { LQ = licQ(S.lic, H); } catch (e){}
  if (LQ){ const hq = Array.isArray(LQ.hyse) ? LQ.hyse[0] : LQ.hyse, over = (q.hyse || 0) + kgOf('hyse') - hq;
    if (isFinite(hq) && kgOf('hyse') > 0 && over > 0.5) add('kvoteh', 'Hysa om bord fyller mer enn det som er igjen av fartøykvoten, ' + f(over, 0) + ' kg over. Det er ikke adgang til bifangst av torsk eller hyse ut over fartøykvotene; det overskytende blir inndratt ved levering.', 'The haddock aboard fills more than what is left of the vessel quota, ' + f(over, 0) + ' kg over. There is no bycatch of cod or haddock beyond the vessel quotas; the excess is confiscated at the landing.', 'J-209-2026 § 14', RU_J187); }
  // the bycatch: saithe (no gillnet-saithe permit in the game), ling and tusk, in the last catch and in what is aboard
  const K0 = (S.kvHaul || []).find(h => h.vid === S.cur && S.t - h.t < 48 * 60), G = b.gop && b.gop.op === 'haul' && b.gop.spKg ? b.gop : null;
  const haul = G ? {kg:G.spKg, ms:G.ms || {}, p:b.pos, now:true} : K0 ? {kg:K0.kg, ms:K0.ms, p:{x:K0.x, y:K0.y}, t:K0.t} : null;
  const hTot = haul ? Object.values(haul.kg).reduce((a, v) => a + v, 0) : 0; R.haulKg = hTot;
  const BY = [['sei', HAVBY.sei, 'seiby', 'Sei', 'Saithe', 'J-209-2026 § 14', RU_J187], ['lange', lbShare('lange', H), 'lby', 'Lange', 'Ling', 'J-128-2026 §§ 6 og 9', 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-128-2026'], ['brosme', lbShare('brosme', H), 'bby', 'Brosme', 'Tusk', 'J-128-2026 §§ 6 og 9', 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-128-2026']];
  for (const [sp, lim, k, no, en, ref, url] of BY){ if (sp !== 'sei' && !(len >= 28)) continue; if (!(lim < 1)) continue;
    const hs = hTot >= KVH.minHaul ? (haul.kg[sp] || 0) / hTot : 0, ds = tot > 0 ? kgOf(sp) / tot : 0, pct = v => f(v * 100, 0) + ' %', lp = f(lim * 100, 0) + ' %';
    if (hs > lim + 0.005) add(k, no + ' var ' + pct(hs) + ' av ' + (haul.now ? 'fangsten som dras nå' : 'siste fangst') + ' (' + f(haul.kg[sp], 0) + ' av ' + f(hTot, 0) + ' kg); høyst ' + lp + ' er lov som bifangst i de enkelte fangster. Flytt til et felt med mindre ' + no.toLowerCase() + '.', en + ' was ' + pct(hs) + ' of ' + (haul.now ? 'the catch being hauled' : 'the last catch') + ' (' + f(haul.kg[sp], 0) + ' of ' + f(hTot, 0) + ' kg); at most ' + lp + ' is allowed as bycatch in each catch. Move to a ground with less ' + en.toLowerCase() + '.', ref, url);
    else if (ds > lim + 0.005) add(k, no + ' er ' + pct(ds) + ' av fangsten om bord (' + f(kgOf(sp), 0) + ' av ' + f(tot, 0) + ' kg); høyst ' + lp + ' er lov som bifangst ved landing. Det som er over, blir inndratt ved levering.', en + ' is ' + pct(ds) + ' of the catch aboard (' + f(kgOf(sp), 0) + ' of ' + f(tot, 0) + ' kg); at most ' + lp + ' is allowed as bycatch at the landing. What is over is confiscated at the landing.', ref, url); }
  // the sample of the last catch: the minimum sizes (§ 47) and the admixture under them (§ 49). Over the limit: move; the Directorate may
  // close the ground (§ 50 a). Within it, what is under the minimum size is lawful catch (live fish may be let go, the dead are landed, § 51)
  if (haul){ const m = kvMix(haul.ms, haul.p, sets.length ? sets[0].kind : 'line', most); R.sample = m;
    if (m && !m.few && m.pct > m.lim + 1e-9){ const what = m.sp === 'thsei' ? 'torsk, hyse og sei' : m.sp === 'hysei' ? 'hyse og sei' : SPECIES[m.sp].no.toLowerCase(), whatEn = m.sp === 'thsei' ? 'cod, haddock and saithe' : m.sp === 'hysei' ? 'haddock and saithe' : SPECIES[m.sp].en.toLowerCase(), cm = m.sp === 'thsei' ? 'torsk ' + kvMinCm('torsk', haul.p) + ', hyse ' + kvMinCm('hyse', haul.p) + ' og sei ' + kvMinCm('sei', haul.p) + ' cm' : m.sp === 'hysei' ? 'hyse ' + kvMinCm('hyse', haul.p) + ' og sei ' + kvMinCm('sei', haul.p) + ' cm' : kvMinCm(m.sp, haul.p) + ' cm';
      add('f49', 'I stikkprøven av ' + (haul.now ? 'fangsten som dras nå' : 'siste fangst') + ' var ' + m.u + ' av ' + m.n + ' ' + what + ' under minstemålet (' + cm + '), ' + f(m.pct * 100, 0) + ' % i antall; høyst ' + f(m.lim * 100, 0) + ' % er lov i de enkelte fangster. Skift felt; Fiskeridirektoratet kan stenge feltet (§ 50).', 'In the sample of ' + (haul.now ? 'the catch being hauled' : 'the last catch') + ' ' + m.u + ' of ' + m.n + ' ' + whatEn + ' were under the minimum size (' + cm + '), ' + f(m.pct * 100, 0) + ' % in number; at most ' + f(m.lim * 100, 0) + ' % is allowed in each catch. Change ground; the Directorate may close the ground (§ 50).', 'Høstingsforskriften §§ 47 og 49 ' + m.led + ' ledd', RU_HF); } }
  return R;
}
// ---- (H3e of docs/planer/havsteget-h3-snokrabbe.md, 10.11.2026) the check at sea aboard the snow crab vessel. Beside the position along
// each string (kvHavCheck, above) the inspectors look at: the pots in the sea against the cap (høstingsforskriften § 28 tredje ledd:
// «Hvert fartøy kan fangste med maksimalt 8 000 teiner»), the marking (§ 66 tredje ledd: «tydelig merket med fartøyets
// registreringsmerke») and the escape hole closed with cotton thread (§ 29 tredje ledd and vedlegg 3f), the tending and the position
// reports (§ 18: «røktes minst én gang hver tredje uke»; § 25 annet ledd b: «rapporteres minst en gang hver tredje uke etter setting»),
// the crab aboard against the vessel quota and the extra quota for live crab (J-237-2025 §§ 3 and 4; what the landing would confiscate,
// snoLandQ in 10e-krabbefabrikk.js), and a sample of the last haul: no live crab under 9.5 cm over the widest part of the shell kept
// (§§ 46 and 47), all over the minimum size and every dead crab kept (§ 51), and the soft crab (J-237-2025 § 5: «Ved mer enn 20 %
// innblanding av bløtkrabbe i de enkelte fangster, skal fangstingen stoppes og fartøyet skal skifte fangstfelt»; a string set on the same
// field after such a haul is the remark). J-237-2025 read in full on fiskeridir.no 10.11.2026; the paragraphs of høstingsforskriften as the
// plan read them on Lovdata 06.11.2026 (kap. 2; last amended FOR-2026-10-02-1999, seen 10.11.2026). The game's own sorting (landSno) keeps
// and releases by these rules, so uk, ro and rd (kept under the size, released over it, released dead) are 0 until the sorting is the
// crew's or the player's; the check counts them all the same
const KVS_U = 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-237-2025';
function kvSnoCheck(b, ss, H, add){
  const f = fmtC, R = {lenker:ss.length, pots:ss.reduce((a, s) => a + (s.n || 0), 0), max:SNOC.max, mark:0, hole:0, oldD:0, posD:0, q:null, sample:null};
  const g = b.gop && b.gop.sno ? b.gop : null;
  if (g && g.op === 'set' && g.s && !ss.includes(g.s)) R.pots += g.done || 0;   // the string going out now, as far as it has gone
  // § 28: the cap (the setting refuses to go over it, 10-gear.js gearRules; asked here all the same)
  if (R.pots > SNOC.max) add('f28', 'Fartøyet har ' + f(R.pots, 0) + ' snøkrabbeteiner i sjøen; høyst ' + f(SNOC.max, 0) + ' er lov per fartøy.', 'The vessel has ' + f(R.pots, 0) + ' snow crab pots in the sea; at most ' + f(SNOC.max, 0) + ' are allowed a vessel.', 'Høstingsforskriften § 28', RU_HF);
  // § 66 and § 29 with vedlegg 3f: every pot marked with the registration mark, and the escape hole closed with cotton thread
  const cnt = (pot, n) => { const P = POTS[pot] || {}; if (P.mark) R.mark += n; if (P.hole) R.hole += n; };
  for (const s of ss) cnt(s.pot, s.n || 0);
  if (g && g.op === 'set' && g.s && !ss.includes(g.s)) cnt(g.s.pot, g.done || 0);
  if (R.mark < R.pots) add('f66', 'Ikke alle snøkrabbeteinene er merket med fartøyets registreringsmerke.', 'Not all the snow crab pots carry the vessel\'s registration mark.', 'Høstingsforskriften § 66', RU_HF);
  if (R.hole < R.pots) add('f29', 'Ikke alle snøkrabbeteinene har rømmingshull lukket med bomullstråd.', 'Not all the snow crab pots have an escape hole closed with cotton thread.', 'Høstingsforskriften § 29 og vedlegg 3f', RU_HF);
  // §§ 18 and 25: the string that has stood longest untended, and the oldest position report (the catch log reports it, snoTend)
  let sa = null, sr = null;
  for (const s of ss){ const a = (S.t - s.tSet) / 1440, r = (S.t - (s.posRep || s.tSet)) / 1440; if (a > R.oldD){ R.oldD = a; sa = s; } if (r > R.posD){ R.posD = r; sr = s; } }
  if (sa && R.oldD * 24 > SNOC.tendH) add('f18s', 'Lenka ved ' + kvAt(setMid(sa)) + ' har stått i ' + f(R.oldD, 0) + ' døgn uten røkting; snøkrabbeteiner skal røktes minst én gang hver tredje uke, av fartøyet selv.', 'The string at ' + kvAt(setMid(sa)) + ' has stood for ' + f(R.oldD, 0) + ' days untended; snow crab pots must be tended at least once every third week, by the vessel itself.', 'Høstingsforskriften § 18', RU_HF);
  if (sr && R.posD * 24 > SNOC.posH) add('f25', 'Posisjonen for lenka ved ' + kvAt(setMid(sr)) + ' er ikke rapportert på ' + f(R.posD, 0) + ' døgn; den skal rapporteres minst hver tredje uke etter setting.', 'The position of the string at ' + kvAt(setMid(sr)) + ' has not been reported for ' + f(R.posD, 0) + ' days; it must be reported at least every third week after setting.', 'Høstingsforskriften § 25', RU_HF);
  // the vessel quota and the extra quota: the crab aboard against what is left (the live crab first on the extra quota, J-237-2025 § 4)
  try { const q = quotaState(), Q = snoQuota(H), L = snoLandQ(H, q), Y = snoYear(yearH(H)), ref = Y.y <= 2026 ? 'J-237-2025 §§ 3 og 4' : Y.known ? Y.src : 'Spillets bestand etter ' + Math.max(...Object.keys(SNOREG).map(Number));
    if (Q){ R.q = {aboard:L.all, live:L.live, used:q.snokrabbe || 0, base:Q.base + Q.flex, max:Q.max, usedT:q.snoTq || 0, extra:Q.extra, conf:L.conf, ref};
      if (L.conf > 0.5) add('skq', 'Snøkrabben om bord fyller mer enn det som er igjen av fartøykvoten og tilleggskvoten, ' + f(L.conf, 0) + ' kg over. Kvantumet kan ikke overføres til et annet fartøy; det overskytende blir inndratt ved levering.', 'The snow crab aboard fills more than what is left of the vessel quota and the extra quota, ' + f(L.conf, 0) + ' kg over. The quantity cannot be transferred to another vessel; the excess is confiscated at the landing.', ref, KVS_U); } } catch (e){}
  // the sample of the last haul (or the one being hauled): the sorting against §§ 46, 47 and 51, and the soft crab against § 5
  const K0 = (S.kvHaul || []).find(h => h.vid === S.cur && h.sno && S.t - h.t < 48 * 60), now = g && g.op === 'haul' && g.snoS && g.snoS.n ? kvSnoTally(g.snoS) : null;
  const so = now || (K0 && K0.sno), th = now ? 'trekket som pågår' : 'siste trekk', te = now ? 'the haul under way' : 'the last haul';
  if (so && so.n){ R.sample = {...so, now:!!now, pct:so.kept ? so.soft / so.kept : 0};
    if (so.uk > 0) add('f47s', 'I stikkprøven av ' + th + ' var ' + f(so.uk, 0) + ' av ' + f(so.kept, 0) + ' beholdte krabber levende og under minstemålet (9,5 cm over skallets største bredde). Snøkrabbe under minstemålet settes ut levende.', 'In the sample of ' + te + ' ' + f(so.uk, 0) + ' of ' + f(so.kept, 0) + ' crabs kept were alive and under the minimum size (9.5 cm over the widest part of the shell). Snow crab under the minimum size is put back alive.', 'Høstingsforskriften §§ 46 og 47', RU_HF);
    if (so.ro > 0 || so.rd > 0) add('f51s', 'Av ' + th + ' er ' + (so.ro ? f(so.ro, 0) + ' krabber over minstemålet' : '') + (so.ro && so.rd ? ' og ' : '') + (so.rd ? f(so.rd, 0) + ' døde krabber' : '') + ' satt ut. All snøkrabbe over minstemålet og død krabbe skal føres i land.', 'Of ' + te + ' ' + (so.ro ? f(so.ro, 0) + ' crabs over the minimum size' : '') + (so.ro && so.rd ? ' and ' : '') + (so.rd ? f(so.rd, 0) + ' dead crabs' : '') + ' were put back. All snow crab over the minimum size and dead crab must be landed.', 'Høstingsforskriften § 51', RU_HF);
  }
  // over 20 % soft crab in a haul (snoHaulDone keeps the field and the time, S.snoSoft, for softDays): a string set on that field (the same
  // location of the landing notes, lokOfCell) after that haul, or being set there now, is the remark
  const q5 = S.snoSoft;
  if (q5 && q5.l >= 0 && S.t - q5.t <= SNOC.softDays * 1440){ const lok = p => { try { return lokOfCell(p).l; } catch (e){ return -1; } };
    const after = ss.filter(s => s.tSet > q5.t && lok(setMid(s)) === q5.l);
    if (g && g.op === 'set' && g.a && !after.includes(g.s) && lok(g.a) === q5.l) after.push(g.s || {});
    if (after.length) add('sk5', 'Et trekk på feltet hadde ' + q5.pct + ' % bløtkrabbe. Over 20 % skal fangstingen stoppes og fartøyet skifte fangstfelt, men ' + (after.length === 1 ? 'én lenke' : after.length + ' lenker') + ' er satt på samme felt etterpå.', 'A haul on the field had ' + q5.pct + '% soft crab. Over 20% the fishing stops and the vessel changes field, but ' + (after.length === 1 ? 'one string has' : after.length + ' strings have') + ' been set on the same field since.', 'J-237-2025 § 5', KVS_U); }
  return R;
}
function kvState(){ const K = S.kv || (S.kv = {n:0, nOk:0, last:0, ok:null, wk:-1, at:null, visit:null, log:[]}); K.log = K.log || []; return K; }
// the first week is the player's own (the first landings, the first mission), the gale is nobody's time for a boarding, and a boat
// aground or in tow has the rescue service alongside already. She comes to the boat you follow, lying at the quay, fishing or idle
// something to look at (Jonas 25.12.2026: «dropp tomme kontroller»; 40 % of a month's checks were of a boat with no catch and no gear in the
// sea): the boat fishes, has a catch aboard, or has gear of its own standing. The week's check waits for it, and lapses with the week
function kvSomething(b){ return b.status === 'fishing' || (S.hold || []).some(x => x.kg > 0) || (S.sets || []).some(s => s.vid === S.cur && !s.lost); }
function kvReady(){
  const b = S.boat, T = typeof turState === 'function' ? turState() : S.turer; if (!b || !b.pos) return false;
  if (typeof tutOn === 'function' && tutOn()) return false;
  if ((S.landN || 0) < KV.minLand || !(T && (T.done.length || (S.landN || 0) >= KV.minLand + 2))) return false;
  if (!['port', 'fishing', 'idle'].includes(b.status) || b.shift || b.land || b.landQ || !kvSomething(b)) return false;
  let W = 0; try { W = windAt(S.t / 60, b.pos); } catch (e){}
  return W < KV.gale;
}
// the week's roll: once when a new game week begins, a check is set at a random hour of it, with a smaller chance within two weeks of a
// clean one. The hour that comes with the boat ready fires it; a week that passes without (a gale, nothing to look at,
// the first week) lapses; with the game closed the check comes in the hours caught up
function kvHour(){
  const K = kvState(), wk = weekOf(S.t / 60);
  if (K.wk !== wk){ K.wk = wk; K.at = null; const rec = K.ok === true && S.t - K.last < KV.okFor; if (Math.random() < (rec ? KV.pAfterOk : KV.p)) K.at = wk * 168 * 60 + Math.floor(Math.random() * 168) * 60; }
  if (K.at != null && S.t >= K.at && !K.visit && kvReady()){ K.at = null; try { kvArrive(); } catch (e){ console.warn('kv', e); } }
}
// she calls on the VHF and comes alongside; the boat goes on with what it does (no made-up waiting: the check takes the half hour it takes)
// at sea aboard an ocean vessel she lies off and sends the inspectors over in the ship's boat, and the check takes longer (the catch, the
// sample, the marking along the line; 90 minutes, assumed); the vessel goes on working meanwhile
function kvArrive(){
  const b = S.boat, K = kvState(), sea = kvHav() && b.status !== 'port'; K.visit = {t0:S.t, hav:sea || null, vid:S.cur, kg:(S.hold || []).reduce((a, x) => a + x.kg, 0)}; kvBeside(b, K.visit);
  const nm = S.boatName || 'Havbris', kai = b.status === 'port';   // (at the quay she lies where the boat's way out is free, now and then a way off: kvPose)
  if (sea) log('Kystvakta på VHF: «' + nm + '», dette er Kystvakta. Vi ligger av babord og setter over inspektører i lettbåten for kontroll. Fortsett arbeidet.', 'The coast guard on the VHF: «' + nm + '», this is the coast guard. We are lying off and sending inspectors over in the boat for an inspection. Carry on working.', 'nav');
  else log('Kystvakta på VHF: «' + nm + '», dette er Kystvakta. ' + (kai ? 'Vi legger oss like ved og kommer om bord for kontroll.' : 'Vi kommer langs siden for kontroll.'), 'The coast guard on the VHF: «' + nm + '», this is the coast guard. ' + (kai ? 'We are lying close by and coming aboard for an inspection.' : 'We are coming alongside for an inspection.'), 'nav');
  if (typeof toast === 'function') toast(sea ? gL('Kystvakta setter over inspektører for kontroll.', 'The coast guard is sending inspectors over.') : kai ? gL('Kystvakta kommer om bord for kontroll.', 'The coast guard is coming aboard for an inspection.') : gL('Kystvakta kommer langs siden for kontroll.', 'The coast guard is coming alongside for an inspection.'));
  if (typeof hooks !== 'undefined' && hooks.onNpcChange) try { hooks.onNpcChange(); } catch (e){}
}
// which ship comes: the 93 m one to an ocean vessel at sea, else the 47 m one
const kvShip = hav => hav ? KVS.hav : KVS.kyst;
// her centre's distance across from the boat's (km, + to starboard, as kvPose lays it out): at the quay rafted on her port side (the quay
// is to her starboard, berthPose), along the coast off her starboard side, both with the two half-beams and the gap between; at sea aboard
// an ocean vessel off her port side, KVH.side or more (never closer than KVH.gapMin of clear water); pure, for tests/unit
function kvOff(bB, sh, where){
  const half = (bB || 4) / 2 + sh.B / 2;
  if (where === 'hav') return -Math.max(KVH.side, (half + KVH.gapMin) / 1000);
  return where === 'kai' ? -(half + KV.gap.kai) / 1000 : (half + KV.gap.sjo) / 1000;
}
// how far forward of the boat's middle hers may lie at the quay (km), the first that leaves the way out free: her stern level with the
// boat's, then on forward till it is eight metres ahead of the boat's bow; pure, for tests/unit
function kvFwd(L, sh){ const a = Math.max(0, (sh.L - L) / 2), e = (sh.L + L) / 2 + 8, r = []; for (let i = 0; i <= 5; i++) r.push((a + (e - a) * i / 5) / 1000); return r; }
// the boat's way out from its berth as points on its hull and the water to keep round each (km): back off the quay with the heading it lies at to the point berthPath
// (07-harbours.js) goes by, a length and a half astern and out from the quay (nearer the quay, or straight out, where that is shut), round
// on its middle there, and on towards the harbour's point; the ship must stand clear of them all, for she stays where she lies when the
// boat goes (kvGone). berthPath itself searches among the piers and held the game for 0.1-0.6 s as she came (25.12.2026): the way Autonav
// takes past her is laid as the boat goes (16b-dyn.js dynLineHarb). A metre while the hands back it off the berth, and then what that way
// keeps off her (KV.clear and a metre and a half), so it need not wind past her. Empty when no way is known
function kvWayOut(b, bp){
  const out = [], V = VESSELS[b.type] || {}, L = V.len || 8, B = V.beam || 3, F = bp.face, pt = b.port && portById(b.port), P1 = {x:bp.x, y:bp.y}; if (!F || !bp.fwd || !pt) return out;
  const q = (a, o) => ({x:P1.x + (bp.fwd.x * a + F.nx * o) / 1000, y:P1.y + (bp.fwd.z * a + F.nz * o) / 1000}), free = p => { try { return !berthBlocked(p, B / 2) && berthClear(p, P1, 0.5); } catch (e){ return false; } };
  const PL = [q(-1.5 * L, L / 2 + 1), q(-1.5 * L, B)].find(free) || q(0, 3 * B), W = [P1, PL]; if (berthKind(b) !== 'naust' && dist(PL, pt.p) > 0.002) W.push({x:pt.p.x, y:pt.p.y});
  const hull = (x, y, hd, m) => { const s = Math.sin(hd), c = Math.cos(hd); for (let u = -1; u <= 1.01; u += 0.25) for (const v of [-1, 1]) out.push([x + (s * L * u + c * B * v) / 2000, y + (s * B * v - c * L * u) / 2000, m]); };
  const far = (KV.clear + 1.5) / 1000; let hd = bp.hd;
  for (let i = 1; i < W.length; i++){ const A = W[i - 1], C = W[i], n = Math.max(1, Math.ceil(dist(A, C) / 0.002));
    if (i > 1){ const h2 = Math.atan2(C.x - A.x, A.y - C.y), t = Math.atan2(Math.sin(h2 - hd), Math.cos(h2 - hd)); for (let k = 0; k <= 8; k++) hull(A.x, A.y, hd + t * k / 8, far); hd = h2; }
    for (let k = 0; k <= Math.min(n, 75); k++) hull(A.x + (C.x - A.x) * k / n, A.y + (C.y - A.y) * k / n, hd, i > 1 ? far : 0.001); }
  return out;
}
// her place and heading beside the boat: at the quay alongside the boat where she lies (berthPose: the boat's place in the 3D view,
// not the harbour's point that b.pos is at the quay), so far forward that the boat's way out is free (kvFwd, kvWayOut; abeam where it
// cannot be), moved out a metre at a time while her hull would stand on land, on a pier or in a harbour unit (up to 40 m)
function kvPose(b){
  const V = S.kv && S.kv.visit, hav = !!(V && V.hav), sh = kvShip(hav), bV = VESSELS[b.type] || {}, bB = bV.beam || 4;
  let c = b.pos, hd = b.heading || 0, where = hav ? 'hav' : 'sjo', qs = 1, way = [];
  if (!hav && b.status === 'port' && b.port && typeof berthPose === 'function'){
    let bp = null; try { bp = berthPose(b.port, b.type, typeof berthKind === 'function' ? berthKind(b) : 'main') || berthPose(b.port, b.type); } catch (e){ bp = null; }
    if (bp){ c = {x:bp.x, y:bp.y}; hd = bp.hd; where = 'kai'; if (bp.side < 0) qs = -1; way = kvWayOut(b, bp); }
  }
  // (a boat lying with her port side to the quay, F22 OB4: the ship is rafted on her starboard side, the one away from the quay)
  const d0 = kvOff(bB, sh, where) * qs, sg = d0 < 0 ? -1 : 1, fx = Math.sin(hd), fy = -Math.cos(hd), rx = Math.cos(hd), ry = Math.sin(hd), hl = sh.L / 2000, hb = sh.B / 2000;
  const at = (d, a = 0) => ({x:c.x + rx * d + fx * a, y:c.y + ry * d + fy * a});
  const blocked = p => { for (const [u, w] of [[1, 1], [1, -1], [-1, 1], [-1, -1], [0, 1], [0, -1], [0.5, 1], [-0.5, 1]]){ const q = {x:p.x + fx * hl * u + rx * hb * w, y:p.y + fy * hl * u + ry * hb * w};
    if (typeof berthBlocked === 'function' ? berthBlocked(q, 0) : isLand(q)) return true; } return false; };
  const inWay = p => way.some(([x, y, m]) => { const dx = x - p.x, dy = y - p.y; return Math.abs(dx * fx + dy * fy) < hl + m && Math.abs(dx * rx + dy * ry) < hb + m; });
  // out a metre at a time (at sea ten, up to 300 m more, and then the other side); a map block not in yet counts as blocked
  const step = where === 'hav' ? 0.01 : 0.001, n = where === 'hav' ? 30 : 40, bad = p => { try { return blocked(p); } catch (e){ return true; } };
  if (way.length) for (let k = 0; k <= n; k++) for (const a of kvFwd(bV.len || 8, sh)){ const p = at(d0 + sg * k * step, a); if (!inWay(p) && !bad(p)) return {p, hd}; }
  // (no room beside the boat that leaves its way out free, a narrow harbour: she lies off, the nearest place within 500 m with water all
  // round her for the boat to pass, so she shuts no way out of the harbour, and the inspectors come over)
  const w = (bB + 2 * KV.clear) / 2000, open = p => { for (let u = -1; u <= 1.01; u += 0.25) for (let v = -1; v <= 1.01; v += 0.5){ if (Math.abs(u) < 0.99 && Math.abs(v) < 0.99) continue;
    for (const o of [1, 2]){ const q = {x:p.x + fx * (hl + w * o) * u + rx * (hb + w * o) * v, y:p.y + fy * (hl + w * o) * u + ry * (hb + w * o) * v}; if (typeof berthBlocked === 'function' ? berthBlocked(q, w * 1000) : isLand(q)) return false; } } return true; };
  const room = p => { try { return open(p); } catch (e){ return false; } };
  if (way.length) for (let r = 0.05; r <= 0.5; r += 0.015) for (let k = 0; k < 24; k++){ const p = {x:c.x + Math.cos(k * Math.PI / 12) * r, y:c.y + Math.sin(k * Math.PI / 12) * r}; if (!inWay(p) && !bad(p) && room(p)) return {p, hd}; }
  for (const s of where === 'hav' ? [sg, -sg] : [sg]) for (let k = 0; k <= n; k++){ const p = at((s === sg ? d0 : -d0) + s * k * step); if (!bad(p)) return {p, hd}; }
  return {p:at(d0), hd};
}
// the way from A to B (km) round the ship the boat has left (kvGone): the points to go by, empty when she is not in the way. For the line
// Autonav steers by from the field (16b-dyn.js dynLineBuild; from the quay the search among the piers finds it, dynLineHarb). From beside
// her the boat goes ahead till it is clear of her bow before it turns to her side, and out on its free side first when the way is more or less astern:
// the 10 m boat bound south from her port side turned in through her (25.12.2026). Then the corners KV.clear and half a beam off her hull,
// the shortest way that is clear of land and what is fixed in the sea
function kvRound(A, B, beam, len){
  const n = kvNpcs(S.t / 60)[0]; if (!n || !n.left) return [];
  const s = Math.sin(n.hd), c = Math.cos(n.hd), m = (beam / 2 + KV.clear) / 1000, hl = n.L / 2000 + m, hb = n.B / 2000 + m, l = len / 1000;
  const loc = p => { const x = p.x - n.p.x, y = p.y - n.p.y; return [x * s - y * c, x * c + y * s]; }, at = (u, w) => ({x:n.p.x + s * u + c * w, y:n.p.y - c * u + s * w});
  // (whether a leg runs through the box round her, a decimetre in from its edge)
  const hits = (p, q) => { const a = loc(p), b = loc(q); let u0 = 0, u1 = 1; for (const [i, h] of [[0, hl - 1e-4], [1, hb - 1e-4]]){ const d = b[i] - a[i]; if (Math.abs(d) < 1e-9){ if (Math.abs(a[i]) >= h) return false; continue; }
    const t0 = (-h - a[i]) / d, t1 = (h - a[i]) / d; u0 = Math.max(u0, Math.min(t0, t1)); u1 = Math.min(u1, Math.max(t0, t1)); } return u0 < u1; };
  const near = (p, q) => { const d = dist(p, q), f = Math.min(1, 0.15 / (d || 1)); return {x:p.x + (q.x - p.x) * f, y:p.y + (q.y - p.y) * f}; }, legOk = (p, q) => !hits(p, q) && berthClear(p, near(p, q), beam / 2);
  const a = loc(A), b = loc(B), sd = a[1] < 0 ? -1 : 1, on = b[0] - a[0], to = (a[1] - b[1]) * sd, out = [];   // (sd: her side the boat is on; to: how far the way goes over to her other side)
  if (Math.abs(a[0]) < hl && Math.abs(a[1]) < hb + 0.03 && (on >= 0 ? to > 0 : to > on * 0.3)){ const q = to > -on * 0.7 ? at(hl + l / 2, a[1]) : at(a[0] + l, a[1] + sd * 2.5 * l); if (berthClear(A, q, beam / 2)){ out.push(q); A = q; } }
  if (!hits(A, B)) return out;
  const C = [at(hl, hb), at(hl, -hb), at(-hl, -hb), at(-hl, hb)]; let best = null, bd = 1e9;
  for (let i = 0; i < 4; i++) for (const dir of [1, -1]) for (let k = 1; k <= 3; k++){ const W = []; for (let j = 0; j < k; j++) W.push(C[(i + dir * j + 8) % 4]);
    const P = [A, ...W, B]; let d = 0, ok = true; for (let j = 1; j < P.length && ok; j++){ d += dist(P[j - 1], P[j]); ok = d < bd && legOk(P[j - 1], P[j]); } if (ok){ best = W; bd = d; } }
  return best ? out.concat(best) : out;
}
// the key of what her place depends on (the boat's harbour, berth and type, or her position and heading at sea): kvMinute works her
// place out again only when it changes (at the quay that is once, not every game minute)
const kvKey = b => b.status === 'port' ? 'p|' + b.port + '|' + b.type + '|' + (typeof berthKind === 'function' ? berthKind(b) : '') : 's|' + b.pos.x.toFixed(4) + '|' + b.pos.y.toFixed(4) + '|' + (b.heading || 0).toFixed(3) + '|' + b.type;
function kvSide(b){ return kvPose(b).p; }
// the quay and berth the boat lies at (null at sea)
const kvQuay = b => b.status === 'port' ? b.port + '|' + (typeof berthKind === 'function' ? berthKind(b) : 'main') : null;
// she lies beside the boat: her place (worked out again when what it depends on has changed), where the boat is for the minute between
// (v.b, kvNpcs), and where and how the boat was seen last (v.at), which is what the word is about if the boat goes
function kvBeside(b, v){
  const k = kvKey(b); if (v.q === undefined) v.q = v.hav ? null : kvQuay(b);
  if (k !== v.key){ const q = kvPose(b); v.p = q.p; v.hd = q.hd; v.key = k; v.b = b.status === 'port' ? null : {x:b.pos.x, y:b.pos.y}; }
  v.v = b.status === 'sailing' ? b.v || 0 : 0; v.at = {st:b.status, x:b.pos.x, y:b.pos.y};
}
// the boat has left her (Jonas 25.12.2026: «skipet blir liggende»; until then she followed the boat out from the quay for the rest of the
// half hour, tilbakemelding #1719 and #1489): from the quay when the lines come in or the boat moves to the other quay; at sea when the
// boat sets off, is towed or is in harbour. A boat that drifts, fishes, works its gear or tows its trawl (by hand it is «sailing») has not
function kvGone(b, v){
  if (v.q) return kvQuay(b) !== v.q || !!b.shift;
  if (b.status === 'sailing') return !(b.gop || b.slep || b.kast);
  return !['fishing', 'idle', 'adrift', 'aground', 'engine'].includes(b.status) || !!(v.b && dist(v.b, b.pos) > KV.off);
}
function kvMinute(){
  const K = S.kv; if (!K || !K.visit) return; const v = K.visit, own = v.vid == null || v.vid === S.cur;
  // (the vessel she came to, also when you follow another one of yours now; sold meanwhile, there is nothing left to check)
  if (own) return kvVisit(); const w = vesselById(v.vid); if (w) onVessel(w, kvVisit); else kvAway();
}
function kvVisit(){
  const b = S.boat, v = S.kv.visit, done = () => { try { kvFinish(); } catch (e){ console.warn('kv', e); } };
  if (!v.left){
    if (v.q === undefined) v.q = v.hav ? null : kvQuay(b);   // (a visit in a save from before 25.12.2026)
    // she stays where she lay, says her word on what she got to see, and goes when the check would have been over
    if (kvGone(b, v)){ v.left = S.t; v.v = 0; v.b = null; done(); }
    else kvBeside(b, v);
  }
  if (S.t - v.t0 >= (v.hav ? KVH.visitMin : KV.visitMin)){ if (!v.left) done(); kvAway(); }
}
// she is gone from the chart and the 3D view
function kvAway(){ kvState().visit = null; if (typeof hooks !== 'undefined' && hooks.onNpcChange) try { hooks.onNpcChange(); } catch (e){} }
// the coast guard's ship on the chart and in 3D while she lies alongside (05-vessels.js npcStates)
// her own model (vtype: tools/boats/kv.py), length and beam; at sea her RIB's clock (rib.t0, kvRib)
// (off a boat that lies drifting, sets or hauls along a string, or swings at anchor, she goes with the boat between the minute steps, as
// the boat is drawn along the minute's move (ui/04-panels-instruments.js livePose), from where the boat lay when her place was worked
// out (v.b): kvMinute runs before the minute's drift is applied, so she stood up to two minutes' drift from the boat, and a boat drifting
// toward her side went in under her hull, tilbakemelding #750; at the quay she stays where her place was worked out)
// (left: the boat has gone and she lies where she lay (kvGone, asked here too: kvMinute sees it up to a minute after): Autonav steers round her as round any vessel lying still, 11b-obstacles.js
// fixBoats and 05e-sjovei.js sjvNear, and her RIB is in its davit)
function kvNpcs(H){ const K = S.kv; if (!K || !K.visit) return []; const v = K.visit, sh = kvShip(v.hav), w = v.vid != null && v.vid !== S.cur ? vesselById(v.vid) : null, b = w ? w.boat : S.boat, left = !!v.left || !!(v.at && b && b.pos && kvGone(b, v)); let p = v.p;
  if (!left && v.b && b && b.pos && b.status !== 'port'){ const f = H > 0 ? clamp(H * 60 - S.t, 0, 1) : 0, m = [b.anch && b.anch.mv, b.gop && b.gop.mv, b.drv && b.drv.st === b.status ? b.drv : null].find(q => q && q.t === S.t);
    p = {x:v.p.x + b.pos.x - v.b.x + (m ? m.x * f : 0), y:v.p.y + b.pos.y - v.b.y + (m ? m.y * f : 0)}; }
  return [{id:'kv', name:'Kystvakta', type:'kyst', vtype:sh.t, p, hd:v.hd, cog:v.hd, v:left ? 0 : Math.round((v.v || 0) * 10) / 10, st:!left && v.v > 0.5 ? 'sailing' : 'idle', coast:true, kv:true, left, L:sh.L, B:sh.B, liv:1,
    rib:v.hav && sh.rib ? {t0:left ? (v.left || S.t) - KVH.visitMin : v.t0, L:sh.rib.L, B:sh.rib.B} : null}]; }
// the sums of gear in the sea where a predicate holds (§ 33 and § 33a inside the fjord lines); pure, for tests/unit
function kvSums(sets, inside){ let nets = 0, hooks = 0; for (const s of sets || []){ if (!inside(s)) continue; if (s.kind === 'garn' && s.ty !== 'breiflabb') nets += s.n || 0; else if (s.kind === 'line') hooks += s.hooks || 0; } return {nets, hooks}; }
// the species a set or the hold mostly holds (for the rules that ask what you fish for)
function kvMostSp(sets){ const kg = {}; for (const s of sets) for (const sp in (s.acc || {})) kg[sp] = (kg[sp] || 0) + ((s.acc[sp] || {}).kg || 0); for (const x of S.hold || []) kg[x.sp] = (kg[x.sp] || 0) + x.kg;
  let best = null; for (const sp in kg) if (kg[sp] > 0 && (!best || kg[sp] > kg[best])) best = sp; return best; }
// what she asks: the blocking rules of the place for every gear in the sea and the jig where the boat fishes, the nets and hooks inside
// the fjord lines, the bycatch without access, the cod beyond the quota, and gear that has stood past its tending. Returns the remarks with
// their sources, and what was looked at
function kvCheck(b){
  const H = S.t / 60, len = (typeof BOAT !== 'undefined' && BOAT.len) || 7, out = [], seen = {}, add = (k, no, en, ref, url) => { if (seen[k]) return; seen[k] = 1; out.push({k, no, en, ref, url}); };
  const sets = (S.sets || []).filter(s => s.vid === S.cur && !s.lost && s.a && s.b), hand = !(S.equip && S.equip.jukse > 0), most = kvMostSp(sets);
  const probe = (p, gear, sp, mesh) => { let r = null; try { r = rulesAt({p, H, len, gear, sp, hand, mesh}); } catch (e){} if (r) for (const it of r.items) if (it.block && it.v === 'no' && it.k !== 'skag') add(it.k, it.no, it.en, it.ref, it.url); };
  // an ocean vessel's gear is checked along the whole string (kvHavCheck, below); a coastal boat's at its middle, and the jig where she fishes
  const hav = kvHav();
  if (!hav){ for (const s of sets) probe(setMid(s), s.kind === 'teine' ? 'teiner' : s.kind, most, s.kind === 'garn' ? s.mesh : undefined);
    if (b.status === 'fishing') probe(b.pos, 'juksa', S.target === 'kveite' ? 'kveite' : most); }
  // § 33a and § 33: at most 80 nets in the cod fishery and 5 000 hooks a day inside the fjord lines (fjordLimits: no hook limit in the six Finnmark fjords in winter)
  const inF = s => { try { return insideFjord(setMid(s)); } catch (e){ return false; } }, sums = kvSums(sets, inF);
  if (sums.nets > KV.nets && (most === 'torsk' || !most)) add('f33a', 'Høyst 80 garn i fisket etter torsk innenfor fjordlinjene; dere har ' + sums.nets + ' i sjøen.', 'At most 80 nets in the cod fishery inside the fjord lines; you have ' + sums.nets + ' in the sea.', 'Høstingsforskriften § 33a', RU_HF);
  const usedHooks = fjordUse(sets,H).hooks;
  if (usedHooks > KV.hooks) add('f33', 'Høyst 5 000 kroker per døgn på bunnline innenfor fjordlinjene. Kontrollen teller ' + fmt(usedHooks, 0) + '.', 'At most 5,000 bottom-line hooks per day inside the fjord lines. The inspection counts ' + fmt(usedHooks, 0) + '.', 'Høstingsforskriften § 33', RU_HF);
  // the catch aboard: cod, haddock and saithe without access are bycatch, at most 10 % of what is aboard (ui/08-actions.js takes the rest at the landing)
  const kgOf = sp => (S.hold || []).filter(x => x.sp === sp).reduce((a, x) => a + x.kg, 0), tot = (S.hold || []).reduce((a, x) => a + x.kg, 0), c3 = kgOf('torsk') + kgOf('hyse') + kgOf('sei');
  if (access() === 'none' && tot > 0 && c3 > BYCATCH.share * tot + 0.5) add('byc', 'Båten har ikke adgang til å fiske torsk, hyse og sei; de kan bare være bifangst, høyst 10 % av fangsten. Om bord er ' + fmt(c3, 0) + ' av ' + fmt(tot, 0) + ' kg. Det som er over, blir inndratt ved levering.', 'The boat has no access to fish cod, haddock and saithe; they can only be bycatch, at most 10% of the catch. Aboard are ' + fmt(c3, 0) + ' of ' + fmt(tot, 0) + ' kg. What is over is confiscated at the landing.', 'Deltakerforskriften, J-209-2026 § 32', RU_J187);
  // Ø10b: where cod may only be a bycatch (the Skagerrak outside the baseline, FOR-2025-12-19-2805 § 5: 5 % «i de enkelte fangster og ved
  // landing»): the share in the last catch (the spell on the place, S.fsess) and in what is aboard from there (b.byc). The ban itself
  // (skag) is not read off the hold: nobody fishes for cod in the game, the cod comes with the catch, and the share says how much
  { const fs = S.fsess, k = b.status === 'fishing' && fs && fs.zk >= 20 ? bycHere('juksa') : null, c = (b.byc || {}).skag, sh = RU_BYC.skag.share;
    const last = k === 'skag' && fs.zc > sh * fs.zk, ab = c && c.kg >= 20 && bycOver('skag', c) > 0.5;
    if (last || ab) add('skagby', 'Torsk kan bare være bifangst i Skagerrak utenfor grunnlinjen, høyst 5 % i hver fangst og ved landing. ' + (last ? 'Siste fangst har ' + fmt(fs.zc / fs.zk * 100, 0) + ' % torsk: flytt til et felt med mindre torsk. ' : '') + (ab ? 'Av ' + fmt(c.kg, 0) + ' kg tatt der om bord er ' + fmt(c.cod, 0) + ' kg torsk; det som er over 5 %, blir inndratt ved levering.' : ''),
      'Cod may only be a bycatch in the Skagerrak outside the baseline, at most 5% in each catch and at the landing. ' + (last ? 'The last catch has ' + fmt(fs.zc / fs.zk * 100, 0) + '% cod: move to a field with less cod. ' : '') + (ab ? 'Of ' + fmt(c.kg, 0) + ' kg taken there aboard, ' + fmt(c.cod, 0) + ' kg is cod; what is over 5% is confiscated at the landing.' : ''), RU_BYC.skag.ref, RU_BYC.skag.url); }
  // Ø10c: the cod aboard over a cap south of 62° N (FOR-2025-12-19-2805 § 4: 3 tonnes in the North Sea's open group, 3 tonnes with jig
  // under the exception in the Skagerrak; 03d-quota.js sorConf), asked as the quota north of 62° N is: what is over the cap and the
  // bycatch after it is confiscated at the landing. That cod is not asked about against the quota north of 62° N
  let sorCod = 0;
  if (kgOf('torsk') > 0){ let C = null; try { C = sorConf(b.byc, kgOf('torsk') - bycConf().kg, quotaState(), sorAcc()); } catch (e){}
    if (C){ sorCod = C.cod;
      if ((C.by.nsjo || 0) > 0.5) add('nsjo3', sorWhy(sorAcc())[0] + ', og da kan torsk bare være bifangst, høyst 15 % i hver fangst og ved landing. ' + fmtC(C.by.nsjo, 0) + ' kg av torsken om bord er over og blir inndratt ved levering.', sorWhy(sorAcc())[1] + ', and then cod may only be a bycatch, at most 15% in each catch and at the landing. ' + fmtC(C.by.nsjo, 0) + ' kg of the cod aboard is over and is confiscated at the landing.', SORQ.nsjo.ref, SORQ.nsjo.url);
      if ((C.by.skag4 || 0) > 0.5) add('skag3', 'Taket på 3 tonn torsk med juksa i Skagerrak utenfor grunnlinjen er nådd, og da kan torsk bare være bifangst, høyst 5 %. ' + fmtC(C.by.skag4, 0) + ' kg av torsken om bord er over og blir inndratt ved levering.', 'The cap of 3 tonnes of cod with jig in the Skagerrak outside the baseline is reached, and then cod may only be a bycatch, at most 5%. ' + fmtC(C.by.skag4, 0) + ' kg of the cod aboard is over and is confiscated at the landing.', SORQ.skag4.ref, SORQ.skag4.url); } }
  // the cod beyond what is left of the quota (the game warns of it once a day, 05-vessels.js; the landing confiscates it)
  if (access() !== 'none' && kgOf('torsk') - sorCod > 0.5){ let over = 0; try { const q = quotaState(); over = q.torsk + kgOf('torsk') - sorCod - codLimitNow(H); if (ffPct(H)) over = 0; } catch (e){}
    if (over > 0.5) add('kvote', 'Torsken om bord fyller mer enn det som er igjen av ' + (hav ? 'fartøykvoten' : 'kvoten') + ', ' + fmtC(over, 0) + ' kg over. ' + (hav ? 'Det er ikke adgang til bifangst av torsk eller hyse ut over fartøykvotene; det' : 'Det') + ' overskytende blir inndratt ved levering.', 'The cod aboard fills more than what is left of the ' + (hav ? 'vessel ' : '') + 'quota, ' + fmtC(over, 0) + ' kg over. ' + (hav ? 'There is no bycatch of cod or haddock beyond the vessel quotas; the' : 'The') + ' excess is confiscated at the landing.', hav ? 'J-209-2026 § 14' : 'J-209-2026, fartøykvoten', RU_J187); }
  // § 18: nets and line on the Greenland halibut grounds are tended every other day, for halibut and monkfish every fourth (10-gear.js reminds of it)
  for (const s of sets){ if (s.kind === 'teine') continue; const a = (S.t - s.tSet) / 60;
    if ((a >= 48 && s.depth > 300) || a >= 96){ add('f18', (s.kind === 'garn' ? 'Garna' : 'Lina') + ' ved ' + kvAt(setMid(s)) + ' har stått i ' + fmtC(a / 24, 0) + ' døgn uten røkting; faststående redskap skal røktes jevnlig, på blåkveitefeltene minst annenhver dag.', 'The ' + (s.kind === 'garn' ? 'nets' : 'line') + ' at ' + kvAt(setMid(s)) + ' have stood for ' + fmtC(a / 24, 0) + ' days untended; fixed gear is tended regularly, on the Greenland halibut grounds at least every other day.', 'Høstingsforskriften § 18', RU_HF); break; } }
  // aboard an ocean vessel: the position along the strings, the marking, the vessel quota for haddock, the bycatch and the sample (H2e)
  const HV = hav ? kvHavCheck(b, sets, H, len, add, most) : null;
  return {items:out, gear:[...new Set(sets.map(s => s.kind))].concat(b.status === 'fishing' && !hav ? ['juksa'] : []), nets:sums.nets, hooks:sums.hooks, tot, sets:sets.length, hav:HV,
    auto:sets.filter(s => s.kind === 'line' && isAuto(s.lk)).reduce((a, s) => a + (s.hooks || 0), 0)};
}
// the word in a few words: what was looked at
function kvWhat(r){
  const g = [], ge = [], fmt = fmtC, V = r.hav;
  if (V) return kvWhatHav(r);
  if (r.nets) { g.push(r.nets + ' garn'); ge.push(r.nets + ' nets'); }
  if (r.hooks) { g.push(fmt(r.hooks, 0) + ' kroker på line'); ge.push(fmt(r.hooks, 0) + ' hooks on line'); }
  if (r.gear.includes('teine')) { g.push('teinene'); ge.push('the pots'); }
  if (r.gear.includes('juksa')) { g.push('juksa'); ge.push('the jig'); }
  const no = (g.length ? 'redskapen i sjøen (' + g.join(', ') + '), ' : '') + 'fangsten om bord (' + fmt(r.tot, 0) + ' kg) og reglene for stedet';
  const en = (ge.length ? 'the gear in the sea (' + ge.join(', ') + '), ' : '') + 'the catch aboard (' + fmt(r.tot, 0) + ' kg) and the rules of the place';
  return [no, en];
}
// what the inspectors looked at aboard an ocean vessel, in a few words
function kvWhatHav(r){
  const V = r.hav, f = fmtC, no = [], en = [];
  if (V.sno) return kvWhatSno(r);
  if (r.sets){ no.push('posisjonen til ' + (r.sets === 1 ? 'lenka' : 'de ' + r.sets + ' lenkene') + ' i sjøen (' + f(r.auto || r.hooks, 0) + ' krok) mot § 26 og § 32 på ' + V.pts + ' punkter langs lina');
    en.push('the position of the ' + (r.sets === 1 ? 'string' : r.sets + ' strings') + ' in the sea (' + f(r.auto || r.hooks, 0) + ' hooks) against § 26 and § 32 at ' + V.pts + ' points along the line');
    no.push('merkingen (' + V.ends + ' bøyestenger med radarreflektor, flagg og gule lys, ' + V.mid + ' vak mellom dem' + (V.reg ? ', merket ' + V.reg : '') + ')');
    en.push('the marking (' + V.ends + ' pole buoys with radar reflector, flags and yellow lights, ' + V.mid + ' buoys between them' + (V.reg ? ', marked ' + V.reg : '') + ')'); }
  no.push('fangsten om bord (' + f(r.tot, 0) + ' kg) mot fartøykvoten og bifangsten av sei, lange og brosme'); en.push('the catch aboard (' + f(r.tot, 0) + ' kg) against the vessel quota and the bycatch of saithe, ling and tusk');
  const m = V.sample;
  if (m && !m.few){ no.push('en stikkprøve av siste fangst (' + m.n + ' fisk målt, ' + f(m.pct * 100, 0) + ' % under minstemålet)'); en.push('a sample of the last catch (' + m.n + ' fish measured, ' + f(m.pct * 100, 0) + ' % under the minimum size)'); }
  no.push('reglene for stedet'); en.push('the rules of the place');
  return [kvJoin(no, 'og'), kvJoin(en, 'and')];
}
// (H3e) what the inspectors looked at aboard the snow crab vessel
function kvWhatSno(r){
  const V = r.hav, Z = V.sno, f = fmtC, t = kg => f(kg / 1000, kg > 0 && kg < 1e5 ? 1 : 0), no = [], en = [];
  if (Z.lenker){ no.push('posisjonen til ' + (Z.lenker === 1 ? 'lenka' : 'de ' + Z.lenker + ' lenkene') + ' (' + f(Z.pots, 0) + ' teiner) mot sokkelen, 12 nm, § 58 og de sårbare områdene på ' + V.pts + ' punkter langs lenkene');
    en.push('the position of the ' + (Z.lenker === 1 ? 'string' : Z.lenker + ' strings') + ' (' + f(Z.pots, 0) + ' pots) against the shelf, 12 nm, § 58 and the vulnerable areas at ' + V.pts + ' points along the strings');
    no.push('taket på ' + f(Z.max, 0) + ' teiner'); en.push('the cap of ' + f(Z.max, 0) + ' pots');
    no.push('merkingen (' + (V.reg ? 'registreringsmerket ' + V.reg + ' på teinene' : 'registreringsmerket på teinene') + ', rømmingshull med bomullstråd, blåse og bøyestang i hver ende)');
    en.push('the marking (' + (V.reg ? 'the registration mark ' + V.reg + ' on the pots' : 'the registration mark on the pots') + ', escape holes closed with cotton thread, a buoy and a pole at each end)');
    no.push('røktingen og posisjonsmeldingene (eldste lenke ' + f(Z.oldD, 0) + ' døgn)'); en.push('the tending and the position reports (oldest string ' + f(Z.oldD, 0) + ' days)'); }
  const Q = Z.q;
  if (Q){ no.push('fangsten om bord (' + t(Q.aboard) + ' t rund vekt) mot fartøykvoten (' + t(Q.used) + ' av ' + t(Q.base) + ' t landet' + (Q.max > Q.base ? ', ' + t(Q.max) + ' t med kvotefleksen' : '') + ') og tilleggskvoten for levende krabbe (' + t(Q.usedT) + ' av ' + t(Q.extra) + ' t)');
    en.push('the catch aboard (' + t(Q.aboard) + ' t round weight) against the vessel quota (' + t(Q.used) + ' of ' + t(Q.base) + ' t landed' + (Q.max > Q.base ? ', ' + t(Q.max) + ' t with the flexibility' : '') + ') and the extra quota for live crab (' + t(Q.usedT) + ' of ' + t(Q.extra) + ' t)'); }
  else { no.push('fangsten om bord (' + f(r.tot, 0) + ' kg)'); en.push('the catch aboard (' + f(r.tot, 0) + ' kg)'); }
  const m = Z.sample;
  if (m){ const ok47 = !m.uk ? 'ingen levende under 9,5 cm beholdt' : f(m.uk, 0) + ' levende under 9,5 cm beholdt', ok47e = !m.uk ? 'no live crab under 9.5 cm kept' : f(m.uk, 0) + ' live crabs under 9.5 cm kept';
    no.push('en stikkprøve av ' + (m.now ? 'trekket som pågår' : 'siste trekk') + ' (' + f(m.kept, 0) + ' krabber beholdt, ' + ok47 + ', ' + f(m.rel, 0) + ' satt ut levende, ' + f(m.dead, 0) + ' døde beholdt, ' + f(m.pct * 100, 0) + ' % bløte)');
    en.push('a sample of ' + (m.now ? 'the haul under way' : 'the last haul') + ' (' + f(m.kept, 0) + ' crabs kept, ' + ok47e + ', ' + f(m.rel, 0) + ' put back alive, ' + f(m.dead, 0) + ' dead kept, ' + f(m.pct * 100, 0) + '% soft)'); }
  no.push('reglene for stedet'); en.push('the rules of the place');
  return [kvJoin(no, 'og'), kvJoin(en, 'and')];
}
// (the boat as she saw it last, v.at: a boat that has left is checked for where it lay and what it did there, not for the way out)
function kvFinish(){
  const K = kvState(), v = K.visit || {}, left = !!v.left, b = left && v.at ? Object.assign({}, S.boat, {status:v.at.st, pos:{x:v.at.x, y:v.at.y}}) : S.boat;
  // (v.kg: the catch aboard when she came; landed meanwhile, she has seen it all the same)
  const r = kvCheck(b); r.tot = Math.max(r.tot, v.kg || 0);
  const ok = !r.items.length, np = nearestPort(b.pos), at = np ? np.name : '', wh = kvWhat(r), sea = !!v.hav;
  // far out the nearest harbour says nothing: an inspection at sea names the field
  const where = sea ? ['Havkontroll på ' + kvAt(b.pos), 'Inspection at sea at ' + kvAt(b.pos)] : ['Kontroll ' + (b.status === 'port' ? 'ved kai i ' : 'ved ') + at, 'Inspection ' + (b.status === 'port' ? 'at the quay in ' : 'off ') + at];
  if (left){ where[0] += ', avsluttet da dere dro'; where[1] += ', ended when you left'; }
  const saw = left ? ['Vi rakk å se på ', 'We got to look at '] : ['Vi så på ', 'We looked at '];
  K.n++; if (ok) K.nOk++; K.last = S.t; K.ok = ok;
  K.log.unshift({t:S.t, ok, k:r.items.map(i => i.k), ref:r.items.map(i => i.ref), x:+b.pos.x.toFixed(3), y:+b.pos.y.toFixed(3), port:np ? np.id : null}); while (K.log.length > KV.keep) K.log.pop();
  if (ok){
    msg('Kystvakta', where[0] + ': alt i orden. ' + saw[0] + wh[0] + '. God tur videre.', where[1] + ': all in order. ' + saw[1] + wh[1] + '. Fair winds.');
    if (typeof achAdd === 'function') achAdd('kv');
  } else {
    const no = r.items.map(i => i.no + ' (' + i.ref + ')').join(' '), en = r.items.map(i => i.en + ' (' + i.ref + ')').join(' ');
    msg('Kystvakta', where[0] + '. ' + saw[0] + wh[0] + ', og har ' + (r.items.length === 1 ? 'én merknad' : r.items.length + ' merknader') + ': ' + no + ' Reglene står i Regler-appen under «Kan jeg fiske her?».',
      where[1] + '. ' + saw[1] + wh[1] + ', and have ' + (r.items.length === 1 ? 'one remark' : r.items.length + ' remarks') + ': ' + en + ' The rules are in the Rules app under «Can I fish here?».');
    if (typeof pressPut === 'function') pressPut('kv', {port:np ? np.id : null, k:r.items.slice(0, 4).map(i => i.k).join('-')});
  }
  if (typeof cloudEv === 'function') cloudEv('kv_check', {ok, k:r.items.map(i => i.k), st:b.status, left:left ? S.t - v.t0 : undefined, n:K.n, gear:r.gear, kg:Math.round(r.tot), hav:sea || undefined, mix:r.hav && r.hav.sample && !r.hav.sample.few ? Math.round(r.hav.sample.pct * 100) : undefined, sno:r.hav && r.hav.sno ? r.hav.sno.pots : undefined, soft:r.hav && r.hav.sno && r.hav.sno.sample ? Math.round(r.hav.sno.sample.pct * 100) : undefined});
  if (typeof toast === 'function') toast(ok ? gL('Kystvakta: alt i orden.', 'Coast guard: all in order.') : gL('Kystvakta har merknader. Se meldingen.', 'The coast guard has remarks. See the message.'));
}
