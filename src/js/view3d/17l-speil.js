  // ---------- the harbour and the boat mirrored in the sea (steg 333, L5 of docs/planer/bygg-2.md) ----------
  // The sea mirrored only the sky. On Høy and Ultra, in light winds, what stands by the water is drawn once more, turned over about the
  // sea's level, into a small picture (the land, the houses, the quays and their buildings in their simple versions, the boat and what
  // she carries), and the sea's shader looks into it along the way each wave throws the light back (SPEIL_GL): a mirror in a calm fjord,
  // broken up by the ripples, stretched towards the eye as they grow, and gone at a fresh breeze (9 m/s), when it is not drawn either.
  // As with the shadows (17j-skygger.js) nothing waits for it: the sea's program is made once more with the mirror in it when the view
  // has drawn a while and the shadows are in, and changed in place; a driver that refuses it keeps the sea it had. The first time the
  // device's own frames say whether it can carry it (speilTrial). Off on Lav and Middels, on WebGL 1 and with the simpler seas.
  // #speil0 in the address turns it off, #speil1 keeps it on where the frames are slow, #speilbad gives the driver a shader it cannot take.
  const SPEIL = {want:!/speil0/.test(location.hash) && !PGFX.off.near, keep:/speil1/.test(location.hash), bad:/speilbad/.test(location.hash), st:'', why:'', on:false, tex:null, fb:null, db:null, w:0, h:0, k:0, vp:null, eye:null, fr:0, draws:0, ms:0, t0:0, T:null}, SPEILU = 14;
  // by the level: the share of the picture's side, at most so many pixels wide, how many frames between two pictures
  const SPEILLV = [null, null, {f:0.45, max:800, ev:2}, {f:0.55, max:1200, ev:1}];
  // uSplK: x how much, y the mirror's height in texels, zw half a texel; uSplM: a point as the frame sees it (from the eye) to the mirror's picture
  const SPEIL_GL = ['uniform sampler2D uSplT;uniform mat4 uSplM;uniform vec4 uSplK;',
    // The ray from the water meets something hm m away, not known: a quarter of the way to the eye (a quay close by is near its mirror
    // image, a fell far off). Its picture in the mirror is where the ray with its height turned over is seen. The waves too small to draw
    // spread it up and down (four looks, turned a little, which also softens its steps), and the picture's smaller copies are used where they spread it over several of its texels.
    '\n#ifndef FAR\nif(uSplK.x>0.0){float hm=clamp(d*0.25,2.0,500.0);vec3 Rm=vec3(R.x,-R.y,R.z);float sg=min(2.0*sqrt(max(lost,0.0)),0.35);vec4 m0=uSplM*vec4(vW+Rm*hm,1.0);vec4 m1=uSplM*vec4(vW+(Rm+vec3(0.0,sg,0.0))*hm,1.0);' +
    'if(m0.w>0.1&&m1.w>0.1){vec2 s0=m0.xy/m0.w*0.5+0.5;vec2 ds=clamp(m1.xy/m1.w*0.5+0.5-s0,vec2(-0.08),vec2(0.08));float lb=clamp(log2(max(length(ds)*uSplK.y*0.6,1.4)),0.0,4.0);vec2 tx=vec2(uSplK.z,-uSplK.w);vec4 mc=vec4(0.0);' +
    'mc+=texture2D(uSplT,clamp(s0+ds*0.9+tx,0.002,0.998),lb);mc+=texture2D(uSplT,clamp(s0+ds*0.3-tx.yx,0.002,0.998),lb);mc+=texture2D(uSplT,clamp(s0-ds*0.3+tx.yx,0.002,0.998),lb);mc+=texture2D(uSplT,clamp(s0-ds*0.9-tx,0.002,0.998),lb);mc*=0.25;' +
    'vec2 sn=min(vW.xz-uNearE.xy,uNearE.zw-vW.xz);float sk=uSplK.x*smoothstep(0.0,uNearB,min(sn.x,sn.y));sky=mix(sky,sky*(1.0-mc.a)+mc.rgb,sk);}}\n#endif\n'];
  const speilText = fs => { const i = fs.indexOf('void main(){'), at = 'vec3 sky=mix(uHor,uZen,pow(clamp(R.y,0.0,1.0),0.5));', j = fs.indexOf(at); if (i < 0 || j < i) return null;
    return fs.slice(0, i) + SPEIL_GL[0] + fs.slice(i, j + at.length) + SPEIL_GL[1] + fs.slice(j + at.length); };
  // the sea's program with the mirror in it, once the shadows have had their turn
  async function speilStart(){
    SPEIL.st = 'lager'; const no = why => { SPEIL.st = 'av'; SPEIL.why = why; }, e = SHD.list.find(q => q.P === PS && q.st >= 0);
    if (!e || PS.lite || PS.far || PS.mid || PS.basic) return no('sjøen er den enklere');
    try {
      const fs = speilText(e.st === 1 ? shText(e.src.fs) : e.src.fs); if (!fs) return no('teksten');
      const Q = progStart(e.src.vs, SPEIL.bad ? 'ikke glsl;' : fs, e.src.attrs, 'sjø speil'); await progWait([Q]); if (gl.isContextLost()) return no('konteksten'); const B = progEnd(Q, true), P = e.P;
      SHTY = shInts(B.p); shCopy(P, B); gl.useProgram(B.p); if (B.u.uShM) gl.uniform1i(B.u.uShM, SHU); gl.uniform1i(B.u.uSplT, SPEILU); const old = P.p; P.p = B.p; P.u = B.u; gl.deleteProgram(old); if (e.st === 0) e.st = -1;   // (the shadows' own turn is over: it would take the mirror out again)
      SPEIL.on = true; SPEIL.st = 'på';
    } catch (x){ no(String(x && x.message || x).slice(0, 200)); console.warn('3D speil: sjøen tegnes uten', SPEIL.why); if (!gl.isContextLost() && typeof cloudErr === 'function') cloudErr('3D speilet i sjøen virket ikke, bildet er som før · ' + GPU, 'view3d speil', SPEIL.why); }
  }
  // the picture it is drawn into, by the level and the canvas: false if the driver will not have it
  function speilTex(){
    const Q = SPEILLV[QUAL.lvl], w0 = Math.min(Q.max, Math.round(canvas.width * Q.f)), w = Math.max(64, w0 & ~7), h = Math.max(64, Math.round(w * canvas.height / Math.max(1, canvas.width)) & ~7); if (SPEIL.tex && SPEIL.w === w && SPEIL.h === h) return true;
    if (SPEIL.tex) gl.deleteTexture(SPEIL.tex); if (!SPEIL.fb){ SPEIL.fb = gl.createFramebuffer(); SPEIL.db = gl.createRenderbuffer(); }
    SPEIL.tex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + SPEILU); gl.bindTexture(gl.TEXTURE_2D, SPEIL.tex); gl.texStorage2D(gl.TEXTURE_2D, Math.floor(Math.log2(Math.max(w, h))) + 1, gl.RGBA8, w, h);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.activeTexture(gl.TEXTURE0);
    gl.bindRenderbuffer(gl.RENDERBUFFER, SPEIL.db); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.bindFramebuffer(gl.FRAMEBUFFER, SPEIL.fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, SPEIL.tex, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, SPEIL.db); const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindRenderbuffer(gl.RENDERBUFFER, null); SPEIL.w = w; SPEIL.h = h; if (!ok){ SPEIL.on = false; SPEIL.st = 'av'; SPEIL.why = 'rammen'; } return ok;
  }
  // The view turned over about the sea's level ty, the eye at its own place: what is under the sea is cut off by laying the projection's
  // near plane in the surface (Lengyel's oblique near plane), 5 cm under it so no slit shows at the water line
  function speilVP(P, Vm, h){
    const C = [-Vm[4], -Vm[5], -Vm[6], -h + 0.05], q = [(Math.sign(C[0]) + P[8]) / P[0], (Math.sign(C[1]) + P[9]) / P[5], -1, (1 + P[10]) / P[14]], s = 2 / (C[0] * q[0] + C[1] * q[1] + C[2] * q[2] + C[3] * q[3]), O = Float32Array.from(P);
    O[2] = C[0] * s; O[6] = C[1] * s; O[10] = C[2] * s + 1; O[14] = C[3] * s; return mul(mul(O, Vm), new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, -2 * h, 0, 1])); }
  // On the device itself: the middle frame of four seconds without the mirror and of four with it, once (kept 60 days, a no 30), as the shadows' trial
  const SPEILKEY = 'kyst_speil';
  function speilTrial(rdt, now){
    if (!SPEIL.T){ let v = ''; try { const [a, day, g] = (localStorage.getItem(SPEILKEY) || '').split('|'); if (g === String(GPU || '').slice(0, 60) && Date.now() / 864e5 - +day < (a === 'av' ? 30 : 60)) v = a; } catch (e){} SPEIL.T = {st:v || 'før', a:[], t:0, w:now + 1500}; }
    const T = SPEIL.T; if (T.st === 'av') return true; if (T.st === 'ok') return false; if (T.st === 'med' && SPEIL.k < 0.05){ T.w = now + 800; return false; } if (now < T.w || document.hidden || rdt > 1.5) return T.st === 'før';
    T.a.push(rdt); T.t += rdt; if (T.t < 4 || T.a.length < 12) return T.st === 'før'; const m = T.a.sort((a, b) => a - b)[T.a.length >> 1] * 1000; T.a = []; T.t = 0; if (T.st === 'før'){ T.base = m; T.st = 'med'; T.w = now + 1000; return false; }
    T.with = m; T.st = shVerdict(T.base, m); try { localStorage.setItem(SPEILKEY, [T.st, Math.floor(Date.now() / 864e5), String(GPU || '').slice(0, 60)].join('|')); } catch (e){} return T.st === 'av';
  }
  // before the frame's first pass (as the shadows', so no phone has to put half a picture aside for it): the mirror's picture
  function speilFrame(eye, V, fov, asp, TM, BMrel, rdt){
    SPEIL.k = 0; if (!SPEIL.want || !GL2 || QUAL.lvl < 2 || SHOW || PAINTV || PROF.skip.sea) return; const now = performance.now();
    if (!SPEIL.st){ if (SHD.st !== 'på' && SHD.st !== 'av' || SHD.q.length || SHBUSY){ SPEIL.t0 = now; return; } if (now - SPEIL.t0 > 1500) speilStart(); return; }
    if (!SPEIL.on) return; const wind = env.seaWind || env.wind || 0, h = eye[1] - (env.tide || 0), k = (1 - sstep(4, 9, wind)) * sstep(0.35, 0.8, h) * (1 - sstep(500, 1200, h)); if (k < 0.02) return;
    if (!SPEIL.keep && speilTrial(rdt, now)) return; SPEIL.k = k; if (SPEIL.vp && SPEIL.fr++ % SPEILLV[QUAL.lvl].ev && Math.hypot(eye[0] - SPEIL.eye[0], eye[1] - SPEIL.eye[1], eye[2] - SPEIL.eye[2]) < 3) return; if (!speilTex()){ SPEIL.k = 0; return; }
    const P = persp(fov, asp, 1, 60000), VP = speilVP(P, V.m, h); SPEIL.vp = mul(P, V.m); SPEIL.eye = eye.slice();
    gl.activeTexture(gl.TEXTURE0 + SPEILU); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0);   // (never read while it is drawn into)
    gl.bindFramebuffer(gl.FRAMEBUFFER, SPEIL.fb); gl.viewport(0, 0, SPEIL.w, SPEIL.h); gl.clearColor(0, 0, 0, 0); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    try { speilDraw(eye, VP, TM, BMrel); } finally { gl.bindFramebuffer(gl.FRAMEBUFFER, null); }
    gl.activeTexture(gl.TEXTURE0 + SPEILU); gl.bindTexture(gl.TEXTURE_2D, SPEIL.tex); gl.generateMipmap(gl.TEXTURE_2D); gl.activeTexture(gl.TEXTURE0); SPEIL.draws++; SPEIL.ms += (performance.now() - now - SPEIL.ms) * 0.1;
  }
  function speilDraw(eye, VP, TM, BMrel){
    if (TERR) drawTerrain(TM, eye, VP, false); if (NEARM) drawTerrain(TM, eye, VP, true); litSetup(VP); drawLit(STAT, TM); drawTileStatics(TM, eye);
    if (PL.u.uKled) gl.uniform1f(PL.u.uKled, 1); for (const c of CH.values()) if (c.mesh && c.bb && c.bb[0] < eye[0] + 1500 && c.bb[3] > eye[0] - 1500 && c.bb[2] < eye[2] + 1500 && c.bb[5] > eye[2] - 1500) drawLit(c.mesh, TM); if (PL.u.uKled) gl.uniform1f(PL.u.uKled, 0);
    drawUnits(eye, VP, false, 2000, null); drawSites(eye, VP, false, 2000); nSetup(VP); if (STATN) drawN(STATN, TM); if (BUNKN) drawN(BUNKN, TM);
    // the boat and what is on and round her: what the last frame drew there (shNote), moved with her since then
    const H = SHD.have || SHD.last; if (H && SHD.on && H.n){ const F = shFocus(), T = M4.T(H.eye[0] + F[0] - H.A[0] - eye[0], H.eye[1] + F[1] - H.A[1] - eye[1], H.eye[2] + F[2] - H.A[2] - eye[2]);
      for (let i = 0; i < H.n; i++){ const q = SHD.note[i], m = q.m; if (q.B || !m || !m.pb || !m.nb || !m.cb || m.ib || !gl.isBuffer(m.pb)) continue; const o = m.o; m.o = null; drawN(m, mul(T, q.M)); m.o = o; } }
    else { const m = pvm(vtype(), hullLiv(S.boat)); if (m && m.hull) drawN(m.hull, BMrel); }
    gl.disableVertexAttribArray(2); gl.useProgram(PL.p);
  }
  // the frame's mirror for the sea's program (airSet, 01-shaders.js)
  const SPEILV = new Float32Array(4);
  function speilSet(u){ SPEILV[0] = SPEIL.vp && SPEIL.on ? SPEIL.k : 0; SPEILV[1] = SPEIL.h; SPEILV[2] = 0.7 / Math.max(1, SPEIL.w); SPEILV[3] = 0.7 / Math.max(1, SPEIL.h); gl.uniform4fv(u.uSplK, SPEILV); if (SPEILV[0] > 0){ const e = SPEIL.eye; gl.uniformMatrix4fv(u.uSplM, false, mul(SPEIL.vp, M4.T(EYE[0] - e[0], EYE[1] - e[1], EYE[2] - e[2]))); } }
  window.SPEILET = {stand(set){ if (set) Object.assign(SPEIL, set); return {st:SPEIL.st, why:SPEIL.why, on:SPEIL.on, k:+SPEIL.k.toFixed(2), w:SPEIL.w, h:SPEIL.h, draws:SPEIL.draws, ms:+SPEIL.ms.toFixed(2), lvl:QUAL.lvl, trial:SPEIL.T ? {st:SPEIL.T.st, base:SPEIL.T.base, with:SPEIL.T.with} : null}; }};   // for the tests (tests/speiltest.py)
