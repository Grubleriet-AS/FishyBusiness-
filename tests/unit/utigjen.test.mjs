// Tilbakemelding #1835 (26.12.2026): the deck of the breisjark stood empty while she fished. Someone inside (the packer ices below there)
// whose next work lies on a part of the deck the door does not open to goes through the house (deckcrew.js hopVia); he stood at the
// door already, so the errand through the house was never counted as begun, and he stayed inside for good. Here the one aboard ices
// below, then the fish is packed and the jigging takes him: he is out on deck at his place within half a minute, on every boat with a deck crew.
export const scripts = ['js/figpose.js', 'js/vessel3d.js', 'js/deckcrew.js'];
export const data = true;
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), {VESSELS, CREW3D, applyVessel, GROUNDS} = K, b = S.boat, g0 = GROUNDS[2].p;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  const seen = [], bad = [];
  for (const vt of Object.keys(VESSELS)){ if (VESSELS[vt].cls === 'hav') continue; S.tut = 0; S.me = S.cur; b.type = vt; applyVessel(); CREW3D.reset(); if (!CREW3D.on()) continue;
    S.crew = []; b.status = 'fishing'; b.port = null; b.pos = {...g0}; b.gop = null; b.deckStop = false; b.rig = 'juksa'; S.settings.gut = true; S.settings.ice = true; b.ice = 300; b.fishUntil = S.t + 6000;
    const run = s => { for (let i = 0; i < s * 10; i++) CREW3D.tick(0.1); }, me = () => CREW3D.agents().find(a => a.me);
    // inside first, through the door, as the packer below is
    S.hold = [{sp:'torsk', kg:200, gut:true, iced:false}]; run(2); const D = CREW3D._st.PT.door, a = me(); if (!D || !a) continue;
    Object.assign(a, {goal:{k:D.k, h:D.h || 0, task:null, inside:'in'}, cell:D.k, mode:'in', path:null, sub:null, kind:'inne'});
    S.hold = []; run(30); const m = me(); seen.push(vt); if (m.st !== 'fiske' || m.mode === 'in') bad.push(vt + ':' + m.st + '/' + m.mode); }
  t.ok(seen.includes('breisjark') && seen.length >= 8 && !bad.length, 'den som var inne, er ute på dekk igjen når fisket tar ham (' + seen.length + ' båter' + (bad.length ? '; blir inne: ' + bad.join(', ') : '') + ')');
}
