// The 3D camera keeps turning and pinching after a finger's lift never reached the canvas (tilbakemelding #2141; the chart had the same, #330).
// iOS keeps the pointerup and the pointercancel to itself at a system gesture or when the app is sent away, and the finger stayed in the
// list of view3d/25-controls.js (`ptr`): the next one was counted as the second and zoomed instead of turning, and two were three and did
// nothing. The whole 3D view (G3) is loaded here as the page loads it, up to where it would start WebGL, with a canvas that keeps the
// listeners it is given; the fingers are sent to those listeners and the camera is read from G3._debug.cam. The events are made here in the
// order a browser sends them, isPrimary on the first finger of a touch only; tests/knip3d.py does the same with touches from Chromium.
import { readFileSync } from 'node:fs';

// the parts of G3 in the template's order, as they are in the page
const page = readFileSync(new URL('../../src/index.html', import.meta.url), 'utf8');
export const scripts = [...page.matchAll(/@include\((js\/(?:figpose\.js|vessel3d\.js|deckcrew\.js|view3d\/[^)]+))\)/g)].map(m => m[1]);

// the two names G3 takes from the interface here: the banners' measure (ui/10r-sponsor.js) and the camera's left and right (ui/08-actions.js: 1 unless turned round)
globalThis.SPM = {pl:{}}; globalThis.camTurnSign = () => 1;

const noop = () => {}, heard = {};
const el = () => ({style:{}, dataset:{}, classList:{add:noop, remove:noop, toggle:noop, contains:() => false}, addEventListener:noop, appendChild:noop, setAttribute:noop,
  querySelector:() => null, querySelectorAll:() => [], getContext:() => null});
const canvas = Object.assign(el(), {addEventListener:(k, f) => { (heard[k] = heard[k] || []).push(f); }, setPointerCapture:noop});
export const stubs = {location:{hash:'', search:'', hostname:'localhost'},
  document:{...el(), getElementById:id => id === 'gl' ? canvas : id === 'mapwrap' || id === 'labels' ? el() : null, createElement:el, body:el(), documentElement:el(), head:el(), hidden:false, visibilityState:'visible'}};

export default function (t){
  const cam = t.K.G3._debug.cam;
  for (const k of ['pointerdown', 'pointermove', 'pointerup', 'pointercancel']) t.ok(heard[k] && heard[k].length, '3D-bildet lytter på ' + k);

  let id = 1;   // (a new touch has a new pointerId, as in the browsers)
  const send = (kind, p, i, x) => heard[kind].forEach(f => f({pointerId:p + i, pointerType:'touch', isPrimary:i === 0, clientX:x, clientY:300}));
  // a touch: the fingers' x in each step; end: what the page hears when they are lifted (null: nothing, the lift is lost)
  const touch = (path, end) => {
    const p = id; id += path[0].length;
    path[0].forEach((x, i) => send('pointerdown', p, i, x));
    for (const step of path.slice(1)) step.forEach((x, i) => send('pointermove', p, i, x));
    if (end) path[path.length - 1].forEach((x, i) => send(end, p, i, x));
  };
  const steps = [0, 1, 2, 3, 4, 5], one = steps.map(k => [450 + 24 * k]), two = steps.map(k => [400 - 10 * k, 500 + 10 * k]);   // 120 px to the right; from 100 to 200 px apart
  const round = (helm, name) => {
    Object.assign(cam, {helm, yaw:0.5, pitch:0.3, hy:0, hp:0, zoom:1, dist:40});
    touch(one, 'pointerup');
    t.near(helm ? cam.hy : cam.yaw - 0.5, helm ? -0.6 : -0.72, 0.001, name + ': én finger snur kameraet');
    t.near(helm ? cam.zoom : cam.dist / 40, 1, 0.001, name + ': én finger zoomer ikke');
    Object.assign(cam, {zoom:1, dist:40});
    touch(two, 'pointerup');
    t.near(helm ? cam.zoom : 40 / cam.dist, 2, 0.001, name + ': to fingre zoomer til det dobbelte');
  };
  for (const [helm, where] of [[false, 'rundt båten'], [true, 'på brua']]){
    round(helm, where);
    touch(one, 'pointercancel'); round(helm, where + ', etter en avbrutt berøring');
    touch(one, null); round(helm, where + ', etter et løft som ble borte');
    touch(two, null); round(helm, where + ', etter to løft som ble borte');
  }
}
