  // ---------- the buildings' surfaces (steg 320, docs/planer/bygg-2.md B0) ----------
  // The harbour buildings had only colours in their corners. Their models now say what each face is made of (`<part>.fl` in the GLB,
  // tools/harbour/byggkit.py), and this program lays the photographed surface over the colour: the grain and the seams (L), the paint
  // that is gone or the rust (the mask, by how worn the part is there) and the photograph's normal. The colour is the model's as before,
  // so the paint zones, the snow and the rorbu's three colours work as they did. One texture read a pixel, on every level.
  // The sixteen surfaces are one picture (data/flater.b64, tools/harbour/flater.py), fetched after the 3D view's first frames, and drawn
  // on the GPU into a texture array. Until it is there, on WebGL 1, and where a driver refuses the program, the buildings are drawn by the
  // model program (12-skiff.js) from the same buffers, as before. #flate0 in the address turns the surfaces off, #flatebad gives the
  // driver a shader it cannot take (tests/byggflatetest.py), #flate512 and #flate256 choose the size.
  const FLATE = {on:!/flate0/.test(location.hash), bad:/flatebad/.test(location.hash), keep:/flate1/.test(location.hash), hold:false, drew:false, by:false, T:null, P:null, tex:null, k:0, st:'', t0:0, n:0};
  // the worn colour of each surface and how strong its normal is (the order of LAYERS in flater.py; the first is «no surface»)
  const FLSL = new Float32Array([0,0,0,0, .46,.44,.40,.8, .47,.42,.36,.3, .50,.45,.38,.45, .40,.39,.36,.8, .36,.19,.10,1, .38,.22,.13,1, .42,.31,.22,.9, .62,.63,.58,.9,
    .58,.48,.16,1, .38,.27,.18,.6, .30,.30,.30,.4, .07,.07,.07,.6, .33,.16,.08,.5, .55,.53,.42,1, .22,.24,.08,.9, .5,.5,.48,.8]);
  const FLM = [1, .62, .76, 1.6, 1.5, 1.12, 2, 1.8, 3, 3, 2, 3, 3, 2, 2.42, 1, 2.17], FLLAG = 16, FLU = 12;   // metres a tile covers; how many surfaces; the texture unit they stand on
  const FLCOV = new Float32Array([0, 0, .24, .08, 0, 0, 0, .04, .03, .12, .05, 0, .02, .8, .02, .7, 0]);   // how much of each photograph is worn (flater.py)
  const FLATE_VS = 'attribute vec3 aPos;attribute vec3 aNor;attribute vec4 aCol;attribute vec2 aUV;attribute vec3 aTan;attribute vec4 aFl;uniform mat4 uVP;uniform mat4 uM;uniform vec4 uSl[17];uniform float uCov[17];' +
    'varying vec3 vW;varying vec3 vN;varying vec3 vT;varying vec4 vC;varying vec4 vF;varying vec4 vS;varying vec3 vA;' +
    'void main(){vec4 w=uM*vec4(aPos,1.0);vW=w.xyz;vN=(uM*vec4(aNor,0.0)).xyz;vT=(uM*vec4(aTan,0.0)).xyz;vC=aCol;float l=floor(aFl.x*255.0+0.5),r=floor(l/64.0);l-=r*64.0;' +
    'vF=vec4(aUV,max(l-1.0,0.0),aFl.y);vS=uSl[int(l)];vA=vec3(aFl.z,l<0.5?0.0:1.0-aFl.w,uCov[int(l)]);gl_Position=uVP*w;gl_Position.z-=r*3.6e-7*gl_Position.w;}';   // (r: how many thin layers it has under it, tools/harbour/lagrang.py: a sign's letters, a gate's slats. Three steps of the depth buffer nearer for each, or they flicker past 150 m)
  const flateFS = () => SUNV('precision highp float;precision highp sampler2DArray;uniform sampler2DArray uFl;uniform float uFk;uniform vec3 uSun;uniform vec3 uSunCol;uniform vec3 uAmb;uniform vec3 uGnd;uniform vec3 uFog;uniform float uFogD;uniform float uAlpha;uniform float uEmis;uniform vec2 uWet;uniform vec3 uZen;uniform vec3 uHor;' +
    'varying vec3 vW;varying vec3 vN;varying vec3 vT;varying vec4 vC;varying vec4 vF;varying vec4 vS;varying vec3 vA;' + PLG + AIR +
    'void main(){vec3 n=normalize(vN);vec3 V=normalize(-vW);if(dot(n,V)<0.0)n=-n;vec3 bc=vC.rgb;float gs=vC.a;' +
    // the surface: how light it is there (1.0 on average), and the paint gone: t.g is the order it goes in, so a part worn 0.2 has lost the
    // fifth over 0.8; what the photograph shows as worn, but the part is not, is evened out. Far off, where a pixel is many places in the
    // tile, the share itself is the answer. The normal is the photograph's, in the face's own axes
    'vec4 t=texture2D(uFl,vF.xyz);vec2 fw=fwidth(vF.xy);float k=uFk*vA.y,far=clamp(max(fw.x,fw.y)*20.0-0.15,0.0,1.0),m=mix(smoothstep(1.0-vF.w,1.08-vF.w,t.g),vF.w,far),dm=smoothstep(0.97-vA.z,1.03-vA.z,t.g)*step(0.001,vA.z)*(1.0-m);' +
    'float mc=0.92+0.42*sin(vF.x*1.37+vF.y*0.31)*sin(vF.x*0.53-vF.y*0.77+1.7),L=mix(1.0,t.r*1.992,mc*k*(1.0-dm)*(1.0-0.65*step(0.75,vA.z)*(1.0-smoothstep(0.05,0.25,vF.w))));m*=k;vec3 T=normalize(vT+vec3(1e-5)),B=cross(n,T);vec2 q=(t.ba*2.0-1.0)*(vS.w*k*(1.0-dm));' +
    // (mc: the marks stronger here and weaker there, by two waves that never fall in step with the tile, so its copies along a wall cannot be counted; and far off,
    // where the photograph's bumps are averaged out, less shine: it would be a mirror there, and glitter as the boat rocks. 29.12.2026)
    'bc=mix(bc*L,vS.rgb*L*(0.35+0.65*vA.x),m);gs*=(1.0-0.65*m)*(1.0-0.45*far*k);gs*=clamp(1.0-0.8*(1.0-L),0.35,1.0);n=normalize(n+T*q.x+B*q.y);' +
    // from here as the model program (12-skiff.js LITN_FS, without the hull's wear and life)
    'float dif=max(dot(n,uSun),0.0);vec3 amb=mix(uGnd,uAmb,n.y*0.5+0.5);amb=mix(amb,vec3(dot(amb,vec3(0.3,0.59,0.11))),0.45)*(1.0+0.3*(1.0-abs(n.y))*(1.0-dif));' +   // (the shade less blue than the sky: an eye by the wall is used to it, and grey wood is to look grey)
    'bc*=1.0-0.22*uWet.x*(1.0-gs);gs=mix(gs,max(gs,0.5+0.35*smoothstep(0.5,0.9,n.y)),uWet.x);' +
    'float sp=pow(max(dot(reflect(-uSun,n),V),0.0),mix(12.0,90.0,gs))*gs;' +
    'vec3 R=reflect(-V,n);float hw=mix(0.45,0.015,gs*gs);vec3 up=mix(uHor,uZen,pow(clamp(R.y,0.0,1.0),0.55)),lo=uHor*vec3(0.2,0.3,0.33)+vec3(0.006,0.02,0.026)*dot(uAmb,vec3(1.0));' +
    'vec3 sky=mix(lo,up,smoothstep(-hw,hw,R.y+0.01))+uAirMie*1.5*pow(max(dot(R,uAirSun),0.0),mix(3.0,24.0,gs));' +
    'float fr=(0.04+0.96*pow(1.0-max(dot(n,V),0.0),5.0))*gs*0.85;' +
    'vec3 c=bc*(amb+uSunCol*dif+pLit(vW,n))*(1.0-0.5*fr)+uSunCol*sp*0.55+sky*fr+bc*uEmis;gl_FragColor=vec4(fin(c,vW),uAlpha);}');
  // A model's part and its surfaces as one buffer of 36 bytes a corner (40 before, with fewer things in it): position, normal, colour,
  // where in the tile it is, which way the tile lies, and (surface, worn, the baked shade, snow). L is a list of [part, its .fl or null].
  // Where a triangle is in the tile is reckoned here, from its own plane: U level along the wall on the nearest of the model's axes, V up
  // it, turned to the grain (byggkit.py frame has the same rule), each piece moved by its own number.
  function upB(L){
    L = L.filter(q => q && q[0] && q[0].p.length); let N = 0; for (const [o] of L) N += o.p.length / 3; const ab = new ArrayBuffer(N * 36), F = new Float32Array(ab), I = new Int8Array(ab), U = new Uint8Array(ab); let q = 0;
    const b8 = x => x <= 0 ? 0 : x >= 1 ? 255 : (x * 255 + 0.5) | 0, i8 = x => Math.round(Math.max(-1, Math.min(1, x)) * 127);
    for (const [o, fl] of L){ const {p, n, c} = o, A = o.ao && o.ao.length ? o.ao : null, sn = o.sn;
      for (let i = 0, nv = p.length / 3; i < nv; i += 3){
        const a = i * 3, ax = p[a], ay = p[a + 1], az = p[a + 2], ex = p[a + 3] - ax, ey = p[a + 4] - ay, ez = p[a + 5] - az, fx = p[a + 6] - ax, fy = p[a + 7] - ay, fz = p[a + 8] - az;
        const lag = fl ? Math.round(fl.c[i * 4] * 255) & 63 : 0; let ux = 1, uy = 0, uz = 0, vx = 0, vy = 1, vz = 0, k = 0, of = 0;
        if (lag){
          let nx = ey * fz - ez * fy, ny = ez * fx - ex * fz, nz = ex * fy - ey * fx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
          if (nx * n[a] + ny * n[a + 1] + nz * n[a + 2] < 0){ nx = -nx; ny = -ny; nz = -nz; }
          if (Math.abs(ny) <= 0.95){ const x = Math.abs(nx) > Math.abs(nz); ux = x ? 0 : nz < 0 ? -1 : 1; uz = x ? -Math.sign(nx) : 0; }
          vx = ny * uz - nz * uy; vy = nz * ux - nx * uz; vz = nx * uy - ny * ux; const m = Math.hypot(vx, vy, vz) || 1; vx /= m; vy /= m; vz /= m;
          ux = vy * nz - vz * ny; uy = vz * nx - vx * nz; uz = vx * ny - vy * nx;
          const th = Math.round(fl.c[i * 4 + 1] * 255) / 256 * Math.PI, ct = Math.cos(th), st = Math.sin(th), h = Math.round(fl.c[i * 4 + 3] * 255);
          if (th){ const gx = vx * ct + ux * st, gy = vy * ct + uy * st, gz = vz * ct + uz * st; ux = ux * ct - vx * st; uy = uy * ct - vy * st; uz = uz * ct - vz * st; vx = gx; vy = gy; vz = gz; }
          k = 1 / FLM[lag]; of = h * 0.137; }
        for (let j = 0; j < 3; j++, q += 36){ const v = i + j, v3 = v * 3, v4 = v * 4, f = q >> 2, x = p[v3], y = p[v3 + 1], z = p[v3 + 2];
          F[f] = x; F[f + 1] = y; F[f + 2] = z; I[q + 12] = i8(n[v3]); I[q + 13] = i8(n[v3 + 1]); I[q + 14] = i8(n[v3 + 2]);
          U[q + 16] = b8(c[v4]); U[q + 17] = b8(c[v4 + 1]); U[q + 18] = b8(c[v4 + 2]); U[q + 19] = b8(c[v4 + 3]);
          F[f + 5] = (x * ux + y * uy + z * uz) * k + of; F[f + 6] = (x * vx + y * vy + z * vz) * k + of * 2.3;
          I[q + 28] = i8(ux); I[q + 29] = i8(uy); I[q + 30] = i8(uz); U[q + 32] = fl ? b8(fl.c[v4]) : 0; U[q + 33] = fl ? b8(fl.c[v4 + 2]) : 0; U[q + 34] = A ? b8(A[v]) : 255; U[q + 35] = sn ? b8(sn[v]) : 0; } } }
    FLATE.n += N / 3; return {vb:buf(U), n:N};
  }
  function freeB(m){ if (m && m.vb){ gl.deleteBuffer(m.vb); m.vb = null; m.n = 0; } }
  // the program to draw with now: the surfaces' own when the picture is in, else the model program with the same buffers. on() once before
  // a run of drawB, off() after
  const flateNow = () => FLATE.on && FLATE.tex && FLATE.P && !FLATE.hold ? FLATE.P : PRGN;
  function flateOn(VP, near){
    if (near){ flateAsk(); FLATE.drew = true; } const P = flateNow(); FLATE.cur = P; if (P === PRGN){ nSetup(VP); return; }
    if (FLATE.k < 1) FLATE.k = Math.min(1, (performance.now() - FLATE.t0) / 900);
    gl.useProgram(P.p); nUni(P.u, VP); gl.uniform4fv(P.u.uSl, FLSL); gl.uniform1fv(P.u.uCov, FLCOV); gl.uniform1f(P.u.uFk, FLATE.k); gl.activeTexture(gl.TEXTURE0 + FLU); gl.bindTexture(gl.TEXTURE_2D_ARRAY, FLATE.tex); gl.uniform1i(P.u.uFl, FLU); gl.activeTexture(gl.TEXTURE0);
  }
  // once a frame, before the picture: on Lav the device tries the surfaces first (gfxProve, 17j-skygger.js), with a building near; held back the
  // buildings are drawn by the model program, as before they had any. The shadows' own trial waits for this one and goes on from its last measure,
  // so the two are never counted as one and the shadows do not come later than they must
  const flateBusy = () => QUAL.lvl === 0 && FLATE.on && !FLATE.keep && FLATE.by && FLATE.st !== 'av' && !(FLATE.T && (FLATE.T.st === 'ok' || FLATE.T.st === 'av'));
  function flateFrame(rdt){
    const drew = FLATE.by = FLATE.drew, was = FLATE.hold, now = performance.now(); if (!FLATE.P || !FLATE.tex || QUAL.lvl > 0 || FLATE.keep) FLATE.hold = false;
    else { const T = FLATE.T || (FLATE.T = gfxTrial(now + 500)); if (!drew && T.st === 'med') Object.assign(T, gfxTrial(now + 500), {base:0});   // (sailed off in the middle of it: from the start by the next building)
      const s0 = T.st; FLATE.hold = gfxProve(T, 3, FLATE.k >= 1, !drew || SHBUSY || SHD.q.length > 0, rdt, now);
      if (T.st !== s0 && (T.st === 'ok' || T.st === 'av')){ const Q = SHD.T;
        if (!Q || Q.st === 'før') SHD.T = Object.assign(gfxTrial(now + 1500), {st:'med', base:T.st === 'ok' ? T.with : T.base});
        else if (Q.st === 'med'){ Q.a = []; Q.t = 0; Q.w = now + 1500; if (T.st === 'ok') Q.base += T.with - T.base; } } }
    if (was && !FLATE.hold){ FLATE.t0 = now; FLATE.k = 0; } FLATE.drew = false;
  }
  function flateOff(){ for (let i = 2; i < 6; i++) gl.disableVertexAttribArray(i); }
  function drawB(m, M){
    if (!m || !m.vb) return; const P = FLATE.cur, S = 36, A = (i, n, t, nm, o) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, nm, S, o); };
    gl.uniformMatrix4fv(P.u.uM, false, M); gl.bindBuffer(gl.ARRAY_BUFFER, m.vb); A(0, 3, gl.FLOAT, false, 0); A(1, 3, gl.BYTE, true, 12); A(2, 4, gl.UNSIGNED_BYTE, true, 16);
    if (P !== PRGN){ A(3, 2, gl.FLOAT, false, 20); A(4, 3, gl.BYTE, true, 28); A(5, 4, gl.UNSIGNED_BYTE, true, 32); }
    gl.drawArrays(gl.TRIANGLES, 0, m.n);
  }
  // fetched the first time a building is near, two seconds after the 3D view began to draw: never in the way of the start
  function flateAsk(){
    if (FLATE.st || !FLATE.on) return; const now = performance.now(); if (!FLATE.t0){ FLATE.t0 = now; return; } if (now - FLATE.t0 < 2000) return;
    const no = why => { FLATE.st = 'av'; FLATE.why = why; }; if (!GL2) return no('WebGL 1'); if (typeof createImageBitmap !== 'function') return no('createImageBitmap');
    const el = document.getElementById('flater'); if (!el) return no('mangler'); FLATE.st = 'henter';
    (async () => { let P = null, bm = null;
      try {
        P = await programA(FLATE.bad ? 'ikke glsl;' : FLATE_VS, flateFS(), ['aPos', 'aNor', 'aCol', 'aUV', 'aTan', 'aFl'], 'flater');
        if (el.dataset.src) await dataGet(el); const b = DATAB.get('flater') || b64bytes(el.textContent.trim()); DATAB.delete('flater');
        bm = await createImageBitmap(new Blob([b], {type:'image/webp'}), {premultiplyAlpha:'none', colorSpaceConversion:'none'});
        if (!GLOK || gl.isContextLost()) return no('konteksten'); FLATE.tex = flateTex(bm); FLATE.P = P; FLATE.t0 = performance.now(); FLATE.k = 0; FLATE.st = 'på';
      } catch (e){ no(String(e && e.message || e)); console.warn('3D flater: byggene tegnes som før', FLATE.why); if (gl.isContextLost() || /data |fetch/.test(FLATE.why)) return;
        if (typeof cloudErr === 'function') cloudErr('3D flatene på byggene virket ikke, byggene tegnes som før · ' + GPU, 'view3d flater', FLATE.why.slice(0, 300)); }
      finally { if (bm && bm.close) bm.close(); } })();
  }
  // the picture (flater.py: L at 512 px, then the mask and the normal at 256 px) drawn into the array, a surface a layer, with every smaller
  // size under it. 512 px a tile, 256 on Lav (22 and 5.5 MB on the GPU)
  function flateTex(bm){
    const n = /flate512/.test(location.hash) ? 512 : /flate256/.test(location.hash) || QUAL.lvl < 1 ? 256 : 512, rows = Math.ceil(FLLAG / 4), W = bm.width, H = bm.height;
    const keep = {f:gl.getParameter(gl.FRAMEBUFFER_BINDING), v:gl.getParameter(gl.VIEWPORT), p:gl.getParameter(gl.CURRENT_PROGRAM), d:gl.isEnabled(gl.DEPTH_TEST), b:gl.isEnabled(gl.BLEND), c:gl.isEnabled(gl.CULL_FACE), s:gl.isEnabled(gl.SCISSOR_TEST)};
    const src = mkTex(); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, bm);
    const tex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + FLU); gl.bindTexture(gl.TEXTURE_2D_ARRAY, tex); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, Math.log2(n) + 1, gl.RGBA8, n, n, FLLAG); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, src);
    const P = program('attribute vec2 aP;varying vec2 vQ;void main(){vQ=aP*0.5+0.5;gl_Position=vec4(aP,0.0,1.0);}',
      'precision highp float;uniform sampler2D uT;uniform vec2 uS;uniform vec2 uL;uniform vec2 uA;uniform vec2 uB;uniform vec2 uC;varying vec2 vQ;float g(vec2 o,float n){return texture2D(uT,(o+clamp(vQ*n,0.5,n-0.5))/uS).r;}void main(){gl_FragColor=vec4(g(uL,512.0),g(uA,256.0),g(uB,256.0),g(uC,256.0));}', ['aP'], 'flateark');
    const fb = gl.createFramebuffer(), qb = buf(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1])); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, n, n); for (const s of [gl.DEPTH_TEST, gl.BLEND, gl.CULL_FACE, gl.SCISSOR_TEST]) gl.disable(s);
    gl.useProgram(P.p); gl.uniform1i(P.u.uT, 0); gl.uniform2f(P.u.uS, W, H); attr(0, qb, 2); for (let i = 1; i < 6; i++) gl.disableVertexAttribArray(i);
    for (let k = 0; k < FLLAG; k++){ const at = j => [(k * 3 + j) % 8 * 256, rows * 512 + Math.floor((k * 3 + j) / 8) * 256];
      gl.uniform2f(P.u.uL, k % 4 * 512, Math.floor(k / 4) * 512); gl.uniform2fv(P.u.uA, at(0)); gl.uniform2fv(P.u.uB, at(1)); gl.uniform2fv(P.u.uC, at(2));
      gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, tex, 0, k); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, keep.f); gl.viewport(keep.v[0], keep.v[1], keep.v[2], keep.v[3]); gl.useProgram(keep.p); for (const [s, on] of [[gl.DEPTH_TEST, keep.d], [gl.BLEND, keep.b], [gl.CULL_FACE, keep.c], [gl.SCISSOR_TEST, keep.s]]) if (on) gl.enable(s);
    gl.deleteFramebuffer(fb); gl.deleteBuffer(qb); gl.deleteTexture(src); gl.deleteProgram(P.p);
    gl.activeTexture(gl.TEXTURE0 + FLU); const T = gl.TEXTURE_2D_ARRAY; gl.generateMipmap(T); gl.texParameteri(T, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(T, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(T, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(T, gl.TEXTURE_WRAP_T, gl.REPEAT);
    const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an && QUAL.lvl > 0) gl.texParameterf(T, an.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(4, gl.getParameter(an.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    gl.bindTexture(T, null); gl.activeTexture(gl.TEXTURE0); FLATE.px = n; return tex;
  }
  // For the tests (tests/byggflatetest.py; a name of its own on the window, as 25-controls.js was another session's 29.12.2026): how it stands,
  // and with t a new try: 'bad' with the shader no driver takes, 'av' off; and the milliseconds of drawing a site's near model n times over
  // the picture.
  window.BYGGFLATE = {
    // a plant as it stands at its place (07-harbour-unit.js unitBody): its look and colours, the mean colour of the painted zone and of the roofs
    // in its simple version, and how many units the far pass drew last
    mottak(id){ const U = UNITA.find(q => q.id === id), M = unitBody(U), P = M && M.paint ? M.paint({...byggPart(M.t, 'lod1')}) : null, Z = byggPart(M.t, 'lod1'), m = z => { const s = [0, 0, 0]; let n = 0; for (let i = 0; i < Z.zone.length; i++) if (Z.zone[i] === z && (z !== 2 || Z.n[i * 3 + 1] > 0.5)){ n++; for (let j = 0; j < 3; j++) s[j] += P.c[i * 4 + j]; } return n ? s.map(v => +(v / n).toFixed(3)) : null; };
      return P && {v:U.v, c:U.c, vegg:m(4), tak:m(2), snow:snowNow, near:!!M.near, lifts:M.lifts ? M.lifts.filter(Boolean).length : 0, vogn:!!M.vogn, far:BYGGP.far}; },
    stand(t){ if (t){ FLATE.bad = t === 'bad'; FLATE.on = t !== 'av'; FLATE.st = ''; FLATE.P = null; } return {st:FLATE.st, hold:FLATE.hold, trial:FLATE.T ? {st:FLATE.T.st, base:FLATE.T.base, with:FLATE.T.with} : null, why:FLATE.why, px:FLATE.px, k:+FLATE.k.toFixed(2), near:BYGGP.near, tris:FLATE.n, cur:FLATE.cur ? FLATE.cur !== PRGN : null}; },
    ms(k, n){ const s0 = sitesNow().find(q => q.k === k), M = siteModel(s0 && s0.v || k), P = new Uint8Array(4), VP = NVP; if (!M || !M.near) return null; const run = () => { flateOn(VP, true); const t = performance.now(); for (let i = 0; i < n; i++) drawB(M.near, M4.T(0, -5, -14)); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, P); flateOff(); return (performance.now() - t) / n; };
      run(); return +run().toFixed(2); }};
