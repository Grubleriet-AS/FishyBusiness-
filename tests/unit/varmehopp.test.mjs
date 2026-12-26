// The sounder's heat map when the boat is moved, not sailed (26.12.2026; core/12-heat.js heatTick): the picture (ui/03c-heat.js heatImage)
// is one box round every cell that still glows, one pixel a cell. Moved from Bjørnøya to the Pechora Sea in the same game minute, the box
// held both places and all the sea between them, some gigabytes, and the page ended in «Out of memory at ImageData creation» (teleport3d,
// 08.12.2026 and on). The cells of the place she left go; along a boat that sails, the afterglow stays as before.
export default function (t){
  const K = t.K, {HEATC, HEAT} = K; K.set('S', K.newState()); K.set('DEPTH', true); K.set('mapReadyAt', () => true); K.set('heatWork', () => {});
  const S = K.get('S'), b = S.boat; b.status = 'idle'; b.v = 0; S.equip = Object.assign({}, S.equip, {chirp:true}); S.settings.echo = true;
  const cells = () => { let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const c of HEATC.cells.values()){ x0 = Math.min(x0, c.x); x1 = Math.max(x1, c.x); y0 = Math.min(y0, c.y); y1 = Math.max(y1, c.y); } return {n:HEATC.cells.size, w:Math.round((x1 - x0) / HEATC.cs) + 1, h:Math.round((y1 - y0) / HEATC.cs) + 1}; };
  const at = (la, lo) => { const p = K.P(la, lo); b.pos = {x:p.x, y:p.y}; K.heatTick(); return cells(); };
  K.heatReset(); const one = at(74.42, 18.85);
  t.ok(one.n > 100 && one.w * one.h < 1e5, 'ett sted: bildet er rundt båten (' + one.w + ' × ' + one.h + ' ruter)');
  for (const [name, la, lo] of [['Petsjorahavet', 69.5, 52.0], ['Hvaler', 59.03, 11.0], ['Bergen', 60.40, 5.0], ['Kirkenes', 69.8, 30.3]]){
    const c = at(la, lo); t.ok(c.w * c.h <= 2 * one.w * one.h, name + ', flyttet dit i samme minutt: bildet er fortsatt bare rundt båten (' + c.w + ' × ' + c.h + ' ruter)'); }
  // sailed: the cells astern keep their glow
  const p = {x:b.pos.x, y:b.pos.y}, near = HEATC.cells.size; S.t += 1; b.pos = {x:p.x + 0.5, y:p.y}; K.heatTick();
  t.ok(HEATC.cells.size > near, 'seilt en halv kilometer: ettergløden akterut står (' + near + ' → ' + HEATC.cells.size + ' ruter)');
}
