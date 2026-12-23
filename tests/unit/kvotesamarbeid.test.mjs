// Fiskarlag 2 FL4b part B (steg 202; docs/planer/fiskarlag-2-kvotesamarbeid.md): quota cooperation between two members of a lag, the
// core (core/03d-quota.js COOP, coopWhy, lentOn, licQ; kmWhy and mbWhy; depart; quotaNewYear). Who can enter one, with the ground for
// the open group and for 11 m and over (§ 31, J-209-2026); the kilos lent come on the quota of the one who fishes and off the
// owner's; the passive boat lies in port and her right can be neither sold nor moved; when it is over the kilos fished stay on the
// one and off the other, and neither enters a new one that year; the new year clears both. The server's table of the quota lengths
// (20261208010000_lag2_coop.sql) is held against the game's.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
export default function (t){
  const K = t.K, {newState, ensureFleet, newVesselObj, vget, HJ, REG26, COOP, COOP_WHY, coopWhy, coopOK, coopLend, lentOn, licQ, licExtra, yearQuota, yearH, kmWhy, mbWhy, quotaNewYear, depart, PORTS, portServices} = K;
  const S = newState(); S.qseed = K.get('WORLD_SEED'); K.set('S', S); ensureFleet(); S.me = S.cur; S.boat.status = 'port';
  const H = S.t / 60, y = yearH(H), Y = yearQuota(y), u = Y.unit.u11 * 1000;
  const L = (id, extra) => { const l = Object.assign({id, hl:HJ[id].hl, since:y - 3, landY:y}, extra || {}); licExtra(l); return l; };

  // ---- who can: only a quota length under 11 m, owned since the year before, not in the special scheme, one a year
  t.eq(coopWhy(null, y), 'open', 'åpen gruppe (ingen hjemmel): nektes');
  t.eq(coopWhy({id:'tral', hav:true}, y), 'open', 'en havtillatelse: nektes');
  for (const id of Object.keys(HJ).filter(k => HJ[k].grp !== 'u11')) t.eq(coopWhy(L(id), y), 'len', 'hjemmelslengde ' + HJ[id].hl + ': nektes (11 m og over)');
  for (const id of ['u7', 'h7', 'h8', 'h9', 'h10']) t.eq(coopWhy(L(id), y), null, 'hjemmelslengde ' + HJ[id].hl + ' kan');
  t.eq(coopWhy(L('h9', {two:'h8'}), y), 'two', 'den særlige ordningen: nektes');
  t.eq(coopWhy(L('h9', {since:y}), y), 'since', 'kjøpt i år: nektes');
  t.eq(coopWhy(L('h9', {coop:{y, id:'h8'}}), y), 'have', 'har et samarbeid i år (som den som fisker): nektes');
  t.eq(coopWhy(L('h9', {lent:{y, q:5000}}), y), 'have', 'har lånt ut kvoten i år: nektes');
  t.eq(coopWhy(L('h9', {lent:{y, q:5000, used:100, end:true}}), y), 'have', 'også etter at samarbeidet er avsluttet: ett per kvoteår');
  t.eq(coopWhy(L('h9', {lent:{y:y - 1, q:5000}, coop:{y:y - 1, id:'h8'}}), y), null, 'fjorårets samarbeid teller ikke');
  t.ok(coopOK(L('h9'), y) && !coopOK(L('h14'), y) && !coopOK(L('h9', {lent:{y, q:1}}), y), 'coopOK følger coopWhy (også for NPC-samarbeidet)');
  for (const k of ['open', 'len', 'two', 'since', 'have']) t.ok(COOP_WHY[k] && COOP_WHY[k].length === 2 && COOP_WHY[k][0].length > 20, 'grunnen «' + k + '» har tekst på norsk og engelsk');
  t.ok(/§ 31/.test(COOP.law) && /J-209-2026/.test(COOP.law), 'kilden er J-209-2026 § 31');

  // ---- the kilos: the one who fishes gets the kilos lent on top of her own; the owner is without them while it lasts
  const own = licQ(L('h9'), H).torsk;
  t.eq([y, own], [2027, 16916], 'egen kvote for 9–9,9 m i 2027 er 16,916 t (J-254-2026 § 16)');
  t.near(licQ(L('h9', {coop:{y, id:'h8', srv:7, kg:3000}}), H).torsk, own + 3000, 1, 'den som fisker: egen kvote + de 3 000 kg som er lånt');
  t.near(licQ(L('h9', {coop:{y, id:'h8', srv:7, kg:1200, used:1200, end:true}}), H).torsk, own + 1200, 1, 'etter slutten: egen kvote + det som ble fisket på den');
  t.eq(licQ(L('h9', {coop:{y:y - 1, id:'h8', srv:7, kg:3000}}), H).torsk, own, 'et samarbeid fra i fjor gir ingenting');
  t.near(licQ(L('h9', {coop:{y, id:'h8'}}), H).torsk, 16916 + 13826, 2, 'NPC-samarbeidet er som før: partnerens hele fartøykvote (8–8,9 m, 13,826 t) i tillegg');
  t.near(licQ(L('h9', {lent:{y, srv:7, q:5000, used:800}}), H).torsk, own - 5000, 1, 'eieren mens det varer: uten de 5 000 kg som er lånt ut');
  t.near(licQ(L('h9', {lent:{y, srv:7, q:5000, used:800, end:true}}), H).torsk, own - 800, 1, 'eieren etter slutten: bare de 800 kg som ble fisket, er borte');
  t.eq(licQ(L('h9', {lent:{y, srv:7, q:9e6}}), H).torsk, 0, 'aldri under null');
  t.eq(coopLend(L('h9'), H, 4000), own - 4000, 'det eieren kan låne ut: kvoten minus det hun har landet');
  t.eq(coopLend(L('h9', {lent:{y, q:5000}}), H, own + 5), 0, 'og aldri under null');
  // (the sale's rule, ui/08-actions.js sell: cod beyond the fisher's own quota is on the owner's, and half its value is the owner's)
  { const onP = (landed, kg) => Math.max(0, landed + kg - own) - Math.max(0, landed - own);
    t.eq(onP(own - 2000, 1500), 0, '1,5 tonn innenfor egen kvote: ingenting på eierens'); t.eq(onP(own - 500, 1000), 500, 'et tonn over grensen: 500 kg på eierens');
    t.eq(Math.round(COOP.share * onP(own - 500, 1000) * 40000 / 1000), 10000, 'og halve verdien av dem (10 000 kr av 40 000 kr for tonnet)'); }

  // ---- the passive boat: lies in port, and the right can be neither sold nor moved
  t.ok(lentOn({lent:{y, q:1}}, y) && !lentOn({lent:{y, q:1, end:true}}, y) && !lentOn({lent:{y:y - 1, q:1}}, y) && !lentOn({}, y) && !lentOn(null, y), 'lentOn: bare mens samarbeidet varer i år');
  const port = PORTS.find(p => portServices(p).verft).id, v = newVesselObj('sjark', port, L('h9', {lent:{y, srv:7, q:5000, used:0}}));
  vget(v, 'boat').status = 'port'; S.fleet.push(v);
  t.eq(kmWhy({v, kind:'right'}, H), 'coop', 'en hjemmel som er lånt ut, kan ikke legges ut i kvotemarkedet');
  t.eq(mbWhy(v), 'coop', 'og båten kan ikke legges ut for salg');
  vget(v, 'lic').lent.end = true;
  t.eq(kmWhy({v, kind:'right'}, H), 'coop', 'etter slutten kan hjemmelen fortsatt ikke selges i år (som NPC-samarbeidet)');
  t.eq(mbWhy(v), 'coop', 'og båten kan ikke selges med hjemmelen: kiloene som ble fisket, følger hjemmelen året ut');
  vget(v, 'lic').lent.y = y - 1; t.ok(mbWhy(v) !== 'coop', 'året etter er båten fri');
  // depart: the boat you are aboard
  { const keep = S.lic, plan = S.plan; S.lic = L('h9', {lent:{y, srv:7, q:5000, used:0}}); S.plan = {x:1}; const n = (S.log || []).length;
    t.eq(depart(), false, 'den passive båten går ikke ut'); t.eq(S.plan, null, 'og planen hennes slås av');
    t.ok((S.log || []).length > n && /J-209-2026 § 31/.test(JSON.stringify((S.log || []).slice(n))), 'loggen sier hvorfor, med kilden');
    S.lic = keep; S.plan = plan; }

  // ---- the landing says the kilos on the partner's quota to the server (kgq, closed group only), never more than the cod landed
  { const WSH = K.get('WSH'), wq = K.wq, rec0 = WSH.rec; WSH.rec = true; const n0 = wq().l.length;
    K.wshLand('x', H, 'lukket', {torsk:1000, sei:300}, 0, {torsk:40000, sei:3000}, 500); K.wshLand('x', H, 'lukket', {torsk:1000}, 0, {torsk:40000}, 0); K.wshLand('x', H, 'lukket', {torsk:200}, 0, {torsk:8000}, 900);
    const it = wq().l.slice(n0).map(e => (e.items || e.i || []).map(x => [x.sp, x.kgq])); WSH.rec = rec0; wq().l.length = n0;
    t.eq(JSON.stringify(it), JSON.stringify([[['torsk', 500], ['sei', 0]], [['torsk', 0]], [['torsk', 200]]]), 'landingen sier kiloene på partnerens kvote (bare torsk, aldri mer enn landet)'); }

  // ---- the new year clears both sides
  { const a = newVesselObj('sjark', port, L('h8', {lent:{y:y - 1, srv:3, q:4000, used:4000}})), b = newVesselObj('sjark', port, L('h10', {coop:{y:y - 1, id:'h8', name:'Oda', crew:991, srv:3, kg:4000}}));
    b.crew = [{id:991, name:'Oda', coop:true}, {id:5, name:'Per'}]; S.fleet.push(a, b); S.qyY = y - 1; quotaNewYear(y);
    t.eq(vget(a, 'lic').lent, null, 'nytt år: eierens utlån er borte'); t.eq(vget(b, 'lic').coop, null, 'og samarbeidet hos den som fisket');
    t.eq(JSON.stringify(b.crew.map(c => c.id)), '[5]', 'eieren har gått i land hos den som fisket');
    t.eq(coopWhy(vget(a, 'lic'), y), null, 'og hjemmelen kan inngå i et nytt samarbeid'); }

  // ---- the server's table against the game's (twice the 2026 quota of each quota length under 11 m; null for the rest)
  const sql = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'supabase', 'migrations', '20261208010000_lag2_coop.sql'), 'utf8');
  const cap = sql.match(/select round\(2 \* ([\d.]+) \* case p_hj ((?:when '[a-z0-9]+' then [\d.]+ ?)+)end\)/);
  t.ok(!!cap, 'serverens tabell finnes i migreringen');
  if (cap){ const kf = Object.fromEntries([...cap[2].matchAll(/when '([a-z0-9]+)' then ([\d.]+)/g)].map(m => [m[1], +m[2]]));
    t.eq(JSON.stringify(Object.keys(kf).sort()), JSON.stringify(Object.keys(HJ).filter(k => HJ[k].grp === 'u11').sort()), 'serveren har de samme hjemmelslengdene under 11 m som spillet');
    for (const k in kf) t.eq(kf[k], HJ[k].kf, 'kvotefaktoren for ' + k + ' er lik');
    t.near(+cap[1], REG26.unit.u11 * 1000, 0.01, 'og enheten er 2026-enheten (§ 16)'); }
  t.ok(/select 0\.5 \$\$/.test(sql) && COOP.share === 0.5, 'eierens andel er lik i spillet og på serveren');
  t.ok(/if q < 500 then/.test(sql) && COOP.min === 500, 'og det minste som kan lånes ut');
}
