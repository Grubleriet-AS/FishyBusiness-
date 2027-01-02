// The sounds of Ryfylke (step 347, 02.01.2027, docs/systemer/kart-og-terreng.md 4.9f): Sjernarøyane and Fisterøyene were filled in as land
// in the map, and what is made from the map had lost the quays, a sound of the tide and a harbour cabin's shore there. The overview
// (land200, dc200) is read through the game's own decoder, the rest from the data the core carries.
import { readFileSync } from 'node:fs';
import { inflateRawSync } from 'node:zlib';
import { createHash } from 'node:crypto';
export default async function (t){
  const K = t.K, D = new URL('../../src/data/', import.meta.url), les = f => JSON.parse(readFileSync(new URL(f, D), 'utf8'));
  const man = les('map/manifest.json'), buf = readFileSync(new URL('map/' + man.packs.find(p => p.kind === 'core').file, D)), hl = buf.readUInt32LE(4), head = JSON.parse(buf.subarray(8, 8 + hl).toString()), at = 8 + hl;
  const cell = (nm, [x, y]) => { const L = Object.assign({name:nm}, man.layers[nm]), ix = Math.floor(x / L.c), iy = Math.floor(y / L.c), bx = Math.floor(ix / L.n), by = Math.floor(iy / L.n), e = head.blocks.find(b => b[0] === nm && b[1] === bx && b[2] === by);
    return K.mapDecode(L, new Uint8Array(inflateRawSync(buf.subarray(at + e[3], at + e[3] + e[4]))))[(iy - by * L.n) * L.n + (ix - bx * L.n)]; };
  // the sounds are water in the overview, and the islands beside them are still land
  const sund = {'i Sjernarøyane, sør':[228.6, 1447.0], 'i Sjernarøyane, øst':[229.6, 1446.5], 'i Fisterøyene, nord':[235.5, 1452.3], 'i Fisterøyene, midt':[234.3, 1455.0], 'i Fisterøyene, øst':[236.9, 1457.3]};
  for (const k in sund) t.eq(cell('land200', sund[k]), 0, `sundet ${k} er sjø i oversikten`);
  const oyer = {Finnøy:[228.5, 1456.3], Ombo:[237.5, 1443.5], Bjergøy:[231.3, 1445.2]}; for (const k in oyer) t.eq(cell('land200', oyer[k]), 1, `${k} er fortsatt land`);
  t.ok(Object.values(sund).every(p => cell('dc200', p) > 0), 'og avstanden til land regnes derfra');
  // the six quays of the islands have their boats
  const F = les('ferje.json');
  for (const n of ['Helgøy', 'Nord-Hidle', 'Nesheim', 'Sør-Bokn', 'Byre', 'Halsnøy']){ const q = F.q.findIndex(e => e[0] === n && e[1] > 222000 && e[1] < 240000 && e[2] > 1435000 && e[2] < 1462000), s = F.s.filter(e => e.p.some(p => p[0].includes(q))).length;
    t.ok(q >= 0 && s > 0, `${n} har kai og anløp (${s} samband)`); }
  // the tide's sound is the real one, not the one the filled group made
  const S = les('strom.json').s, naer = (x, y) => S.some(e => Math.hypot(e[0] - x, e[1] - y) < 0.5); t.ok(naer(233.376, 1457.224) && !naer(236.552, 1459.244), 'sundet ved Sør-Bokn har strøm, og det oppdiktede er borte');
  // what a save remembers by its place in a list: the cabin is the same number, the lighthouses keep theirs and the three new come last
  const R = les('rorbuer.json'), r = (R.r || R)[492]; t.ok(r[3] === 'Selvåg' && Math.hypot(r[0] - 233.5, r[1] - 1459.5) < 0.05, 'rorbua Selvåg har nummeret sitt og står på Fogn');
  const Y = les('fyr.json'); t.eq(createHash('sha256').update(Y.slice(0, 134).map(f => f[3]).join('|')).digest('hex').slice(0, 16), 'd32b801d955e855f', 'de 134 fyrene fra før har plassene sine');
  t.eq(Y.slice(134).map(f => f[3]).join(), 'Andenes,Ona,Utsira', 'og de tre nye står sist');
  // the bake of the ferry legs (BAKE in tools/npc/ferje.py), on a sea of its own: a 1 m strip of land is found wherever it lies, an end
  // is drawn back 400 m from its quay at most, all the cuts together, and a leg that cannot be mended is turned down with a reason
  const BAKE = readFileSync(new URL('../../tools/npc/ferje.py', import.meta.url), 'utf8').match(/^BAKE = """([\s\S]*?)^}"""/m)[1] + '}';
  // leg: the metres of its points eastwards; land: [from, to, half its width across the leg (none: no way round)]
  const bak = async (leg, land) => { const isLand = p => land.some(([a, b, w = 1e9]) => p.x * 1000 >= a - 1e-6 && p.x * 1000 <= b + 1e-6 && Math.abs(p.y * 1000) <= w), f = [leg[0], 0]; for (let i = 1; i < leg.length; i++) f.push(leg[i] - leg[i - 1], 0);
    const r = await new Function('mapReadyAt', 'mapNeed', 'isLand', 'dist', 'prepRoute', 'atRoute', 'return ' + BAKE)(() => true, () => {}, isLand, K.dist, K.prepRoute, K.atRoute)({l:[[0, 1, f]]}), g = r.l[0][2];
    if (!g) return 'avvist: ' + r.l[0][3].replace(/\d+/, 'N'); let x = g[0]; for (let i = 2; i < g.length; i += 2) x += g[i]; return Object.keys(r.st).find(k => r.st[k]) + ' ' + g[0] + '-' + x; };
  const nei = 'avvist: land N m along a stretch, no way round';
  for (const [hva, leg, land, svar] of [
    ['uten land er som det var', [0, 1000], [], 'ok 0-1000'],
    ['med 1 m land midt på avvises', [0, 1000], [[502, 503]], nei],
    ['med 1 m land nær starten kuttes der', [0, 1000], [[101, 102]], 'trimmed 112-1000'],
    ['med 1 m land nær slutten kuttes der', [0, 1000], [[901, 902]], 'trimmed 0-891'],
    ['med tre smale striper nær starten kuttes etter den siste', [0, 1000], [[101, 102], [201, 202], [301, 302]], 'trimmed 312-1000'],
    ['med smale striper spredt utover avvises', [0, 1000], [[101, 102], [502, 503], [901, 902]], nei],
    ['med et smalt skjær går rundt det', [0, 1000], [[502, 503, 20]], 'round 0-1000'],
    ['med en molo på 58 m ved kaia kuttes etter den', [0, 2000], [[200, 258]], 'trimmed 268-2000'],
    ['der kuttene til sammen går over 400 m avvises', [0, 350, 2000], [[301, 302], [601, 602]], nei],
    ['der kaia og en stripe til sammen går over 400 m avvises', [0, 2000], [[0, 198], [501, 502]], nei],
    ['på 300 m med 1 m land ved slutten beholder resten', [0, 300], [[282, 283]], 'trimmed 0-272'],
    ['på 100 m der det ikke blir igjen 60 m avvises', [0, 100], [[51, 52]], nei]]) t.eq(await bak(leg, land), svar, `et ferjelegg ${hva}`);
}
