// The shop against the database (06.11.2026, before the launch): every product the game sells for real money has a product id the
// checkout knows (SHOP_PRODUCT in ui/10i-shop.js, else shop-checkout gets '' and the purchase can never open), and the price the game
// shows is the one the database charges (supabase/migrations, the last insert of each product wins). The company logo was sold in the
// paint shop at 29 kr shown, 49 kr in the database, and with no product id, so «Kjøp» always failed.
import { readFileSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');

export default function (t){
  const K = t.K, src = f => readFileSync(join(ROOT, 'src', f), 'utf8');
  // the database's prices: (id, kind, name_no, name_en, price_nok, data) rows in the migrations, in the order they run
  const DB = {}, MIG = join(ROOT, 'supabase', 'migrations');
  for (const f of readdirSync(MIG).filter(f => f.endsWith('.sql')).sort()){
    const sql = readFileSync(join(MIG, f), 'utf8');
    for (const m of sql.matchAll(/\(\s*'([a-z0-9_]+)'\s*,\s*'(?:booster|skin)'\s*,\s*'(?:[^']|'')*'\s*,\s*'(?:[^']|'')*'\s*,\s*(\d+)\s*,\s*'(\{[^']*\})'/g)) DB[m[1]] = {nok:+m[2], data:JSON.parse(m[3])};
  }
  t.ok(Object.keys(DB).length >= 15, 'produktene i migreringene er lest (' + Object.keys(DB).length + ')');
  // the game's product ids and prices
  const shop = src('js/ui/10i-shop.js'), SP = Function('return ' + shop.match(/const SHOP_PRODUCT = (\{[\s\S]*?\});/)[1])();
  const paint = src('js/ui/10j-paint.js'), pm = paint.match(/const DNOK = (\d+), NOK = (\{[^}]*\})/), DNOK = +pm[1], PNOK = Function('return ' + pm[2])();
  const COS = Function('return ' + src('js/vessel3d.js').match(/const DESIGNS = (\[[^\]]*\]), COS = \[\.\.\.DESIGNS, ([^\]]*)\]/).slice(1).join('.concat([') + '])')();
  const game = {};   // the shop's key -> the price the game shows
  for (const k in K.HAILL) if (!K.HAILL[k].reward) game[k] = K.HAILL[k].nok;
  for (const k in K.BOOSTS) game[k] = K.BOOSTS[k].nok;
  for (const k in K.SKIP) game['sk_' + k] = K.SKIP[k].nok;
  game.yard = K.YARD_NOW_NOK;
  for (const k in K.HAILL_PACKS) game['hp_' + k] = K.HAILL_PACKS[k].nok;   // (the price ladder, 16.11.2026)
  for (const k in K.PACKS) game['pk_' + k] = K.PACKS[k].nok;
  for (const k of COS) game['des_' + k] = PNOK[k] || DNOK;
  for (const [k, nok] of Object.entries(game)){
    const id = SP[k], P = id && DB[id];
    t.ok(!!id, k + ': har et produkt-id kassen kjenner (SHOP_PRODUCT)');
    t.ok(!!P, k + ': produktet ' + (id || '?') + ' finnes i databasen');
    if (P) t.eq(nok, P.nok, k + ': prisen spillet viser er den databasen tar (' + nok + ' kr)');
  }
  // the hop over the rest of a route (HO3): its price is the server's for the minutes (shop_quote_hop); the product's own price is the least
  t.eq(DB.hopp && DB.hopp.nok, K.HOP.min, 'hopp: produktets pris i databasen er minsteprisen (' + K.HOP.min + ' kr); resten regnes etter minuttene');
  t.eq(SP.hopp, 'hopp', 'hopp: kassen kjenner produktet');
  // the packs (the season pack 16.11.2026, Black Week 27.11.2026): what the card says is in a pack is what the database delivers, a
  // pack with an end is refused by the server from the same moment the game takes its card away, and that moment is the end of the
  // day the card names, in Norwegian time
  for (const k in K.PACKS){ const P = K.PACKS[k], D = DB[SP['pk_' + k]], it = D && D.data.items || [], f = g => it.find(x => x.give === g) || {};
    t.eq(f('haill').n, P.haill, 'pk_' + k + ': databasen gir like mange haill som kortet sier (' + P.haill + ')');
    t.eq(f('trim').k, P.trim, 'pk_' + k + ': databasen gir trimmen kortet sier (' + P.trim + ')');
    t.eq(f('skip').k, P.skip, 'pk_' + k + ': databasen gir Skippertaket kortet sier (' + P.skip + ')');
    t.eq(D && D.data.until != null ? Date.parse(D.data.until) : null, P.until == null ? null : P.until, 'pk_' + k + ': serverens slutt er spillets slutt');
    t.ok(P.nok < K.packWorth(P), 'pk_' + k + ': pakken koster mindre enn delene hver for seg (' + P.nok + ' mot ' + K.packWorth(P) + ' kr)'); }
  { const B = K.PACKS.blackweek;
    t.eq([0, 1, 2, 3, 4, 8, 10, 11].map(K.haillCheapest).join(), '0,39,78,99,138,229,307,328', 'haill den billigste veien butikken selger dem: pakkene på 1, 3 og 8');
    t.eq(K.packWorth(K.PACKS.sesong), 436, 'Sjøværspakken: innholdet koster ellers 436 kr (4 haill som 3 + 1)');
    t.eq(K.packWorth(B), 905, 'Black Week: innholdet koster ellers 905 kr (10 haill som 8 + 1 + 1)');
    t.eq(K.packWorth(B) - B.nok, 406, 'Black Week: «Du sparer 406 kr»');
    t.eq(Math.round((1 - B.nok / K.packWorth(B)) * 100), 45, 'Black Week: «Spar 45 %» er regnet fra de ekte prisene');
    t.eq(new Date(B.until).toLocaleString('sv-SE', {timeZone:'Europe/Oslo'}), '2026-12-01 00:00:00', 'Black Week: slutten er midnatt etter mandag 30.11 i norsk tid');
    t.ok(K.packOn(B, B.until - 1) && !K.packOn(B, B.until) && !K.packOn(B, B.until + 864e5), 'Black Week: i salg til slutten, ikke fra og med den');
    t.ok(K.packOn(K.PACKS.sesong, B.until + 864e5), 'Sjøværspakken har ingen slutt'); }
  // romjula 2026 (steg 270, core/03t-tilbud.js, supabase/migrations/20261221150000_romjul.sql; docs/planer/romjul.md): what the cards say
  // is saved is reckoned from the real prices, the starter pack has the yard done now and is marked as a first purchase in the database,
  // the Christmas edition ends with Friday 1.1.2027 Norwegian time, and the calendar's nine dates and gifts are the server's
  { const St = K.PACKS.start, Ju = K.PACKS.jul, DS = DB.pakke_start, DJ = DB.pakke_jul;
    t.eq(K.tilbudWorth(St), 255, 'Startpakken: innholdet koster ellers 255 kr (79 + 79 + 78 + 19)');
    t.eq(K.tilbudSave(St), 81, 'Startpakken: «Spar 81 %» er regnet fra de ekte prisene');
    t.ok(!!DS && DS.data.first === true && DS.data.items.filter(x => x.give === 'yard').length === St.yard && DS.data.until == null, 'Startpakken: databasen gir én «Ferdig nå», selger bare på første kjøp og har ingen slutt');
    t.eq(K.tilbudWorth(Ju), K.packWorth(K.PACKS.sesong), 'juleutgaven: «Koster ellers» er regnet på standardinnholdet, som Sjøværspakken (436 kr)');
    t.eq(K.tilbudSave(Ju), 43, 'juleutgaven: «Spar 43 %», ikke mer');
    t.ok(Ju.nok === K.PACKS.sesong.nok && Ju.haill === K.PACKS.sesong.haill + Ju.bonus && Ju.trim === K.PACKS.sesong.trim && Ju.skip === K.PACKS.sesong.skip, 'juleutgaven er Sjøværspakken til samme pris med ett haill mer');
    t.eq(new Date(Ju.until).toISOString(), '2027-01-01T23:00:00.000Z', 'juleutgaven slutter ved midnatt etter fredag 1.1.2027 norsk tid');
    t.ok(K.packOn(Ju, Ju.until - 1) && !K.packOn(Ju, Ju.until), 'juleutgaven: i salg til slutten, ikke fra og med den');
    t.eq(K.JUL.luker.map(l => l.d).join(), '2026-12-24,2026-12-25,2026-12-26,2026-12-27,2026-12-28,2026-12-29,2026-12-30,2026-12-31,2027-01-01', 'kalenderen har ni luker, 24.12 til og med 1.1');
    t.eq([K.julDag(K.JUL.from - 1), K.julDag(K.JUL.from), K.julDag(K.JUL.until - 1), K.julDag(K.JUL.until)].join(), '2026-12-23,2026-12-24,2027-01-01,2027-01-02', 'datoen regnes i norsk tid: kalenderen går fra midnatt 24.12 til midnatt etter 1.1');
    t.ok(!K.julOn(K.JUL.from - 1) && K.julOn(K.JUL.from) && K.julOn(K.JUL.until - 1) && !K.julOn(K.JUL.until), 'kalenderen er på fra og med 24.12 til og med 1.1, ikke før og ikke etter');
    t.ok(K.julLuke('2026-12-27').p === 'verft_na' && K.julLuke('2026-12-23') === null && K.julLuke('2027-01-02') === null, 'en dato utenfor kalenderen har ingen luke');
    // the server's gifts (jul_gave): each date's product and data, read from the migration
    const mig = readFileSync(join(MIG, '20261221150000_romjul.sql'), 'utf8'), srv = {};
    for (const m of mig.matchAll(/when dag (?:in \(([^)]*)\)|= ('[^']*')) then '(\{[^']*\})'::jsonb/g)) for (const d of (m[1] || m[2]).match(/\d{4}-\d\d-\d\d/g)) srv[d] = JSON.parse(m[3]);
    t.eq(Object.keys(srv).sort().join(), K.JUL.luker.map(l => l.d).join(), 'serveren har de samme ni datoene som spillet');
    for (const l of K.JUL.luker){ const g = srv[l.d] || {};
      t.ok(g.product === l.p && JSON.stringify(g.data) === JSON.stringify(l.gi) && !!DB[l.p], 'luka ' + l.d + ': serveren og spillet gir det samme (' + l.p + '), et produkt butikken kjenner'); }
    t.eq(K.JUL.luker.reduce((a, l) => a + DB[l.p].nok, 0), 261, 'butikkverdien av alle ni lukene er 261 kr (planen)')
    // Juleflagget (steg 271): six hatches, and whether the days left can still give them. Seen red 22.12.2026 against core/03t-tilbud.js
    // before the change (julFlagg and JUL.flagg were not there). The server counts the same six (the trigger jul_flagg)
    const D = K.JUL.luker.map(l => l.d), jf = readFileSync(join(MIG, '20261222100000_juleflagg.sql'), 'utf8');
    t.eq(K.JUL.flagg, 6, 'juleflagget: seks luker');
    t.eq(K.julFlagg([], D[0]), {n:0, mangler:6, kan:true}, 'ingen luker åpnet første dag: seks mangler, og de kan nås');
    t.eq(K.julFlagg(D.slice(0, 5), D[5]), {n:5, mangler:1, kan:true}, 'fem åpnet: én mangler');
    t.eq(K.julFlagg(D.slice(0, 6), D[6]), {n:6, mangler:0, kan:true}, 'seks åpnet: ingen mangler');
    t.eq(K.julFlagg(D, D[8]), {n:9, mangler:0, kan:true}, 'alle ni åpnet: ingen mangler');
    t.eq([K.julFlagg([], D[3]).kan, K.julFlagg([], D[4]).kan, K.julFlagg([D[0]], D[4]).kan, K.julFlagg([D[0], D[1], D[2], D[3], D[4]], D[8]).kan, K.julFlagg([D[0], D[1], D[2], D[3], D[8]], D[8]).kan], [true, false, true, true, false],
      'kan flagget nås: fra 27.12 uten luker ja, fra 28.12 uten luker nei, med én fra før ja; siste dag med fem og dagens uåpnet ja, med dagens alt åpnet nei');
    t.eq(K.julFlagg(['2026-12-23', '2027-01-02', 'x', D[0]], D[1]).n, 1, 'datoer utenfor kalenderen teller ikke');
    t.ok(new RegExp('count\\(\\*\\) from jul_luker[^;]*>= ' + K.JUL.flagg + ' then').test(jf) && new RegExp('having count\\(\\*\\) >= ' + K.JUL.flagg).test(jf), 'serveren gir flagget ved det samme antallet luker som spillet sier, i utløseren og til dem som alt har dem'); }
  // and the other way: every product the database sells (not the thank-you, which is never bought) is one the game sells
  const sold = new Set(Object.values(SP));
  for (const id of Object.keys(DB).filter(id => !DB[id].data.reward)) t.ok(sold.has(id), id + ': databasens produkt selges i spillet');
}
