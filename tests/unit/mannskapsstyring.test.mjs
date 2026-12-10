// Mannskapsstyring S0 (docs/planer/mannskapsstyring.md), tilbakemelding #900, 08.12.2026: a havsjark with two hands and four reels,
// «står 2 stk og sløyer og ingen og fisker». The tub fills faster than the table guts, so both hands stand at the table and the reels
// wait. Measured over 108 runs of ten hours: sending one of them to the reels gave less fish and more stops, so the share-out stays,
// and what was wrong (it looked like a fault, with nothing said) is put right: those at the table and the ice say why.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), W = K.get('window'), {applyVessel, workAssign} = K, b = S.boat;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3); const ORIG = K.meAboard;
  let hn = 0; const hand = () => { const c = Object.assign(K.genCrew(), {bi:false, off:false, sleepW:false, fatigue:10, morale:62, traits:[], st:'fiske', hab:{}}); c.id = 'kx' + (++hn); for (const k in c.attr) c.attr[k] = 3; for (const k in c.gear) c.gear[k] = 3; return c; };
  const sea = (n, reels, kg, me) => { S.lang = 'no'; S.tut = 0; S.me = S.cur; b.type = 'sjark'; applyVessel(); S.crew = []; hn = 0; for (let i = 0; i < n; i++) S.crew.push(hand());
    K.set('meAboard', me ? ORIG : () => false);
    b.status = 'fishing'; b.port = null; b.gop = null; b.deckStop = false; b.gear = true; b.anch = false; b.ice = 500; b.lieHelm = null; S.plan = null; S.jobs = []; S.sleep = null; S.rest = null; S.energy = 90; S.mySt = 'fiske';
    S.equip = Object.assign({}, S.equip, {jukse:reels, jukseLv:1}); applyVessel(); W.jigActive = false; S.settings.gut = true; S.settings.ice = true; S.meal = null;
    S.hold = kg ? [{sp:'torsk', cls:1, kg, n:Math.round(kg / 3), bled:true, iced:false, hr:0, fresh:100, gut:false, hook:true}] : []; };
  // (each standing where the minute before put him, with the reason he had, as workMinute leaves them)
  const mins = m => { const out = []; for (let i = 0; i < m; i++){ S.t++; const A = workAssign(); for (const p of A){ if (p.c){ p.c.st = p.st; p.c.why = p.why; } else S.mySt = p.st; } out.push(A.map(p => ({st:p.st, why:p.why, c:!!p.c}))); } return out; };

  // two hands, the skipper ashore, four reels, 300 kg in the tub: both at the table or the ice, nobody at the reels (as #900 saw it)
  sea(2, 4, 300, false);
  { const M = mins(20), idle = M.filter(A => !A.some(p => p.st === 'fiske'));
    t.ok(idle.length >= 10, 'havsjark, to hender, fire maskiner, 300 kg i karet: maskinene står (' + idle.length + ' av 20 minutter); fordelingen er som før', M[5].map(p => p.st));
    t.ok(idle.every(A => A.filter(p => p.st === 'sloy' || p.st === 'is').every(p => p.why === 'tub')), 'og de som sløyer og iser sier hvorfor: karet tas unna før maskinene', M[5].map(p => p.st + ':' + p.why));
    t.eq(K.workWhyText({why:'tub'}), 'karet tas unna før maskinene', 'grunnen står i klartekst'); }
  // the fishing over and she sails home with fish still in the tub: the reels are not standing, and nobody says so (the independent check
  // 09.12.2026: the reason was carried on to the next minute by those who stayed at the table, and stood all the way home)
  sea(2, 4, 300, false); mins(10); b.status = 'sailing';
  { const M = mins(30); t.ok(M.every(A => !A.some(p => p.why === 'tub')), 'fisket er over og hun går hjem: ingen sier «karet før maskinene»', M[5].map(p => p.st + ':' + p.why)); }
  // «Jukse selv»: you at the rail by hand tend no reel; when both hands gut, the reels stand, and that is said
  sea(2, 4, 300, true); W.jigActive = true;
  { const M = mins(10), one = M.filter(A => A.filter(p => p.st === 'fiske').length === 1 && A[0].st === 'fiske');
    t.ok(one.length >= 1 && one.every(A => A.filter(p => p.c && (p.st === 'sloy' || p.st === 'is')).every(p => p.why === 'tub')), '«Jukse selv» med begge hendene ved bordet: maskinene står, og det sies', M[5].map(p => p.st + ':' + p.why)); W.jigActive = false; }
  // the tub empty: the reels are tended again, and nobody says «tub»
  sea(2, 4, 0, false);
  { const M = mins(5); t.ok(M.every(A => A.some(p => p.st === 'fiske') && !A.some(p => p.why === 'tub')), 'tomt kar: noen står ved maskinene, og ingen sier «karet»', M[4].map(p => p.st + ':' + p.why)); }
  // hand jigs only (no reels): the hands at the table give their usual reason, not the reels'
  sea(2, 0, 300, false);
  { const M = mins(10); t.ok(M.every(A => !A.some(p => p.why === 'tub')), 'uten maskiner sier ingen «karet før maskinene»', M[5].map(p => p.st + ':' + p.why)); }
  K.set('meAboard', ORIG);
}
