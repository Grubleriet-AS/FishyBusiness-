// Fiskarlag 2 FL3, the agreements between a lag and the fish plants (core/09r-lag.js; docs/planer/fiskarlag-2.md, steg 200): the sizes
// and the bonus are the same in the game and on the server (the migration is read here), the share of the per cent a finished agreement
// gives, a member's bonus, and what a plant offers: up to two species in season with a size in the table, the same for everyone in a
// week, changing from week to week, along the whole coast, and nothing where there is no fish plant. (Kystposten's story of a large
// agreement filled is tried in tests/lag2avt.py: pressStory needs the page's own functions.)
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
export default function (t){
  const {LAG_AVT, lagAvtKg, lagAvtPct, lagAvtMin, lagAvtF, lagAvtTillegg, lagTilbud, lagMonths, lagRegSp, PORTS, SPECIES, landsdel, gDate, newState, LAG_UKE, lagPoeng, lagTrinn, lagUkeKr, VESSELS, TUR, turCapOf, LAG_LIGA, lagLigaPoeng, lagLigaSesong, lagLigaKr, lagLigaFlytt, lagLigaPremier, lagRecCap, LAG_HELP, lagHelpPts, lagHelpBot, lagHelpHave, lagHelpMove, lagHelpGot, lagHelpPut, lagHelpState, GPRICE, BAITS, baitOf, BOAT, LAG_REP, lagRepLvl, lagRepNext, lagRepAdd, lagAvtPctAt, lagSizes, lagFast, LAG_FAD, lagFadCh, lagFadHave, lagFadMove, lagFadTicks, lagFadState, ACH, ACH_CH, ACH_OPEN, lagKvRows, lagKvFull, lagKvState, rmMeters} = t.K;
  t.K.set('S', newState());
  // the server's table (supabase/migrations/20261207230000_lag2_avtale.sql) against the game's
  const sql = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'supabase', 'migrations', '20261207230000_lag2_avtale.sql'), 'utf8');
  // (the sizes and the per cent stand in the newest file that carries them: FL6, 20261208060000_lag2_rep.sql, with the fourth size)
  const qsql = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'supabase', 'migrations', '20261208060000_lag2_rep.sql'), 'utf8');
  const kgs = [...qsql.match(/\(values \(1, (\d+)\), \(2, (\d+)\), \(3, (\d+)\), \(4, (\d+)\)\) b\(size, kg\)/).slice(1)].map(Number);
  const fs2 = Object.fromEntries([...qsql.match(/\(values (\('[a-z]+', [\d.]+\)(?:, )?)+\) f\(sp, f\)/)[0].matchAll(/\('([a-z]+)', ([\d.]+)\)/g)].map(m => [m[1], +m[2]]));
  const fs = Object.fromEntries([...sql.match(/\(values (\('[a-z]+', [\d.]+\)(?:, )?)+\) f\(sp, f\)/)[0].matchAll(/\('([a-z]+)', ([\d.]+)\)/g)].map(m => [m[1], +m[2]]));
  const pcts = [...qsql.match(/case p_size when 1 then ([\d.]+) when 2 then ([\d.]+) when 3 then ([\d.]+) when 4 then ([\d.]+) end/).slice(1)].map(Number);
  t.eq(JSON.stringify(Object.entries(fs2).sort()), JSON.stringify(Object.entries(fs).sort()), 'artene og faktorene er de samme i den nye fila som i den første');
  t.eq(JSON.stringify(kgs), JSON.stringify(LAG_AVT.kg), 'størrelsene er like i spillet og på serveren');
  t.eq(JSON.stringify(Object.entries(fs).sort()), JSON.stringify(Object.entries(LAG_AVT.f).sort()), 'artene og faktorene er like i spillet og på serveren');
  t.eq(JSON.stringify(pcts), JSON.stringify(LAG_AVT.pct), 'prosentene er like i spillet og på serveren');
  t.ok(/when done_kg >= kg then 1 when done_kg >= 0\.6 \* kg then 0\.5 else 0/.test(sql) && /coalesce\(done_n, 0\) < 3 then 0/.test(sql) && LAG_AVT.half === 0.6 && LAG_AVT.min === 3, 'regelen for fylt, 60 % og tre medlemmer er lik i spillet og på serveren');
  t.ok(/select least\(500, round\(p_kg \* 0\.05\)\)::int/.test(sql) && LAG_AVT.share === 0.05 && LAG_AVT.shareMax === 500, 'medlemmets andel (5 %, høyst 500 kg) er lik i spillet og på serveren');
  t.eq(JSON.stringify([lagAvtMin(3000), lagAvtMin(6000), lagAvtMin(10000), lagAvtMin(75000)]), '[150,300,500,500]', 'andelen er 5 % av avtalen, høyst 500 kg');
  // the sizes
  t.eq(lagAvtKg('torsk', 1), 3000, 'liten torskeavtale er 3 tonn'); t.eq(lagAvtKg('torsk', 3), 30000, 'stor torskeavtale er 30 tonn');
  t.eq(lagAvtKg('sei', 2), 20000, 'middels seiavtale er 20 tonn (dobbelt så mange kilo som torsk)'); t.eq(lagAvtKg('kveite', 2), 5000, 'middels kveiteavtale er 5 tonn');
  t.eq(lagAvtKg('sild', 2), null, 'en art uten størrelse i tabellen har ingen avtale'); t.eq(lagAvtKg('torsk', 5), null, 'en størrelse som ikke finnes, har ingen avtale'); t.eq(lagAvtKg('blakveite', 1), null, 'blåkveite har ingen avtale');
  t.eq(JSON.stringify([lagAvtPct(1), lagAvtPct(2), lagAvtPct(3), lagAvtPct(4), lagAvtPct(5)]), '[4,7,10,12,null]', 'tillegget er 4, 7 og 10 %, og 12 % for «Hovedleverandør»');
  // FL6, the lag's standing with a plant (supabase/migrations/20261208060000_lag2_rep.sql against LAG_REP)
  const ra = qsql.match(/select array\[(\d+), (\d+), (\d+), (\d+)\]/), rd = qsql.match(/select least\((\d+), greatest\(coalesce\(p_lvl, 1\), 1\) - 1\)::numeric/), rh = [...qsql.matchAll(/if p_size = 4 and (?:lv|lag2_rep_lvl\(lag2_rep_n\(l, p_port\)\)) < (\d+) then return 'lvl'/g)].map(m => +m[1]);
  t.eq(ra ? ra.slice(1).map(Number).join() : '', LAG_REP.at.join(), 'nivåene (3, 8, 15 og 25 fylte avtaler) er like i spillet og på serveren');
  t.ok(rd && +rd[1] === LAG_REP.max && LAG_REP.add === 1, 'taket på +4 prosentpoeng er likt i spillet og på serveren');
  t.ok(rh.length === 2 && rh.every(v => v === LAG_REP.hoved) && /'rep_max', 4, 'rep_hoved', 3/.test(qsql), '«Hovedleverandør» krever nivå 3, likt i spillet, på serveren og i svaret til appen');
  t.ok(/having count\(distinct a\.w\) >= (\d+)/.test(qsql) && +qsql.match(/having count\(distinct a\.w\) >= (\d+)/)[1] === LAG_REP.weeks, '«Fast leverandør» krever tre av fire uker, likt i spillet og på serveren');
  t.eq([0, 2, 3, 7, 8, 14, 15, 24, 25, 400].map(lagRepLvl).join(), '1,1,2,2,3,3,4,4,5,5', 'tre fylte avtaler løfter laget til nivå 2, åtte til nivå 3, femten til nivå 4 og tjuefem til nivå 5');
  t.eq([0, 2, 3, 8, 24, 25].map(lagRepNext).join(), '3,3,8,15,25,', 'neste nivå krever 3, 8, 15 og 25 fylte avtaler, og toppen har ikke noe neste');
  t.eq([1, 2, 3, 4, 5, 9, 0].map(lagRepAdd).join(), '0,1,2,3,4,4,0', 'ett prosentpoeng per nivå fra nivå 2, høyst +4');
  t.eq([lagAvtPctAt(2, 1), lagAvtPctAt(2, 2), lagAvtPctAt(3, 5), lagAvtPctAt(4, 3), lagAvtPctAt(4, 5), lagAvtPctAt(5, 5)].join(), '7,8,14,14,16,', 'tillegget på en avtale tegnet på nivå 2 er ett prosentpoeng høyere (8 % mot 7 %); største tillegg er 14 % og 16 % på «Hovedleverandør»');
  t.eq([lagSizes(1), lagSizes(2), lagSizes(3), lagSizes(5), lagSizes()].map(a => a.join('')).join(), '123,123,1234,1234,123', 'den fjerde størrelsen tilbys fra nivå 3');
  t.eq(lagAvtKg('torsk', 4), 60000, '«Hovedleverandør» er 60 tonn torsk'); t.eq(lagAvtKg('sei', 4), 120000, 'og 120 tonn sei');
  const plant = PORTS.find(p => p.mottak), o1 = lagTilbud(plant, 3, [5, 6]), o3 = lagTilbud(plant, 3, [5, 6], 3);
  t.ok(o1.length > 0 && o1.every(x => x.sizes.length === 3 && x.sizes[1].pct === 7) && o3.every((x, i) => x.sp === o1[i].sp && x.sizes.length === 4 && x.sizes[1].pct === 9 && x.sizes[3].pct === 14 && x.sizes[3].kg === lagAvtKg(x.sp, 4)),
    'et mottaks tilbud til et lag på nivå 3 har de samme artene, to prosentpoeng mer og den fjerde størrelsen');
  // the fast leverandør: most agreements filled with three weeks or more; then most kilos; then the oldest lag
  t.eq(lagFast([{lag:1, n:5, weeks:2, kg:9e5, born:1}, {lag:2, n:3, weeks:3, kg:1e4, born:5}, {lag:3, n:3, weeks:4, kg:2e4, born:9}]), 3, 'flest fylte avtaler i minst tre av fire uker; laget med fem avtaler på to uker teller ikke, og likt antall avgjøres av kiloene');
  t.eq(lagFast([{lag:7, n:3, weeks:3, kg:100, born:9}, {lag:8, n:3, weeks:3, kg:100, born:2}]), 8, 'helt likt: det eldste laget'); t.eq(lagFast([{lag:1, n:9, weeks:2, kg:1}]), null, 'ingen med tre uker: ingen fast leverandør'); t.eq(lagFast([]), null, 'ingen lag, ingen fast leverandør');
  // the size of the lag does not enter: the terms are a function of the level alone
  t.ok(lagAvtPctAt.length === 2 && lagRepLvl.length === 1, 'vilkårene følger nivået alene: et lag med 3 og et med 30 medlemmer får det samme');
  // filled, 60 %, and three members
  t.eq(lagAvtF(10000, 3, 10000), 1, 'fylt av tre gir hele prosenten'); t.eq(lagAvtF(25000, 5, 10000), 1, 'mer enn fylt gir hele prosenten, ikke mer');
  t.eq(lagAvtF(6000, 3, 10000), 0.5, '60 % fylt gir halve'); t.eq(lagAvtF(5999, 3, 10000), 0, 'under 60 % gir ingenting');
  t.eq(lagAvtF(20000, 2, 10000), 0, 'to medlemmer som fyller den alene, gir ingenting'); t.eq(lagAvtF(20000, 1, 10000), 0, 'ett medlem alene gir ingenting'); t.eq(lagAvtF(0, 3, 10000), 0, 'ingenting levert gir ingenting');
  t.eq(lagAvtTillegg(100000, 7, 1), 7000, '7 % av 100 000 kr er 7 000 kr'); t.eq(lagAvtTillegg(100000, 7, 0.5), 3500, 'halve prosenten gir 3 500 kr'); t.eq(lagAvtTillegg(-5, 7, 1), 0, 'et negativt beløp gir ingenting'); t.eq(lagAvtTillegg(100000, 10, 0), 0, 'en avtale som ikke ble fylt, gir ingenting');
  // the offers: along the whole coast, every month the week can begin in, six weeks
  const plants = PORTS.filter(p => p.mottak), bad = [], none = [], reg = {nord:0, midt:0, vest:0, sor:0};
  const top3 = (p, ms) => Object.entries(p.mk.sp).map(([k, v]) => [lagRegSp(k), v.kg || 0]).filter(e => e[1] > 0 && SPECIES[e[0]] && !SPECIES[e[0]].npc && LAG_AVT.f[e[0]] && ms.every(m => !SPECIES[e[0]].av || SPECIES[e[0]].av[m] >= 0.7)).sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)).slice(0, 3).map(e => e[0]);
  let n = 0, differs = 0, sorted = 0;
  for (const p of plants){ let last = null;
    for (let m = 0; m < 12; m++) for (let w = 0; w < 6; w++){ const ms = [m, (m + 1) % 12], o = lagTilbud(p, w, ms), again = lagTilbud(p, w, ms); n++;
      if (JSON.stringify(o) !== JSON.stringify(again)) bad.push(p.id + ' ikke lik to ganger');
      if (o.length > 2) bad.push(p.id + ' mer enn to arter');
      if (new Set(o.map(x => x.sp)).size !== o.length) bad.push(p.id + ' samme art to ganger');
      const want = p.mk && p.mk.sp ? top3(p, ms) : null;
      for (const x of o){ const S2 = SPECIES[x.sp];
        if (!S2 || S2.npc || !LAG_AVT.f[x.sp]) bad.push(p.id + ' ' + x.sp + ' uten størrelse');
        else if (S2.av && ms.some(q => S2.av[q] < 0.7)) bad.push(p.id + ' ' + x.sp + ' utenfor sesong i måned ' + ms.join('/'));
        if (want && want.length && !want.includes(x.sp)) bad.push(p.id + ' ' + x.sp + ' er ikke blant de tre mottaket tar mest av (' + want.join(',') + ')');
        if (x.sizes.length !== 3 || x.sizes.some((z, i) => z.size !== i + 1 || z.kg !== lagAvtKg(x.sp, i + 1) || z.pct !== lagAvtPct(i + 1))) bad.push(p.id + ' ' + x.sp + ' feil størrelser'); }
      if (want && want.length) sorted++;
      if (!o.length) none.push(p.id + ':' + m);
      if (m === 0){ const k = o.map(x => x.sp).join(); if (last != null && k !== last) differs++; last = k; } }
    reg[landsdel(p.p)] = (reg[landsdel(p.p)] || 0) + 1; }
  t.ok(plants.length >= 10, 'kjernen har fiskemottak å prøve (' + plants.length + ')');
  t.eq(bad.slice(0, 5).join('; '), '', 'tilbudene (' + n + ' prøvd) har høyst to arter, i sesong i begge månedene uka rører, med størrelse i tabellen, blant de tre mottaket tar mest av, og er like hver gang');
  t.ok(sorted > n / 2, 'de fleste mottakene har egen artsliste, så «de tre mottaket tar mest av» er prøvd (' + sorted + ' av ' + n + ')');
  t.ok(none.length < n / 20, 'nesten alle mottak har et tilbud hver måned (uten: ' + none.length + ' av ' + n + ')');
  t.ok(differs > 0, 'et mottaks tilbud skifter fra uke til uke (' + differs + ' skifter)');
  t.ok(Object.values(reg).every(v => v > 0), 'mottakene som er prøvd, ligger i alle fire landsdeler: ' + JSON.stringify(reg));
  t.eq(JSON.stringify(lagTilbud({id:'x', mottak:false}, 1, 0)), '[]', 'et sted uten fiskemottak har ingen tilbud'); t.eq(JSON.stringify(lagTilbud(null, 1, 0)), '[]', 'ingen plass, ingen tilbud');
  const noMk = lagTilbud({id:'utenliste', mottak:true}, 3, 5); t.ok(noMk.length >= 1 && noMk.every(x => ['torsk', 'hyse', 'sei'].includes(x.sp)), 'et mottak uten egen liste tilbyr torsk, hyse eller sei i sesong');
  // the three a plant takes most of, by kilos (mk.sp is {kg, months}); a species out of season in the week's second month is not offered
  const big = {id:'storst', mottak:true, mk:{sp:{lyr:{kg:400, months:4095}, torsk:{kg:900000, months:4095}, brosme:{kg:50000, months:4095}, lange:{kg:20000, months:4095}, uer:{kg:300, months:4095}}}};
  const seen = new Set(); for (let w = 0; w < 40; w++) for (const x of lagTilbud(big, w, [8, 9])) seen.add(x.sp);
  t.eq([...seen].sort().join(), 'brosme,lange,torsk', 'mottaket tilbyr de tre artene det tar mest av (torsk, brosme, lange), ikke lyr og uer med noen hundre kilo');
  t.ok(lagTilbud({id:'bareseien', mottak:true, mk:{sp:{sei:{kg:5000, months:4095}}}}, 2, [1, 2]).every(x => x.sp !== 'sei'), 'sei tilbys ikke i en uke som går fra februar til mars (0,9 og 0,5): sesongen gjelder hele uka');
  t.ok(lagTilbud({id:'bareseien', mottak:true, mk:{sp:{sei:{kg:5000, months:4095}}}}, 2, [4, 5]).some(x => x.sp === 'sei'), 'sei tilbys i mai og juni');
  // the register's crab is the brown crab, and its king crab the game's 'krabbe'
  t.eq(lagRegSp('krabbe') + '/' + lagRegSp('kongekrabbe') + '/' + lagRegSp('sei'), 'taskekrabbe/krabbe/sei', 'registerets krabbe er taskekrabbe, og kongekrabben er spillets krabbe');
  const crab = lagTilbud({id:'krabbemottak', mottak:true, mk:{sp:{krabbe:{kg:80000, months:4095}}}}, 1, [6, 7]).map(x => x.sp);
  t.eq(crab.join(), 'taskekrabbe', 'et mottak som tar taskekrabbe, tilbyr taskekrabbe, ikke kongekrabbe');
  t.eq(lagTilbud({id:'kongemottak', mottak:true, mk:{sp:{kongekrabbe:{kg:80000, months:4095}}}}, 1, [6, 7]).map(x => x.sp).join(), 'krabbe', 'et mottak som tar kongekrabbe, tilbyr kongekrabbe');
  // the months a real week touches: 42 days in the game
  const ms0 = lagMonths(0), m0 = gDate(0).getUTCMonth(); t.ok(ms0[0] === m0 && ms0.length >= 2 && ms0.length <= 3 && ms0[1] === (m0 + 1) % 12, 'en ekte uke rører to eller tre av spillets måneder: ' + ms0.join(','));
  // FL4, the lag's week (supabase/migrations/20261207235000_lag2_uke.sql against LAG_UKE)
  const usql = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'supabase', 'migrations', '20261207235000_lag2_uke.sql'), 'utf8');
  const mp = usql.match(/select least\((\d+), floor\(greatest\(coalesce\(p_kg, 0\), 0\) \* 100 \/ \((\d+) \* greatest\(coalesce\(p_hold, 0\), (\d+)\)\)\)\)::int/);
  t.ok(mp && +mp[1] === LAG_UKE.cap && +mp[2] === LAG_UKE.loads && +mp[3] === LAG_UKE.holdMin, 'poengregelen (100 poeng for fem lasterom, lasterommet minst 500 kg) er lik i spillet og på serveren');
  const ms = usql.match(/case when p_pts >= (\d+) then 3 when p_pts >= (\d+) then 2 when p_pts >= (\d+) then 1 else 0 end/);
  t.eq(ms ? [ms[3], ms[2], ms[1]].join() : '', LAG_UKE.steps.join(), 'trinnene (300, 800 og 1 500 poeng) er like i spillet og på serveren');
  const mh = usql.match(/case p_step when 1 then ([\d.]+) when 2 then ([\d.]+) when 3 then ([\d.]+) else 0 end/);
  t.eq(mh ? mh.slice(1).map(Number).join() : '', LAG_UKE.hours.join(), 'premiens timer per trinn er like i spillet og på serveren');
  const mk = usql.match(/coalesce\(p_pts, 0\) < (\d+) then 0 else\s+\(round\((\d+) \* power\(greatest\(100, coalesce\(p_hold, 0\)\)::double precision \/ (\d+), ([\d.]+)\)/);
  t.ok(mk && +mk[1] === LAG_UKE.min && +mk[2] === TUR.rate0 && turCapOf(350) === TUR.rate0 && Math.abs(turCapOf(3500) - TUR.rate0 * Math.pow(10, +mk[4])) < 1e-6 && +mk[3] === 350,
    'premien følger båtens kurve (turCapOf: ' + TUR.rate0 + ' kr ved 350 kg, opphøyd i 0,6), og grensa på 20 poeng er lik på serveren');
  t.ok(/'steps', jsonb_build_array\(300, 800, 1500\), 'min', 20, 'loads', 5/.test(usql), 'svaret til appen har de samme trinnene, grensa og lasterommene');
  // a small boat and a seagoing one that both land one full hold give the same; five holds give 100, and more gives no more
  const holds = Object.entries(VESSELS).map(([k, v]) => [k, v.holdCap]).filter(e => e[1] > 0);
  t.ok(holds.length >= 12 && holds.every(([, h]) => lagPoeng(h, h) === 20 && lagPoeng(5 * h, h) === 100 && lagPoeng(50 * h, h) === 100), 'ett fullt lasterom gir 20 poeng og fem gir 100 i hver av de ' + holds.length + ' båttypene, og mer gir ikke mer');
  t.eq([lagPoeng(0, 500), lagPoeng(-5, 500), lagPoeng(1249, 500), lagPoeng(1250, 500), lagPoeng(100, 0), lagPoeng(NaN, 500)].join(), '0,0,49,50,4,0', 'poengene rundes ned; ingenting levert gir 0; en båt uten kjent lasterom måles mot 500 kg');
  t.eq([0, 299, 300, 799, 800, 1499, 1500, 3000].map(lagTrinn).join(), '0,0,1,1,2,2,3,3', 'trinnene nås på 300, 800 og 1 500 poeng');
  // the prize: nothing under 20 points, in step with the member's own points, and larger for a larger boat but not in step with the hold
  t.eq([lagUkeKr(500, 1, 100), lagUkeKr(500, 2, 100), lagUkeKr(500, 3, 100), lagUkeKr(500, 3, 19), lagUkeKr(500, 0, 100), lagUkeKr(500, 3, 50), lagUkeKr(500, 3, 400)].join(), '2800,5600,11100,0,0,5600,11100',
    'premien for 500 kg lasterom: 2 800, 5 600 og 11 100 kr med 100 poeng; ingenting under 20 poeng eller uten trinn; halvparten med 50 poeng');
  t.ok(lagUkeKr(6500, 3, 100) > 4 * lagUkeKr(500, 3, 100) && lagUkeKr(6500, 3, 100) < 13 * lagUkeKr(500, 3, 100), 'en sjark får mer enn en trebåt, men ikke i takt med lasterommet: ' + lagUkeKr(6500, 3, 100));
  // against what five holds bring: the prize of the third step is under a quarter of it for every vessel (the balance rule: the fishing is the income)
  t.ok(LAG_UKE.hours[2] / LAG_UKE.loads <= 0.25 && LAG_UKE.hours[0] < LAG_UKE.hours[1] && LAG_UKE.hours[1] < LAG_UKE.hours[2], 'vakt på tallene: tredje trinn er høyst en firedel av det fem lasterom gir (' + LAG_UKE.hours[2] + ' time mot ' + LAG_UKE.loads + '), og trinnene stiger');
  // FL5, the league (supabase/migrations/20261208030000_lag2_liga.sql against LAG_LIGA)
  const lsql = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'supabase', 'migrations', '20261208030000_lag2_liga.sql'), 'utf8');
  const lp = lsql.match(/select least\((\d+), greatest\(coalesce\(p_top, 0\), 0\)\) \+ (\d+) \* coalesce\(p_a1, 0\) \+ (\d+) \* coalesce\(p_a2, 0\) \+ (\d+) \* coalesce\(p_a3, 0\)/);
  const lp4 = qsql.match(/public\.lag2_liga_pts\(p_top, p_a1, p_a2, p_a3\) \+ (\d+) \* coalesce\(p_a4, 0\)/);
  t.ok(lp && lp4 && +lp[1] === LAG_LIGA.cap && [lp[2], lp[3], lp[4], lp4[1]].map(Number).join() === LAG_LIGA.avt.join(), 'ligapoengene (høyst 1 000 fra medlemmene, 100, 200 og 300 per fylt avtale) er like i spillet og på serveren');
  t.ok(/s\.rn <= (\d+)\)/.test(lsql) && +lsql.match(/s\.rn <= (\d+)\)/)[1] === LAG_LIGA.top, 'serveren teller de ti beste medlemmene');
  const lh = lsql.match(/case p_place when 1 then ([\d.]+) when 2 then ([\d.]+) when 3 then ([\d.]+) else 0 end/);
  t.eq(lh ? lh.slice(1).map(Number).join() : '', LAG_LIGA.hours.join(), 'sesongpremiens timer per plass er like i spillet og på serveren');
  const lk = lsql.match(/coalesce\(p_pts, 0\) < (\d+) then 0 else\s+\(round\((\d+) \* power\(greatest\(100, coalesce\(p_hold, 0\)\)::double precision \/ (\d+), ([\d.]+)\) \* public\.lag2_liga_hours\(p_place\)::double precision \* least\(p_pts, (\d+)\) \/ (\d+)/);
  t.ok(lk && +lk[1] === LAG_LIGA.min && +lk[2] === TUR.rate0 && +lk[3] === 350 && +lk[5] === LAG_LIGA.full && +lk[6] === LAG_LIGA.full, 'sesongpremien følger båtens kurve og medlemmets poeng (400 gir hele, under 20 ingenting), likt på serveren');
  t.ok(/select floor\(w::numeric \/ (\d+)\)::int/.test(lsql) && +lsql.match(/select floor\(w::numeric \/ (\d+)\)::int/)[1] === LAG_LIGA.weeks && /'size', 20, 'up', 3, 'down', 3, 'hours', jsonb_build_array\(2, 1, 0\.5\), 'min', 20, 'full', 400/.test(lsql)
    && /if n >= (\d+) then d := d \+ 1/.test(lsql) && +lsql.match(/if n >= (\d+) then d := d \+ 1/)[1] === LAG_LIGA.div, 'sesongen er fire uker og divisjonen tjue lag, likt på serveren og i svaret til appen');
  // a lag of twelve and a lag of thirty whose ten best are alike get the same
  const ti = Array(10).fill(50), tolv = [...ti, 20, 20], tretti = [...ti, ...Array(20).fill(40)];   // (540 and 1 300 points in all: the ceiling alone would not make them alike)
  t.eq([lagLigaPoeng(tolv, []), lagLigaPoeng(tretti, [])].join(), '500,500', 'et lag på 12 og et på 30 der de ti beste er like, får samme ligapoeng');
  t.eq([lagLigaPoeng([50, 30, 0, 0], []), lagLigaPoeng([], [1, 2, 3]), lagLigaPoeng(Array(30).fill(100), [3, 3, 3]), lagLigaPoeng([40, -5, NaN], [4]), lagLigaPoeng([40], [5])].join(), '80,600,1900,440,40',
    'ligapoengene: de som ikke har levert, trekker ikke ned; 100, 200, 300 og 400 per fylt avtale; høyst 1 000 fra medlemmene');
  t.eq([47, 48, 51, 52, 0, -1].map(lagLigaSesong).join(), '11,12,12,13,0,-1', 'uke 48 til 51 er sesong 12');
  t.eq([lagLigaKr(500, 1, 400), lagLigaKr(500, 2, 400), lagLigaKr(500, 3, 400), lagLigaKr(500, 1, 200), lagLigaKr(500, 1, 19), lagLigaKr(500, 4, 400), lagLigaKr(500, 1, 4000)].join(), '22300,11100,5600,11100,0,0,22300',
    'sesongpremien for 500 kg lasterom: 22 300, 11 100 og 5 600 kr med 400 poeng; halvparten med 200; ingenting under 20 poeng eller under tredjeplass');
  // against the fishing: a season of 400 points is twenty holds; the winner's two hours are a tenth of that at the most
  t.ok(LAG_LIGA.hours[0] / (LAG_LIGA.full / 100 * LAG_UKE.loads) <= 0.1 && LAG_LIGA.hours[0] > LAG_LIGA.hours[1] && LAG_LIGA.hours[1] > LAG_LIGA.hours[2], 'vakt på tallene: vinnerens premie er høyst en tidel av timene tjue lasterom tar (' + LAG_LIGA.hours[0] + ' timer mot ' + (LAG_LIGA.full / 100 * LAG_UKE.loads) + ' lasterom)');
  const lz = lsql.match(/select least\((\d+), greatest\(coalesce\(p_n, 0\), 0\) \/ (\d+)\)/);
  t.ok(lz && [1, 2, 3, 5, 6, 8, 9, 20].map(lagLigaPremier).join() === '0,0,1,1,2,2,3,3' && +lz[1] === LAG_LIGA.move && +lz[2] === LAG_LIGA.per, 'premieplassene følger divisjonens størrelse (én for hvert tredje lag, høyst tre), likt på serveren');
  // up and down: three up (with points, not from the top), three down (not from the lowest), a small division keeps its three first
  const dv = (div, n, zero) => Array.from({length:n}, (_, i) => ({id:div + '-' + (i + 1), div, place:i + 1, pts:zero ? 0 : 100 - i}));
  const fl = Object.fromEntries(lagLigaFlytt([...dv(1, 20), ...dv(2, 20), ...dv(3, 5), ...dv(4, 4, true)], 4).map(r => [r.id, r.mv]));
  t.eq([fl['1-1'], fl['1-3'], fl['1-17'], fl['1-18'], fl['1-20'], fl['2-1'], fl['2-3'], fl['2-4'], fl['2-18'], fl['3-3'], fl['3-4'], fl['3-5'], fl['4-1'], fl['4-4']].join(), '0,0,0,-1,-1,1,1,0,-1,1,-1,-1,0,0',
    'tre opp og tre ned: ingen opp fra 1. divisjon, ingen ned fra den nederste, de tre første i en liten divisjon rykker ikke ned, og et lag uten poeng rykker ikke opp');
  // FL5, the lag's records (supabase/migrations/20261208050000_lag2_rec.sql against lagRecCap)
  const rsql = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'supabase', 'migrations', '20261208050000_lag2_rec.sql'), 'utf8');
  const caps = Object.fromEntries([...rsql.match(/\(values (\('[a-z]+', \d+\)(?:, )?)+\) c\(sp, kg\)/)[0].matchAll(/\('([a-z]+)', (\d+)\)/g)].map(m => [m[1], +m[2]]));
  const game = Object.fromEntries(Object.keys(SPECIES).map(k => [k, lagRecCap(k)]).filter(e => e[1]));
  t.eq(JSON.stringify(Object.entries(caps).sort()), JSON.stringify(Object.entries(game).sort()), 'taket per art for lagets rekorder er likt i spillet og på serveren (' + Object.keys(caps).length + ' arter)');
  t.ok(Object.keys(game).length >= 14 && Object.keys(SPECIES).filter(k => SPECIES[k].npc).every(k => lagRecCap(k) === null) && lagRecCap('finnesikke') === null, 'hver art spilleren fisker, har et tak, og havartene og ukjente arter har ingen');
  t.ok(Object.entries(game).every(([k, c]) => c >= Math.min(SPECIES[k].maxKg || Infinity, SPECIES[k].size[0] * Math.exp(SPECIES[k].size[1] * 4)) && (!SPECIES[k].maxKg || c <= SPECIES[k].maxKg)) && game.kveite === SPECIES.kveite.maxKg && game.torsk >= SPECIES.torsk.skreiSize[0] * Math.exp(SPECIES.torsk.skreiSize[1] * 4),
    'taket ligger minst fire standardavvik over artens midtfisk (skreien for torsk), og aldri over vekta en fisk slippes ut ved (kveite ' + game.kveite + ' kg)');
  // FL7, «Be laget» (supabase/migrations/20261208070000_lag2_help.sql against LAG_HELP; Jonas' choices 08.12.2026)
  const hsql = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'supabase', 'migrations', '20261208070000_lag2_help.sql'), 'utf8');
  const h3 = re => { const m = hsql.match(re); return m ? {is:+m[1], agn:+m[2], bot:+m[3]} : null; };
  t.eq(JSON.stringify(h3(/lag2_help_qty\(p_kind text\)[\s\S]*?when 'is' then (\d+) when 'agn' then (\d+) when 'bot' then (\d+) end/)), JSON.stringify(LAG_HELP.qty), 'en gave er 200 kg is, 20 kg agn eller bøting for 600 kr, likt i spillet og på serveren');
  t.eq(JSON.stringify(h3(/lag2_help_kr\(p_kind text\)[\s\S]*?when 'is' then (\d+) when 'agn' then (\d+) when 'bot' then (\d+) end/)), JSON.stringify(LAG_HELP.kr), 'verdien av en gave er lik i spillet og på serveren');
  const hm = hsql.match(/when 'cap' then (\d+) when 'asks' then (\d+) when 'per' then (\d+) when 'gifts' then (\d+) when 'pts' then (\d+) when 'ptsmax' then (\d+) end/);
  t.eq(hm ? hm.slice(1).map(Number).join() : '', [LAG_HELP.cap, LAG_HELP.asks, LAG_HELP.per, LAG_HELP.gifts, LAG_HELP.pts, LAG_HELP.ptsMax].join(), 'takene (4 000 kr, tre spørsmål, tre gaver per spørsmål, ti gaver i døgnet, 2 poeng og høyst 20) er like i spillet og på serveren');
  const hb = hsql.match(/p_sub in \(([^)]*)\)/);
  t.eq(hb ? hb[1].replace(/[' ]/g, '').split(',').sort().join() : '', Object.keys(BAITS).sort().join(), 'serveren kjenner de samme agnslagene som spillet');
  t.eq([0, 1, 5, 10, 11, 40, -3].map(lagHelpPts).join(), '0,2,10,20,20,20,0', 'giveren får 2 ukepoeng per gave, høyst 20 i uka');
  t.eq(LAG_HELP.kr.is, LAG_HELP.qty.is * 1.5, 'isens verdi er isrennas pris (1,5 kr per kilo)');
  t.ok(LAG_HELP.cap <= 16600 * 0.25 && LAG_HELP.per * LAG_HELP.asks * LAG_HELP.kr.is <= LAG_HELP.cap, 'vakt på tallene: det en spiller kan få på et døgn, er høyst en fjerdedel av en vanlig levering (16 600 kr, målt 08.12.2026)');
  t.near(lagHelpBot(600, 10), 600 / (GPRICE.bot * 10) * 0.1, 1e-9, 'bøting for 600 kr løfter en lenke på ti garn like mye som bøteriet gjør for 600 kr'); t.eq(lagHelpBot(600, 0), 0, 'ingen garn, ingen bøting');
  // the giver's stock and the receiver's
  { const S = newState(); t.K.set('S', S); const b = S.boat, pg = S.pgear, cap = BOAT.iceCap;
    b.ice = 150; t.eq(lagHelpHave('is'), null, 'under 200 kg is om bord: ingenting å gi'); t.eq(lagHelpMove('is', '', -1), false, 'og ingenting trekkes');
    b.ice = 500; t.eq(lagHelpHave('is'), 'is', '200 kg is eller mer om bord kan gis'); t.ok(lagHelpMove('is', '', -1) && b.ice === 300, 'gaven trekkes fra giverens is'); t.ok(lagHelpMove('is', '', 1) && b.ice === 500, 'og legges tilbake når serveren sier nei');
    const B = baitOf(pg); for (const k in B) B[k] = 0; B.sild = 19; t.eq(lagHelpHave('agn'), null, 'under 20 kg av et agn: ingenting å gi');
    B.sild = 45; B.makrell = 25; t.eq(lagHelpHave('agn'), 'sild', 'agnet hun har mest av, gis'); t.ok(lagHelpMove('agn', 'sild', -1) && B.sild === 25 && B.makrell === 25, '20 kg trekkes fra det slaget');
    t.eq(lagHelpMove('agn', 'gull', -1), false, 'et ukjent agn flyttes ikke'); t.eq(lagHelpHave('bot'), 'bot', 'bøting er arbeid og krever ikke noe lager'); t.eq(lagHelpHave('kroner'), null, 'ingenting annet kan gis');
    // the one who asked: what the server says she got waits, and goes aboard as far as it fits
    b.ice = cap - 50; for (const k in B) B[k] = 0; pg.nets = [{id:1, n:10, cond:0.5, max:0.9}, {id:2, n:10, cond:0.8, max:0.9}];
    lagHelpGot([{kind:'is', sub:'', qty:200}, {kind:'agn', sub:'reke', qty:20}, {kind:'bot', sub:'', qty:600}, {kind:'agn', sub:'gull', qty:20}, {kind:'kroner', qty:5000}]);
    const cash0 = S.cash, o = lagHelpPut(), P = lagHelpState().pend;
    t.ok(o.is === 50 && b.ice === cap && P.is === 150, 'isen går om bord til isrommet er fullt, og resten venter (' + o.is + ' om bord, ' + P.is + ' venter)');
    t.ok(o.agn === 20 && B.reke === 20 && !B.gull, 'agnet går om bord, og et ukjent slag tas ikke imot');
    t.near(pg.nets[0].cond, 0.5 + lagHelpBot(600, 10), 0.002, 'bøtingen går på den dårligste lenka'); t.ok(pg.nets[1].cond === 0.8 && P.bot === 0 && o.bot === 600, 'og bare på den');
    t.eq(S.cash, cash0, 'ingen kroner flyttes av en gave');
    b.ice = 0; const o2 = lagHelpPut(); t.ok(o2.is === Math.min(150, cap) && lagHelpState().pend.is === 150 - o2.is, 'det som ventet, går om bord når det er plass');
    lagHelpGot([{kind:'bot', sub:'', qty:600}]); pg.nets = [{id:1, n:1, cond:0.89, max:0.9}]; const o3 = lagHelpPut();
    t.ok(pg.nets[0].cond === 0.9 && o3.bot > 0 && o3.bot < 600 && lagHelpState().pend.bot === 600 - o3.bot, 'en lenke bøtes aldri over taket sitt, og resten av bøtingen venter (' + o3.bot + ' kr brukt)');
    pg.nets = []; t.eq(lagHelpPut().bot, 0, 'uten garn om bord venter bøtingen'); }
  // FL8, fadder and recruitment (supabase/migrations/20261208080000_lag2_fadder.sql against LAG_FAD and ACH; Jonas' choices 08.12.2026)
  { const fsql = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'supabase', 'migrations', '20261208080000_lag2_fadder.sql'), 'utf8');
    const fm = fsql.match(/when 'vpts' then (\d+) when 'vweek' then (\d+) when 'fpts' then (\d+) when 'fweek' then (\d+) when 'lag' then (\d+) when 'years' then (\d+) when 'cap' then (\d+) when 'new' then (\d+) end/);
    t.eq(fm ? fm.slice(1).map(Number).join() : '', [LAG_FAD.vpts, LAG_FAD.vweek, LAG_FAD.fpts, LAG_FAD.fweek, LAG_FAD.lag, LAG_FAD.years, LAG_FAD.cap, LAG_FAD.days].join(), 'tallene for verving og fadder (5 poeng, fem i uka, tre kapitler i uka, 100 per lag, ti år, tre lærlinger, 14 døgn) er like i spillet og på serveren');
    const chs = [...fsql.matchAll(/when p_id in \(([^)]+)\) then (\d)/g)].map(m => [+m[2], m[1].replace(/[' ]/g, '').split(',').sort().join()]);
    t.eq(JSON.stringify(chs), JSON.stringify(ACH_CH.map((_, ch) => [ch, ACH.filter(a => a.ch === ch).map(a => a.id).sort().join()])), 'serveren kjenner de samme milepælene per kapittel som «Første uke på sjøen» (sju i hvert av tre)');
    const grant = (fsql.match(/grant execute on function ([\s\S]*?) to authenticated;/) || ['', ''])[1], args = [...grant.matchAll(/public\.(lag2_\w+)\(([^)]*)\)/g)].map(m => m[2]).join(',');
    t.ok(grant.length > 0 && args.split(',').map(x => x.trim()).filter(Boolean).every(x => x === 'text' || x === 'boolean' || x === 'text[]') && !/\bp_(kr|amount|qty|kg)\b/.test(fsql), 'ingen funksjon en spiller kan kalle, tar et tall: bare en kode, en bryter, id-er og et agn');
    t.ok(LAG_FAD.vpts * LAG_FAD.vweek + LAG_FAD.fpts * LAG_FAD.fweek <= LAG_UKE.steps[0] * 0.15 && LAG_FAD.lag <= LAG_UKE.steps[0] / 3, 'vakt på tallene: én spiller gir høyst 15 % av første trinn i uka med verving og fadder, og et lag høyst en tredel (' + LAG_FAD.lag + ' av ' + LAG_UKE.steps[0] + ')');
    // what the fadder sees: the chapters that are open, with what is left by name; a hidden milestone is not named
    const c0 = ACH.filter(a => a.ch === 0).map(a => a.id), c1 = ACH.filter(a => a.ch === 1).map(a => a.id);
    const v1 = lagFadCh(c0.slice(0, 3)), v2 = lagFadCh(c0.slice(0, ACH_OPEN).concat(c1.slice(0, 1))), v3 = lagFadCh(['kroner', 'x']);
    t.ok(v1.length === 1 && v1[0].n === 3 && v1[0].of === 7 && v1[0].left.length === 4, 'fadderen ser første kapittel med tre av sju, og de fire som gjenstår');
    t.ok(v2.length === 2 && v2[1].n === 1 && v2[1].left.filter(a => a === null).length === ACH.filter(a => a.ch === 1 && a.hid).length, 'neste kapittel vises når fem av sju er tatt, og en skjult milepæl står uten navn');
    t.ok(v3.length === 1 && v3[0].n === 0 && lagFadCh(null)[0].n === 0, 'ukjente id-er teller ikke');
    // the first ice and bait: both or nothing, out of her own stock and back
    const S = t.K.get('S'), b = S.boat, B = baitOf(S.pgear), cash0 = S.cash; for (const k in B) B[k] = 0;
    b.ice = 500; B.sild = 10; t.eq(lagFadHave(), null, 'uten 20 kg av ett agn kan fadderen ikke gi');
    B.sild = 30; b.ice = 100; t.eq(lagFadHave(), null, 'uten 200 kg is heller ikke'); t.ok(!lagFadMove('sild', -1) && b.ice === 100 && B.sild === 30, 'og ingenting tas ut');
    b.ice = 500; t.eq(lagFadHave(), 'sild', 'med begge deler gis agnet hun har mest av');
    t.ok(lagFadMove('sild', -1) && b.ice === 300 && B.sild === 10, 'første is og agn tas ut av fadderens eget lager (200 kg is, 20 kg agn)');
    lagFadMove('sild', 1); t.ok(b.ice === 500 && B.sild === 30 && S.cash === cash0, 'og settes tilbake når serveren sier nei; ingen kroner flyttes');
    B.sild = 30; b.ice = 500; B.reke = 0; t.ok(!lagFadMove('reke', -1) && b.ice === 500, 'mangler agnet, settes isen tilbake');
    S.ach = {d:{took:5, land:9, kroner:1}, g:{}, ch:{}, l:{}, c:{}, sp:{}, owe:[]}; t.eq(lagFadTicks().join(), 'land,took', 'lærlingens spill sier bare id-ene til milepælene som er tatt');
    delete S.ach; t.ok(Array.isArray(lagFadState().out) && lagFadState().sent === '', 'tilstanden i lagringen starter tom'); }
  // the rest of FL4b, the lag's quotas (steg 209): what a member who chooses to shows her lag, from the meters
  { const S = newState(); t.K.set('S', S); t.K.ensureFleet(); t.K.applyVessel(); S.me = S.cur; S.boat.status = 'port'; S.tripOwner = true; S.t = Math.round(24 * 62 * 60); const H = S.t / 60, M = rmMeters(H), rows = lagKvRows(H), cod = M.find(r => r.sp === 'torsk' && r.kind === 'open');
    t.ok(cod && rows.length >= 1 && rows[0].sp === 'torsk' && rows[0].limit === Math.round(cod.limit) && rows[0].left === Math.round(cod.left), 'et nytt spill i åpen gruppe viser torskekvoten slik måleren har den (' + JSON.stringify(rows[0]) + ')');
    t.ok(rows.every(r => Object.keys(r).sort().join() === 'left,limit,sp' && Number.isInteger(r.left) && Number.isInteger(r.limit) && r.left >= 0 && r.left <= r.limit), 'en rad er bare art, kilo igjen og kvoten, i hele kilo');
    t.eq(new Set(rows.map(r => r.sp)).size, rows.length, 'én rad per art');
    t.ok(!lagKvFull('torsk', H) && !lagKvFull('hyse', H) && !lagKvFull('finnesikke', H), 'ingen kvote er full i et nytt spill, og en art uten kvote er aldri «full»');
    // the meters stood in for: a bycatch cap, the caps south of 62° N, a row without a limit and one that is not hers are never shown
    const real = t.K.get('rmMeters');
    t.K.set('rmMeters', () => [{sp:'torsk', kind:'by', limit:2000, left:500, state:'ok'}, {sp:'torsk', kind:'nsjo', limit:1000, left:10, state:'ok'}, {sp:'hyse', kind:'max', limit:Infinity, left:Infinity, state:'ok'},
      {sp:'blakveite', kind:'max', limit:3000, left:3000, state:'none'}, {sp:'sei', kind:'max', limit:8000.4, left:0, state:'full'}, {sp:'snokrabbe', kind:'vessel', limit:50000, left:12345.6, state:'near'}, {sp:'sei', kind:'max', limit:1, left:1, state:'ok'}]);
    t.eq(JSON.stringify(lagKvRows(H)), JSON.stringify([{sp:'sei', left:0, limit:8000}, {sp:'snokrabbe', left:12346, limit:50000}]), 'bifangsttak, takene sør for 62° N, en kvote uten grense og en som ikke er hennes, vises aldri');
    t.ok(lagKvFull('sei', H) && !lagKvFull('snokrabbe', H) && !lagKvFull('torsk', H), 'en full kvote merkes, et bifangsttak gjør ikke');
    t.K.set('rmMeters', () => { throw new Error('x'); }); t.ok(lagKvRows(H).length === 0 && lagKvFull('sei', H) === false, 'feiler måleren, vises ingenting');
    t.K.set('rmMeters', real);
    delete S.lgKv; t.ok(lagKvState().on === false && lagKvState().sent === '', 'en lagring uten feltet: av, og ingenting sagt'); }
}
