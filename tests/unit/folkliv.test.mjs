// From one pose to the next, the eyes, the breath and the weight (FB8, first part, 25.12.2026; deckcrew.js LIV, livEase, livTurn,
// livSpring, livWeight, livGlance; docs/systemer/folk-bevegelsen.md). Jonas: «Se på hvordan animasjonene til mannskapet fungerer, og om det kan forbedres mye».
export const scripts = ['js/figpose.js', 'js/deckcrew.js'];
export default function (t){
  const {LIV, livChan, livEase, livTurn, livSpring, livWeight, livGlance, livBreath, livElbow, livState, livBack, figRot, figMul3, figT3, figAxis} = t.K, M = LIV.KNOCK.m, w = LIV.W.hand;
  // a way with a break in it: along x at 0.5 m/s, and at 1 s 42 cm over to the side and back again the other way (the old jig's hands)
  const way = s => s < 1 ? [0.5 * s, 0, 0] : [0.5 - 0.3 * (s - 1), 0.42, 0];
  const run = (fps, f, T) => { const c = livChan(3), out = []; for (let i = 0; i <= Math.round(T * fps); i++){ const x = f(i / fps), o = livEase(c, x, i ? 1 / fps : -1, w, M); out.push([x[0] + o[0], x[1] + o[1], x[2] + o[2]]); } return out; };
  const len = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), most = P => P.reduce((m, p, i) => i ? Math.max(m, len(p, P[i - 1])) : 0, 0);

  // 1. the break: 42 cm at once before, under 4 cm a frame at 120 a second after, and the hand is there in half a second
  { const P = run(120, way, 2); t.ok(len(way(1), way(1 - 1 / 120)) > 0.4, 'stillingen selv flytter hånda 42 cm på ett bilde'); t.ok(most(P) < 0.04, 'med overgangen går hånda høyst 4 cm på 1/120 s (' + (most(P) * 100).toFixed(1) + ' cm)');
    t.ok(len(P[180], way(1.5)) < 0.01, 'et halvt sekund etter er den framme (' + (len(P[180], way(1.5)) * 1000).toFixed(1) + ' mm fra)');
    // (no jerk: the speed goes over evenly too, no more than 1 m/s from one frame to the next)
    let kn = 0; for (let i = 2; i < P.length; i++) kn = Math.max(kn, Math.hypot(...[0, 1, 2].map(k => P[i][k] - 2 * P[i - 1][k] + P[i - 2][k])) * 120); t.ok(kn < 1, 'farten rykker ikke (største endring ' + kn.toFixed(2) + ' m/s fra bilde til bilde)'); }
  // 2. an even way is left alone: no lag, so a hand is on its thing
  { const f = s => [0.3 + 0.1 * Math.sin(s * 7), 1 + 0.05 * Math.cos(s * 3), 0.2 * s], P = run(60, f, 3); let e = 0; P.forEach((p, i) => { e = Math.max(e, len(p, f(i / 60))); }); t.ok(e < 1e-9, 'en jevn bevegelse går urørt igjennom (' + (e * 1000).toFixed(3) + ' mm)'); }
  // 3. the same whatever the frame rate: 30 against 120 a second, at the same moments
  { const a = run(30, way, 2), b = run(120, way, 2); let d = 0; for (let i = 0; i < a.length; i++) d = Math.max(d, len(a[i], b[i * 4])); t.ok(d < 0.04, '30 og 120 bilder i sekundet gir samme vei, innen 4 cm underveis (' + (d * 100).toFixed(1) + ' cm)'); }
  // 3b. however the poses jump about and however slow the frames come, what is drawn stays among the poses: never thrown out past them
  // (tests/lemmer.py 25.12.2026: at a few frames a second a hand was carried 3 m off and the back bent 94 degrees)
  { let out = 0; for (const fps of [8, 12, 15, 20, 24, 30, 45, 60, 120]) for (let k = 0; k < 6; k++){ const c = livChan(1); let x = 0, v = 0, seed = k * 97 + fps;
      const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
      for (let i = 0; i < 900; i++){ const dt = (i % 40 === 7 ? 3 : 1) / fps; if (rnd() < 0.12){ x = rnd(); v = (rnd() - 0.5) * 6; } x += v * dt; if (x < 0 || x > 1){ v = -v; x = Math.max(0, Math.min(1, x)); }
        const s = x + livEase(c, [x], i ? (dt > LIV.GAP ? -1 : dt) : -1, w, M)[0]; out = Math.max(out, -s, s - 1); } }
    t.ok(out < 0.3, 'hopper stillingene mellom 0 og 1 m, kastes hånda aldri mer enn 30 cm utenfor, fra 8 til 120 bilder i sekundet (' + (out * 100).toFixed(0) + ' cm)'); }
  // 4. a frame drawn twice (no time gone), and one who has not been drawn for a while
  { const c = livChan(1); livEase(c, [0], -1, w, M); livEase(c, [0], 1 / 60, w, M); const a = livEase(c, [0.5], 1 / 60, w, M)[0], b = livEase(c, [0.5], 0, w, M)[0]; t.eq(a, b, 'samme bilde tegnet to ganger gir samme stilling'); t.near(a, -0.5, 1e-9, 'på bildet der stillingen bytter, står hånda der den var');
    t.eq(livEase(c, [0.9], -1, w, M)[0], 0, 'den som ikke har vært tegnet på en stund, står rett i stillingen'); }
  // 5. a hand turned half round: every frame a small turn, all the way, and never through nothing
  { const c = livChan(3), A = figRot([0, 1, 0], 10), B = figRot([0, 1, 0], 190); let p = A, big = 0; livTurn(c, A, -1, LIV.W.grip); livTurn(c, A, 1 / 120, LIV.W.grip);
    for (let i = 0; i < 90; i++){ const q = livTurn(c, B, 1 / 120, LIV.W.grip) || B; big = Math.max(big, figAxis(figMul3(q, figT3(p))).deg); p = q; } t.ok(big < 12, 'en hånd som snus en halv omgang, vris høyst 12° på 1/120 s (' + big.toFixed(1) + '°)'); t.ok(figAxis(figMul3(p, figT3(B))).deg < 0.5, 'og er helt snudd etter tre kvart sekund'); }
  // 5b. an elbow over to the other side of the arm: round the line from the shoulder to the wrist, never through it, the arm as long all the way
  { const q = livState(1).elbow[0], S = [0, 1.4, 0], W = [0.05, 0.95, -0.2], u = [W[0] - S[0], W[1] - S[1], W[2] - S[2]], L = Math.hypot(...u), n = u.map(v => v / L), a = [n[1], -n[0], 0], l = Math.hypot(...a), side = a.map(v => v / l), at = s => [0, 1, 2].map(i => S[i] + u[i] / 2 + side[i] * 0.13 * s);
    let p = livElbow(q, at(1), S, W, -1, w), big = 0, off = 0, thin = 1; livElbow(q, at(1), S, W, 1 / 120, w);
    for (let i = 0; i < 90; i++){ const e = livElbow(q, at(-1), S, W, 1 / 120, w), m = [0, 1, 2].map(k => S[k] + u[k] / 2); big = Math.max(big, len(e, p)); off = Math.max(off, Math.abs(len(e, S) - len(at(1), S))); thin = Math.min(thin, len(e, m)); p = e; }
    t.ok(big < 0.05, 'en albue som skal over på andre siden, går høyst 5 cm på 1/120 s (' + (big * 100).toFixed(1) + ' cm, 26 cm før)'); t.ok(off < 1e-9 && thin > 0.129, 'rundt armen og ikke gjennom den, og overarmen er like lang hele veien'); t.ok(len(p, at(-1)) < 0.003, 'og kommer fram'); }
  // 6. the spring of the head: a little behind, settles, and the same at 30 as at 120 a second
  { const H = LIV.HEAD, f = fps => { const s = {q:0, v:0}, o = []; for (let i = 0; i < fps * 2; i++) o.push(livSpring(s, 1, 1 / fps, H.w, H.z)); return o; }, a = f(30), b = f(120); t.ok(a[2] < 0.35, 'hodet henger litt etter (etter 0,1 s er det ' + (a[2] * 100).toFixed(0) + ' % av veien)'); t.near(a[59], 1, 0.001, 'og kommer fram'); t.near(a[14], b[59], 1e-9, 'like langt ved 30 og 120 bilder i sekundet'); }
  // 6b. the back is heavy: a hand down in the tub and up again every 0.7 s (12 and 45 degrees, as the baiting has it), and he goes down
  // at a person's speed and comes up slower than the pose (the baiter's own lean over the tub is in his pose, egnLean); done, he straightens up
  { const D = 180 / Math.PI, m = livState(1), f = s => (s % 0.7 < 0.2 ? 45 : 12) / D, o = []; livBack(m, f(0), -1, true); for (let i = 1; i <= 600; i++) o.push(livBack(m, i <= 480 ? f(i / 120) : 5 / D, 1 / 120, i <= 480) * D);
    const sp = o.slice(1).map((v, i) => Math.abs(v - o[i]) * 120), late = o.slice(240, 480); t.ok(Math.max(...sp) < 130, 'ryggen bøyes høyst 130 grader i sekundet (' + Math.max(...sp).toFixed(0) + ')');
    t.ok(Math.max(...late) - Math.min(...late) < 26, 'og går kortere fram og tilbake enn stillingen: høyst 26 grader (' + (Math.max(...late) - Math.min(...late)).toFixed(1) + ', stillingen selv 33)'); t.ok(Math.min(...late) > 14 && Math.max(...late) < 46, 'aldri lenger enn stillingen (' + Math.min(...late).toFixed(0) + '–' + Math.max(...late).toFixed(0) + ' grader)'); t.near(o[599], 5, 1.5, 'og retter seg når det er gjort'); }
  // 7. nobody in step: two people's weight, breath and eyes over five minutes
  { let same = 0, n = 0, turns = 0, rest = 0, wmax = 0, last = livWeight(0, 1), glance = 0; const N = 3000;
    for (let i = 1; i < N; i++){ const s = i * 0.1, a = livWeight(s, 1), b = livWeight(s, 2); n++; if (Math.abs(a - last) > 1e-6 && Math.abs(b - livWeight(s - 0.1, 2)) > 1e-6) same++; if (Math.abs(a - last) > 1e-6) turns++; else rest++; wmax = Math.max(wmax, Math.abs(a - last)); last = a; if (livGlance(s, 1, true)) glance++; }
    t.ok(rest > n * 0.5, 'han står i ro på det ene beinet det meste av tida (' + (rest / n * 100).toFixed(0) + ' %)'); t.ok(turns > n * 0.08, 'og flytter vekten jevnlig (' + (turns / n * 100).toFixed(0) + ' % av tida)'); t.ok(same < n * 0.12, 'to personer flytter den sjelden samtidig (' + (same / n * 100).toFixed(0) + ' %)'); t.ok(wmax < 0.25, 'flyttingen er jevn, ingen hopp (' + wmax.toFixed(2) + ' på 0,1 s)');
    t.ok(glance > n * 0.05 && glance < n * 0.25, 'i arbeid ser han opp av og til (' + (glance / n * 100).toFixed(0) + ' % av tida)'); let step = 0, pairs = 0; for (let a = 1; a < 9; a++) for (let b = a + 1; b < 9; b++){ let d = 0; for (let i = 0; i < 40; i++) d = Math.max(d, Math.abs(livBreath(i * 0.1, a) - livBreath(i * 0.1, b))); pairs++; if (d < 0.3) step++; } t.ok(step < pairs * 0.2, 'og de puster ikke i takt (' + step + ' av ' + pairs + ' par puster likt)'); }
}
