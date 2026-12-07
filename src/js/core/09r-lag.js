// ---------- Fiskarlag 2, FL3: the agreements between a lag and the fish plants (steg 200; docs/planer/fiskarlag-2.md; Jonas 07.12.2026:
// the agreements lie «hos de forskjellige fiskemottakene», and a good lag is to pay when «alle drar i samme retning») ----------
// The numbers and the rules, pure: the server has the same table (supabase/migrations/20261207230000_lag2_avtale.sql lag2_avt_kg,
// lag2_avt_pct, lag2_avtale_f; tests/unit/lag.test.mjs reads that file and holds the two together), counts what is landed and says
// what each member gets. The app is ui/10x-lag.js.
//  * an agreement is one species to one plant inside a real week, in one of three sizes: 3, 10 and 30 tonnes of cod with 4, 7 and 10 %
//    bonus (Jonas' choice V6, 07.12.2026), the other species by their price (f: saithe twice the kilos, halibut half). Measured in
//    production 07.12.2026: a player landed 0.7 tonnes a week at her best plant of one species in the median, 11.5 at the 90th percentile.
//  * filled, with three members or more who landed on it, it gives the whole per cent of what each landed on it herself; from 60 %
//    half of it; under that nothing, and nothing is lost.
const LAG_AVT = {kg:[3000, 10000, 30000], pct:[4, 7, 10],
  f:{torsk:1, hyse:1.5, sei:2, lyr:2, lange:2.5, brosme:2.5, uer:2, kveite:0.5, breiflabb:1, makrell:2, krabbe:0.1, taskekrabbe:2, sjokreps:0.2, hummer:0.1},
  half:0.6, min:3, max:3, season:0.7, pick:2, top:3};
const lagAvtKg = (sp, size) => LAG_AVT.f[sp] && LAG_AVT.kg[size - 1] ? Math.round(LAG_AVT.kg[size - 1] * LAG_AVT.f[sp]) : null;
const lagAvtPct = size => LAG_AVT.pct[size - 1] || null;
// the share of the per cent a finished agreement gives: got kilos of kg, landed by n members
const lagAvtF = (got, n, kg) => !(n >= LAG_AVT.min) || !(kg > 0) ? 0 : got >= kg ? 1 : got >= LAG_AVT.half * kg ? 0.5 : 0;
// a member's bonus: the per cent of the value she landed on the agreement herself, by the share f
const lagAvtTillegg = (meKr, pct, f) => Math.round(Math.max(0, +meKr || 0) * (+pct || 0) / 100 * (+f || 0));
const lagHash = s => { let h = 7; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
// the game's month when the real week began (gh: the game's hour then, from the server's clock)
const lagMonth = gh => gDate(gh).getUTCMonth();
// what a plant offers the lags in week w: up to two species, each in the three sizes. The species are drawn from the three the plant
// takes in most of (its own landings, mk.sp; cod, haddock and saithe where the game has no such list: an agreement for a species
// hardly anyone lands there cannot be filled), that are in season in the month
// (av at 0.7 or more) and have a size in the table, by the week and the plant: everyone sees the same, and a plant changes from week
// to week. A place that is not a fish plant offers nothing
function lagTilbud(port, w, month){
  if (!port || !port.mottak) return [];
  const m = ((month | 0) % 12 + 12) % 12;
  const fit = s => !!(SPECIES[s] && !SPECIES[s].npc && LAG_AVT.f[s] && (!SPECIES[s].av || SPECIES[s].av[m] >= LAG_AVT.season));
  const own = port.mk && port.mk.sp ? Object.entries(port.mk.sp).sort((a, b) => ((b[1] && b[1][0]) || 0) - ((a[1] && a[1][0]) || 0)).map(e => e[0]).filter(fit).slice(0, LAG_AVT.top) : [];
  const pool = own.length ? own : ['torsk', 'hyse', 'sei'].filter(fit);
  return pool.map(sp => [lagHash(w + ':' + port.id + ':' + sp), sp]).sort((a, b) => a[0] - b[0] || (a[1] < b[1] ? -1 : 1)).slice(0, LAG_AVT.pick)
    .map(([, sp]) => ({sp, sizes:[1, 2, 3].map(size => ({size, kg:lagAvtKg(sp, size), pct:lagAvtPct(size)}))}));
}
