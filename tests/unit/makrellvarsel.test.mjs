// Tilbakemelding #1563: the warning «Kvoten for makrell er full, og det er mest makrell her» where the echo sounder with mackerel
// picked shows no mackerel. Measured in the built game off Smøla in July (and off Egersund, Bergen, Ålesund and Bodø in June-August):
// mackerel 18 kg an hour against 14.5 of the bottom fish, so mackerel was «at least half of the fish» (tiMain, core/05-vessels.js),
// but the sounder shows the mackerel against its own level (HEATSC 0.35 in core/12-heat.js): 6.3, under the first colour (10 kg an
// hour, HEAT_STEPS in ui/03c-heat.js), so the field stayed white. The advance warning names a species only where the sounder shows it when it is
// picked, so the warning and the sounder say the same; a thick spot still counts as before. The density on the spot is stubbed
// (denPlace, denSp), as in vederlagvarsel.test.mjs.
export default function (t){
  const K = t.K, {newState, ensureFleet, quotaState, makLimit, access, tiMain, tiHere, tiWarn, heatSample, heatShown, EPOCH} = K;
  const H7 = (Date.UTC(2027, 6, 10, 9) - EPOCH) / 36e5;
  let tick = 0;
  const mk = () => { const S = newState(); K.set('S', S); ensureFleet(); K.applyVessel(); S.me = S.cur; S.tripOwner = true; S.boat.status = 'idle';
    S.t = Math.round(H7 * 60) + (++tick); S.boat.pos = {x:500, y:300}; S.lang = 'no'; return S; };
  // (density() is kg an hour / 30 for one person with a hand jig, as heatSample multiplies it)
  const sea = kgh => { K.set('denPlace', p => ({p, c:0, d:300, h:1, E:1})); K.set('denSp', sp => (kgh[sp] || 0) / 30); };
  const shows = (p, H, sp) => heatShown(heatSample(p, H), sp) >= 10;

  // ---- the place of the report: mackerel 18 kg an hour, the bottom fish 14.5 (cod, haddock, saithe), off Smøla in July
  let S = mk(); sea({makrell:18.1, torsk:5, hyse:2.5, sei:7}); quotaState().makrell = makLimit(access());
  const H = S.t / 60, p = S.boat.pos;
  t.ok(!shows(p, H, 'makrell'), 'loddet med makrell valgt viser ingen makrell her (' + heatShown(heatSample(p, H), 'makrell').toFixed(1) + ' under første farge, 10)');
  t.ok(tiMain(p, H).includes('makrell'), 'makrell er fortsatt hovedarten ved oppgjøret');
  t.ok(!tiMain(p, H, true).includes('makrell'), 'forhåndsvarselet utelater makrell i hvitt felt');
  t.eq(tiWarn(tiHere(p, H).filter(sp => sp === 'makrell')), null, 'varselet sier ikke «mest makrell her» der loddet ikke viser makrell');

  // ---- every species the advance warning names shows on the sounder when picked
  for (const mix of [{makrell:18.1, torsk:5, hyse:2.5, sei:7}, {makrell:9.4, sei:8.9}, {makrell:24, sei:4}, {torsk:3, sei:1}, {torsk:40, sei:10}, {makrell:120, torsk:10}, {leppefisk:4, sei:1}]){
    S = mk(); sea(mix); const m = tiMain(S.boat.pos, S.t / 60, true), bad = m.filter(sp => !shows(S.boat.pos, S.t / 60, sp));
    t.eq(bad, [], 'hovedarten vises på loddet: ' + JSON.stringify(mix) + ' → ' + JSON.stringify(m));
  }

  // ---- a thick spot counts as before: mackerel the sounder shows, and the warning says it
  S = mk(); sea({makrell:120, torsk:10}); quotaState().makrell = makLimit(access());
  t.ok(shows(S.boat.pos, S.t / 60, 'makrell') && tiMain(S.boat.pos, S.t / 60).includes('makrell'), 'tett makrell som loddet viser: makrell er hovedarten');
  t.ok(/^Kvoten for makrell er full, og det er mest makrell her/.test((tiWarn(tiHere(S.boat.pos, S.t / 60)) || [''])[0]), 'og varselet sier det');
  S = mk(); sea({torsk:40, sei:10});
  t.eq(tiMain(S.boat.pos, S.t / 60), ['torsk'], 'et tett torskefelt: torsken er hovedarten som før');
  checkQuotaMessages(t, mk, sea);
}

// A catch or a set can still be intentional on a white sounder. The log, toast and plan must explain the loss of
// compensation without claiming to see the species. A haul may even be in a different place from the set.
function checkQuotaMessages(t, mk, sea){
  const K = t.K, toasts = [];
  globalThis.fmt = globalThis.fmt || String;
  globalThis.toast = text => toasts.push(text);
  globalThis.coordStr = () => '63°N';
  globalThis.gearLogEntry = s => ({id:s.id});
  K.set('depthF', () => 30);
  for (const lang of ['no', 'en']) for (const how of ['juksa', 'garn']){
    const S = mk(), p = S.boat.pos, H = S.t / 60;
    S.lang = lang; S.ops = {on:true}; toasts.length = 0;
    sea({makrell:18.1, torsk:5, hyse:2.5, sei:7});
    K.quotaState().makrell = K.makLimit(K.access());
    const id = how + ' ' + lang;
    t.eq(K.tiHere(p, H), [], id + ' white sounder before fishing');
    if (how === 'juksa'){
      S.boat.status = 'fishing'; S.fsess = {x:p.x, y:p.y, t0:S.t, kg:0};
      K.addCatch('makrell', 5, null, true, {how});
      t.ok(S.hold.some(l => l.sp === 'makrell' && l.kg === 5 && l.ti), id + ' intentional lot');
    } else {
      S.sets = [];
      K.finishSet({s:{kind:'garn', n:4, mesh:180}, a:p, b:{x:p.x+0.2, y:p.y}, n:4, done:4}, H);
      t.eq(S.sets[0].ti, ['makrell'], id + ' intentional set');
    }
    const ok = lang === 'no' ? /Kvoten for makrell er full.*uten vederlag/ : /The quota for mackerel is full.*without compensation/;
    for (const [channel, texts] of [['log', S.log.map(e => e[lang])], ['toast', toasts], ['plan', S.msgs.map(e => e[lang])]]){
      t.eq(texts.filter(s => ok.test(s)).length, 1, id + ' ' + channel + ' compensation warning retained');
      t.ok(!texts.some(s => /mest makrell|mostly mackerel/i.test(s)), id + ' ' + channel + ' no main species claim');
    }
  }
}
