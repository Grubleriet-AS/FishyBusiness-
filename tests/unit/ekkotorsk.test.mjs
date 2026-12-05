// The echo sounder shows cod against its own level, as every other species (HEATSC in core/12-heat.js). Measured 05.12.2026 over the
// coast from Egersund to Varanger, four seasons: the thickest 2 % of the places where cod is found are 17.3 kg an hour on the plain
// scale, not 30 as the comment once said, so a field the sounder colours under «all» (cod 8.7 and a little saithe: Hasvik in April)
// came out white when cod was picked. Only the picture is scaled: the kg an hour behind it, and with them the catch, are as they were.
export default function (t){
  const K = t.K, v = new Float64Array(17); v[0] = 8.7; v[2] = 1.5;
  t.ok(K.heatShown(v, 'all') >= 10, '«alle»: feltet får farge (' + K.heatShown(v, 'all').toFixed(1) + ')');
  t.ok(K.heatShown(v, 'torsk') >= 10, 'torsk valgt: det samme feltet får farge, torsken er det meste av det (' + K.heatShown(v, 'torsk').toFixed(1) + ')');
  t.eq(K.heatValue(v, 'torsk'), 8.7, 'kg i timen bak bildet er de samme');
  t.ok(K.heatShown(v, 'torsk') < 30, 'og den blir ikke grønn av det (bare de tetteste stedene er det)');
}
