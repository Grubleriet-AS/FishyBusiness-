"""The lean wake for the sea's fragment shader (tools/d3d, round 5): the track along the way the boat came found once per pixel, with
its gradients, and the three heights for the wake's normals taken from it. Imported by kompiler.py to build the variants."""
SEGS = [('uWk0.xy', 'uWkT[0].xy', 'min(t,1.0)'), ('uWkT[0].xy', 'uWkT[0].zw', 'clamp(t,0.0,1.0)'), ('uWkT[0].zw', 'uWkT[1].xy', 'clamp(t,0.0,1.0)'),
        ('uWkT[1].xy', 'uWkT[1].zw', 'clamp(t,0.0,1.0)'), ('uWkT[1].zw', 'uWkT[2].xy', 'clamp(t,0.0,1.0)'), ('uWkT[2].xy', 'uWkT[2].zw', 'clamp(t,0.0,1.0)'),
        ('uWkT[2].zw', 'uWkT[3].xy', 'max(t,0.0)')]
def seg(k, A, B, cl, sel):
    body = '{vec2 A=%s;vec2 B=%s;vec2 ab=B-A;float l=max(length(ab),1e-3);float t=dot(P-A,ab)/(l*l);t=%s;vec2 dv=P-A-ab*t;float d=length(dv);' % (A, B, cl)
    if sel: body += 'bool c=d<bd;bd=c?d:bd;s=c?%.1f*uWkS.x+t*l:s;q=c?d:q;gs=c?ab/l:gs;gq=c?dv/max(d,1e-4):gq;}' % k
    else: body += 'if(d<bd){bd=d;s=%.1f*uWkS.x+t*l;q=d;gs=ab/l;gq=dv/max(d,1e-4);}}' % k
    return body
def track(sel=True):
    return ('void wakeTrack(vec2 P,out vec4 SQ,out vec4 G){vec2 r=P-uWk0.xy;float s0=-dot(r,uWk0.zw);float cr=r.x*uWk0.w-r.y*uWk0.z;float q0=abs(cr);'
            'vec2 gs0=-uWk0.zw;vec2 gq0=(cr<0.0?-1.0:1.0)*vec2(uWk0.w,-uWk0.z);float s=s0;float q=q0;vec2 gs=gs0;vec2 gq=gq0;float L=uWk2.x;'
            'if(uWkS.y>0.5&&dot(r,r)<pow(uWk1.w+L+20.0,2.0)){float bd=1e9;' + ''.join(seg(k, *S, sel) for k, S in enumerate(SEGS)) + '}'
            'float wb=smoothstep(0.5*L,2.0*L+10.0,s0);SQ=vec4(mix(s0,s,wb),mix(q0,q,wb),s0,q0);G=vec4(mix(gs0,gs,wb),mix(gq0,gq,wb));}')
HQ = ('float wakeHq(vec4 SQ,float bow){float s=SQ.x;float q=SQ.y;float s0=SQ.z;float q0=SQ.w;float L=uWk2.x;float h=0.0;'
      'if(!(s0<-L-2.0||s>uWk1.w||q>max(s,0.0)*0.42+L*0.6+4.0)){'
      'if(s>0.0){float far=1.0-smoothstep(uWk1.w*0.55,uWk1.w,s);float a=uWk1.y*far*smoothstep(0.0,1.2,s);'
      'float qn=q*0.3536/min(0.3536,tan(0.2/max(uWk2.w,0.2)));float d2=s*s-8.0*qn*qn;float sq=sqrt(max(d2,0.0));float qq=max(qn,1e-3);'
      'float tt=(s-sq)/(4.0*qq);float td=(s+sq)/(4.0*qq);float pt=uWk1.x*sqrt(1.0+tt*tt)*(s+qn*tt);float pd=uWk1.x*sqrt(1.0+td*td)*(s+qn*td);'
      'float cb=pow(s*s/(max(d2,0.0)+0.35*s*s),0.25);float ow=d2<0.0?exp(d2/(0.18*s*s+30.0)):1.0;'
      'h+=uWk1.z*a*inversesqrt(1.0+s/L)*cos(pt)*cb*ow*0.6;'
      'h+=a*pow(1.0+s/L,-0.333)*cos(pd)*cb*ow*(1.0-smoothstep(1.0,1.5,td))*0.5;}'
      'if(bow>0.5){float u=s0+L;if(u>-0.5&&u<L*1.5){float lw=0.2+max(u,0.0)*0.466;h+=uWk2.y*exp(-pow((q0-lw)/(0.35+max(u,0.0)*0.06),2.0))*exp(-max(u,0.0)/(0.6*L))*smoothstep(-0.5,0.3,u);}}}'
      'return h;}')
# the offsets' (s0, q0) exactly, their (s, q) to first order along the track's gradients
CALL = ('vec4 SQ;vec4 G;wakeTrack(P,SQ,G);wh=wakeHq(SQ,1.0);'
        'vec2 rx=P+vec2(0.2,0.0)-uWk0.xy;vec2 rz=P+vec2(0.0,0.2)-uWk0.xy;'
        'float wx=wakeHq(vec4(SQ.x+0.2*G.x,abs(SQ.y+0.2*G.z),-dot(rx,uWk0.zw),abs(rx.x*uWk0.w-rx.y*uWk0.z)),1.0);'
        'float wz=wakeHq(vec4(SQ.x+0.2*G.y,abs(SQ.y+0.2*G.w),-dot(rz,uWk0.zw),abs(rz.x*uWk0.w-rz.y*uWk0.z)),1.0);')
