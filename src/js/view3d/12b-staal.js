  // ---------- the painted steel of the ships (steg 332, docs/planer/bygg-2.md L4, 30.12.2026) ----------
  // The boats of wood, aluminium and fibreglass and the riveted 21 m one have their planks, welds and dirt in the model (#1124,
  // tools/boats/skitt.py). Six steel ships of 15 to 75 m (VESSELS plates) have painted sides as smooth as a wall in theirs, which by a
  // quay of rust and concrete looked like plastic. A steel side is never smooth: the plates are welded edge to edge, and between the
  // frames they are drawn in a little by the heat of the welding, so the light on the paint goes in soft uprights. And rust comes first
  // where the paint is thin, on the welds. This is that, reckoned at the pixel in the boat's own metres: nothing to fetch, nothing in the
  // models, and nothing in the colour but the welds' thin lines and the rust.
  //   - Its own program, the model program (12-skiff.js litnFS) with this in it, made when a steel ship is near and never before the picture
  //     is up. Until it is there, on WebGL 1 and where a driver refuses it, she is drawn by the model program, as before. On Lav only when
  //     the device has carried the buildings' surfaces (07b-byggflater.js flateFrame), and it goes with them when they go; she is in
  //     that trial herself when she lies by the building.
  //   - Only paint: the gloss tells it (0.42-0.68; the bottom, the decks and rubber are duller, bare metal and lacquer brighter; the
  //     windows are a mesh of their own), and only on upright faces. Half the detail is gone where it is under a pixel or two.
  // #staal0 in the address: off. #staalbad: a shader no driver takes (tests/staaltest.py).
  const STAAL = {on:!/staal0/.test(location.hash), bad:/staalbad/.test(location.hash), P:null, st:'', why:'', t0:0, base:null, n:0, by:null, M:null};
  const STAAL_FR = 160;   // m from her side to the eye where it ends
  // uStl: how much of it (by the distance), how rusty (0-1), a number of her own, 0. The plates are 1.9 m high and 6.4 m long, set off from
  // strake to strake; the frames stand 0.62 m apart. u runs along the side and v up it
  const STAAL_GL = 'uniform mat4 uM;uniform vec4 uStl;vec3 stlSide(vec3 n,inout vec3 bc,inout float gs){vec3 nm=normalize(vNm);' +
    'float ax=step(abs(nm.x),abs(nm.z)),k=uStl.x*smoothstep(0.6,0.85,length(nm.xz))*smoothstep(0.4,0.45,gs)*(1.0-smoothstep(0.66,0.71,gs));vec2 q=vec2(mix(vP.z,vP.x,ax),vP.y),fw=fwidth(q);float px=max(fw.x,fw.y);' +
    'if(k<=0.0||px>0.6)return n;float r=q.y/1.9+0.2,ir=floor(r),c=q.x/6.4+wh(vec2(ir,3.0+uStl.z)),ic=floor(c);vec2 e=vec2((c-ic)*6.4,(r-ir)*1.9),w=max(vec2(0.014),fw*0.75),a=vec2(0.014)/w;' +
    // the welds: how near one on each axis (a line no thinner than the pixel, and fainter for it), and which side of the bead
    'vec2 s=vec2(e.x<3.2?e.x:e.x-6.4,e.y<0.95?e.y:e.y-1.9),l=(1.0-smoothstep(vec2(0.0),w*1.6,abs(s)))*a;float ln=max(l.x,l.y);' +
    // the plate drawn in between the frames: the slope along it, in two fields a strake with a stringer between them, each field its own and some
    // stretches nearly flat (as even as corrugated iron before that); and a long, slow wave
    'float f=q.x/0.62,g=0.3+0.7*sqrt(abs(sin(6.28318*e.y/1.9))),am=(0.2+0.8*wh(vec2(floor(f),floor(q.y/0.95)*7.0+ic)))*(0.15+1.05*smoothstep(0.25,0.8,wn(q*vec2(0.23,0.45)+uStl.z*1.7))),fr=(1.0-smoothstep(0.1,0.24,px));' +
    'float bk=sin(6.28318*f)*am*g*fr,su=0.085*bk+0.05*(wn(q*vec2(0.9,0.6)+uStl.z)-0.5),sv=0.035*cos(3.14159*e.y/1.9)*am*fr+0.04*(wn(q*vec2(0.7,1.1)+9.0+uStl.z)-0.5);' +
    // (the bead's two sides, only where each has a pixel of its own: thinner than that, light and dark went in steps along the seam)
    'vec2 bd=0.4*l*sign(s)*(1.0-smoothstep(vec2(0.006),vec2(0.014),fw));su+=bd.x;sv+=bd.y;' +
    // rust: a spot here and there on a weld, ragged, with a thin run under it, longer and more of them the older she is. Only where a pixel is
    // small enough for it, and a run is never thinner than the pixel but fainter for it: else it glittered along the welds as she rocked
    'float ru=0.0,nz=0.0;if(px<0.035){float cr=q.x/1.15,cc=floor(cr),h1=wh(vec2(cc,ir+11.0+uStl.z)),h2=wh(vec2(cc+5.0,ir+uStl.z)),x=(fract(cr)-0.2-0.6*h2)*1.15,dn=e.y>1.0?1.9-e.y:-e.y,here=step(h1,0.14+0.45*uStl.y),sz=0.02+0.06*h2*(0.45+uStl.y);' +
    'nz=wn(q*vec2(34.0,30.0));float sp=here*(1.0-smoothstep(sz*0.5,sz*(0.8+0.6*nz),length(vec2(x,dn*1.4)))),rl=(0.22+0.8*uStl.y)*(0.4+h2),rn=here*step(0.0,dn)*(0.02/(0.02+px))*(1.0-smoothstep(0.004,0.012+0.02*h2+px,abs(x+0.01*wn(vec2(q.y*5.0,cc)))))*(1.0-smoothstep(0.1,1.0,dn/rl))*(0.3+0.7*wn(vec2(q.x*60.0,q.y*3.0)));' +
    'ru=k*(1.0-smoothstep(0.008,0.035,px))*clamp(sp*0.85+rn*0.55,0.0,1.0);}' +
    // (the bands show in the shade too: what a side mirrors is lighter on one hand than on the other, and the sky here is the same all round)
    'bc*=(1.0+0.055*k*bk)*(1.0-0.11*k*ln);bc=mix(bc,mix(vec3(0.17,0.065,0.025),vec3(0.36,0.15,0.05),nz),ru);gs*=(1.0-0.7*ru)*(1.0-0.25*k*ln);' +
    'vec3 T=normalize((uM*vec4(1.0-ax>0.5?vec3(0.0,0.0,1.0):vec3(1.0,0.0,0.0),0.0)).xyz),U=normalize((uM*vec4(0.0,1.0,0.0,0.0)).xyz);return normalize(n+k*(T*su+U*sv));}';
  // made once, the first time a steel ship is near; the picture has been up two seconds then
  function staalAsk(){
    if (STAAL.st) return; const now = performance.now(); if (!STAAL.t0){ STAAL.t0 = now; return; } if (now - STAAL.t0 < 2000) return;
    if (!GL2){ STAAL.st = 'av'; STAAL.why = 'WebGL 1'; return; } STAAL.st = 'henter';
    programA(LITN_VS, STAAL.bad ? 'ikke glsl;' : litnFS(STAAL_GL, 'n=stlSide(n,bc,gs);'), ['aPos', 'aNor', 'aCol'], 'staal').then(P => { STAAL.P = P; STAAL.st = 'på'; }, e => {
      STAAL.st = 'av'; STAAL.why = String(e && e.message || e); console.warn('3D staal: skipene tegnes som før', STAAL.why); if (gl.isContextLost()) return;
      if (typeof cloudErr === 'function') cloudErr('3D stålet på skipene virket ikke, de tegnes som før · ' + GPU, 'view3d staal', STAAL.why.slice(0, 300)); });
  }
  const staalMay = () => QUAL.lvl > 0 || FLATE.keep || (!!FLATE.T && !FLATE.hold);
  // for the next draw of a hull (12-skiff.js lifeOn, which asks for every hull it is told of): her own program in the model program's
  // place, with all it needs, till staalOff. M: her matrix from the eye. true when it is
  function staalOn(V, M, len, age){
    staalOff(); if (!STAAL.on || !V.plates) return false;
    const d = Math.hypot(M[12], M[13], M[14]) - len / 2; if (d > STAAL_FR) return false; staalAsk(); if (!STAAL.P || !staalMay()) return false;
    STAAL.base = PRGN; PRGN = STAAL.P; STAAL.n++; STAAL.by = V.hullMat + ' ' + len; STAAL.M = M; const u = PRGN.u; gl.useProgram(PRGN.p); nUni(u, NVP);
    gl.uniform4f(u.uStl, clamp((STAAL_FR - d) / 60, 0, 1), age, Math.round(len * 10) % 97, 0); return true;
  }
  function staalOff(){ if (!STAAL.base) return; PRGN = STAAL.base; STAAL.base = null; gl.useProgram(PRGN.p); }
  // for the tests (tests/staaltest.py): how it stands; t 'av', 'på' or 'bad' (the shader no driver takes) sets it anew; ms: the milliseconds
  // of drawing your own hull n times over the picture, with it and without
  window.BYGGSTAAL = {
    stand(t){ if (t){ staalOff(); STAAL.on = t !== 'av'; STAAL.bad = t === 'bad'; STAAL.by = null; if (t === 'bad' || !STAAL.P){ STAAL.P = null; STAAL.st = ''; } } return {st:STAAL.st, why:STAAL.why, on:STAAL.on, n:STAAL.n, by:STAAL.by, may:staalMay(), lvl:QUAL.lvl, back:!STAAL.base}; },
    broken(){ staalOn(VESSELS[vtype()], STAAL.M || M4.T(0, 0, 0), 60, 0); return {swapped:!!STAAL.base}; },   // (left as a frame that threw between the two would leave it)
    ms(n){ const t = vtype(), E = pvm(t, hullLiv(S.boat)), M = STAAL.M, P = new Uint8Array(4), V = VESSELS[t]; if (!E || !M) return null;
      const run = on => { nSetup(NVP); if (on) staalOn(V, M, V.len, 0); const w = performance.now(); for (let i = 0; i < n; i++) drawN(E.hull, M); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, P); staalOff(); return (performance.now() - w) / n; };
      run(true); run(false); const a = run(true), b = run(false); return {med:+a.toFixed(2), uten:+b.toFixed(2)}; }};
