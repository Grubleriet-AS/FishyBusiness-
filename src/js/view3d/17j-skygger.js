  // ---------- the shadows of houses, quays, boats and people (steg 322, docs/planer/bygg-2.md L1) ----------
  // Until now the only shadow on anything was the land's (sunGrid, 04-vec-packs.js): a boat, a quay and the people on it lit the ground
  // round them as if they were not there, and hung over it. Here the light looks at the harbour first, into a depth texture (a shadow
  // map), and the lit shaders ask it at each point whether something stands between the point and the light.
  // Layers of one texture array:
  //   0  what stands still round the boat (the harbour's buildings and quays, the houses, the naust): drawn again only when the light has
  //      moved a step, the boat has moved on or a model has come in, so it costs next to nothing a frame;
  //   1  what moves (the own boat, her gear and her people, the hands on the quay, the boats alongside): what the frame drew with drawN and
  //      drawFig is noted (shNote) and drawn again from the light before the next frame. The layer hangs on the boat, so the frame it is
  //      late does not show;
  //   2  as 0 but far out, on Høy and Ultra.
  // Under a grey sky there is no sun to shade: the map is drawn from straight above instead, coarse and soft, and takes from the sky's own
  // light, so a hull, a quay and a pair of boots still darken what is under them.
  // Nothing of it is in the way of the start, and nothing depends on it: the programs start as they were, and when the view has drawn for
  // a few seconds each is made once more with the shadow in it (shText) and changed in place, one a frame. A driver that refuses one
  // leaves that one as it was; one that refuses the map itself, and WebGL 1, leave all of them. #skygge0 in the address turns it off,
  // #skyggebad gives the driver a shader it cannot take (tests/skyggetest.py), #skygge1 keeps it on where the frames are slow.
  const SHD = {want:!/skygge0/.test(location.hash) && !PGFX.off.near, bad:/skyggebad/.test(location.hash), keep:/skygge1/.test(location.hash), st:'', why:'', on:false, P:null, PS:null, tex:null, fb:null, n:0, lay:0, lvl:-1, t0:0, k:0,
    list:[], q:[], rec:false, note:[], nn:0, was:[], ws:0, L:new Float32Array(9), dir:null, dkey:'', mode:0, S:[null, null, null], fr:0, draws:0, sdraws:0, tris:0, ms:0, up:0, no:0};
  // by the level: the texture's side, how far out layer 0 and 2 reach (m), how many frames between two pictures of what moves, how soft (texels)
  const SHLV = [{n:1024, r:64, f:0, ev:3, t:0}, {n:1024, r:80, f:0, ev:2, t:1}, {n:2048, r:100, f:420, ev:1, t:1.1}, {n:2048, r:110, f:600, ev:1, t:1.1}], SHU = 13, SHZ = 220;
  const SHGL = 'precision highp sampler2DArrayShadow;uniform sampler2DArrayShadow uShM;uniform mat3 uShL;uniform vec4 uShA;uniform vec4 uShB;uniform vec4 uShF;uniform vec4 uShK;uniform vec4 uShN;uniform vec3 uShO;' +
    // one layer: o.xyz the point's offset, o.w one over the layer's width. 1 in the light, 0 in the shadow; out to 1 at the layer's edge
    'float shP(vec3 q,vec4 o,float l){vec3 p=vec3(q.xy*o.w,q.z*uShK.y)+o.xyz;vec2 a=abs(p.xy-0.5);float e=max(a.x,a.y);if(e>0.49||p.z>0.999||p.z<0.001)return 1.0;vec2 c=p.xy*uShK.w;float r=uShK.z,s;' +
    'if(r>0.0){s=0.2*(texture2D(uShM,vec4(c,l,p.z))+texture2D(uShM,vec4(c+vec2(r,r*0.4),l,p.z))+texture2D(uShM,vec4(c+vec2(-r*0.4,r),l,p.z))+texture2D(uShM,vec4(c+vec2(-r,-r*0.4),l,p.z))+texture2D(uShM,vec4(c+vec2(r*0.4,-r),l,p.z)));}' +
    'else s=texture2D(uShM,vec4(c,l,p.z));return mix(s,1.0,smoothstep(0.4,0.49,e));}' +
    // (the point is moved out from its own face by a little over the map's grain, uShO, or the face shades itself in stripes)
    // x: how much of the sun reaches the point, y: how much of the sky's light
    'vec2 shV(vec3 v){float d2=dot(v,v);if(uShN.w<=0.0||d2>uShN.x)return vec2(1.0);vec3 q=uShL*v,n=normalize(cross(dFdx(v),dFdy(v)));n=uShL*(dot(n,v)>0.0?-n:n);float s=min(shP(q+n*uShO.x,uShA,0.0),shP(q+n*uShO.y,uShB,1.0));if(uShN.z>0.5&&s>0.0){vec3 p=q*uShA.w+uShA.xyz;vec2 a=abs(p.xy-0.5);float e=max(a.x,a.y);' +
    'if(e>0.4)s=min(s,mix(1.0,shP(q+n*uShO.z,uShF,2.0),smoothstep(0.4,0.49,e)));}s=1.0-(1.0-s)*uShN.w;return vec2(mix(1.0,s,uShK.x),mix(1.0,s,uShN.y));}';
  const SHSUN = 'vec3 sunC=uSunCol*';
  // a lit shader (SUNV) with the shadow in it: the sun's light and the sky's, each with its share left
  const shText = fs => { const i = fs.indexOf('void main(){'); if (i < 0 || !fs.includes(SHSUN) || !/uniform vec3 uAmb;/.test(fs)) return null;
    return fs.slice(0, i) + SHGL + 'void main(){vec2 shS=shV(vW);vec3 ambC=uAmb*shS.y;' + fs.slice(i + 12).replace(/\buAmb\b/g, 'ambC').replace(SHSUN, SHSUN + 'shS.x*'); };
  // every program made is offered here (01-shaders.js progEnd): the lit ones are kept on the list, and come in turn when the shadows are on
  function shProg(P, src){ if (!SHD.want || !GL2 || !src || !src.fs.includes(SHSUN) || src.nm === 'sjø langt' || /^sjø middels|^enkel|^prøve/.test(src.nm)) return; const e = {P, src, st:0}; SHD.list.push(e); if (SHD.on) SHD.q.push(e); }
  // the uniforms the old program has, over to the new (samplers and what is set only once)
  function shCopy(A, B){
    gl.useProgram(B.p);
    for (const k in A.u){ const lb = B.u[k]; if (!lb) continue; const v = gl.getUniform(A.p, A.u[k]), T = SHTY[k];
      if (typeof v === 'number' || typeof v === 'boolean'){ T ? gl.uniform1i(lb, v) : gl.uniform1f(lb, v); } else if (v && v.length === 2) gl.uniform2fv(lb, v); else if (v && v.length === 3) gl.uniform3fv(lb, v); else if (v && v.length === 4) gl.uniform4fv(lb, v); else if (v && v.length === 16) gl.uniformMatrix4fv(lb, false, v); }
  }
  let SHTY = {};   // (the samplers' and whole numbers' names of the program being changed)
  const shInts = p => { const o = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++){ const f = gl.getActiveUniform(p, i); if (f.type !== gl.FLOAT && f.type !== gl.FLOAT_VEC2 && f.type !== gl.FLOAT_VEC3 && f.type !== gl.FLOAT_VEC4 && f.type !== gl.FLOAT_MAT3 && f.type !== gl.FLOAT_MAT4) o[f.name.replace(/\[0\]$/, '')] = 1; } return o; };
  async function shUpgrade(e){
    const {P, src} = e, fs = shText(src.fs); if (!fs){ e.st = -1; return; }
    // (the sea is the heaviest program and the one drivers refuse: only on Middels and up, and only where it compiles on the driver's own threads)
    // a driver that has refused two of them is not asked for the rest: those things are drawn as before, without a shadow on them
    if (SHD.no > 1){ e.st = -1; return; } if (/^sjø/.test(src.nm) && ((!KPSC && !SHD.keep) || QUAL.lvl < 1 || P.lite || P.far || P.mid)){ e.st = 0; return; }
    try { const Q = progStart(src.vs, SHD.bad ? 'ikke glsl;' : fs, src.attrs, src.nm + ' skygge'); await progWait([Q]); if (gl.isContextLost()) return; const B = progEnd(Q, true);
      SHTY = shInts(B.p); shCopy(P, B); gl.useProgram(B.p); gl.uniform1i(B.u.uShM, SHU); const old = P.p; P.p = B.p; P.u = B.u; gl.deleteProgram(old); e.st = 1; SHD.up++; }
    catch (x){ e.st = -1; if (gl.isContextLost()) return; SHD.no++; SHD.why = src.nm + ': ' + String(x && x.message || x).slice(0, 200); console.warn('3D skygge: programmet tegnes uten', SHD.why);
      if (SHD.no === 1 && typeof cloudErr === 'function') cloudErr('3D skyggene virket ikke for ' + src.nm + ', det tegnes som før · ' + GPU, 'view3d skygge', SHD.why); }
  }
  // the map's texture for the level, all of it lit
  function shMapTex(){
    const Q = SHLV[QUAL.lvl], lay = Q.f ? 3 : 2; if (SHD.tex && SHD.n === Q.n && SHD.lay === lay){ SHD.lvl = QUAL.lvl; return; }
    if (SHD.tex) gl.deleteTexture(SHD.tex); const T = gl.TEXTURE_2D_ARRAY; SHD.tex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + SHU); gl.bindTexture(T, SHD.tex);
    gl.texStorage3D(T, 1, gl.DEPTH_COMPONENT16, Q.n, Q.n, lay); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(T, k, v);
    gl.activeTexture(gl.TEXTURE0); SHD.n = Q.n; SHD.lay = lay; SHD.lvl = QUAL.lvl; SHD.S = [null, null, null]; if (!SHD.fb) SHD.fb = gl.createFramebuffer();
  }
  // two seconds after the view began to draw: the map's own programs and a trial of drawing into it, then the lit programs in turn
  async function shStart(){
    SHD.st = 'lager'; const no = why => { SHD.st = 'av'; SHD.why = why; SHD.on = false; };
    try {
      const FS = 'precision mediump float;void main(){}', D = await programA('attribute vec3 aPos;uniform mat4 uVP;uniform mat4 uM;void main(){gl_Position=uVP*(uM*vec4(aPos,1.0));}', FS, ['aPos'], 'skygge');
      let F = null; if (PRGS) try { F = await programA(figGL(FIGNB) + 'attribute vec3 aPos;attribute vec4 aCol;uniform mat4 uVP;uniform mat4 uM;void main(){gl_Position=uVP*(uM*vec4(figP(aPos),1.0));}', FS, ['aPos', 'aNor', 'aCol', 'aJ', 'aW'], 'skyggebein'); } catch (e){ if (gl.isContextLost()) throw e; }   // (without it the people cast none)
      if (!GLOK || gl.isContextLost()) return no('konteksten'); SHD.P = D; SHD.PS = F; shMapTex();
      gl.bindFramebuffer(gl.FRAMEBUFFER, SHD.fb); gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, SHD.tex, 0, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      if (!ok) return no('rammen'); for (let i = 0; i < SHD.lay; i++) shLayer(i, () => {});
      SHD.on = true; SHD.st = 'på'; SHD.q = SHD.list.filter(e => e.st === 0); SHD.t0 = performance.now(); shNext();
    } catch (e){ no(String(e && e.message || e).slice(0, 200)); console.warn('3D skygge: ingen skygger', SHD.why); if (!gl.isContextLost() && typeof cloudErr === 'function') cloudErr('3D skyggene virket ikke, bildet er som før · ' + GPU, 'view3d skygge', SHD.why); }
  }
  let SHBUSY = false;
  function shNext(){ if (SHBUSY || !SHD.q.length) return; SHBUSY = true; const e = SHD.q.shift(); shUpgrade(e).finally(() => { SHBUSY = false; }); }
  // a layer drawn into: the frame's own state is put back after it (drawn before the frame's first pass)
  function shLayer(i, fn){
    gl.bindFramebuffer(gl.FRAMEBUFFER, SHD.fb); gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, SHD.tex, 0, i); const m = SHD.mode === 2 ? SHD.n >> 2 : SHD.n;
    gl.viewport(0, 0, SHD.n, SHD.n); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); gl.clearDepth(1); gl.clear(gl.DEPTH_BUFFER_BIT); gl.viewport(0, 0, m, m);
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.4, 3); try { fn(); } finally { gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindFramebuffer(gl.FRAMEBUFFER, null); }
  }
  // the light's own axes for the direction d (towards the light): x and y across it, z along it, away from the light
  function shAxes(d){ const u = Math.abs(d[1]) > 0.99 ? [0, 0, 1] : [0, 1, 0]; let r = [u[1] * d[2] - u[2] * d[1], u[2] * d[0] - u[0] * d[2], u[0] * d[1] - u[1] * d[0]]; const l = Math.hypot(...r); r = r.map(v => v / l); const s = [d[1] * r[2] - d[2] * r[1], d[2] * r[0] - d[0] * r[2], d[0] * r[1] - d[1] * r[0]]; return [r, s, [-d[0], -d[1], -d[2]]]; }
  const shDot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  // eye-relative points to the layer's clip space: the layer's anchor A, its half width R
  function shVP(A, eye, R){ const X = SHD.ax, o = [eye[0] - A[0], eye[1] - A[1], eye[2] - A[2]], m = new Float32Array(16), k = [1 / R, 1 / R, 1 / SHZ]; for (let i = 0; i < 3; i++){ for (let j = 0; j < 3; j++) m[j * 4 + i] = X[i][j] * k[i]; m[12 + i] = shDot(X[i], o) * k[i]; } m[15] = 1; return m; }
  const shOff = (S, eye) => { const X = SHD.ax, o = [eye[0] - S.A[0], eye[1] - S.A[1], eye[2] - S.A[2]], w = 0.5 / S.R; return [shDot(X[0], o) * w + 0.5, shDot(X[1], o) * w + 0.5, shDot(X[2], o) * 0.5 / SHZ + 0.5, w]; };
  const SHV = {A:new Float32Array(4), B:new Float32Array(4), F:new Float32Array(4), K:new Float32Array(4), R:new Float32Array(4), O:new Float32Array(3)};
  // the frame's shadows for a program that has them (airSet calls it for every lit program)
  function shSet(u){ gl.uniformMatrix3fv(u.uShL, false, SHD.L); gl.uniform4fv(u.uShA, SHV.A); gl.uniform4fv(u.uShB, SHV.B); gl.uniform4fv(u.uShF, SHV.F); gl.uniform4fv(u.uShK, SHV.K); gl.uniform4fv(u.uShN, SHV.R); gl.uniform3fv(u.uShO, SHV.O); }
  function shMesh(m, M, P){
    if (!m) return; if (m.parts){ for (const q of m.parts) shMesh(q, M, P); return; } const n = m.n; if (!n) return;
    gl.uniformMatrix4fv(P.u.uM, false, m.o ? relM(m) : M); gl.enableVertexAttribArray(0);
    if (m.vb){ gl.bindBuffer(gl.ARRAY_BUFFER, m.vb); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 36, 0); } else attr(0, m.pb, 3);
    if (m.ib){ gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, m.ib); gl.drawElements(gl.TRIANGLES, n, m.i32 ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, 0); } else gl.drawArrays(gl.TRIANGLES, 0, n);
    SHD.draws++; SHD.tris += n / 3;
  }
  // what stands still within R of A, as the frame draws it
  function shStill(A, eye, R, VP){
    const P = SHD.P, TM = model(-eye[0], -eye[1], -eye[2], 0, 0, 0); gl.useProgram(P.p); for (let i = 1; i < 8; i++) gl.disableVertexAttribArray(i); gl.uniformMatrix4fv(P.u.uVP, false, VP);
    const near = (x, z, r) => Math.hypot(x - A[0], z - A[2]) < R * 1.5 + r;
    if (unitModel()) for (const U of UNITA) if (near(U.o[0], U.o[1], 70)){ const M = unitBody(U); const nr = M && M.near && M.near.vb; if (M) shMesh(nr ? M.near : M.far, unitMat(U, eye), P); if (U.l) shMesh(unitWing(U, nr), unitMat(U, eye), P); }
    for (const s of sitesNow()) if (near(s.o[0], s.o[1], 30)){ const M = siteModel(s.v || s.k); if (M) shMesh(M.near && M.near.vb ? M.near : M.far, siteMat(s, eye), P); }
    for (const c of CH.values()) if (c.mesh && c.bb && c.bb[0] < A[0] + R * 1.5 && c.bb[3] > A[0] - R * 1.5 && c.bb[2] < A[2] + R * 1.5 && c.bb[5] > A[2] - R * 1.5) { shMesh(c.mesh, TM, P); if (c.htr) shMesh(c.htr, TM, P); if (c.hj) shMesh(c.hj, TM, P); }
    if (STATN) shMesh(STATN, TM, P); shMesh(STAT, TM, P); for (const s of TST.values()) if (s.mesh) shMesh(s.mesh, TM, P);
  }
  // ---------- what moves: the frame's own draw calls, noted ----------
  // (drawN and drawFig are 12-skiff.js': wrapped, not changed. A mesh that stands still has st set, and is in layer 0)
  { const n0 = drawN, f0 = drawFig;
    drawN = function(m, M){ n0(m, M); if (SHD.rec && m && !m.fig2 && !m.st) shNote(m, m.o ? relM(m) : M, null); };
    drawFig = function(f, Mb, M, on){ f0(f, Mb, M, on); if (!SHD.rec) return; if (f.cpu){ const s = on ? null : f.cpu.last; if (s) shNote({pb:s.pb, ib:f.cpu.ib, n:f.cpu.n}, M, null); } else if (SHD.PS) shNote(f, M, Mb); }; }
  function shNote(m, M, Mb){
    const x = M[12] - SHD.fx, y = M[13] - SHD.fy, z = M[14] - SHD.fz; if (x * x + y * y + z * z > SHD.r2) return; const N = SHD.note; let e = N[SHD.nn]; if (!e) e = N[SHD.nn] = {m:null, M:new Float32Array(16), B:null, b:null};
    SHD.nn++; e.m = m; e.M.set(M); if (Mb){ if (!e.b || e.b.length !== Mb.length) e.b = new Float32Array(Mb.length); e.b.set(Mb); e.B = e.b; } else e.B = null;
  }
  // the note begins with the boat and ends after the boats round her (24-cinema.js)
  function shRec(on, eye){
    if (!on){ if (SHD.rec){ SHD.rec = false; SHD.have = {n:SHD.nn, A:SHD.nA, eye:SHD.nE}; } return; }
    if (!SHD.on || SHD.st !== 'på' || !SHD.ax || SHD.fr % SHLV[QUAL.lvl].ev) return; const R = shMoveR(), F = shFocus(); SHD.rec = true; SHD.nn = 0; SHD.nA = F; SHD.nE = eye.slice(); SHD.fx = F[0] - eye[0]; SHD.fy = F[1] - eye[1]; SHD.fz = F[2] - eye[2]; SHD.r2 = (R * 1.4 + 12) ** 2;
  }
  const shFocus = () => SHOW ? [SHOW.x, 2, SHOW.z] : [bv.x, bv.y + 2, bv.z], shMoveR = () => { const V = VESSELS[SHOW ? SHOW.t : vtype()] || {}; return clamp((V.len || 10) * 0.56 + 5.5, 11, 60); };
  function shMove(){
    const H = SHD.have; if (!H) return; SHD.have = null; SHD.last = H; const R = shMoveR(), VP = shVP(H.A, H.eye, R); SHD.draws = 0; SHD.tris = 0;
    shLayer(1, () => { const P = SHD.P, F = SHD.PS; gl.useProgram(P.p); for (let i = 1; i < 8; i++) gl.disableVertexAttribArray(i); gl.uniformMatrix4fv(P.u.uVP, false, VP); let fig = 0;
      for (let i = 0; i < H.n; i++){ const e = SHD.note[i]; if (e.B){ fig++; continue; } if (e.m.pb && gl.isBuffer(e.m.pb)) shMesh(e.m, e.M, P); }
      if (fig && F){ gl.useProgram(F.p); gl.uniformMatrix4fv(F.u.uVP, false, VP); gl.enableVertexAttribArray(3); gl.enableVertexAttribArray(4);
        for (let i = 0; i < H.n; i++){ const e = SHD.note[i]; if (!e.B) continue; gl.uniformMatrix4fv(F.u.uM, false, e.M);
          for (const d of e.m.draws){ gl.uniform4fv(F.u.uB, figPal(e.B, d.bones)); attr(0, d.pb, 3); gl.bindBuffer(gl.ARRAY_BUFFER, d.jb); gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, d.wb); gl.vertexAttribPointer(4, 4, gl.UNSIGNED_BYTE, true, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, d.n); SHD.draws++; SHD.tris += d.n / 3; } }
        gl.disableVertexAttribArray(3); gl.disableVertexAttribArray(4); } });
    SHD.S[1] = {R}; SHD.mdraws = SHD.draws; SHD.mtris = SHD.tris;
  }
  // On Lav there is no lower level for the automatic quality to go to, so the device itself says whether it can carry a thing in the picture (the
  // shadows here, the buildings' surfaces in 07b-byggflater.js; and on Høy the mirror, 17l-speil.js): the middle frame of some seconds before it
  // comes and of as many with it, once each time the game is opened. More than 12 % slower, and slower than 45 frames a second: it goes, for as long
  // as the game is open. Nothing is kept on the device. T the trial, sec how long, on: the thing is in the picture in full, wait: not a frame to
  // count. true: leave it out of this frame
  function gfxProve(T, sec, on, wait, rdt, now){
    if (T.st === 'av') return true; if (T.st === 'ok') return false;
    if (T.st === 'med' && !on){ T.w = now + 800; return false; } if (wait || now < (T.w || 0) || document.hidden || rdt > 1.5) return T.st === 'før';
    T.a.push(rdt); T.t += rdt; if (T.t < sec || T.a.length < 12) return T.st === 'før';
    const m = T.a.sort((a, b) => a - b)[T.a.length >> 1] * 1000; T.a = []; T.t = 0; if (T.st === 'før'){ T.base = m; T.st = 'med'; T.w = now + 1500; return false; }
    T.with = m; T.st = shVerdict(T.base, m); return T.st === 'av';
  }
  const gfxTrial = w => ({st:'før', a:[], t:0, w});
  // (the surfaces first where a building is near: what they took is in the frame the shadows are measured against, flateFrame)
  const shTrial = (rdt, now) => gfxProve(SHD.T || (SHD.T = gfxTrial(now + 2000)), 5, SHD.k >= 1, SHD.q.length > 0 || SHBUSY || flateBusy(), rdt, now);
  const shVerdict = (before, after) => after > before * 1.12 && after > 1000 / 45 ? 'av' : 'ok';
  // before the frame's first pass: which light, which layers are to be drawn again, and the numbers the shaders get
  function shFrame(eye, dt, rdt){
    if (!SHD.want) return; const now = performance.now(); SHD.fr++;
    if (!SHD.st){ if (!GL2){ SHD.st = 'av'; SHD.why = 'WebGL 1'; return; } if (!SHD.t0){ SHD.t0 = now; return; } if (now - SHD.t0 > 2000 && PGFX.shadow !== false) shStart(); return; }
    if (!SHD.on) return; if (SHD.q.length) shNext(); const Q = SHLV[QUAL.lvl]; if (SHD.lvl !== QUAL.lvl){ shMapTex(); if (QUAL.lvl > 0) for (const e of SHD.list) if (e.st === 0 && !SHD.q.includes(e)) SHD.q.push(e); }
    const held = QUAL.lvl === 0 && !SHD.keep && shTrial(rdt, now);
    // the light: the sun or the moon where it is strong enough to throw a shadow, else the grey sky from above; the change goes by way of none
    const d = env.shadowDir, lm = c => c ? c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11 : 0, sun = d && d[1] > 0.02 && (env.cloud || 0) < (SHD.mode === 1 ? 0.86 : 0.78) && lm(env.sunCol) > lm(env.amb) * (SHD.mode === 1 ? 0.22 : 0.3), want = PGFX.shadow === false || SHD.off || held || !SHD.up ? 0 : sun ? 1 : 2;
    if (want !== SHD.mode){ SHD.k = Math.max(0, SHD.k - dt / 0.6); if (SHD.k <= 0){ SHD.mode = want; SHD.dkey = ''; } } else if (want) SHD.k = Math.min(1, SHD.k + dt / 0.8);
    if (!SHD.mode){ SHV.R[3] = 0; return; }
    if (d) SHD.sun = d;   // (the last light there was: with the sun down and no moon there is none, and the shadow it threw still fades out for half a second)
    const g = SHD.mode === 1 && SHD.sun || [0.12, 0.985, 0.12], st = Math.max(0.006, 0.02 * Math.min(1, g[1] * 2)), key = SHD.mode + ':' + g.map(v => Math.round(v / st)).join(',') + ':' + QUAL.lvl; let turned = false;
    if (key !== SHD.dkey && (!SHD.dkey || now - (SHD.dt || 0) > [2500, 1500, 700, 400][QUAL.lvl])){ SHD.dkey = key; SHD.dt = now; const l = Math.hypot(...g); SHD.ax = shAxes(g.map(v => v / l)); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) SHD.L[j * 3 + i] = SHD.ax[i][j]; turned = true; }
    const t0 = PROF.on || SHD.time ? performance.now() : 0, F = shFocus(), far = Math.hypot(eye[0] - F[0], eye[2] - F[2]) > 260 ? [eye[0], 2, eye[2]] : F;
    // layer 1: what the last frame drew (turned: noted once more under the new light)
    if (SHD.have) shMove(); else if (turned && SHD.last){ SHD.have = SHD.last; shMove(); }
    // layers 0 and 2: again when the light turned, the boat went on, or a model or a house came in
    let nb = 0; if (SHD.fr % 10 === 0 || turned || !SHD.S[0]){ for (const c of CH.values()) if (c.mesh) nb++; SHD.nb = nb + ':' + BYGGP.near + ':' + UNITA.length; }
    for (const [i, R, wait] of [[0, Q.r, [1500, 700, 300, 200][QUAL.lvl]], [2, Q.f, 3000]]){ if (!R) continue; const S = SHD.S[i];
      if (S && S.key === SHD.dkey && S.nb === SHD.nb && Math.hypot(S.A[0] - far[0], S.A[2] - far[2]) < R * 0.28) continue; if (S && S.key === SHD.dkey && now - S.t < wait) continue; if (S && i === 2 && S.key !== SHD.dkey && !turned && now - S.t < 200) continue;
      const A = [far[0], 2, far[2]]; SHD.draws = 0; SHD.tris = 0; shLayer(i, () => shStill(A, eye, R, shVP(A, eye, R))); SHD.S[i] = {A, R, key:SHD.dkey, nb:SHD.nb, t:now}; SHD.sdraws = SHD.draws; SHD.stris = SHD.tris; }
    // the numbers for the shaders
    const S0 = SHD.S[0], S1 = SHD.S[1], S2 = SHD.S[2], NO = [-9, -9, 0, 0], px = SHD.mode === 2 ? 4 : 1; SHV.A.set(shOff(S0, eye));
    if (S1) SHV.B.set(shOff({A:F, R:S1.R}, eye));   // (where she is now: the layer goes with her)
    else SHV.B.set(NO); if (S2 && Q.f) SHV.F.set(shOff(S2, eye)); else SHV.F.set(NO);
    { const g = 2 * px * (Q.t || SHD.mode === 2 ? 1.9 : 1.2) / SHD.n; SHV.O.set([g * Q.r, S1 ? g * S1.R : 0, g * (Q.f || 0)]); }
    SHV.K.set([1, 0.5 / SHZ, (SHD.mode === 2 ? 1.1 : Q.t) / SHD.n, 1 / px]); const reach = (S2 && Q.f ? Q.f : Q.r) * 1.9 + Math.hypot(eye[0] - far[0], eye[1] - 2, eye[2] - far[2]);
    SHV.R.set([reach * reach, SHD.mode === 2 ? 0.5 : 0.28, S2 && Q.f ? 1 : 0, SHD.k * (SHD.mode === 1 ? clamp((d ? d[1] : 1) / 0.05 - 0.2, 0, 1) : 1)]);
    gl.activeTexture(gl.TEXTURE0 + SHU); gl.bindTexture(gl.TEXTURE_2D_ARRAY, SHD.tex); gl.activeTexture(gl.TEXTURE0); if (t0) SHD.ms += (performance.now() - t0 - SHD.ms) * 0.1;
  }
  // for the tests (tests/skyggetest.py): how it stands, and with n the milliseconds of drawing layer 0 and layer 1 n times over
  window.SKYGGE = {lv:SHLV, prove:gfxProve, stand(set){ if (set) Object.assign(SHD, set); return {st:SHD.st, why:SHD.why, on:SHD.on, mode:SHD.mode, k:+SHD.k.toFixed(2), n:SHD.n, lay:SHD.lay, up:SHD.up, no:SHD.no, q:SHD.q.length, off:!!SHD.off, trial:SHD.T ? {st:SHD.T.st, base:SHD.T.base, with:SHD.T.with} : null, names:SHD.list.map(e => e.src.nm + ':' + e.st), still:[SHD.sdraws, Math.round(SHD.stris || 0)], move:[SHD.mdraws, Math.round(SHD.mtris || 0)], ms:+SHD.ms.toFixed(2), key:SHD.dkey}; }, verdict:shVerdict};
