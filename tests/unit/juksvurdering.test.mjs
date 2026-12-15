// 15.12.2026: the judgement in /admin «Til avgjørelse» (src/admin/visning/vurdering.js), on the marks the økt's review that day read
// (the numbers as they stood in the database, the accounts left out). A proof that cannot be set back is recommended closed; a mark
// where the books are whole and little is over, or a game sent just after the account was made, is most likely a real game.
import { readFileSync } from 'node:fs';
export default function (t){
  const src = readFileSync(new URL('../../src/admin/visning/vurdering.js', import.meta.url), 'utf8');
  const {avJudge, avJudgeShadow, avJudgeBan} = new Function(src + '\nreturn {avJudge, avJudgeShadow, avJudgeBan};')();
  const j = (m, start = 2000) => { const r = avJudge(m, start); return [r.lvl, r.act]; };
  const at = '2026-12-06T10:00:00Z', day = (d, l, c) => ({d, l, c});
  // the audit of the books
  t.eq(j({kind:'bok', over:555550000, data:{breaks:[{jump:5550000}, {jump:50000000}, {jump:500000000}], restore:'none'}, others:['cash']}), ['bevis', 'steng'], 'brudd i regnskapet på 555 mill som ikke kan settes tilbake: bevis, steng');
  t.eq(j({kind:'bok', over:555550000, data:{breaks:[{jump:555550000}]}, others:[]}), ['bevis', 'la'], 'brudd på 555 mill der ingen tilbakesetting er prøvd (bryteren av): bevis, la stå og prøv «Sett tilbake», ikke steng');
  t.eq(j({kind:'bok', over:3722, data:{breaks:[{jump:3722}], restore:'ok'}}), ['bevis', 'la'], 'et lite brudd som er satt tilbake: bevis, la stå');
  t.ok(/sparekontoen/.test(avJudge({kind:'bok', over:4476506, data:{breaks:[], bdrift0:0, bdrift1:4476506, restore:'none'}}).txt), 'et brudd på bankkontoene sier at det er sparekontoen eller skattekontoen');
  // the kroner
  const m489 = {kind:'cash', over:10076383, data:{v:2, cash0:565717, cash1:565717, bank0:1607011, bank1:6083517, 'in':0, out:0, unexplained:4437970}, others:[], shadow:[], audit:{drift:2000, bdrift:null}};
  t.eq(j(m489), ['sannsynlig', 'la'], 'sparekontoen steg 4,5 mill mens kassa sto stille, og bankkontoene er ikke lest: sannsynlig juks, la stå');
  t.eq(j({...m489, shadow:['bank0']}), ['sannsynlig', 'la'], 'den samme kontoen når skyggen har funnet penger på bankkontoene som aldri er bokført: sannsynlig, la stå (regelen prøves, den beviser ikke)');
  t.eq(j({...m489, audit:{drift:2000, bdrift:0}}), ['falsk', 'fjern'], 'den samme når revisjonen har lest bankkontoene og de stemmer: trolig ekte, fjern merket');
  t.eq(j({kind:'cash', over:23062, data:{v:2, cash0:15000, cash1:41582, bank0:0, bank1:131825, 'in':850000, out:45000, unexplained:323062}, others:[], shadow:[], audit:{drift:2000, bdrift:0}}), ['falsk', 'fjern'],
    '23 062 kr over ved et båtkjøp med lån, og regnskapet henger sammen: trolig ekte, fjern merket');
  t.eq(j({kind:'cash', over:23062, data:{v:2, cash0:15000, cash1:41582, bank0:0, bank1:131825, 'in':850000, out:45000, unexplained:323062}, others:[], shadow:[], audit:{drift:2000, bdrift:null}}), ['uklart', 'la'],
    'det samme før revisjonen har lest bankkontoene: ikke trolig ekte, la stå');
  t.eq(j({kind:'cash', over:544857551, data:{v:2, cash0:34931602, cash1:534931602, 'in':0, out:0, unexplained:499903329}, others:['bok'], shadow:[], audit:null}), ['bevis', 'steng'], 'kronene og et eget merke på regnskapet: bevis, steng');
  t.eq(j({kind:'cash', over:400000, data:{v:2, cash0:15000, cash1:15000, 'in':1150000, out:0, unexplained:400000}, others:[], shadow:[], audit:null}), ['uklart', 'la'], 'en båt kom til, og regnskapet er ikke lest: uklart, la stå');
  // the landings
  const m481 = {kind:'land', over:997, at:'2026-12-09T17:29:09Z', data:{why:'fleet', kg:447, hold:1000, had:0}, created:'2026-12-09T17:29:01Z', first_land:'2026-12-09T17:29:09Z'};
  t.eq(j(m481), ['falsk', 'fjern'], 'leveringer åtte sekunder etter at kontoen ble laget, hver under en last: trolig ekte, fjern merket');
  t.eq(j({...m481, at:'2026-12-14T10:00:00Z'}), ['uklart', 'la'], 'den samme kontoen merket fem dager senere (første levering i første time var veiledningen): uklart, ikke trolig ekte');
  t.eq(j({...m481, first_land:'2026-12-01T08:00:00Z'}), ['uklart', 'la'], 'en gjests spill slått sammen med kontoen, første levering før kontoen: uklart, ikke trolig ekte');
  t.eq(j({kind:'land', over:8500, data:{why:'fleet', kg:9000, hold:500, had:0}, created:'2026-12-09T17:29:01Z', first_land:'2026-12-09T17:29:09Z'}), ['sannsynlig', 'la'], 'én levering større enn lasterommet: sannsynlig juks, la stå');
  const m270 = {kind:'land', over:3878, at, data:{why:'catch', landed4d:10995, caught4d:2581, hold:500}};
  t.eq(j({...m270, days:[]}), ['uklart', 'la'], '4,3 ganger meldt fangst og ingen tall etterpå: uklart, la stå');
  t.eq(j({...m270, days:[day('2026-12-05', 9000, 0), day('2026-12-12', 3646, 3602), day('2026-12-13', 14275, 14363)]}), ['falsk', 'fjern'], 'den samme når leveringene og fangsten har stemt siden (dagen før merket teller ikke): trolig ekte, fjern merket');
  t.eq(j({kind:'land', over:600, at, data:{why:'catch', landed4d:5055, caught4d:466, hold:6500}, days:[]}), ['sannsynlig', 'la'], '10,8 ganger meldt fangst: sannsynlig juks');
  // the shadow and the proposals
  t.eq([avJudgeShadow({kind:'bank0', over:4476506, data:{bdrift:4476506}}).lvl, avJudgeShadow({kind:'bank0', over:4476506, data:{bdrift:4476506}}).act], ['sannsynlig', 'sett'], 'skyggen: 4,5 mill på bankkontoene som aldri er bokført, regnskapet helt fra start: sannsynlig, sett (aldri bevis eller steng fra en regel som prøves)');
  t.eq([avJudgeShadow({kind:'land3t', over:657, data:{landed4d:5055, caught4d:466}}).lvl, avJudgeShadow({kind:'land3t', over:657, data:{}}).act], ['uklart', 'sett'], 'skyggen for fangstregelen som prøves: uklart, sett');
  t.eq(avJudgeBan({strikes:2}).act, 'steng', 'et forslag om å stenge etter to advarsler anbefaler å stenge');
  t.ok([m489, m270].every(m => avJudge(m, 2000).txt.length > 20), 'hver vurdering har en begrunnelse');
}
