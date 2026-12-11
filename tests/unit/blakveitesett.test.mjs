// Tilbakemelding #1047 (11.12.2026): Greenland halibut nets set from a breisjark on deep water. The buoy went over, and then the boat lay
// still and the nets never went out. fish() (core/05-vessels.js) stopped to gut whenever the bleeding tub was full, before it came to
// the gear work, and a set brings no fish aboard: with the tub full of the last haul's catch the set stood at 0 of n, the end lines
// not even started, until every fish was gutted («ingen haler» in the status line: everyone at the table). A haul still waits for
// the table, as before (tilbakemelding #29).
// Seen red 11.12.2026 against the working branch before the fix: the set still at 0/10 with the end lines untouched after 90 minutes.
export default function (t){
  const K = t.K, P = K.P;
  K.set('S', K.newState());
  const S = K.get('S'), b = S.boat, q = P(69.4, 17.2);   // (off Senja, whose map the unit tests have; the depth is held at the shelf edge's)
  const keep = {depthF:K.get('depthF'), isLand:K.get('isLand'), legClear:K.get('legClear'), ruBlockMsg:K.get('ruBlockMsg'), fjordLimits:K.get('fjordLimits'), hsAt:K.get('hsAt'), hsWork:K.get('hsWork')};
  K.set('depthF', () => 700); K.set('isLand', () => false); K.set('legClear', () => true); K.set('ruBlockMsg', () => null); K.set('fjordLimits', () => null); K.set('hsAt', () => 0.5); K.set('hsWork', () => 0.5);   // (the sea state needs the map's tiles)
  // (what finishSet asks of the UI: the deck log's entry and the position as text, ui/)
  const UI = {gearLogEntry:s => ({id:s.id}), coordStr:() => '', fmt:(x, d) => (+x || 0).toFixed(d)}, ui = Object.keys(UI).filter(k => !(k in globalThis)); for (const k of ui) globalThis[k] = UI[k];
  try {
    S.t = Math.round((Date.UTC(2028, 5, 10, 6) - K.EPOCH) / 6e4);
    b.type = 'breisjark'; K.applyVessel(); b.fuel = K.BOAT.fuelCap; b.ice = 500;
    S.crew = [Object.assign(K.genCrew(), {bi:false, off:false})];
    S.pgear = K.newPGear(); S.pgear.kits.n = 2; S.pgear.nets.push({id:'bk', mesh:360, ty:'kveite', n:10, cond:1, max:0.95});
    b.status = 'idle'; b.port = null; b.pos = {...q}; b.heading = 1.2; b.gop = null; b.rig = 'garn'; b.deckStop = false; S.plan = null;
    // the last haul's catch in the tub, not gutted yet: more than the tub holds
    S.hold = [{sp:'blakveite', cls:1, kg:Math.round(K.tubCap() * 1.5), n:300, bled:false, iced:false, gut:false, hr:0, fresh:90}];
    t.ok(K.deckPending() >= K.tubCap(), 'bløggekaret er fullt av fangsten fra forrige trekk');
    const why = K.startSet('garn', {nid:'bk'}, 0, 1.2);
    t.eq(why, null, 'blåkveitegarna kan settes på 700 m fra breisjarken');
    const lead = b.gop && b.gop.lead; t.ok(lead > 15, `endetauene går ned først på dypt vann (${lead} min)`);
    let m = 0; for (; m < 90 && b.gop; m++){ S.t++; K.fish(S.t / 60, 5, 0.5); }
    const set = (S.sets || []).find(s => s.kind === 'garn');
    t.ok(!b.gop && set && set.n === 10, `settingen går selv om karet er fullt: ${set ? set.n + ' garn i sjøen etter ' + m + ' min' : 'ingenting satt etter ' + m + ' min, ' + (b.gop ? b.gop.done + '/' + b.gop.n + ', endetau ' + b.gop.lead : '')}`);
  } finally { for (const k in keep) K.set(k, keep[k]); for (const k of ui) delete globalThis[k]; S.sets = []; S.hold = []; b.gop = null; }
}
