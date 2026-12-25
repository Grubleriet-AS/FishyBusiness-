// Danish seine (snurrevad, SN1 of docs/planer/snurrevad.md, steg 278): the rules row by row as the plan's table has them (rulesAt with
// gear 'snurrevad', core/03e-rules.js), at places, dates, hours and boats, and the ring of the two ropes and the net with its check along
// the whole rope (core/10g-snurrevad.js), here on a flat sea of the test's own: the unit tests have no chart, so the ring over the real
// chart is asked by tools/kalibrering/snurrevad_lov.mjs.
import { readFileSync } from 'node:fs';
// the ring's file runs after the core until it has its line in src/index.html (steg 278 waited for PR #932, which owned the template)
const T = readFileSync(new URL('../../src/index.html', import.meta.url), 'utf8');
export const scripts = T.includes('js/core/10g-snurrevad.js') ? [] : ['js/core/10g-snurrevad.js'];

export default function (t){
  const {rulesAt, ruBlockMsg, ruAt, ruHom, ruLok, insideFjord, insideBaseline, blNm, P, LL, EPOCH, RU, PORTS, VESSELS, newState, NM} = t.K;
  t.K.set('S', newState());
  const S = t.K.get('S');
  // the game's clock: day d of month m at h (its UTC fields are the clock on the wall)
  const at = (m, d, h = 12, min = 0) => (Date.UTC(2027, m - 1, d, h, min) - EPOCH) / 36e5;
  const v = VESSELS, bk = {len:v.breisjark.len, wid:v.breisjark.beam, rom:19}, ny = {len:v.sjarkny.len, wid:v.sjarkny.beam, rom:12}, k15 = {len:v.kyst15.len, wid:v.kyst15.beam, rom:40}, k21 = {len:v.kyst21.len, wid:v.kyst21.beam, rom:90};
  t.eq([bk.len, bk.wid, ny.wid, k15.len, k21.len], [10.99, 4.2, 4.68, 14.99, 21], 'båtene er de planen regner med');
  const ask = (p, b, H, more) => rulesAt({p, H, ...b, gear:'snurrevad', sp:null, hav:null, ...more});
  const it = (r, k) => r.items.find(i => i.k === k), stop = r => r.items.filter(i => i.v === 'no' && i.block).map(i => i.k);
  const find = (la0, la1, lo0, lo1, ok) => { for (let la = la0; la <= la1; la += 0.01) for (let lo = lo0; lo <= lo1; lo += 0.02){ const p = P(la, lo); if (ok(p)) return p; } return null; };
  const okt = at(10, 5), jan = at(1, 20);

  // høstingsforskriften § 32: inside the fjord lines only the boat under 11 m, under 4,5 m wide and with a hold under 20 m³
  const fj = [['Finnsnes', PORTS.find(p => p.id === 'finnsnes').p], ['Storfjorden på Sunnmøre', find(62.35, 62.5, 6.4, 6.9, insideFjord)], ['Trondheimsfjorden', find(63.5, 63.8, 10.2, 11, insideFjord)], ['Tanafjorden', find(70.5, 70.8, 28.2, 28.5, insideFjord)]];
  for (const [n, p] of fj){
    t.ok(p && insideFjord(p), n + ' er innenfor fjordlinjene');
    if (!p) continue;
    t.eq(stop(ask(p, bk, okt)), [], n + ': breisjarken får kaste innenfor fjordlinjene');
    t.ok(it(ask(p, bk, okt), 'snvfd'), n + ': … og svaret sier den lille nota og 880 m tau');
    for (const [bn, b] of [['den nye hurtigsjarken (4,68 m bred)', ny], ['15-meteren', k15], ['21-meteren', k21]]) t.ok(stop(ask(p, b, okt)).includes('snvf'), n + ': ' + bn + ' får nei');
  }
  const f0 = fj[0][1];
  t.ok(stop(ask(f0, {...bk, len:11}, okt)).includes('snvf'), '11,00 m lang: nei (under 11 m)');
  t.ok(stop(ask(f0, {...bk, wid:4.5}, okt)).includes('snvf'), '4,50 m bred: nei (under 4,5 m)');
  t.ok(stop(ask(f0, {...bk, rom:20}, okt)).includes('snvf'), '20 m³ lasterom: nei (under 20 m³)');
  t.ok(stop(ask(f0, {len:bk.len}, okt)).includes('snvf') && stop(ask(f0, {len:bk.len, wid:bk.wid}, okt)).includes('snvf'), 'uten bredde eller lasterom: nei, for unntaket krever dokumenterte mål');
  t.ok(stop(ask(f0, {len:18, wid:6, rom:60}, okt, {sp:'sei'})).includes('snvf') && !it(ask(f0, {len:18, wid:6, rom:60}, okt, {sp:'sei'}), 'f31h'), '18 m etter sei innenfor fjordlinjene: nei, unntaket i § 31 h gjelder andre redskap enn snurrevad');
  t.ok(!!ruBlockMsg({p:f0, H:okt, ...k15, gear:'snurrevad', sp:null}), 'ruBlockMsg gir melding for 15-meteren i fjorden');

  // § 15: the gear within 4 nm, and no anglerfish
  const skj = find(69.3, 69.7, 16.5, 17.5, p => insideBaseline(p) && !insideFjord(p) && ruHom(p) === '05');
  t.ok(!!skj, 'fant et sted innenfor grunnlinja og utenfor fjordlinjene i område 05');
  t.eq(stop(ask(skj, k15, okt)), [], '15-meteren innenfor grunnlinja, utenfor fjordlinjene: lov');
  t.ok(it(ask(skj, k15, okt), 'snvg'), '… og svaret sier kravene innenfor 4 nm (§ 15) og undermålet (§ 49)');
  t.ok(!it(ask({x:780, y:330}, k15, okt), 'snvg'), 'på åpent hav er kravene innenfor 4 nm ikke med');
  t.ok(stop(ask(skj, k15, okt, {sp:'breiflabb'})).includes('snvb'), 'breiflabb med snurrevad: nei');

  // § 50 a: 15 m and over within 4 nm from Kinnarodden to Svartnes, 1 April to 15 June
  const b18 = {len:18, wid:6, rom:60}, a50 = find(70.7, 71.1, 28.5, 30.5, p => !insideBaseline(p) && blNm(p) < 3), vest = find(71, 71.3, 26.6, 27.5, p => !insideBaseline(p) && blNm(p) < 3), sor = find(70.1, 70.35, 31.1, 31.6, p => !insideBaseline(p) && blNm(p) < 3), ute = find(70.7, 71.4, 28.5, 30.5, p => blNm(p) > 4.2 && blNm(p) < 6);
  t.ok(a50 && vest && sor && ute, 'fant stedene øst for Kinnarodden, vest for den, sør for Svartnes og utenfor 4 nm');
  for (const [m, d, no] of [[3, 31, false], [4, 1, true], [6, 15, true], [6, 16, false]]) t.eq(stop(ask(a50, b18, at(m, d))).includes('snv50a'), no, '§ 50 a ' + d + '.' + m + ' for 18 m');
  t.eq(stop(ask(a50, b18, at(4, 1, 0, 0))).includes('snv50a') && !stop(ask(a50, b18, at(3, 31, 23, 59))).includes('snv50a'), true, '§ 50 a begynner ved midnatt på spillets klokke');
  t.eq([k15, bk].map(b => stop(ask(a50, b, at(5, 10)))), [[], []], 'båtene under 15 m er ikke med i § 50 a');
  t.eq([vest, sor, ute].map(p => stop(ask(p, b18, at(5, 10))).includes('snv50a')), [false, false, false], 'vest for Kinnarodden, sør for Svartnes og utenfor 4 nm: ikke stengt');

  // J-209-2026 § 32: 21–27,99 m inside the baseline north of 62° N
  t.ok(stop(ask(skj, k21, okt)).includes('j32b'), '21-meteren innenfor grunnlinja i område 05: nei');
  t.ok(!stop(ask(skj, {len:20.99, wid:7, rom:80}, okt)).includes('j32b'), '20,99 m samme sted: ikke stoppet av § 32');
  const a00 = find(67.6, 68.1, 13.4, 14.6, p => insideBaseline(p) && !insideFjord(p) && ruHom(p) === '00' && !ruAt(1, p).length && !ruAt(6, p).length);
  const a07 = find(62.3, 63.4, 5.2, 7.5, p => insideBaseline(p) && !insideFjord(p) && ruHom(p) === '07' && !ruAt(24, p).length), a06 = find(63.6, 65.4, 8.5, 12, p => insideBaseline(p) && !insideFjord(p) && ruHom(p) === '06'), a62 = find(60.4, 61.7, 4.5, 5.3, p => insideBaseline(p) && !insideFjord(p));
  t.ok(a00 && a07 && a06 && a62, 'fant steder innenfor grunnlinja i område 00, 07 og 06 og sør for 62° N');
  const cod = (p, H) => stop(ask(p, k21, H, {sp:'torsk'})).includes('j32b');
  for (const [n, p] of [['00', a00], ['06', a06], ['07', a07]]) t.eq(['hyse', 'sei'].map(sp => stop(ask(p, k21, okt, {sp}))), [[], []], '21-meteren etter hyse og sei innenfor grunnlinja i område ' + n + ': lov');
  t.eq([cod(a00, at(5, 1)), cod(a00, at(5, 2)), cod(a00, okt)], [false, true, true], 'område 00: torsk til og med 1. mai');
  t.eq([cod(a07, at(4, 10)), cod(a07, at(4, 11)), cod(a06, at(4, 10)), cod(a06, at(4, 11))], [false, true, false, true], 'område 06 og 07: torsk til og med 10. april');
  t.ok(!cod(a62, okt), 'sør for 62° N gjelder § 32 ikke');

  // Henningsværboksen: closed 1.1–30.6 over 11 m, and its edge is a fjord line all year
  const hb = find(68.0, 68.2, 14.1, 14.7, p => ruAt(6, p).length > 0);
  t.ok(!!hb, 'fant et sted i Henningsværboksen');
  t.eq([k15, k21].map(b => stop(ask(hb, b, at(2, 1))).includes('henn')), [true, true], 'Henningsværboksen 1. februar: 15- og 21-meteren får nei');
  t.ok(stop(ask(hb, k15, okt)).includes('snvf'), '… og i oktober er grensa fortsatt en fjordlinje: nei');
  t.eq(stop(ask(hb, bk, at(2, 1, 12))), [], 'breisjarken er under 11 m og får kaste der');
  const bf = RU.L[24].f[0], bp = {x:(bf.bb[0] + bf.bb[2]) / 2, y:(bf.bb[1] + bf.bb[3]) / 2};
  t.ok(ruAt(24, bp).length && stop(ask(bp, bk, at(4, 5))).includes('borg'), 'Borgundfjorden 5. april: nei for alle');

  // Lofotfisket 1.3–14.4 (FOR-2025-12-19-2914)
  const midt = re => { const f = RU.L[1].f.find(f => re.test(f.a.navn)), b = f.bb; for (let i = 1; i < 20; i++) for (let j = 1; j < 20; j++){ const p = {x:b[0] + (b[2] - b[0]) * ((i * 7) % 20) / 20, y:b[1] + (b[3] - b[1]) * ((j * 7) % 20) / 20}; if (ruAt(1, p).length === 1 && ruAt(1, p)[0] === f) return p; } return null; };
  const moh = midt(/Moholmen/), val = midt(/Valberg/), lin = midt(/Linefelt utenfor Røst/), linH = midt(/Linefelt utenfor Henn/), sv4 = midt(/§4/), sv5 = midt(/§5/), sv6 = midt(/§6/);
  t.eq([[9, 59], [10, 0], [16, 59], [17, 0]].map(([h, m]) => stop(ask(moh, k15, at(3, 10, h, m), {sp:'hyse'})).includes('lofotv')), [true, false, false, true], '§ 7: felleshavet Moholmen er åpent for snurrevad fra kl. 10 til 17');
  t.eq([[2, 28], [3, 1], [4, 14], [4, 15]].map(([m, d]) => stop(ask(moh, k15, at(m, d, 8), {sp:'hyse'})).includes('lofotv')), [false, true, true, false], '§ 7 gjelder fra 1. mars til 14. april');
  t.ok(stop(ask(val, {...bk, len:11.5}, at(3, 10, 12))).includes('lofotv') && !stop(ask(val, bk, at(3, 10, 12))).length, 'Valberg kl. 12: bare snurrevad under 11 m');
  t.ok([lin, linH].every(p => { const r = ask(p, k15, at(3, 10, 12)); return it(r, 'lofotl') && !stop(r).length; }), '§§ 2 og 3: linefeltet uten line i sjøen varsler snurrevaden, men stopper den ikke');
  S.sets = [{id:'x', kind:'line', a:{x:lin.x - 0.2, y:lin.y}, b:{x:lin.x + 0.2, y:lin.y}, vid:S.cur}];
  t.ok(stop(ask(lin, k15, at(3, 10, 12))).includes('lofotl'), '… og stopper den når ei line står i feltet');
  t.ok(!stop(ask(linH, k15, at(3, 10, 12))).includes('lofotl') && !stop(ask(lin, k15, at(4, 15, 12))).includes('lofotl'), '… ikke i det andre linefeltet, og ikke etter 14. april');
  S.sets = [];
  t.ok([sv4, sv5, sv6].every(p => { const r = ask(p, k15, at(3, 10, 7)); return it(r, 'lofots') && !stop(r).length; }), '§§ 4–6: snurrevadfeltene er åpne hele dagen');
  // § 9: no fishing for cod 20–06 inside § 1's area
  const lof = find(67.8, 68.1, 13.2, 14.4, p => ruLok(p) === '00-48' && !insideFjord(p) && !ruAt(1, p).length);
  t.ok(!!lof, 'fant et sted på innersida av Lofoten, utenfor feltene');
  t.eq([[19, 59], [20, 0], [0, 30], [5, 59], [6, 0]].map(([h, m]) => stop(ask(lof, k15, at(3, 10, h, m))).includes('snvn')), [false, true, true, true, false], '§ 9: ikke direktefiske etter torsk kl. 20–06');
  t.ok(!stop(ask(lof, k15, at(3, 10, 22), {sp:'hyse'})).length && !stop(ask(lof, k15, at(4, 15, 22))).includes('snvn') && !stop(ask(skj, k15, at(3, 10, 22))).includes('snvn'), '… hyse går, det er over 15. april, og det gjelder ikke utenfor Lofoten');

  // nets and lines: the hours 10–17 only on the common grounds, their own line in the other fields, and nothing stopped
  const g = (p, gear) => rulesAt({p, H:at(3, 10, 12), len:10, gear, sp:null, hav:null});
  t.eq(['garn', 'line'].map(k => !!it(g(moh, k), 'lofot')), [true, true], 'garn og line i felleshavet: om bord fra kl. 10 til 17');
  t.eq([lin, linH, sv4, sv5, sv6].flatMap(p => ['garn', 'line'].map(k => !!it(g(p, k), 'lofot'))), Array(10).fill(false), '… ikke i linefeltene og snurrevadfeltene');
  t.eq([!!it(g(lin, 'garn'), 'lofotl'), !!it(g(lin, 'line'), 'lofotl'), !!it(g(sv4, 'garn'), 'lofots'), !!it(g(sv4, 'line'), 'lofots')], [true, false, true, true], '… der de får feltets egen regel (lina ingen i sitt eget felt)');
  t.eq([lin, linH, sv4, sv5, sv6, moh].flatMap(p => ['garn', 'line', 'juksa', 'teiner'].flatMap(k => stop(g(p, k)))), [], '… og ingen av dem stoppes');

  // § 41 and FOR-2025-12-19-2805 § 5: redfish and cod as bycatch
  t.ok(/30/.test((it(ask(skj, k15, at(9, 1), {sp:'uer'}), 'snvu') || {}).no) && /10/.test((it(ask(skj, k15, at(7, 1), {sp:'uer'}), 'snvu') || {}).no) && /10/.test((it(ask(skj, k21, at(9, 1), {sp:'uer'}), 'snvu') || {}).no), '§ 41: uer som bifangst, 10 %, og 30 % under 21 m fra 1. august');
  const ns = find(58.8, 59.6, 4.3, 5.2, p => !insideBaseline(p)), sk = find(57.9, 58.5, 8.6, 10, p => !insideBaseline(p) && !!it(rulesAt({p, H:okt, len:14, gear:'juksa', sp:null}), 'skag5'));
  t.ok(/8,5 %/.test((it(ask(ns, k15, okt), 'nsjo') || {}).no) && !/15 %/.test((it(ask(ns, k15, okt), 'nsjo') || {}).no), 'Nordsjøen: torsk høyst 8,5 % som bifangst med snurrevad');
  t.ok(/2,5 %/.test((it(ask(sk, k15, okt), 'skag5') || {}).no) && /5 %/.test((it(rulesAt({p:sk, H:okt, len:14, gear:'garn', sp:null}), 'skag5') || {}).no) && !/2,5/.test((it(rulesAt({p:sk, H:okt, len:14, gear:'garn', sp:null}), 'skag5') || {}).no), 'Skagerrak: 2,5 % med snurrevad, fortsatt 5 % med garn');
  t.ok(stop(ask(sk, k15, okt, {sp:'torsk'})).includes('skag'), 'Skagerrak: ikke fiske etter torsk');

  // the closed areas hold for the seine as for the other gear
  const mid = (id, i = 0) => { const f = RU.L[id].f[i], b = f.bb; for (let a = 1; a < 30; a++) for (let c = 1; c < 30; c++){ const p = {x:b[0] + (b[2] - b[0]) * a / 30, y:b[1] + (b[3] - b[1]) * c / 30}; if (ruAt(id, p).includes(f)) return p; } return null; };
  t.ok(stop(ask(mid(16), bk, at(2, 1))).includes('gyte'), 'gytefeltene for kysttorsk 1. februar: nei');
  t.ok(stop(ask(mid(19), k15, okt)).includes('opp19'), 'oppvekstområdene for torsk i oktober: nei');
  t.ok(stop(ask(mid(8), bk, okt)).includes('oslog'), 'Oslofjorden: nei');
  const hf = RU.L[9].f.findIndex(f => /andre redskaper enn/i.test(f.a.merknader || f.a.info || ''));
  t.ok(stop(ask(mid(9, hf), bk, okt)).includes('hf1'), 'fredningsområdene for hummer med bare håndredskap: nei');
  // a closed field that names the seine (Fiskeridirektoratet's layer 0 has none today, so one is put in)
  { const L0 = RU.L[0], f = {a:{navn:'Prøvefelt', type_text:'Snurrevad'}, P:RU.L[1].f[0].P, ls:[], pts:[], bb:RU.L[1].f[0].bb}; L0.f.push(f); const p = mid(0, L0.f.length - 1);
    t.eq([stop(ask(p, k15, okt)).includes('stengt'), stop(rulesAt({p, H:okt, len:14, gear:'garn'})).includes('stengt')], [true, false], 'et felt stengt for snurrevad stopper snurrevaden og ikke garnet'); L0.f.pop(); }
  // every reason of the seine has its text in both languages and its source, and a short label for the screen
  const RS = t.K.get('RU_SHORT'), seen = new Map();
  for (const p of [f0, skj, a50, a00, a07, a62, hb, moh, val, lin, sv4, ns, sk]) for (const b of [bk, k15, k21, b18]) for (const H of [okt, jan, at(3, 10, 8), at(3, 10, 22), at(5, 10)]) for (const sp of [null, 'torsk', 'hyse', 'uer', 'breiflabb']) for (const i of ask(p, b, H, {sp}).items) seen.set(i.k, i);
  t.eq([...seen.values()].filter(i => !i.no || !i.en || i.no === i.en || !i.ref || /undefined|NaN/.test(i.no + i.en)).map(i => i.k), [], 'alle grunnene (' + [...seen.keys()].length + ') har tekst på norsk og engelsk og en kilde');
  t.eq([...seen.keys()].filter(k => /^(snv|lofot)/.test(k) && !(RS[k] && RS[k][0] && RS[k][1])), [], '… og de nye har en kort tekst til skjermen');

  // the local regulations (§ 32 d gives way to them; tools/rules/lokal.py): a point in the fjord, one outside its line, and the boat that else may cast there
  const f17 = P(69.65, 17.2), LO = [['Mefjorden på Senja', P(69.56, 17.44), 'alt'], ['Lyngenfjorden', P(69.6, 20.3), 'alt'], ['Verrasundet', P(63.8771, 10.8592), 'alt'], ['Bremangerpollen', P(61.8275, 4.9288), 'alt'], ['Midtgulenfjorden', P(61.7284, 5.1752), 'alt']];
  for (const [n, p] of LO) for (const H of [okt, jan, at(7, 1)]) t.ok(stop(ask(p, bk, H)).includes('snvl') && stop(ask(p, k15, H)).includes('snvl') && !it(ask(p, bk, H), 'snvfd'), n + ': snurrevad er forbudt hele året, også for breisjarken');
  t.ok(!insideFjord(LO[3][1]) && LL(LO[3][1]).lat < 62, 'Bremangerpollen er sør for 62° N, der det ikke er fjordlinjer');
  t.ok(!it(ask(f17, bk, okt), 'snvl') && !it(ask(P(61.83, 4.80), bk, okt), 'snvl'), 'utenfor linja i Mefjorden og Bremangerpollen gjelder ikke de lokale forbudene');
  { const p = P(69.30, 19.38), s = (H, sp) => stop(ask(p, bk, H, {sp})).includes('snvl');
    t.eq([s(at(1, 31)), s(at(2, 1)), s(at(4, 30)), s(at(5, 1)), s(at(3, 1), 'hyse'), s(at(3, 1), 'sild')], [false, true, true, false, true, false], 'Balsfjorden: 1. februar–30. april, og ikke for sild'); }
  { const p = P(70.6, 28.35), s = (H, sp) => stop(ask(p, bk, H, {sp})).includes('snvl');
    t.eq([s(at(1, 31), 'torsk'), s(at(2, 1), 'torsk'), s(at(5, 31), 'torsk'), s(at(6, 1), 'torsk'), s(at(3, 1), 'hyse'), s(at(3, 1))], [false, true, true, false, false, true], 'Tanafjorden: ikke torsk med snurrevad 1. februar–31. mai, hyse går'); }
  { const p = P(70.2337, 21.454); t.eq([stop(ask(p, bk, okt, {sp:'torsk'})).includes('snvl'), stop(ask(p, bk, okt, {sp:'sei'})).includes('snvl')], [true, false], 'Frakkfjorden: torsk hele året'); }
  { const p = P(63.8096, 9.637), s = (m, d, h) => stop(ask(p, bk, at(m, d, h))).includes('snvl');
    t.eq([s(2, 14, 20), s(2, 15, 9), s(2, 15, 10), s(3, 14, 15), s(3, 14, 16), s(3, 15, 10), s(3, 15, 11), s(4, 30, 16), s(4, 30, 17), s(5, 1, 20)], [false, true, false, false, true, true, false, false, true, false], 'Valsfjorden: kl. 10–16 fra 15. februar og kl. 11–17 fra 15. mars'); }
  // Nordland: no seine 18-08 from 1 October to 30 April inside the baseline, but in the Lofoten fishery's own area its own hours hold
  { const p = P(68.05, 15.2), s = (m, d, h, q = p) => stop(ask(q, bk, at(m, d, h))).includes('snvnl');
    t.ok(insideBaseline(p), 'Vestfjorden innenfor grunnlinja');
    t.eq([s(9, 30, 20), s(10, 1, 17), s(10, 1, 18), s(1, 10, 7), s(1, 10, 8), s(4, 30, 19), s(5, 1, 19)], [false, false, true, true, false, true, false], 'Nordland: nattforbudet kl. 18–08 fra 1. oktober til 30. april');
    const l = find(67.95, 68.2, 13.5, 14.8, q => ruLok(q) === '00-48' && insideBaseline(q)); t.ok(l, 'fant et sted innenfor grunnlinja i lokasjon 00–48'); if (l) t.eq([s(2, 20, 19, l), s(3, 10, 19, l), s(4, 20, 19, l)], [true, false, true], 'under Lofotfisket gjelder dets egne tider der');
    t.ok(!s(1, 10, 20, P(69.3, 17.9)) && !s(1, 10, 20, P(64.8, 11.0)) && !s(1, 10, 20, find(67.2, 67.6, 11.2, 12.2, q => !insideBaseline(q))), 'ikke i Troms, ikke i Trøndelag og ikke utenfor grunnlinja'); }
  // the closed fields of the layer that are shut for cod trawl and seine (J-204-2026 and others, small fish): the seine is stopped, the other gears are not told
  { const p = P(68.32, 11.5), k = gear => rulesAt({p, H:okt, len:21, wid:6.5, rom:90, gear, sp:null}).items.filter(i => i.k === 'stengt').map(i => i.v + (i.block ? '!' : ''));
    t.eq([k('snurrevad'), k('line'), k('garn'), k('juksa'), k(null)], [['no!'], [], [], [], []], 'Røstbanken er stengt for snurrevad, og bare snurrevad får beskjeden'); }
  { const all = RU.lokal || []; t.ok(all.length === 72 && all.every(a => a.P.length && a.f && a.n), 'alle 72 områdene er med (' + all.length + ')');
    for (const g of ['juksa', 'line', 'garn', 'teiner', null]) t.ok(!LO.some(([, p]) => rulesAt({p, H:jan, len:10.99, gear:g, sp:null}).items.some(i => /^snvn?l$/.test(i.k))), 'de lokale snurrevadforbudene står ikke for ' + (g || 'uten redskap')); }
  { const W = [LO[0][1], P(69.30, 19.38), P(70.6, 28.35), P(70.2337, 21.454), P(63.8096, 9.637), P(68.05, 15.2)].flatMap(p => ask(p, bk, at(3, 1, 20)).items.filter(i => /^snvn?l$/.test(i.k)));
    t.ok(W.length >= 6 && W.every(i => i.no && i.en && i.no !== i.en && i.ref && /^https:\/\/lovdata\.no\//.test(i.url) && !/undefined|NaN/.test(i.no + i.en)), 'hvert lokalt forbud har tekst på norsk og engelsk, hjemmel og lenke', W.map(i => i.no + ' | ' + i.en)); }

  // ---- the ring (core/10g-snurrevad.js), on a flat sea 100 m deep that the test shapes: the unit tests have no chart
  const {snvRing, snvPlace, snvCheck, snvRopeMax, gridScale, kmTrue, dist, SNV, PEERGEAR, NPCGEAR} = t.K;
  let land = () => false, dyp = () => 100, inne = true;
  t.K.set('isLand', p => land(p)); t.K.set('depthF', p => dyp(p)); t.K.set('mapReadyAt', () => inne);
  t.K.set('legClear', (a, b) => { for (let i = 0; i <= 20; i++) if (land({x:a.x + (b.x - a.x) * i / 20, y:a.y + (b.y - a.y) * i / 20})) return false; return true; });
  const hav = {x:780, y:330}, q15 = {H:okt, ...k15, sp:null, hav:null}, qB = {...q15, ...bk}, q21 = {...q15, ...k21}, why = (r, q) => snvCheck(r, q).map(w => w.k);
  t.ok(blNm(hav) > 10, 'ringene prøves på åpent hav vest for Senja');
  for (const [rope, net] of [[1.98, 0.12], [1.1, 0.12], [0.88, 0.09]]){ const r = snvRing(hav, 0.7, rope); let c = 0; r.pts.forEach((p, i) => { c += kmTrue(p, r.pts[(i + 1) % r.pts.length]); });
    t.near(c, 2 * rope + net, 0.01, 'ringen med ' + Math.round(rope * 1000) + ' m tau er to tau og ei not rundt (km)');
    t.ok(dist(r.pts[0], hav) < 1e-9 && r.pts.every((p, i) => dist(p, r.pts[(i + 1) % r.pts.length]) < 0.06), '… den begynner ved bøya og prøves minst hver 60. meter'); }
  { const r = snvRing(hav, 0, 1.98), a = r.pts[1]; t.ok(a.y < hav.y && r.c.x > hav.x && Math.abs(r.c.y - hav.y) < 1e-9, 'kurs nord: tauet går nordover og ringen ligger om styrbord'); }
  t.eq(why(snvPlace(hav, 0, q15), q15), [], 'flat bunn på 100 m: 15-meteren kan kaste');
  // the rope follows the boat and the place
  const inni = find(67.9, 68.05, 13.9, 14.5, p => ruLok(p) === '00-48'), utenfor = find(67.3, 67.5, 12.6, 13.2, p => ruLok(p) === '00-04');
  t.ok(inni && utenfor, 'fant steder innenfor og utenfor linja fra Lofotodden til Landegode fyr');
  t.eq([snvRopeMax(hav, q15), snvRopeMax(hav, qB), snvRopeMax(f0, qB)], [1.98, 0.88, 0.88], 'tau på hver side: 1 980 m for 15-meteren, 880 m for båten under 11 m');
  t.eq([at(2, 28), at(3, 1), at(4, 14), at(4, 15)].map(H => snvRopeMax(inni, {...q15, H})), [1.98, 1.1, 1.1, 1.98], '§ 9: fem kveiler (1 100 m) på innersida av Lofoten 1.3–14.4');
  t.eq(snvRopeMax(utenfor, {...q15, H:at(3, 10)}), 1.98, '… og ikke utenfor linja');
  { const H = at(3, 10), q = {...q15, H}, a = P(67 + 49.61 / 60, 12 + 49.25 / 60), b = P(67.4481, 14.3808), L = dist(a, b), u = {x:(b.x - a.x) / L, y:(b.y - a.y) / L}, rs = [];
    for (let km = 4; km < 40; km += 4) for (const s of [0.3, -0.3]) for (let i = 0; i < 8; i++){ const n = {x:a.x + u.x * km + u.y * s, y:a.y + u.y * km - u.x * s}; if (snvRopeMax(n, q) !== 1.98) continue; const full = snvRing(n, i * Math.PI / 4, 1.98); if (full.pts.some(p => snvRopeMax(p, q) === 1.1)) rs.push([full, snvPlace(n, i * Math.PI / 4, q)]); }
    t.ok(rs.length > 5 && rs.every(([full, r]) => r.rope === 1.1 && why(full, q).includes('tau')), 'en ring som begynner utenfor linja og går over den (' + rs.length + ' prøvd), får det korte tauet, og det lange får nei'); }
  // land, depth and slope anywhere along the rope and over the ground it sweeps, not only where the boat lies
  const R0 = snvPlace(hav, 0.4, q15), bort = R0.pts[Math.floor(R0.pts.length / 2)], spot = (c, r) => p => Math.hypot(p.x - c.x, p.y - c.y) < r;
  land = spot(bort, 0.03); t.eq(why(R0, q15), ['land'], 'et skjær under tauet på den andre sida av ringen: nei');
  { const a = R0.pts[10], b = R0.pts[11]; land = spot({x:(a.x + b.x) / 2, y:(a.y + b.y) / 2}, 0.01); t.eq(why(R0, q15), ['land'], 'et skjær mellom to av punktene på tauet: nei'); }
  land = spot(R0.c, 0.08); t.eq(why(R0, q15), ['land'], 'et skjær midt inne i ringen: nei, tauene dras over det');
  land = spot({x:R0.c.x + 2 * (hav.x - R0.c.x), y:R0.c.y + 2 * (hav.y - R0.c.y)}, 0.3); t.eq(why(R0, q15), [], 'land utenfor ringen er greit');
  land = () => false;
  dyp = p => spot(bort, 0.12)(p) ? 12 : 30; t.eq(why(R0, q15), ['grunt'], 'en grunne på 12 m under tauet: for grunt');
  dyp = () => 15; t.eq(why(R0, q15), [], '15 m er nok');
  dyp = () => 700; t.eq([why(R0, q15), why(snvPlace(hav, 0.4, qB), qB)], [[], ['dypt']], '700 m: greit med 1 980 m tau, for dypt med 880 m');
  const skra = (k, u) => p => 300 + (p.x - hav.x) * 1000 * k * Math.cos(u) + (p.y - hav.y) * 1000 * k * Math.sin(u);
  for (const u of [0, 0.8, 2.2]){ dyp = skra(0.2, u); const lite = why(snvPlace(hav, 0, qB), qB).includes('bratt'); dyp = skra(0.3, u); t.eq([lite, why(snvPlace(hav, 0, qB), qB).includes('bratt')], [false, true], 'helning 0,20 er greit og 0,30 for bratt (retning ' + u + ')'); }
  dyp = () => 100;
  inne = false; t.eq(why(R0, q15), ['kart'], 'kartet er ikke lastet: et eget svar, ikke dypt vann'); inne = true;
  // the rules along the rope: a start outside the line whose ring goes over it
  const over = (ok, bad, q, la0, la1, lo0, lo1) => { for (let la = la0; la <= la1; la += 0.01) for (let lo = lo0; lo <= lo1; lo += 0.02){ const p = P(la, lo); if (!ok(p)) continue; for (let i = 0; i < 8; i++){ const r = snvPlace(p, i * Math.PI / 4, q); if (r.pts.some(bad)) return r; } } return null; };
  const rf = over(p => !insideFjord(p) && !ruAt(6, p).length && insideBaseline(p), insideFjord, q15, 69.2, 69.8, 16, 18);
  t.ok(rf && !stop(ask(rf.p, k15, okt)).length && why(rf, q15).includes('snvf'), 'en ring som begynner utenfor fjordlinja og går inn over den: nei for 15-meteren');
  t.eq(rf && why(snvRing(rf.p, rf.h, 0.88), qB), [], '… og ja for breisjarken');
  const rg = over(p => !insideBaseline(p), p => insideBaseline(p) && !insideFjord(p), q21, 69.2, 69.9, 16, 18);
  t.ok(rg && !stop(ask(rg.p, k21, okt)).length && why(rg, q21).includes('j32b'), 'en ring som går inn over grunnlinja: nei for 21-meteren');
  // gear standing in the sea (§ 8): 0.2 nm from the ring, 0.5 nm off Røst in the season, whoever has it
  const garnVed = (r, nm) => { const k = (r.R + nm * NM * gridScale(r.c)) / r.R, u = {x:bortA(r).x - r.c.x, y:bortA(r).y - r.c.y}, m = {x:r.c.x + u.x * k, y:r.c.y + u.y * k}, L = Math.hypot(u.x, u.y); return {a:{x:m.x - u.y / L * 0.3, y:m.y + u.x / L * 0.3}, b:{x:m.x + u.y / L * 0.3, y:m.y - u.x / L * 0.3}}; };
  function bortA(r){ return r.pts[Math.floor(r.pts.length / 2)]; }
  for (const [n, put] of [['eget garn', s => { S.sets = s ? [{id:'y', kind:'garn', vid:S.cur, ...s}] : []; }], ['en annen spillers garn', s => { PEERGEAR.length = 0; if (s) PEERGEAR.push({k:'garn', ...s}); }], ['ei kystbåts line', s => { NPCGEAR.length = 0; if (s) NPCGEAR.push({k:'line', ...s}); }]]){
    put(garnVed(R0, 0.15)); const naer = why(R0, q15); put(garnVed(R0, 0.25)); const langt = why(R0, q15); put({a:R0.c, b:{x:R0.c.x + 0.1, y:R0.c.y}}); const inni2 = why(R0, q15); put(null);
    t.eq([naer, langt, inni2], [['redskap'], [], ['redskap']], n + ' 0,15 mil fra ringen: nei, 0,25 mil: ja, og inne i ringen: nei'); }
  S.sets = [{id:'z', kind:'garn', vid:S.cur, lost:1, ...garnVed(R0, 0.1)}]; t.eq(why(R0, q15), [], 'tapt redskap er ikke kjent og stopper ikke'); S.sets = [];
  { const p = find(67.2, 67.6, 11.2, 12.2, p => ruLok(p) === '00-03' && !ruAt(1, p).length && !insideBaseline(p)), H = at(3, 10), qR = {...q15, H, sp:'hyse'}, r = snvPlace(p, 0.4, qR), S1 = (nm, q) => { S.sets = [{id:'w', kind:'garn', vid:S.cur, ...garnVed(r, nm)}]; const w = why(r, q); S.sets = []; return w.includes('redskap'); };
    t.eq([S1(0.3, qR), S1(0.45, qR), S1(0.55, qR), S1(0.3, {...qR, H:okt})], [true, true, false, false], '§ 8: 0,5 nautiske mil i lokasjon 00–03 under Lofotfisket, 0,2 ellers'); }
  // every reason of the ring says why in both languages
  land = spot(bort, 0.03); const W = [...snvCheck(R0, q15)]; land = () => false; dyp = p => spot(bort, 0.12)(p) ? 5 : 900; W.push(...snvCheck(R0, q15)); dyp = () => 100; S.sets = [{id:'v', kind:'garn', vid:S.cur, ...garnVed(R0, 0.1)}]; W.push(...snvCheck(R0, q15)); S.sets = []; W.push(...snvCheck(rf, q15)); inne = false; W.push(...snvCheck(R0, q15)); inne = true;
  t.eq([[...new Set(W.map(w => w.k))].sort().join(' '), W.filter(w => !w.no || !w.en || w.no === w.en || !w.p || /undefined|NaN/.test(w.no + w.en)).length], ['bratt dypt grunt kart land redskap snvf', 0], 'hver grunn har tekst på norsk og engelsk og stedet på ringen');

  // ---- THE CAST (SN2, steg 279): the same flat sea, 100 m deep, minute by minute as fish() steps it (snvMinute)
  const {snvStart, snvMay, snvMinute, snvAbort, snvLeft, snvMin, snvBoat, snvCatch, snvSkill, snvStill, snvRetain, snvPts, snvKastRing, SNK, SPECIES, STK, stockIdx, applyVessel, holdTotal, holdLoad, capHold, stabPull, workCtx, gridGamma} = t.K, G = n => t.K.get(n);
  const HAV = {x:780, y:330}, MAR = at(3, 12, 8) * 60, OKT = at(10, 5, 8) * 60, STOCK = Array.from({length:STK.h * STK.w}, () => 1);
  // a crew of n with even skills, aboard and awake
  const folk = (n, garn = 3) => Array.from({length:n}, () => { const c = t.K.genCrew(); Object.assign(c, {off:false, bi:false, morale:60, fatigue:0, traits:[]}); Object.assign(c.attr, {erf:3, styrke:3, sjo:3}); Object.assign(c.gear, {juksa:3, garn, line:3, teiner:3}); return c; });
  // your boat of a type on the ground at p, ready to cast
  const klar = (type, n, tt, p = HAV) => { t.K.set('S', newState()); const s = G('S'), b = s.boat; s.t = tt; s.lang = 'no'; s.tut = 0; s.energy = 100; b.type = type; applyVessel(); b.port = null; b.status = 'idle'; b.pos = {...p}; b.heading = 0.4; b.anch = null; s.crew = folk(n); s.hold = []; s.stock = STOCK.slice(); s.sets = []; s.plan = null; s.marks = s.marks || []; return s; };
  globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ',');   // (the UI's, ui/02-format-state.js; its own always: plandogn, plantrott and planagnbehov leave String there, and «0,5» was then «0.5», red or green by which files ran before)
  t.K.set('mapSimAt', () => false); t.K.set('windAt', () => 5);   // (a calm day: the sea asks the chart)
  const min = s => { s.t++; snvMinute(s.t / 60, 5, 0.5); };
  const kjor = (s, max = 2000, each) => { let n = 0; while (s.boat.kast && n < max){ min(s); n++; if (each) each(s.boat.kast, n); } return n; };
  // Math.random in the core is the test's own copy: a row of draws, or a steady one
  const M0 = Math.random; let rnd = 1; const frø = n => { rnd = n; }, tilf = () => { rnd = (rnd * 16807) % 2147483647; return rnd / 2147483647; };
  const uten = (bom, hull, fn) => { const a = [SNK.bom, SNK.hull]; SNK.bom = bom; SNK.hull = hull; try { return fn(); } finally { [SNK.bom, SNK.hull] = a; } };
  Math.random = tilf;
  try {
  t.eq([snvBoat('breisjark'), snvBoat('kyst15'), snvBoat('kyst21')], [{len:10.99, wid:4.2, rom:19}, {len:14.99, wid:6.6, rom:45}, {len:21, wid:7.2, rom:90}], 'spørsmålet til reglene bygges av båten: lengde, bredde og lasterom');
  // the Danish seiner built for it (steg 285a, 23.12.2026): she alone has the field that takes the seine; the rules ask of her as of a
  // 14.99 m boat with a 45 m3 hold (never inside the fjord lines); she is locked, and nothing for lines, nets or pots is sold to her
  { const {VESSELS:VV, equipFits, EQUIP} = t.K, no = ['linehaler', 'garnhaler', 'teinehaler', 'linesetter', 'garnrenne', 'krabbekar', 'linehalerLv', 'garnhalerLv', 'teinehalerLv', 'linesetterLv'];
    t.eq(Object.keys(VV).filter(k => VV[k].seine), ['snurrevad11', 'snurrevad15'], 'bare de to snurrevadbåtene har seine: ingen båt som fantes fra før, kan ta snurrevaden');
    t.eq(snvBoat('snurrevad15'), {len:14.99, wid:6.55, rom:45}, 'snurrevadbåten: under 15 m, for bred og for stort rom til å kaste innenfor fjordlinjene');
    t.eq(snvBoat('snurrevad11'), {len:10.99, wid:4.35, rom:18}, 'den lille: under 11 m lang, under 4,5 m bred og lasterom under 20 m³');
    for (const v of ['snurrevad11', 'snurrevad15']){
      t.eq([VV[v].lock, VV[v].rigs, VV[v].haulers], [true, ['juksa'], []], v + ' er låst til steg 283, rigges bare for juksa ved siden av, og ingen haler passer henne');
      t.eq(no.filter(k => !EQUIP[k]).concat(no.filter(k => equipFits(k, v))), [], 'ingenting til line, garn eller teiner passer ' + v); }
    // (fit.forRig on the line's and the nets' gear: every boat that had them and is rigged for them keeps them)
    const rg = {linehaler:'line', garnhaler:'garn', linesetter:'line', garnrenne:'garn'};
    t.eq(Object.keys(VV).flatMap(k => Object.keys(rg).filter(q => { const V = VV[k], f = EQUIP[q].fit || {}; return (V.rigs || []).includes(rg[q]) && !(f.minLen && V.len < f.minLen) && !(f.coast && V.cls === 'hav') && !equipFits(q, k); }).map(q => k + ':' + q)), [], 'alle båter som rigges for line eller garn, får fortsatt kjøpe halerne, setteren og renna');
    // (a hauler aboard from before is not taken off by it: potsUnfit clears a boat only of what belongs to the pots)
    { const s0 = t.K.get('S'), yard = PORTS.find(p => t.K.portServices(p, 'kai').verft), ut = [];
      for (const [v, q] of [['trebat', 'garnhaler'], ['skiff', 'garnhaler'], ['autoliner', 'garnhaler'], ['snokrabbe', 'linehaler']]){ const S1 = newState(); t.K.set('S', S1); S1.boat.type = v; t.K.applyVessel(); S1.boat.status = 'port'; S1.boat.port = yard.id; S1.equip = {[q]:true}; const k0 = S1.cash; t.K.potsUnfit(); if (!S1.equip[q] || !(k0 >= 0) || S1.cash !== k0) ut.push(v + ':' + q); }
      t.K.set('S', s0); if (s0) t.K.applyVessel(); t.eq(ut, [], 'en haler som står om bord fra før, blir stående ved verftet'); }
    // (under 11 m two are enough, SNK.crew)
    for (const [k, n] of [['snurrevad11', 0], ['snurrevad11', 1], ['snurrevad15', 1], ['snurrevad15', 2]]){ const min = k === 'snurrevad11' ? 1 : 2; t.eq((() => { klar(k, n, OKT); const r = snvStart(0.4); return r ? r.k : null; })(), n < min ? 'folk' : null, k + ' med ' + (n + 1) + ' om bord: ' + (n < min ? 'for få til å kaste' : 'kan kaste')); }
    // where the small one may shoot her whole ring in the fjord, the 14.99 m one is refused by the fjord lines (steg 285b), south, middle and north
    for (const [n, la0, la1, lo0, lo1] of [['Storfjorden på Sunnmøre', 62.35, 62.5, 6.4, 6.9], ['Trondheimsfjorden', 63.5, 63.8, 10.2, 11], ['Tanafjorden', 70.5, 70.8, 28.2, 28.5]]){
      const q = {...snvBoat('snurrevad11'), H:OKT}, k = {...snvBoat('snurrevad15'), H:OKT}; let hit = null;
      find(la0, la1, lo0, lo1, p => { if (!insideFjord(p)) return false; for (let h = 0; h < 4 && !hit; h++) if (!snvMay(snvPlace(p, h * Math.PI / 4, q), q).length) hit = {p, h:h * Math.PI / 4}; return !!hit; });
      t.ok(!!hit, n + ': snurrevadbåten på 10,99 m får kaste innenfor fjordlinjene'); if (hit) t.ok(snvMay(snvPlace(hit.p, hit.h, k), k).some(r => r.k === 'snvf'), n + ': 14,99-meteren får nei på samme sted på grunn av fjordlinja'); } }
  // the parts in their order, the time, and where she is
  { frø(11); const s = klar('kyst15', 3, OKT), b = s.boat, seen = [], w = uten(0, 0, () => { const r = snvStart(0.4); if (r) return r; const R = snvKastRing(b.kast); let mid = 0, av = 0; const n = kjor(s, 2000, k => { if (!k) return; if (seen[seen.length - 1] !== k.st) seen.push(k.st); if (k.st === 'not') mid = dist(b.pos, HAV); if (k.st === 'hiv') av = Math.max(av, dist(b.pos, HAV)); }); return {n, mid, av, R:R.R}; });
    t.eq(seen, ['tau', 'not', 'tau2', 'hiv', 'sekk'], 'kastet går gjennom tauet, nota, det andre tauet, hivingen og sekken');
    t.near(w.mid / (2 * w.R), 1, 0.05, 'nota settes på den andre sida av ringen');
    t.ok(w.av < 1e-6, 'hun hiver ved bøya der hun begynte');
    t.ok(Object.values(s.rec || {}).length > 1 && Object.values(s.rec).every(r => r.how === 'snurrevad'), 'rekordfisken fra kastet står som tatt med snurrevad');
    t.ok(w.n >= 75 && w.n <= 140 && b.kast === null && b.kastL && b.kastL.min === w.n, '15-meteren er ferdig etter ' + w.n + ' minutter (sluttsedlene har 75–115 for de vanlige kastene), og kastet er borte');
    t.ok(b.kastL.kg > 0 && Math.abs(holdTotal() - b.kastL.kg) < 2, 'fangsten er om bord: ' + b.kastL.kg + ' kg'); t.ok(b.status === 'fishing' && b.fishUntil === s.t && !b.gop, 'hun er ferdig med fisket når sekken er tømt, uten noe redskap i b.gop'); }
  { const tid = (type, kg) => { const k = {st:'tau', f:0, rope:type === 'breisjark' ? 0.88 : 1.98, d:100, tot:kg}; return snvLeft(k); };
    t.near(tid('kyst21', 1300), 94, 8, 'et vanlig kast på 1 300 kg (loggbøkene: median 95 minutter)'); t.near(tid('kyst21', 16000), 128, 12, '16 tonn (loggbøkene: 128)'); t.ok(tid('breisjark', 600) < 55, 'breisjarken med 880 m tau bruker ' + Math.round(tid('breisjark', 600)) + ' minutter'); }
  // the take: the sea loses what came up, aboard and dead, spread over the cells under the ring, and nothing else
  for (const [type, n, T0] of [['kyst21', 4, MAR], ['breisjark', 2, OKT]]) for (const f of [3, 5]) { frø(f); const s = klar(type, n, T0), b = s.boat, r = uten(0, 0, () => { const no = snvStart(0.4); if (no) return no; const R = snvKastRing(b.kast), c = new Set(snvPts(R).map(p => stockIdx(p))); kjor(s); return {R, c}; });
    let tatt = 0; const ruter = []; for (const k in s.stock) if (s.stock[k] < 1){ tatt += (1 - s.stock[k]) * STK.K; ruter.push(+k); } if (s.bstk) for (const k in s.bstk) if (s.bstk[k] < 1) tatt += (1 - s.bstk[k]) * STK.K * 0.4;
    t.ok(b.kastL && Math.abs(tatt - b.kastL.kg - b.kastL.left) < 2 + 0.002 * tatt, type + ': bestanden tapte ' + Math.round(tatt) + ' kg, om bord ' + (b.kastL || {}).kg + ' og død i sjøen ' + (b.kastL || {}).left);
    t.ok(ruter.length >= 1 && ruter.length <= 9 && (!r.c || [...r.c].every(k => s.stock[k] < 1)), '… fordelt på ' + ruter.length + ' ruter under ringen'); }
  // where the fish stand tight, more is taken: half the ring over an empty sea gives half the catch and takes nothing there
  { const s = klar('kyst21', 4, OKT), R = snvPlace(HAV, 0, {...q21, H:OKT / 60}), full = snvCatch(R, OKT / 60, {len:21, skill:1, z:0, day:false}); land = p => p.x > R.c.x + 0.01; const halv = snvCatch(R, OKT / 60, {len:21, skill:1, z:0, day:false}); land = () => false;
    const P1 = snvPts(R), sum = o => Object.values(o.kg).reduce((a, x) => a + x, 0); t.ok(P1.length === 13 && sum(halv) / sum(full) > 0.45 && sum(halv) / sum(full) < 0.8, 'fangsten er fra hele ringen (' + Math.round(sum(halv) / sum(full) * 100) + ' % når 5 av 13 punkter er tomme)');
    t.ok(P1.every((p, i) => p.x <= R.c.x + 0.01 || halv.w.torsk[i] === 0) && Math.abs(halv.w.torsk.reduce((a, x) => a + x, 0) - 1) < 1e-9, '… og uttaket tas der fisken står'); }
  // a boat under 11 m takes little saithe for her ring, and south of 64° N all the boats take less than the density says
  { klar('kyst21', 4, OKT); const R = snvPlace(HAV, 0, {...q21, H:OKT / 60}), k = (len, ring = R) => snvCatch(ring, OKT / 60, {len, skill:1, z:0, day:false}).kg, L = k(10.99), S = k(11.01), sd = SNK.sd[0], u = Math.exp(-(SNK.liten.sd ** 2 - 1) * sd * sd / 2);
    t.ok(Math.abs(L.torsk / S.torsk / u - SNK.liten.torsk) < 0.02 && Math.abs(L.sei / S.sei / u - SNK.liten.sei) < 0.02, 'under 11 meter: ' + fmt(L.torsk / S.torsk / u, 2) + ' ganger torsken og ' + fmt(L.sei / S.sei / u, 2) + ' ganger seien for samme ring');
    const S0 = {...SNK.sor}, sor = p => { const g = snvPlace(p, 0, {...q21, H:OKT / 60}), a = k(21, g).torsk; SNK.sor = {}; const c = k(21, g).torsk; SNK.sor = {...S0}; return a / c; }, a = sor(P(60.6, 3.6)), c = sor(HAV);
    t.ok(Math.abs(a - S0.torsk) < 1e-9 && Math.abs(c - 1) < 1e-9, 'sør for 64° tar kastet ' + Math.round(a * 100) + ' % av torsken tettheten gir, nord for 67° ' + Math.round(c * 100) + ' %'); }
  // a hold with little room: north of 62° the bag is no bigger than the room; nothing over it is taken from the sea. South of it the rest is dead
  for (const [n, p, dod] of [['nord for 62°', HAV, false], ['sør for 62°', P(60.6, 3.6), true]]){ frø(5); const s = klar('kyst15', 3, MAR, p), b = s.boat; s.hold = [{sp:'sei', cls:2, kg:1, n:1, bled:true, iced:true, hr:0, fresh:100, gut:true, hook:false}]; s.hold[0].kg = (capHold() - 1000) / holdLoad(); uten(0, 0, () => { const q = SNK.q.torsk; SNK.q.torsk = 400000; try { snvStart(0.4, {any:true}); kjor(s); } finally { SNK.q.torsk = q; } });
    let tatt = 0; for (const k in s.stock) if (s.stock[k] < 1) tatt += (1 - s.stock[k]) * STK.K;
    t.ok(b.kastL && holdLoad() <= capHold() + 20 && b.kastL.kg > 300 && (dod ? b.kastL.left > 1000 : b.kastL.left < 60) && Math.abs(tatt - b.kastL.kg - b.kastL.left) < 3 + 0.002 * tatt, n + ' med plass til ett tonn: ' + (b.kastL || {}).kg + ' kg om bord, ' + (b.kastL || {}).left + ' kg død i sjøen'); }
  // a lost cast and a hole in the bag
  { frø(7); let s = klar('kyst15', 3, OKT); uten(1, 0, () => { snvStart(0.4); kjor(s); }); t.ok(s.boat.kastL.why === 'bom' && !s.hold.length && Object.values(s.stock).every(x => x === 1), 'bomkast: ingen fisk, og ingenting er tatt av bestanden');
    s = klar('kyst15', 3, OKT); uten(0, 1, () => { snvStart(0.4); kjor(s); }); t.ok(s.boat.kastL.why === 'hull' && s.boat.kastL.left >= s.boat.kastL.kg * 0.9 - 1, 'hull i sekken: minst halvparten blir igjen død (' + s.boat.kastL.kg + ' om bord, ' + s.boat.kastL.left + ' tapt)'); }
  // broken off
  { frø(9); let s = klar('kyst15', 3, OKT); uten(0, 0, () => { snvStart(0.4); for (let i = 0; i < 50; i++) min(s); }); t.ok(s.boat.kast.st === 'hiv', 'etter 50 minutter hiver hun'); snvAbort('stop'); t.ok(s.boat.kast === null && !s.hold.length && Object.values(s.stock).every(x => x === 1) && s.boat.fishUntil === s.t, 'avbrutt under hivingen: ingen fisk, og ingenting er tatt');
    s = klar('kyst15', 3, MAR); uten(0, 0, () => { const q = SNK.q.torsk; SNK.q.torsk = 30000; try { snvStart(0.4); while (s.boat.kast.st !== 'sekk') min(s); for (let i = 0; i < 6; i++) min(s); } finally { SNK.q.torsk = q; } }); const k = s.boat.kast, om = k.kg; snvAbort('stop');
    t.ok(om > 0 && om < k.tot * 0.8 && Math.abs(holdTotal() - om) < 1 && s.boat.kast === null && /ble igjen i sjøen/.test(s.log[s.log.length - 1].no), 'avbrutt med sekken ved siden: ' + Math.round(om) + ' kg er om bord, og resten blir igjen, sagt i loggen'); }
  // who it takes: two on the boat under 11 m, three on the others; one fewer during the cast ends it
  t.eq([['breisjark', 0], ['breisjark', 1], ['kyst15', 1], ['kyst15', 2], ['kyst21', 1], ['kyst21', 2]].map(([type, n]) => { klar(type, n, OKT); const r = snvStart(0.4); return r ? r.k : null; }), ['folk', null, 'folk', null, 'folk', null], 'mannskapet: minst to på breisjarken og tre på de større, du medregnet');
  { const s = klar('kyst15', 2, OKT); snvStart(0.4); for (let i = 0; i < 5; i++) min(s); s.crew[0].bunk = null; s.crew[0].off = 1; min(s); t.eq(s.boat.kast, null, 'er en for lite om bord, avbrytes kastet'); }
  // the hand with the seine begins at half of the nets' and is made once
  { const s = klar('kyst15', 3, OKT); s.crew[0].gear.garn = 5; s.crew[1].gear.garn = 1; snvStart(0.4); t.eq(s.crew.map(c => c.gear.snurrevad), [2.5, 1, 1.5], 'ferdigheten begynner på halve garnferdigheten til hver mann, aldri null'); s.crew[0].gear.snurrevad = 4; snvSkill(); t.eq(s.crew[0].gear.snurrevad, 4, '… og regnes ikke om igjen');
    const e = g => { for (const c of s.crew) c.gear.snurrevad = g; return snvSkill(); }; t.ok(Math.abs(e(3) - 1) < 1e-9 && e(5) > e(3) && e(1) < e(3) && e(1) >= 0.75, 'en dyktigere gjeng fisker bedre: ' + [1, 3, 5].map(g => e(g).toFixed(2)).join(' ')); }
  // cold and tired hands slow the winch, and more hands than it needs do not speed it
  { const m = f => { frø(3); const s = klar('kyst15', 5, OKT); f(s); uten(0, 0, () => snvStart(0.4)); s.boat.kast.st = 'hiv'; s.boat.kast.f = 0; let n = 0; while (s.boat.kast && s.boat.kast.st === 'hiv' && n < 900){ min(s); n++; } return n; }, a = m(() => {}), kald = (() => { const c0 = G('coldPen'); t.K.set('coldPen', () => 0.25); try { return m(() => {}); } finally { t.K.set('coldPen', c0); } })(), b1 = m(s => { for (const c of s.crew) c.fatigue = 90; s.energy = 8; }); t.ok(b1 > a * 1.1 && a >= snvMin({rope:1.98, d:100}, 'hiv') - 1, 'et slitent mannskap hiver tregere (' + a + ' mot ' + b1 + ' minutter), og ingen hiver fortere enn vinsjen'); t.near(kald / a, 1.25, 0.05, 'kalde hender også (' + kald + ' minutter)'); }
  // the hours: a cast that would end inside the ban is not begun, one begun in time is
  { const lof2 = find(67.8, 68.1, 13.2, 14.4, p => ruLok(p) === '00-48' && !insideFjord(p) && !ruAt(1, p).length && snvPlace(p, 0, {H:at(3, 10), ...k15}).pts.every(q => ruLok(q) === '00-48' && !ruAt(1, q).length && !insideFjord(q)));
    t.eq([[16, 0], [18, 30], [19, 30], [20, 30], [4, 40], [6, 5]].map(([h, m]) => { klar('kyst15', 3, at(3, 10, h, m) * 60, lof2); const r = snvStart(0); return r ? r.k : null; }), [null, null, 'snvn', 'snvn', 'snvn', null], 'Lofoten i sesongen: et kast som ikke er oppe før kl. 20, settes ikke, og ingen settes før kl. 6'); }
  // the mesh lets the small go; a big fish is kept
  t.ok(snvRetain('torsk', 0.4) < 0.1 && snvRetain('torsk', 4) > 0.9 && snvRetain('hyse', 0.3) < 0.15 && snvRetain('hyse', 2) > 0.9, '130 mm kvadratmasker slipper den minste torsken og hysa ut');
  // no bias: the kilos aboard are the kilos in the bag, whatever the size of the fish, and a big bag is landed in the same time by the machine
  { frø(21); const s = klar('kyst21', 4, MAR); uten(0, 0, () => { const q = SNK.q.torsk; SNK.q.torsk = 600000; try { snvStart(0.4); kjor(s); } finally { SNK.q.torsk = q; } }); const L = s.boat.kastL, n = s.hold.reduce((a, x) => a + x.n, 0);
    t.ok(L.kg > 12000 && s.hold.reduce((a, x) => a + (x.sp === 'torsk' ? x.kg : 0), 0) / s.hold.reduce((a, x) => a + (x.sp === 'torsk' ? x.n : 0), 0) > 2 && n > 1000, 'et stort kast (' + L.kg + ' kg, ' + n + ' fisk): vekt og antall henger sammen'); t.ok(s.hold.every(x => x.kg > 0 && x.n > 0 && x.hook === false), '… og er ikke krokfanget'); }
  // the state on deck, the pull on the boat, and what goes on with her
  { const s = klar('kyst15', 3, OKT), b = s.boat; uten(0, 0, () => snvStart(0.4)); const c1 = workCtx(); while (b.kast.st !== 'hiv') min(s); for (let i = 0; i < 20; i++) min(s); const c2 = workCtx(), drag = stabPull(b); while (b.kast.st !== 'sekk') min(s); const c3 = workCtx();
    t.eq([c1.haling, c1.gk, c1.fiske, c2.haling, !!c2.blogg, !!c3.blogg], [true, 'snurrevad', false, true, false, true], 'mannskapet står ved vinsjen, ingen jukser, og de bløgger når sekken tømmes'); t.ok(drag > 100 && drag <= 450, 'tauene drar i hekken mens hun hiver (' + Math.round(drag) + ' kg)');
    t.ok(snvStill(b), 'hun er ved kastet sitt'); b.pos = {x:HAV.x + 20, y:HAV.y}; t.ok(!snvStill(b), '… og ikke når hun er slept eller seilt vekk'); b.pos = {...HAV}; b.status = 'sailing'; t.ok(!snvStill(b), '… eller seiler'); }
  // saved in the middle: the cast is plain JSON and goes on from where it was
  { const ende = (split, f) => { frø(f); const s = klar('kyst21', 3, OKT); uten(0, 0, () => { snvStart(0.4); for (let i = 0; i < split && s.boat.kast; i++) min(s); }); if (split && s.boat.kast){ const j = JSON.stringify(s); t.K.set('S', JSON.parse(j)); applyVessel(); } const s2 = G('S'); uten(0, 0, () => kjor(s2)); return [s2.boat.kastL.min, s2.boat.kastL.kg, s2.boat.kastL.left]; };
    t.eq([20, 60, 88].map(n => ende(n, 77)), [0, 0, 0].map(() => ende(0, 77)), 'lagret midt i kastet og åpnet igjen: samme minutt og samme fangst'); }
  // with your own hands alone the cast needs no page: the state holds no functions, no NaN, and is small
  { const s = klar('kyst15', 3, OKT); uten(0, 0, () => snvStart(0.4)); let max = 0, nan = false; kjor(s, 2000, k => { if (k){ const j = JSON.stringify(k); max = Math.max(max, j.length); if (/null/.test(j.replace('"why":null', ''))) nan = true; } }); t.ok(max < 700 && !nan, 'kastet er lite i lagringen (' + max + ' tegn) og uten hull'); }
  // ---- the cast in the game's own minute (05-vessels.js step, vesselStep, fish): the way the clock runs it, the game open or closed
  { const nm = ['isLand', 'groundCheck', 'hsParts', 'hsAt', 'hullMinute', 'depthNav', 'coastDist', 'curBoat', 'hourly', 'achMinute'], keep = nm.map(k => [k, G(k)]), {step, endFishing, lottFishery, lottM} = t.K;
    const rolig = {isLand:() => false, groundCheck:() => null, hsParts:() => ({w:0.4, tp:3, dir:270, sw:0.2, swTp:8, swDir:270}), hsAt:() => 0.5, hullMinute:() => {}, depthNav:() => 100, coastDist:() => 30, curBoat:() => ({tx:0, ty:0}), hourly:() => {}, achMinute:() => {}}; for (const k in rolig) t.K.set(k, rolig[k]);
    const start = (type, n, f = 11) => { frø(f); const s = klar(type, n, OKT); s.fleet = null; s.boat.fuel = 500; t.K.ensureFleet(); uten(0, 0, () => snvStart(0.4)); return s; }, gaa = (s, n, stop = () => false) => { let i = 0; uten(0, 0, () => { for (; i < n && !stop(s); i++) step(); }); return i; };
    try {
      { const s = start('kyst15', 3), b = s.boat, st = new Set(); const n = gaa(s, 400, x => { if (x.boat.kast) st.add(x.boat.kast.st); return !x.boat.kast; });
        t.ok([...st].join(' ') === 'tau not tau2 hiv sekk' && n >= 75 && n <= 140 && b.kastL && b.kastL.min === n, 'klokka i spillet driver kastet til det er ferdig: ' + n + ' minutter');
        t.ok(b.kastL.kg > 0 && Math.abs(holdTotal() - b.kastL.kg) < 2, '… og bare kastets fisk er om bord, ingen fra juksa: ' + b.kastL.kg + ' kg'); step(); t.eq([b.status, !!b.kast, b.fishUntil], ['idle', false, null], '… og minuttet etter ligger hun stille på feltet'); }
      { const kar = start('kyst15', 3); const n0 = gaa(kar, 400, x => !x.boat.kast); const s = start('kyst15', 3); s.boat.deckStop = true; const n = gaa(s, 400, x => !x.boat.kast); t.ok(Math.abs(n - n0) <= 2, 'et fullt bløggekar stopper ikke hivingen (' + n + ' mot ' + n0 + ' minutter)'); }
      { const s = start('kyst15', 3), b = s.boat; gaa(s, 50); for (const c of s.crew) c.fatigue = 97; const inn = s.crew.some(c => c.bunk); s.crew[0].bunk = 'auto'; step(); t.ok(!inn && !s.crew.some(c => c.bunk), 'ingen går til køys mens kastet er i sjøen'); t.ok(b.kast && b.kast.st === 'hiv', '… og hivingen går videre'); }
      { const s = start('kyst15', 3), b = s.boat; gaa(s, 30); endFishing('done'); t.ok(!b.kast && b.status === 'idle' && holdTotal() === 0, 'fisket stoppes av spilleren midt i kastet: kastet er borte, og ingenting er om bord'); }
      { const s = start('kyst15', 3), b = s.boat; gaa(s, 30); b.status = 'idle'; step(); t.ok(!b.kast && s.log.some(x => /Kastet er avbrutt/.test(x.no)), 'er hun ikke ved kastet lenger, er det slutt minuttet etter, og dekksdagboka sier det'); }
      { const s = start('kyst15', 3), b = s.boat; gaa(s, 400, x => !x.boat.kast); t.eq([lottFishery(b), lottM(4, 14.99, lottFishery(b))], ['garn', lottM(4, 14.99, 'garn')], 'lotten etter en tur med snurrevad: tabellen for garn til 28 meter (antatt)');
        const B = {...t.K.BOAT}; t.K.BOAT.len = 40; t.eq(lottFishery(b), 'hav', '… og § 6 fra 28 meter, som også er for snurrevad'); t.K.BOAT.len = B.len; }
      // § 8 the other way: a net string near our own other boat that fishes with the seine in the Lofoten fishery
      { const {snvBoatNear} = t.K, H = at(3, 10), p = find(67.2, 67.6, 11.2, 12.2, p => ruLok(p) === '00-03' && !insideBaseline(p)), s = klar('kyst15', 3, H * 60, p); s.fleet = null; t.K.ensureFleet(); const R = snvRing(p, 0, 1.98), ved = nm => { const x = R.c.x + R.R + nm * 1.852 * gridScale(p); return [{x, y:p.y - 0.5}, {x, y:p.y + 0.5}]; };
        s.fleet.push({id:'v9', boatName:'Prøven', boat:{type:'kyst21', pos:{...p}, status:'fishing', kast:{st:'hiv', f:0.2, p:{...p}, h:0, rope:1.98, d:100}}}); const nei = snvBoatNear(...ved(0.45), H), v9 = s.fleet[s.fleet.length - 1];
        t.eq([!!nei, !!snvBoatNear(...ved(0.55), H), !!snvBoatNear(...ved(0.45), okt)], [true, false, false], '§ 8 den andre veien: garn og line minst 0,5 mil fra vår egen båt med snurrevad i lokasjon 00–03, bare under Lofotfisket'); t.ok(/Prøven/.test(nei) && /0,5/.test(nei), '… og grunnen sier hvilken båt og hvor langt');
        // the string itself: refused as it is about to go over the side, and set when the other boat's cast is over
        const gr = G('gearRules'), sett = () => { s.pgear = t.K.newState().pgear; s.pgear.nets = [{id:'n1', n:10, mesh:156, ty:'nylon', cond:1, max:1}]; s.boat.gop = null; s.boat.status = 'idle'; s.boat.pos = ved(0.3)[0]; const r = t.K.startSet('garn', {nid:'n1'}, false, 0); return [Array.isArray(r) && /Prøven/.test(r[0]), !!s.boat.gop, s.pgear.nets.length]; }; t.K.set('gearRules', () => null);
        try { const a = sett(); v9.boat.kast = null; t.eq([a, sett()], [[true, false, 1], [false, true, 0]], '… garnlenka blir liggende om bord, og kan settes når kastet er ferdig'); } finally { t.K.set('gearRules', gr); s.boat.gop = null; } }
    } finally { for (const [k, v] of keep) t.K.set(k, v); t.K.set('isLand', p => land(p)); } }
  // ---- the rules as the boat's own callers ask them: her beam and hold come from the boat, and what is kept knows the hour
  { const s = klar('breisjark', 2, OKT, f0), {ruNow, ruCtx, ruLayerTail, ruWpMsg} = t.K, keys = r => r.items.filter(i => i.v === 'no').map(i => i.k);
    t.eq(stop(rulesAt({p:f0, H:okt, len:10.99, gear:'snurrevad', sp:null})), [], 'breisjarken i fjorden uten at den som spør oppgir bredde og lasterom: lov, spillet slår dem opp i båten');
    klar('sjarkny', 2, OKT, f0); t.ok(stop(rulesAt({p:f0, H:okt, len:ny.len, gear:'snurrevad', sp:null})).includes('snvf'), '… og den nye hurtigsjarken får nei, for hun er 4,68 m bred');
    const b = klar('breisjark', 2, at(1, 10, 17) * 60 + 57, P(68.05, 15.2)).boat; b.rig = 'snurrevad'; const s2 = G('S'), tail = ruLayerTail(ruCtx()), wp = {x:b.pos.x, y:b.pos.y, fish:0, act:{op:'set', kind:'snurrevad'}}, m1 = ruWpMsg(wp), k1 = keys(ruNow()); s2.t += 4;
    t.eq([k1.includes('snvnl'), !!m1, keys(ruNow()).includes('snvnl'), !!ruWpMsg(wp), ruLayerTail(ruCtx()) !== tail], [false, false, true, true, true], 'Nordland kl. 17:57 og 18:01: svaret, ruta og regellaget i kartet skifter når nattforbudet begynner');
    b.rig = 'garn'; const g1 = ruLayerTail(ruCtx()); s2.t += 120; t.eq(ruLayerTail(ruCtx()), g1, '… og for garn regnes laget ikke om igjen hver time'); b.kast = {st:'tau'}; t.eq(ruCtx().gear, 'snurrevad', 'under et kast spør båten for snurrevad'); }
  // cod as bycatch south of 62°: the seine's own shares, on the same cap
  { const {ruByc, ruBycWarn, bycAdd, bycConf, sorConf, sorLeft, quotaState} = t.K, s = klar('kyst15', 3, OKT, ns), H = OKT / 60, z = (p, gear) => ruByc({p, H, len:14.99, gear});
    t.eq([z(ns, 'snurrevad'), z(ns, 'garn'), z(sk, 'snurrevad'), z(sk, 'garn')], ['nsjosv', 'nsjo', 'skagsv', 'skag'], 'fangsten med snurrevad telles for seg i Nordsjøen og Skagerrak');
    s.hold = [{sp:'torsk', cls:2, kg:900, n:1}, {sp:'hyse', cls:2, kg:1100, n:1}]; s.boat.byc = {skagsv:{kg:2000, cod:900}}; t.near(bycConf().kg, 850, 0.01, 'Skagerrak: 2,5 % av 2 000 kg er 50 kg, og resten av de 900 kg inndras');
    s.boat.byc = {skag:{kg:2000, cod:900}}; t.near(bycConf().kg, 800, 0.01, '… og 5 % med garn, som før');
    const c = sorConf({nsjo:{kg:1000, cod:500}, nsjosv:{kg:2000, cod:900}}, 1400, {nsjo:2200}, 'open'); t.eq([Math.round(c.ok.nsjo), Math.round(c.by.nsjo), Math.round(c.cod), Object.keys(c.ok).join()], [800, 1400 - 800 - Math.round(0.085 * 2000), 1400, 'nsjo'], 'Nordsjøen: ett tak på 3 tonn for garn og snurrevad sammen, og 8,5 % bifangst av snurrevadfangsten når det er fullt');
    s.quota = null; quotaState().nsjo = 2000; s.boat.byc = {nsjosv:{kg:900, cod:900}}; t.near(sorLeft('nsjo'), 100, 0.01, '… og det som er igjen på taket, regner med torsken om bord fra snurrevaden');
    quotaState().nsjo = 3000; const w = [ruBycWarn('nsjosv', 40), ruBycWarn('nsjo', 40), ruBycWarn('skagsv', 40), ruBycWarn('skag', 40)];
    t.eq(w.map(x => [x.share, /høyst ([\d,]+) %/.exec(x.no)[1], /at most ([\d.]+)%/.exec(x.en)[1], /grensen på ([\d,]+) %/.exec(x.tNo)[1]]), [[0.085, '8,5', '8.5', '8,5'], [0.15, '15', '15', '15'], [0.025, '2,5', '2.5', '2,5'], [0.05, '5', '5', '5']], 'varselet sier andelen for redskapet på begge språk');
    const kast = cod => { const s1 = klar('kyst15', 3, OKT, sk); frø(5); const q0 = SNK.q.torsk; SNK.q.torsk = cod; uten(0, 0, () => { try { for (let i = 0; i < 2; i++){ s1.boat.status = 'idle'; snvStart(0.4, {any:true}); kjor(s1); } } finally { SNK.q.torsk = q0; } }); return s1.log.filter(l => /bifangstgrensen|bare være bifangst, høyst 2,5 %/.test(l.no)).length; };
    t.eq([kast(9e4), kast(0)], [1, 0], 'for mye torsk i kastet i Skagerrak: sagt i dekksloggen én gang på turen, og ikke når det er lite torsk'); }
  // over the quota on purpose (05-vessels.js catchTi): read when the net is shot, as nets and lines are when they are set (Codex on #979:
  // the cast is not b.gop, so its catch was never marked, and gave the 20 % compensation). A boat in the open group, so there is a quota
  { const {quotaState, codLimitNow, landConf, access, confPay} = t.K, d0 = t.K.denPlace, s0 = t.K.denSp, H = MAR / 60; let mix = {};
    const fisk = (m, brukt, under) => { mix = m; frø(5); const s = klar('breisjark', 2, MAR); t.K.ensureFleet(); s.me = s.cur; s.tripOwner = true; const lim = codLimitNow(H), q = quotaState();
      q.torsk = brukt * lim; uten(0, 0, () => { snvStart(0.4, {any:true}); q.torsk = under * lim; kjor(s); }); const kg = (sp, ti) => s.hold.filter(x => x.sp === sp && !!x.ti === ti).reduce((a, x) => a + x.kg, 0);
      return {s, H, kg, ut:[access(), kg('torsk', true) > 5, kg('torsk', false) > 5, kg('sei', true), s.log.filter(l => /inndras uten vederlag/.test(l.no)).length]}; };
    t.K.set('denPlace', () => ({c:0, d:50, h:1, E:1})); t.K.set('denSp', sp => mix[sp] || 0);
    try { const r = fisk({torsk:10, sei:4}, 1, 1); t.eq(r.ut, ['open', true, false, 0, 1], 'kvoten er full og det er mest torsk der nota settes: torsken i kastet er tilsiktet, seien ikke, og loggen sier det');
      // (what landConf would confiscate of the cod, at 30 kr a kilo: confBy is the share of it)
      const kg = r.kg('torsk', true), c = landConf(r.s.t / 60, quotaState(), access()).confBy.torsk || 0, ved = ti => confPay({torsk:{kg:kg * c, kr:kg * c * 30}}, ti ? {torsk:{kg, kr:kg * 30}} : {}).ved;
      t.ok(c > 0.9 && ved(true) === 0 && ved(false) > 0, '… og de ' + Math.round(kg * c) + ' kiloene som inndras, gir ikke vederlag (uten merket: ' + Math.round(ved(false)) + ' kr)');
      t.eq(fisk({torsk:4, sei:10}, 1, 1).ut, ['open', false, true, 0, 0], '… er torsken bifangst der, er den ikke tilsiktet');
      t.eq(fisk({torsk:10, sei:4}, 0, 1).ut, ['open', false, true, 0, 0], '… og var det kvote igjen da nota ble satt, er den ikke det, som for garn');
      t.eq(fisk({torsk:10, sei:4}, 1, 0).ut, ['open', true, false, 0, 1], '… og er den satt på full kvote, er torsken tilsiktet også når det er kvote igjen idet sekken kommer opp'); }
    finally { t.K.set('denPlace', d0); t.K.set('denSp', s0); } }
  } finally { Math.random = M0; t.K.set('S', newState()); }
}
