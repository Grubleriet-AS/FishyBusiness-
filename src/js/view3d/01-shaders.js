  // ---------- shaders ----------
  // Lights that light up round them at night (the user's wish 03.10.2026): up to 8 near ones (pickLights), relative to the eye like vW,
  // with their reach in w; each lights a surface by a smooth fall-off to nothing at its reach, more where it faces the light
  const PLG = '\n#define NPL 8\nuniform vec4 uPL[NPL];uniform vec3 uPC[NPL];uniform float uNPL;' +
    'vec3 pLit(vec3 p,vec3 n){vec3 s=vec3(0.0);for(int i=0;i<NPL;i++){if(float(i)>=uNPL)break;float R=uPL[i].w;if(R<=0.0)continue;vec3 L=uPL[i].xyz-p;float r2=dot(L,L);float a=max(0.0,1.0-r2/(R*R));' +
    'if(a<=0.0)continue;s+=uPC[i]*a*a*(0.2+0.8*max(dot(n,L*inversesqrt(r2+0.01)),0.0));}return s;}';
  // The air and the light's shoulder (G5 of docs/planer/grafikk-natur-og-miljo.md), the end of every lit fragment shader: fin(c, v) for
  // the colour c of a point at v from the eye. The haze as before has the visibility's density (uFogD) and the horizon's colour (uFog),
  // but the extinction is per channel, the blue more than the red, so the far fells go blue and lose their contrast before they fade into
  // the sky (Rayleigh), and towards the sun the haze is lit warm with the sky's own glow round the sun (Mie, uAirMie = the sky shader's
  // term), so the land meets the horizon in the same colour. tone() keeps every value under 0.8 as it is and bends those above it softly
  // towards white instead of clipping (the snow, the foam and the sunlit hulls keep their shading); a filmic curve with a toe was not
  // taken: it darkens the night and the shadows that were tuned without it. uAirOn 0 (a program not set, or #air0) is the old haze.
  // The cloud on the fells is here too (uCB: the base in m and how much; uCC its colour; uEye the eye's x and z modulo 4096 and its
  // height), with one ragged edge for everything (the noise of the world's x and z, as the terrain's own wp), so the trees, the houses and
  // the boats on a fell go into the cloud with the ground under them (with a smooth edge of their own the trees stood dark in it)
  const AIR = 'uniform vec3 uAirSun;uniform vec3 uAirMie;uniform float uAirOn;uniform vec3 uCB;uniform vec3 uCC;uniform vec3 uEye;uniform vec4 uCD;' +
    'float aH(vec2 p){vec3 q=fract(vec3(p.xyx)*0.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}' +
    'float aN(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.0-2.0*f);return mix(mix(aH(i),aH(i+vec2(1.0,0.0)),u.x),mix(aH(i+vec2(0.0,1.0)),aH(i+vec2(1.0,1.0)),u.x),u.y);}' +
    // the same noise repeating every n cells (aNp(p, n) with p in cells): sampled at 4096 m / n it repeats with the 4096 m fold, so the
    // cloud's edge has no seam where the eye or the drift wraps (02.11.2026)
    'float aNp(vec2 p,float n){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.0-2.0*f);vec2 a=mod(i,n),b=mod(i+1.0,n);return mix(mix(aH(a),aH(vec2(b.x,a.y)),u.x),mix(aH(vec2(a.x,b.y)),aH(b),u.x),u.y);}' +
    // the integral of the cloud's density from its foot (the base - 90 m) up to h: a smoothstep over 350 m in at the base (aS: the
    // integral of one smoothstep from h0 over w)
    'float aS(float h,float h0,float w){float t=(h-h0)/w;if(t<=0.0)return 0.0;if(t<1.0)return w*(t*t*t-0.5*t*t*t*t);return w*(t-0.5);}' +
    // the layer has a top too (uCB.z, its thickness): the density goes out over 300 m round it, so the highest tops stand clear above it
    'float aG(float h){return aS(h,-90.0,350.0)-aS(h,uCB.z-150.0,300.0);}' +
    'vec3 tone(vec3 c){vec3 e=max(c-0.8,0.0);return min(c,vec3(0.8))+0.2*(1.0-exp(-e/0.2));}' +
    'vec3 fin(vec3 c,vec3 v){float d=length(v);float k=uFogD*d;k*=k;if(uAirOn<0.5)return mix(c,uFog,1.0-exp(-k));' +
    // (29.10.2026, Jonas' picture from Finnsnes: the cloud read as snow, white and in fingers down the fall line, standing still): the
    // edge only from noise of 300-700 m, a wide soft edge thin at its foot, and the cloud a little darker than the sky.
    // (02.11.2026, Jonas' video: the cloud boiled on the fells with the camera still, and lay as a flat band.) The edge is two layers of
    // seamless noise (680, 290 and 130 m; 820 and 370 m) that drift at their own pace and heading (uCD.xy and .zw, gathered frame by frame
    // in computeEnv), so it changes shape slowly instead of sliding as one stiff pattern. How much a point goes into the cloud is the
    // cloud's density gathered along the line of sight through the layer (aG, the mean over the heights the line passes), against about
    // 330 m of visibility inside it, and only as much as the point itself stands in the cloud (D): a far top in it is gone, a near slope
    // at the base only hazy, the highest tops stand above a thin layer, and from a camera high above the layer the sea and the land under
    // the base still show (seen through the whole layer, as from a plane, everything went grey, and the game with it)
    'if(uCB.y>0.0){vec2 wp=v.xz+uEye.xy;vec2 qa=mod(wp+uCD.xy,4096.0)/4096.0,qb=mod(wp+uCD.zw,4096.0)/4096.0;' +
    'float e=(aNp(qa*6.0,6.0)-0.5)*150.0+(aNp(qb*5.0,5.0)-0.5)*110.0+(aNp(qa*14.0+3.0,14.0)-0.5)*60.0+(aNp(qb*11.0+7.0,11.0)-0.5)*45.0+(aNp(qa*32.0+5.0,32.0)-0.5)*30.0;' +
    'float b=v.y+uEye.z+e-uCB.x,a=uEye.z+e-uCB.x,D=smoothstep(-90.0,260.0,b)-smoothstep(uCB.z-150.0,uCB.z+150.0,b);float m=abs(b-a)>2.0?(aG(b)-aG(a))/(b-a):D;' +
    'c=mix(c,uCC,(1.0-exp(-d*m/110.0))*sqrt(max(D,0.0))*uCB.y);}' +
    'vec3 T=exp(-k*vec3(0.8,0.95,1.2));float mu=max(dot(v/max(d,1.0),uAirSun),0.0);vec3 s=uFog+uAirMie*pow(mu,12.0);return tone(c*T+s*(1.0-T));}' +
    // The sun's light at a point (04.11.2026, Jonas: «Kjør på» on the shadows): how much of the direct sun (or moon) reaches the point v
    // from the eye, for everything that is not the terrain's own mesh. Two parts:
    // - cloudV: the shadows of the clouds, drifting over land and sea with the wind at their height as the clouds in the sky do (CLD.m,
    //   cloudStep). The point is carried up along the light (uCS2.xyz, the real direction, not lightDir's raised one) to the cloud base
    //   (uCS.w), and the cover there is the sky's own rule (the same threshold on noise of 1.4 km, 590 m and 260 m, period 32 km so the
    //   fold never shows). The sky's uniform dimming of the sun by the cloud (1 - 0.72 cloud, computeEnv) is spread out instead: under a
    //   cloud a fifth of the sun, in a gap a little more than the mean (up to 1.3), so the scene's mean light is about as before. uCS.z is
    //   the strength: none under a clear or a full grey sky, none on low quality or with #sun0.
    // - the shadow of the land (sunGrid, 04-vec-packs.js): a texture of 256 x 256 round the boat with the fells' shadow marched towards the
    //   light (uShR: its corner from the eye, 1 / its span, on), so a boat, a house, a quay, the trees and the sea in a fjord's evening
    //   shadow are in shadow with the ground under them; it fades to lit at its edge. Read always (no texture lookup inside a branch).
    'uniform sampler2D uSunT;uniform vec4 uShR;uniform vec4 uCS;uniform vec4 uCS2;' +
    'float cloudV(vec3 v){if(uCS.z<=0.0)return 1.0;float y=v.y+uEye.z;vec2 o=uCS2.xz/max(uCS2.y,0.08)*max(uCS.w-y,0.0);' +
    'vec2 q=mod(v.xz+o+uCS.xy,32768.0)/32768.0;float c=0.6*aNp(q*24.0,24.0)+0.3*aNp(q*56.0+vec2(3.1,7.7),56.0)+0.1*aNp(q*128.0+vec2(5.3,1.9),128.0);' +
    'float cl=uCS2.w;float cov=smoothstep(1.0-cl-0.05,1.0-cl+0.35,c);return mix(1.0,clamp((1.0-0.8*cov)/max(1.0-0.72*cl,0.3),0.2,1.3),uCS.z);}' +
    'float sunV(vec3 v){vec2 t=(v.xz-uShR.xy)*uShR.z;float g=texture2D(uSunT,clamp(t,0.0,1.0)).r;' +
    'float e=uShR.w*smoothstep(0.0,0.08,min(min(t.x,t.y),min(1.0-t.x,1.0-t.y)));return cloudV(v)*mix(1.0,g,e);}';
  // A lit fragment shader with the sun's light at its point: every uSunCol in main() becomes sunC, uSunCol times sunV (the land's shadow
  // and the clouds') or, for the terrain, which has the land's shadow in its own vertices (vS), times cloudV alone. Every shader so
  // made has vW, the point from the eye, as fin() does.
  const SUNV = (fs, cloudOnly) => { const i = fs.indexOf('void main(){') + 12;
    return fs.slice(0, i) + 'vec3 sunC=uSunCol*' + (cloudOnly ? 'cloudV(vW)' : 'sunV(vW)') + ';' + fs.slice(i).replace(/\buSunCol\b/g, 'sunC'); };
  const LIT_VS = 'attribute vec3 aPos;attribute vec3 aCol;uniform mat4 uVP;uniform mat4 uM;varying vec3 vW;varying vec3 vC;varying vec3 vP;' +
    'void main(){vec4 w=uM*vec4(aPos,1.0);vW=w.xyz;vC=aCol;vP=aPos;gl_Position=uVP*w;}';
  // The model program's vertex shader with a skeleton (Folk 2, FB6, steg 124): the new people's figure is one mesh in its rest pose,
  // and each corner is bent by its four bones (aJ, aW) from the palette uB (figpose.js figGL: three vec4 a bone) before the model
  // matrix. The fragment shader is the model program's own (LITN_FS, 12-skiff.js), so a figure is lit as everything else on deck;
  // vP and vNm (the wear's coordinates) are the bent point and normal. nb is how many bones a draw call carries: all 58 where the
  // device has the vertex uniform vectors for them (174 and the two matrices; WebGL 2 promises 256), else as many as fit (37 with
  // WebGL 1's least, 128), and the figure is drawn in two or three calls (vessel3d.js figDraws). Not drawn by the 3D view yet (FB7):
  // G3._debug.progs compiles it on both contexts (f1test), and the wardrobe draws with the same figGL.
  const figNB = () => figPalette(gl.getParameter(gl.MAX_VERTEX_UNIFORM_VECTORS), 16);
  const LITN_SKIN_VS = nb => figGL(nb) + 'attribute vec3 aPos;attribute vec3 aNor;attribute vec4 aCol;uniform mat4 uVP;uniform mat4 uM;varying vec3 vW;varying vec3 vN;varying vec4 vC;varying vec3 vP;varying vec3 vNm;' +
    'void main(){vec3 p=figP(aPos);vec3 n=figN(aNor);vec4 w=uM*vec4(p,1.0);vW=w.xyz;vN=(uM*vec4(n,0.0)).xyz;vC=aCol;vP=p;vNm=n;gl_Position=uVP*w;}';
  const LIT_FS = SUNV('#extension GL_OES_standard_derivatives : enable\nprecision highp float;' +
    'uniform vec3 uSun;uniform vec3 uSunCol;uniform vec3 uAmb;uniform vec3 uGnd;uniform vec3 uFog;uniform float uFogD;uniform float uEmis;uniform vec4 uHole;uniform vec4 uOver;uniform vec2 uWet;uniform float uKled;varying vec3 vW;varying vec3 vC;varying vec3 vP;' + PLG + AIR +
    // the village's houses (uKled, 06-buildings-lights.js; steg 330): boards on the walls, lying on some and standing on others by the colour, and rows
    // of tiles or slates on the roofs, drawn from where the point is in the mesh (vP), so nothing is fetched for them; they fade out where a board is
    // less than a pixel or two. x the board's number and where in it, y the row's
    // uKled 2 (24-cinema.js): the coast's own quays, the concrete's light and dark patches, its grain and oil stains on the deck and the runs down the walls;
    // told from the rest of that mesh by being grey and, the deck, at the quays' own height
    'float kh(vec2 p){p=fract(p*vec2(0.1031,0.1137));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.y);}float kn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(kh(i),kh(i+vec2(1.0,0.0)),f.x),mix(kh(i+vec2(0.0,1.0)),kh(i+vec2(1.0,1.0)),f.x),f.y);}' +
    'vec3 stopt(vec3 bc,vec3 n){if(max(vC.r,max(vC.g,vC.b))-min(vC.r,min(vC.g,vC.b))>0.075)return bc;float w=length(fwidth(vP));if(n.y>0.98){if(abs(vP.y-' + QTOP.toFixed(2) + ')>0.03)return bc;' +
    'float a=kn(vP.xz*0.13),b=kn(vP.zx*0.7+9.0),g=mix(0.5,kn(vP.xz*6.0),clamp(1.3-w*5.0,0.0,1.0));return bc*(0.74+0.3*a+0.2*b+0.16*(g-0.5))*(1.0-0.45*smoothstep(0.74,0.86,kn(vP.xz*0.33+31.0))*b);}' +
    'if(abs(n.y)<0.25){float u=dot(vP.xz,normalize(vec2(-n.z,n.x)+vec2(1e-5)));return bc*(0.72+0.34*kn(vec2(u*1.7,vP.y*0.25))+0.18*kn(vec2(u*0.35+5.0,vP.y*0.8)));}return bc;}' +
    'vec3 kled(vec3 bc,vec3 n){if(uKled>1.5)return stopt(bc,n);vec2 t=normalize(vec2(-n.z,n.x)+vec2(1e-5));float u=dot(vP.xz,t);vec2 q;float d,g;if(abs(n.y)<0.25){vec3 k=vC/(vC.r+vC.g+vC.b);float l=step(0.5,fract(dot(k,vec3(5.3,2.9,8.7))));q=vec2(mix(u*4.6,vP.y*6.4,l),0.0);d=0.34;g=0.10;}' +
    'else if(n.y>0.25&&n.y<0.985){q=vec2(vP.y*3.4/max(0.2,sqrt(1.0-n.y*n.y))*0.9,u*3.3);d=0.38;g=0.16;}else return bc;' +
    // (the line between two boards: how much of two pixels it covers, worked out and not looked up, so it goes over into an even colour with the
    // distance; looked up at one place it came and went from pixel to pixel, and waves went over a wall whose boards were two pixels each. 29.12.2026)
    'float w=max(2.0*fwidth(q.x),0.1),a=q.x-0.5*w,b=q.x+0.5*w,i=floor(q.x),e=clamp(1.5-w*1.5,0.0,1.0);g+=0.06;float r=fract(sin(mod(i,289.0)*12.9898+floor(q.y+fract(i*0.5))*7.233)*43758.5453);' +
    'return bc*(1.0-d*((floor(b)-floor(a))*g+min(fract(b),g)-min(fract(a),g))/w)*(1.0+(r-0.5)*0.16*e)*(1.0+d*g);}' +
    'void main(){if(vW.x>uHole.x&&vW.x<uHole.z&&vW.z>uHole.y&&vW.z<uHole.w)discard;vec3 n=normalize(cross(dFdx(vW),dFdy(vW)));if(dot(n,vW)>0.0)n=-n;float dif=max(dot(n,uSun),0.0);' +
    'vec3 amb=mix(uGnd,uAmb,n.y*0.5+0.5);vec3 bc=mix(vC,uOver.rgb,uOver.a);if(uKled>0.5)bc=kled(bc,n);' +
    // G6: snow on the faces that look up (uWet.y, env.snowC), and in the wet (uWet.x, env.wet) the rest darker with a sheen of the sun
    // and the sky, most on the flat (a quay's deck, a roof, a road on a bridge)
    'float up=smoothstep(0.55,0.9,n.y);bc=mix(bc,vec3(0.88,0.9,0.93),uWet.y*up*0.92);float wf=uWet.x*(1.0-uWet.y*up);bc*=1.0-0.3*wf;' +
    'vec3 V=normalize(-vW);float wsp=pow(max(dot(reflect(-uSun,n),V),0.0),60.0)*wf*(0.25+0.75*up);float wfr=pow(1.0-max(dot(n,V),0.0),4.0)*wf*0.35*up;' +
    'vec3 c=bc*(amb+uSunCol*dif+pLit(vW,n))+bc*uEmis+uSunCol*wsp*0.7+uAmb*wfr;gl_FragColor=vec4(fin(c,vW),1.0);}');
  const TER_VS = 'attribute vec3 aPos;attribute vec3 aCol;attribute vec3 aNor;attribute float aShd;attribute vec4 aMat;attribute vec4 aCov;uniform mat4 uVP;uniform mat4 uM;uniform vec3 uPO;varying vec3 vW;varying vec3 vC;varying vec3 vN;varying vec3 vP;varying float vS;varying vec4 vM;varying vec4 vV;void main(){vec4 w=uM*vec4(aPos,1.0);vW=w.xyz;vC=aCol;vN=aNor;vP=aPos+uPO;vS=aShd;vM=aMat;vV=aCov;gl_Position=uVP*w;}';
  const NOISE = 'float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*0.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}' +
    // (nsP: the same noise on a lattice that wraps every 256 cells, so a place and a time far out can be folded into a small offset on the
    // CPU, B4: the cat's paws)
    'float nsP(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.0-2.0*f);vec2 a=mod(i,256.0);vec2 b=mod(i+1.0,256.0);return mix(mix(hs(a),hs(vec2(b.x,a.y)),u.x),mix(hs(vec2(a.x,b.y)),hs(b),u.x),u.y);}' +
    'float ns(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.0-2.0*f);return mix(mix(hs(i),hs(i+vec2(1.0,0.0)),u.x),mix(hs(i+vec2(0.0,1.0)),hs(i+vec2(1.0,1.0)),u.x),u.y);}';
  // The whitecaps where the waves break (Fysikk 4, F3, 07.11.2026; before, on the highest crests: the crest's height in standard
  // deviations plus a 3-8 m noise, over a threshold, which made smooth white blobs of 5-10 m that sat on the crest and went with it).
  // A wave breaks where the Gerstner shift squeezes the surface: the Jacobian J of the horizontal shift falls towards 0 at a sharp
  // crest (J <= 0 folds it over). J is analytic for a sum of Gerstner waves, three sums per wave (SEA_WAVE): jxx, jxz and the trace, with
  // J = (1 - jxx)(1 - jzz) - jxz^2. capJ gives the compression 1 - J in standard deviations of its own spread (jv), so the threshold
  // follows the steepness: in a steep young sea a crest breaks at a higher J than in a grown one. The value fv is mostly that and the
  // short waves' own compression (6-27 m, their trace alone, js: so the foam gathers on the short crests riding the long ones, a few
  // metres wide, and not over the whole width of a long crest, which made patches of 15-20 m), a little of the crest's height (the big
  // crests break first, in the groups) and the foam's grain, 0.3-3 m, strong enough to break it up (capGrain, fine: the finest octave,
  // faded out where a pixel is bigger than it); capTh is the threshold that leaves the share W of the sea above it, fitted to the measured
  // spread of fv through the normal quantile of W (as before, Monahan and O'Muircheartaigh 1980 is the share of white). WCAP.k: the share
  // of Monahan's cover that is the breaking crests themselves; the rest is the foam they leave, the foam map's tail (FOAM_FS, 14-sea.js).
  // FOAM.capAt in 14-sea.js is the same on the CPU (sea3d measures the share with it).
  const WCAP = {F:{a:1.0, c:0, g:0, k:0.2}, thF:[0, 1.005, 0], j:0.05, s:0.05, c:0.06, g:1.2, th:[-0.00254, 0.2366, -0.01229], k:0.28, G:0.1915};
  // capBr (12.11.2026, Jonas' video and marked picture: «havet glitcher og flasher i 100kmt i stripete formasjoner»): with the
  // compression of the summed trains as most of fv, the whitecaps sat where the crests of the regular trains cross, and those crossings
  // lie in slanting rows and run along the crests many times faster than any wave. Now where a crest breaks is mostly a field of its
  // own: patches some 2.5 m along the wind by 9 m across that travel downwind at a breaking wave's pace (0.35 U, 2.5-7 m/s), with a
  // coarser field at 0.7 of that pace sheared through them so a breaker forms and dies in a few seconds; the compression and the
  // crest's height only lean it toward the crests (a third of their old weight). No gate in the near pass and the foam map any more
  // (the field is random itself); the far pass keeps its own.
  // capGate (09.11.2026, Jonas: «slike geometriske mønstre … ser helt jævlig ut»): the short waves are six regular trains, so every crest
  // of a group broke alike and the whitecaps lay in straight rows of dashes, row on row, seen from above. Now a crest breaks only where
  // a random field lets it: patches of 10-35 m (a quarter of its weight, so the whitecaps gather a little) and, most of it, a field of
  // 3 m along the wind (less than the crests' spacing) by 8 m across, which picks single crests at random, so neighbours seldom break
  // together. It covers 0.27 of the sea (measured over 820 x 860 m of the field); the threshold is set for the share W/G inside it, so
  // the cover is still Monahan's. G is the share it lets through with its soft edge, the area to the power 1.26 (sea3d's share with
  // FOAM.capAt was 0.71 of Monahan's with G set to the area, 8-25 m/s). From a near gale (W 3 %) to a storm (15 %) the gate opens up
  // (capSg lowers its threshold by up to 0.5): there every crest breaks, and W/G would pass its limit; capGe is the share it lets
  // through then, a quartic fitted to the measured area^1.26 (within 0.003).
  const wc5 = v => v.toFixed(5);
  // (capZ: the normal quantile of a share W <= 0.5, Abramowitz and Stegun 26.2.23, as the far pass's threshold has it too)
  const WCAPS = 'float capJ(float jxx,float jxz,float jtr,float jv){float jzz=jtr-jxx;return (jtr-jxx*jzz+jxz*jxz)*inversesqrt(jv);}' +
    'float capZ(float W){float zt=sqrt(-2.0*log(W));return zt-(2.515517+0.802853*zt+0.010328*zt*zt)/(1.0+1.432788*zt+0.189269*zt*zt+0.001308*zt*zt*zt);}' +
    'float capTh(float W){float zt=capZ(W);return ' + wc5(WCAP.th[0]) + '+' + wc5(WCAP.th[1]) + '*zt+(' + wc5(WCAP.th[2]) + ')*zt*zt;}' +
    'float capBr(vec2 cq,float t,float U,float mid,float fine){float c=clamp(0.35*U,2.5,7.0);float a=cq.x-c*t;return ns(vec2(a*0.4,cq.y*0.11)+vec2(1.7,4.2))*0.5+ns(vec2((cq.x-0.7*c*t)*0.16,cq.y*0.06)+vec2(8.3,2.6))*0.2+mix(0.5,ns(vec2(a*0.9,cq.y*1.1)+vec2(3.9,0.8)),mid)*0.18+mix(0.5,ns(vec2(a*2.8,cq.y*3.4)+vec2(t*0.8,1.7)),fine)*0.12;}' +
    'float capSg(float W){return smoothstep(0.03,0.15,W);}float capGe(float W){float s=capSg(W);return min(1.0,' + wc5(WCAP.G) + '+s*(0.8399+s*(2.3623+s*(-4.0139+s*1.6192))));}' +
    'float capGate(vec2 cq,float t,float W){float bn=ns(cq*vec2(0.02857,0.04545)+vec2(t*0.02+3.1,7.1))*0.25+ns(cq*vec2(0.0909,0.1111)+vec2(3.3-t*0.05,1.9))*0.15+ns(cq*vec2(0.35,0.125)+vec2(5.2+t*0.1,0.6))*0.6;float o=0.5*capSg(W);return smoothstep(0.54-o,0.66-o,bn);}' +
    // B3 (Bølgene, 12.11.2026): with the FFT tiles on, a crest breaks where the tiles' surface is compressed the most: the trace of the
    // horizontal displacement's derivative (tr, the first-order part of 1 - J, so the field is Gaussian and its share over a threshold
    // follows the normal quantile), in standard deviations of both tiles together, with a little of the crest's height (the long waves'
    // and the tiles') and the breakers' grain; capThF is its threshold for the share W, fitted as capTh was
    'float capFf(float z,float crest,float g){return z*' + wc5(WCAP.F.a) + '+crest*' + wc5(WCAP.F.c) + '+(g-0.5)*' + wc5(WCAP.F.g) + ';}' +
    'float capThF(float W){float zt=capZ(W);return uFftQ2.x+uFftQ2.y*zt+uFftQ2.z*zt*zt;}' +   // (fitted to the tiles each frame, hfftCapFit)
    'float capFv(float jn,float js,float crest,float g){return jn*' + wc5(WCAP.j) + '+js*' + wc5(WCAP.s) + '+crest*' + wc5(WCAP.c) + '+(g-0.5)*' + wc5(WCAP.g) + ';}';
  // The local sea (03b-sea.js) from the sea-state textures, n (32 x 32 over the near terrain) and w (128 x 128 over the whole map): R and G hold
  // the root of the fetch for the 10 degree sectors either side of the wind (blended by uSea2.z and .w), B how much of the ocean swell gets in.
  // uSea: wind-sea height per root-km of fetch (JONSWAP), WMO's open-sea height, the log of the fetch (km) where the sea is fully grown, the
  // open swell's height. uSea2: the overlap of the young and the grown wind-sea spectrum, the steepness, the sector blends. uLocal: the same
  // at the boat, for when there is no texture (NOSST: the far pass's vertices, and phones with no texture lookups in the vertex shader).
  // seaAt gives: the wind sea's height, the swell's height, how grown the sea is (0 young, 1 the open sea's spectrum), the root of the fetch.
  // The breaking sea (Ø9 F7, brvSet in 14-sea.js): a group the core's rule has on the water (03b-sea.js brottNear), its middle uBr.xy
  // (from the render origin) running along uBr.zw, s metres along now (uBr2.x), 1 / its length and 1 / its width (uBr2.yz), its height
  // over its life (uBr2.w, 0: none). Within it the carrier wave's group factor goes over to the gain that gives it the height (uBr3.x the
  // gain, uBr3.y which wave carries it: one of the long wind waves 0-3 or the swell's 11), so the shaders and seaH (grpAt) draw the same.
  const SEA_BR = 'uniform vec4 uBr;uniform vec4 uBr2;uniform vec4 uBr3;float brE(vec2 P){if(uBr2.w<=0.0)return 0.0;vec2 q=P-uBr.xy;float a=(dot(q,uBr.zw)-uBr2.x)*uBr2.y;float c=dot(q,vec2(-uBr.w,uBr.z))*uBr2.z;return uBr2.w*exp(-a*a-c*c);}';
  const BR_GR = (i, P) => i < 4 || i === 11 ? 'gr+=(uBr3.x-gr)*brE(' + P + ')*float(abs(uBr3.y-' + i + '.0)<0.5);' : '';
  const SEA_STATE = 'uniform vec4 uSea;uniform vec4 uSea2;uniform vec4 uSSN;uniform vec4 uSSW;uniform vec4 uLocal;uniform float uGp[13];uniform vec2 uSeaK;' + SEA_BR +
    '\n#ifdef NOSST\nvec4 seaAt(vec2 P){return uLocal;}\n#else\nuniform sampler2D uSSTn;uniform sampler2D uSSTw;' +
    'vec4 seaAt(vec2 P){vec2 un=(P-uSSN.xy)*uSSN.z;vec2 uw=(P-uSSW.xy)*uSSW.z;vec4 tw=texture2D(uSSTw,uw);vec4 tn=texture2D(uSSTn,un);float r=mix(tw.r,tw.g,uSea2.w);float sf=tw.b;' +
    'float e=uSSN.w*smoothstep(0.0,0.06,min(min(un.x,un.y),min(1.0-un.x,1.0-un.y)));r=mix(r,mix(tn.r,tn.g,uSea2.z),e);sf=mix(sf,tn.b,e);r*=24.495;' +
    'vec4 L=vec4(min(uSea.y,uSea.x*r),uSea.w*sf,clamp(2.0*log(max(r,1.0))/uSea.z,0.0,1.0),r);return uSSW.w>0.5?L:uLocal;}\n#endif\n' +
    // a wave's amplitude here (the wind sea between its young and its grown spectrum, or the swell), and the slow wave groups
    'float ampOf(vec4 a,vec4 b,vec4 S){float dv=S.z;return b.x>0.5?S.y*a.w:S.x*(dv*a.w+(1.0-dv)*b.w)*inversesqrt(max(1.0-2.0*dv*(1.0-dv)*(1.0-uSea2.x),0.05));}' +
    // The swell's groups: a gentle, regular rise and fall, running at the group velocity (half the phase speed: the time term is half
    // of the along term's 0.083. Until 12.11.2026 it was 0.5, six times the phase speed, so the groups of every train swept over the
    // sea at 65-260 km/h: «havet glitcher og flasher i 100kmt i stripete formasjoner», Jonas)
    'float grpOf(vec2 P,vec4 a,vec4 b,float gp){vec2 gd=vec2(a.y,-a.x);return 0.62+0.38*sin(dot(P,a.xy)*a.z*0.083+dot(P,gd)*a.z*0.041-b.y*uTime*0.0415+gp);}' +
    // The wind waves' groups (12.11.2026): a wind sea is short-crested, each crest a few wavelengths long and the next one staggered,
    // but a Gerstner train has straight crests without end, and ten of them drew ruled lines, a grid in the sun's glitter and rays
    // toward the sun (Jonas' videos). So each train's amplitude is a smooth field of its own with both signs and no mean: lobes some
    // five wavelengths along the train and two and a half along the crest, bent by each other so they never line up, travelling at
    // the group velocity. Where the sign turns, the crests on one side meet the troughs on the other, as crests do where they end.
    // It is the train spread over the directions and lengths next to its own. Its mean square is 0.457, as the swell's groups have.
    // (B4: the place and the time come in as the two offsets g per wave, wavePh in 14-sea.js); seaDisp and capAt in
    // 14-sea.js have the same on the CPU. Only sines of sums: the same in both stages and on the CPU, where a hash would not be.
    // (B4, 12.11.2026: the field's place and time come in as two offsets per wave, g, worked out on the CPU in doubles from the world's
    // clock, the shared anchor and the boat's own near-field offsets (wavePh), so every player has the same groups; the inner factors
    // are 0.5 so that both offsets can be folded modulo 4 pi)
    'float grpW(vec2 P,vec4 a,vec4 b,float fi,vec2 g){float u=0.09*(a.z*dot(P,a.xy)-0.5*b.y*uTime)+g.x;float v=0.19*a.z*dot(P,vec2(a.y,-a.x))+g.y;return 1.352*sin(u+1.3*sin(0.5*v+0.9*fi+1.1))*sin(v+1.2*sin(0.5*u+2.1*fi));}' +
    // Gerstner sharpness (Fysikk 4, F3, 07.11.2026; before, each wave's own Q = steep / (10 k a), the same in a young sea and a grown
    // one): one Q for all the wind waves here, so their summed compression sum(Q k a) never passes the limit, uSea2.y (near the cusp
    // in a young sea in a stiff wind) and 0.6 of it in a grown sea, which is rounder; uSeaK is sum(k w) of the grown and the young
    // spectrum (WV.KO, WV.KY, set in foamBind and foamStep; seaQ in 14-sea.js). The swell is long and round (0.3).
    'float qOf(vec4 S){float dv=S.z;float ka=S.x*(dv*uSeaK.x+(1.0-dv)*uSeaK.y)*inversesqrt(max(1.0-2.0*dv*(1.0-dv)*(1.0-uSea2.x),0.05));return min(uSea2.y*(1.0-0.4*dv)/(ka+1e-4),1.0);}';
  // ---------- the sea by the shore (Fysikk 4, F4, 09.11.2026) ----------
  // Inside the near terrain the bottom is known (the shoal texture, 17-draw.js groundStep, the game's own depthF on the near mesh's
  // square, 256 x 256): b the depth below chart datum (sqrt over 80 m), r and g the travel time from the shore (s, 16 bits over SHT_TMAX
  // in a high and a low byte; read at the four texel centres, where the value is exact, and interpolated here: a GPU may round what it
  // filters to 8 bits a channel, and the high byte then stepped by 4.7 s, a jump of radians in the surf's phase, stairs 23 m a tread
  // by Bleik's breakwater, 09.11.2026; the gradient from the same four), worked out from the shore outwards with the
  // shallow-water speed sqrt(g h) (a weighted distance transform), so its gradient is 1 / c and points away from land: the crests a
  // shore bends the waves into are the lines of equal travel time (Fermat; the rays meet the beach square on). shoalAt gives the water's
  // depth with the tide (uSurf.w), the travel time and the way to the shore n (-grad T, scaled by how sure it is: none far off, where
  // the time is not known, and at the texture's edge); deep water (78 m and over, or off the texture, or #shoal0) is vec4(200, 0, 0, 0),
  // where nothing below changes. No texture in the vertex shader under NOSST (the phones that cannot, 18-setup.js) or NOSHT (a GPU
  // with two texture units there, which keeps the sea state's two): deep there, and the CPU's seaH likewise (14-sea.js shoalVS).
  // The foam map's pass is NOSHT too: its whitecaps are the open sea's (shoaled there with no McCowan cap, they laid foam over the
  // shallows that the sea shader, which caps, did not draw; code review 09.11.2026).
  const SHT_TMAX = 1200;
  const SHOAL = 'uniform vec4 uSHR;uniform vec4 uSurf;' +
    '\n#if defined(NOSST) || defined(NOSHT)\nvec4 shoalAt(vec2 P){return vec4(200.0,0.0,0.0,0.0);}\n#else\nuniform sampler2D uSHT;' +
    '\nfloat shT(vec2 u){vec4 c=texture2D(uSHT,u);return (c.r*65280.0+c.g*255.0)*' + (SHT_TMAX / 65535).toFixed(8) + ';}' +
    '\nvec4 shoalAt(vec2 P){vec4 D=vec4(200.0,0.0,0.0,0.0);if(uSurf.z<0.5)return D;vec2 u=(P-uSHR.xy)*uSHR.z;float ef=smoothstep(0.0,0.06,min(min(u.x,u.y),min(1.0-u.x,1.0-u.y)));if(ef<=0.0)return D;' +
    'vec4 c=texture2D(uSHT,u);if(c.b>0.995)return D;float h=mix(200.0,max(c.b*c.b*80.0+uSurf.w,0.05),ef);if(h>=78.0)return D;' +
    'vec2 q=u/uSHR.w-0.5;vec2 i0=floor(q);vec2 f=q-i0;vec2 c0=(i0+0.5)*uSHR.w;float t00=shT(c0);float t10=shT(c0+vec2(uSHR.w,0.0));float t01=shT(c0+vec2(0.0,uSHR.w));float t11=shT(c0+vec2(uSHR.w));' +
    'float T=mix(mix(t00,t10,f.x),mix(t01,t11,f.x),f.y);vec2 g=vec2(mix(t10-t00,t11-t01,f.y),mix(t01-t00,t11-t10,f.x))*(uSHR.z/uSHR.w);float gm=length(g);' +
    'return vec4(h,T,gm>1e-5?-g/gm*smoothstep(0.01,0.03,gm)*ef:vec2(0.0));}\n#endif\n' +
    // A wave over that bottom: r = k_h / k, its wavenumber over the bottom against deep water by Eckart's (1952) approximation of
    // w^2 = g k tanh(k h), k_h = k / sqrt(tanh(k h)), within 5 % (it shortens the crests and steepens the slopes: the Gerstner shift
    // and the slopes are scaled by it, not the phase, which would jump over the depth's gradients; faded in below 78 m, where only the
    // longest swell feels it); G its height by linear theory, Ks = sqrt(cg0 / cg) = 1 / sqrt(tanh(x) (1 + 2x / sinh 2x)), x = k_h h,
    // which is Green's law (h^-1/4) in shallow water, taken where it raises the wave (the few per cent it dips by at middle depths
    // left out, so the open sea is as before), 2.5 at most (the breaking below caps it long before). The plan had Green's law from a
    // quarter of the length in, (L / 4h)^(1/4): that gave a 9 s swell 1.8 times its height over 3 m, where linear theory gives 1.19.
    // tr: the share of its energy that has turned into the surf: none until the depth is under 0.22 L (where the wave has lost some
    // 4 % of its speed; and none deeper than 70 m, so it is gone well before the shoal's 78 m: the open sea stands, sea3d), all of it
    // under 0.08 L, as far
    // as it runs in towards the shore (refraction turns a wave running along the shore in as well; one running out stays as it is).
    // (tr held to 1 and its root to 0 or more: |n| comes out at 1.0000001 now and then, and sqrt(1 - tr) was NaN in single pixels,
    // white dots all over the near sea, seen in the first pictures at Bleik 09.11.2026)
    '\nfloat thG(float x){return 1.0-2.0/(exp(2.0*min(x,8.0))+1.0);}' +
    // (a wave shorter than twice the depth, kh > pi, has Ks under 1, r under 1.002 and no share in the surf: as in deep water, and
    // skipped, so most short waves cost nothing by the shore; the near sea's GPU time by Bleik's beach was 37 % up without it)
    '\nvec3 shW(vec4 a,vec4 SH){float kh=a.z*SH.x;if(SH.x>=78.0||kh>3.1416)return vec3(1.0,1.0,0.0);kh=max(kh,1e-3);float r=inversesqrt(max(thG(kh),0.02));float x=kh*r;float e=exp(2.0*min(x,8.0));' +
    'float G=min(inversesqrt(max(thG(x)*(1.0+4.0*x/max(e-1.0/e,1e-4)),1e-3)),2.5);' +
    'float w=length(SH.zw);float tr=w>1e-4?(1.0-smoothstep(0.08,0.22,kh*0.15915))*(1.0-smoothstep(40.0,70.0,SH.x))*clamp(dot(a.xy,SH.zw)/w*1.4+0.42,0.0,1.0)*w:0.0;' +
    'return vec3(max(G,1.0),1.0+(r-1.0)*(1.0-smoothstep(55.0,78.0,SH.x)),min(tr,1.0));}' +
    // The surf: the energy the waves bring in, as one wave at the surf's frequency (uSurf.y, the swell's peak where there is swell,
    // else the wind sea's at the boat; 14-sea.js surfStep) whose crests are the lines of equal travel time, so it rolls in square to
    // the beach whichever way the sea outside runs; its phase is Gerstner's f = -(phase now + w T), so it runs down the travel time,
    // and its wavenumber is the bottom's for that frequency (k0 = w^2 / g, Eckart as above).
    '\nfloat surfK(float h){float k0=uSurf.y*uSurf.y/9.81;return k0*inversesqrt(max(thG(k0*h),0.02));}' +
    '\nfloat surfF(vec4 SH){return -uSurf.x-uSurf.y*SH.y;}';
  // The boat's own waves (Kelvin, the 19.47 degree wedge). uWk0: the stern (x, z) and the heading (x, z); uWk1: k0 = g / v^2 (the transverse
  // wavelength is 2 pi v^2 / g), the wake's height, the share of transverse waves (they fade as the hull starts to plane), how far back
  // it reaches; uWk2: the hull's length, the bow wave's height, half the beam, the Froude number; uWk3: the bow and stern waves breaking,
  // the share drawn as geometry (only waves long enough for the 4 m grid), on. s: metres behind the stern, q: metres to the side.
  // The Kelvin pattern by stationary phase (Jonas 04.11.2026: «jeg synes ikke det virker så bra»; before, straight transverse crests and
  // straight divergent crests at a fixed 35 degrees in a band along each arm, made apart, so they never built the cusps): at a point s
  // behind the source and q off the track, inside the wedge (s^2 > 8 q^2), two waves arrive, a transverse and a divergent one, their
  // directions theta from the course given by tan(theta) = (s -/+ sqrt(s^2 - 8 q^2)) / 4q, their phase k0 sec(theta) (s + q tan(theta)).
  // The crests curve as in the water, the transverse arcs bending back to meet the divergent ones, and along the cusp lines at 19.47
  // degrees the two merge and build up (cb, the cusp's r^-1/3 rise kept finite); outside it the pattern dies out. Transverse waves decay
  // as 1/sqrt(s), divergent as s^-1/3. The bow wave climbs the stem and runs aft along each side at 25 degrees.
  // The cusp lines lie at 19.47 degrees up to Fr about 0.55 and close in above it as 0.2 / Fr (Rabaud and Moisy 2013, alpha = 1 / (2 sqrt(2 pi) Fr)):
  // a planing hull's wake is a narrow V, some 9 degrees at Fr 1.25 (the reference video Jonas showed 04.11.2026). uWk2.w is Fr.
  // Both rise from nothing over the first 1.2 m behind the stern: starting at full height they made a step across the stern, drawn as a
  // white line on the water at the transom (feedback 08.10.2026).
  // The pattern follows the way the boat came (Jonas 29.10.2026: «Se på propellbølgene til båten slik at disse svinger på lik linje som
  // skummet bak båten»): uWkT the source's track behind it, seven points uWkS.x metres apart along it (the stern going ahead, the bow
  // going astern), and s, q are measured along that track and off it (the nearest of its pieces) instead of along a straight line;
  // the first piece reaches on forward (the bow wave), the last on back. uWkS.y 0: a straight line, as before. uWkS.z a clock
  // (s) and uWkS.w the sea's unrest (wakeProfile jitter, #461): the arms waver sideways by 0.4 m by the boat to 4 m (wkWarp, four sines along
  // the track that drift with the clock) and their height swells and fades along them, and breaks into crest pieces some 5-15 m long that
  // overlap en echelon (a chirped sine along s, shifted across q), so the cusp is no ruled line. Written out with fixed
  // indices (no loop over a uniform array: Adreno 642L, Direct3D 11).
  // The track found once per pixel (04.12.2026; the error log: 68 players on Windows in 30 days, «mellomsjø feilet (konteksten mistet)»).
  // Direct3D's HLSL compiler (d3dcompiler_47, under ANGLE in every browser on Windows) crashed the GPU process while the sea was linked
  // (0xC00000FD, stack overflow; with one return 0xC0000005) as soon as the fragment shader inlined wakeH, nested in its outer if and
  // inside main's own: the context lost on the middle sea and the full sea alike, and every Windows PC fell to the old level 1 with no
  // wake, foam or short waves. Found with tools/d3d/ on a Windows machine in Actions (Chrome, ANGLE on D3D11). So the wake is two parts:
  // wakeTrack, (s, q) along the track and off it with their gradients (the seven pieces as selects, no branch), and wakeHq, the height
  // from them with one return; the fragment shader finds the track once and takes the two offset points' (s, q) to first order (0.2 m
  // apart; the blend's own slope and a piece's edge are left out, q kept off the wrong side of the track with abs; their s0, q0 exact;
  // the same wake to the eye, wakeshot.py), three heights for the normal from one track instead of three. wakeH is the two at
  // once, for the vertex shader and the foam, where it linked as before.
  const WAKE_GLSL = 'uniform vec4 uWkD;uniform vec4 uWkE;uniform vec4 uWkF;uniform vec4 uWkG;uniform vec4 uWkH;uniform vec4 uWk0;uniform vec4 uWk1;uniform vec4 uWk2;uniform vec4 uWk3;uniform vec4 uWk4;uniform vec4 uWkT[4];uniform vec4 uWkS;uniform vec4 uWkR;uniform vec4 uWkB;float wkPx=0.0;float wkSq(float x){return x*x;}vec2 wkHull(vec2 r){float c=cos(uWkR.w);float n=sin(uWkR.w);vec2 hd=vec2(c*uWk0.z-n*uWk0.w,n*uWk0.z+c*uWk0.w);return vec2(-dot(r,hd),abs(r.x*hd.y-r.y*hd.x));}float wkWarp(float s){float m=uWkS.w*min(0.4+0.02*max(s,0.0),4.0);float t=uWkS.z;return m*(0.4*sin(0.071*s+0.35*t)+0.3*sin(0.173*s-0.6*t+1.7)+0.2*sin(0.41*s+1.1*t+0.4)+0.1*sin(0.97*s-1.7*t+2.2));}' +
    // her waterline in the sea's frame (14-sea.js restStep, wlOf): from her widest point, uWkH.z metres astern of her middle uWkD.xy
    // along her heading uWkF.xy, uWkG.x to the stem, .y to the stern, .z her half beam, each end hb ((1 - k)(1 - t^p)^q + k) as measured
    // on her model (uWkH.x the bow's p and q packed, p in twentieths and q / 2 as the fraction, .y the stern's; uWkG.w the ends' own widths
    // k, the bow's in hundredths and the stern's as the fraction). Returns how far P lies outside it (negative inside) and n, outwards
    'float wkRest(vec2 P,out vec2 n){vec2 f=uWkF.xy;vec2 r=P-uWkD.xy+f*uWkH.z;float a=dot(r,f);float cr=r.x*f.y-r.y*f.x;vec2 sd=vec2(-f.y,f.x)*(cr>0.0?-1.0:1.0);' +
    'bool fw=a>0.0;float hl=fw?uWkG.x:uWkG.y;float hb=uWkG.z;float t=clamp(abs(a)/hl,0.0,1.0);float k=fw?floor(uWkG.w)/100.0:fract(uWkG.w)/0.999;float hp=fw?uWkH.x:uWkH.y;float w=hb*((1.0-k)*pow(max(1.0-pow(t,floor(hp)/20.0),0.0),fract(hp)*2.0)+k);' +
    'float ey=abs(cr)-w;float ex=abs(a)-hl;float ox=max(ex,0.0);float oy=max(ey,0.0);n=normalize(f*sign(a)*ox+sd*(oy+1e-3));return ox+oy>0.0?length(vec2(ox,oy)):max(ex,ey);}' +
    'void wakeTrack(vec2 P,out vec4 SQ,out vec4 G){vec2 r=P-uWk0.xy;float s0=-dot(r,uWk0.zw);float cr=r.x*uWk0.w-r.y*uWk0.z;float q0=abs(cr);' +
    'vec2 gs0=-uWk0.zw;vec2 gq0=(cr<0.0?-1.0:1.0)*vec2(uWk0.w,-uWk0.z);float s=s0;float q=q0;vec2 gs=gs0;vec2 gq=gq0;float L=uWk2.x;' +
    'if(uWkS.y>0.5&&dot(r,r)<pow(uWk1.w+L+20.0,2.0)){float bd=1e9;' +
    '{vec2 A=uWk0.xy;vec2 B=uWkT[0].xy;vec2 ab=B-A;float l=max(length(ab),1e-3);float t=dot(P-A,ab)/(l*l);t=min(t,1.0);vec2 dv=P-A-ab*t;float d=length(dv);bool c=d<bd;bd=c?d:bd;s=c?0.0*uWkS.x+t*l:s;q=c?d:q;gs=c?ab/l:gs;gq=c?dv/max(d,1e-4):gq;}' +
    '{vec2 A=uWkT[0].xy;vec2 B=uWkT[0].zw;vec2 ab=B-A;float l=max(length(ab),1e-3);float t=dot(P-A,ab)/(l*l);t=clamp(t,0.0,1.0);vec2 dv=P-A-ab*t;float d=length(dv);bool c=d<bd;bd=c?d:bd;s=c?1.0*uWkS.x+t*l:s;q=c?d:q;gs=c?ab/l:gs;gq=c?dv/max(d,1e-4):gq;}' +
    '{vec2 A=uWkT[0].zw;vec2 B=uWkT[1].xy;vec2 ab=B-A;float l=max(length(ab),1e-3);float t=dot(P-A,ab)/(l*l);t=clamp(t,0.0,1.0);vec2 dv=P-A-ab*t;float d=length(dv);bool c=d<bd;bd=c?d:bd;s=c?2.0*uWkS.x+t*l:s;q=c?d:q;gs=c?ab/l:gs;gq=c?dv/max(d,1e-4):gq;}' +
    '{vec2 A=uWkT[1].xy;vec2 B=uWkT[1].zw;vec2 ab=B-A;float l=max(length(ab),1e-3);float t=dot(P-A,ab)/(l*l);t=clamp(t,0.0,1.0);vec2 dv=P-A-ab*t;float d=length(dv);bool c=d<bd;bd=c?d:bd;s=c?3.0*uWkS.x+t*l:s;q=c?d:q;gs=c?ab/l:gs;gq=c?dv/max(d,1e-4):gq;}' +
    '{vec2 A=uWkT[1].zw;vec2 B=uWkT[2].xy;vec2 ab=B-A;float l=max(length(ab),1e-3);float t=dot(P-A,ab)/(l*l);t=clamp(t,0.0,1.0);vec2 dv=P-A-ab*t;float d=length(dv);bool c=d<bd;bd=c?d:bd;s=c?4.0*uWkS.x+t*l:s;q=c?d:q;gs=c?ab/l:gs;gq=c?dv/max(d,1e-4):gq;}' +
    '{vec2 A=uWkT[2].xy;vec2 B=uWkT[2].zw;vec2 ab=B-A;float l=max(length(ab),1e-3);float t=dot(P-A,ab)/(l*l);t=clamp(t,0.0,1.0);vec2 dv=P-A-ab*t;float d=length(dv);bool c=d<bd;bd=c?d:bd;s=c?5.0*uWkS.x+t*l:s;q=c?d:q;gs=c?ab/l:gs;gq=c?dv/max(d,1e-4):gq;}' +
    '{vec2 A=uWkT[2].zw;vec2 B=uWkT[3].xy;vec2 ab=B-A;float l=max(length(ab),1e-3);float t=dot(P-A,ab)/(l*l);t=max(t,0.0);vec2 dv=P-A-ab*t;float d=length(dv);bool c=d<bd;bd=c?d:bd;s=c?6.0*uWkS.x+t*l:s;q=c?d:q;gs=c?ab/l:gs;gq=c?dv/max(d,1e-4):gq;}' +
    '}' +
    // SQ.zw: the hull's own frame (her heading, the course turned by uWkR.w), where the bow wave and the planing wings lie; the
    // course's frame put them beside the hull in a turn, a ghost line by the bow (Magnus 09.12.2026)
    // (09.12.2026: in a turn (kt, from the drift uWk4.y) the track takes over from the stern to 0.6 lengths aft, not from half a
    // length to two: the straight frame made the screw's wash shoot straight back in a turn, Magnus; on a straight run the old
    // blend stands, as the track frame from the stern thinned the white behind her (round 27, not understood; A/B in round 27b))
    // by the hull the pattern lies in her own frame (her heading now), going over to the track from half a length to two lengths
    // and 10 m astern (Jonas 04.11.2026: in a turn the V sat off to the side of the boat: the stern swings out, and the track's first
    // piece, which the bow wave was carried forward along, pointed elsewhere than her bow)
    'float kt=smoothstep(0.05,0.3,abs(uWk4.y));float wb=smoothstep(mix(0.5*L,0.0,kt),mix(2.0*L+10.0,0.6*L+3.0,kt),s0);SQ=vec4(mix(s0,s,wb),mix(q0,q,wb),wkHull(r));G=vec4(mix(gs0,gs,wb),mix(gq0,gq,wb));}' +
    // (the pattern is reckoned only within a reach of the hull, and it fades out over the last 3 m of that reach: cut off hard, the
    // little height left at the edge drew as a faint line beside the hull and across the bow once the slopes were steepened, Magnus
    // 09.12.2026, «ghosting»)
    'float wakeHq(vec4 SQ,float bow){float s=SQ.x;float q=SQ.y;float s0=SQ.z;float q0=SQ.w;float L=uWk2.x;float h=0.0;' +
    'if(!(s0<-L-5.0||s>uWk1.w||q-4.0>max(s,0.0)*0.42+L*0.6+7.0)){q=max(SQ.y+wkWarp(SQ.x),0.0);' +
    'if(s>0.0){float far=1.0-smoothstep(uWk1.w*0.55,uWk1.w,s);float a=uWk1.y*(1.0-0.7*uWkR.z)*far*smoothstep(0.0,1.2,s)*(1.0-0.6*uWkS.w*(0.5+0.3*sin(0.047*s+2.0*sin(0.019*s)-0.2*uWkS.z)+0.2*sin(0.23*s+0.7*uWkS.z+1.1)))*mix(1.0,0.25+0.75*smoothstep(-0.2,0.6,sin(0.55*s+2.5*sin(0.12*s)+0.9*sin(0.31*q)-0.4*uWkS.z)),uWkS.w);' +
    'float qn=q*0.3536/min(0.3536,tan(0.2/max(uWk2.w,0.2)));float d2=s*s-8.0*qn*qn;float sq=sqrt(max(d2,0.0));float qq=max(qn,1e-3);' +
    'float tt=(s-sq)/(4.0*qq);float td=(s+sq)/(4.0*qq);float pt=uWk1.x*sqrt(1.0+tt*tt)*(s+qn*tt);float pd=uWk1.x*sqrt(1.0+td*td)*(s+qn*td);' +
    'float cb=pow(s*s/(max(d2,0.0)+0.8*s*s),0.25);float ow=d2<0.0?exp(d2/(0.35*s*s+30.0)):1.0;' +
    'float pw=max(wkPx,1e-6);float ft=smoothstep(2.5,8.0,6.2832/(uWk1.x*(1.0+tt*tt)*pw));float fd=smoothstep(2.5,8.0,6.2832/(uWk1.x*(1.0+td*td)*pw));' +
    'h+=uWk1.z*a*inversesqrt(1.0+s/L)*cos(pt)*cb*ow*0.6*ft;' +
    // (and the bow's own diverging waves, one length ahead, on a long hull at speed (uWkB.x, wakeProfile bowSys; Magnus' Figure 5, 09.12.2026))
    'h+=a*pow(1.0+s/L,-0.333)*cos(pd)*cb*ow*(1.0-smoothstep(0.9,1.3,td))*0.5*fd;float sb=s+L;float d2b=sb*sb-8.0*qn*qn;float sqb=sqrt(max(d2b,0.0));float tdb=(sb+sqb)/(4.0*qq);float pdb=uWk1.x*sqrt(1.0+tdb*tdb)*(sb+qn*tdb)+1.3;float cbb=pow(sb*sb/(max(d2b,0.0)+0.8*sb*sb),0.25);float owb=d2b<0.0?exp(d2b/(0.35*sb*sb+30.0)):1.0;float fdb=smoothstep(2.5,8.0,6.2832/(uWk1.x*(1.0+tdb*tdb)*pw));h+=uWkB.x*0.6*a*pow(1.0+sb/L,-0.333)*cos(pdb)*cbb*owb*(1.0-smoothstep(0.9,1.3,tdb))*0.5*fdb;}if(bow>0.5){float u=s0+L;if(u>-0.5&&u<L*1.5){float lw=0.2+max(u,0.0)*0.466;' +
    'h+=uWk2.y*exp(-wkSq((q0-lw)/(0.35+max(u,0.0)*0.06)))*exp(-max(u,0.0)/(0.6*L))*smoothstep(-0.5,0.3,u);}}float qg=max(s,0.0)*0.42+L*0.6+7.0;h*=(1.0-smoothstep(qg-3.0,qg,q))*smoothstep(-L-5.0,-L-2.0,s0);}return h;}' +
    'float wakeH(vec2 P,float bow){vec4 SQ;vec4 G;wakeTrack(P,SQ,G);return uWk3.w<0.5?0.0:wakeHq(SQ,bow);}';
  // 13 waves: 0-9 the wind sea (longest first), 10-12 the swell. The loops over them are written out with fixed indices, here and in the
  // fragment shader: a phone's driver (Adreno 642L) and Direct3D 11's compiler would link no sea program, and the vertex shader alone
  // failed with no word why (05.10.2026); it was the only one in the game indexing uniform arrays in a loop. The waves are the same.
  // lite: the four longest wind waves and the swell, with no wake in the geometry, the last try before the flat sea.
  // The fine patch round the boat (12.11.2026, Jonas: «0,7 m bølger, kraftig rulling, men båten har ingen bevegelse»): the 4 m grid (2 m
  // on ultra) smoothed away the waves under 10-20 m, those that roll a small boat, so she floated on a sea all but flat in shape. A
  // second patch 64 m across in 2/3 m cells (PIN, 14-sea.js) is drawn round her with the same shader: uInner = (its cell, where it
  // begins to blend, where it is the grid's own, both from the boat at uInB, the FFT tile's level for its cell); cl is the cell at this corner, fl how far it has
  // blended to the grid's, so the outer patch (a hole one cell short of it) and the fine one meet in the same surface. The boat's own
  // waves keep the grid's (uWk3.z): their stationary-phase pattern draws its crests ever closer by the track and the cusp, and on the
  // fine cells it folded into sharp creases; as before, the short ones are light only.
  // The near field (Jonas 19.10.2026, the balance between the game's 6x clock and the sea's real time): the short wind waves (4-9,
  // 6-28 m) and the ripples ride with the boat at 5/6 of her speed over the ground (nfStep), so the water passes the hull at her real
  // speed through it; the long waves (0-3) and the swell too away from land (09.11.2026), and in the world within 0.4 km of the shore.
  // The frame shift is a phase offset per wave (uNFp, and uNFg for its group); the ripples and the crests' grain take the shifted
  // position P-uNFD. The foam that lies in the water (the wake's, the whitecaps', the streaks) stays in the world (Jonas 09.11.2026).
  const SEA_VS_WAVE = (i, F) => '\n{vec4 a=uWa[' + i + '];vec4 b=uWb[' + i + '];float att=smoothstep(2.5,5.0,6.2832/(a.z*cl));float am=ampOf(a,b,S);float Q=b.x>0.5?0.3:Qw;vec3 sg=shW(a,SH);float gr=' + (i < 10 ? 'grpW(wxz,a,b,' + i + '.0,vec2(uGp[' + i + '],uNFg[' + i + ']))' : 'grpOf(wxz,a,b,uGp[' + i + ']-uNFg[' + i + '])') + ';' + BR_GR(i, 'wxz') + 'float e2=am*am*sg.x*sg.x*gr*gr;Et+=e2*(1.0-b.x);Eu+=e2*b.x;Es+=e2*sg.z;am*=sg.x*sqrt(max(1.0-sg.z,0.0));' + (F ? 'fe2+=am*am;am*=1.0-uFvP.z;' : '') + 'am*=gr*att;' +
    'float f=a.z*dot(a.xy,wxz)-b.y*uTime+b.z-uNFp[' + i + '];float c=cos(f);d.x+=Q*sg.y*am*a.x*c;d.z+=Q*sg.y*am*a.y*c;d.y+=am*sin(f);}';
  // after the waves, by the shore (F4): the surf wave from the energy they brought in, and the whole capped where it would pass
  // McCowan's limit (the crests cut: what breaks has gone into foam)
  const SEA_VS_SURF = '\n{float cap=min(1.0,0.78*SH.x/max(2.83*sqrt(Et+Eu),1e-4));if(Es>1e-8&&uSurf.y>0.0){float As=sqrt(Es);float ks=surfK(SH.x);float f=surfF(SH);vec2 n=SH.zw/length(SH.zw);float att=smoothstep(2.5,5.0,6.2832/(ks*cl));float Qs=min(0.6,0.6/(ks*As+1e-4));float c=cos(f);' +
    'd.x+=Qs*As*att*n.x*c;d.z+=Qs*As*att*n.y*c;d.y+=As*att*sin(f);}d*=cap;}';
  // B2 (Bølgene, 12.11.2026): waves 4-9's shape from the first FFT tile (14b-fft.js), where the vertex shader can read textures (not
  // NOSST: the phone keeps the Gerstner shape). The displacement and height at the mip level whose texel is a grid cell (uFvO.z), scaled
  // to the sea here as the fragment shader scales the light (fe2 / A0), the crest sharpened as the waves are (x - Q D, Q held under the
  // tile's limit). uFv*: the vertex stage's own names (the phone that would link no sea had trouble with uniforms shared by both stages).
  const FFT_VS_U = '\n#if !defined(NOSST) && !defined(NOFFT)\nuniform highp sampler2D uFftD;uniform vec4 uFvO;uniform vec4 uFvP;uniform vec4 uFvQ;\n#else\nconst vec4 uFvP=vec4(0.0);\n#endif\n';
  // A bad displacement loses every triangle sharing this vertex (Tunstad). Test the raw tile before scaling:
  // Hs = 1 here, so 4 is 16 standard deviations of the full spectrum. On a bad read keep the long waves.
  const FFT_VS = '\n#if !defined(NOSST) && !defined(NOFFT)\nif(uFvP.z>0.5){vec4 D=texture2DLod(uFftD,(wxz-uNFD-uFvO.xy)*uFvP.x,mix(uInner.w,uFvO.z,fl));' +
    'if(all(lessThan(abs(D.xyz),vec3(4.0)))){float fs=sqrt(fe2/uFvP.w);float lam=min(Qw,0.27/max(fs*uFvQ.z,1e-4));d.x-=lam*fs*D.x;d.z-=lam*fs*D.y;d.y+=fs*D.z;}}\n#endif\n';
  const seaVS = lite => 'precision highp float;attribute vec2 aXZ;uniform mat4 uVP;uniform vec2 uOrigin;uniform vec3 uOriginRel;uniform float uTime;uniform float uHalf;uniform float uFlat;uniform vec2 uScale;uniform float uCell;uniform vec4 uInner;uniform vec2 uInB;' +
    'uniform vec4 uWa[13];uniform vec4 uWb[13];uniform float uNFp[13];uniform float uNFg[13];uniform vec2 uNFD;varying vec3 vW;varying vec2 vXZ;' + SEA_STATE + SHOAL + (lite ? '' : WAKE_GLSL + FFT_VS_U) +
    'void main(){vec2 lxz=aXZ*uScale;vec2 wxz=uOrigin+lxz;vec3 d=vec3(0.0);float cl=uCell;float fl=1.0;if(uInner.x>0.0){fl=smoothstep(uInner.y,uInner.z,max(abs(lxz.x-uInB.x),abs(lxz.y-uInB.y)));cl=mix(uInner.x,uCell,fl);}' +
    'if(uFlat<0.5){float fade=1.0-smoothstep(0.6,1.0,max(abs(aXZ.x),abs(aXZ.y))/uHalf);vec4 S=seaAt(wxz);float Qw=qOf(S);vec4 SH=shoalAt(wxz);float Et=0.0;float Eu=0.0;float Es=0.0;float fe2=0.0;' +
    (lite ? [0, 1, 2, 3, 10, 11, 12] : [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]).map(i => SEA_VS_WAVE(i, !lite && i >= 4 && i < 10)).join('') + (lite ? '' : FFT_VS) + SEA_VS_SURF + 'd*=fade;' + (lite ? '' : 'd.y+=wakeH(wxz,0.0)*uWk3.z;') + '}' +
    'vec3 rel=uOriginRel+vec3(lxz.x,0.0,lxz.y)+d;vW=rel;vXZ=wxz;gl_Position=uVP*vec4(rel,1.0);}';
  const SEA_VS = seaVS(false), SEA_VS_LITE = seaVS(true);
  // one wave's slope, height and lost roughness in the fragment shader (W: whether it counts for the wind sea's crests)
  // (W: also the three sums of the Jacobian of the horizontal shift, for the whitecaps, F3: jxx, jxz and the trace jtr, with the
  // variance of the compression jv, as sa is the crest's; and the short waves' own compression jsc, 4-9, with its variance jsv)
  const SEA_WAVE = (W, i, F) => '\n{vec4 a=uWa[' + i + '];vec4 b=uWb[' + i + '];float att=smoothstep(2.0,7.0,6.2832/(a.z*px));float am=ampOf(a,b,S);float gr=' + (i < 10 ? 'grpW(P,a,b,' + i + '.0,vec2(uGp[' + i + '],uNFg[' + i + ']))' : 'grpOf(P,a,b,uGp[' + i + ']-uNFg[' + i + '])') + ';' + BR_GR(i, 'P') + 'float Q=b.x>0.5?0.3:Qw;vec3 sg=shW(a,SH);float e2=am*am*sg.x*sg.x*gr*gr;Et+=e2*(1.0-b.x);Eu+=e2*b.x;Es+=e2*sg.z;am*=sg.x*sqrt(max(1.0-sg.z,0.0));' + (F && i >= 4 ? 'fe2+=am*am;' : '') +
    'float f=a.z*dot(a.xy,P)-b.y*uTime+b.z-uNFp[' + i + '];float c=cos(f);float s=sin(f);float wa=a.z*sg.y*am*gr;' + (F && i >= 4 ? 'float wn=wa*(1.0-uFftP.z);' : 'float wn=wa;') + 'N.x-=a.x*wn*c*att;N.z-=a.y*wn*c*att;N.y-=Q*wn*s*att;lost+=wn*wn*(1.0-att);' +
    (W ? 'y+=am*gr*s*att;sa+=am*am*0.228;float jw=Q*wa*s*att;jxx+=jw*a.x*a.x;jxz+=jw*a.x*a.y;jtr+=jw;float qk=Q*a.z*sg.y*am*att;jv+=qk*qk*0.228;' + (i >= 4 ? 'jsc+=jw;jsv+=qk*qk*0.228;' : '') : '') + '}';
  // The fragment shader reads the waves from copies of its own (uFWa, uFWb, uFGp): the same uniform array in both stages is the only
  // thing the sea has that no other program has, and the one guess left for the phone that would link none of its variants
  // (Adreno 642L, 05.10.2026). drawSea sets both.
  const SEAF = f => f.replace(/\buWa\b/g, 'uFWa').replace(/\buWb\b/g, 'uFWb').replace(/\buGp\b/g, 'uFGp').replace(/\buNFp\b/g, 'uFNFp').replace(/\buNFg\b/g, 'uFNFg');
  // ---------- the foam map (Fysikk 4, F1): the foam the boat and the sea leave in the water ----------
  // One texture that follows the boat in the near field's frame (Pb = P - uNFD, the water the short sea and the foam's mottle ride
  // in): each texel holds the wake's foam (amount, birth times the amount) in r and g and the whitecaps' in b and a; the birth is kept
  // times the amount so the sea shader's bilinear read of a thin trail never mixes a birth with an empty neighbour's zero. The map is only
  // ever copied, texel for texel, by the whole texels the window has moved (foamStep), so nothing blurs and 8 bits hold it; the age
  // is reckoned when it is drawn, and the foam fades as exp(-age / tau). A birth is a share of a window from the map's t0 (the wake's
  // and the caps' each their own, uFoamT and uFoamTc); when a window rolls (uRebase, 128/255 of it, so a birth stays a whole texel
  // value) the foam born before the new t0 is dropped. Foam is made here, a frame at a time, where it is made in the water: the wash
  // along the hull and the bow wave (the hull swept along the way she came since the last frame, so a slow frame leaves no gap), the
  // water the transom leaves and the screw churns, the stern wave breaking along the Kelvin arms (wakeH, as the sea shader breaks it)
  // and the whitecaps the sea shader sets (the same crest, noise and threshold).
  // The fetch the wind has had over the water just here (Jonas 29.10.2026: white blobs of whitecaps inside a harbour): the sea state
  // knows the fetch on a grid of some 190 m, so a basin behind a breakwater took the open sea's. Six looks upwind in the shore texture
  // (30-960 m, the first land ends it) give the root of the fetch (km) where the shore is in; the lesser of the two is the fetch.
  // P is in the frame uLRect is given in: the sea shader's is from the eye (drawSea), so it passes vW.xz; the foam map's from the render
  // origin (foamStep), so it passes its P. (Until F4, 09.11.2026, the sea shader passed P, which is from the render origin, held to
  // 4096 m and up to 40 km off the eye: its looks upwind fell kilometres away, off the texture or on land somewhere else.)
  const FETCHG = 'float fetchW(vec2 P,vec2 up,float sw){if(uLSOn<0.5)return sw;float f=-1.0;' +
    [30, 60, 120, 240, 480, 960].map(d => '{vec2 lu=(P+up*' + d.toFixed(1) + '-uLRect.xy)*uLRect.zw;if(f<0.0){if(lu.x<0.0||lu.y<0.0||lu.x>1.0||lu.y>1.0)f=9.0;else if(texture2D(uLandS,lu).r*8.0-4.0>uTideL)f=' + (d / 1000).toFixed(3) + ';}}').join('') +
    'return f<0.0||f>8.0?sw:min(sw,sqrt(f));}';
  // How much of the swell gets in just here (F4, Jonas 29.10.2026: white blobs of surf inside Bleik's harbour): the sea state knows the
  // swell on its 190 m grid, so a basin behind a breakwater had the open sea's. Four looks up-swell in the shore texture (40-360 m):
  // land there shelters it, the more the nearer (what comes round a breakwater's head by diffraction is the rest).
  const SWELLG = 'float swellW(vec2 P,vec2 up){if(uLSOn<0.5)return 1.0;float f=1.0;' +
    [40, 90, 180, 360].map(d => '{vec2 lu=(P+up*' + d.toFixed(1) + '-uLRect.xy)*uLRect.zw;if(lu.x>0.0&&lu.y>0.0&&lu.x<1.0&&lu.y<1.0&&texture2D(uLandS,lu).r*8.0-4.0>uTideL)f=min(f,' + (0.15 + 0.85 * d / 400).toFixed(3) + ');}').join('') +
    'return f;}';
  // The surf breaking (McCowan 1894: a wave breaks when its height is 0.78 of the depth): Hl the height that reaches here (Et and Eu
  // carry the wave groups as drawn, mean square 0.457, so 4.19 = 2.83 / 0.676 gives the sea's own height; the wind
  // sea's by the fetch just here, fw, and the swell's by the shelter, sb), against the depth dep; foam on the crest and the face ahead
  // of it where it breaks, and the white water of the broken waves inside the break (the bores, from the limit, all of it at 1.6 times
  // it: the surf zone off a beach is mostly white from the break in). g: the grain; v: a slow noise of some 55 m that the height
  // breaks by (the highest waves of a group break first, and the edge of the breaking was a straight line along the shoal texture's
  // 23 m cells over a flat, Bleik 09.11.2026). It starts at 0.7 of the limit for Hs (Hs / h 0.55: the highest waves, some 1.7 Hs,
  // are then near 0.78 h); from 0.55, the sea broke over 7-8 m of water off Bleik in 2.8 m, a white field 40 m wide.
  // Drawn by the sea shader alone: laid in the foam map's whitecap channel too, it came out in blocks with straight edges as that
  // channel shifts by whole texels and starts afresh (Bleik's harbour 09.11.2026), and the pass summed 13 waves in every texel by land.
  const SURFF = 'float surfFoam(vec4 SH,float Et,float Eu,float Es,float dep,float fw,float sb,float g,float v){if(dep<=0.0)return 0.0;float Hl=4.19*sqrt(Et*fw*fw+Eu*sb*sb);float rho=Hl/(0.78*max(dep,0.05))*(0.85+0.3*v);float brk=smoothstep(0.7,1.0,rho);if(brk<=0.0)return 0.0;' +
    'float cw=0.5;if(Es>1e-7)cw=smoothstep(0.45,0.95,sin(surfF(SH)-0.35));return brk*smoothstep(0.0,0.1,dep)*max(cw*(0.8+0.6*(g-0.5)),smoothstep(0.95,1.6,rho)*(0.5+0.5*g));}';
  // the foam a hull makes this frame, shared by the foam map's pass (your boat) and the other boats' pass (NPCF_FS, 04.11.2026)
  // (pow(x, 2.0) is undefined in GLSL for x < 0: Adreno gives NaN, which the other boats' pass wrote straight into the map as white
  // squares over their way, 04.11.2026; the squares that may go negative are hfSq)
  const HULLFOAM = 'float hfSq(float x){return x*x;}' +
    'float hullWh(float a,vec4 H){float hb=H.y;if(a>0.0){float t=clamp(a/H.z,0.0,1.0);return hb*sqrt(max(1.0-pow(t,2.6),0.0));}float t=clamp(-a/H.w,0.0,1.0);return hb*(1.0-0.25*t*t);}' +
    // the foam a hull makes this frame where she is in the water (yours and, from 04.11.2026, the nearest boats of the fleet, foamStep):
    // FB the way she came since the last frame (from, to), FH her heading then and now, H as uHull (length, half beam, stem and transom
    // from her origin), V her speed through the water (m/s), Froude number and whether she can plane
    'float hullFoam(vec2 Mg,vec2 Pb,vec4 FB,vec4 FH,vec4 H,vec3 V){float iw=0.0;' +
    // the hull swept along the way she came this frame: the nearest point of that way, with her heading there
    'vec2 B0=FB.xy;vec2 B1=FB.zw;vec2 dB=B1-B0;float l2=max(dot(dB,dB),1e-4);float tt=clamp(dot(Mg-B0,dB)/l2,0.0,1.0);vec2 C=mix(B0,B1,tt);vec2 f=normalize(mix(FH.xy,FH.zw,tt));vec2 rt=vec2(-f.y,f.x);' +
    'vec2 r=Mg-C;if(dot(r,r)>pow(2.0*H.w+H.z+9.0*H.y+12.0,2.0))return 0.0;float a=dot(r,f);float q=abs(dot(r,rt));float v=V.x;float Fr=V.y;float pl=V.z;float w=hullWh(a,H);float st=-H.w;float bo=H.z;' +
    // (#461, Magnus' Figure 5: the band is thrown out with the beam as the bow wave breaks (bb). The smooth strip along the hull is
    // drawn in the sea's normals only (stp): a gap in this foam, even by the fore body alone, left dark lanes in the trail, round 31)
    // the wash along the side: a band outside the hull from the stem aft, widening aft as the bow wave runs out, thickest where the bow
    // wave breaks on the shoulder; a planing hull throws it further out; the water under the after body is churned too
    'float clump=0.6+0.4*ns(Pb*0.55+vec2(2.0,5.0));' +
    // how far she is up on the plane (pf: a planing hull from Fr 0.6 to 1.2; a displacement hull never) and how dry the transom runs
    // (tv: the water leaves the transom clean from Fr 0.45, any hull). On the plane the forebody is out of the water: the wash starts at
    // the spray root ar, 6 % of the length aft of the stem at rest and 40 % on the plane (the reference video, 04.11.2026)
    'float pf=pl*smoothstep(0.6,1.2,Fr);float ph=pl*smoothstep(0.45,0.8,Fr);float tv=smoothstep(0.45,0.9,Fr);float Lh=bo-st;float hb=H.y;float ar=bo-Lh*mix(0.06,0.4,pf);float dry=1.0-pf*smoothstep(ar-0.5,ar+1.0,a);' +
    'if(a>st-1.0&&a<bo+1.5){float al=clamp((bo-a)/(bo-st),0.0,1.0);float pw=ph*(1.0-0.8*pf);float bb=smoothstep(0.2,0.4,Fr)*(1.0-0.7*pf);float wo=w+0.15+al*(0.3+0.06*v+pw*(0.4+0.08*v))+al*hb*0.9*bb;float wd=0.35+0.03*v+al*0.4+pw*0.4+al*hb*0.7*bb;' +
    'float band=exp(-pow(max(q-wo,0.0)/wd,2.0));float str=smoothstep(1.2,3.5,v)*(0.5+0.5*smoothstep(0.0,0.3,al))*(1.0-0.3*smoothstep(0.6,1.0,al));' +
    'float inside=step(q,w)*smoothstep(0.0,0.4,al)*mix(0.3,0.5,ph)*(1.0-0.8*tv);iw=max(iw,max(band*str,inside)*clump*dry);}' +
    // the spray sheet on the plane: from the root the chine and the spray rails throw it flat out to both sides (the sheet in the air is
    // drawEffects' spray); it lands about a beam out from the hull, so the water keeps two white wings with darker water between them and
    // the wash behind the transom (the reference video). Laid where the sheet has reached its landing line, ragged at the edge
    'if(pf>0.01&&a<ar&&a>st-Lh){float d=ar-a;float qw=(hullWh(ar,H)+hb*(0.9+0.03*v))*(0.85+0.3*ns(Pb*0.3+vec2(7.0,3.0)));float ql=hullWh(ar,H)+0.3+d*0.32;' +
    'float wing=exp(-hfSq((q-qw)/(0.3*hb+0.3)))*smoothstep(qw*0.7,qw,ql);' +
    'iw=max(iw,wing*pf*smoothstep(3.0,8.0,v)*(0.7+0.3*ns(Pb*1.3+vec2(1.0,6.0)))*clump);}' +
    // (#461 judge, 09.12.2026: at the hump (Fr 0.38) a planing hull drew the planing wash already, and on the plane the transom's band
    // buried the streak; ph and the pf terms below)
    // the water the transom leaves and the screw churns: a band behind the stern, a beam wide, going on with her way; a displacement
    // hull with her transom wet (tv 0, no planing) entrains less air than one with it dry, so her band is thinner and fades sooner (kyst15
    // at 10 knots left an even white field some hundreds of metres long, 04.11.2026)
    // A dry transom (tv) leaves a hollow behind it that the water closes from both sides: a dark channel down the middle between the
    // white of the transom's corners and the screws, which closes into a white rooster tail some 3 beams aft (lc)
    'if(a<st+0.5&&a>st-6.0-tv*hb*5.0){float back=st+0.5-a;float lc=tv*hb*(3.0+0.1*v);float ch=tv*(1.0-smoothstep(lc*0.7,lc,back))*(1.0-smoothstep(hb*0.25,hb*0.6,q));' +
    'float rst=max(tv*exp(-hfSq((back-lc)/(0.8+0.3*hb)))*(1.0-smoothstep(hb*0.3,hb*0.9,q)),tv*smoothstep(lc*0.6,lc,back)*(1.0-smoothstep(hb*0.1,hb*0.3,q)));float wb=(hullWh(st,H)+0.15+0.3+0.1*v*(1.0-0.6*pf)+ph*(1.0-0.8*pf)*(0.4+0.08*v))*(1.0+0.03*back)*(0.85+0.3*ns(Pb*0.45+vec2(4.0,9.0)));float band=1.0-smoothstep(wb*0.75,wb*1.1,q);float core=1.0-smoothstep(wb*0.2,wb*0.5,q);iw=max(iw,max((mix(0.45,0.7,max(tv,ph))*(1.0-0.85*pf)*band+mix(0.3,0.55,tv)*(1.0-0.5*pf)*core)*(1.0-0.85*ch),rst)*clump*smoothstep(1.0,3.0,v)*(0.5+0.5*smoothstep(0.25,0.9,Fr)));}' +
    'return iw;}' +
    // 5.20x (13.11.2026, Jonas: «Mer baugskum i fart»): the sea stands in the world and she crosses it at the game's rate, six times her
    // speed through the water, with a bow wave reckoned for that speed alone (and all but none on the plane). The foam at the bow as the
    // eye expects it at the speed the water passes: a band thrown off both sides from where the hull meets the water (the stem; the spray
    // root on the plane), widening aft over the first four tenths of her length. g: how much, from her speed over the screen (foamStep)
    'float bowFoam(vec2 Mg,vec2 Pb,vec4 FB,vec4 FH,vec4 H,vec3 V,float g){if(g<0.01)return 0.0;vec2 B0=FB.xy;vec2 B1=FB.zw;vec2 dB=B1-B0;float l2=max(dot(dB,dB),1e-4);float tt=clamp(dot(Mg-B0,dB)/l2,0.0,1.0);vec2 C=mix(B0,B1,tt);vec2 f=normalize(mix(FH.xy,FH.zw,tt));vec2 rt=vec2(-f.y,f.x);' +
    'vec2 r=Mg-C;float a=dot(r,f);float q=abs(dot(r,rt));float Lh=H.z+H.w;float pf=V.z*smoothstep(0.6,1.2,V.y);float ro=H.z-Lh*0.3*pf;float al=(ro-a)/Lh;if(al<-0.06||al>0.45)return 0.0;' +
    'float w=hullWh(min(a,H.z),H);float wo=w+0.1+max(al,0.0)*0.7*H.y;float wd=0.15+max(al,0.0)*0.5*H.y;float band=exp(-hfSq((q-wo)/wd))+step(q,wo)*smoothstep(-0.06,0.0,al)*(1.0-smoothstep(0.0,0.12,al));' +
    'return min(band,1.0)*g*smoothstep(-0.06,0.02,al)*(1.0-smoothstep(0.15,0.4,al))*(0.55+0.45*ns(Pb*0.9+vec2(6.0,1.0)));}';
  // B6 (12.11.2026, Jonas' video: the flecks of foam in a lattice): the short tile read twice, turned +-HFFT.mix.rot about the world's
  // origin and the second shifted (uF2r, fftBind), its slopes turned back, summed over sqrt 2 so its variance is kept; bi: the mip bias.
  // q: the place from the render origin (P, not P - uNFD: the reads' offsets are their own, NF.OA and NF.OB)
  const FFT_T2 = (() => { const c = Math.cos(HFFT.mix.rot).toFixed(8), s = Math.abs(Math.sin(HFFT.mix.rot)).toFixed(8);   // (8 places: the reads' turn as the CPU has it; rot > 0)
    return '\n#ifndef NOFFT\nvec4 fftT2(vec2 q,float bi){vec2 a=vec2(' + c + '*q.x-' + s + '*q.y,' + s + '*q.x+' + c + '*q.y)*uFftP.y+uF2r.xy;vec2 b=vec2(' + c + '*q.x+' + s + '*q.y,' + c + '*q.y-' + s + '*q.x)*uFftP.y+uF2r.zw;' +
      'vec4 A=texture2D(uFft2,a,bi);vec4 B=texture2D(uFft2,b,bi);A.xy=vec2(' + c + '*A.x+' + s + '*A.y,' + c + '*A.y-' + s + '*A.x);B.xy=vec2(' + c + '*B.x-' + s + '*B.y,' + s + '*B.x+' + c + '*B.y);return (A+B)*0.70711;}\n#endif\n'; })();
  const FOAM_VS = 'attribute vec2 aXZ;varying vec2 vUV;void main(){vUV=aXZ*0.5+0.5;gl_Position=vec4(aXZ,0.0,1.0);}';
  const FOAM_FS = '#define NOSHT\nprecision highp float;uniform sampler2D uPrev;uniform vec2 uShift;uniform vec2 uShiftG;uniform vec2 uFoamG;uniform sampler2D uLandS;uniform vec4 uLRect;uniform float uLSOn;uniform float uTideL;uniform float uN;uniform vec2 uRebase;uniform vec4 uFoamRect;uniform vec4 uFoamT;uniform vec4 uFoamTc;uniform float uTime;uniform vec2 uNFD;uniform float uWind;uniform vec2 uWindDir;uniform vec2 uShiftC;' +
    'uniform vec4 uWa[13];uniform vec4 uWb[13];uniform float uNFp[13];uniform float uNFg[13];uniform float uWkEd;uniform vec4 uFB;uniform vec4 uFH;uniform vec4 uHull;uniform vec4 uFSp;uniform float uBowG;uniform vec4 uSp0;uniform vec4 uSp1;uniform vec4 uSp2;uniform vec4 uSp3;\n#ifndef NOFFT\nuniform sampler2D uFft1;uniform sampler2D uFft2;\n#endif\nuniform vec4 uFftO;uniform vec4 uFftP;uniform vec4 uFftQ;uniform vec4 uFftQ2;uniform vec4 uF2r;' + FFT_T2 + 'varying vec2 vUV;' + NOISE + SEA_STATE + SHOAL + WAKE_GLSL + FETCHG + WCAPS +
    // the foam where a slam and the spray land (F3b, foamSplash in 14-sea.js): a patch (x, z in the wake's frame, radius, amount), its
    // edge ragged and its inside clumped as the wash's (nothing beyond 1.25 radii, where the ragged edge never reaches: no noise there)
    'float splF(vec2 Mg,vec2 Pb,vec4 s){if(s.w<=0.0)return 0.0;float d=length(Mg-s.xy);if(d>s.z*1.25)return 0.0;d*=0.8+0.4*ns(Pb*0.7+vec2(3.0,1.0));return s.w*(1.0-smoothstep(s.z*0.5,s.z,d))*(0.6+0.4*ns(Pb*1.1+vec2(8.0,2.0)));}' +
    // the hull's half width a metres forward of her origin: full in the body, drawn in over the forebody to the stem, a little to the transom
    HULLFOAM + 'float hullW(float a){return hullWh(a,uHull);}' +
    'void main(){' +
    // this texel in the map's own metres, in the sea shader's frame P (from the render origin) and the water's Pb
    'vec2 M=vUV*uFoamRect.w;vec2 P=M+uFoamRect.xy+uNFD;vec2 Pb=M+uFoamRect.xy;' +
    // what was here last frame, moved by whole texels (nothing from outside the old map)
    // (the wake's foam, r and g, by its own whole texels besides: it lies still in the water, uShiftG and uFoamG, foamStep)
    'vec2 su=(gl_FragCoord.xy+uShift)/uN;vec4 old=(su.x>=0.0&&su.y>=0.0&&su.x<=1.0&&su.y<=1.0)?texture2D(uPrev,su):vec4(0.0);' +
    'vec2 sg=(gl_FragCoord.xy+uShift+uShiftG)/uN;old.rg=(sg.x>=0.0&&sg.y>=0.0&&sg.x<=1.0&&sg.y<=1.0)?texture2D(uPrev,sg).rg:vec2(0.0);vec2 Mg=M-uFoamG;' +
    // (the whitecaps' foam, b and a, lies in the near field's frame, the one the crests that lay it ride in, and drifts downwind with
    // the wind's drift on the water by whole texels, uShiftC, F3. 12.11.2026: from 09.11 it lay in the wake's frame, uShiftG, which
    // goes at the world's six times the boat's way; the crests go with the boat at her own, so under way every breaking crest swept
    // the map at five times her speed and smeared its tail into a streak along her course: 9.9 % white against 1.8 % lying still at
    // 11 m/s, in bands and blocks that flashed, Jonas' videos 12.11.2026)
    'vec2 sc=(gl_FragCoord.xy+uShift-uShiftC)/uN;old.ba=(sc.x>=0.0&&sc.y>=0.0&&sc.x<=1.0&&sc.y<=1.0)?texture2D(uPrev,sc).ba:vec2(0.0);' +
    'float aw=old.r;float bw=(aw>0.002?old.g/aw:0.0)-uRebase.x;float ac=old.b;float bc=(ac>0.002?old.a/ac:0.0)-uRebase.y;if(bw<0.0){aw=0.0;bw=0.0;}if(bc<0.0){ac=0.0;bc=0.0;}' +
    'float dw=aw*exp(-max(uFoamT.x-bw,0.0)*uFoamT.y/uFoamT.z);float dc=ac*exp(-max(uFoamTc.x-bc,0.0)*uFoamTc.y/uFoamTc.z);' +
    'float iw=0.0;float ic=0.0;' +
    // --- the boat's own foam, when she has way on ---
    'if(uWk3.w>0.5){' +
    'iw=hullFoam(Mg,Pb,uFB,uFH,uHull,uFSp.xyz);iw=max(iw,bowFoam(Mg,Pb,uFB,uFH,uHull,uFSp.xyz,uBowG));' +
    // the stern wave breaking along the Kelvin arms and the bow wave, as the sea shader breaks them (uWk0 is given in the map's metres)
    'vec4 SQa;vec4 Ga;wakeTrack(Mg,SQa,Ga);float wh=wakeHq(SQa,1.0);if(wh>0.0){vec2 rr=Mg-uWk0.xy;float s=-dot(rr,uWk0.zw);float br=ns(Pb*1.4+vec2(uTime*1.3,0.0))*0.5+0.5;float lam=6.2832/uWk1.x;' +
    'float bow=uWk3.x*smoothstep(0.35,0.85,wh/max(uWk2.y,0.02))*step(-uWk2.x-0.5,s)*step(s,0.2)*br;iw=max(iw,bow*0.9);}' +
    'float sa=SQa.x;float ta=min(0.3536,tan(0.2/max(uWk2.w,0.2)));float La=max(uWk2.x,1.0);float lamA=6.2832/uWk1.x;' +
    'float pfa=uFSp.z*smoothstep(0.6,1.2,uFSp.y);float ka=max(uWk3.y*smoothstep(2.0,5.5,uFSp.x),0.9*pfa);float rA=min(lamA*(3.0+5.0*ka)+6.0*La,uWk1.w);float wa=0.5+0.035*max(sa,0.0)+0.25*uWk2.z;' +
    'float cla=exp(-wkSq((SQa.y+wkWarp(sa)-max(sa,0.0)*ta-uWk2.z*(0.6+1.4*pfa))/(wa*(1.0+0.6*pfa))));' +
    'iw=max(iw,(0.88+0.1*pfa)*ka*(1.0-0.8*uWkR.z)*cla*smoothstep(0.0,0.6*La,sa)*(1.0-smoothstep(0.3*rA,rA,sa))*(0.5+0.5*ns(Pb*0.9+vec2(uTime*0.7,3.0)))*(0.6+0.4*ns(Pb*2.3+vec2(5.0,8.0))));' +
    // (a hard turn at speed, Magnus 09.12.2026: the stern skids out and the rudder throws the screw's wash sideways, so white water
    // whirls up by the stern on the turn's outer side, a beam or two wide, broken and churning; laid only by the stern, so the foam
    // map carries it astern along the way she went, as the screw's band: laid further aft along her heading, it swept a straight
    // leg round with her)
    'if(uWkR.x>0.01){float qs=sign(Ga.x*Ga.w-Ga.y*Ga.z)*sign(uWk4.y)*SQa.y;float hbA=uWk2.z;float chw=hbA*(1.4+2.0*uWkR.x)+0.15*max(sa,0.0)*(1.0+uWkR.x);' +
    'float chn=smoothstep(-1.8*hbA,-0.6*hbA,qs)*(1.0-smoothstep(chw*0.7,chw*1.25,qs));float chs=smoothstep(-0.4*La,0.1*La,sa)*(1.0-smoothstep(0.7*La,(1.3+0.7*uWkR.x)*La,sa));' +
    'iw=max(iw,0.92*uWkR.x*chn*chs*(0.55+0.45*ns(Pb*0.7+vec2(uTime*0.9,1.3)))*(0.7+0.3*ns(Pb*1.9+vec2(4.4,2.2))));}' +
    '}' +
    // --- the eddies a slow hull sheds by her trailing side (the keel sliding, the screw's wash), laid there and left lying as she
    // moves off, so the map draws their trail (slowWater eddy, uWkEd) ---
    'if(uWkEd>0.001){vec2 reE=Mg-uWkD.xy;float esE=-dot(reE,uWkD.zw);float eqE=abs(reE.x*uWkD.w-reE.y*uWkD.z);' +
    'float ebE=smoothstep(0.5*uWkE.w,0.9*uWkE.w,esE)*(1.0-smoothstep(uWkE.w,uWkE.w+1.5,esE))*(1.0-smoothstep(0.7*uWkE.y,uWkE.y,eqE));' +
    'iw=max(iw,0.6*uWkEd*ebE*smoothstep(0.55,0.85,ns(Pb*1.2+vec2(uTime*0.35,2.9)))*(0.6+0.4*ns(Pb*3.1+vec2(1.1,uTime*0.6))));}' +
    // --- where a slam and the spray land (F3b): four patches, fixed names ---
    'iw=max(iw,max(max(splF(Mg,Pb,uSp0),splF(Mg,Pb,uSp1)),max(splF(Mg,Pb,uSp2),splF(Mg,Pb,uSp3))));' +
    // --- the whitecaps, as the sea shader finds them (WCAPS, F3): where the waves break, the compression of the surface over the
    // threshold for the breaking crests' share of Monahan's cover; laid here, they stay behind the crest as it runs on and drift ---
    'if(uWind>6.0){vec2 Pg=P;vec2 Pbg=Pb;vec4 S=seaAt(Pg);vec4 SH=shoalAt(Pg);float Et=0.0;float Eu=0.0;float Es=0.0;float px=uFoamRect.w/uN;vec3 N=vec3(0.0,1.0,0.0);float y=0.0;float sa=1e-6;float lost=0.0;float Qw=qOf(S);float jxx=0.0;float jxz=0.0;float jtr=0.0;float jv=1e-8;float jsc=0.0;float jsv=1e-8;float fe2=0.0;vec2 w2=uWindDir;vec2 wp=vec2(-w2.y,w2.x);' +
    [0, 1, 2, 3].map(i => SEA_WAVE(true, i).replace(/\bP\b/g, 'Pg')).join('') + 'float yL=y;float saL=sa;' + [4, 5, 6, 7, 8, 9].map(i => SEA_WAVE(true, i, true).replace(/\bP\b/g, 'Pg')).join('') +
    '\nfloat crest=y*inversesqrt(sa);float dw2=smoothstep(0.45,1.73,fetchW(Pg,-w2,S.w));float Wc=clamp(3.84e-6*pow(max(uWind,0.3),3.41)*dw2,1e-5,0.5);' +
    'vec2 cq=vec2(dot(Pbg,w2),dot(Pbg,wp));float fv;float th;float Wq=min(Wc*(uFftP.z>0.5?' + wc5(WCAP.F.k) + ':' + wc5(WCAP.k) + '),0.5);' +
    // (B3: the tiles' compression, as the sea shader breaks the crests)
    '\n#ifndef NOFFT\nif(uFftP.z>0.5){float fs=sqrt(fe2/uFftP.w);vec2 q=Pg-uNFD;vec4 f1=texture2D(uFft1,(q-uFftO.xy)*uFftP.x,-8.0);vec4 f2=fftT2(Pg,-8.0);float crS=(yL+fs*(f1.w+f2.w))*inversesqrt(saL+uFftQ.w*fs*fs);fv=capFf((f1.z+' + wc5(HFFT.mix.w2) + '*f2.z)/max(uFftQ2.w,1e-6),crS,capBr(cq,uTime,uWind,1.0,0.0));th=capThF(Wq);}' +
    // (the tiles at level 0, bias -8: the map's texels are 0.6-1.2 m, so the short tile's mip levels would have smoothed away the
    // spread the threshold is fitted to, and the tails came from a third to a half of the crests the sea draws; the kontroll 12.11.2026)
    'else\n#endif\n{fv=capFv(capJ(jxx,jxz,jtr,jv),jsc*inversesqrt(jsv),crest,capBr(cq,uTime,uWind,1.0,0.0));th=capTh(Wq);}ic=smoothstep(th-0.01,th+0.05,fv);}' +
    // new foam over what is left of the old: born now
    'if(iw>dw){aw=iw;bw=uFoamT.x;}if(ic>dc){ac=ic;bc=uFoamTc.x;}' +
    // none of the wake's foam on land (what the water carries onto a breakwater or a shore is gone)
    'if(uLSOn>0.5){vec2 lu=(P-uFoamG-uLRect.xy)*uLRect.zw;if(lu.x>0.0&&lu.y>0.0&&lu.x<1.0&&lu.y<1.0&&texture2D(uLandS,lu).r*8.0-4.0>uTideL-0.1){aw=0.0;bw=0.0;}}' +
    'gl_FragColor=vec4(aw,bw*aw,ac,bc*ac);}';
  // The other boats' foam (04.11.2026), drawn after the map's pass over a small quad round each boat's way since the last frame, with
  // MAX blending, so it costs nothing where no boat is: aXZ in the map's metres, the same hull as yours (HULLFOAM), born now.
  // (With MAX the amount and the birth times amount each keep the larger; the rule in FOAM_FS, the stronger now wins, is near it.)
  const NPCF_VS = 'attribute vec2 aXZ;uniform float uMm;varying vec2 vM;void main(){vM=aXZ;gl_Position=vec4(aXZ/uMm*2.0-1.0,0.0,1.0);}';
  const NPCF_FS = 'precision highp float;uniform vec4 uFoamRect;uniform vec2 uFoamG;uniform vec4 uFoamT;uniform vec4 uNB;uniform vec4 uNH;uniform vec4 uNG;uniform vec4 uNV;varying vec2 vM;' + NOISE + HULLFOAM +
    'void main(){vec2 Pb=vM+uFoamRect.xy;vec2 Mg=vM-uFoamG;float iw=hullFoam(Mg,Pb,uNB,uNH,uNG,uNV.xyz);iw=iw>0.0?min(iw,1.0):0.0;gl_FragColor=vec4(iw,uFoamT.x*iw,0.0,0.0);}';
  // the last resort when no sea program links: a flat sea with a little ripple, the sky in it and the sun's glitter
  const BASIC_VS = 'precision highp float;attribute vec2 aXZ;uniform mat4 uVP;uniform vec2 uOrigin;uniform vec3 uOriginRel;uniform vec2 uScale;varying vec3 vW;varying vec2 vXZ;' +
    'void main(){vec2 lxz=aXZ*uScale;vec3 rel=uOriginRel+vec3(lxz.x,0.0,lxz.y);vW=rel;vXZ=uOrigin+lxz;gl_Position=uVP*vec4(rel,1.0);}';
  const BASIC_FS = SUNV('precision highp float;uniform vec3 uSun;uniform vec3 uSunCol;uniform vec3 uAmb;uniform vec3 uFog;uniform float uFogD;uniform vec3 uZen;uniform vec3 uHor;uniform vec3 uDeep;uniform float uTime;varying vec3 vW;varying vec2 vXZ;' +
    AIR + 'void main(){float d=length(vW);vec3 V=normalize(-vW);vec2 p=vXZ;' +
    'vec3 N=normalize(vec3(0.05*sin(p.x*0.35+uTime*1.1)+0.03*sin(p.y*0.52-uTime*0.9)+0.02*sin((p.x+p.y)*1.7+uTime*2.3),1.0,0.05*cos(p.y*0.31+uTime*1.3)+0.03*cos(p.x*0.47+uTime*0.7)+0.02*cos((p.x-p.y)*1.9-uTime*2.1)));' +
    'float fr=0.02+0.98*pow(1.0-max(dot(N,V),0.0),5.0);vec3 R=reflect(-V,N);vec3 sky=mix(uHor,uZen,clamp(R.y*1.5,0.0,1.0));' +
    'vec3 body=uDeep*(uAmb*1.7+uSunCol*0.3*max(dot(N,uSun),0.0));vec3 col=mix(body,sky,fr)+uSunCol*pow(max(dot(R,uSun),0.0),220.0)*0.9;' +
    'gl_FragColor=vec4(fin(col,vW),1.0);}');
  // FAR (the far pass beyond the near terrain): the four longest wind waves and the swell, the rest of the wind sea only as roughness, no ripples
  // The ripples (eight short waves round the wind) and their phases from the CPU (B4, 12.11.2026: before, k.(P - uNFD) - w uTime, the
  // view's clock and the boat's own frame; now the shared sea's place and time, seaShared in 14b-fft.js, riding with her under way as
  // the short tile does, NF.O[2..3])
  const RIP = [0, 1, 2, 3, 4, 5, 6, 7].map(j => { const ang = (j - 3.5) * 0.36 + Math.sin(j * 2.3) * 0.2, L = 1.1 + j * 0.42 + ((j * 0.618) % 1) * 0.9, k = 2 * Math.PI / L;
    return {ang, L, k, om:Math.sqrt(9.81 * k + 0.074 * k * k * k / 1025)}; });
  // The short sea's light from the FFT tiles (Bølgene B1, 14b-fft.js, core/03k-hav-fft.js), in place of waves 4-9's: the tiles are
  // read in the near field's frame (P - uNFD, as the short waves ride), each with its mip levels; fs scales them from Hs = 1 at the boat's
  // spectrum to the sea here (the Gerstner amplitudes of waves 4-9 here against at the boat, fe2 / A0, so the height, how grown the sea
  // is, the shoaling and the stream all follow); the second tile's short waves feel the gusts (half as much as the ripples). The normal
  // is (-hx, 1 - Q tr, -hz) as the Gerstner waves give it, Q the place's sharpness held so that three standard deviations of the
  // compression stay under 0.27 of the normal; what the mip level has averaged away comes back as roughness (lost, twice the mean square
  // slope as the waves count it), the share from the slope spectrum's even spread over the octaves: log2 of the pixel over the texel,
  // over the octaves the tile holds. yF: the tiles' height, for the glow through the crests.
  // (12.11.2026, the square at the near terrain's edge from high up: the share was reckoned from the pixel's size px, which is the
  // same across and along the view, while the texture takes its level from the derivatives with 4x anisotropic filtering, a finer
  // one on a grazing view; so far off a slope the tile still drew was counted as lost too, and the near pass was rougher and darker
  // than the far pass beside it. Now the level the sampler takes: log2 of the footprint in texels, the long axis over 4 or the short.)
  // ew: towards the near terrain's edge (uNearE, from the eye; uNearB the band) the tiles' slopes go over into roughness, all of it at
  // the edge, as the far pass beyond has them (12.11.2026: the sky's reflection takes the resolved normal only, and the coarse levels'
  // slopes there made the near pass reflect less sky than the far pass, a darker square with a sharp edge seen from high up)
  const FFT_LV = '\n#ifndef NOFFT\nfloat fftLv(vec2 u){vec2 a=dFdx(u);vec2 b=dFdy(u);float p=length(a);float r=length(b);return log2(max(max(max(p,r)*0.25,min(p,r)),1e-4));}\n#endif\n';
  // FFT_B2 (5.20w, 13.11.2026, Jonas' video from 150 m up: «refleksjonen fra solen virker å flimre veldig raskt»): the short tile is read
  // one and a half mip levels up, so its waves become roughness when they are under some six pixels long, as the Gerstner waves do
  // (att, 2-7 pixels), and not first at two. Drawn down to two pixels each pixel showed one facet of a 0.8-2 m wave, and such a glint
  // lives 50 ms: a fifth of the bright pixels in the sun's path changed every frame (measured in the video and reckoned from the tile:
  // Jaccard 0.8 at 14 ms). Close by (a pixel under 13 cm) nothing changes.
  const FFT_FS = '\n#define FFT_B2 1.5\n#ifndef NOFFT\nif(uFftP.z>0.5){fs=sqrt(fe2/uFftP.w);vec2 q=P-uNFD;vec4 f1=texture2D(uFft1,(q-uFftO.xy)*uFftP.x);vec4 f2=fftT2(P,FFT_B2);float g2=0.5+0.805*gust;' +
    'vec2 u1=(q-uFftO.xy)*uFftP.x*128.0;vec2 u2=(q-uFftO.zw)*uFftP.y*64.0;float l1=clamp(fftLv(u1)/' + wc5(Math.log2(31.7 / (2 * HFFT.tiles[0].L / HFFT.tiles[0].N))) + ',0.0,1.0);float l2=clamp((fftLv(u2)+FFT_B2)/' + wc5(Math.log2(7.5 / (2 * HFFT.tiles[1].L / HFFT.tiles[1].N))) + ',0.0,1.0);vec4 f=f1+f2*g2;float lam=min(Qw,0.27/max(fs*uFftQ.z,1e-4));' +
    'vec2 ne=min(vW.xz-uNearE.xy,uNearE.zw-vW.xz);float ew=smoothstep(0.0,uNearB,min(ne.x,ne.y));N.x-=fs*f.x*ew;N.z-=fs*f.y*ew;N.y-=lam*fs*f.z*ew;lost+=2.0*fs*fs*(uFftQ.x*mix(1.0,l1,ew)+uFftQ.y*g2*g2*mix(1.0,l2,ew));yF=fs*(f1.w+f2.w);fT=(f1.z+' + wc5(HFFT.mix.w2) + '*f2.z)/max(uFftQ2.w,1e-6);}\n#endif\n';
  const SEA_FS = SUNV('#extension GL_OES_standard_derivatives : enable\nprecision highp float;uniform vec3 uSun;uniform vec3 uSunCol;uniform vec3 uAmb;uniform vec3 uFog;uniform float uFogD;uniform vec3 uZen;uniform vec3 uHor;uniform vec3 uDeep;' +
    'uniform float uTime;uniform float uWind;uniform vec2 uWindDir;uniform float uFlat;uniform float uSpec;uniform vec4 uWa[13];uniform vec4 uWb[13];uniform float uNFp[13];uniform float uNFg[13];uniform vec2 uNFD;uniform sampler2D uHgt;uniform float uHOn;uniform sampler2D uLandS;uniform vec4 uLRect;uniform float uLSOn;uniform float uTideL;uniform vec4 uSRect;uniform float uSOn;uniform float uPx;uniform float uDbg;uniform sampler2D uFoam;uniform sampler2D uLace;uniform vec4 uFoamRect;uniform vec4 uFoamT;uniform vec4 uFoamTc;uniform float uFoamOn;uniform float uFoamN;uniform vec2 uFoamG;uniform vec2 uFoamW;uniform vec2 uFoamCw;\n#ifndef NOFFT\nuniform sampler2D uFft1;uniform sampler2D uFft2;\n#endif\nuniform vec4 uFftO;uniform vec4 uFftP;uniform vec4 uFftQ;uniform vec4 uFftQ2;uniform vec4 uF2r;' + FFT_T2 + 'uniform vec4 uRp0;uniform vec4 uRp1;uniform vec4 uGst;uniform vec2 uPaw;' + PLG +
    'varying vec3 vW;varying vec2 vXZ;uniform vec4 uNearE;uniform float uNearB;' + NOISE + SEA_STATE + SHOAL + WAKE_GLSL + FETCHG + SWELLG + WCAPS + SURFF + FFT_LV +
    AIR + 'float awAt(vec2 u){vec4 q=texture2D(uFoam,u);float b=q.r>0.002?q.g/q.r:0.0;return q.r*exp(-max(uFoamT.x-b,0.0)*uFoamT.y/uFoamT.z);}' +
    // (the wake's foam read with a cubic B-spline over the map's texels, as four bilinear taps, 12.11.2026: read linearly, the trail's
    // edge followed the 0.6 m texels in steps once the white was sharpened, Jonas' picture with the arrows)
    // (the B-spline on the texels themselves, amount and birth times amount, and the age worked out once from the blend: aged first, the
    // four taps mixed different pairs of texels either side of a texel's centre and the sum stepped there, seams in the white where
    // neighbouring texels were born at different times; the kontroll 12.11.2026)
    'float awB(vec2 u){vec2 st=u*uFoamN-0.5;vec2 i=floor(st);vec2 f=st-i;vec2 f2=f*f;vec2 f3=f2*f;vec2 w0=(1.0-3.0*f+3.0*f2-f3)/6.0;vec2 w1=(4.0-6.0*f2+3.0*f3)/6.0;vec2 w2=(1.0+3.0*f+3.0*f2-3.0*f3)/6.0;vec2 w3=f3/6.0;vec2 g0=w0+w1;vec2 g1=w2+w3;vec2 p0=(i+0.5+w1/g0-1.0)/uFoamN;vec2 p1=(i+0.5+w3/g1+1.0)/uFoamN;' +
    'vec2 q=g0.y*(g0.x*texture2D(uFoam,p0).rg+g1.x*texture2D(uFoam,vec2(p1.x,p0.y)).rg)+g1.y*(g0.x*texture2D(uFoam,vec2(p0.x,p1.y)).rg+g1.x*texture2D(uFoam,p1).rg);float b=q.x>0.002?q.y/q.x:0.0;return q.x*exp(-max(uFoamT.x-b,0.0)*uFoamT.y/uFoamT.z);}void main(){float d=length(vW);vec2 P=vXZ;vec4 S=seaAt(P);' +
    // the sea by the shore (F4); the far pass is as before
    '\n#ifdef FAR\nvec4 SH=vec4(200.0,0.0,0.0,0.0);\n#else\nvec4 SH=shoalAt(P);\n#endif\nfloat Et=0.0;float Eu=0.0;float Es=0.0;' +
    // metres covered by one pixel here (grows with distance and grazing angle); a wave shorter than a few pixels is faded out and its slope becomes roughness instead
    'vec3 V=normalize(-vW);float px=d*uPx/max(abs(V.y),0.12);vec2 w=uWindDir;vec2 wp=vec2(-w.y,w.x);' +
    // gusts: slow patches of rougher and calmer water break up any repetition; they drift downwind (they went upwind before, 5.61)
    'float gust=0.62+0.2*sin(dot(P,vec2(0.0021,0.0013))+uGst.x)*sin(dot(P,vec2(-0.0009,0.0024))+uGst.y)+0.12*sin(dot(P,vec2(0.0047,-0.0031))+uGst.z)+0.08*sin(dot(P,vec2(0.0019,0.0067))+uGst.w);' +
    // y and sa: the wind sea's height here and its variance, so the crest is in standard deviations whatever the spectrum
    'vec3 N=vec3(0.0,1.0,0.0);float y=0.0;float sa=1e-6;float lost=0.0;float Qw=qOf(S);float jxx=0.0;float jxz=0.0;float jtr=0.0;float jv=1e-8;float jsc=0.0;float jsv=1e-8;float fe2=0.0;float yF=0.0;float fs=0.0;float fT=0.0;' +
    [0, 1, 2, 3].map(i => SEA_WAVE(true, i, true)).join('') + 'float yL=y;float saL=sa;' +
    // (the far pass, 12.11.2026, Jonas' square round the near terrain: with the tiles on, the same roughness the near pass has where its
    // tiles are averaged away, 2 fs^2 times their mean square slopes, not the Gerstner waves', so the sun's path is as wide and as bright
    // on both sides of the near terrain's edge)
    '\n#ifdef FAR\n{float lG=0.0;' + [4, 5, 6, 7, 8, 9].map(i => '{vec4 a=uWa[' + i + '];vec4 b=uWb[' + i + '];float am=ampOf(a,b,S);float wa=a.z*am;fe2+=am*am;lG+=wa*wa*0.456;}').join('') +
    'if(uFftP.z>0.5){fs=sqrt(fe2/uFftP.w);float g2=0.5+0.805*gust;lost+=2.0*fs*fs*(uFftQ.x+uFftQ.y*g2*g2);}else lost+=lG;}' +
    '\n#else\n' + [4, 5, 6, 7, 8, 9].map(i => SEA_WAVE(true, i, true)).join('') + FFT_FS + '\n#endif\n' +
    [10, 11, 12].map(i => SEA_WAVE(false, i)).join('') +
    // by the shore (F4): the surf wave's slopes, and everything capped where it would pass McCowan's limit (as the vertex shader)
    '\n#ifndef FAR\n{float cap=min(1.0,0.78*SH.x/max(2.83*sqrt(Et+Eu),1e-4));if(Es>1e-8&&uSurf.y>0.0){float As=sqrt(Es);float ks=surfK(SH.x);float f=surfF(SH);vec2 n=SH.zw/length(SH.zw);float att=smoothstep(2.0,7.0,6.2832/(ks*px));float wa=ks*As;float Qs=min(0.6,0.6/(wa+1e-4));' +
    'N.x-=n.x*wa*cos(f)*att;N.z-=n.y*wa*cos(f)*att;N.y-=Qs*wa*sin(f)*att;lost+=wa*wa*(1.0-att);}' +
    'N.xz*=cap;N.y=1.0-(1.0-N.y)*cap;y*=cap;lost*=cap*cap;jxx*=cap;jxz*=cap;jtr*=cap;jv*=cap*cap;jsc*=cap;jsv*=cap*cap;}\n#endif\n' +
    // ripples: eight short waves spread around the wind, analytic slopes (no grid), scaled by wind and gusts; in light air (Beaufort 0-1)
    // only in patches, the cat's paws, and glassy between them; near calm they are a third as steep as they were, since a mirror-like
    // sea shows every slope in its reflections and the sub-second ripples looked like the water shivering (the user, 03.10.2026)
    // (the paws drift downwind at 2 m/s; before, upwind at 38, 0.5 / 0.013, 5.61)
    'float paw=mix(smoothstep(0.45,0.75,nsP(P*0.013+uPaw)),1.0,smoothstep(1.6,4.0,uWind));float ra=(0.0015+0.0042*min(uWind,2.0)+0.0034*max(uWind-2.0,0.0))*gust*paw;\n#ifdef FAR\n{float rf=1.0-uFftP.z*smoothstep(2.0,6.0,uWind);lost+=ra*ra*6.0*rf*rf;}\n#else\n' +
    'ra*=1.0-uFftP.z*smoothstep(2.0,6.0,uWind);' + RIP.map((r, j) => '{vec2 dir=w*' + wc5(Math.cos(r.ang)) + '+wp*(' + wc5(Math.sin(r.ang)) + ');float k=' + wc5(r.k) + ';float att=smoothstep(2.0,7.0,' + wc5(r.L) + '/px);float f=k*dot(dir,P)+uRp' + (j >> 2) + '.' + 'xyzw'[j & 3] + ';float sl=ra*cos(f);N.x-=dir.x*sl*att;N.z-=dir.y*sl*att;lost+=sl*sl*(1.0-att)*0.5+ra*ra*0.5*(1.0-att);}').join('') + '\n#endif\n' +
    // the boat's own waves: their slopes (the short ones too, as shading), and the bow wave and the stern wave breaking white when steep
    // (07.12.2026, Magnus' picture: the arms drew as chains of thin white stripes. Each crest fades by its own wavelength against the
    // pixel (wkPx, in wakeHq: the divergent crests are down to a third of the transverse ones' length), and the slope the light sees is
    // softly capped at 0.25 (0.1 stays 0.093, 0.4 becomes 0.21), where the sky in it turned every crest white; the height, and what the boat rides on, is the same)
    // (no branch for it in wakeHq, inlined three times here: one more level of nesting is what Direct3D's compiler overflowed on, 04.12.2026)
    // (#461) wkC: how high the wake's crest stands here (soft and noise-broken: where the arms cross they make a diamond lattice,
    // and a hard threshold on it read as camouflage, Magnus 08.12.2026), and a band some 1-5 m wide along the cusp broken into the same crest
    // pieces as the height (Magnus 08.12.2026: side-on the arm was a thin line, it should read as a ridge of water): rougher normals
    // there, so its highlight breaks into glints, and the crest's glow and flecks below; wkS: the streak her screw and hull leave down the middle (along the track, so it bends with a turn, and wider and whiter on
    // the turn's outer side, uWk4.y, as the stern swings out), on the plane the two sheets the spray root throws out from amidships, and off the plane the
    // turbulent wash a hull leaves, a few beams wide and widening aft (a 75 m trawler's was hardly wider than her hull),
    // at the pixel's resolution and laced by the foam block
    'float wh=0.0;float wkS=0.0;float wkC=0.0;float wkT=0.0;\n#ifndef FAR\nif(uFlat<0.5&&uWk3.w>0.5){wkPx=px*inversesqrt(max(V.y,0.04));vec4 SQ;vec4 G;wakeTrack(P,SQ,G);wh=wakeHq(SQ,1.0);vec2 rx=P+vec2(0.2,0.0)-uWk0.xy;vec2 rz=P+vec2(0.0,0.2)-uWk0.xy;float wx=wakeHq(vec4(SQ.x+0.2*G.x,abs(SQ.y+0.2*G.z),wkHull(rx)),1.0);float wz=wakeHq(vec4(SQ.x+0.2*G.y,abs(SQ.y+0.2*G.w),wkHull(rz)),1.0);float wl=smoothstep(1.0,4.0,6.2832/(uWk1.x*px));float tsd=sign(G.x*G.w-G.y*G.z)*sign(uWk4.y);float tq=tsd*SQ.y;float tf=1.0+0.6*uWkR.z*clamp(tq/(4.0*uWk2.z+2.0),-1.0,1.0);wh*=tf;wx*=tf;wz*=tf;vec2 wg=vec2(wx-wh,wz-wh)*5.0*wl*uWk4.x;wg*=(0.45+1.1*ns(P*0.6+vec2(2.7,4.1)))*inversesqrt(1.0+dot(wg,wg)*6.25);N.x-=wg.x;N.z-=wg.y;wkC=0.45*smoothstep(0.05,0.6,wh/max(uWk1.y,0.02))*smoothstep(0.08,0.3,uWk1.y)*ns(P*0.3+vec2(3.1,0.7));float cta=min(0.3536,tan(0.2/max(uWk2.w,0.2)));float cd=SQ.y+wkWarp(SQ.x)-max(SQ.x,0.0)*cta-uWk2.z*0.6;float cbw=1.2+0.05*max(SQ.x,0.0)+0.4*uWk2.z;wkC=max(wkC,0.8*exp(-cd*cd/(cbw*cbw))*(0.25+0.75*smoothstep(-0.2,0.6,sin(0.55*SQ.x+2.5*sin(0.12*SQ.x)+0.9*sin(0.31*SQ.y)-0.4*uWkS.z)))*smoothstep(0.08,0.4,uWk1.y)*step(0.0,SQ.x)*(1.0-smoothstep(0.4*uWk1.w,uWk1.w,SQ.x)));N.x+=(ns(P*1.9+vec2(uTime*0.5,2.0))-0.5)*0.3*wkC;N.z+=(ns(P*1.9+vec2(5.3,uTime*0.4))-0.5)*0.3*wkC;float hb=uWk2.z;float La=uWk2.x;vec2 rS=P-uWk0.xy;float sd=sign(rS.x*uWk0.w-rS.y*uWk0.z);float ot=max(sd*uWk4.y,0.0)*(1.0-smoothstep(3.0*La,8.0*La,SQ.x));float it=max(-sd*uWk4.y,0.0);float sw=hb*(0.3+0.45*uWk4.w)*pow(1.0+max(SQ.x,0.0)/(2.0*La),0.333)*(1.0+2.5*ot)*(1.0-0.5*it);wkS=0.85*(1.0+0.6*ot)*exp(-SQ.y*SQ.y/(sw*sw))*step(0.0,SQ.x)*exp(-max(SQ.x,0.0)/max(uWk4.z,1.0));float wq=hb*(1.5+1.8*clamp((SQ.z+0.5*La)/(3.0*La),0.0,1.0));wkS=max(wkS,0.9*uWk4.w*exp(-wkSq((SQ.w-wq)/(0.45*hb)))*step(-0.5*La,SQ.z)*(1.0-smoothstep(1.5*La,4.0*La,SQ.z)));float bw=hb*(1.2+0.6*sqrt(max(SQ.x,0.0)/La));wkT=exp(-SQ.y*SQ.y/(2.2*bw*bw))*smoothstep(0.0,0.5*La,SQ.x)*exp(-max(SQ.x,0.0)/max(2.0*uWk4.z,1.0));wkS=max(wkS,0.45*(1.0-uWk4.w)*exp(-SQ.y*SQ.y/(bw*bw))*step(0.0,SQ.x)*exp(-max(SQ.x,0.0)/max(1.5*uWk4.z,1.0)));float sl=uWkR.y*smoothstep(0.0,3.0*hb,-tq)*(1.0-smoothstep(1.0*La,4.0*La,-tq))*smoothstep(0.0,1.5*La,SQ.x)*(1.0-smoothstep(3.0*La,10.0*La,SQ.x));N.xz*=1.0-0.4*sl;float stp=uWkB.y*smoothstep(-La,-0.7*La,SQ.z)*(1.0-smoothstep(-0.1*La,0.25*La,SQ.z))*(1.0-smoothstep(1.05*hb,1.6*hb,SQ.w));N.xz*=1.0-0.6*stp;wkC*=1.0-0.8*uWkR.z;}\n#endif\n' +
    // the water a slow hull leaves (Magnus 10.12.2026; core/05f-kjolvann.js slowWater): drifting, jigging or hauling, a lane of smoothed
    // ripples behind her along her way through the water (uWkD: her middle and her way; uWkE: how plain, its half width, its length,
    // her middle to her trailing side), widening a little and ragged at its edges: faded over most of its half width and wandering at
    // some 8 m and 2.5 m, as a fade over less than half of it read as two hard lines out from her bow and her stern (Magnus 13.12.2026)
    '\n#ifndef FAR\nif(uFlat<0.5&&uWkE.x>0.001){vec2 rdS=P-uWkD.xy;float dsS=-dot(rdS,uWkD.zw);float dqS=abs(rdS.x*uWkD.w-rdS.y*uWkD.z);float dwS=uWkE.y+0.05*max(dsS,0.0);' +
    'float skS=uWkE.x*smoothstep(0.3*uWkE.w,uWkE.w,dsS)*(1.0-smoothstep(0.35*uWkE.z,uWkE.z,dsS))*(1.0-smoothstep(0.5*dwS,1.4*dwS,dqS+0.9*dwS*(ns(P*0.12+vec2(1.7,uTime*0.03))-0.5)+0.35*dwS*(ns(P*0.4+vec2(5.3,-uTime*0.05))-0.5)));N.xz*=1.0-0.85*skS;}\n#endif\n' +
    // the rings she sends out as she heaves, rolls and pitches where she lies (restStep, uWkF.z the slope): some 2.2 m apart, running
    // out at the speed deep water gives them, fading over three metres and her half beam. Her waterline's distance (dR) is reckoned once
    // here for the line too, and only within 16 m of her
    '\n#ifndef FAR\nfloat dR=1e3;vec2 nR=vec2(0.0);if(uFlat<0.5&&max(uWkF.z,uWkF.w)>0.001&&length(P-uWkD.xy)<max(uWkG.x,uWkG.y)+abs(uWkH.z)+16.0)dR=wkRest(P,nR);if(uWkF.z>0.001&&dR>-0.2&&dR<16.0){float ph=2.86*max(dR,0.0)-6.4*uTime+1.5*ns(P*0.25+vec2(0.0,uTime*0.05));' +
    'N.xz-=uWkF.z*exp(-max(dR,0.0)/(3.0+uWkG.z))*smoothstep(-0.2,0.15,dR)*cos(ph)*nR;}\n#endif\n' +
    'N=normalize(N);float crest=y*inversesqrt(sa);float crS=uFftP.z>0.5?(yL+yF)*inversesqrt(saL+uFftQ.w*fs*fs):crest;float ndv=max(dot(N,V),0.0);float fr=0.02+0.98*pow(1.0-ndv,5.0);vec3 R=reflect(-V,N);R.y=abs(R.y);' +
    'vec3 sky=mix(uHor,uZen,pow(clamp(R.y,0.0,1.0),0.5));' +
    'vec3 body=uDeep*(uAmb*1.7+uSunCol*0.3*max(dot(N,uSun),0.0));' +
    // (the glow through a thin crest is seen across it, low against the sun; from above it is gone, else it drew the short crests as long
    // turquoise lines in a regular row, 09.11.2026)
    'float sss=pow(max(dot(V,normalize(vec3(-uSun.x,0.3,-uSun.z))),0.0),3.0)*smoothstep(0.05,0.8,crS*0.25)*(1.0-smoothstep(0.55,0.9,V.y));body+=vec3(0.02,0.19,0.17)*sss*(uSunCol*0.9+uAmb*0.35);' +
    'vec3 col=mix(body,sky,fr);' +
    // (#461, Magnus 08.12.2026: the V's edge «catches the light … looks too crisp») the wake's crests are thin water the light comes
    // through: a turquoise glow on them, strongest side-on, coming and going along the arm; never darker than the water it tints.
    // And the bubbles the screw drives down glow turquoise along the centre wash, fading with the streak (wkT; the judge, 09.12.2026:
    // «the middle of the wake is dark where it should glow»)
    '\n#ifndef FAR\nif(wkT>0.01&&uFoamOn>0.5){col=mix(col,max(vec3(0.06,0.36,0.34)*(uAmb*1.3+uSunCol*0.9),col),0.45*wkT);}if(wkC>0.001&&uFoamOn>0.5){vec3 cg=max(vec3(0.1,0.48,0.44)*(uAmb*1.3+uSunCol*0.9),col*vec3(0.85,1.08,1.04));col=mix(col,cg,0.45*wkC*(0.35+0.65*(1.0-ndv))*(0.4+0.6*ns(P*0.35+vec2(1.7,uTime*0.15))));}\n#endif\n' +
    // sun glitter: sharp where the surface is resolved, a wider glitter path where the waves have become roughness
    'float rough=clamp(0.0015+lost,0.0015,0.25);float sp=clamp(2.0/rough,8.0,1200.0);float rs=max(dot(R,uSun),0.0);vec3 Hh=normalize(V+uSun);float Fs=0.02+0.98*pow(1.0-max(dot(Hh,V),0.0),5.0);' +
    'vec3 spec=uSunCol*pow(rs,sp)*(sp+2.0)*0.125*Fs*uSpec;col+=spec/(1.0+0.35*max(max(spec.r,spec.g),spec.b));' +
    // the lights at night: their glitter on the waves (the same roughness as the sun's), out to three times their reach, and a sheen
    '\n#ifndef FAR\nfloat spl=min(sp,240.0);for(int i=0;i<NPL;i++){if(float(i)>=uNPL)break;float Rl=uPL[i].w;if(Rl<=0.0)continue;vec3 Ll=uPL[i].xyz-vW;float r2=dot(Ll,Ll);vec3 Ln=Ll*inversesqrt(r2+0.01);' +
    'float ar=1.0/(1.0+r2/(Rl*Rl));float an=max(0.0,1.0-r2/(Rl*Rl));col+=uPC[i]*(pow(max(dot(R,Ln),0.0),spl)*(spl+2.0)*0.03*Fs*ar*(1.0-step(Rl*Rl*9.0,r2))+an*an*0.06);}\n#endif\n' +
    // whitecaps: the share of the sea that is white is Monahan and O'Muircheartaigh's (1980) W = 3.84e-6 U^3.41, where the sea has had
    // 0.2-3 km of fetch to break (dw). They sit on the highest crests, broken into patches a few metres long across the wind (the threshold is fitted to the measured spread of crest
    // and noise, through the normal quantile of that share),
    // and where they are too small to see they whiten the sea by their share instead.
    'vec3 fc=min(uAmb*1.3+uSunCol*0.85,vec3(1.0));float lod=1.0-smoothstep(0.35,1.6,px);float dw=smoothstep(0.45,1.73,fetchW(vW.xz,-w,S.w));' +
    'float Wc=clamp(3.84e-6*pow(max(uWind,0.3),3.41)*dw,1e-5,0.5);vec2 Pb=P-uNFD;vec2 cq=vec2(dot(Pb,w),dot(Pb,wp));float mo=1.0-smoothstep(0.12,0.45,px);' +
    // (the far pass, beyond the near terrain, keeps the crest and the 3-8 m noise: it has only the four longest waves)
    '\n#ifdef FAR\nfloat RIM=0.12;float fn=ns(cq*vec2(0.3,0.12)+vec2(uTime*0.25,0.0))*0.6+ns(cq*vec2(0.7,0.3)-vec2(uTime*0.4,uTime*0.1))*0.4;' +
    'float zt=capZ(min(Wc/capGe(Wc),0.5));float th=0.228+0.293*zt-0.016*zt*zt;float fv=crest*0.25+fn*0.45-(1.0-capGate(cq,uTime,Wc))*1.5;' +
    // F3: where the waves break (WCAPS): the compression of the surface over the threshold for the breaking crests' share of the
    // cover (WCAP.k); the foam they leave is the map's (below). The grain's finest octave (0.3 m) fades out where a pixel passes 0.1 m,
    // the middle one (1.1 m) where it passes half a metre (else fwidth of fv grew so wide that the edge went grey 150 m off)
    // fe: how far inside the foam map (0 at its edge, 1 from a fifth of it in, 09.11.2026). Outside the map no tail is left, so the crests
    // there take all of Monahan's cover; inside, the share WCAP.k, the tail the rest. Before, the map's square showed from above (Jonas)
    '\n#else\nfloat RIM=0.05;float fine=1.0-smoothstep(0.04,0.12,px);float mid=1.0-smoothstep(0.3,0.7,px);float fv=uFftP.z>0.5?capFf(fT,crS,capBr(cq,uTime,uWind,mid,fine)):capFv(capJ(jxx,jxz,jtr,jv),jsc*inversesqrt(jsv),crest,capBr(cq,uTime,uWind,mid,fine));float fe=0.0;if(uFoamOn>0.5){vec2 fe2=(Pb-uFoamRect.xy)*uFoamRect.z;fe2=min(fe2,1.0-fe2);fe=smoothstep(0.0,0.2,min(fe2.x,fe2.y));}float Wq=min(Wc*mix(1.0,uFftP.z>0.5?' + wc5(WCAP.F.k) + ':' + wc5(WCAP.k) + ',fe),0.5);float th=uFftP.z>0.5?capThF(Wq):capTh(Wq);\n#endif\n' +
    // The edge is as wide as the pixel (fwidth), so it never steps or crawls, with a thin soft rim of older foam outside it; the mottle
    // inside fades to its mean before it gets smaller than a couple of pixels.
    'float aa=max(0.03,1.2*fwidth(fv));float core=smoothstep(th-aa,th+aa,fv);' +
    'float foam=(core+0.22*smoothstep(th-RIM-aa,th,fv)*(1.0-core))*lod*mix(0.78,0.55+0.45*ns(cq*vec2(1.7,0.9)+vec2(uTime*0.6,0.0)),mo);' +
    // streaks of foam along the wind from a near gale (Beaufort 7), denser in a gale and storm; they lie in the water like the wake
    // (P, the world's frame, 09.11.2026; before Pb, the near field's, so they slid past the boat at a sixth of the wake's pace)
    'vec2 st=vec2(dot(P,w)*0.011,dot(P,wp)*0.2);float sv=ns(st+vec2(uTime*0.03,ns(P*0.02)*3.0));float sq=max(0.08,1.2*fwidth(sv));foam+=smoothstep(0.88-sq,0.88+sq,sv)*smoothstep(13.9,20.8,uWind)*(0.35+0.4*smoothstep(20.8,28.5,uWind))*lod*dw;' +
    'col=mix(col,fc,Wc*(1.0-lod)*0.9+0.3*smoothstep(24.5,32.7,uWind)*dw);' +
    '\n#ifndef FAR\nif(uFlat<0.5&&uWk3.w>0.5&&(wh!=0.0||wkC>0.001)){vec2 r=P-uWk0.xy;float s=-dot(r,uWk0.zw);float br=ns(Pb*1.4+vec2(uTime*1.3,0.0))*0.5+0.5;' +
    'foam=max(foam,uWk3.x*smoothstep(0.35,0.85,wh/max(uWk2.y,0.02))*step(-uWk2.x-0.5,s)*step(s,0.2)*br);' +
    'foam=max(foam,uWk3.y*smoothstep(0.45,0.9,wh/max(uWk1.y,0.02))*(1.0-smoothstep(0.0,6.2832/uWk1.x,s))*step(0.0,s)*br);' +
    // (#461) the diverging waves' crests break white where they meet the cusp line, a few wavelengths aft: short dashes that stand still
    // by the boat (the foam map keeps the lace they leave)
    'float q=abs(r.x*uWk0.w-r.y*uWk0.z);float ta=min(0.3536,tan(0.2/max(uWk2.w,0.2)));float lmA=6.2832/uWk1.x;float hb=uWk2.z;' +
    // (and where a crest stands highest it spills in sparse white flecks that come and go: the noise is turned, warped and given a
    // finer octave, since a threshold on the bare value noise drew its lattice's crosses and T's, «QR code», Magnus 08.12.2026)
    'if(uFoamOn>0.5&&wkC>0.001){vec2 fp=mat2(0.8,0.6,-0.6,0.8)*P*2.6+vec2(uTime*0.8,4.0);fp+=(vec2(ns(fp*0.45+vec2(2.3,uTime*0.3)),ns(fp*0.45+vec2(7.1,1.9)))-0.5)*1.6;float fn=0.65*ns(fp)+0.35*ns(mat2(0.5,-0.87,0.87,0.5)*fp*2.3+vec2(3.7,0.2));foam=max(foam,0.85*wkC*(0.3+0.7*uWk3.y)*smoothstep(0.6,0.8,fn));}' +
    'foam=max(foam,uFoamOn*uWk3.y*smoothstep(0.25,0.7,wh/max(uWk1.y,0.02))*exp(-wkSq((q+wkWarp(s)-s*ta-hb*0.6)/(0.9+0.06*s+0.5*hb)))*smoothstep(0.0,lmA*0.5,s)*(1.0-smoothstep(3.0*lmA,9.0*lmA+3.0*uWk2.x,s))*smoothstep(0.3,0.7,br));' +
    '}\n#endif\n' +
    // the foam map (14-sea.js foamStep): the foam the boat and the sea have left in the water, aged here. The wake's is dense by the hull
    // and breaks up into bubbles and streaks as it thins (noise that lies still in the water, Pb); the whitecaps' is what the crests left,
    // drawn out along the wind. The water under thin foam is milky with bubbles.
    '\n#ifndef FAR\nif(uFoamOn>0.5){vec2 fu=(Pb-uFoamRect.xy)*uFoamRect.z;if(fu.x>0.0&&fu.y>0.0&&fu.x<1.0&&fu.y<1.0){vec4 m=texture2D(uFoam,fu+uFoamG*uFoamRect.z);vec2 Pw=Pb+uFoamW;vec2 Pc=Pb-uFoamCw;' +
    // (the whitecaps' foam in the near field's frame, 12.11.2026. Read as four taps 1.2 m apart round a place the noise has moved by up
    // to 1.2 m: one bilinear tap of a map of 0.6-1.2 m texels, laid nearly on or off, gave fresh foam the texels' straight edges and
    // diamonds, «skarpe kanter … nesten litt pixelert», Jonas. Now the amount ramps over a couple of metres and the lace cuts the edge)
    'vec2 fq=fu+(vec2(ns(Pc*0.8+vec2(4.3,1.7)),ns(Pc*0.8+vec2(9.1,6.4)))-0.5)*2.4*uFoamRect.z;vec2 fo=vec2(1.2*uFoamRect.z,0.0);m.ba=0.25*(texture2D(uFoam,fq+fo).ba+texture2D(uFoam,fq-fo).ba+texture2D(uFoam,fq+fo.yx).ba+texture2D(uFoam,fq-fo.yx).ba);' +
    // (the wake foam's age is read at the same moved place as its amount: read on the bare texel grid, the age, which sets the foam's
    // brightness, lace and tint, laid the grid's crosses and T's over the thin old foam, «digital camo … QR code», Magnus 08.12.2026)
    'vec2 fg=fu+uFoamG*uFoamRect.z+(vec2(ns(Pw*0.6+vec2(4.1,2.7)),ns(Pw*0.6+vec2(0.3,7.9)))-0.5)*1.1*uFoamRect.z;m.rg=texture2D(uFoam,fg).rg;' +
    'float b0=m.r>0.002?m.g/m.r:0.0;float c0=m.b>0.002?m.a/m.b:0.0;' +
    // (the wake's foam, aged texel by texel (awAt), read with the cubic B-spline (awB) at a place the noise has moved by up to 0.55 m, so
    // the trail's edge is a smooth, slightly ragged line and not the texels' steps; 12.11.2026, Jonas' pictures of the quilt and the edge)
    'float aw=max(awB(fg),wkS);float ac=m.b*exp(-max(uFoamTc.x-c0,0.0)*uFoamTc.y/uFoamTc.z);' +
        // (the lace, #461: the baked cells (uLace, laceBake in 14-sea.js) at 0.6 m or 1 m by place, warped by a turned layer of 0.27 m; lf is 0 on the cells' borders. The
    // coverage cv falls with the foam's amount and age, so fresh foam is white with round holes of many sizes round the cells' points (F1, sized by each cell's random; a polygon net of the
    // borders, F2 - F1, read as chicken wire), and as it ages the holes open until ragged strands are left)
    'float n4=ns(Pw*0.4+vec2(8.0,1.0));vec2 Pl=Pw+(n4-0.5)*vec2(1.3,-0.9);vec4 L2=texture2D(uLace,mat2(0.8,0.6,-0.6,0.8)*Pl*0.23+vec2(0.37,0.61));vec4 L1=texture2D(uLace,(Pl+(L2.gb-0.5)*0.6)*0.1);vec4 L3=texture2D(uLace,Pl*0.062+vec2(0.53,0.21));' +
    'float ag=max(uFoamT.x-b0,0.0)*uFoamT.y/uFoamT.z;float cv=aw*(0.3+0.7*n4)*(1.15-0.7*smoothstep(0.0,0.45,ag))*(0.75+0.5*L1.b);' +
    'float hA=1.0-min(mix(L1.g,L3.g,smoothstep(0.35,0.65,n4))*(1.9-0.9*L1.b),1.0);float hB=1.0-min(L2.g*(2.1-1.0*L2.b),1.0);float lf=max(mix(0.45,hA,mid),mix(0.3,hB,fine)*0.92)+(L1.a-0.5)*0.06+(L3.a-0.5)*0.35*(1.0-smoothstep(0.15,0.55,cv));' +
    'float sw=0.25*(1.0-smoothstep(0.1,0.5,cv));float fw=((1.0-smoothstep(cv-0.12-sw,cv+0.05+sw,lf))*0.9+0.12*smoothstep(0.1,0.7,cv))*smoothstep(0.02,0.2,aw)*(0.6+0.4*min(aw*1.5,1.0))*lod;' +
    // the whitecaps' foam (F3): what the breaking crests laid, left behind as the crest runs on (so the front, where the crest breaks
    // now, is sharp and the back a tail), thinning with its age into a lace of 0.3-3 m that streaks along the wind and drifts with it
    // (the grain in the frame the foam drifts in, uFoamCw); the crest itself the lines above draw
    // The tail shows from the moment it is laid (09.11.2026; before, only from 0.1-0.6 s): a crest is over the threshold for only
    // 0.1-0.3 s, so on the tablet the white came for a few frames and went before its tail came, and the whitecaps blinked (Jonas' video)
    'float agc=max(uFoamTc.x-c0,0.0)*uFoamTc.y;float acv=ac;' +
    'float lace=ns(vec2(dot(Pc,w)*0.25,dot(Pc,wp)*0.9)+vec2(5.0,2.0))*0.5+mix(0.5,ns(Pc*1.2+vec2(2.2,6.1)),mid)*0.3+mix(0.5,ns(Pc*3.1+vec2(7.3,0.4)),fine)*0.2;' +
    // (strands, not a grey sheet: fresh, most of it is white with holes; as it ages, fewer strands stay over the edge, not greyer ones)
    'float fcp=smoothstep(0.42,0.55,acv*(0.6+0.8*(lace-0.5)))*lod*0.85;' +
    'fw*=fe;fcp*=fe;foam=max(foam,max(fw,fcp));' +
    // spindrift (sjørokk) from the crests that break, from a near gale (Beaufort 7, F3; before, only the spray in the air from Beaufort 8,
    // driftSpray in 24-cinema.js): the wind tears the spray off the breaking crest and lays it as a thin, fast streaking veil a few metres
    // downwind of it (the map's caps born in the last second or so, 2 and 4.5 m upwind)
    'if(uWind>13.0){vec4 q1=texture2D(uFoam,fu-w*2.0*uFoamRect.z);vec4 q2=texture2D(uFoam,fu-w*4.5*uFoamRect.z);' +
    'float r1=q1.b*(1.0-smoothstep(0.4,1.6,max(uFoamTc.x-(q1.b>0.002?q1.a/q1.b:0.0),0.0)*uFoamTc.y));float r2=q2.b*(1.0-smoothstep(0.4,1.6,max(uFoamTc.x-(q2.b>0.002?q2.a/q2.b:0.0),0.0)*uFoamTc.y));' +
    'float sv=ns(vec2(dot(Pw,w)*0.4-uTime*4.0,dot(Pw,wp)*1.5));foam=max(foam,smoothstep(13.9,24.5,uWind)*max(r1,r2*0.65)*smoothstep(0.3,0.75,sv)*lod*0.55*fe);}' +
    // the bubbles the wake drives down glow turquoise under the surface once the white on top has thinned (sunlight scattered by the
    // bubbles through a few decimetres of water that takes the red), round the lace and on its clock (cv), so both thin out together
    // and no flat turquoise sheet outlives the lace; never darker than the water it tints, or old thin foam
    // drew a dark patch where the sea mirrors the bright sky at a low angle (#461); then the milky water as before
    'float agw=max(uFoamT.x-b0,0.0)*uFoamT.y;vec3 tq=max(min(vec3(0.16,0.62,0.6)*(uAmb*1.4+uSunCol*0.7),vec3(0.8)),col*vec3(0.8,1.08,1.05));col=mix(col,tq,0.32*smoothstep(0.02,0.15,cv)*(1.0-smoothstep(cv*1.35-0.05,cv*1.35+0.1,lf))*smoothstep(0.0,0.12,agw/uFoamT.z)*(1.0-fw)*lod*fe);' +
    'col=mix(col,fc*0.6+col*0.4,clamp(aw*0.25,0.0,0.3)*lod*fe);}}\n#endif\n' +
    // shallows and surf, the surf from the sea that reaches this shore
    'if(uSOn>0.5&&uHOn>0.5){vec2 su=(vW.xz-uSRect.xy)*uSRect.zw;if(su.x>0.0&&su.y>0.0&&su.x<1.0&&su.y<1.0){float ef=smoothstep(0.0,0.06,min(min(su.x,su.y),min(1.0-su.x,1.0-su.y)));' +
    'float hb=texture2D(uHgt,su*(255.0/256.0)+0.5/256.0).r*16.0-8.0;float dep=uTideL-hb;float hl=length(S.xy);' +
    // where the shore texture is in (buildLandMask), the water's depth over the foreshore comes from it: the surf lies on the waterline
    // of the tide, on the coast's own line at high water and out on the foreshore at ebb; beyond the foreshore the heights as before,
    // except the coarse mesh's own shelf by the line (its bed over 1 m), which is no shoal: 3 m deep there; nor is the shallow the 23 m
    // cells make where one of them is on land (a cell across the line blends the land's height with the bed, and the surf and the
    // turquoise lay in a band 30-60 m off every shore, Jonas 28.10.2026)
    'if(uLSOn>0.5){vec2 lu=(vW.xz-uLRect.xy)*uLRect.zw;if(lu.x>0.0&&lu.y>0.0&&lu.x<1.0&&lu.y<1.0){float hs=texture2D(uLandS,lu).r*8.0-4.0;' +
    // (29.10.2026, Jonas' pictures from Bleik: the 5 m by the line made a dark ring a coarse cell wide round every islet and breakwater,
    // stepped like the cells, and the coarse shallows beyond it a pale ring): the shore texture knows the depth to 4 m, so where it is
    // in, the depth is its own down to 4 m and at least 4 m beyond, the coarse heights only deeper than that; the turquoise then fades
    // out smoothly from the foreshore with no edge of the coarse cells
    'dep=mix(max(dep,4.0),uTideL-hs,smoothstep(-3.95,-3.0,hs));}}' +
    'col=mix(col,vec3(0.07,0.33,0.32)*(uAmb*1.5+uSunCol*0.75),(1.0-smoothstep(0.3,5.0,dep))*0.42*(1.0-fr)*ef);' +
    // the surf (F4): where the waves that reach this shore break, on the crests rolling in and the white water inside them; and the
    // band along the line below as wide as before, but from the height that reaches just here (the fetch and the shelter: a basin
    // behind a breakwater had the open sea's), its lines rolling in with the surf wave instead of running along the wind. Its depth is
    // the shoal texture's with the shore texture's ramp, as the foam map has it: the turquoise's dep is held at 4 m or more off the
    // ramp (the dark belt, 29.10.2026), and with that the sea hardly ever broke (Bleik's breakwater and Husøy in a gale, 09.11.2026)
    'float bw=0.3+hl*1.4;float sws=-1.0;\n#ifndef FAR\nif(SH.x<78.0&&Et+Eu>0.0){float dps=SH.x;if(uLSOn>0.5){vec2 lu=(vW.xz-uLRect.xy)*uLRect.zw;if(lu.x>0.0&&lu.y>0.0&&lu.x<1.0&&lu.y<1.0){float hs=texture2D(uLandS,lu).r*8.0-4.0;dps=mix(dps,uTideL-hs,smoothstep(-3.95,-3.0,hs));}}float fw=clamp(fetchW(vW.xz,-w,S.w)/max(S.w,0.01),0.0,1.0);float sb=swellW(vW.xz,-uWa[11].xy);' +
    'float g=ns(Pb*0.9+vec2(uTime*0.3,1.0))*0.6+mix(0.5,ns(Pb*2.6-vec2(0.0,uTime*0.4)),mo)*0.4;foam=max(foam,surfFoam(SH,Et,Eu,Es,dps,fw,sb,g,ns(P*0.018+vec2(uTime*0.05,3.0)))*ef*lod);bw=0.3+1.4*4.19*sqrt(Et*fw*fw+Eu*sb*sb);if(Es>1e-7)sws=0.5+0.5*sin(surfF(SH)+0.6);}\n#endif\n' +
    'float band=(1.0-smoothstep(0.0,bw,dep))*smoothstep(-0.2,0.02,dep);float sw=sws>=0.0?sws:0.5+0.5*sin(uTime*0.9+dot(P,w)*0.06);' +
    'float ln=ns(P*0.32+vec2(uTime*0.35,-uTime*0.25))*0.6+ns(P*0.95-uTime*0.45)*0.4;' +
    'foam=max(foam,band*smoothstep(0.35,0.72,ln+band*0.2)*(0.3+0.7*clamp(hl*1.6,0.0,1.0))*(0.7+0.3*sw)*ef);}}' +
    // where the sea meets her sides as she lies (restStep, uWkF.w): a thin white line hugging her waterline, barely seen in a calm
    // (Magnus 13.12.2026: «too big compared to real life … should be barely visible in most cases»), 5 to 20 cm wide as she moves in the sea, from
    // the waterline itself: measured from the flare of her topsides out instead, it showed wide from low by her side (Magnus 13.12.2026),
    // and a flared hull hiding it from above is as a real one does. It varies along her, not across
    // the water (a: metres along her, each side its own): the cells of the foam's lace drawn round her read as «puma splotches» (Magnus
    // 13.12.2026), and plain noise thresholded drew squares. Its width swells along her as the water rises and falls on her (sl)
    '\n#ifndef FAR\nif(uWkF.w>0.001){float dC=dR;float wb=0.05+0.15*uWkF.w;if(dC<wb+0.3){vec2 rC=P-uWkD.xy;float aC=dot(rC,uWkF.xy);float sC=(rC.x*uWkF.y-rC.y*uWkF.x)>0.0?7.0:0.0;' +
    'float sl=0.55+0.45*sin(uTime*1.9+aC*1.1+sC);float wl=wb*(0.6+0.4*sl)*(0.4+0.6*ns(vec2(aC*0.9+sC,uTime*0.25)));' +
    'foam=max(foam,0.6*uWkF.w*smoothstep(-0.35,-0.05,dC)*(1.0-smoothstep(0.3*wl,wl,dC))*(0.55+0.45*ns(vec2(aC*2.7+sC+3.0,uTime*0.6))));}}\n#endif\n' +
    'if(uDbg>0.5){gl_FragColor=vec4(vec3(clamp(foam,0.0,1.0)),1.0);return;}' +
    'col=mix(col,fc,clamp(foam,0.0,1.0)*0.85);gl_FragColor=vec4(fin(col,vW),1.0);}');
  const terFS = q => SUNV('#extension GL_OES_standard_derivatives : enable\n#define MATQ ' + q + '\nprecision highp float;uniform vec3 uSun;uniform vec3 uSunCol;uniform vec3 uAmb;uniform vec3 uGnd;uniform vec3 uFog;uniform float uFogD;uniform vec4 uHole;uniform vec4 uNSea;' +
    'uniform sampler2D uGround;uniform sampler2D uLand;uniform vec4 uGRect;uniform float uGOn;uniform float uLOn;uniform float uTideY;uniform float uSwash;uniform vec3 uSand;uniform vec2 uWet;uniform float uExpo;varying vec3 vW;varying vec3 vC;varying vec3 vN;varying vec3 vP;varying float vS;varying vec4 vM;varying vec4 vV;uniform vec4 uMP;uniform vec4 uMQ;uniform sampler2D uDtm;uniform vec4 uDRect;uniform float uDOn;uniform vec4 uDOld;uniform float uDFade;' + NOISE + PLG + AIR +
    // nw: value noise on a lattice that repeats every N cells; tn: from above on flat ground and from the side on a steep face (c cells per
    // 4096 m across, o an offset); sn: the side projections only, kh cells per 4096 m along the face and kv a metre up it (0.5 where flat)
    'float nw(vec2 p,vec2 N){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.0-2.0*f);vec2 a=i-N*floor((i+0.5)/N),b=i+1.0-N*floor((i+1.5)/N);return mix(mix(hs(a),hs(vec2(b.x,a.y)),u.x),mix(hs(vec2(a.x,b.y)),hs(b),u.x),u.y);}' +
    'float tn(vec3 q,float c,vec3 w,float o){vec3 p=q*(c/4096.0)+o;vec3 v=max(w-0.03,0.0);float r=0.0;if(v.y>0.0)r+=v.y*nw(p.xz,vec2(c));if(v.x>0.0)r+=v.x*nw(p.zy,vec2(c,8192.0));if(v.z>0.0)r+=v.z*nw(p.xy,vec2(c,8192.0));return r/(v.x+v.y+v.z);}' +
    'float sn(vec3 q,float kh,float kv,vec3 w,float o){float k=kh/4096.0;vec3 v=max(w-0.03,0.0);float r=0.0;if(v.x>0.0)r+=v.x*nw(vec2(q.z*k+o,q.y*kv),vec2(kh,8192.0));if(v.z>0.0)r+=v.z*nw(vec2(q.x*k+o+17.0,q.y*kv),vec2(kh,8192.0));return v.x+v.z>0.0?r/(v.x+v.z):0.5;}' +
    '\n#define FD(k) (1.0-smoothstep(0.25,0.75,fp*(k)))\n' +
    // REL: the procedural relief (4.11b2); off from 02.12.2026 (Jonas: «Behold bare rettingen» while the relief is reworked), «#rel1» in
    // the address turns it on for comparison
    '\n#define REL ' + (/rel1/.test(location.hash) ? 1 : 0) + '\n' +
    // the ground near the water is cut where the shore texture (buildLandMask: the foreshore's own height, h = r * 8 - 4) lies under
    // the tide, so the waterline is the coast's own line at high water and the foreshore's at ebb, whatever the mesh's cells
    // the near grid's bed under the water outside the near pass's sea (uNSea, 17-draw.js nearIn: the band of a near-terrain cell along the
    // square's edge) is cut, so the far pass's sea under it is seen there; drawn, it was a short pale line on the water by an islet at
    // the edge from 12 km (5.20s, Ø9 F7 12.11.2026). Elsewhere uNSea is the whole plane
    'void main(){if(vW.x>uHole.x&&vW.x<uHole.z&&vW.z>uHole.y&&vW.z<uHole.w)discard;if(vP.y<uTideY){float mg=2.0+0.004*length(vW);if(vW.x<uNSea.x+mg||vW.x>uNSea.z-mg||vW.z<uNSea.y+mg||vW.z>uNSea.w-mg)discard;}vec2 luv=(vW.xz-uGRect.xy)*uGRect.zw;' +
    'if(uLOn>0.5&&vP.y>uTideY-3.5&&vP.y<uTideY+4.0&&luv.x>0.0&&luv.y>0.0&&luv.x<1.0&&luv.y<1.0&&texture2D(uLand,luv).r*8.0-4.0<uTideY-uSwash)discard;vec2 wp=mod(vP.xz,4096.0);float d=length(vW);float det=1.0-smoothstep(900.0,5000.0,d);' +
        // the ground's own surface (Jonas 18.10.2026: terrain first, and smooth on every device): the vertex colour is the vegetation, and
    // vM carries the weights of rock, wood, snow and a harbour's fill from recolor. MATQ 0 blends them plainly (the low quality, as before);
    // MATQ 1 sharpens the rock and snow edges with noise and drifts the tone over hundreds of metres so no two hillsides match; MATQ 2 adds
    // the close detail inside about a kilometre: the rock's joints and lichen over three projections (so a cliff is not smeared from above),
    // the grass in tufts, heather on the drier slopes, bog on the flat low ground, pebbles where the rock breaks up
    // Every noise here wraps with the fold of the world coordinates (wp, 4096 m): nw is value noise whose lattice repeats every N cells,
    // and each scale is a whole number of cells per 4096 m, so there is no line where the pattern jumps (before, every ns(wp ...) had a
    // seam on each 4096 m line of the grid, straight across the mountains). tw: the triplanar weights from the normal; tn reads a noise from
    // above on flat ground and from the side on a steep face (before, everything was read from above, and on a cliff the pattern ran down
    // the face in streaks; the rock zones and the turf ledges were read in a frame turned by the normal over the whole 4096 m coordinate,
    // so a face that turned a few degrees swept the pattern through many periods: the marbled swirls, Jonas' pictures 01.12.2026).
    // (the vegetation's tone and the snow edge's noise are read from above and fade to neutral on a face, tw.y: cheaper, 02.12.2026)
    // fp: the size of a pixel on the ground (m); FD(k) fades a noise of k cells a metre out before it is smaller than a pixel, so detail
    // stays as far as it can be seen and never shimmers.
    'vec3 n=normalize(vN);float st=1.0-n.y;float h=vP.y;vec3 tw=abs(n);tw=tw*tw*tw*tw;tw/=tw.x+tw.y+tw.z;vec3 P3=vec3(wp.x,vP.y,wp.y);' +
    'float fp=max(length(dFdx(vW)),length(dFdy(vW)));' +
    '\n#if MATQ>0\n' +
    'vec3 c=vC*(0.92+0.16*mix(0.5,nw(wp*0.0180664+2.0,vec2(74.0)),tw.y));' +
    '\n#else\n' +
    'vec3 c=vC*(0.92+0.16*nw(wp*0.0180664+2.0,vec2(74.0)));' +
    '\n#endif\n' +
    'float b1=nw(wp*0.0449219,vec2(184.0))-0.5;float b2=nw(wp.yx*0.0449219+13.0,vec2(184.0))-0.5;float b3=nw(wp*0.0109863+5.0,vec2(45.0))-0.5;' +
    'float R=vM.x;float S=vM.z;vec3 rc=vec3(0.33,0.35,0.37);vec3 sc=vec3(0.9,0.92,0.95);' +
    '\n#if MATQ>0\n' +
    'float mv=nw(wp*0.0019531+0.5,vec2(8.0))-0.5;float mv2=tn(P3,32.0,tw,9.5)-0.5;c*=(1.0+mv*0.14+mv2*0.07)*vec3(1.0+mv2*0.06,1.0,1.0-mv2*0.06);' +
    // Rock where the ground steepens, without the camouflage (Jonas 18.10.2026: «Hva er greia med disse mønstrene?»): no pattern at 20-60 m;
    // broad zones of about 160 m (stretched uMQ.z down the fall line on a face) shift the rock weight softly, the geometry's own steepness
    // adds to it, a fine pattern of slabs and tussocks (1.5-4 m) breaks the edge where it can be seen, and on the steep faces thin ledges of
    // turf along the contours. uMP: zone amplitude, ledge amplitude, fine amplitude, steepness gain. uMQ: the fine threshold's width, the
    // snow's warp, the stretch down the fall line. MATP in JS, G3._debug.matp
    'float zone=tn(vec3(P3.x,P3.y/uMQ.z,P3.z),26.0,tw,41.0)-0.5;float steep=smoothstep(0.45,0.72,st);float sd=clamp((tw.x+tw.z-0.06)/0.94,0.0,1.0);' +
    'float Rg=R+zone*uMP.x+(st*1.1-0.5)*uMP.w;' +
    'float f1=0.0,f2=0.0;if(fp<3.0){f1=(nw(wp*0.25+21.0,vec2(1024.0))-0.5)*FD(0.25);f2=(nw(wp*0.6999512+3.0,vec2(2867.0))-0.5)*FD(0.7);}float fine=(f1+0.5*f2)*uMP.z*tw.y*(1.0-smoothstep(200.0,700.0,d));' +
    'float ledge=0.0;if(fp<4.5&&steep>0.0)ledge=(sn(P3,102.0,0.1666667,tw,17.0)-0.5)*uMP.y*steep*FD(0.1666667);' +
    'R=clamp(smoothstep(0.5-uMQ.x,0.5+uMQ.x,Rg+fine-max(ledge,0.0)*2.0)*smoothstep(2.0,3.2,h)*(1.0-vM.w)+R*(1.0-smoothstep(2.0,3.2,h)),0.0,1.0);' +
    'float sw=((nw(wp*0.027832+27.0,vec2(114.0))-0.5)+0.5*(nw(wp*0.0908203+8.0,vec2(372.0))-0.5)*FD(0.091))*tw.y*det;' +
    // the rock's relief (m), what the light falls on: buttresses some 50 m wide and gullies some 11 m wide running down the fall line, read
    // on the side projections (a face's vertical is its fall line), and benches about 9 m apart along the contours; on the face only (sd)
    // a sharpened line is several times finer than its noise's cell, so each is faded at about four times the cell's frequency; the gullies
    // come in clusters (gm, some 100 m across and 300 m tall) and in two sizes, some 30 m apart for the far view and 11 m close in
    '\n#if REL\n' +
    'float bu=sn(P3,82.0,0.006,tw,3.0);float gm=0.0;if(sd>0.01&&fp<5.7)gm=smoothstep(0.38,0.72,sn(P3,41.0,0.003,tw,51.0));' +
    'float g0=0.0,g1=0.0;if(sd>0.01&&fp<5.7){g0=sn(P3,137.0,0.005,tw,7.0+(gm-0.5)*4.0);if(fp<2.1)g1=sn(P3,369.0,0.012,tw,29.0+(g0-0.5)*5.0+(bu-0.5)*3.0);}float gw=0.16+0.2*bu;' +
    'float gch=((1.0-smoothstep(0.0,gw+0.06,abs(g0-0.5)))*0.8*FD(0.13)+(1.0-smoothstep(0.0,gw,abs(g1-0.5)))*0.35*FD(0.36)*(0.4+0.6*gm))*gm*sd;' +
    'float bn=0.0;if(sd>0.01&&fp<2.7)bn=smoothstep(0.35,0.65,sn(P3,164.0,0.11,tw,23.0))*FD(0.28)*sd;' +
    'float hr=(bu*bu*(3.0-2.0*bu)-0.5)*6.0*FD(0.04)*sd-gch*2.0+(bn-0.5*FD(0.28)*sd)*0.8;' +
    '\n#else\n' +
    'float gch=0.0,bn=0.0,hr=0.0;' +
    '\n#endif\n' +
    // snow lies in the gullies and on the benches of a face it slides off elsewhere (the white couloirs of a winter cliff)
    'float sv=smoothstep(0.3,0.7,S);S=smoothstep(0.3,0.7,S+sw*uMQ.y)*(1.0-smoothstep(0.5,0.8,st)*0.8);S=max(S,sv*steep*(gch*0.75+bn*0.45));' +
    'sc*=0.97+0.06*mix(0.5,nw(wp*0.3000488,vec2(1229.0)),FD(0.3));rc*=0.9+0.2*(mv2+0.5)+0.2*zone;' +
    '\n#if MATQ>1\n' +
    // close in (MATQ 2): the finer gullies, the 3 m blocks and their joints over three projections (one noise per projection gives both
    // the joints, where it crosses its middle, and the blocks' tone, its value), and the scree: stones on rock lying at the angle of repose
    // (about 30-40 degrees, st 0.10-0.27); all relief, so it is lit, and faded by the pixel's size
    'float ny=0.5,nx=0.5,nz=0.5;if(fp<2.6&&(REL>0||d<700.0)){ny=nw(wp*0.3500977,vec2(1434.0));nx=nw(vec2(wp.y,vP.y)*0.3500977+3.0,vec2(1434.0,8192.0));nz=nw(vec2(wp.x,vP.y)*0.3500977+6.0,vec2(1434.0,8192.0));}' +
    'float fb=FD(0.35);float j=tw.y*abs(ny-0.5)+tw.x*abs(nx-0.5)+tw.z*abs(nz-0.5);float crack=(1.0-smoothstep(0.0,0.035,j))*FD(2.0);float blk=mix(0.5,tw.y*ny+tw.x*nx+tw.z*nz,FD(0.5));' +
    '\n#if REL\n' +
    'float gu2=0.0;if(sd>0.01&&fp<0.75)gu2=sn(P3,1024.0,0.035,tw,11.0);float gch2=(1.0-smoothstep(0.0,0.3,abs(gu2-0.5)))*FD(1.0)*gm*sd;' +
    'float scr=smoothstep(0.08,0.12,st)*(1.0-smoothstep(0.24,0.3,st))*smoothstep(12.0,18.0,h);float sto=0.0;if(fp<1.5)sto=(nw(wp*0.8000488+5.0,vec2(3277.0))-0.5)*FD(0.8);' +
    'hr+=(blk-0.5)*0.9-crack*0.3*FD(7.0)-gch2*0.4+sto*0.55*scr*tw.y;' +
    '\n#else\n' +
    'float scr=0.0,sto=0.0;' +
    '\n#endif\n' +
    // the colour detail below (heath, bog, lichen, the blocks' tone) is made for the near ground and keeps its reach of 700 m: carried to
    // 2.5 km its patches read as pale camouflage over a whole fell (tried 01.12.2026); the relief above is what reaches far
    'float det1=fb*(1.0-smoothstep(200.0,700.0,d));' +
    'if(det1>0.0){vec3 c0=c,r0=rc;' +
    'float lic=smoothstep(0.06,0.22,f1)*(1.0-smoothstep(0.4,0.7,st))*step(6.0,h);' +
    'float peb=hs(floor(wp*1.5));rc=rc*(0.86+0.28*blk)*(1.0-crack*0.45)*(1.0+(peb-0.5)*1.2*R*(1.0-R));rc=mix(rc,vec3(0.56,0.58,0.46),lic*0.5);' +
    'rc=mix(rc,rc*(0.8+0.5*(sto+0.5)),scr*0.6);' +
    'float tf=(f1+0.5)+(f2+0.5)*0.5;float nh=nw(wp*0.0625+5.0,vec2(256.0));float heath=smoothstep(0.5,0.75,nh)*smoothstep(0.05,0.2,st)*(1.0-vM.y);' +
    'float bog=smoothstep(0.58,0.78,nw(wp*0.015625+11.0,vec2(64.0)))*(1.0-smoothstep(0.03,0.1,st))*smoothstep(70.0,20.0,h)*step(4.0,h)*(1.0-vM.y);' +
    // where the land cover is known (vV: the bog's, the field's and the heath's shares, and 1 + the lichen fell's; 0 where unknown, G1):
    // the heather where the heath is, the bog where the bog is (with its dark pools and sedge tussocks), the lichen's pale carpet broken by
    // stones, and the tram lines of a field, turned per field
    'float kn=step(0.5,vV.w);float mo=max(vV.w-1.0,0.0);' +
    'heath=mix(heath,smoothstep(0.38,0.72,nh)*vV.z*(1.0-vM.y),kn);' +
    'float wet=smoothstep(0.15,0.65,vV.x)*(1.0-smoothstep(0.1,0.28,st));bog=mix(bog,wet*(0.75+0.25*smoothstep(0.3,0.7,nw(wp*0.041748+11.0,vec2(171.0)))),kn);' +
    'c*=1.0+(tf-0.75)*(0.24-vM.y*0.12);c=mix(c,c*vec3(0.92,0.78,0.86),heath*0.6);c=mix(c,vec3(0.4,0.37,0.2)*(0.9+0.2*tf),bog*0.55);' +
    'float pool=kn*smoothstep(0.66,0.72,nw(wp*0.0715332+3.0,vec2(293.0))+f2*0.12)*smoothstep(0.55,0.9,vV.x)*(1.0-smoothstep(0.04,0.1,st));c=mix(c,vec3(0.07,0.08,0.08),pool*0.85);' +
    'c=mix(c,vec3(0.72,0.72,0.62)*(0.85+0.3*f2),kn*mo*smoothstep(0.42,0.6,nw(wp*0.3000488+7.0,vec2(1229.0)))*0.55);' +
    'vec2 fc=floor(wp*(45.0/4096.0));float fa=hs(fc)*3.1416;vec2 fd=vec2(cos(fa),sin(fa));float tram=abs(fract(dot(wp,fd)/18.0)-0.5);' +
    'c*=1.0-kn*smoothstep(0.2,0.6,vV.y)*(0.06*(0.5+0.5*sin(dot(wp,fd)*2.0944))+0.07*(1.0-smoothstep(0.01,0.03,tram)));' +
    'c=mix(c0,c,det1);rc=mix(r0,rc,det1);}' +
    '\n#endif\n' +
    // the relief's own colour: the gullies darker and wet-stained, the buttresses a little lighter; then the height H (the ground's broad
    // undulation from b1-b3 everywhere, the rock's relief where the rock is and less under snow) bends the normal per pixel by the surface
    // gradient of H (Mikkelsen 2020: dFdx/dFdy of H and of the position, valid on any face), so the gullies, benches, blocks and stones take
    // the sun and the shade. Before, b1-b3 tilted the normal sideways by a noise read from above, so on a cliff the light ran in streaks.
    'rc*=(0.86+0.28*clamp(0.5+hr*0.07,0.0,1.0))*(1.0-0.22*gch);' +
    'float H=b3*2.6*FD(0.011)*tw.y+hr*R*(1.0-0.6*S);' +
    'vec3 sx=dFdx(vW),sy=dFdy(vW);vec3 r1=cross(sy,n),r2=cross(n,sx);float dt=dot(sx,r1);' +
    'vec3 sg=sign(dt)*(dFdx(H)*r1+dFdy(H)*r2)/max(abs(dt),1e-6);sg*=min(1.0,1.2/max(length(sg),1e-6))*smoothstep(0.03,0.12,abs(dt)/max(length(sx)*length(sy),1e-6));n=normalize(n-sg);' +
    '\n#else\n' +
    // MATQ 0: the old sideways tilt, on flat and sloping ground only (tw.y), so a cliff is plain and not streaked
    'n=normalize(n+vec3(b1*0.5+b3,0.0,b2*0.5-b3*0.6)*(0.2+st*0.7)*det*tw.y);' +
    '\n#endif\n' +
    // the detail map from the terrain model (DTM D3, steg 187, 03.12.2026; 4.11b3; the window DTMW in 17-draw.js, on High and Ultra only,
    // so compiled for MATQ 2 alone): the real ground's normal at 10 m takes over the mesh's, its share of the sky dims the sky's light,
    // its steep faces are bare rock and shed their snow, and the snow stays in its gullies (the curvature, the alpha 128-255, concave < 0;
    // where the alpha is under 0.5 it is blended with «no data», which would read as concave, so the curvature fades out there).
    // Its weight dw falls to the mesh's normal softly over the window's last 0.06 (uv, about 600 m), where it has no data (alpha 0, as
    // the window's mipmaps keep it), and, for DTMFADE after a new window takes over, where the old one did not reach (uDOld, uDFade)
    'float dAO=1.0;' +
    '\n#if MATQ>1\n' +
    'if(uDOn>0.5){vec2 du=(vW.xz-uDRect.xy)*uDRect.zw;vec4 dt4=texture2D(uDtm,clamp(du,0.0,1.0));vec2 dm=min(du,1.0-du);vec2 dq=(vW.xz-uDOld.xy)*uDOld.zw;vec2 dn=min(dq,1.0-dq);' +
    'float dw=smoothstep(0.0,0.06,min(dm.x,dm.y))*mix(smoothstep(0.0,0.06,min(dn.x,dn.y)),1.0,uDFade)*smoothstep(0.3,0.48,dt4.a);' +
    'if(dw>0.0){vec3 nd=vec3(dt4.r*2.0-1.0,0.0,dt4.g*2.0-1.0);nd.y=sqrt(max(1.0-dot(nd.xz,nd.xz),0.0));n=normalize(mix(n,nd,dw*0.9));float dst=1.0-nd.y;float dcv=clamp((dt4.a*255.0-191.5)/63.5,-1.0,1.0)*dw*smoothstep(0.46,0.5,dt4.a);dAO=mix(1.0,dt4.b,dw);' +
    'float de=(nw(wp*0.0908203+31.0,vec2(372.0))-0.5)*0.16+(nw(wp*0.3500977+17.0,vec2(1434.0))-0.5)*0.08*FD(0.35);float dsx=dst+de;' +
    'R=max(R,smoothstep(0.3,0.42,dsx)*dw*smoothstep(2.0,3.2,h));S*=1.0-smoothstep(0.33,0.41,dsx+min(dcv,0.0)*0.4)*dw*0.95;rc*=(1.0+dcv*0.3)*(0.85+0.3*(de/0.24+0.5));}}' +
    '\n#endif\n' +
    'c=mix(c,rc,R);c=mix(c,sc,S);vec2 uv=(vW.xz-uGRect.xy)*uGRect.zw;float ins=step(0.0,uv.x)*step(0.0,uv.y)*step(uv.x,1.0)*step(uv.y,1.0);float ef=smoothstep(0.0,0.06,min(min(uv.x,uv.y),min(1.0-uv.x,1.0-uv.y)));' +
'float sand=(1.0-smoothstep(1.2,2.1,h+b1*0.8))*step(0.05,h);c=mix(c,mix(vec3(0.47,0.46,0.42),uSand,max(step(0.8,uSand.b),smoothstep(0.53,0.62,vC.r))),sand*0.7);' +   // (sand where the land cover has it, grey shingle elsewhere; under the snow, white: steg 330)
    // the tidal zone along the whole coast: rockweed up to about the high water and a pale band of barnacles above it, never under
    // snow (Jonas 07.10.2026: «det ser litt dumt ut når den eneste plassen det er tang og rur i verden er rundt stolpene til naustet»)
    // G10: by the exposure to the open sea (uExpo, the core's expo where the boat is): in a sheltered fjord the rockweed grows thick
    // and a little higher, on an open coast it is thinner and the barnacles' pale band climbs with the splash
    'float wtop=mix(1.65,1.25,uExpo),btop=mix(1.85,2.7,uExpo);' +
    'float tg=nw(wp*0.3500977,vec2(1434.0));float wd=(1.0-smoothstep(wtop-0.6,wtop,h+b2*0.6))*step(-0.6,h);c=mix(c,mix(vec3(0.22,0.19,0.1),vec3(0.32,0.28,0.14),tg),wd*mix(0.95,0.75,uExpo));' +
    'float br=smoothstep(wtop-0.5,wtop-0.05,h+b2*0.6)*(1.0-smoothstep(btop-0.55,btop,h+b1*0.8));c=mix(c,vec3(0.5,0.49,0.45)*(0.8+0.4*tg),br*mix(0.4,0.65,uExpo));' +
    // over the barnacles the dark belt of the black lichen, where the splash reaches and no further (steg 330; the barnacles were nearly white, and
    // from the boat the belt read as snow along every shore)
    'float bl=smoothstep(btop-0.75,btop-0.3,h+b1*0.8)*(1.0-smoothstep(btop-0.1,btop+0.7,h+b2*0.9));c=mix(c,c*0.52,bl*(0.45+0.5*tg));' +
    'if(uGOn>0.5&&ins>0.5){vec4 g=texture2D(uGround,uv);c=mix(c,g.rgb,g.a*ef);}' +
    // G6: wet ground (uWet.x, env.wet) is darker, the rock and the foreshore most and the grass least, not under snow, with the sun's
    // sheen on it
    'float wf=uWet.x*(1.0-S)*(0.3+0.7*max(R,1.0-smoothstep(1.0,2.5,h)));c*=1.0-0.3*wf;' +
    'float dif=max(dot(n,uSun),0.0)*mix(0.08,1.0,smoothstep(0.15,0.85,vS));vec3 amb=mix(uGnd,uAmb,n.y*0.5+0.5)*(0.25+0.75*dAO);vec3 col=c*(amb+uSunCol*dif+pLit(vW,n));' +
    'vec3 V=normalize(-vW);col+=uSunCol*pow(max(dot(reflect(-uSun,n),V),0.0),40.0)*wf*0.45*smoothstep(0.15,0.85,vS)*(1.0-smoothstep(300.0,1500.0,d));' +
    'gl_FragColor=vec4(fin(col,vW),1.0);}', true);
  const SKY_VS = 'attribute vec2 aP;varying vec2 vP;void main(){vP=aP;gl_Position=vec4(aP,0.9999,1.0);}';
  const SKY_FS = 'precision highp float;uniform vec3 uF;uniform vec3 uR;uniform vec3 uU;uniform vec2 uTan;uniform vec3 uZen;uniform vec3 uHor;uniform vec3 uSunD;uniform vec3 uSunCol;' +
    'uniform vec3 uCX;uniform vec3 uCY;uniform vec3 uCP;uniform float uPx;uniform float uCloud;uniform vec2 uCloudOff;uniform float uTime;uniform float uStars;uniform float uAur;uniform float uDay;uniform vec2 uWindDir;uniform vec3 uMoonD;uniform float uMoonA;uniform float uAirOn;varying vec2 vP;' + NOISE +
    'float cq5(vec2 p){p=mod(p,289.0);vec2 i=floor(p),f=p-i;vec2 u=f*f*f*(f*(f*6.0-15.0)+10.0);vec2 j=mod(i+1.0,289.0);return mix(mix(hs(i),hs(vec2(j.x,i.y)),u.x),mix(hs(vec2(i.x,j.y)),hs(j),u.x),u.y);}' +
    'float cfbm(vec2 p){const mat2 R=mat2(0.8,-0.6,0.6,0.8);float a=cq5(p)*0.6;p=R*p*2.3+5.2;a+=cq5(p)*0.3;p=R*p*2.2+1.7;return a+cq5(p)*0.1;}' +
    'vec3 tone(vec3 c){vec3 e=max(c-0.8,0.0);return min(c,vec3(0.8))+0.2*(1.0-exp(-e/0.2));}' +
    // the aurora's line across the sky plane: wide arcs, S-folds, small ripples and a tighter curl that wanders along it
    // lod fades the small folds and the curl where the samples along the ray stand too far apart to follow them (low in the sky)
    'float aFold(float x,float fk,float T,float lod){float xc=5.0*sin(T*0.007+fk*5.0);float q=x-xc;' +
    'return 1.1*sin(x*0.16+T*0.012+fk*2.1)+0.55*sin(x*0.37-T*0.02+fk*4.7)+lod*(0.3*sin(x*0.9+T*0.05+fk)+0.9*exp(-q*q*0.12)*sin(q*1.6))+0.6*(ns(vec2(x*0.22-T*0.015,fk*7.0))-0.5);}' +
    'void main(){vec3 d=normalize(uF+vP.x*uTan.x*uR+vP.y*uTan.y*uU);float h=clamp(d.y,0.0,1.0);vec3 col=mix(uHor,uZen,pow(h,0.55));' +
    'float sd=max(dot(d,uSunD),0.0);col+=uSunCol*(pow(sd,12.0)*0.35+smoothstep(0.9993,0.99965,sd)*2.5)*(1.0-uCloud*0.9);' +
    // the sky's light by the sun (G5, with the air on): a broad warm glow low over the horizon towards the sun, the sky a little deeper
    // blue away from it, and at sunrise and sunset the earth's shadow (dark blue) low opposite the sun with the pink belt over it
    'if(uAirOn>0.5){float cl=1.0-uCloud*0.85;col+=uSunCol*pow(sd,4.0)*0.14*(1.0-h)*cl;col*=1.0-0.07*(1.0-sd)*h*cl;' +
    'vec2 sh=normalize(uSunD.xz+vec2(1e-4,0.0));float anti=max(-dot(normalize(d.xz+vec2(1e-4,0.0)),sh),0.0);float tw=exp(-(uSunD.y/0.07)*(uSunD.y/0.07))*cl*anti*anti;' +
    'col=mix(col,col*vec3(0.62,0.66,0.85),tw*(1.0-smoothstep(0.0,0.06,h))*0.7);col+=vec3(0.22,0.1,0.13)*tw*smoothstep(0.03,0.08,h)*(1.0-smoothstep(0.1,0.24,h));}' +
    // the night sky (Jonas 09.10.2026: «litt mer realistisk og spektakulær ... Litt som i spillet skyrim»): the stars and the Milky Way
    // stand where they are on the real sky and turn round the pole star with the sidereal time (uCX/uCY/uCP: the equator's RA 0h and
    // 6h and the pole, from the boat's latitude and longitude). Stars are round points a pixel or two wide (uPx), many faint and few bright,
    // white with blue and orange ones, twinkling more low in the sky; the northern Milky Way (Cassiopeia, Cygnus) a band with dark dust
    // lanes and faint coloured clouds; and a faint green airglow along the horizon
    'if(uStars>0.01&&d.y>-0.02){vec3 s=vec3(dot(d,uCX),dot(d,uCY),dot(d,uCP));float hz=smoothstep(-0.02,0.1,d.y);' +
    'vec3 G=vec3(-0.868,-0.198,0.456),C=vec3(-0.055,-0.873,-0.484);float gb=dot(s,G),gl=dot(s,C)*0.5+0.5;' +
    'float mwn=ns(s.xy*5.0+s.z*3.1)*0.55+ns(s.yz*11.0+s.x*2.3)*0.3+ns(s.zx*23.0)*0.15;' +
    'float band=exp(-gb*gb/(0.03+0.02*mwn))*(0.45+0.55*gl);float dust=exp(-pow(gb-0.035*(mwn-0.5),2.0)/0.0016)*smoothstep(0.35,0.7,mwn);' +
    'float mw=band*(0.35+0.9*mwn)*(1.0-0.75*dust);' +
    'vec3 mwc=mix(vec3(0.42,0.48,0.72),vec3(0.75,0.62,0.55),gl)+vec3(0.25,0.05,0.3)*smoothstep(0.55,0.85,ns(s.xy*3.0+7.0))+vec3(0.0,0.12,0.22)*smoothstep(0.55,0.85,ns(s.yz*3.4+2.0));' +
    'col+=mwc*mw*0.12*uStars*hz;' +
    'vec3 a=abs(s);vec3 fc;vec2 uv;if(a.x>a.y&&a.x>a.z){uv=s.yz/a.x;fc=vec3(sign(s.x),0.0,0.0);}else if(a.y>a.z){uv=s.xz/a.y;fc=vec3(0.0,sign(s.y),0.0);}else{uv=s.xy/a.z;fc=vec3(0.0,0.0,sign(s.z));}' +
    'vec3 st=vec3(0.0);for(int L=0;L<2;L++){float sc=L==0?70.0:210.0;vec2 pp=uv*sc;vec2 cl=floor(pp);vec2 fr=pp-cl;' +
    'vec3 r3=fract(vec3(cl.xyx+fc.xyz*17.0+float(L)*31.0)*vec3(0.1031,0.1030,0.0973));r3+=dot(r3,r3.yzx+33.33);r3=fract((r3.xxy+r3.yzz)*r3.zyx);' +
    'float m=L==0?smoothstep(0.965,1.0,r3.z)*smoothstep(0.965,1.0,r3.z)*2.4:smoothstep(0.87,1.0,r3.z)*(0.22+0.9*mw);' +
    'if(m>0.02){vec2 sp=0.2+0.6*r3.xy;float dd=length(fr-sp)/sc;float rr=uPx*(0.75+0.9*min(m,2.0));' +
    'float tw=1.0+(0.35+0.4*(1.0-hz))*sin(uTime*(3.0+r3.x*5.0)+r3.y*60.0)*step(0.3,m);' +
    'vec3 sc3=mix(vec3(0.72,0.82,1.0),vec3(1.0,0.82,0.6),smoothstep(0.35,1.0,r3.x));if(r3.y<0.12)sc3=vec3(0.65,0.75,1.0);' +
    'st+=sc3*m*tw*exp(-dd*dd/(rr*rr));}}' +
    'col+=st*uStars*hz*0.85;' +
    'col+=vec3(0.012,0.04,0.022)*uStars*exp(-((d.y-0.07)/0.07)*((d.y-0.07)/0.07));}' +
    'if(uMoonA>0.01){float md=dot(d,uMoonD);float R=0.0095;if(md>cos(R*1.6)){vec3 up=abs(uMoonD.y)>0.99?vec3(1.0,0.0,0.0):vec3(0.0,1.0,0.0);vec3 rx=normalize(cross(up,uMoonD));vec3 ry=cross(uMoonD,rx);vec2 q=vec2(dot(d-uMoonD*md,rx),dot(d-uMoonD*md,ry))/R;float r2=dot(q,q);' +
    'if(r2<1.0){vec3 n=normalize(q.x*rx+q.y*ry-sqrt(1.0-r2)*uMoonD);float lit=smoothstep(-0.05,0.08,dot(n,uSunD));float mare=0.82+0.18*ns(q*3.0+7.0);col=mix(col,vec3(0.93,0.93,0.88)*mare*(0.06+0.94*lit),uMoonA*(1.0-uCloud*0.85));}' +
    'else col+=vec3(0.55,0.6,0.7)*uMoonA*0.06*exp(-(r2-1.0)*0.6)*(1.0-uCloud);}}' +
    // the aurora (Jonas' list 04.10.2026, «realistiske draperier med stråler»; tilbakemelding #56, 09.10.2026: «Ser bare ut som et langt
    // teppe som henger på himmelen i en rett linje»): each curtain is a sheet standing on a line across the sky plane (x along the magnetic
    // east-west, 12° from the grid, y north), and the line bends: wide arcs, S-folds and a tighter curl that wanders (aFold), so no curtain
    // runs straight. A ray is followed up through the curtains' heights (its track on the plane is a straight line from the eye) in nine
    // steps and lights the sheet wherever it crosses the bent line, so a fold seen from the side shows twice, as real ones do. The sheet is
    // brightest seen edge on (by the bent line's own normal), its lower edge undulates, and it comes and goes in pieces along its length,
    // so the arcs end in the sky instead of running from horizon to horizon. Rays stand along the field lines and shimmer; green
    // (557.7 nm oxygen) from the lower edge, red (630 nm) high up, a purple fringe under a strong one. Stronger activity brings the
    // curtains south, overhead (core auroraAt: activity, darkness, clouds and how far north the boat is).
    'if(uAur>0.01&&d.y>0.004){vec2 E=vec2(0.978,0.208),N=vec2(-E.y,E.x);vec2 g=d.xz/max(d.y,0.004);float gE=dot(g,E),gN=dot(g,N),T=uTime;vec3 acc=vec3(0.0);' +
    // the sheets have a soft thickness, at least as wide as the step along the ray on the plane (no gaps, no hard outlines however the
    // sheet is seen; Jonas 09.10.2026: «bra i noen vinkler, men helt jævlig i andre ... litt mer blurry»). Each sample adds the glow of the
    // sheet's own depth there, scaled so a sheet crossed square on gives the same light at any thickness, and more the longer the ray runs
    // inside it (edge on), which the soft sheet limits by itself
    'float gl=length(g),stp=0.22,dd=gl*stp,w=max(0.14,dd*0.75),lod=1.0-smoothstep(0.35,1.1,dd);' +
    'for(int k=0;k<3;k++){float fk=float(k);float c0=-2.6-fk*1.1+uAur*1.9+0.35*sin(T*0.011+fk*2.3);' +
    'for(int i=0;i<12;i++){float alt=0.9+float(i)*stp;float u=alt*gE;float F=gN*alt-c0-aFold(u,fk,T,lod);' +
    'if(abs(F)<w*2.3){float lo=1.0+0.2*(ns(vec2(u*0.55+T*0.02,fk*3.0+5.0))-0.5)*2.0;' +
    'float hp=smoothstep(lo-0.2,lo+0.06,alt)*(exp(-(alt-lo)*1.5)+0.16*smoothstep(lo+0.6,lo+1.6,alt)*(1.0-smoothstep(2.6,3.3,alt)));' +
    'if(hp>0.003){float seg=smoothstep(0.2,0.55,ns(vec2(u*0.11+fk*11.0,T*0.004+fk)));' +
    'float r=ns(vec2(u*3.2+T*0.22+fk*13.0,fk))*0.7+ns(vec2(u*8.0-T*0.4,fk+3.0))*0.3;r=0.3+0.95*r*r;' +
    'float pulse=0.6+0.4*ns(vec2(u*0.35+T*0.09,fk*5.0+T*0.025));' +
    'vec3 hc=mix(vec3(0.16,1.0,0.48),vec3(0.75,0.16,0.42),smoothstep(lo+0.6,lo+1.6,alt))+vec3(0.45,0.0,0.55)*uAur*(1.0-smoothstep(lo-0.1,lo+0.1,alt));' +
    'float den=exp(-F*F/(w*w))*dd/w;acc+=hc*hp*r*pulse*seg*den*(1.0-fk*0.3)*0.5;}}}}' +
    'acc=acc/(1.0+0.35*max(acc.g,max(acc.r,acc.b)));' +
    'col+=acc*uAur*0.6*smoothstep(0.0,0.06,d.y)+vec3(0.03,0.16,0.08)*uAur*smoothstep(0.0,0.35,d.y)*(1.0-smoothstep(0.35,0.9,d.y))*0.35;}' +
    // the clouds' noise (30.10.2026, Jonas' pictures at sea: flat blocks with straight edges in the clouds on the tablet): the sample
    // runs to thousands (the drift's offset), where a GPU's hash loses its precision and neighbouring cells come out alike; so the
    // noise repeats every 289 cells and works on small numbers only, eases its cells with the quintic (no creases for the light's
    // difference to show), and each octave is turned against the last so their cells never line up
    'if(d.y>0.0){vec2 cp=d.xz/(d.y+0.08)*1.2+uCloudOff+160.0;float c=cfbm(cp);float cov=smoothstep(1.0-uCloud-0.05,1.0-uCloud+0.35,c);' +
    'vec3 cc=mix(uHor*0.85,vec3(0.9,0.92,0.95),0.35*uDay)*(0.3+0.7*uDay);' +
    // the clouds lit by the sun (G5, with the air on): the side of a cloud towards the sun is lit in the sun's colour (the density a step
    // towards the sun against here), a thick cloud's underside is dark, and the thin edges near the sun shine (the silver lining). Under a
    // full grey sky it stays the old flat grey
    'if(uAirOn>0.5){vec2 sv=normalize(uSunD.xz+vec2(1e-4,0.0))*0.18;vec2 cq=cp+sv;float c2=cfbm(cq);' +
    'float li=clamp(0.55+(c-c2)*3.0,0.0,1.0)*smoothstep(-0.05,0.15,uSunD.y+0.1);float thick=smoothstep(0.35,1.0,cov)*smoothstep(0.3,0.9,uCloud);' +
    'vec3 lc=mix(uHor*0.55+uZen*0.15,uSunCol*0.95+uZen*0.25,li)*(1.0-0.3*thick);lc+=uSunCol*pow(sd,8.0)*cov*(1.0-cov)*2.2;' +
    'cc=mix(lc,cc,smoothstep(0.75,0.98,uCloud));}' +
    'col=mix(col,cc,cov*smoothstep(0.0,0.12,d.y)*0.95);}' +
    'gl_FragColor=vec4(uAirOn>0.5?tone(col):col,1.0);}';
  const PT_VS = 'attribute vec3 aPos;attribute float aA;uniform mat4 uVP;uniform vec3 uOff;uniform float uSize;uniform float uPull;uniform float uMax;varying float vA;' +
    'void main(){vA=aA;vec3 r=aPos+uOff;r-=normalize(r+vec3(0.0,0.0,1e-4))*min(length(r)*0.5,uPull);vec4 p=uVP*vec4(r,1.0);gl_Position=p;gl_PointSize=clamp(uSize/max(p.w,0.1),1.0,uMax);}';
  const PT_FS = 'precision mediump float;uniform vec3 uCol;uniform float uRound;varying float vA;' +
    'void main(){float a=vA;if(uRound>0.5){vec2 c=gl_PointCoord-0.5;float r=dot(c,c);if(r>0.25)discard;a*=uRound>1.5?exp(-r*14.0)*(1.0-r*4.0):1.0-r*4.0;}gl_FragColor=vec4(uCol,a);}';

  // The clouds drift in real time, as the waves do (the world's 6x would make them a time-lapse): with the wind at their height, 1.5 times
  // the wind at the sea (over the sea the surface wind is some two-thirds of the wind above the friction layer) and veered 15 degrees
  // from it (the surface wind backs across the isobars towards the low), at least 2 m/s, over a deck at 1 500 m. The sky shader takes the
  // cloud plane at 1.2 units a unit of height, so a cloud moving v m/s moves 1.2 v / 1500 units a second; the offset is gathered frame by
  // frame and taken off the sample (the pattern then moves downwind), so a turn or a change of the wind never makes the sky jump.
  // (Before 19.10.2026 the offset was the wind's direction times the time since the start: the clouds drifted upwind at a fixed pace,
  // and a few degrees of veer moved the whole sky.)
  // m: the same drift in metres for the clouds' shadows on the ground (cloudV in AIR), folded at 32 768 m as the shader's noise repeats
  const CLD = {off:new Float32Array([0, 0]), m:[0, 0], veer:15 * Math.PI / 180, h:1500};
  function cloudStep(dt){
    const w = env.windDir || [0, -1], U = clamp(1.5 * (env.wind || 0), 2, 40), r = 1.2 * U / CLD.h * dt, c = Math.cos(CLD.veer), s = Math.sin(CLD.veer);
    CLD.off[0] -= (w[0] * c - w[1] * s) * r; CLD.off[1] -= (w[1] * c + w[0] * s) * r;
    CLD.m[0] = (CLD.m[0] - (w[0] * c - w[1] * s) * U * dt) % 32768; CLD.m[1] = (CLD.m[1] - (w[1] * c + w[0] * s) * U * dt) % 32768;
    for (let i = 0; i < 2; i++) if (Math.abs(CLD.off[i]) > 4096) CLD.off[i] -= Math.sign(CLD.off[i]) * 4096;   // (after days of play: a single jump)
  }
  // the celestial frame for the night sky: the pole at the boat's latitude, turned by the local sidereal time (GMST from the game's date)
  function skyFrame(u, Hh, tn, bv){
    const ll = natLL({x:bv.x / 1000, y:bv.z / 1000}), f = ll.lat * DEG, jd = (EPOCH + S.t * 6e4) / 864e5 + 2440587.5;
    const th = 2 * Math.PI * (0.779057273264 + 1.00273781191135448 * (jd - 2451545)) + ll.lon * DEG;
    const sf = Math.sin(f), cf = Math.cos(f), M = [0, cf, sf], E = [1, 0, 0], ct = Math.cos(th), st = Math.sin(th);
    gl.uniform3fv(u.uCX, [ct * M[0] - st * E[0], ct * M[1], ct * M[2]]); gl.uniform3fv(u.uCY, [st * M[0] + ct * E[0], st * M[1], st * M[2]]);
    gl.uniform3fv(u.uCP, [0, sf, -cf]); gl.uniform1f(u.uPx, 2 * tn / Math.max(Hh, 1));
  }
  // A fragment shader asks for highp only where the device has it (some phones' GPUs have mediump only there); a shader that fails
  // says which one, and whether the context was lost, since a lost context fails every compile with no log (the user's phone
  // 05.10.2026: «shadere: Error», nothing more)
  const FS_HP = '\n#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n';
  const glWhy = (log, nm) => nm + ': ' + (gl.isContextLost() ? 'konteksten er mistet' : (log && log.trim()) || 'ingen logg fra driveren');
  // the shaders are written in GLSL ES 1.00 (WebGL 1); on WebGL 2 (F1, 30.10.2026) they are turned into 3.00 word for word, as 1.00
  // there has no derivatives (fwidth), and the same source draws the same picture: in and out for attribute and varying, texture() for
  // texture2D, an out colour for gl_FragColor, and no #extension (derivatives are core). #version must be the first line.
  // (texture2DLod too, the vertex shader's: B2's tile read was left as it was, and the full sea did not compile on any WebGL 2 device from
  // 12.11.2026 until it was seen the same evening; each fell back to the sea without textures in the vertex shader, so without the tile's
  // shape and the sea state there)
  function glsl3(src, fs){
    src = src.replace(/#extension GL_OES_standard_derivatives\s*:\s*enable\s*\n?/g, '').replace(/\btexture2D\s*\(/g, 'texture(').replace(/\btextureCube\s*\(/g, 'texture(').replace(/\btexture2DLodEXT\s*\(/g, 'textureLod(').replace(/\btexture2DLod\s*\(/g, 'textureLod(');
    if (fs) src = src.replace(/\bvarying\b/g, 'in').replace(/\bgl_FragColor\b/g, 'oCol_');
    else src = src.replace(/\battribute\b/g, 'in').replace(/\bvarying\b/g, 'out');
    // the out colour after the precision line (or at the top), so it never comes before a #define the source starts with
    if (fs){ const m = /precision\s+\w+\s+float\s*;/.exec(src); src = m ? src.slice(0, m.index + m[0].length) + 'out vec4 oCol_;' + src.slice(m.index + m[0].length) : 'out vec4 oCol_;\n' + src; }
    return '#version 300 es\n' + src;
  }
  // A program in two halves (Ø3c, 09.11.2026): progStart hands both shaders and the link to the driver and asks nothing back, progEnd
  // reads the status and the log (the same errors as before) and the uniforms. Asking for a status makes the main thread wait for the
  // compile; with KHR_parallel_shader_compile (KPSC) the driver compiles on its own threads, so init starts all the programs first and
  // asks COMPLETION_STATUS_KHR between awaits (progWait) before it reads them. program() is the two at once, as before.
  let KPSC = null;
  function progStart(vs, fs, attrs, nm = '?'){
    // (NOFFT on WebGL 1: the FFT tiles are never up there, and their samplers would sit on unit 0, where the foam map's pass draws, a
    // feedback loop; the kontroll 12.11.2026)
    const pre = (type, src) => { if (!GL2) src = '#define NOFFT\n' + src; if (type === gl.FRAGMENT_SHADER && !GL2) src = src.replace('precision highp float;', FS_HP);   // (ES 3.00 always has highp there)
      return GL2 ? glsl3(src, type === gl.FRAGMENT_SHADER) : src; };
    const sh = type => { const s = gl.createShader(type); gl.shaderSource(s, pre(type, type === gl.VERTEX_SHADER ? vs : fs)); gl.compileShader(s); return s; };
    const p = gl.createProgram(), v = sh(gl.VERTEX_SHADER), f = sh(gl.FRAGMENT_SHADER); gl.attachShader(p, v); gl.attachShader(p, f);
    attrs.forEach((a, i) => gl.bindAttribLocation(p, i, a)); gl.linkProgram(p);
    return {p, v, f, nm, src:{vs, fs, attrs, nm}};
  }
  function progEnd(P, again){
    const {p, v, f, nm} = P;
    // (a shader that did not compile is named as before, ' VS' or ' FS'; the link's log only when both did)
    if (!gl.getShaderParameter(v, gl.COMPILE_STATUS)) throw new Error(glWhy(gl.getShaderInfoLog(v), nm + ' VS'));
    if (!gl.getShaderParameter(f, gl.COMPILE_STATUS)) throw new Error(glWhy(gl.getShaderInfoLog(f), nm + ' FS'));
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(glWhy(gl.getProgramInfoLog(p), nm + ' link'));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++){ const info = gl.getActiveUniform(p, i); u[info.name.replace(/\[0\]$/, '')] = gl.getUniformLocation(p, info.name); }
    const E = {p, u}; if (again !== true) shProg(E, P.src); return E;   // (the lit ones get the near shadows in them later: 17j-skygger.js)
  }
  function program(vs, fs, attrs, nm = '?'){ return progEnd(progStart(vs, fs, attrs, nm)); }
  // until the driver says every program in the list is done (KPSC; without it at once): the main thread is free between the looks
  async function progWait(list){
    if (!KPSC) return;
    const done = P => gl.isContextLost() || gl.getProgramParameter(P.p, KPSC.COMPLETION_STATUS_KHR);
    for (let i = 0; i < 2000 && !list.every(done); i++) await new Promise(r => setTimeout(r, 8));
  }
  // one program started, waited for between awaits and read (the sea's tries in init, one after another as before)
  async function programA(vs, fs, attrs, nm){ const P = progStart(vs, fs, attrs, nm); await progWait([P]); return progEnd(P); }
  function buf(data, target, usage){ const b = gl.createBuffer(); target = target || gl.ARRAY_BUFFER; gl.bindBuffer(target, b); gl.bufferData(target, data, usage || gl.STATIC_DRAW); return b; }
  // the air's uniforms for a program that has them (AIR); the sky's glow round the sun as the sky shader draws it (pow 12 x 0.35, less
  // under cloud), so the haze towards the sun meets it
  const AIRON = /air0/.test(location.hash) ? 0 : 1;
  let AIRE = [0, 0, 0];   // the eye's x and z modulo 4096 and its height, set by drawTerrain each frame (the terrain's wp folds the same way)
  function airSet(u, terr){
    if (u.uAirOn) gl.uniform1f(u.uAirOn, AIRON);
    if (u.uCB){ gl.uniform3fv(u.uCB, [env.cbase || 3000, env.cstr || 0, env.cthick || 1e5]); gl.uniform3fv(u.uCC, env.ccol || env.fog); gl.uniform3fv(u.uEye, AIRE); if (u.uCD) gl.uniform4fv(u.uCD, env.cdrift || [0, 0, 0, 0]); }
    if (u.uAirSun){ gl.uniform3fv(u.uAirSun, env.sunDir || [0, 1, 0]); const k = 0.35 * (1 - 0.9 * (env.cloud || 0)); gl.uniform3fv(u.uAirMie, (env.sunCol || [0, 0, 0]).map(v => v * k)); }
    // the sun's light at a point (sunV and cloudV in AIR): the clouds' shadows and the land's shadow round the boat (SG, sunGridStep)
    if (u.uCS){ const d = env.shadowDir, cl = env.cloud || 0, on = SUNON && AIRON && QUAL.lvl > 0 && PGFX.shadow !== false && d && d[1] > 0.005, P = 32768, md = v => ((v % P) + P) % P;
      gl.uniform4f(u.uCS, md(EYE[0] + CLD.m[0]), md(EYE[2] + CLD.m[1]), on ? sstep(0.08, 0.25, cl) * (1 - sstep(0.8, 0.95, cl)) : 0, clamp(env.cbase || 1500, 400, 2500));
      gl.uniform4f(u.uCS2, d ? d[0] : 0, d ? d[1] : 1, d ? d[2] : 0, cl); }
    if (u.uSunT){ const on = SUNON && SG.on && SG.tex;
      gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, on ? SG.tex : sunT0()); gl.uniform1i(u.uSunT, 5); gl.activeTexture(gl.TEXTURE0);
      gl.uniform4f(u.uShR, on ? SG.x0 - EYE[0] : 0, on ? SG.z0 - EYE[2] : 0, on ? 1 / SG.span : 0, on ? 1 : 0); }
    if (u.uShK) shSet(u);   // (the near shadows, 17j-skygger.js)
    if (u.uSplK) speilSet(u);   // (the mirror in the sea, 17l-speil.js)
  }
  // #sun0 in the address: no clouds' shadows and no land's shadow on what stands on it (the terrain keeps its own)
  const SUNON = !/sun0/.test(location.hash) && !PGFX.off.sun;
  let SUNT0 = null;   // a white texel for the shaders while there is no shadow grid (an unbound unit reads black: all in shadow)
  function sunT0(){
    if (SUNT0) return SUNT0;
    SUNT0 = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, SUNT0); gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, 1, 1, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, new Uint8Array([255]));
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return SUNT0;
  }
  function attr(loc, b, size){ gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, size, gl.FLOAT, false, 0, 0); }
  // World meshes keep their vertices relative to their own origin m.o ([x, z], metres), so Float32 holds them to the millimetre
  // anywhere in the country; the model matrix carries the origin less the eye, worked out in doubles (relM). The shaders get the
  // world from the render origin RO (a multiple of 4096 m near the eye), for the wave phases, the noise and the texture tiling.
  const relTo = (p, o) => { const P = new Float32Array(p); if (o) for (let i = 0; i < P.length; i += 3){ P[i] = p[i] - o[0]; P[i + 2] = p[i + 2] - o[1]; } return P; };
  const withOrigin = (m, o) => { if (o) m.o = o; return m; }, MESHMAX = 60000;
  const RO = {x:0, z:0, on:false}; let EYE = [0, 0, 0];
  const WETON = !/wet0/.test(location.hash);
  // #glchk in the address: the first GL error and the drawing step it came after (G3._debug.glFirst), for the tests
  const GLCHK = /glchk/.test(location.hash); let GLFIRST = '', GLPROBE = false;
  // (#glchk: the tests' check of every frame; for the players one frame each five seconds is checked, GLPROBE, and the first error
  // is sent with the step it came after: gfxStart and glReport in 24-cinema.js)
  const glChk = tag => { if (GLCHK){ if (GLFIRST) return; const e = gl.getError(); if (e) GLFIRST = tag + ':' + e; return; }
    if (!GLPROBE){ if (GFX.tags.length < 40 && !GFX.tags.includes(tag)) GFX.tags.push(tag); return; } glProbe(tag); };   // (the steps are learnt from every frame)   // G6's wet and snow on what is built and on the ground (#wet0 in the address: off)
  const relM = m => model(m.o[0] - EYE[0], (m.oy || 0) - EYE[1], m.o[1] - EYE[2], 0, 0, 0);   // oy: a mesh riding the tide (floatJob)
  const mapMid = () => [(HOME.x0 + HOME.x1) * 500, (HOME.y0 + HOME.y1) * 500];
  function upload(pos, col, idx){ const m = {pb:buf(pos), cb:buf(col), n:idx ? idx.length : pos.length / 3}; if (idx) m.ib = buf(idx, gl.ELEMENT_ARRAY_BUFFER); return m; }

