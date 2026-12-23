// The bottom trawl (steg 32a, H4a of docs/planer/havsteget-h4-tral.md; core/10f-trawl.js): the law of a place row by row (rulesAt with
// gear 'tral'), the coral reefs for every gear, the quotas for 2026 and 2027 as adopted with the 10 % on the cod, the vessel quotas of beaked
// redfish and Greenland halibut, the register of 35 permits, and the tow: the line's check, shooting, towing and hauling minute by minute,
// the catch, the saves. The unit tests have no chart, so the sea is flat here; the real chart is asked by tools/kalibrering/tral_fangst.mjs.
export default function (t){
  const K = t.K, {rulesAt, P, LL, EPOCH, VESSELS, newState, NM, HAVLIC, HREG, HAVKF, havQ, havGroup, havF, codLimits, quotaState, npcReg, blNm, ruSea} = K;
  let S = newState(); K.set('S', S);
  const at = (m, d, h = 12, min = 0, y = 2027) => (Date.UTC(y, m - 1, d, h, min) - EPOCH) / 36e5;
  const V = VESSELS.bunntral, boat = {len:V.len, bt:V.bt};
  const ask = (la, lo, H, more) => rulesAt({p:P(la, lo), H, ...boat, gear:'tral', sp:null, hav:'tral', ...more});
  const it = (r, k) => r.items.find(i => i.k === k), stop = r => r.items.filter(i => i.v === 'no' && i.block).map(i => i.k);
  const isL = K.isLand, dF = K.depthF, flat = d => { K.set('isLand', () => false); K.set('depthF', () => d); K.set('mapReadyAt', () => true); K.set('legClear', () => true); };
  flat(300);
  t.ok(V.bt > 1200 && V.len > 55 && V.len < 65, `tråleren har bruttotonnasjen i dataene: ${V.bt} BT, ${V.len} m`);

  // ---- 12 nautical miles (havressurslova § 20), and § 62 for the ones up to 1 200 gross tonnage
  const off = (la, lo0, dir, a, b) => { for (let k = 0; k < 900; k++){ const lo = lo0 + dir * k * 0.01, n = blNm(P(la, lo)); if (n > a && n < b) return [la, lo]; } return null; };
  for (const [n, la, lo, dir] of [['Sunnmøre', 62.6, 6, -1], ['Helgeland', 66, 12, -1], ['Lofoten', 68.3, 14, -1]]){
    const i5 = off(la, lo, dir, 3, 5.5), i9 = off(la, lo, dir, 7, 11), i14 = off(la, lo, dir, 12.5, 16);
    t.ok(i5 && i9 && i14, `${n}: fant plasser 5, 9 og 14 nm av`); if (!i5 || !i9 || !i14) continue;
    t.ok(stop(ask(...i5, at(6, 1))).includes('trl12') && stop(ask(...i9, at(6, 1))).includes('trl12'), `${n}: tråleren får nei 5 og 9 nm av grunnlinjen`);
    t.ok(!stop(ask(...i14, at(6, 1))).includes('trl12'), `${n}: … og ikke 14 nm av`);
    t.ok(!stop(ask(...i9, at(6, 1), {bt:1100})).includes('trl12') && it(ask(...i9, at(6, 1), {bt:1100}), 'trl62') && stop(ask(...i5, at(6, 1), {bt:1100})).includes('trl12'), `${n}: 1 100 BT får tråle 9 nm av (§ 62), ikke 5`);
  }
  // ---- § 56 a: Jennegga to Malangsgrunnen, 20 October to 20 March, first and last day too
  const A = [69.5, 16.0], aw = [[10, 19, false], [10, 20, true], [1, 15, true], [3, 20, true], [3, 21, false], [6, 15, false]];
  t.ok(blNm(P(...A)) > 0, `Malangsgrunnen-punktet ligger ${blNm(P(...A)).toFixed(1)} nm av`);
  for (const [m, d, no] of aw) t.ok(stop(ask(...A, at(m, d))).includes('trl56a') === no, `§ 56 a ${d}.${m}: ${no ? 'forbudt' : 'ikke forbudt'}`);
  t.ok(!stop(ask(71, 16, at(1, 15))).includes('trl56a'), '§ 56 a gjelder ikke nord for området (71° N 16° Ø)');
  // ---- § 56 b: Storegga, over 35 m, all year
  t.ok([1, 4, 7, 11].every(m => stop(ask(63.2, 5.25, at(m, 10))).includes('trl56b')), '§ 56 b: 63°12′ N 5°15′ Ø er forbudt hele året for 60 m');
  t.ok(!stop(ask(63.2, 5.25, at(4, 10), {len:34})).includes('trl56b') && !stop(ask(63.2, 4.0, at(4, 10))).includes('trl56b'), '… ikke for 34 m, og ikke vest for området');
  // ---- § 58 round Bjørnøya, Jan Mayen
  t.ok(stop(ask(74.45, 18.6, at(6, 10))).includes('sv58'), '§ 58: innenfor 20 nm av Bjørnøya er høsting forbudt');
  { const r = ask(71.6, -9.5, at(6, 10)); t.ok(stop(r).includes('jm0'), 'Jan Mayen: nei (J-4-2020)'); }
  // ---- the closed fields: one closed to cod trawl and seine stops the trawl, and one closed to line does not
  const L0 = K.RU.L[0] && K.RU.L[0].f, inP = (r, x, y) => { let c = false; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if ((r[i + 1] > y) !== (r[j + 1] > y) && x < (r[j] - r[i]) * (y - r[i + 1]) / (r[j + 1] - r[i + 1]) + r[i]) c = !c; return c; };
  const mid = f => { const r = f.P[0].rings[0], b = f.P[0].bb; for (let i = 1; i < 20; i++) for (let j = 1; j < 20; j++){ const x = b[0] + (b[2] - b[0]) * i / 20, y = b[1] + (b[3] - b[1]) * j / 20; if (inP(r, x, y)) return {x, y}; } return null; };
  const tf = (L0 || []).filter(f => /torsketrål/i.test(f.a.type_text || '')), lf = (L0 || []).filter(f => /^line$/i.test(f.a.type_text || ''));
  t.ok(tf.length >= 4 && lf.length >= 1, `${tf.length} felt stengt for torsketrål og ${lf.length} for line i kartlaget`);
  for (const f of tf){ const p = mid(f), l = p && LL(p); t.ok(p && isFinite(l.lat) && stop(rulesAt({p, H:at(12, 1), ...boat, gear:'tral', sp:null, hav:'tral'})).includes('stengt'), `${f.a.navn} (${l && l.lat.toFixed(1)}° N): stengt for trålen`); }
  for (const f of lf) t.ok(mid(f) && stop(rulesAt({p:mid(f), H:at(12, 1), len:14, gear:'line', sp:null, hav:null})).includes('stengt') && !stop(rulesAt({p:mid(f), H:at(12, 1), ...boat, gear:'tral', sp:null, hav:'tral'})).includes('stengt'), `${f.a.navn}: stengt for line, ikke for trålen`);
  // ---- the coral reefs (J-78-2023): § 3 the towed gear, § 4 also nets, lines and pots, § 5 also the hook gear
  const RV = [['Røstrevet', 67.45, 9.3, 3], ['Trænarevet', 66.95, 11.0, 3], ['Iverryggen', 65.05, 9.35, 3], ['Sularevet', 64.1, 7.9, 3], ['Aktivneset', 62.6, 3.55, 3], ['Hola', 68.95, 14.35, 4], ['Korallen', 70.925, 22.19, 4], ['Nakken', 59.832, 5.56, 5]];
  for (const [n, la, lo, lev] of RV){ const ks = g => stop(rulesAt({p:P(la, lo), H:at(6, 10), len:14, gear:g, sp:null, hav:null})).includes('korall');
    t.eq(['tral', 'snurrevad', 'garn', 'line', 'teiner', 'juksa'].map(ks), [true, true, lev >= 4, lev >= 4, lev >= 4, lev >= 5], `${n}: korallrevet er stengt for ${lev === 3 ? 'trål og snurrevad' : lev === 4 ? 'trål, snurrevad, garn, line og teiner' : 'alt bunnredskap og krokredskap'}`); }
  t.ok(!stop(ask(67.45, 8.3, at(6, 10))).includes('korall'), 'vest for Røstrevet er det ikke stengt');
  // ---- 1 000 m
  flat(1010); t.ok(stop(ask(72, 13, at(6, 10))).includes('bk1000'), 'over 1 000 m: nei (J-61-2019)'); flat(990); t.ok(!stop(ask(72, 13, at(6, 10))).includes('bk1000'), '990 m: ikke stoppet av dybden'); flat(300);
  // ---- halibut, and the beaked redfish's area and season
  t.ok(ask(71.9, 17, at(1, 5), {sp:'kveite'}).v === 'no', 'kveita er fredet i januar');
  t.ok(it(ask(71.9, 17, at(1, 5), {sp:'uer'}), 'trl15'), 'vanlig uer er ikke lov å tråle etter');
  const sn = (la, lo, H) => K.trlSna(P(la, lo), H), F = [70.6, 15.0], N = [73.3, 20.0], B = [71.2, 16.9];
  t.ok(ruSea(P(...F)) === 'no' && ruSea(P(...N)) === 'no', 'plassene ligger i Norges økonomiske sone');
  t.eq([at(2, 9), at(2, 10), at(5, 9), at(5, 10), at(10, 1)].map(H => sn(...F, H)), ['direkte', 'bifangst', 'bifangst', 'direkte', 'direkte'], 'snabeluer på eggakanten 2027: direkte til 9.2 og fra 10.5 (J-233-2026)');
  t.eq([at(2, 28, 12, 0, 2026), at(3, 1, 12, 0, 2026), at(5, 9, 12, 0, 2026), at(5, 10, 12, 0, 2026)].map(H => sn(...F, H)), ['direkte', 'bifangst', 'bifangst', 'direkte'], '… og 2026: stengt 1.3–9.5 (J-44-2026)');
  t.eq([at(1, 20), at(5, 20)].map(H => sn(...N, H)), ['bifangst', 'direkte'], '73,3° N 20° Ø er bare åpent fra 10. mai');
  t.eq([at(5, 20), at(6, 30), at(7, 1)].map(H => sn(...B, H)), ['bifangst', 'bifangst', 'direkte'], 'boksen ved 71° N åpner 1. juli');
  t.ok(sn(74.5, 25, at(6, 10)) === 'bifangst', 'i vernesonen ved Svalbard er snabeluer bifangst');

  // ---- the quotas as adopted (J-187-2026 and J-254-2026)
  const Hy = y => at(3, 15, 12, 0, y), q26 = havQ({id:'tral'}, Hy(2026)), q27 = havQ({id:'tral'}, Hy(2027));
  t.eq([q26.torsk, q26.hyse, q26.sei[0]], [372000, [382000, 332000], 422000], '2026: 372 t torsk, 332 (høyst 382) t hyse og 422 t sei per faktor');
  t.eq([q27.torsk, q27.hyse, q27.sei[0]], [374000, [331000, 331000], 287000], '2027: 374 t torsk, 331 t hyse og 287 t sei per faktor (J-254-2026 §§ 7 og 8)');
  t.eq(havGroup('tral', 2027), {torsk:36475, hyse:32373, sei:32832}, 'gruppekvotene for 2027 (J-254-2026 § 5)');
  t.eq([q26.snabeluer, q27.snabeluer, havQ({id:'tral', kf:2.5}, Hy(2027)).snabeluer], [1206000, 1119000, 1119000], 'snabeluer: fartøykvoten 1 206 og 1 119 t, den samme uansett faktorer');
  t.eq([q26.blakveite, q27.blakveite, havQ({id:'konv', kf:3}, Hy(2027)).blakveite], [56000, 63000, 63000], 'blåkveite: 56 og 63 t per fartøy, trålere og konvensjonelle havfiskefartøy');
  { const q28 = havQ({id:'tral'}, Hy(2028)), r = havF('tral', 'torsk', 2028) / havF('tral', 'torsk', 2027); t.near(q28.torsk, 374000 * r, 2, `2028 følger kvotekjeden fra det vedtatte for 2027 (${Math.round(q28.torsk / 1000)} t)`); t.ok(q28.snabeluer === 1119000 && q28.blakveite > 20000, 'snabelueren holdes, blåkveita følger bestanden'); }
  t.ok(HREG.tral === 35 && Math.abs(HAVKF.tral * 35 - 87.89) < 0.01, `registeret: 35 tillatelser og ${(HAVKF.tral * 35).toFixed(2)} kvotefaktorer`);
  S.npcReg = {...K.REGN, tral:36, konv:26, rnot:69, krab:30}; t.ok(npcReg().tral === 35, 'en lagring med 36 får 35');
  K.WSH.reg = {tral:36}; t.ok(npcReg().tral === 35, 'serverens register med 36 (før migreringen) vises som 35'); K.WSH.reg = null;
  // the 10 % on the cod, over and under, from 2026 to 2027 and on
  S.lic = {id:'tral', hav:true, hl:'Torsketråltillatelse', kf:2, since:2026}; const base26 = 744000, base27 = 748000;
  S.t = Hy(2026) * 60; S.quota = {y:2026, torsk:0, hyse:0, sei:0}; t.ok(codLimits(Hy(2026)).max === base26 + 74400, 'torsk 2026: fartøykvoten og 10 % av neste års (§ 6 a)');
  S.quota.torsk = 700000; S.t = at(1, 2) * 60; quotaState(); t.ok(S.lic.flex && S.lic.flex.kg === 44000 && codLimits(S.t / 60).max === base27 + 74800 + 44000, `44 t ubrukt i 2026 er lagt til i 2027 (${S.lic.flex && S.lic.flex.kg} kg)`);
  S.lic.flex = null; S.quota = {y:2026, torsk:base26 + 60000, hyse:0, sei:0}; quotaState(); t.ok(S.lic.flex.kg === -60000 && codLimits(S.t / 60).max === base27 + 74800 - 60000, '60 t over i 2026 er trukket fra i 2027');
  S.lic.flex = null; S.quota = {y:2026, torsk:100000, hyse:0, sei:0}; quotaState(); t.ok(S.lic.flex.kg === 74400, 'aldri mer enn 10 % ubrukt blir med over');
  S.lic = {id:'konv', hav:true, kf:3, since:2026}; S.quota = {y:2026, torsk:350000, hyse:0, sei:0}; quotaState(); t.ok(S.lic.flex.kg === 4000 && codLimits(S.t / 60).max === 360000 + 36000 + 4000, 'autolineren har den samme kvotefleksen (§ 6 a nevner konvensjonelle havfiskefartøy): 3 × 120 t, 10 % og 4 t fra i fjor');
  t.eq([havQ({id:'konv'}, Hy(2027)).torsk, havQ({id:'konv'}, Hy(2027)).hyse, havQ({id:'konv'}, Hy(2027)).sei[0]], [120000, [99000, 99000], Infinity], 'autolineren 2027: 120 t torsk og 99 t hyse per faktor (J-254-2026 § 13)');
  S.lic = {id:'h10', hl:'x', since:2026}; S.quota = {y:2026, torsk:0, hyse:0, sei:0}; quotaState(); t.eq([S.lic.flex.y, S.lic.flex.kg], [2027, 1976], 'kystens lukkede gruppe har den også (§ 6 a nevner § 16; steg 298): 10 % av 19,756 t ufisket i 2026');
  // Greenland halibut: the ocean permits' own quota, all year and without the 7 %
  S.lic = {id:'tral', hav:true, kf:2, since:2026}; S.t = at(2, 1) * 60; S.bkq = null; S.hold = [{sp:'blakveite', cls:0, kg:50000, n:20000, fresh:100, frozen:true}];
  t.ok(K.bkDirect(S.t / 60, 60) && K.bkAllow(S.t / 60, 50000, 50000) === 50000, '50 t blåkveite i februar 2027 går på fartøykvoten på 63 t');
  S.bkq.v[S.cur] = 40000; t.ok(K.bkAllow(S.t / 60, 50000, 50000) === 23000, '… og med 40 t landet før er det 23 t igjen');
  S.lic = null; S.hold = []; t.ok(K.bkMax(10.5, 2027) === 9300 && K.bkMax(15, 2027) === 10450 && K.bkMax(60, 2027) === 11600 && K.bkGroup(2027) === 5837, 'kystens blåkveite 2027: 9,3, 10,45 og 11,6 t (J-224-2026 §§ 6 og 7)');
  S = newState(); K.set('S', S);
  K.set('isLand', isL); K.set('depthF', dF);
}
