// Fiskarlag 2 FL3, the agreements between a lag and the fish plants (core/09r-lag.js; docs/planer/fiskarlag-2.md, steg 200): the sizes
// and the bonus are the same in the game and on the server (the migration is read here), the share of the per cent a finished agreement
// gives, a member's bonus, and what a plant offers: up to two species in season with a size in the table, the same for everyone in a
// week, changing from week to week, along the whole coast, and nothing where there is no fish plant. (Kystposten's story of a large
// agreement filled is tried in tests/lag2avt.py: pressStory needs the page's own functions.)
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
export default function (t){
  const {LAG_AVT, lagAvtKg, lagAvtPct, lagAvtF, lagAvtTillegg, lagTilbud, lagMonth, PORTS, SPECIES, landsdel, gDate, newState} = t.K;
  t.K.set('S', newState());
  // the server's table (supabase/migrations/20261207230000_lag2_avtale.sql) against the game's
  const sql = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'supabase', 'migrations', '20261207230000_lag2_avtale.sql'), 'utf8');
  const kgs = [...sql.match(/\(values \(1, (\d+)\), \(2, (\d+)\), \(3, (\d+)\)\) b\(size, kg\)/).slice(1)].map(Number);
  const fs = Object.fromEntries([...sql.match(/\(values (\('[a-z]+', [\d.]+\)(?:, )?)+\) f\(sp, f\)/)[0].matchAll(/\('([a-z]+)', ([\d.]+)\)/g)].map(m => [m[1], +m[2]]));
  const pcts = [...sql.match(/case p_size when 1 then ([\d.]+) when 2 then ([\d.]+) when 3 then ([\d.]+) end/).slice(1)].map(Number);
  t.eq(JSON.stringify(kgs), JSON.stringify(LAG_AVT.kg), 'størrelsene er like i spillet og på serveren');
  t.eq(JSON.stringify(Object.entries(fs).sort()), JSON.stringify(Object.entries(LAG_AVT.f).sort()), 'artene og faktorene er like i spillet og på serveren');
  t.eq(JSON.stringify(pcts), JSON.stringify(LAG_AVT.pct), 'prosentene er like i spillet og på serveren');
  t.ok(/when done_kg >= kg then 1 when done_kg >= 0\.6 \* kg then 0\.5 else 0/.test(sql) && /coalesce\(done_n, 0\) < 3 then 0/.test(sql) && LAG_AVT.half === 0.6 && LAG_AVT.min === 3, 'regelen for fylt, 60 % og tre medlemmer er lik i spillet og på serveren');
  // the sizes
  t.eq(lagAvtKg('torsk', 1), 3000, 'liten torskeavtale er 3 tonn'); t.eq(lagAvtKg('torsk', 3), 30000, 'stor torskeavtale er 30 tonn');
  t.eq(lagAvtKg('sei', 2), 20000, 'middels seiavtale er 20 tonn (dobbelt så mange kilo som torsk)'); t.eq(lagAvtKg('kveite', 2), 5000, 'middels kveiteavtale er 5 tonn');
  t.eq(lagAvtKg('sild', 2), null, 'en art uten størrelse i tabellen har ingen avtale'); t.eq(lagAvtKg('torsk', 4), null, 'en størrelse som ikke finnes, har ingen avtale'); t.eq(lagAvtKg('blakveite', 1), null, 'blåkveite har ingen avtale');
  t.eq(JSON.stringify([lagAvtPct(1), lagAvtPct(2), lagAvtPct(3), lagAvtPct(4)]), '[4,7,10,null]', 'tillegget er 4, 7 og 10 %');
  // filled, 60 %, and three members
  t.eq(lagAvtF(10000, 3, 10000), 1, 'fylt av tre gir hele prosenten'); t.eq(lagAvtF(25000, 5, 10000), 1, 'mer enn fylt gir hele prosenten, ikke mer');
  t.eq(lagAvtF(6000, 3, 10000), 0.5, '60 % fylt gir halve'); t.eq(lagAvtF(5999, 3, 10000), 0, 'under 60 % gir ingenting');
  t.eq(lagAvtF(20000, 2, 10000), 0, 'to medlemmer som fyller den alene, gir ingenting'); t.eq(lagAvtF(20000, 1, 10000), 0, 'ett medlem alene gir ingenting'); t.eq(lagAvtF(0, 3, 10000), 0, 'ingenting levert gir ingenting');
  t.eq(lagAvtTillegg(100000, 7, 1), 7000, '7 % av 100 000 kr er 7 000 kr'); t.eq(lagAvtTillegg(100000, 7, 0.5), 3500, 'halve prosenten gir 3 500 kr'); t.eq(lagAvtTillegg(-5, 7, 1), 0, 'et negativt beløp gir ingenting'); t.eq(lagAvtTillegg(100000, 10, 0), 0, 'en avtale som ikke ble fylt, gir ingenting');
  // the offers: along the whole coast, every month, six weeks
  const plants = PORTS.filter(p => p.mottak), bad = [], none = [], reg = {nord:0, midt:0, vest:0, sor:0};
  let n = 0, differs = 0;
  for (const p of plants){ let last = null;
    for (let m = 0; m < 12; m++) for (let w = 0; w < 6; w++){ const o = lagTilbud(p, w, m), again = lagTilbud(p, w, m); n++;
      if (JSON.stringify(o) !== JSON.stringify(again)) bad.push(p.id + ' ikke lik to ganger');
      if (o.length > 2) bad.push(p.id + ' mer enn to arter');
      if (new Set(o.map(x => x.sp)).size !== o.length) bad.push(p.id + ' samme art to ganger');
      for (const x of o){ const S2 = SPECIES[x.sp];
        if (!S2 || S2.npc || !LAG_AVT.f[x.sp]) bad.push(p.id + ' ' + x.sp + ' uten størrelse');
        else if (S2.av && S2.av[m] < 0.7) bad.push(p.id + ' ' + x.sp + ' utenfor sesong i måned ' + m);
        if (x.sizes.length !== 3 || x.sizes.some((z, i) => z.size !== i + 1 || z.kg !== lagAvtKg(x.sp, i + 1) || z.pct !== lagAvtPct(i + 1))) bad.push(p.id + ' ' + x.sp + ' feil størrelser'); }
      if (!o.length) none.push(p.id + ':' + m);
      if (m === 0){ const k = o.map(x => x.sp).join(); if (last != null && k !== last) differs++; last = k; } }
    reg[landsdel(p.p)] = (reg[landsdel(p.p)] || 0) + 1; }
  t.ok(plants.length >= 10, 'kjernen har fiskemottak å prøve (' + plants.length + ')');
  t.eq(bad.slice(0, 5).join('; '), '', 'tilbudene (' + n + ' prøvd) har høyst to arter, i sesong, med størrelse i tabellen, og er like hver gang');
  t.eq(none.slice(0, 5).join(' '), '', 'hvert mottak har et tilbud hver måned');
  t.ok(differs > 0, 'et mottaks tilbud skifter fra uke til uke (' + differs + ' skifter)');
  t.ok(Object.values(reg).filter(v => v > 0).length >= 1, 'mottakene som er prøvd, per landsdel: ' + JSON.stringify(reg));
  t.eq(JSON.stringify(lagTilbud({id:'x', mottak:false}, 1, 0)), '[]', 'et sted uten fiskemottak har ingen tilbud'); t.eq(JSON.stringify(lagTilbud(null, 1, 0)), '[]', 'ingen plass, ingen tilbud');
  const noMk = lagTilbud({id:'utenliste', mottak:true}, 3, 5); t.ok(noMk.length >= 1 && noMk.every(x => ['torsk', 'hyse', 'sei'].includes(x.sp)), 'et mottak uten egen liste tilbyr torsk, hyse eller sei i sesong');
  // a plant whose own species are all out of season in a month offers cod, haddock or saithe instead, never the species out of season
  const out = lagTilbud({id:'bareuer', mottak:true, mk:{sp:{kveite:[5000]}}}, 2, 0); t.ok(out.every(x => x.sp !== 'kveite'), 'kveite tilbys ikke i januar (utenfor sesong), også der mottaket bare tar kveite');
  t.eq(lagMonth(0), gDate(0).getUTCMonth(), 'spillets måned regnes fra spillets time'); t.eq(lagMonth(24 * 45), (gDate(0).getUTCMonth() + 1 + (gDate(24 * 45).getUTCMonth() === (gDate(0).getUTCMonth() + 2) % 12 ? 1 : 0)) % 12, '45 døgn senere er det en senere måned');
}
