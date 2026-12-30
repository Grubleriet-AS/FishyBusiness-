// ---------- rooms as photographs: Father's naust and the pub (steg 321 and 329, docs/planer/bygg-2.md) ----------
// The eye stands still in both rooms, so the room itself can be a picture all round: six faces of a cube, path traced in Blender from
// where the eye is (tools/harbour/rom.py and the room's own script), drawn first in every frame with everything that moves on top of it.
// The room of the older kind (a model with the light in its corners) is what is seen until the faces are in, and for good where they
// cannot come: no network, a browser without createImageBitmap, a picture that will not decode. A player's state of the room asks for
// six files, 1 to 1.5 MB, when the room is opened; the build lists them (build.mjs: src/data/rom/<name>.webp).
const ROMBILDER = /*@rombilder*/null;
const ROM = (() => {
  // each face: where it looks, what is to its right and what is up (the rooms' frame: x right, y up, the eye looks along -z)
  const F = {f:[0, 0, -1, 1, 0, 0, 0, 1, 0], r:[1, 0, 0, 0, 0, 1, 0, 1, 0], b:[0, 0, 1, -1, 0, 0, 0, 1, 0], l:[-1, 0, 0, 0, 0, -1, 0, 1, 0], u:[0, 1, 0, 1, 0, 0, 0, 0, 1], d:[0, -1, 0, 1, 0, 0, 0, 0, -1]}, K = Object.keys(F);
  const VS = 'attribute vec3 aP;attribute vec2 aU;uniform mat4 uVP;uniform vec3 uE;varying vec2 vU;void main(){vU=aU;gl_Position=uVP*vec4(uE+aP*20.0,1.0);}';
  // uI: how much of the light at each place is the fire's (six squares side by side): it follows the flicker, and where all of it is, the
  // flames themselves, the picture sways
  const FS = 'precision highp float;varying vec2 vU;uniform sampler2D uP,uI;uniform float uK,uFl,uT,uA,uIld;void main(){vec2 p=vU;float s=0.0;' +
    'if(uIld>0.5){s=texture2D(uI,vec2((uK+clamp(p.x,0.004,0.996))/6.0,p.y)).r;float w=smoothstep(0.90,0.99,s);p+=vec2(sin(uT*8.0+p.y*140.0)+0.6*sin(uT*13.0-p.y*260.0),0.8*sin(uT*6.0+p.x*120.0))*0.0011*w;}' +
    'vec3 c=texture2D(uP,p).rgb*pow(max(0.0,1.0+s*(uFl-1.0)),0.6);vec2 q=mod(gl_FragCoord.xy,64.0);float n=fract(52.9829189*fract(dot(q,vec2(0.06711056,0.00583715))))-0.5;gl_FragColor=vec4(c+n/255.0,uA);}';
  const file = n => ROMBILDER && ROMBILDER[n] ? 'data/' + ROMBILDER[n] : null, NO = {}, warned = {};
  // a file's bytes, asked for up to three times
  async function raa(n){
    const u = file(n); if (!u) throw new Error('mangler: ' + n);
    for (let t = 0; ; t++) try { const r = await fetch(u, t ? {cache:'reload'} : {}); if (!r.ok) throw new Error('HTTP ' + r.status); return await r.arrayBuffer(); } catch (e){ if (t >= 2) throw e; await new Promise(k => setTimeout(k, 600 * (t + 1))); }
  }
  // a picture as a texture's source; px: the most it is wide on this device (smaller on the lowest 3D level: 9 MB on the GPU in place of 33)
  async function hent(n, px, gem){
    const f = gem && gem[n] || new Blob([await raa(n)], {type:'image/webp'}); if (gem) gem[n] = f;
    const b = await createImageBitmap(f, {premultiplyAlpha:'none', colorSpaceConversion:'none'}); if (!px || b.width <= px) return b;
    try { const c = await createImageBitmap(b, {resizeWidth:px, resizeHeight:Math.round(b.height * px / b.width), resizeQuality:'high'}); b.close(); return c; } catch (e){ return b; }
  }
  // a room on a WebGL context: prog(vs, fs, names) is the room's own compiler, and numbers the inputs 0 and 1 (left to the driver they
  // may be swapped, tilbakemelding #1802); px as above; hold: how many sets of
  // faces stay in the GPU (the pub: the stool's and a chair's at the cards)
  function ny(gl, prog, px, hold = 1){
    const R = {T:{}, B:{}, now:null, want:null, busy:false, a:0, bad:false, t0:0, sett:[], nei:{}, lukket:false}, P = prog(VS, FS, ['aP', 'aU']), v = [];
    for (const k of K){ const [a, b, c, d, e, f, g, h, i] = F[k]; for (const [x, y] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) v.push(a + d * x + g * y, b + e * x + h * y, c + f * x + i * y, x * 0.5 + 0.5, 0.5 - y * 0.5); }
    const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
    const tex = b => { const t = gl.createTexture(), S = gl.TEXTURE_2D; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(S, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(S, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, b); b.close();
      gl.texParameteri(S, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(S, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(S, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(S, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; };
    // the faces for the room as it is now: names {f, r, b, l, u, d} and ild. The ones already in are kept, and nothing is swapped before all are in
    async function vil(N){
      if (R.bad || typeof createImageBitmap !== 'function' || !ROMBILDER) return; R.lukket = false; const id = K.map(k => N[k]).join(); if (R.id === id || performance.now() < (R.nei[id] || 0)) return; R.id = id; R.t0 = performance.now(); R.want = N; if (R.busy) return; R.busy = true;
      try {
        while (R.want){ const W = R.want; R.want = null; const names = K.map(k => W[k]).concat(W.ild ? [W.ild] : []).filter(n => !R.T[n]), B = await Promise.all(names.map(n => hent(n, px, R.B)));
          if (gl.isContextLost()){ R.bad = true; return; } if (R.lukket){ B.forEach(b => b.close()); return; } names.forEach((n, i) => { R.T[n] = tex(B[i]); });
          if (R.want) continue; if (R.now && R.now.sted !== W.sted) R.a = 0; R.now = W; R.sett = [W].concat(R.sett.filter(s => s !== W && K.some(k => s[k] !== W[k]))).slice(0, hold);
          for (const n of Object.keys(R.T)) if (!R.sett.some(s => s.ild === n || K.some(k => s[k] === n))){ gl.deleteTexture(R.T[n]); delete R.T[n]; delete R.B[n]; } }
      } catch (e){ if (R.lukket) return; R.nei[R.id] = performance.now() + 30000; R.id = ''; R.bad = !R.now;   // (asked for again after half a minute, not every frame)
        const w = String(e && e.message || e); if (!warned[w]){ warned[w] = 1; console.warn('rommet: bildene kom ikke, den enkle modellen vises', w); if (!/HTTP|fetch|Load failed|network/i.test(w) && typeof cloudErr === 'function') cloudErr('rommet: bildene virket ikke, den enkle modellen vises', 'rom', w.slice(0, 300)); } }
      finally { R.busy = false; }
    }
    // the faces from the eye's place are in; until then the screen is dark for two seconds at most, and then the older room is shown
    const klar = sted => !!R.now && R.now.sted === sted, venter = sted => !klar(sted) && !R.bad && R.busy && performance.now() - R.t0 < 2000;
    // the picture behind everything: 0 when there is none yet, else how far it is faded in (1: the older room need not be drawn)
    function tegn(VP, E, fl, t, dt, sted){
      const W = R.now; if (!klar(sted)) return 0; R.a = Math.min(1, R.a + dt / 0.5); const u = P.u;
      gl.useProgram(P.p); gl.disable(gl.DEPTH_TEST); gl.depthMask(false); if (R.a < 1){ gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); } else gl.disable(gl.BLEND);
      gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniform3f(u.uE, E[0], E[1], E[2]); gl.uniform1f(u.uFl, fl); gl.uniform1f(u.uT, t % 1000); gl.uniform1f(u.uA, R.a); gl.uniform1i(u.uP, 0); gl.uniform1i(u.uI, 1); gl.uniform1f(u.uIld, W.ild ? 1 : 0);
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, W.ild ? R.T[W.ild] : R.T[W.f]); gl.activeTexture(gl.TEXTURE0); gl.bindBuffer(gl.ARRAY_BUFFER, vb);
      gl.enableVertexAttribArray(0); gl.enableVertexAttribArray(1); gl.disableVertexAttribArray(2); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 20, 0); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 20, 12);
      K.forEach((k, i) => { gl.bindTexture(gl.TEXTURE_2D, R.T[W[k]]); gl.uniform1f(u.uK, i); gl.drawArrays(gl.TRIANGLE_STRIP, i * 4, 4); });
      gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND); return R.a;
    }
    // the room is closed: the faces are given back (33 MB of the GPU's memory in the naust, up to 60 in the pub, on top of the sea's for as long as
    // the page lived; the same as the canvas', klynge:161ab007). The files themselves, 1 to 2.5 MB, are kept, so the next vil() asks no network
    function slipp(){ R.lukket = true; R.want = R.now = null; R.id = ''; R.a = 0; R.sett = []; for (const n of Object.keys(R.T)){ gl.deleteTexture(R.T[n]); delete R.T[n]; } }
    // one more picture on this context (a square one, a power of two wide), as a texture with its smaller sizes, or null
    async function bilde(n){ const b = await hent(n, 0); if (gl.isContextLost()) return null; const t = tex(b), S = gl.TEXTURE_2D; gl.bindTexture(S, t); gl.generateMipmap(S); gl.texParameteri(S, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); return t; }
    return {vil, slipp, tegn, klar, venter, bilde, get a(){ return R.a; }, get st(){ return {inne:!!R.now, a:+R.a.toFixed(2), sted:R.now ? R.now.sted : null, navn:R.now ? K.map(k => R.now[k]) : [], bad:R.bad, busy:R.busy}; }};
  }
  return {ny, raa, finnes:n => !!file(n)};
})();
