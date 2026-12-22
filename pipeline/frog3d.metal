#include <metal_stdlib>
using namespace metal;
// ---- uniforms (float array) ----
#define TIME u[0]
#define SCN  int(u[1])            // 0 well world, 1 open sea, 2 underwater
#define CAM  float3(u[2],u[3],u[4])
#define TGT  float3(u[5],u[6],u[7])
#define FOV  u[8]
#define FOC  u[9]
#define APR  u[10]
#define ROLL u[11]
#define FROG float3(u[12],u[13],u[14])
#define FROGA u[15]
#define FHOP u[16]
#define FGAPE u[17]
#define FBLINK u[18]
#define FPUFF u[19]
#define TURT float3(u[20],u[21],u[22])
#define TURTA u[23]
#define TWALK u[24]
#define TREACH u[25]
#define TNOD u[26]
#define TROLL u[27]
#define PERS float3(u[28],u[29],u[30])
#define PERSA u[31]
#define PSLUMP u[32]
#define PHONE u[33]
#define HEART u[34]
#define SUNA u[35]                // sun azimuth
#define SUNE u[36]                // sun elevation
#define COAST u[37]
#define STORM u[38]
#define SHAFT u[39]
#define PGAZE u[40]
#define DEPTH u[41]
#define FSC u[42]
#define SPLASH u[43]
#define EXPO u[44]
#define ONF u[45]                 // objects on/off: frog, turtle, person
#define ONT u[46]
#define ONP u[47]
#define DUSK u[48]
#define BOAT u[49]
#define FTILT u[50]
#define RING u[51]
typedef constant float* UP;

static float h11(float n){ return fract(sin(n)*43758.5453); }
static float h21(float2 p){ p=fract(p*float2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
static float h31(float3 p){ p=fract(p*float3(.1031,.1030,.0973)); p+=dot(p,p.yzx+33.33); return fract((p.x+p.y)*p.z); }
static float n2(float2 p){ float2 i=floor(p),f=fract(p); f=f*f*(3-2*f); return mix(mix(h21(i),h21(i+float2(1,0)),f.x),mix(h21(i+float2(0,1)),h21(i+float2(1,1)),f.x),f.y); }
static float n3(float3 p){ float3 i=floor(p),f=fract(p); f=f*f*(3-2*f);
  return mix(mix(mix(h31(i),h31(i+float3(1,0,0)),f.x),mix(h31(i+float3(0,1,0)),h31(i+float3(1,1,0)),f.x),f.y),
             mix(mix(h31(i+float3(0,0,1)),h31(i+float3(1,0,1)),f.x),mix(h31(i+float3(0,1,1)),h31(i+float3(1,1,1)),f.x),f.y),f.z); }
static float fbm2(float2 p){ float a=.5,s=0; for(int i=0;i<5;i++){ s+=a*n2(p); p=float2x2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
static float fbm3(float3 p){ float a=.5,s=0; for(int i=0;i<4;i++){ s+=a*n3(p); p=p*2.03+float3(1.7,9.2,3.1); a*=.5; } return s; }
static float smin(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
static float smax(float a,float b,float k){ return -smin(-a,-b,k); }
static float el(float3 p,float3 r){ float k0=length(p/r),k1=length(p/(r*r)); return k0<1e-4?-min(r.x,min(r.y,r.z)):k0*(k0-1.)/k1; }
static float cap(float3 p,float3 a,float3 b,float ra,float rb){ float3 pa=p-a,ba=b-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.); return length(pa-ba*h)-mix(ra,rb,h); }
static float rbox(float3 p,float3 b,float r){ float3 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
static float2 rot(float2 p,float a){ float c=cos(a),s=sin(a); return float2(c*p.x-s*p.y,s*p.x+c*p.y); }
static float2 mn(float2 a,float2 b){ return a.x<b.x?a:b; }

// ---- characters: x = distance, y = material ----
// 1 stone 2 ground 3 frog skin 4 eye 5 shell 6 turtle skin 7 well water 8 hoodie 9 skin 10 hair 11 phone 12 screen 13 heart 14 mouth 15 trousers 16 rock 17 wood 18 sail 19 line 20 ledge
static float2 frogSD(float3 p,UP u){
  p=(p-FROG); p.xz=rot(p.xz,FROGA); p/=FSC; p.yz=rot(p.yz,-FTILT);
  float bd=length(p-float3(0,.18,0))-.62; if(bd>.25) return float2(bd*FSC,3);
  float br=.004*sin(TIME*2.6); float3 q=p; q.x=abs(q.x); float h=FHOP;
  float3 b=q-float3(0,.17,-.02); b.yz=rot(b.yz,.38-.3*h);
  float d=el(b,float3(.175+br,.13+br,.235));
  float3 hd=q-float3(0,.275,.15); d=smin(d,el(hd,float3(.165,.095,.15)),.09);
  d=smin(d,length(q-float3(0,.2,.2))-(.055+.075*FPUFF),.06);
  d=smin(d,length(q-float3(.093,.352,.155))-.058,.035);
  float3 th=mix(float3(.165,.1,-.07),float3(.13,.1,-.22),h); float3 t=q-th; t.yz=rot(t.yz,-.5+.9*h); d=smin(d,el(t,float3(.068,.09,.14)),.035);
  float3 kn=mix(float3(.2,.05,.03),float3(.15,.02,-.36),h), ft=mix(float3(.225,.018,.12),float3(.17,-.06,-.52),h), an=mix(float3(.19,.03,-.12),float3(.17,.03,-.44),h);
  d=smin(d,cap(q,kn,an,.034,.024),.03); d=smin(d,cap(q,an,ft,.024,.016),.02);
  for(int i=-1;i<=1;i++){ float3 e=ft+float3(.034*i,-.004,.05-.012*abs(float(i)))*float3(1,1,h>.5?-1.:1.); d=smin(d,min(cap(q,ft,e,.012,.01),length(e-q)-.0135),.012); }
  float3 fh=mix(float3(.15,.02,.21),float3(.12,.03,.3),h); d=smin(d,cap(q,float3(.11,.17,.12),fh,.034,.02),.04);
  for(int i=-1;i<=1;i++){ float3 e=fh+float3(.026*i+.008,-.004,.036); d=smin(d,min(cap(q,fh,e,.01,.008),length(e-q)-.0112),.01); }
  d+=.0035*(n3(p*46.)-.5);
  float2 r=float2(d,3);
  float g=.006+.045*FGAPE; float3 m=q-float3(0,.262-.02*FGAPE+.35*q.x*q.x*(1-FGAPE),.26); float mo=el(m,float3(.135-.03*FGAPE,g,.14)); r=float2(smax(r.x,-mo,.008),mo<.004?14.:3.);
  float ey=length(q-float3(.103,.36,.17))-.05; float lid=FBLINK; if(lid<.95) { float cut=q.y-(.36+.05*(1-2*lid)); r=mn(r,float2(max(ey,lid>.02?cut:-1.),4)); }
  if(lid>.02){ float l=max(length(q-float3(.103,.36,.17))-.054,-(q.y-(.36+.05*(1-2*lid)))); r=mn(r,float2(l,3)); }
  return float2(r.x*FSC*.85,r.y);
}
static float2 turtleSD(float3 p,UP u){
  p-=TURT; p.xz=rot(p.xz,TURTA); p.xy=rot(p.xy,TROLL);
  float bd=length(p-float3(0,.5,.25))-1.55; if(bd>.35) return float2(bd,5);
  float3 q=p; q.x=abs(q.x); float w=TWALK;
  float3 s=p-float3(0,.5,0); float dome=el(s,float3(.76,.52,.98)); dome=smax(dome,-(p.y-.44),.06);
  float2 hx=p.xz*float2(3.1,2.7)+float2(.5*fmod(floor(p.z*2.7+50.),2.),0); float2 c=abs(fract(hx)-.5); float ed=.5-max(c.x,c.y);
  dome-=.035*smoothstep(0.,.16,ed)+.0022*sin(ed*46.)*smoothstep(.05,.2,ed);
  float rim=el(p-float3(0,.45,0),float3(.86,.085,1.08))-.01*sin(atan2(p.x,p.z)*22.); float d=smin(dome,rim,.05); float2 r=float2(d,5);
  float k=el(p-float3(0,.38,0),float3(.66,.14,.86));
  float sg=p.x>0?1.:-1.; float sw=.16*sin(w*6.283+(p.x>0?0.:3.14)); float re=p.x>0?TREACH:TREACH*.25;
  float3 fk=float3(.58,.4,.62), ff=mix(float3(.74,.09+.10*max(0.,sin(w*6.283+(p.x>0?1.57:4.71)))*step(.001,fract(w)),.82+sw),float3(.52,-.42,1.24),re);
  float3 fe=mix((fk+ff)*.5,float3(.55,.46,1.13),re); k=smin(k,min(cap(q,fk,fe,.175,.15),cap(q,fe,ff,.15,.13)),.09); for(int i=-1;i<=1;i++) k=smin(k,length(q-ff-float3(.07*i,-.03,.11))-.045,.03);
  float3 bk=float3(.56,.38,-.62), bf=float3(.72,.09,-.8-sw); k=smin(k,cap(q,bk,bf,.165,.13),.09); for(int i=-1;i<=1;i++) k=smin(k,length(q-bf-float3(.07*i,-.03,.11))-.04,.03);
  k=smin(k,cap(p,float3(0,.38,-.95),float3(0,.3,-1.22),.07,.015),.05);
  float3 hd=float3(0,.86+TNOD,1.42); k=smin(k,cap(p,float3(0,.44,.85),hd-float3(0,.05,.12),.17,.13),.12);
  float3 e=p-hd; k=smin(k,el(e,float3(.17,.15,.225)),.06); k=smin(k,el(e-float3(0,-.035,.13),float3(.115,.085,.13)),.05);
  float3 em=float3(abs(e.x),e.y,e.z); k=smin(k,length(em-float3(.115,.075,.085))-.052,.03);
  k=smax(k,-el(e-float3(0,-.055+.25*e.x*e.x,.2),float3(.12,.006,.12)),.01);
  k+=.012*(n3(p*float3(16,24,16))-.5);
  r=mn(r,float2(k,6)); r=mn(r,float2(length(em-float3(.13,.082,.1))-.044,4));
  return float2(r.x*.8,r.y);
}
static float3 phonePos(UP u){ float3 q=mix(float3(0,.62,.46),float3(.1,.42,.42),PGAZE); q.xz=rot(q.xz,-PERSA); return PERS+q; }
static float2 personSD(float3 p,UP u){
  p-=PERS; p.xz=rot(p.xz,PERSA); float bd=length(p-float3(0,.6,.1))-1.0; if(bd>.3) return float2(bd,8);
  float3 q=p; q.x=abs(q.x); float s=PSLUMP;
  float3 ch=float3(0,.62,.02+.07*s), hd=float3(0,1.03-.05*s,.05+.15*s);
  float d=cap(p,float3(0,.2,0),ch,.235,.175); d=smin(d,cap(q,float3(.0,.68,.02+.06*s),float3(.17,.66,.03+.06*s),.1,.085),.08);
  d=smin(d,el(p-hd-float3(0,-.18,-.07),float3(.17,.09,.13)),.06);                                   // hood
  float3 el_=mix(float3(.29,.4,.17),float3(.3,.4,.12),PGAZE), ha=mix(float3(.075,.56,.4),float3(.1,.36,.4),PGAZE);
  d=smin(d,cap(q,float3(.2,.64,.04+.05*s),el_,.075,.068),.03); d=smin(d,cap(q,el_,ha,.066,.052),.03);
  d-=.006*sin(p.y*90.)*smoothstep(.26,.2,p.y); float2 r=float2(d,8);
  float L=smin(cap(q,float3(.13,.13,.02),float3(.4,.12,.3),.13,.1),cap(q,float3(.4,.12,.3),float3(.02,.08,.42),.1,.075),.05); r=mn(r,float2(L,15));
  r=mn(r,float2(el(q-float3(.1,.06,.47),float3(.12,.06,.07)),18));
  float3 h=p-hd; h.yz=rot(h.yz,.34*s-.1*PGAZE); float3 hq=float3(abs(h.x),h.y,h.z);
  float f=el(h,float3(.168,.185,.175)); f=smin(f,length(h-float3(0,-.02,.172))-.02,.03); f=smin(f,length(hq-float3(.168,-.01,0))-.036,.02); f=min(f,length(q-ha-float3(-.01,.015,.04))-.046);
  r=mn(r,float2(f,9)); r=mn(r,float2(length(hq-float3(.062,.012,.158))-.0215,4.5)); r=mn(r,float2(min(el(float3(h.x,h.y+.078-1.6*h.x*h.x,h.z-.158),float3(.036,.0065,.016)),cap(hq,float3(.038,.062,.160),float3(.088,.060,.142),.0085,.006)),10));
  float hr=smax(el(h-float3(0,.035,-.025),float3(.19,.19,.19)),-(-h.z*1.05+h.y*1.0-.045+.02*sin(h.x*40.)),.03); hr+=.008*sin(h.x*70.+h.z*20.); r=mn(r,float2(hr,10));
  float3 ph=mix(float3(0,.62,.46),float3(.1,.42,.42),PGAZE); float3 z=p-ph; z.yz=rot(z.yz,-.55); float b=rbox(z,float3(.075,.14,.012),.012); r=mn(r,float2(b,(z.z<-.008&&abs(z.x)<.066&&abs(z.y)<.128)?12.:11.));
  return float2(r.x*.85,r.y);
}
static float heartSD(float3 p,UP u){                // small hearts rising from the phone
  if(HEART<=.01) return 1e3; float3 o=phonePos(u)+float3(0,.25,0); float d=1e3;
  for(int i=0;i<7;i++){ float a=fract(TIME*.23+i/7.); float3 c=o+float3(.30*sin(a*4.+i*2.1),a*1.5,.26*cos(a*4.+i*1.7)); float sc=.07*smoothstep(.45,.95,length(CAM-c))*smoothstep(0.,.12,a)*(1-smoothstep(.75,1.,a))*HEART; if(sc<.004) continue;
    float3 q=(p-c)/sc; { float3 f=normalize(CAM-c),x=normalize(cross(float3(0,.857,.515),f)),y=cross(f,x); q=float3(dot(q,x),dot(q,y),dot(q,f)); q.xy=rot(q.xy,.25*sin(TIME*2.+i)); q.xz=rot(q.xz,.5*sin(TIME*1.6+i*1.3)); } q.x=abs(q.x); float3 k=q; k.y-=.62*sqrt(k.x*k.x+.02)*(1.25-.35*k.x)-.25; d=min(d,(el(k,float3(1,.92,.5)))*sc*.55); }
  return d; }

static float gH(float2 x,UP u){ float r=length(x); float h=.16*fbm2(x*.55)+.03*n2(x*4.)-.08; h+=(1-COAST)*smoothstep(7.,30.,r)*(3.2*n2(x*.07+3.)+.8*n2(x*.2)); h*=smoothstep(1.2,2.6,r); 
  if(COAST>.5) h-=smoothstep(3.6,5.4,x.y+.5*n2(x*.8))*6.; return h; }
static float grass(float3 p,UP u){ float g=gH(p.xz,u); float y=p.y-g; if(y>.3) return y-.22; float R=length(p.xz); if(R<1.38||R>9.) return 1e3; float d=1e3;
  for(int k=0;k<2;k++){ float cs=k==0?.075:.105; float2 q=p.xz+k*float2(.031,.047); float2 i=floor(q/cs); float2 f=(fract(q/cs)-.5)*cs; float a=h21(i+k*7.),b=h21(i+k*7.+19.),hh=.07+.13*b*smoothstep(.2,.6,n2(p.xz*1.7)+.2)+.05*smoothstep(1.9,1.4,R); f-=(float2(a,b)-.5)*cs*.5; float v=clamp(y/hh,0.,1.); f-=(float2(cos(a*6.28),sin(a*6.28))*.045+float2(.02*sin(TIME*1.7+p.x*2.+p.z),0))*v*v; d=min(d,max(length(f)-.0085*(1.-v*.92),y-hh)); } return d*.62; }
static float2 wellSD(float3 p,UP u){
  float r=length(p.xz); if(r>2.1) return float2(r-1.7,1);
  float a=atan2(p.z,p.x); float2 res;
  { float row=floor(p.y/.235); float cu=a*(15./6.28318)+.5*fmod(row+100.,2.)+.13*h11(row); float ci=floor(cu); float2 f=float2((fract(cu)-.5)*6.28318*r/15.,(fract(p.y/.235)-.5)*.235);
    float hb=h21(float2(fmod(ci+30.,15.),row)); float2 hw=float2(.5*6.28318*r/15.,.1175)-.014; float2 e=abs(f)-hw+.03; float g=length(max(e,0.))-.03; float bump=.035*smoothstep(.022,-.02,g)*(.75+.5*hb);
    float w=max(abs(r-1.17)-.155,p.y-.47); res=float2((w-bump+.018)*.72,1); }
  { float n=11.; float cu=a*(n/6.28318); float ci=floor(cu); float x=(fract(cu)-.5)*6.28318*1.17/n; float hb=h21(float2(ci,7.)); float3 q=float3(x,p.y-.545-.02*hb,r-1.17-.02*(hb-.5)); float c=rbox(q,float3(.5*6.28318*1.17/n-.013,.1,.25),.05); c+=.012*(n3(p*9.)-.5); res=mn(res,float2(c*.8,1)); }
  { float3 q=p-float3(-.72,-1.42,-.42); q.xz=rot(q.xz,-.53); float l=rbox(q,float3(.44,.085,.36),.05)+.02*n3(p*6.); res=mn(res,float2(l*.8,20)); }
  return res; }
static float2 map(float3 p,UP u){
  float2 r=float2(1e3,0);
  if(SCN==0){ r=wellSD(p,u); float R=length(p.xz); float g=max((p.y-gH(p.xz,u))*.75,1.2-R); r=mn(r,float2(g,2)); if(g<.4&&CAM.y>0.) r=mn(r,float2(grass(p,u),21)); r=mn(r,float2(max(p.y+4.,R-1.2),1)); if(ONP>.5&&PERS.y<-1.){ float3 q=p-float3(PERS.x,PERS.y-.13,PERS.z+.1); float l=el(q,float3(.62,.17,.58))+.03*n3(p*5.); r=mn(r,float2(smax(l,q.y-.12,.04)*.8,20)); } }
  if(SCN==1){ float3 q=p-float3(3.1,-1.,9.); q.xz=rot(q.xz,.5); float k=el(q,float3(1.35,3.1,1.1)); k=smin(k,el(q-float3(-1.3,-.6,.4),float3(1.,1.7,.9)),.6); k+=.35*(fbm3(p*1.3)-.5); r=float2(k*.6,16);
    if(BOAT>.5){} }
  if(ONF>.5) r=mn(r,frogSD(p,u)); if(ONT>.5) r=mn(r,turtleSD(p,u)); if(ONP>.5){ r=mn(r,personSD(p,u)); if(HEART>.01) r=mn(r,float2(heartSD(p,u),13)); }
  return r; }
static float3 nrm(float3 p,float e,UP u){ float2 k=float2(1,-1); return normalize(k.xyy*map(p+k.xyy*e,u).x+k.yyx*map(p+k.yyx*e,u).x+k.yxy*map(p+k.yxy*e,u).x+k.xxx*map(p+k.xxx*e,u).x); }
static float shadow(float3 o,float3 d,float mx,float k,UP u){ float t=.02,s=1; for(int i=0;i<34;i++){ float h=map(o+d*t,u).x; s=min(s,k*h/t); t+=clamp(h,.02,.5); if(s<.004||t>mx) break; } s=clamp(s,0.,1.); return s*s*(3-2*s); }
static float ao(float3 p,float3 n,UP u){ float s=0,w=1; for(int i=1;i<=4;i++){ float h=.045*i*i*.7; s+=(h-map(p+n*h,u).x)*w; w*=.55; } return clamp(1-1.9*s,0.,1.); }

// ---- sky ----
static float3 sunDir(UP u){ return normalize(float3(sin(SUNA)*cos(SUNE),sin(SUNE),cos(SUNA)*cos(SUNE))); }
static float3 sunCol(UP u){ return mix(mix(float3(1.7,1.55,1.3),float3(2.3,1.15,.5),DUSK),float3(.25,.3,.35),STORM); }
static float3 sky(float3 d,UP u,bool disc){
  float3 s=sunDir(u); float y=max(d.y,0.); float m=max(dot(d,s),0.);
  float3 day=mix(float3(.62,.78,.9),float3(.13,.33,.66),pow(y,.55)); float3 dk=mix(float3(1.05,.56,.28),float3(.16,.2,.42),smoothstep(0.,.55,pow(y,.75))); dk=mix(dk,float3(.72,.36,.42),.5*exp(-pow((y-.22)*5.,2.)));
  float3 c=mix(day,dk,DUSK); c+=mix(float3(.5,.42,.3),float3(1.2,.55,.18),DUSK)*(.35*pow(m,6.)+.5*pow(m,48.));
  float2 q=d.xz/(d.y+.16); float cl=fbm2(q*.9+float2(TIME*.01,0)); float cv=smoothstep(.5-.22*STORM,.82-.15*STORM,cl)*smoothstep(0.,.16,d.y);
  float3 cc=mix(mix(float3(1.02,1,.97),float3(1.35,.72,.5),DUSK),float3(.23,.26,.3),STORM); c=mix(c,cc*(.7+.6*m*(1-STORM)),cv*.8); c=mix(c,mix(float3(.33,.37,.41),float3(.12,.15,.19),pow(y,.5)),STORM*.88);
  if(disc) c+=(1-STORM)*sunCol(u)*9.*smoothstep(.99935,.9997,dot(d,s)); 
  return c; }

// ---- sea surface ----
static float seaH(float2 x,UP u,int oct){ float a=.17*(1+1.9*STORM),f=.55,h=0; float2 d=float2(.8,.6); float t=TIME*1.15*(1+.35*STORM); for(int i=0;i<oct;i++){ float ph=dot(d,x)*f+t*sqrt(f)*1.5+i*1.3; float w=exp(sin(ph)-1.); h+=a*w; x+=d*w*cos(ph)*a*-.35; a*=.69; f*=1.42; d=rot(d,1.27+i*.5); } return h-.25*(1+1.2*STORM); }
static float3 seaN(float2 x,float e,UP u){ float h=seaH(x,u,11); return normalize(float3(h-seaH(x+float2(e,0),u,11),e,h-seaH(x+float2(0,e),u,11))); }
#define SEAY (SCN==0?-2.6:0.)
static float seaHit(float3 o,float3 d,float tm,UP u){ if(SCN==2) return -1; if(SCN==0&&COAST<.5) return -1; float top=SEAY+.75; float t=o.y>top?(d.y<-1e-4?(top-o.y)/d.y:1e6):0.; if(t>tm||t>400.) return -1;
  for(int i=0;i<70;i++){ float3 p=o+d*t; float h=p.y-SEAY-seaH(p.xz,u,t>40.?4:6); if(h<.002*t+.002) return t; t+=h*.62+.001*t; if(t>tm||t>400.) return -1; } return t; }
static float3 seaShade(float3 p,float3 d,float t,UP u){ float3 n=seaN(p.xz,.01+.0022*t,u); n=normalize(mix(n,float3(0,1,0),smoothstep(10.,220.,t)*.86)); float3 s=sunDir(u); float fr=.02+.98*pow(1-max(dot(n,-d),0.),5.); float3 r=reflect(d,n); r.y=abs(r.y);
  float3 deep=mix(float3(.004,.07,.10),float3(.015,.045,.075),DUSK); deep=mix(deep,float3(.02,.04,.05),STORM); float h=p.y-SEAY; float3 c=deep+(1-STORM)*mix(float3(.02,.24,.22),float3(.13,.12,.1),DUSK)*smoothstep(-.25,.4,h)*(.35+.65*pow(max(dot(d,s),0.),3.));
  c=mix(c,sky(r,u,false),fr); c+=(1-STORM)*sunCol(u)*(2.6*pow(max(dot(r,s),0.),420.)+.35*pow(max(dot(r,s),0.),40.)); float fo=smoothstep(.16,.42,h/(1+1.3*STORM)+.12*fbm2(p.xz*3.))*fbm2(p.xz*7.); c+=fo*(.35+.4*STORM)*(1-smoothstep(5.,70.,t)); return c; }

// ---- shading ----
struct Mat{ float3 a; float ro; float sss; float3 e; float sp; };
static Mat mat(float id,float3 p,thread float3& n,UP u){
  Mat m; m.a=float3(.5); m.ro=.7; m.sss=0; m.e=0; m.sp=.3;
  if(id<1.5||(id>19.5&&id<20.5)||abs(id-16.)<.3){ float f=fbm3(p*5.); float b=h31(floor(float3(atan2(p.z,p.x)*2.387,p.y/.235,1.))); m.a=mix(float3(.30,.27,.25),float3(.52,.46,.40),f*.7+.4*b); float ms=smoothstep(.42,.66,fbm3(p*2.2+4.)+.22*n.y-.10*smoothstep(-1.5,.5,p.y)); if(id<16.5&&id>15.) ms*=.4*step(.3,p.y); m.a=mix(m.a,float3(.12,.21,.05)*(.7+.9*n3(p*30.)),ms*.85); m.ro=mix(.75,.95,ms);
    if(SCN==0){ float wet=1-smoothstep(-2.2,-1.5,p.y); m.a*=1-.45*wet; m.ro=mix(m.ro,.3,wet); }
    if(SCN==1){ float wet=1-smoothstep(.1,.55,p.y); m.a*=1-.6*wet; m.ro=mix(m.ro,.25,wet); }
    n=normalize(n+.22*(float3(n3(p*24.),n3(p*24.+7.),n3(p*24.+13.))-.5)); }
  else if(id<2.5){ float f=fbm2(p.xz*1.3),g=n2(p.xz*float2(38,38)); m.a=mix(float3(.11,.19,.045),float3(.28,.31,.08),f); m.a=mix(m.a,float3(.33,.26,.15),smoothstep(.55,.75,fbm2(p.xz*.8+9.))*.6); m.a*=mix(.6+.75*g,.95,smoothstep(4.,16.,length(p-CAM))); m.sss=.25; m.ro=.95; float fl=n2(p.xz*9.); if(h21(floor(p.xz*9.))>.93&&length(fract(p.xz*9.)-.5)<.24) { m.a=h21(floor(p.xz*9.)+3.)>.5?float3(.95,.85,.5):float3(.9,.88,.92); } if(n.y<.6) m.a=mix(float3(.34,.28,.22),float3(.5,.42,.33),fl);
    n=normalize(n+.5*(float3(n2(p.xz*30.),.5,n2(p.xz*30.+9.))-.5)); }
  else if(id<3.5){ float3 q=(p-FROG); q.xz=rot(q.xz,FROGA); q/=FSC; float sp=smoothstep(.56,.68,n3(q*17.+3.)); m.a=mix(float3(.20,.46,.07),float3(.07,.24,.04),sp*smoothstep(-.1,.5,n.y+.3)); float be=smoothstep(.05,-.45,n.y)+smoothstep(.255,.2,q.y)*smoothstep(.12,.2,q.z); m.a=mix(m.a,float3(.78,.76,.42),clamp(be,0.,1.)*.85); m.ro=.34; m.sss=.5; m.sp=.5; }
  else if(id<4.2){ m.a=float3(.02); m.ro=.06; m.sp=1.; }
  else if(id<4.8){ m.a=float3(.02,.015,.012); m.ro=.1; m.sp=1.; }
  else if(id<5.5){ float3 q=p-TURT; q.xz=rot(q.xz,TURTA); float2 hx=q.xz*float2(3.1,2.7)+float2(.5*fmod(floor(q.z*2.7+50.),2.),0); float2 c=abs(fract(hx)-.5); float ed=.5-max(c.x,c.y); m.a=mix(float3(.10,.065,.03),mix(float3(.36,.22,.07),float3(.62,.42,.14),n3(q*9.)*.8*smoothstep(.1,.4,ed)),smoothstep(.0,.09,ed)); m.ro=.32; m.sp=.6; }
  else if(id<6.5){ float f=n3(p*22.); m.a=mix(float3(.25,.30,.14),float3(.46,.47,.24),f); m.ro=.55; m.sss=.3; }
  else if(id<8.5){ m.a=float3(.62,.20,.12)*(.9+.2*n3(p*70.)); m.ro=.95; m.sss=.3; m.sp=.1; }
  else if(id<9.5){ m.a=float3(.66,.40,.26); m.ro=.5; m.sss=.7; }
  else if(id<10.5){ m.a=float3(.035,.024,.02); m.ro=.4; m.sp=.5; }
  else if(id<11.5){ m.a=float3(.03); m.ro=.2; }
  else if(id<12.5){ m.a=0; m.e=float3(.55,.8,1.25)*3.2*PHONE; }
  else if(id<13.5){ m.a=float3(.85,.06,.08); m.e=float3(1.1,.09,.10)*.75; m.ro=.25; m.sss=.5; }
  else if(id<14.5){ m.a=float3(.20,.035,.04); m.ro=.5; }
  else if(id<15.5){ m.a=float3(.10,.13,.20)*(.85+.3*n3(p*80.)); m.ro=.95; m.sp=.1; }
  else if(id>20.5){ float y=clamp((p.y-gH(p.xz,u))/.17,0.,1.); m.a=mix(float3(.05,.10,.02),mix(float3(.24,.40,.07),float3(.46,.47,.14),n2(p.xz*1.1+4.)),y); m.sss=.9; m.ro=.8; m.sp=.15; n=normalize(mix(n,float3(0,1,0),.55)); }
  else if(id<18.5){ m.a=float3(.8,.78,.74); m.ro=.7; }
  return m; }
static float3 lit(float3 p,float3 d,float t,float id,UP u,bool cheap){
  float3 n=nrm(p,max(.0012,.0009*t),u); float3 n0=n; Mat m=mat(id,p,n,u); float3 s=sunDir(u); float3 sc=sunCol(u); float a=cheap?.8:ao(p,n0,u); bool iw=SCN==0&&length(p.xz)<1.05&&p.y<.5;
  float nl=dot(n,s); float sh=0; if(nl>-.3) { if(iw){ float3 q=p+s*((.6-p.y)/max(s.y,.05)); if(length(q.xz)<.98) sh=shadow(p+n0*.012,s,3.,12.,u); } else sh=shadow(p+n0*.012,s,cheap?4.:14.,11.,u); }
  if(SCN==2) sh=1;
  float wrap=max((nl+m.sss*.5)/(1+m.sss*.5),0.); float3 c=m.a*sc*wrap*sh*1.25; c+=m.a*m.sss*sc*float3(1.,.55,.3)*.5*sh*pow(max(dot(d,s),0.),2.)*(1-abs(nl));
  float3 amb=mix(sky(float3(0,1,0),u,false),sky(normalize(float3(n.x,.25,n.z)),u,false),.5)*(.5+.5*n.y)+float3(.16,.13,.08)*(.5-.5*n.y)*(DUSK*.6+.6);
  if(iw){ float o=smoothstep(-3.4,.5,p.y); amb*=mix(.10,.75,o*o); amb+=float3(.02,.05,.055)*(1-o); amb+=float3(.55,.5,.36)*SHAFT*.12*(1-smoothstep(0.,1.6,abs(p.y+2.2)))*(.6+.4*sin(p.x*19.+TIME*2.+3.*n2(p.xz*6.+TIME*.7))); }
  c+=m.a*amb*a*.95;
  float3 h=normalize(s-d); float g=mix(900.,6.,sqrt(m.ro)); c+=sc*sh*m.sp*pow(max(dot(n,h),0.),g)*(g+8.)/60.*max(nl,0.); float fr=pow(1-max(dot(n,-d),0.),5.); float3 rr=reflect(d,n); float3 env=sky(normalize(float3(rr.x,abs(rr.y)+.02,rr.z)),u,m.ro<.12); if(iw) env*=.35*smoothstep(-.1,.8,rr.y); c+=env*(.04+.7*fr*(1-m.ro))*m.sp*a*(m.ro<.12?2.2:1.);
  if(id>3.8&&id<4.2){ // big glossy eyes with a gold ring
    float3 base=FROG; float an=FROGA; bool fg=length(p-FROG-float3(0,.25*FSC,0))<.45*FSC; float3 q; float3 ce; if(fg){ q=p-base; q.xz=rot(q.xz,an); q/=FSC; q.yz=rot(q.yz,-FTILT); ce=float3(.103*sign(q.x),.36,.17); q=(q-ce)/.05; } else { q=p-TURT; q.xz=rot(q.xz,TURTA); q.xy=rot(q.xy,TROLL); q-=float3(0,.86+TNOD,1.42); ce=float3(.13*sign(q.x),.082,.1); q=(q-ce)/.044; }
    float3 ax=normalize(float3(sign(q.x)*(fg?.42:.75),.05,.85)); float k=dot(normalize(q),ax); float pu=fg?mix(.90,.945,FGAPE):.86; float3 ir=fg?float3(.95,.62,.10):float3(.55,.33,.10); float3 ec=mix(ir*(.5+.7*smoothstep(pu,.55,k)),float3(.008),smoothstep(pu-.03,pu+.02,k)); ec=mix(ec*.35,ec,smoothstep(.1,.5,k)); float l=.35+.9*sh*max(nl,0.)+.6*a*length(amb); c+=ec*l; }
  if(PHONE>.01&&ONP>.5){ float3 lp=phonePos(u)+float3(sin(PERSA),.3,-cos(PERSA)*1.)*float3(-.12,1,.12)*.4; float3 v=lp-p; float r2=dot(v,v); v/=sqrt(r2); float w=max(dot(n,v)*.8+.2,0.); c+=m.a*float3(.5,.78,1.25)*PHONE*.13*w/(.24+r2)*a; }
  return c+m.e; }

static float2 trace(float3 o,float3 d,float mx,int st,UP u){ float t=.02; for(int i=0;i<st;i++){ float2 h=map(o+d*t,u); if(h.x<.0006*t+.0004) return float2(t,h.y); t+=h.x; if(t>mx) return float2(-1,0); } return t<mx*.98?float2(t,map(o+d*t,u).y):float2(-1,0); }
static float3 fog(float3 c,float3 d,float t,UP u){ float k=1-exp(-t*mix(.006,.05,STORM*.6)); float3 f=sky(normalize(float3(d.x,.03,d.z)),u,false); return mix(c,f,k*(SCN==1?.75:.9)); }

static float3 under(float3 o,float3 d,UP u,float jit){   // underwater: light from above, dark below
  float2 h=trace(o,d,14.,110,u); float t=h.x>0?h.x:14.; float up=d.y*.5+.5; float dp=DEPTH; float3 top=mix(float3(.10,.62,.70),float3(.0,.05,.10),dp),bot=mix(float3(.005,.09,.16),float3(0,.002,.008),dp); float3 w=mix(bot,top,pow(up,2.2)); w+=(1-dp)*float3(.35,.75,.7)*pow(max(dot(d,normalize(float3(.15,1,.2))),0.),14.)*1.1;
  float3 c=w; if(h.x>0){ float3 p=o+d*t; float3 n=nrm(p,.002,u); Mat m=mat(h.y,p,n,u); float ca=pow(.5+.5*sin(p.x*5.+3.*n2(p.xz*3.+TIME)+TIME)*sin(p.z*5.+3.*n2(p.zx*3.-TIME)),3.); float3 L=float3(.66,1.,.93)*(1-dp*.93); c=m.a*L*(max(n.y*.8+.2,0.)*(1.5+2.2*ca*max(n.y,0.))+.22)*1.3; c+=m.a*w*.9; c+=.35*L*pow(1-max(dot(n,-d),0.),3.); c=mix(c,w,1-exp(-t*.13)); }
  float ry=0; for(int i=0;i<9;i++){ float3 p=o+d*((i+jit)*.8); if((i+jit)*.8>t) break; float2 q=(p.xz-p.y*float2(.15,.2))*1.1; ry+=pow(n2(q*1.6+TIME*.22)*n2(q*2.9-TIME*.17)*2.,3.); } c+=ry*.10*float3(.45,.95,.9)*(1-dp)*(.3+.7*up);
  for(int l=1;l<4;l++){ float z=1.1*l+.4; if(z>t) break; float3 p=o+d*z; float2 q=float2(dot(p,normalize(cross(d,float3(0,1,0)))),p.y+TIME*.05)*5.; float2 i=floor(q); float r=h21(i+l*17.); c+=.35*step(.8,r)*smoothstep(.09,.0,length(fract(q)-.5-.3*(float2(h21(i+3.),h21(i+5.))-.5)))*(1-.6*dp)*float3(.6,.9,.9); }
  return c; }

static float3 shade(float3 o,float3 d,UP u,float jit){
  if(SCN==2) return under(o,d,u,jit);
  float2 h=trace(o,d,SCN==1?60.:70.,150,u); float t=h.x>0?h.x:1e5; float3 c; float ts=seaHit(o,d,t,u);
  float tw=-1; if(SCN==0&&d.y<0){ tw=(-2.2-o.y)/d.y; float3 p=o+d*tw; if(tw<0||tw>t||length(p.xz)>1.06) tw=-1; }
  if(tw>0){ float3 p=o+d*tw; float2 x=p.xz; float sp=length(x-float2(.25,.15)); float rp=.012*sin(sp*34.-TIME*9.)*exp(-sp*1.2)*SPLASH; float2 g=float2(n2(x*7.+TIME*.6)-.5,n2(x*7.-TIME*.6+5.)-.5)*.07+float2(rp*8.)*normalize(x-float2(.25,.15)+1e-3); float3 n=normalize(float3(g.x,1,g.y)); float3 r=reflect(d,n); float fr=.03+.97*pow(1-max(dot(n,-d),0.),4.); float2 rh=trace(p+n*.01,r,8.,60,u); float3 rc=rh.x>0?lit(p+r*rh.x,r,rh.x,rh.y,u,true):sky(r,u,true); float3 rf=refract(d,n,.75); float2 bh=trace(p-n*.01,rf,2.5,36,u); float3 bc=float3(.01,.05,.045); if(bh.x>0){ bc=mix(lit(p+rf*bh.x,rf,bh.x,bh.y,u,true)*float3(.5,.8,.7),bc,1-exp(-bh.x*1.6)); } c=mix(bc,rc,clamp(fr+.12,0.,1.)); t=tw; }
  else if(ts>0){ t=ts; float3 p=o+d*t; c=seaShade(p,d,t,u); c=fog(c,d,t*.55,u); }
  else if(h.x>0){ c=lit(o+d*t,d,t,h.y,u,false); c=fog(c,d,t,u); }
  else c=sky(d,u,true);
  if(SCN==0&&SHAFT>.01){ // light falling into the well: analytic, lit where the sun reaches through the opening
    float3 s=sunDir(u); float acc=0,mt=min(t,7.); for(int i=0;i<18;i++){ float k=(i+jit)/18.*mt; float3 p=o+d*k; if(length(p.xz)>1.02||p.y>.6||p.y<-2.2) continue; float3 q=p+s*((.6-p.y)/s.y); if(length(q.xz)<.97) acc+=.55+.9*n3(p*3.+float3(0,-TIME*.12,TIME*.08)); } c+=acc*mt/18.*SHAFT*.16*sunCol(u)*float3(1,.95,.8); }
  if(STORM>.3){ for(int l=0;l<4;l++){ float z=2.+l*2.4; if(z>t) break; float2 q=float2(atan2(d.x,d.z)*z*5.5+d.y*1.2,d.y*z*.55+TIME*(5.2+l)); float2 i=floor(q); float r=h21(i+l*31.); float ln=smoothstep(.09,.0,abs(fract(q.x)-.2-.6*h21(i+9.)))*step(.45,r)*smoothstep(0.,.3,fract(q.y))*smoothstep(1.,.5,fract(q.y)); c+=ln*.13*STORM; } }
  if(ONP>.5&&PHONE>.01&&HEART>=0.){ float3 v=phonePos(u)-o; float k=dot(v,d); if(k>0&&k<t+.3){ float q=length(v-d*k); c+=float3(.35,.6,1.)*PHONE*.0042/(.018+q*q); } }
  return c; }

kernel void trace(constant float* u [[buffer(0)]], device float4* acc [[buffer(1)]], constant uint4& A [[buffer(3)]], uint2 id [[thread_position_in_grid]]){
  uint2 px=uint2(id.x,id.y+A.z); float2 R=float2(A.xy); float s=float(A.w); float r1=h31(float3(px.x,px.y,s*7.+1.)),r2=h31(float3(px.y,px.x,s*13.+5.)),r3=fract(h31(float3(px.x,px.y,3.))+s*.618034+TIME*7.77);
  float2 j=fract(float2(.5+s*.7548777,.5+s*.5698403)); float2 q=(2*(float2(px)+j)-R)/R.y; q.y=-q.y; q=rot(q,ROLL);
  float3 o=CAM,f=normalize(TGT-CAM),rt=normalize(cross(f,float3(0,1,0))); float3 up=cross(rt,f); float3 d=normalize(f*FOV+rt*q.x+up*q.y);
  if(APR>0){ float3 fp=o+d*(FOC/dot(d,f)); float a=6.2831*fract(r1+s*.618034),r=sqrt(fract(r2+s*.7548777))*APR; o+=rt*cos(a)*r+up*sin(a)*r; d=normalize(fp-o); }
  float3 c=shade(o,d,u,r3); if(any(isnan(c))) c=0; acc[px.y*A.x+px.x]+=float4(min(c,12.),1); }

static float3 aces(float3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
kernel void resolve(constant float* u [[buffer(0)]], device float4* acc [[buffer(1)]], device uchar4* out [[buffer(2)]], constant uint4& A [[buffer(3)]], uint2 px [[thread_position_in_grid]]){
  int W=A.x,H=A.y; float3 c=acc[px.y*W+px.x].rgb/float(A.w); float3 b=0; float w=0; float sc=W/1080.; float ja=6.28*h21(float2(px)); 
  for(int i=0;i<40;i++){ float r=pow((i+.5)/40.,1.6)*150.*sc,a=i*2.39996+ja*.15; int2 q=int2(px)+int2(r*cos(a),r*sin(a)); if(q.x<0||q.y<0||q.x>=W||q.y>=H) continue; float3 v=acc[q.y*W+q.x].rgb/float(A.w); float g=1./(1+r*.05/sc); b+=max(v-1.05,0.)*g; w+=g; } c+=min(b/max(w,1e-3),3.)*.55;
  float2 v=(float2(px)/float2(W,H)-.5)*float2(1.,1.1); c*=1-.75*dot(v,v); c=aces(c*EXPO); c=pow(c,1/2.2); c=mix(float3(dot(c,float3(.3,.59,.11))),c,1.10); c+=(h31(float3(float2(px),fract(TIME)*91.))-.5)*.022; out[px.y*W+px.x]=uchar4(uchar3(clamp(c,0.,1.)*255.+.5),255); }
