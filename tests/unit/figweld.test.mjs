// The people where the driver does not link the program with the bones (25.12.2026, Jonas: «Jeg vil at du sletter de gamle for godt»): the
// same figure bent on the processor (view3d/12-skiff.js figBend) instead of the old one in loose parts. Its mesh is welded first
// (vessel3d.js figWeld: identical corners once, with an index), so a figure costs a fraction of the bending, and figSkin writes into the
// same arrays every time. Checked for a man and a woman with everything on: every corner of the whole mesh is found again through the
// index with the same place, normal, colour, bones and weights; there are under 65 536 of them (a 16-bit index) and fewer than half as
// many as in the mesh; and a welded figure bent in a pose is the whole one bent in it, float for float, into the arrays given.
// Seen red 25.12.2026: with the colour left out of what makes two corners the same, «farge 5162» (a corner on a colour's border took its neighbour's).
export const scripts = ['js/vessel3d.js', 'js/figpose.js'];
export const data = true;
export default function (t){
  const K = t.K;
  for (const b of ['m', 'f']){
    const L = Object.assign(K.lookDefault(), {b, ht:'beanie', hs:'long', bd:b === 'm' ? 'full' : 'none', tp:'oilskin'}), M = K.figMesh(L, {}), W = K.figWeld(M), off = {p:0, n:0, c:0, j:0, w:0};
    t.ok(W && W.cnt < 65536 && W.cnt < M.cnt / 2 && W.ix.length === M.cnt && W.sex === b, `${b}: ${M.cnt} hjørner sveiset til ${W && W.cnt}`);
    for (const [k, n] of [['p', 3], ['n', 3], ['c', 4], ['j', 4], ['w', 4]]) for (let i = 0; i < M.cnt; i++) for (let a = 0; a < n; a++) if (M[k][i * n + a] !== W[k][W.ix[i] * n + a]){ off[k]++; break; }
    t.ok(!Object.values(off).some(v => v), `${b}: hvert hjørne finnes igjen gjennom indeksen` + (Object.values(off).some(v => v) ? `: ulike sted ${off.p}, normal ${off.n}, farge ${off.c}, bein ${off.j}, vekt ${off.w}` : ''));
    const sk = K.figSkelOf(b), P = K.figPoses(sk)['bøyd over rekka'], B = K.figPose(sk, P.local, P.root).M, whole = K.figSkin(M.p, M.n, M.j, M.w, B), out = {p:new Float32Array(W.cnt * 3), n:new Float32Array(W.cnt * 3)}, weld = K.figSkin(W.p, W.n, W.j, W.w, B, out); let d = 0;
    for (let i = 0; i < M.cnt; i++) for (let a = 0; a < 3; a++) if (whole.p[i * 3 + a] !== out.p[W.ix[i] * 3 + a] || whole.n[i * 3 + a] !== out.n[W.ix[i] * 3 + a]) d++;
    t.ok(d === 0 && weld.p === out.p && weld.n === out.n, `${b}: bøyd over rekka er den sveisede lik den hele, i tabellene den fikk`, d);
  }
  t.ok(K.figWeld({p:new Float32Array(3 * 65600).map((v, i) => i), n:new Float32Array(3 * 65600), c:new Float32Array(4 * 65600), j:new Uint8Array(4 * 65600), w:new Uint8Array(4 * 65600), cnt:65600}) === null, 'flere enn 65 535 ulike hjørner: ingen 16-bits indeks (da tegnes den hele)');
}
