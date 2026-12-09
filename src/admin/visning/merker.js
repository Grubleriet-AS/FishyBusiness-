// ---------- the badges' funnel (supabase/migrations/20261007140000_ach.sql; the game's core/09f-merker.js) ----------
// How far the players come in «Første uke på sjøen»: each milestone in the game's order, with how many reached it (of those who share
// usage statistics), and the chapters finished. Where the count falls off is where the next change goes.
const ACH_IDS = [[0, 'took', 'Tok over båten'], [0, 'fish', 'Første fisk over ripa'], [0, 'land', 'Første levering'], [0, 'own', 'Første tur på egen hånd'], [0, 'l10', 'Levering over 10 000 kr'], [0, 'reg', 'Ført i fiskermanntallet'], [0, 'sleep', 'Første natt i køya'],
  [1, 'equip', 'Første utstyrskjøp'], [1, 'l20', 'Levering over 20 000 kr'], [1, 't1', 'Ett tonn levert'], [1, 'yard', 'Første oppgradering på verftet'], [1, 'crew', 'Første mann hyret'], [1, 'plant2', 'Nytt mottak'], [1, 'storm', 'Første uvær (skjult)'],
  [2, 'l25', 'Levering over 25 000 kr'], [2, 'gear', 'Garn eller line satt og trukket'], [2, 'boat', 'Første båtbytte'], [2, 'l50', 'Levering over 50 000 kr'], [2, 't5', 'Fem tonn levert'], [2, 'fs5', '5 år fartstid'], [2, 'big', 'Storfisken (skjult)']];
let AC = null;
async function acLoad(){ await null; try { AC = DEMO ? {players:40, ms:{took:40, fish:37, land:31, own:22, l10:20, reg:14, sleep:12, equip:11, l20:9, t1:10, yard:6, crew:5, plant2:7, storm:2, l25:4, gear:2, boat:2, l50:1, t5:3, fs5:3, big:1}, ch:{0:9, 1:3, 2:0}} : await rpc('admin_ach', {}); } catch (e){ AC = {err:e.message}; } if (TAB === 'merker') render(); }
VIEW.merker = () => {
  if (!AC){ acLoad(); return '<p class="note">Henter …</p>'; }
  if (AC.err) return card('Merker', '<p class="warn">' + esc(AC.err) + '</p>', 'Er migreringen supabase/migrations/20261007140000_ach.sql kjørt?');
  const all = Math.max(1, AC.players || 0), ms = AC.ms || {}, ch = AC.ch || {};
  const row = (c, id, nm) => { const n = ms[id] || 0, w = Math.round(n / all * 100); return '<tr><td class="note">' + (c + 1) + '</td><td>' + esc(nm) + '</td><td>' + nf(n, 0) + '</td><td style="width:45%"><div class="bar"><i style="width:' + w + '%"></i></div></td><td class="note">' + w + ' %</td></tr>'; };
  return '<div class="grid">' + kpi('Startet spillet', nf(AC.players || 0, 0), 'med statistikk') + kpi('Kapittel 1', nf(ch[0] || 0, 0), 'fullført') + kpi('Kapittel 2', nf(ch[1] || 0, 0), 'fullført') + kpi('Kapittel 3', nf(ch[2] || 0, 0), 'fullført') + '</div>' +
    '<div class="card"><button id="acR">Oppdater</button> <span class="note">Hvor mange som nådde hver milepæl i «Første uke på sjøen», i spillets rekkefølge. Der tallet faller mest, er neste sted å gjøre noe.</span></div>' +
    card('Milepælene', '<table><tr><th>Kap.</th><th>Milepæl</th><th>Spillere</th><th></th><th></th></tr>' + ACH_IDS.map(([c, id, nm]) => row(c, id, nm)).join('') + '</table>');
};
