// WebGL2 renderer for CAD solids. No dependencies.
// Moving: MSAA + soft shadows + ambient occlusion. At rest: many jittered frames are summed into one still.

// ---------------------------------------------------------------- small maths (column-major 4x4)
export const add = (a, b, s = 1) => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s];
export const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const len = a => Math.hypot(a[0], a[1], a[2]);
export const unit = a => mul(a, 1 / (len(a) || 1));
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const mm = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; };
const xf = (m, p) => [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]];
const inv4 = m => {
  const s = [], o = new Float32Array(16), a = m;
  s[0] = a[0] * a[5] - a[4] * a[1]; s[1] = a[0] * a[6] - a[4] * a[2]; s[2] = a[0] * a[7] - a[4] * a[3]; s[3] = a[1] * a[6] - a[5] * a[2]; s[4] = a[1] * a[7] - a[5] * a[3]; s[5] = a[2] * a[7] - a[6] * a[3];
  const c5 = a[10] * a[15] - a[14] * a[11], c4 = a[9] * a[15] - a[13] * a[11], c3 = a[9] * a[14] - a[13] * a[10], c2 = a[8] * a[15] - a[12] * a[11], c1 = a[8] * a[14] - a[12] * a[10], c0 = a[8] * a[13] - a[12] * a[9];
  const d = 1 / (s[0] * c5 - s[1] * c4 + s[2] * c3 + s[3] * c2 - s[4] * c1 + s[5] * c0);
  o[0] = (a[5] * c5 - a[6] * c4 + a[7] * c3) * d; o[1] = (-a[1] * c5 + a[2] * c4 - a[3] * c3) * d; o[2] = (a[13] * s[5] - a[14] * s[4] + a[15] * s[3]) * d; o[3] = (-a[9] * s[5] + a[10] * s[4] - a[11] * s[3]) * d;
  o[4] = (-a[4] * c5 + a[6] * c2 - a[7] * c1) * d; o[5] = (a[0] * c5 - a[2] * c2 + a[3] * c1) * d; o[6] = (-a[12] * s[5] + a[14] * s[2] - a[15] * s[1]) * d; o[7] = (a[8] * s[5] - a[10] * s[2] + a[11] * s[1]) * d;
  o[8] = (a[4] * c4 - a[5] * c2 + a[7] * c0) * d; o[9] = (-a[0] * c4 + a[1] * c2 - a[3] * c0) * d; o[10] = (a[12] * s[4] - a[13] * s[2] + a[15] * s[0]) * d; o[11] = (-a[8] * s[4] + a[9] * s[2] - a[11] * s[0]) * d;
  o[12] = (-a[4] * c3 + a[5] * c1 - a[6] * c0) * d; o[13] = (a[0] * c3 - a[1] * c1 + a[2] * c0) * d; o[14] = (-a[12] * s[3] + a[13] * s[1] - a[14] * s[0]) * d; o[15] = (a[8] * s[3] - a[9] * s[1] + a[10] * s[0]) * d;
  return o;
};
const lin = c => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
export const rgb = h => [1, 3, 5].map(i => lin(parseInt(h.slice(i, i + 2), 16) / 255));
// a backdrop color that still reads as `h` after the tone curve has been applied
export const rgbOut = h => { const c = rgb(h), m = Math.min(...c), o = m < 0.04 ? Math.sqrt(m / 6.25) - m : 0.04; return c.map(x => x + o); };

// ---------------------------------------------------------------- studio lights, shared by JS (sampling) and GLSL (reflections)
// frame: x = screen right, y = towards the viewer, z = up.  [direction, up hint, half width, half height, strength, tint]
const BOX = [
  [[0.10, 0.18, 1.0], [0, 1, 0], 0.95, 0.60, 2.5, [1, 0.985, 0.96]],
  [[-1.0, 0.10, 0.02], [0, 0, 1], 0.24, 1.15, 2.6, [1, 0.98, 0.95]],
  [[0.98, 0.30, 0.02], [0, 0, 1], 0.13, 1.05, 2.4, [0.93, 0.97, 1]],
  [[-0.42, -1.0, 0.66], [0, 0, 1], 0.50, 0.34, 1.15, [1, 0.99, 0.97]],
  [[0.30, 1.0, 0.10], [0, 0, 1], 0.42, 0.60, 0.55, [1, 1, 1]],
].map(([d, u, a, b, s, t]) => { d = unit(d); const x = unit(cross(u, d)), y = cross(d, x); return { d, x, y, a, b, s, t }; });
const SKY = [0.40, 0.41, 0.43], HOR = [0.26, 0.265, 0.28];
const envJS = (d, gnd, s = 0.35) => {
  const k = smooth(-0.25, 0.25, d[2]), h = clamp(d[2], 0, 1), c = [0, 1, 2].map(i => gnd[i] * (1 - k) + (HOR[i] + (SKY[i] - HOR[i]) * h) * k);
  for (const b of BOX) { const q = dot(d, b.d); if (q <= 0.02) continue; const px = Math.abs(dot(d, b.x) / q), py = Math.abs(dot(d, b.y) / q), w = (1 - smooth(b.a - s * b.a, b.a + s, px)) * (1 - smooth(b.b - s * b.b, b.b + s, py)) * b.s * (b.a * b.b) / ((b.a + s * 0.35) * (b.b + s * 0.35)); for (let i = 0; i < 3; i++) c[i] += w * b.t[i]; }
  return c;
};
const v3 = a => `vec3(${a.map(x => x.toFixed(5)).join(',')})`;
const ENV = `
uniform mat3 uE; uniform float uFlip, uOv, uFi; uniform vec3 uGnd;
float bx(vec3 d, vec3 D, vec3 X, vec3 Y, float a, float b, float s){ float q=dot(d,D); if(q<=.02) return 0.; float px=abs(dot(d,X)/q), py=abs(dot(d,Y)/q);
  return (1.-smoothstep(a-s*a,a+s,px))*(1.-smoothstep(b-s*b,b+s,py))*(a*b)/((a+s*.35)*(b+s*.35)); }
vec3 env1(vec3 d, float s){ float k=smoothstep(-.25-s*.3,.25+s*.3,d.z); vec3 c=mix(uGnd, mix(${v3(HOR)},${v3(SKY)},clamp(d.z,0.,1.)),k); c+=uFi*vec3(1.,.99,.97)*smoothstep(-.15-s*.3,.95,d.y);
${BOX.map((b, i) => `  c+=${i ? '' : 'uOv*'}bx(d,${v3(b.d)},${v3(b.x)},${v3(b.y)},${b.a.toFixed(3)},${b.b.toFixed(3)},s)*${v3(b.t.map(x => x * b.s))};`).join('\n')}
  return c; }
vec3 envS(vec3 w, float rough){ vec3 d=uE*w; float s=.03+rough*rough*1.5; if(uFlip<=0.) return env1(d,s); vec3 m=env1(vec3(d.xy,-d.z),s); if(uFlip>=1.) return m; return mix(env1(d,s),m,uFlip); }`;

// ---------------------------------------------------------------- shaders
const VS = `#version 300 es
precision highp float; precision highp sampler2D;
layout(location=0) in vec3 aP; layout(location=1) in vec2 aN;
uniform vec4 uQ; uniform mat4 uM, uVP; out vec3 vW, vN, vO;
vec3 od(vec2 e){ e=e/4095.*2.-1.; vec3 v=vec3(e,1.-abs(e.x)-abs(e.y)); if(v.z<0.) v.xy=(1.-abs(v.yx))*vec2(v.x>=0.?1.:-1., v.y>=0.?1.:-1.); return normalize(v); }
void main(){ vec3 p=uQ.xyz+aP*uQ.w; vec4 w=uM*vec4(p,1.); vW=w.xyz; vO=p; vN=mat3(uM)*od(aN); gl_Position=uVP*w; }`;
const CLIP = `uniform vec4 uClip; uniform float uCut;
void clipit(vec3 w){ if(uCut>.5 && dot(uClip.xyz,w)>uClip.w) discard; }`;
const FS_SH = `#version 300 es
precision highp float; precision highp sampler2D; in vec3 vW; ${CLIP}
void main(){ clipit(vW); }`;
const FS_PRE = `#version 300 es
precision highp float; precision highp sampler2D; in vec3 vW, vN; out vec4 o; ${CLIP}
void main(){ clipit(vW); vec3 n=normalize(vN); if(!gl_FrontFacing) n=uCut>.5?uClip.xyz:-n; o=vec4(n*.5+.5,1.); }`;
const SHADOW = `
uniform highp sampler2DShadow uK, uT; uniform mat4 uKM, uTM; uniform vec3 uKD, uTD; uniform vec4 uSP; // key radius, sky radius (uv), texel key, texel sky
uniform float uSeed; float ign(vec2 p){ return fract(52.9829189*fract(dot(p+uSeed*5.588238,vec2(.06711056,.00583715)))); }
float pcf(highp sampler2DShadow s, vec3 q, float r, int n, float rot){ if(q.z>=1.||any(lessThan(q.xy,vec2(0.)))||any(greaterThan(q.xy,vec2(1.)))) return 1.; float a=0.; for(int i=0;i<n;i++){ float k=sqrt((float(i)+.5)/float(n))*r, t=float(i)*2.39996+rot; a+=texture(s,vec3(q.xy+k*vec2(cos(t),sin(t)),q.z)); } return a/float(n); }
vec3 sp(mat4 m, vec3 w){ return (m*vec4(w,1.)).xyz*.5+.5; }`;
const FS_MAIN = `#version 300 es
precision highp float; precision highp sampler2D; in vec3 vW, vN, vO; out vec4 o; ${CLIP} ${ENV} ${SHADOW}
uniform vec3 uEye, uFwd; uniform vec3 uBase; uniform vec4 uMR; uniform vec4 uTint; uniform vec3 uKC; uniform vec3 uSH[9]; uniform vec3 uTL; uniform int uMode; uniform sampler2D uAO; uniform vec2 uInv; uniform float uGhost; uniform vec3 uHatch; uniform vec3 uHX, uHY; uniform float uLDR, uBs;
float h1(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float ns(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
vec3 irr(vec3 n){ n=uE*n; n.z*=1.-2.*uFlip; return max(vec3(0.),uSH[0]+uSH[1]*n.y+uSH[2]*n.z+uSH[3]*n.x+uSH[4]*n.x*n.y+uSH[5]*n.y*n.z+uSH[6]*(3.*n.z*n.z-1.)+uSH[7]*n.x*n.z+uSH[8]*(n.x*n.x-n.y*n.y)); }
void main(){
  clipit(vW); vec3 W=vW, N=normalize(vN), V=normalize(uEye-W); bool cap=false; vec3 B=uBase; float metal=uMR.x, rough=uMR.y, f0=uMR.z; int kind=int(uMR.w+.5);
  if(!gl_FrontFacing){ if(uCut>.5){ float t=(uClip.w-dot(uClip.xyz,uEye))/dot(uClip.xyz,W-uEye); W=uEye+(W-uEye)*t; N=uClip.xyz; cap=true; } else N=-N; }
  if(cap){ vec2 p=vec2(dot(W,uHX),dot(W,uHY)); float u=dot(p,uHatch.xy)/uHatch.z, w=fwidth(u)+1e-5, l=abs(fract(u)-.5); float k=1.-smoothstep(.06,.06+w*1.2,l);
    B=mix(B,vec3(.75),.10+.12*metal); B*=mix(1.,.45,k*(1.-smoothstep(.35,.7,w))); metal*=.15; rough=.75; f0=.02; }
  else if(kind==1){ float w=max(length(dFdx(vO)),length(dFdy(vO))); float n=ns(vec2(vO.x*.35,vO.y*14.))*.6+ns(vec2(vO.x*.9,vO.y*41.))*.4; float f=1.-smoothstep(.02,.16,w), l=ns(vec2(vO.x*.018,vO.y*.9))-.5+.6*(ns(vec2(vO.x*.05,vO.y*2.7))-.5)*(1.-smoothstep(.1,.5,w)); rough+=(n-.5)*.22*f+l*.10; B*=1.+(n-.5)*.16*f+l*.13; }
  else if(kind==2){ float w=fwidth(vO.z); float f=1.-smoothstep(.035,.14,w); if(abs(N.z)<.6) N=normalize(N+vec3(0,0,.22)*cos(vO.z*31.4159)*f); B*=1.+.05*(ns(vec2(atan(vO.y,vO.x)*60.,floor(vO.z*5.)))-.5)*step(abs(N.z),.6); }
  else if(kind==3){ float w=max(length(dFdx(vO)),length(dFdy(vO))); float f=1.-smoothstep(.05,.5,w); B*=1.+.07*(ns(vO.xy*2.3+vO.z)-.5)*f; }
  rough=clamp(rough,.06,1.); B=mix(B,uTint.rgb,uTint.a*.55);
  float nv=clamp(dot(N,V),1e-3,1.); vec3 F0=mix(vec3(f0),B,metal), D=B*(1.-metal);
  vec2 uv=gl_FragCoord.xy*uInv; float ao=uMode==2?1.:texture(uAO,uv).r; float rot=ign(gl_FragCoord.xy)*6.2832;
  float nk=dot(N,uKD); vec3 Wo=W+N*uBs*(.10+.35*(1.-abs(nk)));
  float kv=nk>0.?(uMode==1?pcf(uK,sp(uKM,Wo),uSP.x*.5,4,rot):pcf(uK,sp(uKM,Wo),uSP.x,12,rot)):0.;
  vec3 H=normalize(V+uKD); float nh=max(dot(N,H),0.), a=rough*rough, a2=a*a, q=nh*nh*(a2-1.)+1., nl=max(nk,0.), g=a*.5; float vis=.25/((nl*(1.-g)+g)*(nv*(1.-g)+g)+1e-4);
  vec3 Fk=F0+(1.-F0)*pow(1.-max(dot(V,H),0.),5.);
  float wrap=kind==3?.25:0.; vec3 c=D*uKC*max((nk+wrap)/(1.+wrap),0.)*max(kv,wrap*.4)*.3183+uKC*Fk*min(a2/(3.1416*q*q)*vis,24.)*nl*kv;
  float tv;
  if(uMode==1){ float nt=dot(N,uTD); tv=nt>0.?pcf(uT,sp(uTM,W+N*uBs*(.15+.5*(1.-nt))),uSP.y,4,rot):0.; c+=D*uTL*max(nt,0.)*tv*.3183; }
  else { tv=pcf(uT,sp(uTM,W+N*uBs*.8),uSP.y,12,rot+1.); vec3 I=irr(N); float up=clamp(N.z*.5+.5,0.,1.); c+=D*I*ao*mix(1.,mix(.42,1.,tv),.35+.65*up)*(1.+.25*D*(1.-ao)); }
  vec3 R=reflect(-V,N); vec4 r4=rough*vec4(-1,-.0275,-.572,.022)+vec4(1,.0425,1.04,-.04); float a4=min(r4.x*r4.x,exp2(-9.28*nv))*r4.x+r4.y; vec2 AB=vec2(-1.04,1.04)*a4+r4.zw;
  float so=clamp(pow(nv+ao,exp2(-12.*rough-1.))-1.+ao,0.,1.); so=mix(so,1.,.0); c+=envS(R,rough)*(F0*AB.x+AB.y)*so*(uMode==1?1.:mix(.75,1.,tv));
  c=mix(c,uTint.rgb*1.1,uTint.a*(.10+.5*pow(1.-nv,2.5)));
  float al=1.; if(uGhost>0.){ float fr=pow(1.-nv,2.2); al=mix(1.,clamp(.10+.75*fr,0.,1.),uGhost); }
  o=vec4(c,al);
}`;
const FS_BG = `#version 300 es
precision highp float; precision highp sampler2D; uniform vec2 uInv; uniform vec3 uB0, uB1; uniform vec4 uBC; out vec4 o;
vec3 bg(vec2 uv){ vec2 d=(uv-uBC.xy)*uBC.zw; return mix(uB0,uB1,smoothstep(0.,1.,length(d))); }
void main(){ o=vec4(bg(gl_FragCoord.xy*uInv),1.); }`;
const VS_FS = `#version 300 es
void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1., gl_VertexID==2?3.:-1.); gl_Position=vec4(p,0.,1.); }`;
const VS_Q = `#version 300 es
precision highp float; precision highp sampler2D; uniform mat4 uVP; uniform vec3 uO, uX, uY; out vec3 vW; void main(){ vec2 p=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.-1.; vW=uO+uX*p.x+uY*p.y; gl_Position=uVP*vec4(vW,1.); }`;
const FS_FLOOR = `#version 300 es
precision highp float; precision highp sampler2D; in vec3 vW; out vec4 o; uniform vec2 uInv; uniform vec3 uB0,uB1; uniform vec4 uBC; ${SHADOW} uniform int uMode; uniform vec4 uFl; uniform float uCi; uniform vec3 uFC;
void main(){ vec2 uv=gl_FragCoord.xy*uInv; vec2 d=(uv-uBC.xy)*uBC.zw; vec3 b=mix(uB0,uB1,smoothstep(0.,1.,length(d))); float rot=ign(gl_FragCoord.xy)*6.2832; float r=length(vW.xy-uFC.xy)/uFC.z; float f=1.-smoothstep(1.2,2.1,r);
  float k=uMode==1?pcf(uK,sp(uKM,vW),uSP.x*.5,4,rot):pcf(uK,sp(uKM,vW),uSP.x*2.2,16,rot); float t=pcf(uT,sp(uTM,vW),uMode==1?uSP.y:uSP.y*1.7,uMode==1?4:16,rot+2.);
  float dk=uFl.x*(1.-k)+uFl.y*(1.-t)*(uMode==1?uCi:.86); o=vec4(b*(1.-dk*f*uFl.z),1.); }`;
const FS_CAPZ = `#version 300 es
precision highp float; precision highp sampler2D; in vec3 vW; uniform vec3 uPN; out vec4 o; void main(){ o=vec4(uPN*.5+.5,1.); }`;
const FS_AO = `#version 300 es
precision highp float; precision highp sampler2D; uniform highp sampler2D uD; uniform sampler2D uN; uniform mat4 uIP; uniform mat3 uV3; uniform vec2 uRes; uniform vec4 uA; out vec4 o; // radius mm, proj scale, strength, max px
vec3 vp(ivec2 p){ float z=texelFetch(uD,p,0).r; vec4 v=uIP*vec4((vec2(p)+.5)/uRes*2.-1.,z*2.-1.,1.); return v.xyz/v.w; }
void main(){ ivec2 px=ivec2(gl_FragCoord.xy); if(texelFetch(uD,px,0).r>=1.){ o=vec4(1.); return; } vec3 P=vp(px), N=normalize(uV3*(texelFetch(uN,px,0).xyz*2.-1.));
  float s=0., rot=fract(52.9829189*fract(dot(vec2(px),vec2(.06711056,.00583715))))*6.2832; const int K=18; float rp=uA.x*uA.y/max(-P.z,1.); rp=min(rp,uA.w); float R=rp*max(-P.z,1.)/uA.y, R2=R*R;
  for(int i=0;i<K;i++){ float a=(float(i)+.5)/float(K), t=a*31.4159+rot; ivec2 q=clamp(px+ivec2(a*rp*vec2(cos(t),sin(t))),ivec2(0),ivec2(uRes)-1); vec3 v=vp(q)-P; float vv=dot(v,v), vn=dot(v,N), f=max(1.-vv/R2,0.); s+=f*f*max(vn-.02*R,0.)/(sqrt(vv)+.02*R); }
  o=vec4(clamp(1.-s*uA.z/float(K),0.,1.)); }`;
const FS_BL = `#version 300 es
precision highp float; precision highp sampler2D; uniform sampler2D uS; uniform highp sampler2D uD; uniform vec2 uNF; out vec4 o;
float lz(float z){ return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-(z*2.-1.)*(uNF.y-uNF.x)); }
void main(){ ivec2 p=ivec2(gl_FragCoord.xy), m=textureSize(uS,0)-1; float z=lz(texelFetch(uD,p,0).r), a=0., w=0.; for(int y=-2;y<=2;y++) for(int x=-2;x<=2;x++){ ivec2 q=clamp(p+ivec2(x,y),ivec2(0),m); float k=exp(-abs(lz(texelFetch(uD,q,0).r)-z)*1.6); a+=texelFetch(uS,q,0).r*k; w+=k; } o=vec4(a/w); }`;
const VS_LN = `#version 300 es
precision highp float; precision highp sampler2D; layout(location=0) in vec4 aA; layout(location=1) in vec4 aB; uniform vec4 uQ; uniform mat4 uM, uVP; uniform vec2 uRes; uniform float uWd, uNr, uPull; uniform vec3 uEye; out vec3 vW; out float vK; out float vS;
void main(){ vK=aA.w; if(aA.w<.5){ gl_Position=vec4(2.,2.,2.,1.); return; } vec4 a=uM*vec4(uQ.xyz+aA.xyz*uQ.w,1.), b=uM*vec4(uQ.xyz+aB.xyz*uQ.w,1.); a.xyz+=normalize(uEye-a.xyz)*uPull; b.xyz+=normalize(uEye-b.xyz)*uPull;
  vec4 ca=uVP*a, cb=uVP*b; if(ca.w<uNr&&cb.w<uNr){ gl_Position=vec4(2.,2.,2.,1.); return; } if(ca.w<uNr){ float t=(uNr-ca.w)/(cb.w-ca.w); ca=mix(ca,cb,t); a=mix(a,b,t); } else if(cb.w<uNr){ float t=(uNr-cb.w)/(ca.w-cb.w); cb=mix(cb,ca,t); b=mix(b,a,t); } vec2 d=(cb.xy/cb.w-ca.xy/ca.w)*uRes; float l=length(d); d=l<1e-5?vec2(1,0):d/l; int i=gl_VertexID; bool e=i>1; float s=(i&1)==0?-1.:1.; vec4 c=e?cb:ca; vW=(e?b:a).xyz; vS=e?l*.5:0.; vec2 n=vec2(-d.y,d.x);
  c.xy+=(n*s*uWd+d*(e?.5:-.5)*min(uWd,1.))/uRes*c.w; gl_Position=c; }`;
const FS_LN = `#version 300 es
precision highp float; precision highp sampler2D; in vec3 vW; in float vK; in float vS; ${CLIP} uniform vec4 uC; uniform float uSoft; uniform float uDash; out vec4 o; void main(){ clipit(vW); float a=uC.a*(vK<1.5?uSoft:1.); if(uDash>0.&&fract(vS/uDash)>.55) discard; if(a<.01) discard; o=vec4(uC.rgb,a); }`;
const FS_FACE = `#version 300 es
precision highp float; precision highp sampler2D; in vec3 vW; ${CLIP} uniform vec4 uC; out vec4 o; void main(){ clipit(vW); o=uC; }`;
const FS_OUT = `#version 300 es
precision highp float; precision highp sampler2D; uniform sampler2D uA, uB; uniform vec2 uInv, uSc; uniform float uN, uK; uniform float uLDR; out vec4 o;
vec3 tm(vec3 c){ float x=min(c.r,min(c.g,c.b)), f=x<.08?x-6.25*x*x:.04; c-=f; float p=max(c.r,max(c.g,c.b)); if(p<.76) return c; float d=.24, n=1.-d*d/(p+d-.76); c*=n/p; float g=1.-1./(.15*(p-n)+1.); return mix(c,vec3(n),g); }
float h(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
void main(){ vec2 uv=gl_FragCoord.xy*uInv; vec3 c=texture(uA,uv*uSc).rgb; if(uK>0.) c=mix(c,texture(uB,uv).rgb/uN,uK); c=max(tm(max(c,0.)),0.); c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c)); o=vec4(c+(h(gl_FragCoord.xy)-.5)/255.,1.); }`;

// ---------------------------------------------------------------- geometry file
async function inflate(b64) {
  const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
  return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
}
export async function loadGeometry(url, onProgress) {
  const r = await fetch(url); if (!r.ok) throw new Error('model file ' + r.status);
  let txt; if (r.body && r.body.getReader) { const rd = r.body.getReader(), parts = []; let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; onProgress && onProgress(n); } txt = await new Blob(parts).text(); } else txt = await r.text();
  const rows = JSON.parse(txt), meshes = {};
  await Promise.all(rows.slice(1).map(async m => {
    const raw = await inflate(m.b); let p = 0;
    const col = n => { const o = new Uint16Array(n); let v = 0; for (let i = 0; i < n; i++) { v = (v + raw[p + i] + (raw[p + n + i] << 8)) & 65535; o[i] = v; } p += 2 * n; return o; };
    const q = [col(m.nv), col(m.nv), col(m.nv)], n = [col(m.nv), col(m.nv)], idx = col(m.nt * 3); let cnt = [], cls = [], e = [];
    if (m.ns) { cnt = col(m.ns); cls = raw.subarray(p, p + m.ns); p += m.ns; e = [col(m.ne), col(m.ne), col(m.ne)]; }
    const vb = new Uint16Array(m.nv * 6), pos = new Float32Array(m.nv * 3); let R2 = 0; const lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9];
    for (let i = 0; i < m.nv; i++) { for (let k = 0; k < 3; k++) { vb[i * 6 + k] = q[k][i]; const x = pos[i * 3 + k] = m.lo[k] + q[k][i] * m.s; if (x < lo[k]) lo[k] = x; if (x > hi[k]) hi[k] = x; } vb[i * 6 + 4] = n[0][i]; vb[i * 6 + 5] = n[1][i]; }
    const ln = new Uint16Array(Math.max(1, m.ne) * 4); let j = 0; for (let s = 0; s < m.ns; s++) for (let i = 0; i < cnt[s]; i++, j++) { ln[j * 4] = e[0][j]; ln[j * 4 + 1] = e[1][j]; ln[j * 4 + 2] = e[2][j]; ln[j * 4 + 3] = i === cnt[s] - 1 ? 0 : cls[s] ? 2 : 1; }
    const c = mul(add(lo, hi), 0.5); for (let i = 0; i < m.nv; i++) R2 = Math.max(R2, (pos[i * 3] - c[0]) ** 2 + (pos[i * 3 + 1] - c[1]) ** 2 + (pos[i * 3 + 2] - c[2]) ** 2);
    meshes[m.m] = { id: m.m, nv: m.nv, nt: m.nt, ne: m.ne, vb, idx, ln, pos, faces: m.f, q: [...m.lo, m.s], lo, hi, c, R: Math.sqrt(R2) };
  }));
  return { inst: rows[0].inst, meshes };
}

// ---------------------------------------------------------------- engine
const N_REST = 96;
export class Engine {
  constructor(cv, { onFrame } = {}) {
    this.cv = cv; this.onFrame = onFrame || (() => {});
    this.gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' }); if (!this.gl) throw new Error('webgl2');
    this.cam = { az: 0.9, el: 0.5, size: 150, fov: 0.48, tgt: [0, 0, 20] }; this.shift = [0, 0]; this.parts = []; this.clip = null; this.floor = 0; this.bg = [rgbOut('#3d5aae'), rgbOut('#1e2f72')]; this.scale = 1; this.ms = 8; this.n = 0; this.dirty = true; this.w = this.h = 0; this.seg = null; this.faceSel = null; this.edges = true; this.still = false; this.lines = []; this.unit = 1; this.spread = 1; this.fill = 0; this.hold = false; // unit: mm that count as one on screen, smaller for small parts. spread: how far the shadow on the floor reaches. fill: light from behind the viewer. hold: someone else is drawing
    this.init();
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); this.lost = true; }); cv.addEventListener('webglcontextrestored', () => { this.lost = false; this.T = null; this.init(); for (const k in this.meshes) this.meshes[k].vao = null; this.upload(this.meshes || {}); const w = this.w, h = this.h; this.w = 0; this.resize(w, h); });
    this.tick = this.tick.bind(this);
  }
  init() {
    const gl = this.gl; this.hdr = !!(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float')); gl.getExtension('EXT_float_blend');
    this.P = {}; const mk = (n, v, f) => this.P[n] = this.prog(v, f);
    mk('sh', VS, FS_SH); mk('pre', VS, FS_PRE); mk('main', VS, FS_MAIN); mk('bg', VS_FS, FS_BG); mk('floor', VS_Q, FS_FLOOR); mk('cap', VS_Q, FS_CAPZ); mk('ao', VS_FS, FS_AO); mk('bl', VS_FS, FS_BL); mk('ln', VS_LN, FS_LN); mk('face', VS, FS_FACE); mk('out', VS_FS, FS_OUT);
    this.empty = gl.createVertexArray(); this.kS = this.shadowTarget(2048); this.tS = this.shadowTarget(1024); this.dyn = { vao: gl.createVertexArray(), buf: gl.createBuffer(), n: 0 };
    gl.bindVertexArray(this.dyn.vao); gl.bindBuffer(gl.ARRAY_BUFFER, this.dyn.buf); for (let k = 0; k < 2; k++) { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, 4, gl.FLOAT, false, 32, k * 16); gl.vertexAttribDivisor(k, 1); } gl.bindVertexArray(null);
    this.white = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.white); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([255, 255, 255, 255]));
    this.linesNew = true;
  }
  prog(v, f) {
    const gl = this.gl, p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o) + '\n' + s.split('\n').slice(0, 3).join('\n')); gl.attachShader(p, o); }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i), k = a.name.replace('[0]', ''); u[k] = gl.getUniformLocation(p, a.name); } return { p, u };
  }
  shadowTarget(S) {
    const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, S, S);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, t, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); gl.bindFramebuffer(gl.FRAMEBUFFER, null); return { t, f, S };
  }
  upload(meshes) {
    const gl = this.gl; this.meshes = { ...this.meshes, ...meshes };
    for (const k in meshes) {
      const m = meshes[k]; if (m.vao) continue;
      m.vao = gl.createVertexArray(); gl.bindVertexArray(m.vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, m.vb, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, false, 12, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.UNSIGNED_SHORT, false, 12, 8);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.idx, gl.STATIC_DRAW);
      m.lv = gl.createVertexArray(); gl.bindVertexArray(m.lv); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, m.ln, gl.STATIC_DRAW); for (let i = 0; i < 2; i++) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.UNSIGNED_SHORT, false, 8, i * 8); gl.vertexAttribDivisor(i, 1); }
    } gl.bindVertexArray(null);
  }
  // ---- render targets
  tex(i, f, t, w, h, filt) { const gl = this.gl, x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texImage2D(gl.TEXTURE_2D, 0, i, w, h, 0, f, t, null); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, filt); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return x; }
  resize(w, h) {
    const gl = this.gl; w = Math.max(2, w | 0); h = Math.max(2, h | 0); if (w === this.w && h === this.h) return; this.w = w; this.h = h; this.cv.width = w; this.cv.height = h; const T = this.T; if (T) { T.tx.forEach(t => gl.deleteTexture(t)); T.rb.forEach(t => gl.deleteRenderbuffer(t)); T.fb.forEach(t => gl.deleteFramebuffer(t)); }
    const C = this.hdr ? [gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT] : [gl.SRGB8_ALPHA8, gl.RGBA, gl.UNSIGNED_BYTE], t = this.T = { tx: [], rb: [], fb: [] };
    const fbo = (c, z, stencilTex) => { const f = gl.createFramebuffer(); t.fb.push(f); gl.bindFramebuffer(gl.FRAMEBUFFER, f); if (c instanceof WebGLTexture) gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, c, 0); else gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, c); if (z) { if (z instanceof WebGLTexture) gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_STENCIL_ATTACHMENT, gl.TEXTURE_2D, z, 0); else gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_STENCIL_ATTACHMENT, gl.RENDERBUFFER, z); } return f; };
    const tx = (...a) => { const x = this.tex(...a); t.tx.push(x); return x; }, rb = (s, i) => { const r = gl.createRenderbuffer(); t.rb.push(r); gl.bindRenderbuffer(gl.RENDERBUFFER, r); s ? gl.renderbufferStorageMultisample(gl.RENDERBUFFER, s, i, w, h) : gl.renderbufferStorage(gl.RENDERBUFFER, i, w, h); return r; };
    const sm = gl.getInternalformatParameter(gl.RENDERBUFFER, C[0], gl.SAMPLES), s = sm && sm.length ? Math.min(4, sm[0]) : 0;
    t.fM = fbo(rb(s, C[0]), rb(s, gl.DEPTH24_STENCIL8)); t.cA = tx(...C, w, h, gl.LINEAR); t.fA = fbo(t.cA); t.cB = tx(...C, w, h, gl.LINEAR); t.fB = fbo(t.cB, rb(0, gl.DEPTH24_STENCIL8)); t.cS = tx(...C, w, h, gl.NEAREST); t.fS = fbo(t.cS);
    if (this.hdr) for (const f of [t.fM, t.fA, t.fB]) { gl.bindFramebuffer(gl.FRAMEBUFFER, f); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { this.hdr = false; this.w = 0; return this.resize(w, h); } }
    t.cP = tx(gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, w, h, gl.NEAREST); t.zP = tx(gl.DEPTH24_STENCIL8, gl.DEPTH_STENCIL, gl.UNSIGNED_INT_24_8, w, h, gl.NEAREST); t.fP = fbo(t.cP, t.zP); t.cO = tx(gl.R8, gl.RED, gl.UNSIGNED_BYTE, w, h, gl.NEAREST); t.fO = fbo(t.cO); t.cQ = tx(gl.R8, gl.RED, gl.UNSIGNED_BYTE, w, h, gl.LINEAR); t.fQ = fbo(t.cQ);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); this.touch();
  }
  // ---- camera
  basis(c = this.cam) { const ce = Math.cos(c.el), se = Math.sin(c.el), ca = Math.cos(c.az), sa = Math.sin(c.az), f = [-ce * ca, -ce * sa, -se], r = [-sa, ca, 0], u = cross(r, f), d = c.size / Math.tan(c.fov / 2); return { f, r, u, d, eye: add(c.tgt, f, -d) }; }
  matrices(jx = 0, jy = 0, w = this.w, h = this.h) {
    const c = this.cam, b = this.basis(), { f, r, u, eye } = b, V = new Float32Array([r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, -dot(r, eye), -dot(u, eye), dot(f, eye), 1]);
    const B = this.bound, zc = dot(sub(B.c, eye), f), n = Math.max(zc - B.r * 1.15, b.d * 0.02), fr = Math.max(zc + B.r * 4.5, n * 1.5), t = 1 / Math.tan(c.fov / 2), P = new Float32Array([t * h / w, 0, 0, 0, 0, t, 0, 0, this.shift[0] * -1 + jx * 2 / w, this.shift[1] * -1 + jy * 2 / h, (fr + n) / (n - fr), -1, 0, 0, 2 * fr * n / (n - fr), 0]);
    return { V, P, VP: mm(P, V), eye, b, n, fr, t };
  }
  bounds() { if (this.fix) { this.bound = this.fix; this.floor = this.fix.floor; return; } let lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9], any = false; for (const p of this.parts) { if (!p.vis) continue; any = true; const c = xf(p.mtx, p.mesh.c), R = p.mesh.R; if (p.ext) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p.ext[0][k] + p.off[k]); hi[k] = Math.max(hi[k], p.ext[1][k] + p.off[k]); } else for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], c[k] - R); hi[k] = Math.max(hi[k], c[k] + R); } } if (!any) { lo = [-50, -50, 0]; hi = [50, 50, 50]; } const c = mul(add(lo, hi), 0.5); this.bound = { c, r: len(sub(hi, lo)) / 2 + 2 * this.unit, lo, hi }; this.floor = lo[2]; }
  project(p) { const m = this.M; if (!m) return [0, 0, -1]; const v = m.VP, w = v[3] * p[0] + v[7] * p[1] + v[11] * p[2] + v[15], x = v[0] * p[0] + v[4] * p[1] + v[8] * p[2] + v[12], y = v[1] * p[0] + v[5] * p[1] + v[9] * p[2] + v[13]; return [(x / w * .5 + .5) * this.cv.clientWidth, (.5 - y / w * .5) * this.cv.clientHeight, w]; }
  ray(x, y) { const m = this.matrices(), i = inv4(m.VP), X = x / this.cv.clientWidth * 2 - 1, Y = 1 - y / this.cv.clientHeight * 2, u = z => { const q = [0, 1, 2, 3].map(k => i[k] * X + i[4 + k] * Y + i[8 + k] * z + i[12 + k]); return [q[0] / q[3], q[1] / q[3], q[2] / q[3]]; }, a = u(-1), b = u(1); return { o: a, d: unit(sub(b, a)) }; }
  touch() { if (this.hold) return; this.n = 0; this.dirty = true; if (!this.raf && !this.manual) this.raf = requestAnimationFrame(this.tick); }
  tick(t) {
    this.raf = 0; if (this.lost || this.hold) return; const moving = this.step ? this.step(t) : false; if (moving) { this.n = 0; this.dirty = true; }
    const t0 = performance.now();
    if (this.dirty) { this.renderA(); this.dirty = false; this.present(0); this.onFrame(); if (moving && this.lastT) { const dt = t - this.lastT; this.avg = this.avg ? this.avg * .9 + dt * .1 : dt; if (this.avg > 30 && this.scale > .55) { this.scale = Math.max(.55, this.scale * .85); this.avg = 18; } } }
    else if (this.hdr && this.n < N_REST && !this.slow) { // refine the still ; give up on machines that would stutter
      const k = this.avg > 24 || this.bt > 40 ? 1 : 2; for (let i = 0; i < k && this.n < N_REST; i++) this.renderB(); if (this.n > 2 && t - this.lastT < 2000) { const dt = t - this.lastT; this.bt = this.bt ? this.bt * .8 + dt * .2 : dt; if (this.bt > 160 && this.n > 9) this.slow = true; } this.present(this.slow ? 0 : smooth(8, 56, this.n)); }
    this.lastT = t; if (!this.raf && (moving || this.dirty || (this.hdr && this.n < N_REST && !this.slow))) this.raf = requestAnimationFrame(this.tick);
  }
  // ---- passes
  studio() { const { r, f } = this.basis(), a = this.cam.az, y = [Math.cos(a), Math.sin(a), 0]; this.E = [r, y, [0, 0, 1]]; this.flip = smooth(0.02, -0.30, this.cam.el); const z = this.flip; this.toW = (d) => [0, 1, 2].map(i => r[i] * d[0] + y[i] * d[1] + (i === 2 ? d[2] : 0)); this.keyE = unit([-0.52, 0.42, 1.05 * (1 - z) - 0.95 * z]); const g = this.bg[0], l = (g[0] + g[1] + g[2]) / 3; this.gnd = g.map(c => (l + (c - l) * .45) * .95 + .04); }
  lightM(dir) { const B = this.bound, z = unit(dir), x = unit(cross(Math.abs(z[2]) > .95 ? [0, 1, 0] : [0, 0, 1], z)), y = cross(z, x), R = B.r, c = B.c, s = 1 / R; return new Float32Array([x[0] * s, y[0] * s, -z[0] * s / 1.2, 0, x[1] * s, y[1] * s, -z[1] * s / 1.2, 0, x[2] * s, y[2] * s, -z[2] * s / 1.2, 0, -dot(x, c) * s, -dot(y, c) * s, dot(z, c) * s / 1.2, 1]); }
  use(n) { const p = this.P[n]; this.gl.useProgram(p.p); return p.u; }
  setClip(u, on) { const gl = this.gl, c = this.clip; gl.uniform1f(u.uCut, on && c ? 1 : 0); if (c) gl.uniform4f(u.uClip, c.n[0], c.n[1], c.n[2], c.d); }
  drawShadow(tg, dir) {
    const gl = this.gl, u = this.use('sh'), M = this.lightM(dir); gl.bindFramebuffer(gl.FRAMEBUFFER, tg.f); gl.viewport(0, 0, tg.S, tg.S); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.disable(gl.CULL_FACE); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 3);
    gl.uniformMatrix4fv(u.uVP, false, M); for (const p of this.parts) { if (!p.vis || p.ghost > .5 || p.noShadow) continue; this.setClip(u, !p.nocut); this.drawMesh(u, p); } gl.disable(gl.POLYGON_OFFSET_FILL); return M;
  }
  drawMesh(u, p) { const gl = this.gl, m = p.mesh; gl.uniform4fv(u.uQ, m.q); gl.uniformMatrix4fv(u.uM, false, p.mtx); gl.bindVertexArray(m.vao); gl.drawElements(gl.TRIANGLES, m.nt * 3, gl.UNSIGNED_SHORT, 0); }
  // back faces seen through the cut mark the stencil; a quad on the plane then gives those pixels their real depth
  solids(u, list, per) {
    const gl = this.gl, c = this.clip; gl.enable(gl.CULL_FACE); if (c) { gl.enable(gl.STENCIL_TEST); gl.stencilOp(gl.KEEP, gl.KEEP, gl.REPLACE); }
    for (const p of list) { const cut = c && !p.nocut; per && per(p); this.setClip(u, cut); if (cut) { gl.stencilFunc(gl.ALWAYS, 1, 255); gl.cullFace(gl.FRONT); this.drawMesh(u, p); } if (c) gl.stencilFunc(gl.ALWAYS, 0, 255); gl.cullFace(gl.BACK); this.drawMesh(u, p); }
    gl.disable(gl.CULL_FACE);
  }
  capDepth(VP, color) {
    const gl = this.gl, c = this.clip; if (!c) return; const u = this.use('cap'), a = unit(cross(Math.abs(c.n[2]) > .9 ? [1, 0, 0] : [0, 0, 1], c.n)), b = cross(c.n, a), R = this.bound.r * 1.6, o = add(this.bound.c, c.n, c.d - dot(this.bound.c, c.n));
    gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniform3fv(u.uO, o); gl.uniform3fv(u.uX, mul(a, R)); gl.uniform3fv(u.uY, mul(b, R)); gl.uniform3fv(u.uPN, c.n); gl.stencilFunc(gl.EQUAL, 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP); gl.depthFunc(gl.ALWAYS); if (!color) gl.colorMask(false, false, false, false); gl.bindVertexArray(this.empty); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.colorMask(true, true, true, true); gl.depthFunc(gl.LEQUAL); gl.disable(gl.STENCIL_TEST);
  }
  opaque() { return this.parts.filter(p => p.vis && p.ghost < .5); }
  renderA() {
    const gl = this.gl, T = this.T; if (!T) return; this.bounds(); this.studio(); const s = this.scale, w = Math.round(this.w * s), h = Math.round(this.h * s); this.vw = w; this.vh = h; const M = this.M = this.matrices();
    gl.disable(gl.BLEND); const kd = this.toW(this.keyE), td = [0, 0.02, this.flip > .5 ? -1 : 1]; const KM = this.drawShadow(this.kS, kd), TM = this.drawShadow(this.tS, td);
    // depth + normals
    gl.bindFramebuffer(gl.FRAMEBUFFER, T.fP); gl.viewport(0, 0, w, h); gl.clearColor(.5, .5, .5, 0); gl.clearStencil(0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT); let u = this.use('pre'); gl.uniformMatrix4fv(u.uVP, false, M.VP); this.solids(u, this.opaque()); this.capDepth(M.VP, true);
    gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(this.empty); gl.bindFramebuffer(gl.FRAMEBUFFER, T.fO); u = this.use('ao'); this.bind(0, T.zP, u.uD); this.bind(1, T.cP, u.uN); gl.uniformMatrix4fv(u.uIP, false, inv4(M.P)); const V = M.V; gl.uniformMatrix3fv(u.uV3, false, [V[0], V[1], V[2], V[4], V[5], V[6], V[8], V[9], V[10]]);
    gl.uniform2f(u.uRes, w, h); gl.uniform4f(u.uA, 13 * this.unit, .5 * h * M.t, 2.1, 110 * s * (this.w / Math.max(1, this.cv.clientWidth)) / 1.5); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.bindFramebuffer(gl.FRAMEBUFFER, T.fQ); u = this.use('bl'); this.bind(0, T.cO, u.uS); this.bind(1, T.zP, u.uD); gl.uniform2f(u.uNF, M.n, M.fr); gl.drawArrays(gl.TRIANGLES, 0, 3);
    this.scene(T.fM, M, w, h, 0, KM, TM, kd, td, [0, 0, 0], 1, s);
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, T.fM); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, T.fA); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER, null); this.n = 0; this.Ez = null;
  }
  renderB() {
    const gl = this.gl, T = this.T, i = this.n, g = 1.32471795724, f = x => x - Math.floor(x), jx = f(.5 + i / g) - .5, jy = f(.5 + i / g / g) - .5, M = this.matrices(jx, jy);
    if (i === 0) { gl.bindFramebuffer(gl.FRAMEBUFFER, T.fS); gl.viewport(0, 0, this.w, this.h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
    if (this.Ez == null) { let s = 0; for (let k = 0; k < 4000; k++) { const z = (k + .5) / 4000, a = k * 2.399963, q = Math.sqrt(1 - z * z); s += dot(envJS([q * Math.cos(a), q * Math.sin(a), z], this.gnd), [.3, .5, .2]) * z * 2; } this.Ez = s / 4000; }
    gl.disable(gl.BLEND); const ja = f(i * .7548776662) * 6.2831853, jr = Math.sqrt(f(i * .5698402910 + .5)) * .13, kE = unit(add(this.keyE, [Math.cos(ja) * jr, Math.sin(ja) * jr, 0])), kd = this.toW(kE), KM = this.drawShadow(this.kS, kd);
    const low = i % 5 === 4, j = low ? (i / 5) | 0 : i - ((i / 5) | 0), z0 = f(j * .7548776662 + .37), a0 = f(j * .5698402910 + .11) * 6.2831853, z = (low ? -1 : 1) * (z0 * .985 + .01), q = Math.sqrt(1 - z * z), dE = [q * Math.cos(a0), q * Math.sin(a0), z], L = envJS(dE, this.gnd), pdf = (low ? .2 : .8) / 6.2831853, dW = [...dE]; if (this.flip > .5) dW[2] = -dW[2]; const td = this.toW(dW), TM = this.drawShadow(this.tS, td);
    const tl = L.map(x => x / pdf), ci = low ? 0 : dot(L, [.3, .5, .2]) * Math.max(z, 0) * 2 / .8 / this.Ez; this.scene(T.fB, M, this.w, this.h, 1, KM, TM, kd, td, tl, ci, 1);
    gl.bindFramebuffer(gl.FRAMEBUFFER, T.fS); gl.viewport(0, 0, this.w, this.h); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); this.copy(T.cB); gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, null); this.n++;
  }
  copy(t) { if (!this.P.cp) this.P.cp = this.prog(VS_FS, `#version 300 es
precision highp float; precision highp sampler2D; uniform sampler2D uS; out vec4 o; void main(){ o=vec4(min(texelFetch(uS,ivec2(gl_FragCoord.xy),0).rgb,vec3(40.)),1.); }`); const u = this.use('cp'); this.bind(0, t, u.uS); this.gl.bindVertexArray(this.empty); this.gl.drawArrays(this.gl.TRIANGLES, 0, 3); }
  bind(i, t, loc) { const gl = this.gl; gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(loc, i); }
  sh9() { // irradiance / pi of the studio as 9 spherical harmonics in the studio frame
    const k = JSON.stringify(this.gnd); if (this.shK === k) return this.shV; const c = Array.from({ length: 9 }, () => [0, 0, 0]), N = 6000, A = [1, 2 / 3, 1 / 4]; for (let i = 0; i < N; i++) { const z = 1 - 2 * (i + .5) / N, a = i * 2.39996323, q = Math.sqrt(1 - z * z), x = q * Math.cos(a), y = q * Math.sin(a), L = envJS([x, y, z], this.gnd), b = [.282095, .488603 * y, .488603 * z, .488603 * x, 1.092548 * x * y, 1.092548 * y * z, .315392 * (3 * z * z - 1), 1.092548 * x * z, .546274 * (x * x - y * y)]; for (let j = 0; j < 9; j++) for (let m = 0; m < 3; m++) c[j][m] += L[m] * b[j] * 12.566371 / N; }
    const w = [.282095, .488603, .488603, .488603, 1.092548, 1.092548, .315392, 1.092548, .546274]; this.shK = k; return this.shV = new Float32Array(c.flatMap((v, j) => v.map(x => x * w[j] * A[j ? j < 4 ? 1 : 2 : 0])));
  }
  scene(fb, M, w, h, mode, KM, TM, kd, td, tl, ci, s) {
    const gl = this.gl, T = this.T, inv = [1 / w, 1 / h], B = this.bound, kr = .85 * this.unit / B.r, bc = [.5 + this.shift[0] * .5, .52 + this.shift[1] * .5, w > h ? 1.05 * w / h * .62 : 1.0 * .95, w > h ? .95 : .95 * h / w * .62]; gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, w, h); gl.clearStencil(0); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND);
    let u = this.use('bg'); const bgU = u => { gl.uniform2f(u.uInv, ...inv); gl.uniform3fv(u.uB0, this.bg[0]); gl.uniform3fv(u.uB1, this.bg[1]); gl.uniform4f(u.uBC, ...bc); }; bgU(u); gl.bindVertexArray(this.empty); gl.drawArrays(gl.TRIANGLES, 0, 3);
    const sh = u => { gl.uniform1f(u.uSeed, mode ? this.n % 64 : 0); this.bindS(4, this.kS.t, u.uK); this.bindS(5, this.tS.t, u.uT); gl.uniformMatrix4fv(u.uKM, false, KM); gl.uniformMatrix4fv(u.uTM, false, TM); gl.uniform4f(u.uSP, kr, mode === 1 ? 1.2 / 1024 : 7 * this.unit / B.r, 0, 0); };
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    if (this.flip < .5 && !this.noFloor) { u = this.use('floor'); bgU(u); sh(u); gl.uniformMatrix4fv(u.uVP, false, M.VP); const R = B.r * 2.2; gl.uniform3f(u.uO, B.c[0], B.c[1], this.floor - .05); gl.uniform3f(u.uX, R, 0, 0); gl.uniform3f(u.uY, 0, R, 0); gl.uniform1i(u.uMode, mode); gl.uniform4f(u.uFl, .40, .56, 1 - smooth(.0, .45, this.flip), 0); gl.uniform1f(u.uCi, ci); gl.uniform3f(u.uFC, B.c[0], B.c[1], B.r * this.spread); gl.depthMask(false); gl.bindVertexArray(this.empty); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true); }
    u = this.use('main'); gl.uniformMatrix4fv(u.uVP, false, M.VP); gl.uniform3fv(u.uEye, M.eye); gl.uniform2f(u.uInv, mode ? 1 / this.w * this.scale : 1 / this.w, mode ? 1 / this.h * this.scale : 1 / this.h); gl.uniform1i(u.uMode, mode); gl.uniform1f(u.uBs, this.unit); gl.uniform3fv(u.uKD, kd); gl.uniform3f(u.uTD, ...td); gl.uniform3f(u.uTL, ...tl); gl.uniform3f(u.uKC, 1.75, 1.71, 1.64); gl.uniform3fv(u.uSH, this.sh9()); const E = this.E; gl.uniformMatrix3fv(u.uE, false, [E[0][0], E[1][0], E[2][0], E[0][1], E[1][1], E[2][1], E[0][2], E[1][2], E[2][2]]); gl.uniform1f(u.uFlip, this.flip); gl.uniform1f(u.uFi, this.fill); gl.uniform1f(u.uOv, 1 - .86 * smooth(.75, 1.4, Math.abs(this.cam.el))); gl.uniform3fv(u.uGnd, this.gnd); this.bind(2, T.cQ, u.uAO); sh(u);
    if (this.clip) { const n = this.clip.n, a = Math.abs(n[2]) > .9 ? [1, 0, 0] : unit(cross([0, 0, 1], n)), b = cross(n, a); gl.uniform3fv(u.uHX, a); gl.uniform3fv(u.uHY, b); }
    const hs = 2 ** Math.round(Math.log2(this.cam.size / 95)) * 1.9, HA = [[.7071, .7071], [-.7071, .7071], [.866, .5], [-.5, .866]];
    const per = p => { const m = p.mat; gl.uniform3fv(u.uBase, m.c); gl.uniform4f(u.uMR, m.m, m.r, m.s, m.k); gl.uniform4f(u.uTint, p.tint[0], p.tint[1], p.tint[2], p.tint[3]); gl.uniform1f(u.uGhost, p.ghost); const a = HA[p.ix % 4]; gl.uniform3f(u.uHatch, a[0], a[1], hs * (p.ix % 3 === 1 ? 1.35 : 1)); };
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 1); this.solids(u, this.opaque(), per); gl.disable(gl.POLYGON_OFFSET_FILL); this.capDepth(M.VP, false);
    // see-through parts : nearest layer only
    const gh = this.parts.filter(p => p.vis && p.ghost >= .5); if (gh.length) { u = this.use('main'); gl.colorMask(false, false, false, false); for (const p of gh) { this.setClip(u, !p.nocut); this.drawMesh(u, p); } gl.colorMask(true, true, true, true); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK); gl.uniform1i(u.uMode, 2); for (const p of gh) { per(p); this.setClip(u, !p.nocut); this.drawMesh(u, p); } gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); }
    // selected face
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    for (const F of this.faceSel || []) { const p = F.part; if (!p.vis) continue; u = this.use('face'); gl.uniformMatrix4fv(u.uVP, false, M.VP); gl.uniform4f(u.uC, ...(F.c || [.1, .75, 1]), .62); this.setClip(u, !p.nocut); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-1, -2); const m = p.mesh; gl.uniform4fv(u.uQ, m.q); gl.uniformMatrix4fv(u.uM, false, p.mtx); gl.bindVertexArray(m.vao); gl.drawElements(gl.TRIANGLES, F.f[1] * 3, gl.UNSIGNED_SHORT, F.f[0] * 6); gl.disable(gl.POLYGON_OFFSET_FILL); }
    // CAD edges
    u = this.use('ln'); gl.uniformMatrix4fv(u.uVP, false, M.VP); gl.uniform2f(u.uRes, w, h); gl.uniform3fv(u.uEye, M.eye); gl.uniform1f(u.uDash, 0); gl.uniform1f(u.uNr, M.n * 1.0005); gl.uniform1f(u.uPull, this.cam.size * .0014); const px = this.w * s / Math.max(1, this.cv.clientWidth);
    if (this.edges) for (const p of this.parts) { if (!p.vis || !p.mesh.ne) continue; const sel = p.tint[3] > .5, e = p.mat.e; gl.uniform4f(u.uC, sel ? p.tint[0] * 1.5 : e[0], sel ? p.tint[1] * 1.5 : e[1], sel ? p.tint[2] * 1.5 : e[2], (sel ? .95 : e[3]) * (p.ghost > .5 ? .8 : 1)); gl.uniform1f(u.uSoft, .22); gl.uniform1f(u.uWd, px * (sel ? 1.0 : .62)); this.setClip(u, !p.nocut); gl.uniform4fv(u.uQ, p.mesh.q); gl.uniformMatrix4fv(u.uM, false, p.mtx); gl.bindVertexArray(p.mesh.lv); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, p.mesh.ne - 1); }
    if (this.lines.length) { gl.bindVertexArray(this.dyn.vao); if (this.linesNew) { gl.bindBuffer(gl.ARRAY_BUFFER, this.dyn.buf); const tot = this.lines.reduce((a, l) => a + l.d.length, 0), d = new Float32Array(tot); let o = 0; for (const l of this.lines) { l.o = o / 8; d.set(l.d, o); o += l.d.length; } gl.bufferData(gl.ARRAY_BUFFER, d, gl.DYNAMIC_DRAW); this.linesNew = false; }
      gl.bindBuffer(gl.ARRAY_BUFFER, this.dyn.buf); gl.uniform4f(u.uQ, 0, 0, 0, 1); gl.uniformMatrix4fv(u.uM, false, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); gl.uniform1f(u.uCut, 0); for (const l of this.lines) { gl.uniform4f(u.uC, ...l.c); gl.uniform1f(u.uWd, px * (l.w || .7)); gl.uniform1f(u.uDash, (l.dash || 0) * px); for (let k = 0; k < 2; k++) gl.vertexAttribPointer(k, 4, gl.FLOAT, false, 32, l.o * 32 + k * 16); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, l.d.length / 8); } }
    gl.depthMask(true); gl.disable(gl.BLEND); gl.bindVertexArray(null);
  }
  bindS(i, t, loc) { const gl = this.gl; gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(loc, i); }
  present(k) { const gl = this.gl, T = this.T, u = this.use('out'); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.w, this.h); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); this.bind(0, T.cA, u.uA); this.bind(1, T.cS, u.uB); gl.uniform2f(u.uInv, 1 / this.w, 1 / this.h); gl.uniform2f(u.uSc, this.vw / this.w, this.vh / this.h); gl.uniform1f(u.uN, Math.max(1, this.n)); gl.uniform1f(u.uK, k); gl.bindVertexArray(this.empty); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  renderStill(n = N_REST) { this.renderA(); this.dirty = false; for (let i = 0; i < n; i++) this.renderB(); this.present(n ? 1 : 0); this.onFrame(); }
  // ---- section outline : mesh x plane
  contour() {
    this.lines = this.lines.filter(l => !l.contour); const c = this.clip; this.linesNew = true; if (!c) return; const out = [];
    for (const p of this.parts) { if (!p.vis || p.nocut || p.ghost > .5) continue; const m = p.mesh, M = p.mtx, n = [M[0] * c.n[0] + M[1] * c.n[1] + M[2] * c.n[2], M[4] * c.n[0] + M[5] * c.n[1] + M[6] * c.n[2], M[8] * c.n[0] + M[9] * c.n[1] + M[10] * c.n[2]], d = c.d - (M[12] * c.n[0] + M[13] * c.n[1] + M[14] * c.n[2]), k = dot(n, m.c) - d; if (Math.abs(k) > m.R + .01) continue;
      const P = m.pos, I = m.idx, S = new Float32Array(m.nv); for (let i = 0; i < m.nv; i++) S[i] = P[i * 3] * n[0] + P[i * 3 + 1] * n[1] + P[i * 3 + 2] * n[2] - d - 1e-4;
      for (let t = 0; t < I.length; t += 3) { const a = I[t], b = I[t + 1], e = I[t + 2], sa = S[a] > 0, sb = S[b] > 0, se = S[e] > 0; if (sa === sb && sb === se) continue; const q = []; for (const [i, j] of [[a, b], [b, e], [e, a]]) if ((S[i] > 0) !== (S[j] > 0)) { const f = S[i] / (S[i] - S[j]); q.push(xf(M, [P[i * 3] + (P[j * 3] - P[i * 3]) * f, P[i * 3 + 1] + (P[j * 3 + 1] - P[i * 3 + 1]) * f, P[i * 3 + 2] + (P[j * 3 + 2] - P[i * 3 + 2]) * f])); } if (q.length === 2) out.push(...q[0], 2, ...q[1], 2); } }
    if (out.length) this.lines.push({ contour: true, d: out, c: [.012, .014, .03, .95], w: .95 });
  }
  // ---- nearest solid under a screen point, honouring the cut
  pick(x, y) {
    const { o, d } = this.ray(x, y), c = this.clip; let best = null; let t0 = 0; if (c) { const dn = dot(c.n, d), s = c.d - dot(c.n, o); if (s < 0) t0 = dn < 0 ? s / dn : Infinity; }
    for (const p of this.parts) {
      if (!p.vis || p.ghost > .5) continue; const M = p.mtx, m = p.mesh, w = xf(M, m.c), oc = sub(w, o), tc = dot(oc, d); if (dot(oc, oc) - tc * tc > m.R * m.R * 1.01) continue; const cut = c && !p.nocut;
      const ro = sub(o, [M[12], M[13], M[14]]), O = [M[0] * ro[0] + M[1] * ro[1] + M[2] * ro[2], M[4] * ro[0] + M[5] * ro[1] + M[6] * ro[2], M[8] * ro[0] + M[9] * ro[1] + M[10] * ro[2]], D = [M[0] * d[0] + M[1] * d[1] + M[2] * d[2], M[4] * d[0] + M[5] * d[1] + M[6] * d[2], M[8] * d[0] + M[9] * d[1] + M[10] * d[2]], P = m.pos, I = m.idx;
      for (let t = 0; t < I.length; t += 3) { const a = I[t] * 3, b = I[t + 1] * 3, e = I[t + 2] * 3, ax = P[a], ay = P[a + 1], az = P[a + 2], ux = P[b] - ax, uy = P[b + 1] - ay, uz = P[b + 2] - az, vx = P[e] - ax, vy = P[e + 1] - ay, vz = P[e + 2] - az, hx = D[1] * vz - D[2] * vy, hy = D[2] * vx - D[0] * vz, hz = D[0] * vy - D[1] * vx, det = ux * hx + uy * hy + uz * hz; if (Math.abs(det) < 1e-12) continue; const f = 1 / det, sx = O[0] - ax, sy = O[1] - ay, sz = O[2] - az, u = f * (sx * hx + sy * hy + sz * hz); if (u < 0 || u > 1) continue; const qx = sy * uz - sz * uy, qy = sz * ux - sx * uz, qz = sx * uy - sy * ux, v = f * (D[0] * qx + D[1] * qy + D[2] * qz); if (v < 0 || u + v > 1) continue; const tt = f * (vx * qx + vy * qy + vz * qz); if (tt < (cut ? t0 : 0) - 1e-6 || (best && tt >= best.t)) continue; best = { t: tt, part: p, tri: t / 3, cap: cut && det < 0 && t0 > 0 }; }
    }
    if (!best) return null; const p = best.part; best.hit = add(o, d, best.t); if (best.cap) { best.hit = add(o, d, t0); } best.face = p.mesh.faces.find(f => best.tri >= f[0] && best.tri < f[0] + f[1]); return best;
  }
}
