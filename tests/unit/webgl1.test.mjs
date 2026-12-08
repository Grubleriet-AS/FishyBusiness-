// The fall back to WebGL 1 (view3d/18-setup.js, gl1Mark and gl1Want2). Before 07.12.2026 any error in a start on WebGL 2 kept the device
// on WebGL 1 for good, also a terrain, a boat or a building that failed, which fails the same on WebGL 1; and WebGL 1 has no FFT sea
// («Detaljerte bølger»), so a strong Windows PC drew the plain sea with nothing to say why (fft.why «WebGL 1»). Now only the context
// and the shaders count, the first time is a strike that falls back for the session, and the second in a row keeps the device there.
// The functions are read from the source, as the 3D view's parts cannot run in Node.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SRC = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'js', 'view3d', '18-setup.js'), 'utf8');
const grab = name => { const m = new RegExp('const ' + name + ' = ([^\\n]*?);\\n').exec(SRC); return m && m[1]; };

export default function (t){
  const ver = /GL1_VER = '(\w+)'/.exec(SRC), mark = grab('gl1Mark'), want = grab('gl1Want2');
  t.ok(ver && ver[1] !== 'a', 'GL1_VER er byttet, så enhetene merket «a» før 07.12.2026 prøver WebGL 2 igjen', ver && ver[1]);
  t.ok(mark && want, 'gl1Mark og gl1Want2 finnes i 18-setup.js');
  if (!ver || !mark || !want) return;
  const V = ver[1], M = new Function('GL1_VER', 'return ' + mark)(V), W = new Function('GL1_VER', 'return ' + want)(V);
  // what counts: the context and the shaders, nothing built after them
  for (const st of ['bygg', 'terreng', 'kai', 'båt', 'skiff', 'flagg', 'sjø', 'havn', 'folk', ''])
    t.eq(M(null, st), null, 'en feil i «' + st + '» merker ikke enheten');
  t.eq(M(null, 'shadere'), V + ':1', 'første feil i shaderne er et prikk');
  t.eq(M(null, 'webgl'), V + ':1', 'første feil i konteksten er et prikk');
  t.eq(M(V + ':1', 'shadere'), V, 'andre feil på rad holder enheten på WebGL 1');
  t.eq(M('a', 'shadere'), V + ':1', 'et merke fra før byttet teller ikke');
  // which context is asked for
  t.eq(W('', null, false), true, 'umerket: WebGL 2');
  t.eq(W('', 'a', false), true, 'gammelt merke «a»: WebGL 2 igjen');
  t.eq(W('', V + ':1', false), true, 'ett prikk: WebGL 2 igjen i en ny økt');
  t.eq(W('', V + ':1', true), false, 'ett prikk: WebGL 1 resten av økta (etter lastingen på nytt)');
  t.eq(W('', V, false), false, 'holdt: WebGL 1');
  t.eq(W('#gl2', V, true), true, '#gl2 går foran merket');
  t.eq(W('#gl1', null, false), false, '#gl1 gir WebGL 1');
  // the reset in the settings: the markers the device has learned, never the player's own settings or the save
  const L = /const LEARNED = \(\) => \[([^\]]*)\]/.exec(SRC);
  t.ok(L, 'LEARNED finnes i 18-setup.js');
  if (L){
    const keys = L[1].split(',').map(s => s.trim());
    for (const k of ['GL1_KEY', 'SEA_KEY', 'SEA_MID', 'SEA_RE', 'SEA_OK', 'ULTRA_KEY', 'QM_KEY']) t.ok(keys.includes(k), 'nullstillingen tar ' + k);
    t.ok(!keys.some(k => /PGFX|SAVE|kystfiske/i.test(k)), 'nullstillingen rører ikke spillerens innstillinger eller lagringen', keys.join(' '));
  }
}
