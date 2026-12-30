// ---------- the pub in 3D: a stool at the bar, seen in first person (Jonas 08.10.2026) ----------
// «Spilleren trykker på pub og blir dermed sendt inn i puben hvor man sitter ved bardisken i first-person-view. Man skal kunne spinne
// hjulet som tidligere.» The room is a model from Blender (tools/harbour/pub.py) with the light baked into its colours, the same in every
// bygd with the place's name on the board over the bar. Its own small WebGL canvas over the game (the world's 3D view holds its frames
// meanwhile, G3.hold): look round with a finger, tap what you want. The wheel on the wall turns in 3D on the same draw as before
// (PUBW.draw: one round an evening, game money only); the bartender has the evening's talk and a round for your crew; the notice board
// has Kystposten, the week's best and the trips; the crew looking for a berth sit at the round table; the fiskarlag's long table, the
// week's quiz on the chalkboard, the players in the harbour tonight with greetings (preset only), stories by the fire.
const PUB3 = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en, esc = v => String(v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  let el = null, cv = null, gl = null, P = null, on = false, raf = 0, failed = false;
  const cam = {yaw:0, pitch:-0.06, fov:1.0}, WH = {a:0, from:0, to:0, t0:0, dur:4.2, busy:false, done:null};
  let panelKey = null, tLast = 0, flick = 1, drag = null, clk = null;
  // (seatEye: the eye at the card table while she plays, PKR in ui/09d-poker.js; the stool at the bar otherwise)
  let seatEye = null; const EYE = () => seatEye || P.A.eye;
  const pkOn = () => typeof PKR !== 'undefined' && PKR.isOn();   // (clk: the clock held by a test, s; the frames then go by it, not by the screen's)
  // the device's 3D on its lowest level (view3d/00-head.js QUAL): the world draws one pixel a point there, so the pub does too and without
  // multisampling; before it drew up to two a point with it on top of the world's context, and a phone froze opening it (#1338)
  const low = () => SV.lvl > 0 || (typeof G3 !== 'undefined' && !!G3.quality && G3.quality().lvl === 0);
  // A device that stopped with the pub on the screen (tilbakemelding #1969: a phone hung on the way in, time after time, and had to be
  // started again). The world's own beat (00-head.js QM_ALIVE) is taken away while the pub is open, so nothing remembered it and the
  // next visit asked as much of the device. So the pub has a beat of its own: from before its canvas is made, once a second with its
  // frames, and away when it is left, hidden or closed. One found 10 s old or more from another page is a stop: the next visits are the
  // light room (low), and after a stop in that too the flat picture (PUBW), for SV_DAYS. Auto only, as QM: a level chosen by hand stands
  const SV_KEY = 'dsb_pub_alive', SV_DAYS = 7, SV = {id:'p' + Date.now().toString(36), lvl:0, beat:0};   // (the id from the clock: the tests' Math.random is seeded, the same on every page)
  const svRead = () => { try { const o = JSON.parse(localStorage.getItem(SV_KEY) || '{}') || {}; return {a:o.a || {}, lvl:+o.lvl || 0, t:+o.t || 0}; } catch (e){ return {a:{}, lvl:0, t:0}; } };
  const svWrite = o => { try { localStorage.setItem(SV_KEY, JSON.stringify(o)); } catch (e){} };
  function svBeat(v){
    if (!v && !SV.beat) return; const o = svRead(); if (v) o.a[SV.id] = [Date.now(), SV.lvl]; else delete o.a[SV.id];
    SV.beat = v ? Date.now() : 0; svWrite(o);
  }
  // (hidden or left while the frames have stood still for 5 s: she gave up on a hang, and the beat stays to tell of it)
  const svGone = () => { if (Date.now() - SV.beat < 5000) svBeat(false); };
  function svCheck(){
    const o = svRead(), now = Date.now(); let had = false; if (now - o.t > SV_DAYS * 864e5) o.lvl = 0;
    for (const id of Object.keys(o.a)){ const [t, l] = o.a[id]; if (id === SV.id || now - t < 10000) continue; if (now - t < SV_DAYS * 864e5){ o.lvl = Math.max(o.lvl, Math.min(2, l + 1)); o.t = now; } delete o.a[id]; had = true; }
    if (had) svWrite(o);
    SV.lvl = (S.settings.q3d || 'auto') === 'auto' && !/qfix/.test(location.hash) ? o.lvl : 0;
  }

  // ---------- the model: the GLB as it is (positions as 16-bit, colours as bytes), straight into the GPU ----------
  function parse(b64){
    const u8 = glbBytes(b64), dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength); if (dv.getUint32(0, true) !== 0x46546C67) return null;   // (bytes or base64: vessel3d.js glbBytes)
    const jl = dv.getUint32(12, true), J = JSON.parse(new TextDecoder().decode(u8.subarray(20, 20 + jl))), bo = 20 + jl + 8, bl = dv.getUint32(20 + jl, true);
    return {J, bin:u8.subarray(bo, bo + bl)};
  }
  const VS = 'attribute vec3 aP;attribute vec4 aC;attribute vec2 aQ;uniform mat4 uVP,uM;uniform float uT,uFl;varying vec3 vC;' +
    'void main(){vec4 w=uM*vec4(aP,1.0);float fl=aQ.x>3.5?1.0:0.0;' +
    // the flames sway (zone 4), more towards their tips
    'if(fl>0.5){float h=max(w.y-0.16,0.0)*3.0;w.x+=sin(uT*7.0+w.z*23.0)*0.012*h;w.z+=cos(uT*6.1+w.x*31.0)*0.012*h;w.y+=sin(uT*11.0+w.z*17.0)*0.01*h;}' +
    // the fire's share of the light (_PAINT[1]) follows its flicker
    'float f=1.0+aQ.y/255.0*(uFl-1.0);vC=aC.rgb*(fl>0.5?(0.75+0.45*uFl):f);gl_Position=uVP*w;}';
  // the dither (±½ step) from the pixel's place, as interleaved gradient noise on the place mod 64: every step stays under 53. The hash
  // before, sin(dot(gl_FragCoord.xy, (12.99, 78.23))) · 43758, had a dot product past 65 504 in the upper part of a tall screen, and a GPU that keeps
  // mediump as 16-bit floats (Apple's: iPhone, iPad) gave infinity and NaN there: the room black above a slanting line from 55 % of the
  // height on the left to 63 % on the right, the name board (its own shader) alone in the dark (players on Discord 02.12.2026)
  const FS = 'precision mediump float;varying vec3 vC;uniform float uA;' +
    'void main(){vec2 q=mod(gl_FragCoord.xy,64.0);float n=fract(52.9829189*fract(dot(q,vec2(0.06711056,0.00583715))))-0.5;gl_FragColor=vec4(vC+n/255.0,uA);}';
  const VT = 'attribute vec3 aP;attribute vec2 aU;uniform mat4 uVP;varying vec2 vU;void main(){vU=aU;gl_Position=uVP*vec4(aP,1.0);}';
  const FT = 'precision mediump float;varying vec2 vU;uniform sampler2D uTex;uniform float uK;void main(){vec4 c=texture2D(uTex,vU);gl_FragColor=vec4(c.rgb*uK,c.a);}';
  // the room of pictures (ui/09a-rom.js): what the people can be behind (tools/harbour/pubrom.py dybde: the bar, the tables, the chairs, the
  // beers; millimetres), of which only the depth is drawn; and the wheel's face, multiplied into the white one the picture has
  const VD = 'attribute vec3 aP;uniform mat4 uVP;void main(){gl_Position=uVP*vec4(aP*0.001,1.0);}', FD = 'precision mediump float;void main(){gl_FragColor=vec4(0.0);}';
  const VH = 'attribute vec3 aP;uniform mat4 uVP;uniform vec3 uC;uniform vec2 uR;varying vec2 vU;void main(){vU=aP.xy;vec2 q=vec2(aP.x*uR.x+aP.y*uR.y,aP.y*uR.x-aP.x*uR.y);gl_Position=uVP*vec4(uC.x+q.x,uC.y+q.y,uC.z,1.0);}';
  const FH = 'precision highp float;varying vec2 vU;uniform sampler2D uTex;uniform float uW;void main(){vec2 p=vU/uW;float r=length(p);gl_FragColor=vec4(mix(texture2D(uTex,vec2(p.x*0.5+0.5,0.5-p.y*0.5)).rgb,vec3(1.0),smoothstep(0.985,1.0,r)),1.0);}';
  // the people standing still (FOLK below, 'still': posed once on the processor); lit a pixel at a time as
  // the moving ones are (FP below)
  const VF = 'attribute vec3 aP;attribute vec4 aC;attribute vec3 aN;uniform mat4 uVP;varying vec3 vC,vN,vW,vO;' +
    'void main(){vC=aC.rgb;vN=aN;vW=aP;vO=aP;gl_Position=uVP*vec4(aP,1.0);}';
  function prog(vs, fs, attrs){
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
    const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs));
    (attrs || []).forEach((a, i) => gl.bindAttribLocation(p, i, a)); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++){ const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); }
    return {p, u};
  }
  function load(){
    const src = glbData('glb', 'pub'); if (!src) return null;
    const G = parse(src); if (!G) return null;
    const {J, bin} = G, ext = gl.getExtension('OES_element_index_uint');
    const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, bin, gl.STATIC_DRAW);
    const parts = {};
    for (const nd of J.nodes){
      const pr = J.meshes[nd.mesh].primitives[0], A = i => J.accessors[i], BV = a => J.bufferViews[a.bufferView], off = a => (BV(a).byteOffset || 0) + (a.byteOffset || 0);
      const ia = A(pr.indices), big = ia.componentType === 5125; if (big && !ext) return null;
      const ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, bin.subarray(off(ia), off(ia) + ia.count * (big ? 4 : 2)), gl.STATIC_DRAW);
      const at = k => { const a = A(pr.attributes[k]); return {off:off(a), stride:BV(a).byteStride || 0, type:a.componentType, norm:!!a.normalized, n:{VEC2:2, VEC3:3, VEC4:4}[a.type]}; };
      parts[nd.name] = {ib, n:ia.count, it:big ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, pos:at('POSITION'), col:at('COLOR_0'), q:at('_PAINT'), t:nd.translation || [0, 0, 0], s:nd.scale || [1, 1, 1], alpha:J.materials[pr.material].alphaMode === 'BLEND'};
    }
    return {vb, parts, A:(J.scenes[0].extras || {}).anchors || {}};
  }
  // The winter board shares its 1024 by 256 texture and single draw with the room's decorations.
  // Top left: the pub name. Beneath it: one swag. Right: wreath, folded star, candle and light.
  function pubChristmas(x){
    let seed = 24;   // stable across visits without touching the game's random stream
    const rand = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    const tau = 2 * Math.PI;
    function dot(a, b, r, colour){
      x.fillStyle = colour; x.beginPath(); x.arc(a, b, r, 0, tau); x.fill();
    }
    function glow(a, b, r){
      const g = x.createRadialGradient(a, b, 0, a, b, r);
      g.addColorStop(0, '#ffe398'); g.addColorStop(0.2, '#ffaf36ad'); g.addColorStop(1, '#ff720000');
      dot(a, b, r, g);
    }
    function leaf(a, b, angle, len, w, colour){
      const u = Math.cos(angle), v = Math.sin(angle);
      x.beginPath(); x.moveTo(a - v*w, b + u*w); x.lineTo(a + u*len, b + v*len); x.lineTo(a + v*w, b - u*w);
      x.fillStyle = colour; x.fill();
    }
    // Layer the short fir tips from shade to light. Place brass and red glass between the bulbs.
    function evergreen(path, steps, bulbs){
      for (const col of ['#0a1610','#123220','#245134','#39714b','#608055']){
        x.fillStyle = col; x.beginPath();
        for (let i = 0; i < steps; i++){
          const [a,b,t] = path(i / steps), r = t + 2.7*(rand() - 0.5), l = 9 + 20*rand();
          x.moveTo(a-3,b-2); x.lineTo(a + Math.cos(r)*l,b + Math.sin(r)*l); x.lineTo(a+3,b+2);
          x.moveTo(a,b-3); x.lineTo(a + Math.cos(r)*l,b + Math.sin(r)*l); x.lineTo(a,b+3);
        }
        x.fill();
      }
      for (let i = 0; i < bulbs; i++){
        const [a,b] = path((i + 0.5)/bulbs), [u,v] = path((i + 0.12)/bulbs);
        const gold = i % 3 === 1, r = gold ? 6 : 8;
        dot(a,b+6,r+1,'#1b140acc'); dot(a,b+4,r,gold ? '#a95910' : '#800f13');
        dot(a-1,b+2,r*0.76,gold ? '#f7bf48' : '#d62723'); dot(a-3,b,1.8,'#ffe3ae');
        glow(u,v,21); dot(u,v,3.6,'#fff7d7');
      }
    }
    function bow(a,b){
      for (const d of [-1,1]){
        leaf(a,b,Math.PI/2+d*0.46,34,7,'#921319');
        leaf(a+19*d,b-4,d>0?2.94:0.2,23,10,'#bf1e24');
        leaf(a+17*d,b-6,d>0?2.8:0.34,19,3,'#fa5535');
      }
      dot(a,b,6,'#ee472d');
    }
    evergreen(t => [23+594*t,148+48*Math.sin(t*Math.PI),t<0.5?0:Math.PI], 250, 11);
    bow(26,147); bow(614,147);
    evergreen(t => [736+61*Math.cos(t*tau),96+61*Math.sin(t*tau),t*tau+1.57], 160, 12);
    bow(736,153);
    // Paper lantern with a lit fold and little perforations on each point.
    x.save(); x.translate(928,96); glow(0,0,95);
    x.fillStyle = '#e8b059'; x.fillRect(-1,-94,2,48);
    for (let k = 0; k < 7; k++){
      for (const side of [-1,1]){
        x.fillStyle = side < 0 ? '#ffd17b' : '#fff3c2'; x.beginPath();
        x.moveTo(0,0); x.lineTo(0,-66); x.lineTo(side*11,-22.84); x.fill();
      }
      for (let i = 0; i < 3; i++) dot(-4,-22-i*9,2-i*0.35,'#fffdeb');
      x.rotate(tau/7);
    }
    dot(0,0,7,'#fffce0'); x.restore();
    // Light from a candle in red glass with a brass foot, and the pool it casts on the wood.
    glow(706,211,18);
    const glass = x.createLinearGradient(695,0,717,0);
    ['#711016','#ed3823','#ad1821','#5e0b0d'].forEach((c,i) => glass.addColorStop(i/3,c));
    x.fillStyle = glass; x.fillRect(695,221,22,29);
    x.beginPath(); x.ellipse(706,249,11,3,0,0,tau); x.fill();
    x.fillStyle = '#ff9661'; x.fillRect(698,224,1,15);
    x.fillStyle = '#fabe59'; x.beginPath(); x.ellipse(706,221,11,3,0,0,tau); x.fill();
    x.beginPath(); x.ellipse(706,250,12,3,0,0,Math.PI); x.lineWidth = 2; x.strokeStyle = '#d59a32'; x.stroke();
    dot(706,217,4,'#ffb224'); leaf(706,217,-1.48,12,4,'#fff4bf');
    glow(793,224,31);
    // Coals, birch logs and flames just inside the blackened opening of the hearth.
    x.save(); x.translate(904,244);
    const fire = x.createRadialGradient(0,0,1,0,0,50);
    fire.addColorStop(0,'#ffb631'); fire.addColorStop(0.48,'#e0350baf'); fire.addColorStop(1,'#9c170000');
    x.fillStyle = fire; x.fillRect(-51,-50,102,54);
    for (let i = -5; i <= 5; i++){
      const a = i * 6, h = (42 - Math.abs(a))*(0.55 + rand()*0.55), tip = 12*rand()-6;
      for (const [f,c] of [[1,'#ff6b0c'],[0.72,'#ffc033'],[0.43,'#fff9ad']]){
        x.fillStyle = c; x.beginPath(); x.moveTo(a-8*f,0);
        x.bezierCurveTo(a-12*f,-h*0.25*f,a+4,-h*0.65*f,a+tip,-h*f);
        x.quadraticCurveTo(a+11*f,-h*0.35*f,a+7*f,0); x.fill();
      }
    }
    for (const [a,b,t] of [[-35,0,0.14],[-7,5,-0.23]]){
      x.save(); x.translate(a,b); x.rotate(t); x.fillStyle = '#512210'; x.fillRect(0,-3,42,8);
      x.fillStyle = '#ff852a'; x.fillRect(0,-3,42,1.5); dot(0,1,4,'#843d15'); x.restore();
    }
    for (let i = 0; i < 32; i++) dot(rand()*60-30,rand()*7+1,rand()*1.4,'#ff6918');
    x.restore();
  }
  // the board over the bar: the place's name painted on a canvas
  function signTex(name, festive){
    const c = document.createElement('canvas'); c.width = 1024; c.height = 256; const x = c.getContext('2d');
    if (festive){ pubChristmas(x); x.scale(640/1024,112/256); x.beginPath(); x.rect(0,0,1024,256); x.clip(); }
    x.textAlign = 'center'; x.textBaseline = 'middle';
    x.fillStyle = '#e9cf8a'; x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = 6; x.shadowOffsetY = 3;
    let fs = 128; x.font = '700 ' + fs + 'px Georgia, "Times New Roman", serif'; const t = String(name).toUpperCase();
    while (x.measureText(t).width > 940 && fs > 40){ fs -= 6; x.font = '700 ' + fs + 'px Georgia, "Times New Roman", serif'; }
    x.fillText(t, 512, 136);
    x.font = 'italic 600 40px Georgia, serif'; x.fillStyle = '#c9b178'; x.shadowBlur = 0; x.fillText('— ' + L('puben', 'the pub') + ' —', 512, 34);
    const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c);
    return tex;
  }
  // Reuse the two sign buffers on a change of season. Room coordinates in metres from tools/harbour/pub.py.
  function signGeometry(sq, festive){
    const p = [], uv = [];
    function quad(corners, a, b, w, h){
      for (const i of [0,1,2,0,2,3]){
        p.push(...corners[i]); uv.push((a+(i===1 || i===2 ? w : 0))/1024, (b+(i<2 ? h : 0))/256);
      }
    }
    quad(P.A.sign, 0, 0, festive ? 640 : 1024, festive ? 112 : 256);
    if (festive){
      const hang = (tile, x, y, z, w, h, side = false) => {
        const dx = side ? 0 : w/2, dy = side ? w/2 : 0;
        quad([pg(x-dx,y-dy,z), pg(x+dx,y+dy,z), pg(x+dx,y+dy,z+h), pg(x-dx,y-dy,z+h)], ...tile);
      };
      const fir = [0,112,640,144], ring = [640,0,192,192], star = [832,0,192,192];
      // Top shelf, chimney breast, mantel and lintel. Leave the sign, boards and wheel clear.
      for (const x of [-2.3,-0.5,1.3]) hang(fir,x,7.63,1.84,1.96,0.34);
      hang(ring,-5.42,4.2,1.35,1.12,1.12,true);
      hang(fir,-5.30,4.2,0.92,2.02,0.33,true);
      hang(fir,4,0.12,2.12,1.32,0.22);
      hang(fir,5.89,4,1.80,1.5,0.25,true);
      hang([848,192,112,64],-5.445,4.2,0.045,0.98,0.61,true);
      // The cord of each paper star meets its window frame.
      for (const x of [-4.375,-1.625,1.125]) hang(star,x,0.13,1.33,0.96,0.96);
      hang(star,5.87,1.875,1.33,0.96,0.96,true);
      hang(star,-5.87,1.07,1.65,0.64,0.64,true);   // above the little framed picture
      // Votives on wood. The pool sits on the tabletop and the glass faces the bar stool.
      for (const [x,y,z,r] of [[0.38,6.38,1.08,0.19],[-1.63,6.4,1.08,0.19],[0.34,1.73,0.75,0.19],[-3.32,2.54,0.74,0.13]]){
        const top = z + 0.002;
        quad([pg(x-r,y-r,top),pg(x+r,y-r,top),pg(x+r,y+r,top),pg(x-r,y+r,top)],761,192,64,64);
        const d = r*0.55;
        quad([pg(x-d,y-d,top),pg(x+d,y-d,top),pg(x+d,y+d,top),pg(x-d,y+d,top)], ...ring);
        hang([674,192,64,63],x,y,top,r,r*0.95, x < -3);
      }
    }
    gl.bindBuffer(gl.ARRAY_BUFFER, sq.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(p), gl.STATIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, sq.u); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(uv), gl.STATIC_DRAW);
    sq.n = p.length / 3; sq.festive = festive;
  }
  function init(){
    if (gl) return true; if (failed) return false;
    if (/no3d/.test(location.hash)){ failed = true; return false; }      // the tests without 3D (KYST_LITE) get the wheel as before
    if (typeof MODELS !== 'undefined' && !MODELS.near) return false;      // the model is still on its way (ui/11-boot.js bootDataLate): the flat picture this time, not for good
    try {
      gl = cv.getContext('webgl', {antialias:!low(), alpha:false, powerPreference:'high-performance'}) || cv.getContext('experimental-webgl');
      if (gl && gl.isContextLost()){ gl = null; return false; }      // still lost (klynge:b26b3468): the flat picture this time, the room when it is back
      if (!gl) throw new Error('no webgl');
      // (the inputs numbered here, as drawPart sends them: a driver left to number them itself may swap the colour and the paint data, and
      // the room was bright green and black, tilbakemelding #1802)
      const pr = prog(VS, FS, ['aP', 'aC', 'aQ']), pt = prog(VT, FT, ['aP', 'aU']), M = load(); if (!M) throw new Error('no model');
      P = Object.assign(M, {pr, pt, sq:M.A.sign && {b:gl.createBuffer(), u:gl.createBuffer()}, stex:null, sname:''});
      if (P.A.spots && !P.A.spots.some(q => q[0] === 'brag')) P.A.spots.push(['brag', pg((BRAG_Q.x0 + BRAG_Q.x1) / 2, BRAG_Q.y, (BRAG_Q.z0 + BRAG_Q.z1) / 2), 0.7]);   // (Puben 2 P5: the wall's tall tale)
      if (P.A.spots && !P.A.spots.some(q => q[0] === 'slate')) P.A.spots.push(['slate', pg((SLATE_Q.x0 + SLATE_Q.x1) / 2, SLATE_Q.y, (SLATE_Q.z0 + SLATE_Q.z1) / 2), 0.7]);   // (the quiz night's slate: only while it runs)
      try { P.pf = prog(VF, FP(), ['aP', 'aC', 'aN']); } catch (e){ P.pf = null; console.error('pub folk', e); }   // (without it the room as before)
      PL.seat.clear(); fkInit(); romKlar();
      return true;
    } catch (e){ failed = true; gl = null; console.error('pub 3d', e); return false; }   // (the error trap sends it: the page falls back to the flat picture)
  }

  // the pictures of the room, the depth and the wheel's face. Not where the pub has stopped the device before (SV); on the lowest 3D level
  // smaller ones. What fails here leaves the model as it was
  const pubRom = sted => { const N = {sted, ild:'pub-ild-' + sted}; for (const k of ['f', 'l', 'r', 'b', 'u', 'd']) N[k] = 'pub-' + k + '-' + sted; return N; };
  const stedet = () => seatEye ? 'k' + PKC.me : 'bar';
  function romKlar(){
    P.rom = null; P.gml = false; P.t0 = performance.now(); if (SV.lvl > 0 || /romav/.test(location.hash) || !ROM.finnes('pub-f-bar') || !ROM.finnes('pub-dybde')) return;
    try {
      const M = P, lite = low(); M.pd = prog(VD, FD, ['aP']); M.ph = prog(VH, FH, ['aP']); const W = P.A.wheel.r;
      M.hb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, M.hb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-W, -W, 0, W, -W, 0, -W, W, 0, W, W, 0]), gl.STATIC_DRAW);
      M.rom = ROM.ny(gl, prog, lite ? 1024 : 0, lite ? 1 : 2); M.rom.vil(pubRom('bar'));
      ROM.raa('pub-dybde').then(b => { if (P !== M || !gl || gl.isContextLost()) return; const n = new DataView(b).getUint32(0, true), m = new DataView(b).getUint32(4, true);
        M.dv = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, M.dv); gl.bufferData(gl.ARRAY_BUFFER, new Int16Array(b, 8, n * 3), gl.STATIC_DRAW); M.di = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, M.di); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(b, 8 + n * 6, m * 3), gl.STATIC_DRAW); M.dn = m * 3; }).catch(e => { if (M.rom) M.rom.slipp(); M.rom = null; console.warn('puben: dybden kom ikke, den enkle modellen vises', e); });
      M.rom.bilde('pub-hjul').then(t => { M.ht = t; }).catch(e => console.warn('puben: hjulets bilde kom ikke', e));
    } catch (e){ P.rom = null; console.warn('puben: rommet av bilder virket ikke', e); }
  }
  // the wheel's face over the picture's white one, turned as the wheel is
  function hjulBilde(){
    if (!P.ht) return false; const q = P.ph, c = P.A.wheel.c; gl.useProgram(q.p); gl.uniformMatrix4fv(q.u.uVP, false, VP); gl.uniform3f(q.u.uC, c[0], c[1], c[2] + 0.052); gl.uniform2f(q.u.uR, Math.cos(WH.a), Math.sin(WH.a)); gl.uniform1f(q.u.uW, P.A.wheel.r);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, P.ht); gl.uniform1i(q.u.uTex, 0); gl.enable(gl.BLEND); gl.blendFunc(gl.DST_COLOR, gl.ZERO); gl.depthMask(false); gl.disableVertexAttribArray(1); gl.disableVertexAttribArray(2);
    gl.bindBuffer(gl.ARRAY_BUFFER, P.hb); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true); gl.disable(gl.BLEND); return true;
  }

  // ---------- matrices (column-major) ----------
  const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++){ let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; };
  const persp = (fy, a, n, f) => { const t = 1 / Math.tan(fy / 2); return new Float32Array([t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]); };
  const basis = () => { const cy = Math.cos(cam.yaw), sy = Math.sin(cam.yaw), cp = Math.cos(cam.pitch), sp = Math.sin(cam.pitch);
    const f = [-sy * cp, sp, -cy * cp], r = [cy, 0, -sy], u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]; return {f, r, u}; };
  function viewM(e){ const {f, r, u} = basis(), d = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    return new Float32Array([r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, -d(r, e), -d(u, e), d(f, e), 1]); }
  const TS = (t, s) => new Float32Array([s[0], 0, 0, 0, 0, s[1], 0, 0, 0, 0, s[2], 0, t[0], t[1], t[2], 1]);
  const RZ = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); };
  // the field of view: about 64° across in landscape, taller in portrait so the bar still fits
  const fovY = asp => asp >= 1 ? 2 * Math.atan(Math.tan(32 * Math.PI / 180) / asp) * 1.25 : Math.min(1.45, 2 * Math.atan(Math.tan(34 * Math.PI / 180) / asp));

  // ---------- a frame ----------
  let VP = null, ASP = 1, FY = 1, DIM = 1;
  function drawPart(pt, M, alpha){
    const p = P.pr; gl.uniformMatrix4fv(p.u.uM, false, M); gl.uniform1f(p.u.uA, alpha);
    gl.bindBuffer(gl.ARRAY_BUFFER, P.vb);
    gl.vertexAttribPointer(0, 3, pt.pos.type, pt.pos.norm, pt.pos.stride, pt.pos.off);
    gl.vertexAttribPointer(1, 4, pt.col.type, pt.col.norm, pt.col.stride, pt.col.off);
    gl.vertexAttribPointer(2, 2, pt.q.type, false, pt.q.stride, pt.q.off);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, pt.ib); gl.drawElements(gl.TRIANGLES, pt.n, pt.it, 0);
  }
  function frame(now){
    raf = on ? requestAnimationFrame(frame) : 0; if (!on || !gl || document.hidden) return;
    // (dt for the motion: at most 0.1 s, never back; the frame counter takes the real step, at most 1 s: a device under 4 frames a second
    // never reached the half second the step down counts over when it took the clamped one, kontrollen 03.12.2026)
    const t = clk != null ? clk : now / 1000, raw = Math.max(0, t - (tLast || t)), dt = Math.min(0.1, raw); tLast = t; if (raw > 0){ PFT.sum += Math.min(1, raw); PFT.n++; }
    // the canvas at the screen's size (at most 2 pixels a point, 1 on the lowest level)
    const dpr = Math.min(low() ? 1 : 2, window.devicePixelRatio || 1), w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
    if (cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; }
    gl.viewport(0, 0, w, h); ASP = w / Math.max(1, h); FY = fovY(ASP) * cam.fov;
    if (seatEye && (ASP < 1) !== PKC.wasTall) sit(true, PKC.me);   // (the screen turned while she sits at the cards)
    const E = EYE() || [0, 1.5, -5.3]; VP = mul(persp(FY, ASP, 0.04, 90), viewM(E));
    // the fire flickers: a few beating waves and a drifting noise
    flick += ((1 + 0.13 * Math.sin(t * 7.3) + 0.08 * Math.sin(t * 13.7 + 1.3) + 0.05 * Math.sin(t * 23.1 + 0.4) + (Math.random() - 0.5) * 0.12) - flick) * Math.min(1, dt * 12);
    // the wheel: easing out to where the draw put it
    if (WH.busy){ const k = Math.min(1, (t - WH.t0) / WH.dur), e = 1 - Math.pow(1 - k, 3.6); WH.a = WH.from + (WH.to - WH.from) * e;
      if (k >= 1){ WH.busy = false; WH.a = WH.to % (2 * Math.PI); const d = WH.done; WH.done = null; if (d) d(); } }
    gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); gl.depthMask(true);
    const R = P.parts.room, W = P.parts.wheel, Gp = P.parts.glass, rom = P.dn ? P.rom : null, sted = stedet();
    // the room of pictures when its faces from this place are in: the model under it only while it fades in over it (P.gml); DIM: how far
    // the rest is faded up from the dark. The depth is a file of its own: without it the dark lasts two seconds from the door at most, as for the
    // faces (P.t0), and then the model stands there till it comes (a slow line left the pub black for as long as the file took, 29.12.2026)
    if (P.rom) P.rom.vil(pubRom(sted));
    const vent = !!P.rom && (rom ? rom.venter(sted) : (P.rom.venter(sted) || P.rom.klar(sted)) && performance.now() - P.t0 < 2000), bilde = !!rom && rom.klar(sted), modell = !vent && !(bilde && (rom.a >= 1 || !P.gml)); DIM = 1;
    if (modell){
      P.gml = true; const p = P.pr; gl.useProgram(p.p); gl.uniformMatrix4fv(p.u.uVP, false, VP); gl.uniform1f(p.u.uT, t); gl.uniform1f(p.u.uFl, flick);
      for (let i = 0; i < 3; i++) gl.enableVertexAttribArray(i);
      drawPart(R, TS(R.t, R.s), 1);
      if (W){ const c = P.A.wheel.c; drawPart(W, mul(mul(TS(c, [1, 1, 1]), RZ(-WH.a)), TS(W.t, W.s)), 1); }
    }
    if (bilde){
      const a = rom.tegn(VP, E, flick, t, dt, sted); if (!modell){ P.gml = false; DIM = a; }
      gl.enableVertexAttribArray(0); gl.disableVertexAttribArray(1); gl.disableVertexAttribArray(2); gl.colorMask(false, false, false, false); gl.clear(gl.DEPTH_BUFFER_BIT); gl.useProgram(P.pd.p); gl.uniformMatrix4fv(P.pd.u.uVP, false, VP);
      gl.bindBuffer(gl.ARRAY_BUFFER, P.dv); gl.vertexAttribPointer(0, 3, gl.SHORT, false, 6, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, P.di); gl.drawElements(gl.TRIANGLES, P.dn, gl.UNSIGNED_SHORT, 0); gl.colorMask(true, true, true, true);
      hjulBilde();
    } else if (vent) DIM = 0;
    P.vist = bilde ? sted : modell ? 'modell' : ''; for (let i = 0; i < 3; i++) gl.enableVertexAttribArray(i);
    if (DIM > 0) fkDraw(t, dt, E);
    // the name board, then the glass
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    if (Gp && modell){ gl.useProgram(P.pr.p); drawPart(Gp, TS(Gp.t, Gp.s), 0.1); }
    gl.disableVertexAttribArray(2);
    const nm = placeName();
    if (P.sq && nm){
      const festive = julaOn();
      if (P.sname !== nm || P.sq.festive !== festive){
        if (P.sq.festive !== festive) signGeometry(P.sq, festive);
        if (P.stex) gl.deleteTexture(P.stex);
        P.stex = signTex(nm, festive); P.sname = nm;
      }
      const q = P.pt; gl.useProgram(q.p); gl.uniformMatrix4fv(q.u.uVP, false, VP); gl.uniform1f(q.u.uK, DIM * (festive ? 0.96 + 0.04 * flick : 0.55 + 0.1 * flick));
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, P.stex); gl.uniform1i(q.u.uTex, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, P.sq.b); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, P.sq.u); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 0, 0);
      gl.drawArrays(gl.TRIANGLES, 0, P.sq.n);
    }
    drawCards(); drawWalls();
    gl.depthMask(true); gl.disable(gl.BLEND);
    labels();
    if (now - (frame.chk || 0) > 1000){ frame.chk = now; svBeat(true); tick(); }
  }
  const placeName = () => { const pt = portById(S.boat.port); return pt ? String(pt.place || pt.name || '').replace(/\s+(fiskemottak|mottak|fiskebruk)$/i, '') : ''; };

  // ---------- the other players in the pub (Puben 2 P2, 02.12.2026; Jonas: «se hverandre i puben med navn over figuren», V4 A: the
  // player's name over the figure and the boat's under it) ----------
  // Who: the players the relay says are in this pub (ui/10h-world.js rtPubIds; the state byte 11 a game sends while its pub is open).
  // Where: the free seats, in pub.py's frame (x, y into the room, z up; the game's x, z, -y): the stool left of the player's, the third
  // chair at the cards, the fiskarlag's benches, the fourth chair at the crew's table. A player keeps the seat she got while she stays;
  // a new one takes the first that is free. At most eight are drawn (nine seats). The name is the one the database gives with her boat
  // (pos_world: the player's name as the leaderboards, never free text), and with none yet only the figure stands there.
  const PL = {ids:[], seat:new Map(), lab:new Map(), who:new Map(), cap:0, slow:0};
  const PL_FREE = 9;   // the seats a player in the room may get (the card chairs over it go only to those at the table)
  const SEATS = (() => {
    const out = [[-1.2, 5.53, 0.81, 0]];   // the stool: facing the bar
    const at = (cx, cy, r, a, z) => { const x = cx + r * Math.cos(a), y = cy + r * Math.sin(a); return [x, y, z, Math.atan2(-(cx - x), cy - y)]; };
    out.push(at(3.7, 2.9, 0.72, Math.PI / 2 + 0.3, 0.47));   // the cards
    for (const [x, y] of [[0.15, 1.02], [1.25, 2.38], [1.25, 1.02], [0.15, 2.38], [0.7, 1.02], [0.7, 2.38]]) out.push([x, y, 0.45, y < 1.7 ? 0 : Math.PI]);   // the benches
    out.push(at(-3.3, 2.5, 0.78, Math.PI * 5 / 4, 0.47));   // the crew's table
    // (Puben 2 P4: the other three chairs at the cards, Alf's, Kåre's and Ottar's (pub.py CARD_CHAIRS), only for a player at the
    // database's table: never handed out as a free seat, PL_FREE)
    for (const a of [0.3, Math.PI + 0.3, -Math.PI / 2 + 0.3]) out.push(at(3.7, 2.9, 0.72, a, 0.47));
    return out;
  })();
  // ---------- what the game paints on the room's walls (Puben 2 P5, steg 195): «Kveldens skrøne» and the live quiz ----------
  // pub.py's frame (x right along the bar, y into the room, z up) to the game's (x, z, -y). The tall tale is a board on the back wall
  // right of the name board, over the back bar's top shelf (SIGN in pub.py: x -1.6 to 0.8 at 2.38-2.72 m; the ceiling at 2.9; the shelf's bottles reach
  // 2.44, the wheel starts at x 3.25), the live quiz a slate laid over the chalkboard on the left wall (CHALK: x -5.97, y 6.15-7.25,
  // z 1.1-1.85) only while the evening runs. Both in the texture shader (P.pt) with the sign's light, as the cards; a canvas is drawn
  // again only when what it shows has changed (sig), at most once a second for the quiz's clock.
  const pg = (x, y, z) => [x, z, -y];
  const BRAG_Q = {x0:0.95, x1:2.6, y:7.95, z0:2.46, z1:2.86, W:1024, H:248};
  const CHALK_Q = {x:-5.945, y0:6.15, y1:7.25, z0:1.1, z1:1.85, W:1024, H:698};
  // (the chalkboard is 6 m from the stool and behind the regular on the next stool: its text is some 8 px on a phone. On the quiz night
  // the bartender also puts a slate on the back wall left of the name board, mirroring the tall tale, where it reads from the stool)
  const SLATE_Q = {x0:-3.35, x1:-1.75, y:7.95, z0:2.44, z1:2.86, W:1024, H:268};
  const WALL = {};
  // corners bottom left, bottom right, top right, top left as seen from the room
  const bragCorners = () => { const Q = BRAG_Q; return [pg(Q.x0, Q.y, Q.z0), pg(Q.x1, Q.y, Q.z0), pg(Q.x1, Q.y, Q.z1), pg(Q.x0, Q.y, Q.z1)]; };
  const slateCorners = () => { const Q = SLATE_Q; return [pg(Q.x0, Q.y, Q.z0), pg(Q.x1, Q.y, Q.z0), pg(Q.x1, Q.y, Q.z1), pg(Q.x0, Q.y, Q.z1)]; };
  const chalkCorners = () => { const Q = CHALK_Q; return [pg(Q.x, Q.y0, Q.z0), pg(Q.x, Q.y1, Q.z0), pg(Q.x, Q.y1, Q.z1), pg(Q.x, Q.y0, Q.z1)]; };
  function wallQuad(key, corners, sig, paint, k){
    const w = WALL[key] || (WALL[key] = {sig:null});
    if (!w.b){ const C = corners(), p = [...C[0], ...C[1], ...C[2], ...C[0], ...C[2], ...C[3]], uv = [0, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0];
      w.b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, w.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(p), gl.STATIC_DRAW);
      w.u = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, w.u); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(uv), gl.STATIC_DRAW); }
    if (w.sig !== sig){ const c = paint(); if (!w.tex) w.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, w.tex);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); w.sig = sig; w.n = (w.n || 0) + 1; }
    const q = P.pt; gl.useProgram(q.p); gl.uniformMatrix4fv(q.u.uVP, false, VP); gl.uniform1f(q.u.uK, k * DIM);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, w.tex); gl.uniform1i(q.u.uTex, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, w.b); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, w.u); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, 6); w.drawn = true;
  }
  // a fish's side as a silhouette in the box X, Y, w, h (the tail to the left)
  function fishShape(x, c0, c1, X, Y, w, h){
    x.save(); x.translate(X, Y + h / 2); x.beginPath();
    x.moveTo(w, 0); x.bezierCurveTo(w * 0.86, -h * 0.5, w * 0.42, -h * 0.55, w * 0.2, -h * 0.12);
    x.lineTo(0, -h * 0.5); x.lineTo(w * 0.06, 0); x.lineTo(0, h * 0.5); x.lineTo(w * 0.2, h * 0.12);
    x.bezierCurveTo(w * 0.42, h * 0.55, w * 0.86, h * 0.5, w, 0); x.closePath();
    const g = x.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, c0); g.addColorStop(1, c1); x.fillStyle = g; x.fill();
    x.fillStyle = '#1a120a'; x.beginPath(); x.arc(w * 0.84, -h * 0.08, Math.max(2, h * 0.07), 0, 2 * Math.PI); x.fill(); x.restore();
  }
  const fitFont = (x, t, max, size, style) => { let fs = size; x.font = style.replace('%', fs); while (x.measureText(t).width > max && fs > 14){ fs -= 2; x.font = style.replace('%', fs); } return fs; };
  // the tall tale's board: the title, the biggest fish large on the left, the next two on the right (all of them in the panel)
  function bragPaint(rows){
    const Q = BRAG_Q, c = document.createElement('canvas'); c.width = Q.W; c.height = Q.H; const x = c.getContext('2d'), W = Q.W, H = Q.H;
    x.fillStyle = '#5a3b1c'; x.fillRect(0, 0, W, H); x.fillStyle = '#21160c'; x.fillRect(10, 10, W - 20, H - 20);
    x.strokeStyle = '#b08d4a'; x.lineWidth = 3; x.strokeRect(18, 18, W - 36, H - 36);
    x.textBaseline = 'middle'; x.textAlign = 'center'; x.fillStyle = '#c9b178'; x.font = 'italic 600 30px Georgia, "Times New Roman", serif';
    x.fillText('— ' + L('Kveldens skrøne', 'Tonight\'s tall tale') + ' —', W / 2, 42);
    const gold = '#e9cf8a', cream = '#efe3c4', dim = '#bfa877', serif = 'Georgia, "Times New Roman", serif';
    if (!rows.length){ x.fillStyle = cream; fitFont(x, L('Ingen fisk på veggen ennå denne uka', 'No fish on the wall yet this week'), W - 80, 40, '600 %px ' + serif);
      x.fillText(L('Ingen fisk på veggen ennå denne uka', 'No fish on the wall yet this week'), W / 2, 130);
      x.fillStyle = dim; fitFont(x, L('Ukas største fra hver båt i havna henger her', 'The week\'s biggest from each boat in the harbour hangs here'), W - 80, 28, 'italic %px ' + serif);
      x.fillText(L('Ukas største fra hver båt i havna henger her', 'The week\'s biggest from each boat in the harbour hangs here'), W / 2, 188); return c; }
    const top = rows[0], half = rows.length > 1 ? 560 : W - 40;
    fishShape(x, '#c9d3d6', '#7d8a8f', 40, 80, 190, 92);
    const t0 = top.name + ' ' + fmt(top.kg, 1) + ' kg', b = '«' + (top.boat || '–') + '»' + (top.user ? ' · ' + top.user : '');
    x.textAlign = 'left'; x.fillStyle = gold; fitFont(x, t0, half - 260, 52, '700 %px ' + serif); x.fillText(t0, 250, 106);
    x.fillStyle = cream; fitFont(x, b, half - 260, 32, '600 %px ' + serif); x.fillText(b, 250, 158);
    x.fillStyle = dim; x.font = 'italic 30px ' + serif; x.fillText(L('skål ×' + top.sk, 'cheers ×' + top.sk), 250, 202);
    if (rows.length > 1){ x.strokeStyle = 'rgba(176,141,74,.6)'; x.lineWidth = 2; x.beginPath(); x.moveTo(580, 70); x.lineTo(580, H - 32); x.stroke();
      rows.slice(1, 3).forEach((r, i) => { const y = 94 + i * 76;
        const t1 = (i + 2) + '. ' + r.name + ' ' + fmt(r.kg, 1) + ' kg', t2 = '«' + (r.boat || '–') + '» · ' + L('skål ×' + r.sk, 'cheers ×' + r.sk);
        x.fillStyle = gold; fitFont(x, t1, 400, 38, '700 %px ' + serif); x.fillText(t1, 600, y);
        x.fillStyle = cream; fitFont(x, t2, 390, 28, 'italic %px ' + serif); x.fillText(t2, 610, y + 32); }); }
    return c;
  }
  // the slate over the chalkboard while the live quiz runs: chalk on a dark green board
  function chalkPaint(B){
    const Q = CHALK_Q, c = document.createElement('canvas'); c.width = Q.W; c.height = Q.H; const x = c.getContext('2d'), W = Q.W, H = Q.H, hand = '"Segoe Print", "Comic Sans MS", "DejaVu Sans", sans-serif';
    x.fillStyle = '#1d2a22'; x.fillRect(0, 0, W, H); x.strokeStyle = '#4a3420'; x.lineWidth = 14; x.strokeRect(7, 7, W - 14, H - 14);
    x.textBaseline = 'middle'; x.textAlign = 'center'; x.fillStyle = '#f2efe4'; fitFont(x, B.title, W - 80, 64, '700 %px ' + hand); x.fillText(B.title, W / 2, 72);
    // a text broken to the board's width, from y; the y after it
    const wrap = (t, y, size, max, col, lineH) => { x.fillStyle = col; x.font = '600 ' + size + 'px ' + hand; const words = String(t).split(' '); let ln = '', yy = y;
      for (const wd of words){ const tt = ln ? ln + ' ' + wd : wd; if (x.measureText(tt).width > max && ln){ x.fillText(ln, W / 2, yy); ln = wd; yy += lineH; } else ln = tt; }
      if (ln) x.fillText(ln, W / 2, yy); return yy + lineH; };
    if (B.ph === 'q'){
      let y = wrap(B.q, 160, 44, W - 90, '#f2efe4', 54) + 12;
      x.textAlign = 'left';
      B.a.forEach((t, k) => { const on = B.right === k; x.fillStyle = on ? '#bff0a0' : '#e6e1cf'; fitFont(x, t, W - 160, 40, '600 %px ' + hand); x.fillText(t, 90, y);
        if (on){ const tw = Math.min(W - 160, x.measureText(t).width); x.strokeStyle = '#bff0a0'; x.lineWidth = 4; x.beginPath(); x.ellipse(90 + tw / 2, y, tw / 2 + 30, 32, 0, 0, 2 * Math.PI); x.stroke(); }
        y += 66; });
      x.textAlign = 'center'; x.fillStyle = '#f0d98a'; fitFont(x, B.foot, W - 80, 40, '600 %px ' + hand); x.fillText(B.foot, W / 2, H - 56);
    } else { let y = 210; for (const t of B.lines){ x.fillStyle = '#e6e1cf'; fitFont(x, t, W - 100, 50, '600 %px ' + hand); x.fillText(t, W / 2, y); y += 100; } }
    return c;
  }
  // the slate behind the bar: the question and the three answers side by side, in chalk
  function slatePaint(B){
    const Q = SLATE_Q, c = document.createElement('canvas'); c.width = Q.W; c.height = Q.H; const x = c.getContext('2d'), W = Q.W, H = Q.H, hand = '"Segoe Print", "Comic Sans MS", "DejaVu Sans", sans-serif';
    x.fillStyle = '#4a3420'; x.fillRect(0, 0, W, H); x.fillStyle = '#1d2a22'; x.fillRect(12, 12, W - 24, H - 24); x.textBaseline = 'middle';
    // up to n lines of t in the box (cx the middle, w wide) from y, the font made smaller until it fits
    const box = (t, cx, y, w, size, n, col, lh) => { x.fillStyle = col; let fs = size, lines;
      for (;;){ x.font = '600 ' + fs + 'px ' + hand; lines = []; let ln = '';
        for (const wd of String(t).split(' ')){ const tt = ln ? ln + ' ' + wd : wd; if (x.measureText(tt).width > w && ln){ lines.push(ln); ln = wd; } else ln = tt; }
        if (ln) lines.push(ln); if ((lines.length <= n && lines.every(l => x.measureText(l).width <= w)) || fs <= 16) break; fs -= 2; }
      lines.slice(0, n).forEach((l, i) => x.fillText(l, cx, y + i * fs * (lh || 1.15))); return fs; };
    x.textAlign = 'center';
    if (B.ph === 'q'){
      x.textAlign = 'left'; x.fillStyle = '#f2efe4'; x.font = '700 30px ' + hand; x.fillText(B.title, 36, 42);
      x.textAlign = 'right'; x.fillStyle = '#f0d98a'; x.font = '600 30px ' + hand; x.fillText(B.foot, W - 36, 42);
      x.textAlign = 'center'; box(B.q, W / 2, 94, W - 80, 40, 2, '#f2efe4');
      B.a.forEach((t, k) => { const cx = 36 + 158 + k * 318, on = B.right === k; box(t, cx, 196, 296, 30, 2, on ? '#bff0a0' : '#e6e1cf');
        if (on){ x.strokeStyle = '#bff0a0'; x.lineWidth = 4; x.beginPath(); x.ellipse(cx, 212, 156, 46, 0, 0, 2 * Math.PI); x.stroke(); } });
    } else { x.fillStyle = '#f2efe4'; x.font = '700 46px ' + hand; x.fillText(B.title, W / 2, 62); box(B.lines.join('   ·   '), W / 2, 150, W - 80, 40, 2, '#e6e1cf', 1.3); }
    return c;
  }
  function drawWalls(){
    if (!P || !P.pt || typeof PUBSOC === 'undefined') return;
    const rows = PUBSOC.bragRows().slice(0, 4), sig = S.lang + JSON.stringify(rows.map(r => [r.name, r.kg, r.boat, r.user, r.sk]));
    wallQuad('brag', bragCorners, sig, () => bragPaint(rows), 0.62 + 0.08 * flick);
    const B = PUBSOC.liveBoard(); if (WALL.chalk) WALL.chalk.drawn = false; if (WALL.slate) WALL.slate.drawn = false;
    if (B){ const sg = S.lang + JSON.stringify(B); wallQuad('chalk', chalkCorners, sg, () => chalkPaint(B), 0.7 + 0.06 * flick); wallQuad('slate', slateCorners, sg, () => slatePaint(B), 0.72 + 0.06 * flick); }
  }

  // ---------- the card table (Puben 2 P3, steg 194): she sits in its third chair (SEATS[1]) and the cards lie on the table ----------
  // pub.py's frame (x, y, z up); the game's is (x, z, -y). The table's middle is the spot 'cards' (T_CARD in pub.py), its top 0.74 m
  // (TOPS 'round'); the chairs at 0.3 (cards0), π + 0.3 (cards1) and π/2 + 0.3 (hers), 0.72 m out. A card is 72 by 100 mm (a little
  // over a real one, 63 by 88, so its rank reads on a phone from the chair), lying 6 mm over the table (over the bake's loose cards at
  // 742-746 mm), all turned to be read from her chair: the board across the middle, each hand 0.27 m out towards its chair.
  // Four chairs since Puben 2 P4 (steg 196; Jonas 04.12.2026 «Kortbordet må ha 4 stoler»): ch is each chair's angle round the table, 0
  // Alf's, 1 hers at the table alone, 2 Kåre's, 3 Ottar's (pub.py CARD_CHAIRS); CH_SEAT the chair in SEATS. At the database's table she
  // may sit in any of them (PKR.view().me), and the board is turned to be read from there.
  const PK_SEAT = 1, CH_SEAT = [9, 1, 10, 11], NPC_CH = {cards0:0, cards1:2, cards2:3};
  const PKC = {eye:1.42, in:-0.18, low:0.02, tall:{eye:1.58, in:-0.5, low:0.04}, rom:{eye:1.58, in:-0.5, low:0.02}, wasTall:null, top:0.74, z:0.75, w:0.072, h:0.1, gap:0.078, bx:-0.06, by:0.04, hand:0.31, pair:0.042,
    ch:[0.3, Math.PI / 2 + 0.3, Math.PI + 0.3, -Math.PI / 2 + 0.3], me:1};
  // sit down (true, in chair ch) or get up (false): the eye over her chair, leaning in a little, looking at the table
  function sit(v, ch){
    if (!P) return;
    if (!v){ if (seatEye){ seatEye = null; cam.fov = 1; turnTo('cards', 0.2); } return; }
    if (ch != null && ch >= 0 && ch < 4) PKC.me = ch; turnId++;
    const s = SEATS[CH_SEAT[PKC.me]], sp = (P.A.spots || []).find(q => q[0] === 'cards'); if (!sp) return;
    const c = sp[1], sx = s[0], sz = -s[1], dx = c[0] - sx, dz = c[2] - sz, len = Math.hypot(dx, dz) || 1;
    // (in portrait the eye stands farther back and higher, so both the others' heads are in the narrower picture; turned, it moves)
    const tall = cv.clientHeight > cv.clientWidth, K = tall ? PKC.tall : P.rom ? PKC.rom : PKC; PKC.wasTall = tall;   // (the pictures are taken from one place at each chair, tools/harbour/pubrom.py oye: lying, the lens is a little longer instead of the eye nearer)
    seatEye = [sx + dx / len * K.in, K.eye, sz + dz / len * K.in];
    cam.yaw = Math.atan2(-dx, -dz); cam.pitch = Math.atan2(PKC.top - K.eye, len - K.in) - K.low; cam.fov = K === PKC.rom ? 0.84 : 1;
    for (const [id, k] of [...PL.seat]) if (k === CH_SEAT[PKC.me]) PL.seat.delete(id);
  }
  // the card faces: one canvas of 13 × 4 faces and the back (cell 13 of the first row), drawn once
  const CD = {tex:null, buf:null, uv:null, n:0, CW:128, CH:178};
  function cardAtlas(){
    const c = document.createElement('canvas'), W = CD.CW, Hh = CD.CH; c.width = W * 14; c.height = Hh * 4; const x = c.getContext('2d');
    const rr = (X, Y, w, h, r) => { x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + w, Y, X + w, Y + h, r); x.arcTo(X + w, Y + h, X, Y + h, r); x.arcTo(X, Y + h, X, Y, r); x.arcTo(X, Y, X + w, Y, r); x.closePath(); };
    const SU = ['♣', '♦', '♥', '♠'], RK = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A'];
    for (let r = 0; r < 13; r++) for (let su = 0; su < 4; su++){
      const X = r * W, Y = su * Hh; rr(X + 3, Y + 3, W - 6, Hh - 6, 12); x.fillStyle = '#f7f3ea'; x.fill(); x.lineWidth = 3; x.strokeStyle = '#8a7f6e'; x.stroke();
      x.fillStyle = su === 1 || su === 2 ? '#c4161c' : '#16120e'; x.textAlign = 'center'; x.textBaseline = 'middle';
      x.font = '700 ' + (RK[r].length > 1 ? 60 : 72) + 'px Georgia, "Times New Roman", serif'; x.fillText(RK[r], X + W / 2, Y + 54);
      x.font = '700 78px "DejaVu Sans", "Segoe UI Symbol", sans-serif'; x.fillText(SU[su], X + W / 2, Y + 128);
    }
    { const X = 13 * W, Y = 0; rr(X + 3, Y + 3, W - 6, Hh - 6, 12); x.fillStyle = '#f7f3ea'; x.fill(); rr(X + 11, Y + 11, W - 22, Hh - 22, 8); x.fillStyle = '#7d1e22'; x.fill();
      x.strokeStyle = 'rgba(240,210,160,.55)'; x.lineWidth = 2; for (let k = -Hh; k < W; k += 14){ x.beginPath(); x.moveTo(X + 11 + k, Y + 11); x.lineTo(X + 11 + k + Hh, Y + Hh - 11); x.stroke(); } }
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c);
    return t;
  }
  // this frame's cards from the table (PKR.view): two triangles each, in the texture shader (P.pt) with the sign's light
  function drawCards(){
    CD.n = 0; const V = typeof PKR !== 'undefined' && PKR.view ? PKR.view() : null; if (!V || !seatEye) return;
    const sp = (P.A.spots || []).find(q => q[0] === 'cards'); if (!sp) return;
    if (V.me != null && V.me !== PKC.me) sit(true, V.me);
    const cx = sp[1][0], cy = -sp[1][2], a0 = PKC.ch[PKC.me], d = [-Math.cos(a0), -Math.sin(a0)], r = [d[1], -d[0]];
    const list = [];
    V.board.forEach((c, k) => list.push([c, cx + r[0] * ((k - 2) * PKC.gap + PKC.bx) + d[0] * PKC.by, cy + r[1] * ((k - 2) * PKC.gap + PKC.bx) + d[1] * PKC.by]));
    for (const id in V.hands){ const a = PKC.ch[+id]; if (a == null) continue; const hx = cx + Math.cos(a) * PKC.hand, hy = cy + Math.sin(a) * PKC.hand;
      V.hands[id].forEach((c, k) => list.push([c, hx + r[0] * (k - 0.5) * PKC.pair, hy + r[1] * (k - 0.5) * PKC.pair])); }
    if (!list.length) return;
    if (!CD.tex) CD.tex = cardAtlas();
    const pos = new Float32Array(list.length * 18), uv = new Float32Array(list.length * 12), w2 = PKC.w / 2, h2 = PKC.h / 2;
    list.forEach(([c, x, y], i) => {
      const col = c < 0 ? 13 : c >> 2, row = c < 0 ? 0 : c & 3, u0 = col / 14, u1 = (col + 1) / 14, v0 = row / 4, v1 = (row + 1) / 4, z = PKC.z + i * 0.0004;
      // corners: near left, near right, far right, far left (far is the card's top, away from her)
      const Q = [[-w2, -h2, u0, v1], [w2, -h2, u1, v1], [w2, h2, u1, v0], [-w2, h2, u0, v0]].map(([a, b, u, v]) => [x + r[0] * a + d[0] * b, z, -(y + r[1] * a + d[1] * b), u, v]);
      [0, 1, 2, 0, 2, 3].forEach((q, j) => { pos.set(Q[q].slice(0, 3), i * 18 + j * 3); uv.set(Q[q].slice(3), i * 12 + j * 2); });
    });
    if (!CD.buf){ CD.buf = gl.createBuffer(); CD.uv = gl.createBuffer(); }
    const q = P.pt; gl.useProgram(q.p); gl.uniformMatrix4fv(q.u.uVP, false, VP); gl.uniform1f(q.u.uK, DIM * (0.82 + 0.06 * flick));
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, CD.tex); gl.uniform1i(q.u.uTex, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, CD.buf); gl.bufferData(gl.ARRAY_BUFFER, pos, gl.DYNAMIC_DRAW); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, CD.uv); gl.bufferData(gl.ARRAY_BUFFER, uv, gl.DYNAMIC_DRAW); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, list.length * 6); CD.n = list.length;
  }
  // at most eight, fewer on a device the 3D view has stepped down (its level, QUAL in view3d/00-head.js: 3 at low, 5 at mid); and two
  // fewer each time the pub's own frames have been slower than 28 a second for 3 s with players in it (down to two), so a phone that
  // cannot carry them draws fewer, not every phone (CLAUDE.md: rask start og jevn bildetakt foran tung grafikk)
  const PL_MAX = 8;
  function playersCap(){
    if (!PL.cap){ let q = null; try { q = typeof G3 !== 'undefined' && G3.quality ? G3.quality() : null; } catch (e){ q = null; } PL.cap = low() ? 3 : q && q.lvl === 1 ? 5 : PL_MAX; }
    // (Puben 2 P1: the first step down on a slow device is everyone in the room sitting still, then fewer players; «#pubfolk=» holds either)
    // (counted over half a second or more, not 20 frames: a device under 20 frames a second never stepped down before, 03.12.2026)
    if (PFT.n && PFT.sum >= 0.5) FK.fps = PFT.n / PFT.sum;
    if (FK.figs.size && PFT.n && PFT.sum >= 0.5){ PL.slow = PFT.sum / PFT.n > 1 / FOLK.SLOW[0] ? PL.slow + 1 : 0;
      if (PL.slow >= FOLK.SLOW[1]){ PL.slow = 0; if (FK.mode === 'live' && !fkPin()) FK.down = 1; else if (PL.ids.length && PL.cap > 2) PL.cap = Math.max(2, PL.cap - 2); } }
    PFT.sum = 0; PFT.n = 0;
    return PL.cap;
  }
  const PFT = {sum:0, n:0};   // the pub's frame times since the last tick
  function playersSync(){
    const pt = portById(S.boat.port), ids = typeof rtPubIds === 'function' ? rtPubIds(pt).slice(0, playersCap()) : [];
    // (the players at the database's table in their chairs at the cards, PKR.chairs)
    const chs = typeof PKR !== 'undefined' && PKR.chairs ? PKR.chairs() : null, atT = new Map();
    if (chs) chs.forEach((c, k) => { if (c && c.from && !c.me && ids.includes(c.from)) atT.set(c.from, CH_SEAT[k]); });
    const mine = seatEye ? CH_SEAT[PKC.me] : -1;
    for (const id of [...PL.seat.keys()]) if (!ids.includes(id) || PL.seat.get(id) === mine || (PL.seat.get(id) >= PL_FREE && atT.get(id) !== PL.seat.get(id))) PL.seat.delete(id);
    for (const [id, k] of atT){ for (const [o, q] of [...PL.seat]) if (q === k && o !== id) PL.seat.delete(o); PL.seat.set(id, k); }
    for (const id of ids) if (!PL.seat.has(id)){ const used = new Set(PL.seat.values()); if (seatEye) used.add(mine); const k = SEATS.findIndex((_, i) => i < PL_FREE && !used.has(i)); if (k >= 0) PL.seat.set(id, k); }
    PL.ids = ids.filter(id => PL.seat.has(id));
    PL.who.clear(); for (const id of PL.ids) PL.who.set(id, playerOf(id));   // (once a second, not every frame)
  }
  // her name, boat and look from the database's list (PEERS, ui/10h-world.js worldTick); a look not known becomes one from her id
  function playerOf(id){
    const q = typeof PEERS !== 'undefined' ? PEERS.find(e => e.id === id) : null;
    let look = q && q.lk && typeof lookFromKey === 'function' ? lookFromKey(q.lk) : null;
    if (!look && typeof lookFromSeed === 'function'){ const r = lookRng(lookHash('pub|' + id)); look = lookFromSeed('pub|' + id, r() < 0.3 ? 'f' : 'm', 25 + Math.floor(r() * 35), 'quay'); }
    return {user:q && q.user ? peerName(q.user).slice(0, 20) : '', boat:q && q.boat ? peerName(q.boat) : '', look, lk:q && q.lk || ''};
  }
  // ---------- the people in the room (Puben 2 P1, steg 193; Jonas 02.12.2026: «Folkene der inne må ha samme nye modellene som i #folk2») ----------
  // The bartender, the two regulars, the three at the crew's table and the two at cards are where pub.py put them (its anchors 'folk';
  // since 03.12.2026 the room is baked without them, with the soft dark patch each casts), and the other players on the free seats (P2).
  // Each is the people's figure (vessel3d.js figMesh) with its own look, skinned in this canvas as the wardrobe does it (figpose.js figGL), and posed
  // every frame from where its hips, feet and hands are (figpose.js figFromJoints: two-link IK, rule 1 and 3 of «Arkitekturen for
  // bevegelsen», docs/planer/folk-2.md). The hands stay where they rest on the bar or the table and the feet where they stand (rule 5);
  // over them the chest breathes, the bartender shifts his weight, and the head turns on a spring solved in closed form (rule 9), now
  // and then to the player. A device that cannot carry that (no program with the bones, the 3D view's lowest level, or slow frames here) gets the
  // same people sitting still: posed once on the processor (figpose.js figSkin) and drawn as the room is; «#pubfolk=live» or «=still» holds either.
  // The setup (rule 6: every number here, none inside the reckoning), in metres and degrees in the figure's frame (x right, y up, z back):
  const FOLK = {
    S:0.95,                                     // the figures' size: the people's on board (vessel3d.js WK_S, read when the pub's canvas starts: that script comes after this one), as P2's players were
    HIP:0.1,                                    // the hip joints over the seat (pub.py person)
    STAND:{hip:0.004, knee:[0.5, 0.4], foot:0.01},   // standing: the hips this much under their rest height, the knee's side (up from the floor, forward), the feet this much wider than the hips
    MID:{seat:0.5, stand:1.2},                  // the chest over the seat or the floor: where the lamps that light a figure most are reckoned from
    HEAD:{seat:0.95, stand:1.85, over:0.3},     // the head over the seat or the floor before the first pose, and a player's name this far over the head's joint
    BUILD:2,                                    // figures built a frame at most (their buffers and the hands measured on the mesh), so the pub opens without a stall
    BREATH:[0.24, 1.4],                         // the chest's rise: Hz, degrees forward and back
    SWAY:[0.09, 0.012, 1.7],                    // the one standing shifts his weight: Hz, the hips to the side (m), its phase against the breath's
    LEAN:{seat:9, stand:3, hips:6},             // the chest forward over the table or the bar, the pelvis rolled back on the seat (deg)
    LEG:{knee:[0.13, 0.3, 0.44], foot:[0.14, 0.40, 0.5]},   // seated: the knee's side (out, up from the hips, forward), the ankle (out, forward on a rail, forward on the floor)
    ELBOW:[0.4, 0.1, 0.25],                     // the elbow's side: out, under the middle of shoulder and hand, back
    HAND:{inward:0.35, down:0.05, surf:0.025, gap:0.003},   // a hand resting on the bar or a table lies flat on it, palm down (rule 7: the surface owns the grip): its fingers forward, this much in towards the middle and down; the surface this far under the place pub.py gives the hand, and the hand's lowest point this far over it
    LOOK:{hz:0.9, zeta:0.8, max:65, every:[3.5, 9], me:0.45, wander:40, down:[12, 6]},   // the head's spring (Hz, damping), how far it turns (deg), a new glance every 3.5-9 s, the share at the player, how far it looks round otherwise, down at the table or the bar (seated, standing)
    STOOL:{foot:0.22, hands:[[-0.16, 1.11, -0.45], [0.16, 1.11, -0.42]]},   // a player on a stool: the feet on the rail, the hands on the bar
    TABLE:{foot:0, hands:[[-0.15, 0.77, -0.38], [0.16, 0.77, -0.37]]},      // on a chair or a bench: the hands on the table
    LIGHT:{k:0.03, amb:0.3, top:1.6, warm:[1.0, 0.74, 0.46], fire:[1.0, 0.5, 0.18], amc:[1.0, 0.85, 0.68]},   // the bake's lamps to light: brightness a watt at 1 m, what the room gives from all round, the colours
    SLOW:[28, 3],                               // slower than 28 frames a second for 3 s in a row: a step down
    // the people's looks from the wardrobe's parts (core/09i-look.js lookFromSeed): sex, age, and the bartender's sweater
    LOOKS:{bartender:['m', 46, 'sweater', 0], regular1:['m', 63], regular2:['m', 56], crew0:['m', 24], crew1:['f', 31], crew2:['m', 38], cards0:['m', 69], cards1:['m', 58], cards2:['m', 47]}
  };
  const FK = {mode:'', prog:null, pal:0, maxV:0, figs:new Map(), grip:{}, down:0, ms:0, fps:0, tris:0, draws:0};
  const fkPin = () => { const m = /pubfolk=(live|still)/.exec(location.hash || ''); return m ? m[1] : null; };
  // how the room's people are drawn: moving where the device can, still on one stepped down (the 3D view's lowest level, or slow frames here)
  function fkWant(){
    const pin = fkPin(); if (pin) return pin === 'live' && FK.prog ? 'live' : 'still';
    if (FK.down || !FK.prog) return 'still';
    return low() ? 'still' : 'live';
  }
  // the figure's vertex shader: bent by its bones, turned to its heading and moved to its place (uO: x, y, z, size; uH: cos, sin);
  // the light is FP's, from the two lamps of the bake nearest it and the fire (uL: x, y, z, brightness)
  const f3 = a => a.map(v => v.toFixed(3)).join(',');
  const VS2 = nb => figGL(nb) + 'attribute vec3 aP;attribute vec3 aN;attribute vec4 aC;uniform mat4 uVP;uniform vec4 uO;uniform vec2 uH;varying vec3 vC,vN,vW,vO;' +
    'vec3 turn(vec3 v){return vec3(v.x*uH.x+v.z*uH.y,v.y,-v.x*uH.y+v.z*uH.x);}' +
    'void main(){vW=turn(figP(aP)*uO.w)+uO.xyz;vN=turn(figN(aN));vO=aP;vC=aC.rgb;gl_Position=uVP*vec4(vW,1.0);}';
  // the light a pixel at a time (29.12.2026; before, at the corners): the two lamps with a soft edge into the shade, the fire, the room's own
  // light from all round with the bar's warm bounce from below and less of it down by the floor, a faint light from behind along the edges, and a
  // grain in the cloth that follows the figure (vO: the place on it before it is bent)
  const FP = () => 'precision highp float;varying vec3 vC,vN,vW,vO;uniform vec4 uL[3];uniform vec3 uE;uniform float uK,uA;' +
    'float hs(vec3 p){p=fract(p*0.3183099+0.1);p*=17.0;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}' +
    'float ns(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);vec2 e=vec2(0.0,1.0);return mix(mix(mix(hs(i),hs(i+e.yxx),f.x),mix(hs(i+e.xyx),hs(i+e.yyx),f.x),f.y),mix(mix(hs(i+e.xxy),hs(i+e.yxy),f.x),mix(hs(i+e.xyy),hs(i+e.yyy),f.x),f.y),f.z);}' +
    'float lamp(vec4 L,vec3 w,vec3 n){vec3 d=L.xyz-w;float r2=dot(d,d);return max((dot(n,d)*inversesqrt(r2)+0.22)/1.22,0.0)*L.w/(1.0+r2);}' +
    'void main(){vec3 w=vW,v=normalize(uE-w),n=normalize(vN);float a=ns(vO*260.0),b=ns(vO*70.0+3.0),k=ns(vO*21.0+9.0);n=normalize(n+vec3(a-0.5,b-0.5,k-0.5)*vec3(0.34,0.20,0.07));' +
    'float nv=max(dot(n,v),0.0),lo=smoothstep(0.15,1.25,w.y);vec3 l=' + FOLK.LIGHT.amb.toFixed(3) + '*vec3(' + f3(FOLK.LIGHT.amc) + ')*(0.80+0.30*n.y)*(0.55+0.45*lo)+vec3(0.150,0.070,0.030)*max(-n.y,0.0)*lo+vec3(0.16,0.10,0.055)*pow(1.0-nv,3.0)+(lamp(uL[0],w,n)+lamp(uL[1],w,n))*vec3(' + f3(FOLK.LIGHT.warm) + ')+lamp(uL[2],w,n)*vec3(' + f3(FOLK.LIGHT.fire) + ');' +
    // (a soft shoulder, as the bake's tone: 1 stays 1, right under a lamp no more than the shoulder's top)
    'vec3 h=normalize(normalize(uL[0].xyz-w)+v);float sp=pow(max(dot(n,h),0.0),22.0)*0.10*lamp(uL[0],w,n);' +
    'vec3 c=vC*(0.89+0.22*(0.62*a+0.30*b+0.08*k))*l*' + FOLK.LIGHT.top.toFixed(3) + '/(' + (FOLK.LIGHT.top - 1).toFixed(3) + '+l)+sp*vec3(1.0,0.76,0.5);vec2 q=mod(gl_FragCoord.xy,64.0);' +
    'gl_FragColor=vec4(c*uK+(fract(52.9829189*fract(dot(q,vec2(0.06711056,0.00583715))))-0.5)/255.0,uA);}';
  function fkInit(){
    FK.figs.clear(); FK.mode = ''; FK.prog = null; FK.grip = {}; if (typeof WK_S === 'number') FOLK.S = WK_S;
    if (typeof figGL !== 'function' || typeof figPalette !== 'function') return;
    try {
      FK.maxV = gl.getParameter(gl.MAX_VERTEX_UNIFORM_VECTORS) || 128; const m = /folk2pal=(\d+)/.exec(location.hash || '');
      FK.pal = m ? Math.max(12, Math.min(FIG_BONES, +m[1])) : figPalette(FK.maxV, 16);   // (uVP, uO, uH, uL and uK take 10 vectors; 16 kept, as the wardrobe: 37 bones on WebGL 1)
      FK.prog = prog(VS2(FK.pal), FP(), ['aP', 'aC', 'aN', 'aJ', 'aW']);
    } catch (e){ FK.prog = null; console.error('pub folk', e); }   // (without it they sit still)
  }
  // a damped spring towards x1 over dt, solved in closed form (rule 9: stable at one frame a second and true to time): s = {x, v}
  function spring(s, x1, dt, hz, z){
    const w = 2 * Math.PI * hz, wd = w * Math.sqrt(1 - z * z), x0 = s.x - x1, e = Math.exp(-z * w * dt), c = Math.cos(wd * dt), sn = Math.sin(wd * dt), v0 = s.v;
    s.x = x1 + e * (x0 * c + (v0 + z * w * x0) / wd * sn); s.v = e * (v0 * c - (z * w * v0 + w * w * x0) / wd * sn); return s.x;
  }
  // one of the bygd's people: its look from the wardrobe's parts, the hat as the bake had it
  function fkLook(f){
    const d = FOLK.LOOKS[f.id] || ['m', 40], L = lookFromSeed('pub|' + f.id, d[0], d[1], 'sea');
    L.ht = f.hat || 'none'; if (d[2]) L.tp = d[2]; if (d[3] != null) L.tk = d[3];
    return lookClean(L);
  }
  // who is in the room: the bygd's people and the players on their seats (once a second, from tick)
  // the anchor of the bygd man whose own chair at the cards c is (his place and his hands), or null
  const chairAt = (folk, c) => folk.find(f => NPC_CH[f.id] === c) || null;
  function fkSync(){
    if (!P) return; const want = new Map();
    // (the three at the cards sit where the table says when she plays (PKR.chairs): gone when a player has the chair, in another chair
    // when the database put them there; Ottar from a room baked before he came is placed from his chair)
    const chs = typeof PKR !== 'undefined' && PKR.chairs ? PKR.chairs() : null, folk = (P.A.folk || []).slice();
    if (!folk.some(f => f.id === 'cards2')){ const q = SEATS[CH_SEAT[3]]; folk.push({id:'cards2', p:[q[0], 0, -q[1]], h:q[3], seat:q[2], foot:FOLK.TABLE.foot, hands:FOLK.TABLE.hands, hat:'skippercap'}); }
    for (const f of folk){
      if (NPC_CH[f.id] != null && chs){
        const c = chs.findIndex(x => x && x.npc === f.id); if (c < 0) continue;
        // (in another's chair he sits as that one was placed, with the hands kept clear of the beers there: Gemini 05.12.2026 saw a hand through a beer)
        if (c !== NPC_CH[f.id]){ const a = chairAt(folk, c), q = SEATS[CH_SEAT[c]]; want.set('n:' + f.id, a ? {kind:'npc', id:f.id, p:a.p, h:a.h, seat:a.seat, foot:a.foot || 0, hands:a.hands, look:null, lk:'npc' + c, src:f}
          : {kind:'npc', id:f.id, p:[q[0], 0, -q[1]], h:q[3], seat:q[2], foot:FOLK.TABLE.foot, hands:FOLK.TABLE.hands, look:null, lk:'npc' + c, src:f}); continue; }
      }
      want.set('n:' + f.id, {kind:'npc', id:f.id, p:f.p, h:f.h, seat:f.seat, foot:f.foot || 0, hands:f.hands, look:null, lk:'npc', src:f});
    }
    for (const id of PL.ids){
      const k = PL.seat.get(id), who = PL.who.get(id), s = SEATS[k]; if (!who || !s) continue; const st = s[2] > 0.7 ? FOLK.STOOL : FOLK.TABLE;
      const a = k >= PL_FREE ? chairAt(folk, CH_SEAT.indexOf(k)) : null;   // (at the cards in a bygd man's chair: placed as he is)
      want.set('p:' + id, a ? {kind:'pl', id, p:a.p, h:a.h, seat:a.seat, foot:a.foot || 0, hands:a.hands, look:who.look, lk:k + '|' + (who.lk || 'seed')}
        : {kind:'pl', id, p:[s[0], 0, -s[1]], h:s[3], seat:s[2], foot:st.foot, hands:st.hands, look:who.look, lk:k + '|' + (who.lk || 'seed')});
    }
    for (const [k, f] of FK.figs){ const w = want.get(k); if (!w || w.lk !== f.lk){ fkFree(f); FK.figs.delete(k); } }
    for (const [k, w] of want) if (!FK.figs.has(k)) FK.figs.set(k, fkNew(w));
    const m = fkWant(); if (m !== FK.mode){ for (const f of FK.figs.values()) fkFree(f); FK.mode = m; }
  }
  function fkNew(w){
    if (w.kind === 'npc') w.look = fkLook(w.src);
    const c = Math.cos(w.h), s = Math.sin(w.h), r = lookRng(lookHash('pubfolk|' + w.id)), sit = w.seat != null, mid = [w.p[0], sit ? w.seat + FOLK.MID.seat : FOLK.MID.stand, w.p[2]];
    // the two lamps of the bake that light it most (from its chest), and the fire (the last), as [x, y, z, brightness]
    const Ls = (P.A.lamps || []).slice(0, -1).map(q => ({q, k:q[3] / (1 + (q[0] - mid[0]) ** 2 + (q[1] - mid[1]) ** 2 + (q[2] - mid[2]) ** 2)})).sort((a, b) => b.k - a.k).slice(0, 2).map(o => o.q);
    const fire = (P.A.lamps || []).slice(-1)[0];
    const uL = new Float32Array(12); [Ls[0], Ls[1], fire].forEach((q, i) => { if (q){ uL.set([q[0], q[1], q[2], q[3] * FOLK.LIGHT.k], i * 4); } });
    return Object.assign(w, {c, s, sit, ph:r() * 2 * Math.PI, rng:r, uL, fireW:fire ? fire[3] * FOLK.LIGHT.k : 0, yaw:{x:0, v:0}, pitch:{x:0, v:0}, tgt:[0, 0], next:0, gpu:null, head:[w.p[0], (sit ? w.seat + FOLK.HEAD.seat : FOLK.HEAD.stand), w.p[2]]});
  }
  function fkFree(f){ if (f.gpu && gl){ for (const b of f.gpu.bufs) gl.deleteBuffer(b); } f.gpu = null; }
  const fkUp = a => { const o = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, o); gl.bufferData(gl.ARRAY_BUFFER, a, gl.STATIC_DRAW); return o; };
  // the figure's buffers for the room's mode: moving, its draw calls (figDraws) with its skeleton; still, bent once in its place
  function fkBuild(f){
    if (!glbHas('worker')) return null;
    // (bare hands indoors: no work gloves at the bar)
    const M = figMesh(f.look, {bare:true}); if (!M || !M.cnt) return null; const sk = figSkelOf(M.sex); if (!sk) return null;
    // (the fingers in the file's grip 'flat': a hand lying on the bar or the table; 'relax' curled them 5 cm down into it)
    if (!FK.grip[M.sex]) FK.grip[M.sex] = figGrip(glbLoad('worker').ex, M.sex, 'flat', {});
    const g = fkRest(f, M, sk), G = {live:FK.mode === 'live', sk, LN:g.LN, grip:g.grip, flat:g.flat, below:g.below, tris:M.cnt / 3};
    if (G.live){
      const draws = figDraws(M, FK.pal).map(D => ({pb:fkUp(D.p), nb:fkUp(D.n), cb:fkUp(D.c), jb:fkUp(D.j), wb:fkUp(D.w), cnt:D.cnt, bones:D.bones}));
      return Object.assign(G, {draws, bufs:[].concat(...draws.map(d => [d.pb, d.nb, d.cb, d.jb, d.wb]))});
    }
    f.gpu = G; const Q = figSkin(M.p, M.n, M.j, M.w, fkPose(f, 0, 0)), n = M.cnt, p = Q.p, nn = Q.n, c = f.c, s = f.s, S = FOLK.S;
    // (the figure faces -z; turned by h about the up axis, so pub.py's heading h faces the same way: x' = x c + z s, z' = -x s + z c)
    for (let i = 0; i < n; i++){
      const x = p[i * 3] * S, z = p[i * 3 + 2] * S, a = nn[i * 3], d = nn[i * 3 + 2];
      p[i * 3] = f.p[0] + x * c + z * s; p[i * 3 + 1] = f.p[1] + p[i * 3 + 1] * S; p[i * 3 + 2] = f.p[2] - x * s + z * c;
      nn[i * 3] = a * c + d * s; nn[i * 3 + 2] = -a * s + d * c;
    }
    return Object.assign(G, {n, bufs:[fkUp(p), fkUp(M.c), fkUp(nn)]});
  }
  // the hands' turn lying flat on a surface, for each side: from the hand's rest frame in the skeleton (the fingers from the wrist to
  // the middle knuckle, across from the little finger's knuckle to the index's) to the palm down with the fingers forward and a little in.
  // Without it the hand went on along the forearm, which slopes down from the elbow, and its fingers went 5-11 cm into the bar and the
  // tables (ask_gemini saw the bartender's, 03.12.2026; tests/pubfolk2.py)
  function fkFlat(sk){
    const r = n => sk.rest[sk.ix[n]], o = {};
    for (const [sd, sg] of [['R', 1], ['L', -1]]){
      const f0 = figNrm(figSub(r('middle1_' + sd), r('hand_' + sd))), x0 = figSub(r('index1_' + sd), r('little1_' + sd)), a0 = figNrm(figSub(x0, figScl(f0, figDot(x0, f0))));
      const f1 = figNrm([-sg * FOLK.HAND.inward, -FOLK.HAND.down, -1]), x1 = [-sg, 0, 0], a1 = figNrm(figSub(x1, figScl(f1, figDot(x1, f1))));
      o[sd] = figMul3(figCols(f1, a1, figCrs(f1, a1)), figT3(figCols(f0, a0, figCrs(f0, a0))));
    }
    return o;
  }
  // How the hands lie on the surface, worked out once on the figure's own mesh (rule 10: measured on the mesh that is drawn): the hand
  // flat (fkFlat) with its fingers in the file's grip 'flat', the thumb laid into the palm's plane (it hung 8 cm under the wrist and went
  // into the bar), and how far the hand's lowest corner is under the wrist then, so the wrist is put that far over the surface.
  function fkRest(f, M, sk){
    const ix = sk.ix, ex = glbLoad('worker').ex, g = {sk, LN:figLens(sk), grip:Object.assign({}, FK.grip[M.sex]), flat:fkFlat(sk), below:{R:0, L:0}}, B = ex.bones;
    const hv = {R:[], L:[]};
    for (let i = 0; i < M.cnt; i++){ let bw = -1, bb = 0; for (let k = 0; k < 4; k++) if (M.w[i * 4 + k] > bw){ bw = M.w[i * 4 + k]; bb = M.j[i * 4 + k]; }
      const nm = B[bb]; if (/^(hand|thumb|index|middle|ring|little)_/.test(nm)) hv[nm.slice(-1)].push(i); }
    const pose = () => { const o = figFromJoints(sk, fkJoints(f, 0, 0, g)); Object.assign(o.local, g.grip); return figPose(sk, o.local, o.root); }, Jp = (Q, n) => [Q.J[ix[n] * 3], Q.J[ix[n] * 3 + 1], Q.J[ix[n] * 3 + 2]];
    let Q = pose();
    for (const sd of ['R', 'L']){
      const Gh = Q.R[ix['hand_' + sd]], v = figSub(Jp(Q, 'thumb3_' + sd), Jp(Q, 'thumb1_' + sd)), T = figTo(v, [v[0], 0, v[2]]);
      g.grip['thumb1_' + sd] = figMul3(figMul3(figT3(Gh), figMul3(T, Gh)), g.grip['thumb1_' + sd] || FIG_I3);
    }
    Q = pose(); const P = figSkin(M.p, null, M.j, M.w, Q.M);
    for (const sd of ['R', 'L']){ let lo = 1e9; for (const i of hv[sd]) lo = Math.min(lo, P.p[i * 3 + 1]); if (lo < 1e8) g.below[sd] = (Q.J[ix['hand_' + sd] * 3 + 1] - lo) * FOLK.S; }
    return g;
  }
  // the joints of a figure this frame (figFromJoints's J, in the figure's units: metres / FOLK.S), with its head on the spring
  function fkJoints(f, t, dt, g0){
    const g = g0 || f.gpu, LN = g.LN, S = FOLK.S, X = [-1, 0, 0], Y = [0, 1, 0], LK = FOLK.LOOK, sit = f.sit;
    const br = Math.sin(2 * Math.PI * FOLK.BREATH[0] * t + f.ph) * FOLK.BREATH[1], sway = sit ? 0 : Math.sin(2 * Math.PI * FOLK.SWAY[0] * t + f.ph * FOLK.SWAY[2]) * FOLK.SWAY[1];
    const hipY = sit ? (f.seat + FOLK.HIP) / S : LN.hip - FOLK.STAND.hip;
    // a new glance now and then: round the room and a little down, or at the player when she is within its turn
    if (t >= f.next){
      f.next = t + LK.every[0] + f.rng() * (LK.every[1] - LK.every[0]);
      let yaw = (f.rng() - 0.5) * LK.wander, pitch = sit ? LK.down[0] : LK.down[1];
      const E = EYE(); if (E && f.rng() < LK.me){ const dx = E[0] - f.head[0], dy = E[1] - f.head[1], dz = E[2] - f.head[2], lx = dx * f.c - dz * f.s, lz = dx * f.s + dz * f.c, a = Math.atan2(-lx, -lz) * 180 / Math.PI;
        if (Math.abs(a) <= LK.max){ yaw = a; pitch = -Math.atan2(dy, Math.hypot(dx, dz)) * 180 / Math.PI; } }
      f.tgt = [yaw, pitch];
    }
    spring(f.yaw, f.tgt[0], dt, LK.hz, LK.zeta); spring(f.pitch, f.tgt[1], dt, LK.hz, LK.zeta);
    const J = {pelvis:[sway / S, hipY, 0], hipsR:sit ? figRot(X, FOLK.LEAN.hips) : FIG_I3, chestR:figRot(X, (sit ? FOLK.LEAN.seat : FOLK.LEAN.stand) + br),
      headR:figMul3(figRot(Y, f.yaw.x), figRot(X, f.pitch.x)), arms:{}, legs:{}};
    for (const [sd, sg, i] of [['R', 1, 1], ['L', -1, 0]]){
      const h = f.hands[i], hy = h[1] - FOLK.HAND.surf + g.below[sd] + FOLK.HAND.gap, wr = [h[0] / S, hy / S, h[2] / S], E = FOLK.ELBOW, Lg = FOLK.LEG;
      J.arms[sd] = {wr, el:[sg * E[0], (hipY + LN.sh[0] + wr[1]) / 2 - E[1], E[2]], hand:g.flat[sd]};
      J.legs[sd] = sit ? {knee:[sg * Lg.knee[0] / S, hipY + Lg.knee[1] / S, -Lg.knee[2] / S], foot:[sg * Lg.foot[0] / S, f.foot / S + LN.ankle, -(f.foot ? Lg.foot[1] : Lg.foot[2]) / S]}
        : {knee:[sg * LN.hipX, FOLK.STAND.knee[0], -FOLK.STAND.knee[1]], foot:[sg * (LN.hipX + FOLK.STAND.foot), LN.ankle, 0]};
    }
    return J;
  }
  // a figure's pose this frame: the bones' matrices, and where its head is in the room (for the name over a player)
  function fkPose(f, t, dt){
    const g = f.gpu, o = figFromJoints(g.sk, fkJoints(f, t, dt)); Object.assign(o.local, g.grip);
    const Q = figPose(g.sk, o.local, o.root), hi = g.sk.ix.head * 3, S = FOLK.S, hx = Q.J[hi] * S, hy = Q.J[hi + 1] * S, hz = Q.J[hi + 2] * S;
    f.head = [f.p[0] + hx * f.c + hz * f.s, hy + FOLK.HEAD.over, f.p[2] - hx * f.s + hz * f.c]; f.J = Q.J;
    return Q.M;
  }
  function fkDraw(t, dt, E){
    if (!FK.figs.size || !FK.mode) return;
    const t0 = performance.now(); let tris = 0, draws = 0, built = 0;
    if (FK.mode === 'live'){
      const p = FK.prog, u = p.u; gl.useProgram(p.p); gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniform1f(u.uK, DIM); gl.uniform1f(u.uA, 1); gl.uniform3f(u.uE, E[0], E[1], E[2]);
      gl.enableVertexAttribArray(3); gl.enableVertexAttribArray(4);
      for (const f of FK.figs.values()){
        if (!f.gpu && built < FOLK.BUILD){ f.gpu = fkBuild(f); built++; } if (!f.gpu || !f.gpu.live) continue;
        const M = fkPose(f, t, dt); f.uL[11] = f.fireW * flick;
        gl.uniform4f(u.uO, f.p[0], f.p[1], f.p[2], FOLK.S); gl.uniform2f(u.uH, f.c, f.s); gl.uniform4fv(u['uL[0]'], f.uL);
        for (const d of f.gpu.draws){
          gl.uniform4fv(u['uB[0]'], figPal(M, d.bones));
          gl.bindBuffer(gl.ARRAY_BUFFER, d.pb); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, d.cb); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 0, 0);
          gl.bindBuffer(gl.ARRAY_BUFFER, d.nb); gl.vertexAttribPointer(2, 3, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, d.jb); gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, false, 0, 0);
          gl.bindBuffer(gl.ARRAY_BUFFER, d.wb); gl.vertexAttribPointer(4, 4, gl.UNSIGNED_BYTE, true, 0, 0);
          gl.drawArrays(gl.TRIANGLES, 0, d.cnt); draws++;
        }
        tris += f.gpu.tris;
      }
      gl.disableVertexAttribArray(3); gl.disableVertexAttribArray(4);
    } else if (P.pf){
      const p = P.pf; gl.useProgram(p.p); gl.uniformMatrix4fv(p.u.uVP, false, VP); gl.uniform1f(p.u.uK, DIM); gl.uniform1f(p.u.uA, 1); gl.uniform3f(p.u.uE, E[0], E[1], E[2]);
      for (const f of FK.figs.values()){
        if (!f.gpu && built < FOLK.BUILD){ f.gpu = fkBuild(f); built++; } if (!f.gpu || f.gpu.live) continue;
        f.uL[11] = f.fireW * flick; gl.uniform4fv(p.u['uL[0]'], f.uL); gl.bindBuffer(gl.ARRAY_BUFFER, f.gpu.bufs[0]); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
        gl.bindBuffer(gl.ARRAY_BUFFER, f.gpu.bufs[1]); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 0, 0);
        gl.bindBuffer(gl.ARRAY_BUFFER, f.gpu.bufs[2]); gl.vertexAttribPointer(2, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.TRIANGLES, 0, f.gpu.n); draws++; tris += f.gpu.tris;
      }
    }
    gl.useProgram(P.pr.p);   // (the room's program again for the glass and the board)
    FK.ms = FK.ms * 0.9 + (performance.now() - t0) * 0.1; FK.tris = tris; FK.draws = draws;
  }
  // with «#prof» in the address (steg 193): what the people cost, over the room: the figure, how many, draw calls, triangles, the JS of
  // their poses and draws (ms a frame), the frames a second, the bones a draw call against what the device has
  function fkProf(){
    if (!el || !/prof/.test(location.hash || '')) return; let d = el.querySelector('.pb-prof');
    if (!d){ d = document.createElement('div'); d.className = 'pb-prof'; el.appendChild(d); }
    d.textContent = 'folk ' + (FK.mode || '-') + ' · ' + FK.figs.size + ' fig · ' + FK.draws + ' kall · ' + Math.round(FK.tris) + ' tri · ' + FK.ms.toFixed(1) + ' ms JS · ' + FK.fps.toFixed(0) + ' b/s · ' + FK.pal + '/' + FK.maxV;
  }
  const txt0 = who => !!(who.user || who.boat);
  // the name over the figure and the boat under it; a tap opens «I kveld», where she can be greeted
  function playerLabels(lay){
    for (const [id, b] of PL.lab) if (!PL.ids.includes(id)){ b.remove(); PL.lab.delete(id); }
    for (const id of PL.ids){
      const M = FK.figs.get('p:' + id), who = PL.who.get(id); if (!M || !M.gpu || !who) continue;
      let b = PL.lab.get(id);
      if (!b){ b = document.createElement('button'); b.className = 'pb-pl'; b.dataset.s = 'who'; b.dataset.p = id; lay.appendChild(b); PL.lab.set(id, b); }
      const say = PUBSOC.chatBubble(id);   // (what she said the last 8 s, as a bubble over the name)
      const txt = (who.user ? '<b>' + esc(who.user) + '</b>' : '') + (who.boat ? '<small>«' + esc(who.boat) + '»</small>' : '') + (say && txt0(who) ? '<span class="pb-say">' + esc(say) + '</span>' : '');
      if (b.dataset.t !== txt){ b.innerHTML = txt; b.dataset.t = txt; }
      const s = project(M.head), vis = !!txt && s && s[0] > -60 && s[0] < cv.clientWidth + 60 && s[1] > 30 && s[1] < cv.clientHeight - 20;
      b.style.display = vis && !panelKey && !pkOn() ? '' : 'none'; if (vis) b.style.transform = 'translate(' + Math.round(s[0]) + 'px,' + Math.round(s[1]) + 'px) translate(-50%,-100%)';
    }
  }

  // ---------- what can be tapped ----------
  const SPOTS = {wheel:['Lykkehjulet', 'The wheel'], bartender:['Bartenderen', 'The bartender'], board:['Oppslagstavla', 'Notice board'], crew:['Ledige folk', 'Hands for hire'],
    lag:['Stambordet', 'Stambordet'], quiz:['Ukas quiz', 'This week\'s quiz'], brag:['Kveldens skrøne', 'Tonight\'s tall tale'], slate:['Live-quiz', 'Live quiz'], cards:['Kortspillerne', 'The card players'], fire:['Peisen', 'The fireplace'], door:['Gå ut', 'Leave']};
  function project(c){ const x = VP[0] * c[0] + VP[4] * c[1] + VP[8] * c[2] + VP[12], y = VP[1] * c[0] + VP[5] * c[1] + VP[9] * c[2] + VP[13], w = VP[3] * c[0] + VP[7] * c[1] + VP[11] * c[2] + VP[15];
    if (w <= 0.05) return null; return [(x / w * 0.5 + 0.5) * cv.clientWidth, (0.5 - y / w * 0.5) * cv.clientHeight]; }
  function labels(){
    const lay = el.querySelector('.pb-lab'); if (!lay) return;
    playerLabels(lay);
    const hide = !!panelKey || pkOn();
    const live = !!PUBSOC.liveNow();
    for (const [k, c, r] of P.A.spots || []){
      let b = lay.querySelector('[data-s="' + k + '"]');
      if (k === 'slate' && !live){ if (b) b.style.display = 'none'; continue; }
      if (!b){ b = document.createElement('button'); b.dataset.s = k; b.textContent = L(...SPOTS[k] || [k, k]); lay.appendChild(b); }
      const lift = k === 'wheel' ? r + 0.12 : k === 'bartender' ? 0.55 : k === 'door' ? 1.3 : k === 'board' ? 0.55 : k === 'quiz' ? 0.5 : k === 'brag' || k === 'slate' ? -0.42 : 0.2;
      const s = project([c[0], c[1] + lift, c[2]]), vis = s && s[0] > -40 && s[0] < cv.clientWidth + 40 && s[1] > 30 && s[1] < cv.clientHeight - 20;
      b.style.display = vis && !hide ? '' : 'none'; if (vis) b.style.transform = 'translate(' + Math.round(s[0]) + 'px,' + Math.round(s[1]) + 'px) translate(-50%,-100%)';
    }
  }
  function pick(px, py){
    const x = px / cv.clientWidth * 2 - 1, y = 1 - py / cv.clientHeight * 2, ty = Math.tan(FY / 2), tx = ty * ASP, {f, r, u} = basis();
    const d = [f[0] + r[0] * x * tx + u[0] * y * ty, f[1] + r[1] * x * tx + u[1] * y * ty, f[2] + r[2] * x * tx + u[2] * y * ty], dl = Math.hypot(...d), E = EYE();
    let best = null, bt = 1e9;
    const live = !!PUBSOC.liveNow();
    for (const [k, c, rad] of P.A.spots || []){
      if (k === 'slate' && !live) continue;
      const o = [c[0] - E[0], c[1] - E[1], c[2] - E[2]], t = (o[0] * d[0] + o[1] * d[1] + o[2] * d[2]) / dl, d2 = o[0] ** 2 + o[1] ** 2 + o[2] ** 2 - t * t;
      if (t > 0 && d2 < rad * rad && t < bt){ bt = t; best = k; }
    }
    return best;
  }

  // ---------- the panels ----------
  function panel(key, html){
    panelKey = key; const pn = el.querySelector('.pb-panel');
    if (!key){ pn.hidden = true; pn.innerHTML = ''; return; }
    pn.innerHTML = '<div class="pb-ph"><b>' + esc(L(...(SPOTS[key] || PANEL_T[key] || [key, key]))) + '</b><button data-q="x" aria-label="' + L('Lukk', 'Close') + '">✕</button></div><div class="pb-pb">' + html + '</div>';
    pn.hidden = false;
  }
  const PANEL_T = {who:['I kveld', 'Tonight'], chat:['Praten', 'Chat']};
  const H_ = () => S.t / 60;
  const ev = () => pubEvening(H_());
  function openSpot(k){
    if (k === 'door'){ close(); return; }
    const f = PANELS[k]; if (f){ f(); if (k !== 'who' && k !== 'wheel') turnTo(k, 0.2); }
  }
  const btn = (q, label, dis, cls) => '<button data-q="' + q + '"' + (dis ? ' disabled' : '') + (cls ? ' class="' + cls + '"' : '') + '>' + label + '</button>';
  const PANELS = {
    wheel(){
      const H = H_(), why = PUBW.why(H), last = S.pubLast && S.pubLast.e === ev() && S.pubE === ev() ? S.pubLast.m : '';
      panel('wheel', '<p>' + (WH.busy ? L('Hjulet snurrer …', 'The wheel is spinning …') : last ? esc(last) : ((t => t ? L(t[0], t[1]) + ' ' : '')(seasonTalk(H)) + L('Spander en runde og hør hva folk har å si. Kanskje går du hjem med haill.', 'Buy a round and hear what people say. Maybe you go home with some luck.'))) + '</p>' +
        '<div class="pb-bt">' + btn('spin', L('Spander en runde', 'Buy a round') + ' · ' + kr(PUBW.cost()), !!why || WH.busy, 'pri') + '</div>' +
        (why && !WH.busy ? '<p class="pb-why">' + esc(why) + '</p>' : '') + '<p class="pb-odds">' + esc(PUBW.odds()) + '</p>');
    },
    bartender(){ panel('bartender', barHtml()); },
    board(){ panel('board', boardHtml()); },
    crew(){ panel('crew', crewHtml()); },
    lag(){ if (typeof LAG2 !== 'undefined' && LAG2.bordDraw) LAG2.bordDraw(() => { if (panelKey === 'lag') panel('lag', PUBSOC.lagHtml()); }); panel('lag', PUBSOC.lagHtml()); },
    quiz(){ QZ.sig = PUBSOC.liveSig(); panel('quiz', PUBSOC.quizHtml()); },
    slate(){ PANELS.quiz(); },
    // «Kveldens skrøne» on the wall behind the bar (Puben 2 P5, steg 195; ui/09c-pubsoc.js BR)
    brag(){ panel('brag', PUBSOC.bragHtml()); PUBSOC.bragFetch(() => { if (panelKey === 'brag') PANELS.brag(); }); },
    // the card table (Puben 2 P3, steg 194): Texas hold'em with Alf and Kåre (ui/09d-poker.js); without it their words as before
    cards(){ if (typeof PKR !== 'undefined'){ panel(null); PKR.open(); return; } const st = lorePub(); panel('cards', '<p>' + esc(st ? st[S.lang === 'no' ? 0 : 1] : L('De er midt i en runde og vil ikke forstyrres.', 'They are in the middle of a hand and will not be disturbed.')) + '</p><p class="pb-why">' + L('Den ene ser opp: «Sett dæ ned en anna kveld, så ska du få være med.»', 'One of them looks up: «Sit down another evening, and you can join in.»') + '</p>'); },
    fire(){ const st = lorePub(); panel('fire', '<p>' + L('Du varmer hendene ved peisen. ', 'You warm your hands at the fire. ') + (st ? esc(st[S.lang === 'no' ? 0 : 1]) : '') + '</p>'); },
    who(){ panel('who', PUBSOC.whoHtml()); PUBSOC.greetFetch(() => { if (panelKey === 'who') PANELS.who(); }); },
    // the chat (ui/09c-pubsoc.js CH): the list redrawn alone as lines come, so what is being written stays in the field
    chat(){ panel('chat', PUBSOC.chatHtml()); chatRefresh(); PUBSOC.chatFetch(chatRefresh); PUBSOC.chatBlocksFetch(chatRefresh); }
  };
  // (HS4 11.11.2026: with the cloud the wheel is drawn on the server, PUBW.round; no round came of it: its words in the panel)
  async function spin(){
    if (WH.busy || WH.ask) return; WH.ask = true; let d; try { d = await PUBW.round(); } finally { WH.ask = false; }
    if (!d || d.err){ PANELS.wheel(); if (d && d.err && panelKey === 'wheel'){ const p = document.querySelector('.pb-why') || document.querySelector('.pb-odds'); if (p) p.insertAdjacentHTML('beforebegin', '<p class="pb-why">' + esc(d.err) + '</p>'); } return; }
    const A = (P && P.A.wheel && P.A.wheel.segs) || [], g = A.find(s => s[0] === d.seg.k && Math.abs(s[1] - d.seg.s0) < 0.5) || [d.seg.k, d.seg.s0, d.seg.s1];
    const at = g[1] + (g[2] - g[1]) * (0.2 + 0.6 * Math.random()), cur = WH.a % (2 * Math.PI), aim = (360 - at) * Math.PI / 180;
    WH.from = cur; WH.to = cur + 5 * 2 * Math.PI + (((aim - cur) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI); WH.t0 = performance.now() / 1000; WH.busy = true;
    WH.done = () => { if (panelKey === 'wheel') PANELS.wheel(); if (typeof renderHud === 'function') renderHud(); if (typeof renderActs === 'function') renderActs(); };
    // look at the wheel while it turns, a little low so it stands above the panel
    turnTo('wheel', 0.2);
    PANELS.wheel(); renderTop();
  }
  const QZ = {sig:''};
  function quizRefresh(){
    if (panelKey !== 'quiz') return;
    if (PUBSOC.liveSig() !== QZ.sig){ PANELS.quiz(); return; }
    const t = PUBSOC.liveLeft(); for (const e of el.querySelectorAll('.pb-lq-left')) if (e.textContent !== t) e.textContent = t;
  }
  // (the chat's list written only when it changed: every poll, 3 s with others here, wrote it again, issue #1085)
  function chatRefresh(){
    if (panelKey === 'chat'){ const l = el.querySelector('.pb-chat-list'); if (l){ const end = l.scrollHeight - l.scrollTop - l.clientHeight < 40, h = PUBSOC.chatList(); if (l._h !== h){ l.innerHTML = h; l._h = h; if (end) l.scrollTop = l.scrollHeight; } } PUBSOC.chatSeen(); }
    renderTop();
  }
  // the camera turns smoothly to a spot
  // (a turn still running when she sits down at the cards is stopped there: sit() takes turnId on, 05.12.2026)
  let turnId = 0;
  function turnTo(k, low){
    if (!P) return; const id = ++turnId; const s = (P.A.spots || []).find(q => q[0] === k); if (!s) return; const E = EYE(), dx = s[1][0] - E[0], dy = s[1][1] - E[1], dz = s[1][2] - E[2];
    const yaw = Math.atan2(-dx, -dz), pitch = Math.atan2(dy, Math.hypot(dx, dz)) - (low || 0); let dyaw = ((yaw - cam.yaw + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
    const y0 = cam.yaw, p0 = cam.pitch, t0 = performance.now();
    const step = () => { if (id !== turnId) return; const k2 = Math.min(1, (performance.now() - t0) / 700), e = k2 * k2 * (3 - 2 * k2); cam.yaw = y0 + dyaw * e; cam.pitch = p0 + (pitch - p0) * e; if (k2 < 1 && on) requestAnimationFrame(step); };
    step();
  }

  // ---------- the bartender: the evening's talk in the place's dialect, and a round for the crew ----------
  const TALK = [
    ['Dem betale godt for %s på %s i dag, %k kiloen, har æ hørt.', 'They pay well for %s at %s today, %k a kilo, I hear.'],
    ['Han som va her i går, sa at %s gikk for %k på %s. Ikke verst, det.', 'The fellow here yesterday said %s went for %k at %s. Not bad.']];
  function barTip(){
    const pt = portById(S.boat.port), H = H_(); if (!pt) return null;
    let best = null;
    for (const q of PORTS){ if (!q.mottak || dist(q.p, pt.p) > 45) continue;
      for (const sp of ['torsk', 'sei', 'hyse', 'kveite', 'lange', 'brosme']){ if (!SPECIES[sp]) continue; let v; try { v = price(q, sp, H); } catch (e){ continue; }
        const rel = v / (SPECIES[sp].ref || v); if (!best || rel > best.rel) best = {q, sp, v, rel}; } }
    if (!best) return null;
    const i = (ev() + S.boat.port.length) % TALK.length, dial = dialectAt(pt.p), nm = best.q.name, sp = SPECIES[best.sp];
    const no = TALK[i][0].replace('%s', sp.no.toLowerCase()).replace('%s', nm).replace('%k', kr(best.v)).replace('%s', nm), en = TALK[i][1].replace('%s', sp.en.toLowerCase()).replace('%s', nm).replace('%k', kr(best.v)).replace('%s', nm);
    return S.lang === 'no' ? dialectText(dial, no) : en;
  }
  const ROUND_PP = 120;
  const crewHere = () => (S.crew || []).filter(c => !c.off);
  function barHtml(){
    const pt = portById(S.boat.port), dial = pt ? dialectAt(pt.p) : null, H = H_(), st = seasonTalk(H), tip = barTip(), cr = crewHere(), cost = ROUND_PP * cr.length, had = S.crewRoundE === ev();
    const hello = S.lang === 'no' ? dialectText(dial, ['Kva ska det være i kveld?', 'Sett dæ, du. Kaffe eller øl?', 'Dæven, er det dæ igjen? Velkommen!'][ev() % 3]) : ['What will it be tonight?', 'Have a seat. Coffee or beer?', 'Well, look who it is. Welcome!'][ev() % 3];
    return '<p class="pb-say">«' + esc(hello) + '»</p>' + (tip ? '<p>«' + esc(tip) + '»</p>' : '') + (st ? '<p>' + esc(L(st[0], st[1])) + '</p>' : '') +
      (cr.length ? '<div class="pb-bt">' + btn('round', L('Spander en runde på mannskapet', 'Buy your crew a round') + ' · ' + kr(cost), had || spendable() < cost, 'pri') + '</div><p class="pb-why">' +
        (had ? L('Mannskapet har fått sin runde i kveld.', 'The crew have had their round tonight.') : spendable() < cost ? L('Du har ikke nok penger til en runde.', 'You do not have enough money for a round.') : L('En øl på deg løfter stemningen om bord, og de husker det en stund.', 'A beer on you lifts the mood aboard, and they remember it for a while.')) + '</p>'
        : '<p class="pb-why">' + L('Har du mannskap, kan du spandere en runde på dem her.', 'With a crew, you can buy them a round here.') + '</p>') + PUBSOC.roundHtml() + kjentHtml();
  }
  // ---------- the old hand at the bar with the echo sounder's news (tilbakemelding #58; Jonas 09.10.2026: «i puben 1 gang per spilldøgn») ----------
  // For game money, once a game day: he names the best place within KJENT_R km of the harbour for the species you ask about, and how the
  // others stand there. The place is the sea's own (the same density the fish come from), so the reward still comes from the sea.
  // (Discord 11.12.2026, «plassene 98 % av gangene … skikkelig kjipe»; Jonas 12.12.2026 chose the fix:) he says how much fish stands there on
  // the echo sounder's own scale (HEAT_STEPS on heatShown's value: under the blue step next to nothing, then a little, good, plenty), where
  // before he measured it against the best within his ring, so the species asked about always stood «mye» even in a poor sea; he looks
  // 25 km out, not 10, and passes over places the rules close for the jig there (the fjord lines, closed areas, the halibut's season); and the
  // mark stands until the pub opens the next evening (KJENT_UNTIL, minutes after the game day's 06:00), where it went at 06 the next morning,
  // before a boat could fish it in daylight
  const KJENT_COST = 2500, KJENT_SP = ['torsk', 'sei', 'hyse', 'kveite'], KJENT_R = 25, KJENT_STEP = 1.2, KJENT_UNTIL = 1440 + 9 * 60;
  const gameDay = () => Math.floor(H_() / 24);
  const kjentLv = (k, p, H) => { const v = 30 * density(k, p, H) * (HEATSC[k] || 1); return v >= HEAT_STEPS[2] ? 3 : v >= HEAT_STEPS[1] ? 2 : v >= HEAT_STEPS[0] ? 1 : 0; };
  function kjentFind(sp){
    const pt = portById(S.boat.port), H = H_(); if (!pt) return null;
    const pts = [];
    for (let dy = -KJENT_R; dy <= KJENT_R; dy += KJENT_STEP) for (let dx = -KJENT_R; dx <= KJENT_R; dx += KJENT_STEP){
      if (dx * dx + dy * dy > KJENT_R * KJENT_R) continue; const p = {x:pt.p.x + dx, y:pt.p.y + dy};
      try { if (isLand(p)) continue; const d = depthF(p); if (d < 8 || d > 400) continue;
        // (the halibut: none south of 62° N, where it is banned all year, nor in its closed season north of it, § 39; the rules give those
        // as «no» and not as a block, so ruBlockMsg below does not see them; the independent check 12.12.2026)
        if (sp === 'kveite' && (kveiteClosed(H) || natLL(p).lat < 62)) continue;
        pts.push({p, v:density(sp, p, H)}); } catch (e){ /* a block not loaded: leave it */ }
    }
    pts.sort((a, b) => b.v - a.v);
    // the best place the jig may fish (the rules are asked down the list, from the best, until one is open)
    let best = null; for (const q of pts){ let why = null; try { why = ruBlockMsg({p:q.p, len:BOAT.len, gear:'juksa', sp:sp === 'kveite' ? 'kveite' : null, hand:!(S.equip && S.equip.jukse > 0), H}); } catch (e){ why = null; } if (!why){ best = q; break; } }
    if (!best) return null;
    return {p:best.p, sp, lv:Object.fromEntries(KJENT_SP.map(k => [k, kjentLv(k, best.p, H)])), place:nearestPlace(best.p)};
  }
  const LVL = [['nesten ingenting', 'next to nothing'], ['litt', 'a little'], ['bra', 'good'], ['mye', 'plenty']];
  function kjentHtml(){
    const K = S.kjent && S.kjent.d === gameDay() ? S.kjent : null, can = !K && spendable() >= KJENT_COST;
    if (K){ const sp = SPECIES[K.sp];
      return '<div class="pb-card"><h5>' + L('Kjentmannen ved disken', 'The old hand at the bar') + '</h5><p>«' + esc(L('Æ var ute med loddet i dag. ' + sp.no + ' står ' + LVL[K.lv[K.sp]][0] + ' ' + K.place.no + '.', 'I was out with the sounder today. ' + sp.en + ': ' + LVL[K.lv[K.sp]][1] + ', ' + K.place.en + '.')) + '»</p><p>' +
        KJENT_SP.filter(k => k !== K.sp).map(k => esc(L(SPECIES[k].no + ': ' + LVL[K.lv[k]][0], SPECIES[k].en + ': ' + LVL[K.lv[k]][1]))).join(' · ') + '</p><p class="pb-why">' + L('Plassen står som et merke i kartet til i morgen kveld. Ny rapport i morgen.', 'The place is a mark on the chart until tomorrow evening. A new report tomorrow.') + '</p></div>'; }
    return '<div class="pb-card"><h5>' + L('Kjentmannen ved disken', 'The old hand at the bar') + '</h5><p>' + L('Han med skipperlua har vært ute med ekkoloddet. For ' + kr(KJENT_COST) + ' forteller han hvor det står best innen ' + KJENT_R + ' km, og hva annet som står der.', 'The man in the skipper\'s cap has been out with his echo sounder. For ' + kr(KJENT_COST) + ' he tells you where it stands best within ' + KJENT_R + ' km, and what else is there.') + '</p>' +
      '<div class="pb-bt">' + KJENT_SP.map(k => btn('kjent:' + k, esc(L(SPECIES[k].no, SPECIES[k].en)), !can)).join('') + '</div>' + (spendable() < KJENT_COST ? '<p class="pb-why">' + L('Du har ikke nok penger.', 'You do not have enough money.') + '</p>' : '') + '</div>';
  }
  function kjentBuy(sp){
    if (!KJENT_SP.includes(sp) || (S.kjent && S.kjent.d === gameDay()) || spendable() < KJENT_COST) return;
    const r = kjentFind(sp); if (!r){ toast(sp === 'kveite' ? L('«Kveita e freda no, eller så e det ikkje lov å ta ho her.» (Høstingsforskriften § 39.)', '«The halibut is protected now, or it may not be taken round here.» (Høstingsforskriften § 39.)') : L('Kjentmannen har ikke vært ute her i dag.', 'The old hand has not been out round here today.')); return; }
    book('land', -KJENT_COST, 'Kjentmannen på puben', 'The local at the pub');
    const until = gameDay() * 1440 + KJENT_UNTIL;
    S.kjent = {d:gameDay(), sp, lv:r.lv, place:r.place, x:r.p.x, y:r.p.y};
    // his place as a chart mark until the pub opens the next evening (the chart leaves out marks whose time has run)
    S.pins = (S.pins || []).filter(q => !q.kjent); const id = (S.pinN = (S.pinN || 0) + 1);
    S.pins.push({id, x:Math.round(r.p.x * 1000) / 1000, y:Math.round(r.p.y * 1000) / 1000, name:L('Kjentmann: ', 'Old hand: ') + L(SPECIES[sp].no, SPECIES[sp].en).toLowerCase(), t:S.t, kjent:true, until});
    msg('Puben', 'Kjentmannen: ' + SPECIES[sp].no + ' står ' + LVL[r.lv[sp]][0] + ' ' + r.place.no + '. Merket ligger i kartet til i morgen kveld.', 'The old hand: ' + SPECIES[sp].en + ', ' + LVL[r.lv[sp]][1] + ', ' + r.place.en + '. The mark is on the chart until tomorrow evening.');
    save(); PANELS.bartender(); renderTop(); if (typeof scheduleStatic === 'function') scheduleStatic();
  }
  function crewRound(){
    const cr = crewHere(), cost = ROUND_PP * cr.length; if (!cr.length || S.crewRoundE === ev() || spendable() < cost) return;
    book('land', -cost, 'En runde for mannskapet', 'A round for the crew'); S.crewRoundE = ev();
    for (const c of cr){ c.morale = clamp((c.morale || 50) + (c.traits && c.traits.includes('olglad') ? 12 : 8), 0, 100); }
    msg('Puben', L('Du spanderte en runde på mannskapet. Stemningen steg.', 'You bought the crew a round. The mood rose.'), 'You bought the crew a round. The mood rose.');
    save(); PANELS.bartender(); renderTop(); if (typeof renderHud === 'function') renderHud();
  }

  // ---------- the notice board: Kystposten, the week's best, the trips ----------
  function boardHtml(){
    const h = [], H = H_(), w = weekOf(H), grp = S.lic ? 'lukket' : 'open', T = typeof worldTop === 'function' ? worldTop(w, grp) : null;
    const top = T && T.data && T.data.rows ? T.data.rows.slice(0, 3) : null;
    h.push('<div class="pb-card"><h5>Kystposten</h5><p>' + L('Avisa henger på tavla med siste nytt fra kysten: landinger, nye båter, redninger og rekordpriser.', 'The paper hangs on the board with the latest from the coast: landings, new boats, rescues and record prices.') + '</p>' + btn('o:post', L('Les Kystposten', 'Read Kystposten')) + '</div>');
    h.push('<div class="pb-card"><h5>' + L('Ukas beste fiskere', 'This week\'s best fishers') + '</h5>' + (top && top.length ? '<ol>' + top.map(r => '<li>' + esc(r.me ? (S.boatName || L('Deg', 'You')) : peerBoat(r.boat)) + (r.user && !r.me ? ' <small>' + esc(peerName(r.user)) + '</small>' : '') + ' · ' + fmt(r.kg, 0) + ' kg</li>').join('') + '</ol>'
      : '<p>' + (T ? L('Ingen har landet ennå denne uka.', 'No one has landed yet this week.') : L('Topplista vises når du er logget inn.', 'The leaderboard shows when you are signed in.')) + '</p>') + btn('o:salg', L('Se topplista', 'See the leaderboard')) + '</div>');
    const tn = typeof turState === 'function' ? turState().board.filter(m => m.until > S.t).length : 0;
    h.push('<div class="pb-card"><h5>' + L('Turoppdrag', 'Trip jobs') + '</h5><p>' + (tn ? L(tn + (tn === 1 ? ' lapp' : ' lapper') + ' med turoppdrag henger oppe.', tn + (tn === 1 ? ' note' : ' notes') + ' with trip jobs are pinned up.') : L('Ingen nye turoppdrag akkurat nå.', 'No new trip jobs just now.')) + '</p>' + btn('o:ordl', L('Se oppdragene', 'See the jobs')) + '</div>');
    return h.join('');
  }
  // ---------- the round table: the hands looking for a berth (the crew exchange) ----------
  function crewHtml(){
    const B = S.bors, n = B && B.pool ? B.pool.length : 0, room = (S.crew || []).length < (BOAT.crewMax || 0);
    return '<p>' + (n ? L(n + (n === 1 ? ' fisker sitter' : ' fiskere sitter') + ' ved bordet og ser etter hyre.', n + (n === 1 ? ' fisher sits' : ' fishers sit') + ' at the table looking for a berth.') : L('Ingen ser etter hyre i kveld.', 'No one is looking for a berth tonight.')) +
      ' ' + (room ? '' : L('Båten din har ikke plass til flere nå.', 'Your boat has no room for more now.')) + '</p><div class="pb-bt">' + btn('o:bors', L('Snakk med dem', 'Talk to them'), false, 'pri') + '</div>';
  }

  // ---------- the top bar ----------
  function renderTop(){
    if (!el) return; const t = el.querySelector('.pb-t'), H = H_();
    if (t) t.innerHTML = esc(L('Puben i ', 'The pub in ') + (placeName() || '')) + '<small>' + esc(clockStr(H)) + ' · ' + esc(kr(S.cash)) + '</small>';
    // (on a phone «👥» and the count alone, with the words for a screen reader: the «?» took their room and cut the place's name, OV8)
    const w = el.querySelector('[data-q="who"]'); if (w){ const n = PUBSOC.here().length, ord = n ? L(n + ' her i kveld', n + ' here tonight') : L('I kveld', 'Tonight'); w.textContent = '👥' + (window.innerWidth <= 420 ? (n ? ' ' + n : '') : ' ' + ord); w.setAttribute('aria-label', ord); }
    const c = el.querySelector('[data-q="chat"]'); if (c){ const u = panelKey === 'chat' ? 0 : PUBSOC.chatUnread; c.textContent = '💬' + (u ? ' ' + Math.min(u, 99) : ''); c.classList.toggle('new', !!u); c.setAttribute('aria-label', L('Praten', 'Chat') + (u ? ' (' + u + ')' : '')); }
  }
  // (the hour of the day from the calendar, gDate: game hour 0 is 06:00, so H % 24 showed the clock six hours behind; steg 195)
  const clockStr = H => { const d = gDate(H), m = d.getUTCHours() * 60 + d.getUTCMinutes(); return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); };
  // once a second: the clock, and out at closing time or if the boat is gone
  function tick(){
    playersSync(); fkSync(); fkProf(); renderTop(); PUBSOC.chatTick(PL.ids.length > 0 || panelKey === 'chat', chatRefresh);
    // the live quiz on Friday evening (Puben 2 P5): its panel is drawn again when what it shows has changed, the clock in place
    if (PUBSOC.liveTick(quizRefresh)) quizRefresh();
    if (PL.ids.length) PUBSOC.greetFetch();   // (the greetings while others sit here, so a round bought reaches them: at most every 20 s)
    if (panelKey === null && Date.now() - (tick.brag || 0) > 60000){ tick.brag = Date.now(); PUBSOC.bragFetch(); }   // (the wall, once a minute)
    // last orders at 02:30 (five minutes on the clock at the game's pace), once an evening
    const hr = gDate(H_()).getUTCHours() + gDate(H_()).getUTCMinutes() / 60, ev = pubEvening(H_());
    if (hr >= 2.5 && hr < 3 && tick.warn !== ev){ tick.warn = ev; toast(L('Bartenderen roper siste runde. Puben stenger klokka 03.', 'The bartender calls last orders. The pub closes at 03:00.')); }
    if (S.boat.status !== 'port'){ toast(L('Bartenderen roper siste runde. Puben stenger.', 'The bartender calls last orders. The pub closes.')); close(); return; }
    if (!pubOpen(H_())){
      // (a hand at the card table she still holds cards in is played out first, as a house plays the last hand: no new one is dealt)
      if (typeof PKR !== 'undefined' && PKR.inHand()){ if (tick.last !== ev){ tick.last = ev; toast(L('Siste hånd. Puben stenger når den er spilt ferdig.', 'Last hand. The pub closes when it is played out.')); } return; }
      toast(L('Puben stenger for i kveld.', 'The pub closes for tonight.')); close();
    }
  }

  // ---------- open and close ----------
  function build(){
    el = document.createElement('div'); el.id = 'pub3'; el.hidden = true;
    el.innerHTML = '<canvas></canvas><div class="pb-lab"></div><div class="pb-top"><div class="pb-t"></div><button data-q="who">👥</button><button data-q="chat" aria-label="Praten">💬</button><button data-q="out">' + L('Gå ut', 'Leave') + '</button></div>' +
      '<div class="pb-hint">' + L('Dra for å se deg rundt. Trykk på det du vil.', 'Drag to look around. Tap what you like.') + '</div><div class="pb-panel" hidden></div>';
    document.getElementById('mapwrap').appendChild(el); cv = el.querySelector('canvas');
    // the context lost (klynge:b26b3468): on phones the browser takes it back when the page is hidden or the GPU is short of memory,
    // and gives it back after. Normal, so a trace and no error; with the pub open the room is built again when it comes back
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); svBeat(false); gl = null; P = null; failed = false; CD.tex = CD.buf = CD.uv = null; for (const k in WALL) delete WALL[k]; try { if (window.DSB_ERRTRAP) DSB_ERRTRAP.spor('pub-gl-mistet'); } catch (e2){} });
    cv.addEventListener('webglcontextrestored', () => { try { if (window.DSB_ERRTRAP) DSB_ERRTRAP.spor('pub-gl-tilbake'); } catch (e2){} if (on && !init()) close(); });
    document.addEventListener('visibilitychange', () => { if (document.hidden) svGone(); }); addEventListener('pagehide', svGone);
    // look round with a finger or the mouse; a short tap picks
    cv.addEventListener('pointerdown', e => { drag = {x:e.clientX, y:e.clientY, yaw:cam.yaw, pitch:cam.pitch, moved:false, id:e.pointerId}; try { cv.setPointerCapture(e.pointerId); } catch (_){} });
    cv.addEventListener('pointermove', e => { if (!drag || drag.id !== e.pointerId) return; const k = FY / Math.max(1, cv.clientHeight), dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (Math.abs(dx) + Math.abs(dy) > 6) drag.moved = true; cam.yaw = drag.yaw + dx * k * camTurnSign(e); cam.pitch = clamp(drag.pitch + dy * k, -1.1, 0.9);
      const hn = el.querySelector('.pb-hint'); if (hn && drag.moved) hn.classList.add('off'); });
    const up = e => { if (!drag || drag.id !== e.pointerId) return; const d = drag; drag = null; if (d.moved || !P || pkOn()) return; const r = cv.getBoundingClientRect(), k = pick(e.clientX - r.left, e.clientY - r.top); if (k) openSpot(k); else if (panelKey) panel(null); };
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', () => { drag = null; });
    cv.addEventListener('wheel', e => { e.preventDefault(); cam.fov = clamp(cam.fov * (e.deltaY > 0 ? 1.06 : 0.94), 0.55, 1.15); }, {passive:false});
    el.addEventListener('click', e => {
      const s = e.target.closest('.pb-lab [data-s]'); if (s){ openSpot(s.dataset.s); return; }
      const b = e.target.closest('[data-q]'); if (!b || b.disabled) return; const q = b.dataset.q;
      if (q === 'out') close(); else if (q === 'x') panel(null); else if (q === 'who') PANELS.who(); else if (q === 'chat') PANELS.chat(); else if (q === 'spin') spin(); else if (q === 'round') crewRound(); else if (q.startsWith('kjent:')) kjentBuy(q.slice(6));
      else if (q.startsWith('o:')){ const a = q.slice(2); if (PHONE.DRAWER && PHONE.DRAWER.has(a)) PHONE.open(a); else { PHONE.show(true); PHONE.open(a); } }
      else { const r = PUBSOC.act(q, b); if (r === 'chat') chatRefresh(); else if (r){ if (panelKey && PANELS[panelKey]) PANELS[panelKey](); renderTop(); } }
    });
    // Enter in the chat's field sends it
    el.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target && e.target.classList && e.target.classList.contains('pb-chat-in')){ e.preventDefault(); PUBSOC.act('cs', e.target); } });
  }
  function open(){
    if (!el) build();
    if (!on) svCheck(); if (SV.lvl > 1){ PUBW.open(); return; }     // it stopped in the light room too (SV)
    svBeat(true);
    if (!init()){ svBeat(false); PUBW.open(); return; }          // no WebGL or no model: the wheel as before
    on = true; el.hidden = false; document.body.classList.add('in-pub'); panel(null); try { if (window.DSB_ERRTRAP) DSB_ERRTRAP.spor('pub'); } catch (e){}   // (steg 139)
    const E = P.A.eye, Lk = P.A.look; if (Lk && E){ cam.yaw = Math.atan2(-(Lk[0] - E[0]), -(Lk[2] - E[2])); cam.pitch = Math.atan2(Lk[1] - E[1], Math.hypot(Lk[0] - E[0], Lk[2] - E[2])); }
    // start turned a little towards the wheel, so both it and the bartender are in sight
    cam.yaw -= 0.18; cam.fov = 1;
    if (typeof G3 !== 'undefined' && G3.hold) G3.hold(true);
    S.pubVisit = (S.pubVisit || 0) + 1; if (S.boat.port && typeof achState === 'function') achState().pub[S.boat.port] = 1; renderTop(); PUBSOC.enter();
    fkSync(); P.t0 = performance.now(); tLast = 0; if (!raf) raf = requestAnimationFrame(frame);
    if (typeof HJQ !== 'undefined') HJQ.feste(el.querySelector('.pb-top [data-q=out]'), 'pub');   // («?», OV8)
  }
  function close(){
    if (!on) return; on = false; svBeat(false); if (typeof PKR !== 'undefined' && PKR.isOn()) PKR.leave(); seatEye = null; if (el) el.hidden = true; document.body.classList.remove('in-pub'); panel(null); try { if (window.DSB_ERRTRAP) DSB_ERRTRAP.spor('pub-lukk'); } catch (e){}
    if (P && P.rom) P.rom.slipp(); if (cv) cv.width = cv.height = 1;   // (the picture's memory given back, as G3.show does: at the screen's size and multisampled it lay on top of the sea's for as long as the page lived; frame() sizes it again. klynge:161ab007, tests/romminne.py)
    if (typeof G3 !== 'undefined' && G3.hold) G3.hold(false);
    if (typeof renderActs === 'function') renderActs();
  }
  return {open, close, unlearn(){ try { localStorage.removeItem(SV_KEY); } catch (e){} }, isOpen:() => on, sit, get seatEye(){ return seatEye; }, get cardsDrawn(){ return CD.n; }, get panel(){ return panelKey; }, refresh(){ if (on && panelKey && PANELS[panelKey]) PANELS[panelKey](); }, openSpot, spin, get wheelA(){ return WH.a; }, get busy(){ return WH.busy; }, look(y, p){ cam.yaw = y; cam.pitch = p; }, clock(t){ clk = t; },
    get anchors(){ return P ? P.A : null; }, get rom(){ return P && P.rom ? Object.assign(P.rom.st, {vist:P.vist, dybde:P.dn || 0, hjul:!!P.ht}) : null; }, get walls(){ const o = {}; for (const k in WALL) o[k] = {n:WALL[k].n || 0, drawn:!!WALL[k].drawn, sig:WALL[k].sig}; return o; }, kjentFind, get playerCap(){ return PL.cap; }, chatRefresh, get players(){ return PL.ids.map(id => { const f = FK.figs.get('p:' + id); return {id, seat:PL.seat.get(id), mesh:!!(f && f.gpu), head:f && f.gpu ? f.head : null, tris:f && f.gpu ? f.gpu.tris : 0, label:(PL.lab.get(id) || {}).textContent || ''}; }); },
    get folk(){ return {mode:FK.mode, pal:FK.pal, maxV:FK.maxV, prog:!!FK.prog, down:FK.down, n:FK.figs.size, built:[...FK.figs.values()].filter(f => f.gpu).length, tris:FK.tris, draws:FK.draws, ms:+FK.ms.toFixed(2), fps:+FK.fps.toFixed(1),
      list:[...FK.figs.values()].map(f => ({id:f.id, kind:f.kind, sit:f.sit, p:f.p, h:f.h, head:f.head, hands:f.hands, look:f.look && lookKey(f.look), built:!!f.gpu, live:!!(f.gpu && f.gpu.live), tris:f.gpu ? f.gpu.tris : 0}))}; },
    folkPose:(id, t, dt) => { const f = [...FK.figs.values()].find(q => q.id === id); if (!f || !f.gpu || !f.gpu.live) return null; const M = fkPose(f, t == null ? performance.now() / 1000 : t, dt || 0); return {M:Array.from(M), J:Array.from(f.J), sex:f.look.b, look:lookKey(f.look), p:f.p, c:f.c, s:f.s, S:FOLK.S}; }, seats:SEATS, get cam(){ return cam; }, project:c => VP ? project(c) : null};
})();
