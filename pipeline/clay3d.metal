#include <metal_stdlib>
using namespace metal;
// Clay puppet theatre: stop-motion style characters on small sets. Uniform order = KEYS + PUP in films/clay.py
#define TIME u[0]
#define SCN  int(u[1])            // 0 temple, 1 living room, 2 phone close-up, 3 hut at night, 4 moonlit hill, 5 street at night, 6 cliff by day, 7 office, 8 village by day (four puppets), 9 street by day (6 and 7 use the slot of puppet b for props: see XTRA in films/puppets.py)
#define CAM  float3(u[2],u[3],u[4])
#define TGT  float3(u[5],u[6],u[7])
#define FOV  u[8]
#define FOC  u[9]
#define APR  u[10]
#define ROLL u[11]
#define HELL u[12]
#define HEAV u[13]
#define EXPO u[14]
#define SEED u[15]
#define SWON u[16]                // 0 sword in its sheath, 1 in the hands
#define SWP  float3(u[17],u[18],u[19])
#define SWD  float3(u[20],u[21],u[22])
#define STEAM u[23]
#define THUMB u[24]               // macro: height of the thumb over the button
#define PFIRE u[25]
#define PBLOOM u[26]
#define PHONE u[27]               // phone in the person's hand: 1 hand, 2 on the sofa face down
#define FLCX u[28]
#define FLCZ u[29]
#define GLOW u[30]
#define BUB  u[31]
#define NIGHT u[32]
#define MOONR u[33]               // moon radius, 0 hides it
#define LAMP u[34]
#define LAMPP float3(u[35],u[36],u[37])
#define AUX  u[38]                // hut: door and chest open 0..1 / street: cloud slides away
#define FOUR u[201]               // hut: four puppets and a low step for the back row (2: only the lamp's paper dims with LAMP)
#define PIPE u[202]               // bamboo pipe in the right hand: 1 puppet a, 2 puppet b; PIPED = its direction in the upper body's frame
#define PIPED float3(u[203],u[204],u[205])
#define BUMP u[206]               // a bump on the head of puppet a, 0..1
#define STARS u[207]              // little stars circling over puppet a's head, 0..1
#define STONE float3(u[208],u[209],u[210])   // a big stone: centre, radius, yaw
#define STONER u[211]
#define SIZE(i) (u[213+(i)]>.01?u[213+(i)]:1.)   // size of each puppet (children: about .72)
#define ZZZP float3(u[217],u[218],u[219])     // sleeping letters rise from here
#define ZZZ u[220]
#define PHONEB u[221]             // puppet b holds a phone too
#define HEART(i) (222+4*(i))        // five clay hearts: xyz, size
#define TMP(i) u[242+(i)]          // the little temper creature: feet xyz, size, yaw, gaze x, mood (1 furious, -1 meek), arms (0 down, 1 up)
#define PHOFF float3(u[250],u[251],u[252])   // moves the phone that lies on the sofa
#define DING u[253]               // that phone rings: lit screen and small yellow rays
#define GKEY(i) u[254+(i)]        // golden clay key: xyz, size
#define GCARD(i) u[258+(i)]       // calling card: xyz, size, fancy (0 plain, 1 flashy gold)
#define GCOIN(i) u[263+(i)]       // cluster of clay gold coins: xyz, size
#define GSACK(i) u[267+(i)]       // lumpy cloth sack: xyz, size
#define GHALO(i) (271+4*(i))        // three golden clay halos: xyz, size
#define GFC(i) u[283+(i)]         // two-headed gold coin: xyz, size, yaw
#define GGD(i) u[288+(i)]         // pumpkin (0) or walnut (1): xyz, size, mode
#define CLOTH u[39]               // folded robe: 1 in puppet a's hands, 2 in puppet b's; street: 3 = box on the lap
#define MOONC (SCN==4?float3(.55,3.55,-4.7):float3(.0,5.0,-4.7))
#define PU 40                     // puppets start here, 36 floats each
typedef constant float* UP;
static float h21(float2 p){ p=fract(p*float2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
static float h31(float3 p){ p=fract(p*float3(.1031,.1030,.0973)); p+=dot(p,p.yzx+33.33); return fract((p.x+p.y)*p.z); }
static float n2(float2 p){ float2 i=floor(p),f=fract(p); f=f*f*(3-2*f); return mix(mix(h21(i),h21(i+float2(1,0)),f.x),mix(h21(i+float2(0,1)),h21(i+float2(1,1)),f.x),f.y); }
static float n3(float3 p){ float3 i=floor(p),f=fract(p); f=f*f*(3-2*f);
  return mix(mix(mix(h31(i),h31(i+float3(1,0,0)),f.x),mix(h31(i+float3(0,1,0)),h31(i+float3(1,1,0)),f.x),f.y),
             mix(mix(h31(i+float3(0,0,1)),h31(i+float3(1,0,1)),f.x),mix(h31(i+float3(0,1,1)),h31(i+float3(1,1,1)),f.x),f.y),f.z); }
static float smin(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
static float smax(float a,float b,float k){ return -smin(-a,-b,k); }
static float el(float3 p,float3 r){ float k0=length(p/r),k1=length(p/(r*r)); return k0<1e-4?-min(r.x,min(r.y,r.z)):k0*(k0-1.)/k1; }
static float cap(float3 p,float3 a,float3 b,float ra,float rb){ float3 pa=p-a,ba=b-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.); return length(pa-ba*h)-mix(ra,rb,h); }
static float rbox(float3 p,float3 b,float r){ float3 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
static float cyl(float3 p,float r,float h,float k){ float2 d=float2(length(p.xz)-r,abs(p.y)-h)+k; return min(max(d.x,d.y),0.)+length(max(d,0.))-k; }
static float2 rot(float2 p,float a){ float c=cos(a),s=sin(a); return float2(c*p.x-s*p.y,s*p.x+c*p.y); }
struct H{ float d; float m; float3 q; };
static H mn(H a,H b){ if(a.d<b.d) return a; return b; }
static void add(thread H& h,float d,float m,float3 q){ if(d<h.d){ h.d=d; h.m=m; h.q=q; } }
#define F3(i) float3(c[i],c[i+1],c[i+2])

// ---- one hand: w = direction of the forearm; pose 0 open, 1 fist, 2 pointing ----
static float handSD(float3 p,float3 at,float3 w,float side,float pose){
  float3 q=p-at; if(length(q)>.45) return length(q)-.33; float3 uu=normalize(cross(abs(w.y)>.9?float3(0,0,1):float3(0,1,0),w)),v=cross(w,uu); q=float3(dot(q,uu)*side,dot(q,v),dot(q,w));
  float d; if(pose<.5){ d=el(q-float3(0,0,.03),float3(.095,.052,.10)); for(int i=0;i<4;i++){ float x=-.066+.044*i; d=smin(d,cap(q,float3(x,0,.09),float3(x*1.35,-.025,.225-.018*abs(i-1.4)),.030,.027),.016); } d=smin(d,cap(q,float3(-.06,0,.0),float3(-.155,-.02,.10),.036,.030),.03); }
  else { d=el(q-float3(0,0,.05),float3(.105,.088,.10)); for(int i=0;i<4;i++){ float x=-.072+.048*i; if(pose>1.5&&i==0) continue; d=smin(d,cap(q,float3(x,.045,.12),float3(x,-.05,.135),.034,.032),.014); }
    if(pose>1.5) d=smin(d,cap(q,float3(-.066,.03,.10),float3(-.066,.02,.33),.034,.030),.02); d=smin(d,cap(q,float3(-.10,-.03,.03),float3(-.02,-.085,.12),.036,.033),.018); }
  return d; }

// 1 skin 2 eye 3 hair 4 robe 5 collar 6 belt 7 lower 8 wings 9 mouth 10 teeth 11 shoe 12 cushion 13 gold 14 beard 15 sleeve lining 16 tongue
static H headSD(float3 q,int ty,UP c){   // q: head frame, face looks to +z
  H h; h.d=1e5; h.m=1; h.q=q; float3 a=float3(abs(q.x),q.y,q.z);
  float d; if(ty==0) d=smin(el(q-float3(0,.06,0),float3(.445,.60,.45)),el(q-float3(0,-.22,.03),float3(.43,.33,.41)),.2);
  else if(ty==1) d=smin(el(q-float3(0,.06,0),float3(.43,.50,.43)),rbox(q-float3(0,-.24,.03),float3(.36,.27,.34),.2),.2);
  else if((ty>3&&ty<7)||ty>11) d=smin(el(q-float3(0,.05,0),float3(.46,.53,.45)),el(q-float3(0,-.21,.04),float3(.44,.32,.41)),.2);
  else d=smin(el(q-float3(0,.08,0),float3(.47,.49,.45)),el(q-float3(0,-.20,.04),float3(.40,.33,.38)),.2);
  float ch=c[19]; d=smin(d,length(a-float3(.27,-.20,.27))-(.10+.10*ch),.12);
  float3 ec=float3(.187,.10,.385); float3 e=a-ec; float R=.182;                                    // eye sockets, lids, balls
  d=smin(d,length(e+float3(0,0,.05))-.182,.05);
  // nose
  if(ty==0) d=smin(d,smin(cap(q,float3(0,.05,.43),float3(0,-.09,.55),.055,.085),length(q-float3(0,-.105,.565))-.105,.05),.05);
  else if(ty==1) d=smin(d,cap(q,float3(0,.10,.42),float3(0,-.11,.62),.05,.088),.05);
  else if(ty==3) d=smin(d,smin(cap(q,float3(0,.06,.42),float3(0,-.09,.60),.05,.10),length(q-float3(0,-.10,.62))-.115,.05),.05);
  else if((ty>3&&ty<7)||ty>11) d=smin(d,length(q-float3(0,-.055,.50))-(ty==14?.135:.105),.06);
  else d=smin(d,cap(q,float3(0,.04,.42),float3(0,-.08,.55),.045,.078),.05);
  // ears
  bool le_=ty==0||(ty>3&&ty<7)||ty>11; float3 er=a-float3(.455,le_?-.02:.0,-.02); er.xz=rot(er.xz,.35); float eo=el(er,float3(.055,le_?.19:.135,.10)); eo=smax(eo,-el(er-float3(.045,.01,.02),float3(.035,ty==0?.11:.08,.055)),.03); d=smin(d,eo,.03);
  // mouth, cut into the face
  float w=c[17],op=c[16],cu=c[15]; float yc=-.315+(ty==1?-.02:0.); float x=q.x/w; float yy=q.y-yc-cu*.11*(x*x-.35); float th=.010+.115*op*sqrt(max(1-x*x,0.)); float mo=max(abs(yy+.35*th)-th,abs(q.x)-w); mo=max(mo,-(d+.055+.12*op)); if(q.z<0) mo=1.;
  float dk=smax(d,-mo,.012); add(h,dk,(mo<.004)?9:1,q);
  if(op>.25){ float3 tq=q-float3(0,yc+cu*.11*(x*x-.35)-.35*th+th*.78,.355); add(h,rbox(tq,float3(w*.74,.030+.012*op,.045),.018),10,q); add(h,el(q-float3(0,yc-.105*op,.30),float3(w*.62,.045,.11)),16,q); }
  // eyeball + lids
  add(h,length(e)-(R-.012),2,q);
  float br=c[13],ba=c[14],lid=c[11],low=c[12]; float tilt=-e.x*(ba*.75); float up=smax(length(e)-R-.020,-(e.y+tilt-mix(.185,-.13,lid)),.030); float lo=smax(length(e)-R-.014,e.y-mix(-.185,-.02,low),.028); add(h,min(up,lo),1,q+float3(0,.37,.11)*(up<lo?1.:2.));
  // brows
  float by=.335+.13*br; float3 b0=float3(.065,by-.095*ba,.455),b1=float3(.32,by+.075*ba-.01,.395); float bz=max(by-.335,0.)*1.25; b0.z-=bz*.75; b1.z-=bz*1.1; b1.x-=bz*.35; float bw=ty==1?.052:(ty==3?.046:(ty>3&&ty<7?.030:(ty==14?.060:.036)));
  if(ty==0){ float b=cap(a,b0,b1,.030,.042); b=smin(b,cap(a,b1,b1+float3(.09,-.17,-.02),.040,.012),.03); add(h,b,14,q); } else add(h,smin(cap(a,b0,(b0+b1)*.5+float3(0,.03,.02),bw,bw*1.1),cap(a,(b0+b1)*.5+float3(0,.03,.02),b1,bw*1.1,bw*.6),.03),3,q);
  if(ty==0){ // beard: a few long clay strands
    float b=1e5; for(int i=-2;i<=2;i++){ float f=i; float3 b0=float3(.075*f,-.455+.016*f*f,.33-.016*f*f),b1=float3(.062*f,-.68+.03*abs(f),.41-.012*abs(f)),b2=float3(.030*f+.045*sin(f*2.+.6),-.93+.07*abs(f),.37); b=smin(b,min(cap(q,b0,b1,.050,.046),cap(q,b1,b2,.046,.012)),.014); } add(h,b,14,q);
    float ms=cap(a,float3(.03,-.225,.475),float3(.20,-.33,.40),.034,.014); add(h,ms,14,q); }
  if(ty==1){ // topknot, side hair, moustache
    float hr=el(q-float3(0,.09,-.035),float3(.458,.515,.452)); float cutp=max(q.z-.12+.55*max(q.y-.25,0.),-(q.y-.02+.25*q.z)); hr=smax(hr,cutp,.03); float crown=el(q-float3(0,.09,0),float3(.36,.8,.40)); hr=smax(hr,-(max(crown,-(q.y-.33))),.03); add(h,hr,3,q);
    float tk=smin(cap(q,float3(0,.55,-.20),float3(0,.70,-.12),.065,.055),cap(q,float3(0,.70,-.12),float3(0,.66,.10),.075,.055),.03); add(h,tk,3,q); add(h,cyl((q-float3(0,.63,-.165)),.078,.022,.012),5,q);
    float tw=max(c[18],-1.); float ms=smin(cap(a,float3(.015,-.215,.50),float3(.15,-.235,.45),.036,.036),cap(a,float3(.15,-.235,.45),float3(.27,-.31+.17*tw,.37),.034,.010),.03); add(h,ms,3,q); add(h,cap(q,float3(0,-.50,.35),float3(0,-.60,.38),.05,.018),3,q); }
  if(ty==3){ // dotted scarf tied under the chin
    float cl=smin(el(q-float3(0,.09,-.02),float3(.515,.555,.50)),el(q-float3(0,-.22,.0),float3(.475,.37,.44)),.2); float op2=el(q-float3(0,-.03,.50),float3(.395,.475,.46)); cl=smax(cl,-op2,.05); cl=max(cl,-(d+.03)); add(h,cl,18,q); add(h,smin(length(q-float3(0,-.565,.30))-.062,smin(cap(q,float3(0,-.565,.31),float3(.17,-.66,.33),.035,.060),cap(q,float3(0,-.565,.31),float3(-.17,-.64,.33),.035,.060),.03),.03),18,q); }
  if(ty==8){ // straw hat on short hair
    float hr=el(q-float3(0,.12,-.05),float3(.49,.50,.47)); hr=smax(hr,-(q.y-.10-.9*max(q.z,0.)),.04); add(h,hr,3,q); float3 k=q-float3(0,.47,-.05); k.yz=rot(k.yz,.10); float R=length(k.xz); float o1=(k.y+.50*R-.37)*.894,i1=(k.y+.50*R-.30)*.894; float ht=smax(smax(o1,-i1,.02),R-.82,.03); add(h,ht*.9,18,k); add(h,cap(a,float3(.44,.18,.10),float3(.05,-.53,.30),.016,.016),6,q); add(h,cap(q,float3(.05,-.53,.30),float3(-.05,-.53,.30),.016,.016),6,q); }
  if(ty==9||ty==11){ // hair swept up into a bun
    float hr=el(q-float3(0,.12,-.05),float3(.505,.52,.49)); float op2=el(q-float3(0,-.13,.50),float3(.42,.47,.46)); hr=smax(hr,-op2,.05); hr=smax(hr,-(q.y+.30),.05); hr=max(hr,-(d+.03)); hr+=.008*cos(atan2(q.x,q.y+.2)*30.); add(h,hr,3,q); add(h,length(q-float3(0,.68,-.14))-(ty==9?.20:.17),3,q);
    if(ty==9){ for(int i=0;i<5;i++){ float an=i*1.2566; add(h,el(q-float3(.33+.075*cos(an),.50+.075*sin(an),.30),float3(.052,.052,.03)),12,q); } add(h,length(q-float3(.33,.50,.325))-.036,13,q); } else add(h,cap(q,float3(-.30,.66,-.10),float3(.30,.74,-.14),.020,.016),13,q); }
  if(ty==13) add(h,smin(cap(q,float3(0,-.48,.34),float3(0,-.70,.42),.055,.016),cap(a,float3(.02,-.215,.49),float3(.20,-.27,.41),.028,.010),.02),3,q);   // thin monk: goatee, thin moustache
  if(ty==10){ // bald on top, grey sides, big moustache
    float hr=el(q-float3(0,.02,-.06),float3(.515,.42,.47)); hr=smax(hr,max(q.z-.10,q.y-.24),.04); hr=smax(hr,-(q.y+.26),.04); add(h,hr,3,q); add(h,smin(cap(a,float3(.02,-.20,.50),float3(.15,-.225,.45),.052,.050),cap(a,float3(.15,-.225,.45),float3(.29,-.30,.35),.050,.014),.03),3,q); }
  if(ty==7){ // smooth bob, round glasses
    float hr=smin(el(q-float3(0,.12,-.05),float3(.545,.545,.51)),rbox(q-float3(0,-.18,-.10),float3(.50,.30,.36),.2),.12); float op2=el(q-float3(0,-.10,.55),float3(.375,.47,.50)); hr=smax(hr,-op2,.05); hr=max(hr,-(d+.03)); hr+=.010*cos(atan2(q.x,q.z)*26.); add(h,hr,3,q);
    float gl=length(float2(length(e.xy)-.196,e.z-.115+.25*abs(e.x)*e.x))-.015; gl=min(gl,cap(a,float3(0,.12,.545),float3(.03,.115,.53),.014,.014)); add(h,gl,13,q); }
  if(ty==2){ // a mop of rolled curls
    float hr=1e5; for(int i=0;i<13;i++){ float an=i*2.39996,y=1-i*.085; float r=sqrt(max(1-y*y,0.)); float3 cp=float3(cos(an)*r*.43,.16+y*.40,sin(an)*r*.40-.06); if(cp.z>.22&&cp.y<.42) cp.y=.44; float3 k=q-cp; float dd=length(k)-.165; hr=smin(hr,dd,.045); } add(h,hr,3,q); }
  return h; }

#define B(i) u[184+(i)]           // 0 baby xyz, 3 size, 4 yaw, 5 roll, 6 mouth, 7 lid, 8 bowl xyz s, 12 five speech bubbles
static H puppet(float3 p,int i,UP u){
  UP c=u+PU+36*i; H h; h.d=1e5; h.m=1; h.q=p; int ty=int(c[35]); if(ty<0) return h; float ID=i<2?40*i:160+40*i;
  float3 q=p-F3(0); q.xz=rot(q.xz,c[3]); float bs=length(q-float3(0,.45,.15))-1.75; if(bs>.4){ h.d=bs; return h; }
  float3 l=q; // legs stay, the upper body leans
  float3 t=q; t.yz=rot(t.yz,-c[4]); t.xy=rot(t.xy,c[5]);
  // upper body
  float bb=length(t-float3(0,.28,0))-.66; if(bb<.12){
    float3 s=t*float3(1,1,1.12); bool und=ty==5||ty==6; float to=cap(s,float3(0,.03,0),float3(0,.44,0),ty==0?.40:(ty==7?.42:.36),ty==7?.31:.26)*.9; if(und||ty==4||ty==10||ty==12||ty==14) to=smin(to,el(t-float3(0,.10,.13),float3(.33,.27,.31)),.1); if(ty==7) to+=.016*cos(t.y*42.); add(h,to,4,t);
    add(h,cap(t,float3(0,.5,0),float3(0,.80,.03),.125,.13),1,t);
    if(und){ float ho=max(abs(length(t.xz*float2(1.,1.15))-.20)-.025,abs(t.y-.56)-.03)-.012; add(h,ho*.8,5,t); for(int i=0;i<3;i++) add(h,length(t-float3(0,.44-.145*i,.285+.10*i-.018*i*i))-.026,13,t); }
    else if(ty==7){ float3 k=t-float3(0,.60,.03); add(h,(length(float2(length(k.xz*float2(1.,1.1))-.225,k.y))-.092)*.9,5,t); add(h,rbox(t-float3(.13,.36,.36),float3(.075,.20,.045),.035),5,t); }
    else if(ty<2||ty==3||ty==4||ty>7){ float cl=cap(t,float3(.19,.60,.04),float3(-.10,.16,.355),.052,.048); float cr=cap(t,float3(-.19,.60,.04),float3(.10,.16,.345),.052,.048); add(h,min(cl,cr),5,t); add(h,smax(to-.035,abs(t.y-.09)-.062,.03),6,t); }
    else { add(h,smax(cap(s,float3(0,.52,.0),float3(0,.60,.01),.20,.185)*.9,-1.,.01),5,t); }
    if(ty==1){ float3 w=t-float3(0,.60,-.03); w.y-=.20*w.x*w.x*2.; add(h,rbox(w,float3(.60,.050,.17),.045),8,t); add(h,min(cap(float3(abs(t.x),t.yz),float3(.20,.62,.13),float3(.12,.10,.345),.075,.055),1e4),8,t); add(h,length((float3(abs(t.x),t.yz)-float3(.20,.42,.315))/float3(1,1,.6))-.045,13,t); }
    if(ty==0){ add(h,rbox(t-float3(0,.20,.385),float3(.115,.105,.03),.022),13,t); } }
  // arms
  for(int k=0;k<2;k++){ float sd=k==0?1.:-1.; float3 S=float3(.31*sd,.50,.0),E=F3(20+6*k),Hh=F3(23+6*k); float3 w=normalize(Hh-E); float bd=cap(t,E,Hh,.4,.4); float b2=cap(t,S,E,.3,.3); if(min(bd,b2)>.15){ h.d=min(h.d,max(min(bd,b2),.12)); continue; }
    float r=ty==2?.115:(ty==7?.15:.125); if(ty==5||ty==6){ float sk=smin(cap(t,S,E,.085,.070),cap(t,E,Hh,.070,.052),.05); add(h,sk,1,t+float3(3*sd,0,0)); add(h,cap(t,S,mix(S,E,.42),.135,.125),4,t); add(h,smin(cap(t,mix(E,Hh,.7),Hh,.056,.052),handSD(t,Hh,w,-sd,c[32+k]),.03),1,(t-Hh)+float3(3*sd,1,0)); continue; } float3 cu=mix(E,Hh,.70); float a=smin(cap(t,S,E,r+.02,r),cap(t,E,cu,r,ty==2?.105:.165),.06); if(ty<2||ty>11) a=smax(a,-cap(t,cu,Hh+w*.4,.125,.2),.02); add(h,a,4,t); if(ty==2) add(h,smax(cap(t,E,Hh,.125,.125),abs(dot(t-cu,w))-.045,.02),5,t);
    add(h,smin(cap(t,cu,Hh,.062,.055),handSD(t,Hh,w,-sd,c[32+k]),.03),1,(t-Hh)+float3(3*sd,1,0)); }
  // head
  float3 hp=t-float3(0,.72,.02); hp.xz=rot(hp.xz,c[6]); hp.yz=rot(hp.yz,-c[7]); hp.xy=rot(hp.xy,c[8]); hp-=float3(0,.44,.03); float hb=length(hp-float3(0,-.05,0))-.95; if(hb<.1){ float3 hs=ty==13?float3(.88,1.13,.96):(ty==14?float3(1.12,.94,1.03):(ty==15?float3(.93,.91,.93):float3(1.))); H g=headSD(hp/hs,ty,c); if(i==0&&BUMP>.01){ float3 k=hp/hs-float3(-.20,.455,.10); k.xy=rot(k.xy,-.42); add(g,smin(length(k-float3(0,.045*BUMP,0))-.135*BUMP,g.d+.012,.09),16,hp); } g.d*=min(hs.x,min(hs.y,hs.z)); h=mn(h,g); } else h.d=min(h.d,hb);
  // lower body
  if(ty==0||ty>11||((ty==10||ty==1)&&c[18]<-5.)){ float lp=smin(el(l-float3(0,.0,.10),float3(.66,.22,.50)),smin(el(l-float3(.40,-.03,.22),float3(.30,.17,.24)),el(l-float3(-.40,-.03,.22),float3(.30,.17,.24)),.08),.10); add(h,lp,7,l); add(h,cyl(l-float3(0,-.20,.06),ty>11?.70:.80,.10,.09),12,l); }
  else if(ty==1){ float3 a=float3(abs(l.x),l.yz); float hk=smin(cap(a,float3(.10,-.02,0),float3(.25,-.44,.01),.26,.285),1e4,.01); hk=smax(hk,-(l.y+.54),.03); hk+=.012*cos(atan2(a.x-.2,l.z)*11.); add(h,hk*.9,7,l); add(h,el(a-float3(.24,-.575,.13),float3(.12,.055,.21)),1,l+float3(6,0,0)); add(h,rbox(a-float3(.24,-.625,.12),float3(.135,.028,.24),.025),11,l); add(h,cap(a,float3(.24,-.52,.22),float3(.14,-.58,.10),.022,.022),11,l);
    float3 g=l-float3(.36,.06,.12); float sh=cap(g,float3(0,.02,.12),float3(.10,-.30,-.95),.052,.040); add(h,sh,11,l); }
  else if(ty==3||ty==8){ for(int k=0;k<2;k++){ float sd=k==0?1.:-1.; float am=min(abs(c[18]),1.),ph=c[18]+(k==0?0.:3.14159); float sw=sin(ph)*am,up=max(cos(ph),0.)*am; float3 ft=float3(.17*sd,-.55+.24*up,.52*sw),kn=float3(.19*sd,-.24+.12*up,.24*sw+.13*am+.03); float3 hp0=float3(.15*sd,-.02,0); add(h,smin(cap(l,hp0,kn,.185,.135),cap(l,kn,ft,.135,.095),.05),7,l); float3 fo=l-ft-float3(0,-.045,.07); fo.yz=rot(fo.yz,-.7*sw); add(h,el(fo,float3(.095,.062,.18)),11,l); } }
  else if(ty==4||ty>8){ float sk=cap(l*float3(1,1,1.08),float3(0,.0,0),float3(0,-.46,0),.36,.43)*.92; sk=smax(sk,-(l.y+.50),.03); sk+=.012*cos(atan2(l.x,l.z)*13.)*smoothstep(0.,-.4,l.y); add(h,sk,7,l); float3 a=float3(abs(l.x),l.yz); add(h,el(a-float3(.17,-.575,.24),float3(.10,.05,.17)),1,l+float3(6,0,0)); add(h,rbox(a-float3(.17,-.625,.22),float3(.115,.024,.21),.02),11,l); }
  else if(ty==5){ float3 a=float3(abs(l.x),l.yz); add(h,smin(el(l-float3(0,.0,.05),float3(.36,.20,.31)),cap(a,float3(.15,-.04,0),float3(.18,-.24,.0),.19,.175),.06),4,l); add(h,smin(cap(a,float3(.18,-.24,0),float3(.18,-.55,0),.075,.062),el(a-float3(.18,-.59,.09),float3(.095,.055,.17)),.05),1,l+float3(6,0,0)); }
  else if(ty==6){ float3 a=float3(abs(l.x),l.yz); add(h,smin(el(l-float3(0,-.02,.05),float3(.42,.20,.33)),cap(a,float3(.16,-.04,.08),float3(.40,-.06,.26),.18,.15),.06),4,l); float s1=cap(l,float3(.50,-.09,.32),float3(-.10,-.13,.50),.085,.066),s2=cap(l,float3(-.50,-.08,.30),float3(.10,-.11,.40),.085,.066); add(h,smin(min(s1,s2),min(el(l-float3(-.20,-.13,.53),float3(.15,.06,.085)),el(l-float3(.20,-.11,.43),float3(.15,.06,.085))),.03),1,l+float3(6,0,0)); }
  else { float3 a=float3(abs(l.x),l.yz); float lg=smin(cap(a,float3(.16,-.02,.05),float3(.22,.0,.60),.18,.15),cap(a,float3(.22,.0,.60),float3(.22,-.45,.66),.145,.12),.05); add(h,lg,7,l); add(h,el(a-float3(.22,-.52,.76),float3(.12,.09,.22)),11,l); if(ty==7) add(h,smin(el(l-float3(0,.04,.14),float3(.46,.19,.40)),cap(a,float3(.17,.02,.1),float3(.23,.03,.50),.20,.185),.08)+.0*l.x,4,l); }
  // sword (belongs to the samurai's upper body)
  if(ty==1){ float3 o=SWP,w=SWD; float3 g=t-o; float z=dot(g,w); float3 s=normalize(cross(w,float3(0,.05,1))),n=cross(s,w); float3 k=float3(dot(g,s),dot(g,n),z); add(h,cap(k,float3(0,0,-.17),float3(0,0,.17),.040,.038)+.004*cos(z*90.),11,k); add(h,cyl(k.xzy-float3(0,.19,0),.078,.016,.012),13,k);
    if(SWON>.5){ float zz=z-.19; float cv=.10*zz*zz; float3 b=float3(k.x-cv,k.y,zz-.62); float bl=rbox(b,float3(.044*(1-.25*smoothstep(.35,.62,b.z)),.016,.62),.012); bl=smax(bl,(b.z-.56)*.7+(b.x)*.7,.01); add(h,bl,17,k); } }
  h.m+=ID; return h; }

static float flame(float3 p,float hh,float s,UP u){ if(hh<.02) return length(p)+.2; float y=clamp(p.y/hh,0.,1.); float2 o=float2(sin(y*4.2+s*6.+TIME*7.),cos(y*3.1+s*9.+TIME*6.))*.085*y*hh; float r=hh*.23*pow(max(1-y,0.),.75)*(1.+.7*sin(min(y*3.4,3.14)))*.8+.006; float d=length(float3(p.x-o.x,max(p.y-hh,0.)+min(p.y,0.),p.z-o.y))-r; return d*.62; }
static float star(float3 q,float r,float hz){ float2 p=q.xy; const float2 k1=float2(.809017,-.587785),k2=float2(-k1.x,k1.y); p.x=abs(p.x); p-=2.*max(dot(k1,p),0.)*k1; p-=2.*max(dot(k2,p),0.)*k2; p.x=abs(p.x); p.y-=r; float2 ba=.5*float2(-k1.y,k1.x)-float2(0,1); float h=clamp(dot(p,ba)/dot(ba,ba),0.,r); float d=length(p-ba*h)*sign(p.y*ba.x-p.x*ba.y); float2 w=float2(d,abs(q.z)-hz); return min(max(w.x,w.y),0.)+length(max(w,0.))-.022; }   // rounded clay star
static void zzz(float3 p,thread H& h,UP u){ if(ZZZ<.01) return; float3 o=p-ZZZP; float b=length(o-float3(.32,.50,0))-1.0; if(b>.15){ h.d=min(h.d,b); return; } for(int i=0;i<3;i++){ float f=fract(TIME*.36+i/3.); float s=(.10+.13*f)*smoothstep(0.,.15,f)*smoothstep(1.,.86,f)*ZZZ; if(s<.01) continue; float3 q=o-float3(.62*f+.07*sin(f*9.),1.05*f,.10*f); q.xy=rot(q.xy,.22*sin(f*8.+i)); float t=.26*s; float d=min(min(cap(q,float3(-s,s,0),float3(s,s,0),t,t),cap(q,float3(s,s,0),float3(-s,-s,0),t,t)),cap(q,float3(-s,-s,0),float3(s,-s,0),t,t)); add(h,d,115,q); } }
static void temper(float3 p,thread H& h,UP u){ float s=TMP(3); if(s<.01) return; float3 q=(p-float3(TMP(0),TMP(1),TMP(2)))/s; float b=length(q-float3(0,.6,0))-1.0; if(b>.15){ h.d=min(h.d,b*s); return; } q.xz=rot(q.xz,TMP(4)); float gz=TMP(5),mo=TMP(6),ar=TMP(7),tw=TIME*7.; float3 a=float3(abs(q.x),q.y,q.z); float side=q.x<0?-1.:1.;
  float bo=el(q-float3(0,.47,0),float3(.43,.44,.38)); float fl=.55+.45*clamp(mo,-.6,1.); bo=smin(bo,cap(q,float3(0,.80,0),float3(.10*sin(tw),.80+.62*fl,-.05),.20,.025),.12); bo=smin(bo,cap(a,float3(.20,.74,0),float3(.36+.05*sin(tw+side*1.5),.74+.40*fl,-.04),.14,.022),.10);
  float3 hd=float3(mix(.50,.62,ar),mix(.22,.80,ar)+.05*ar*sin(tw*1.4+side),.16); bo=smin(bo,smin(cap(a,float3(.36,.46,.05),hd,.065,.075),length(a-hd)-.105,.04),.05); bo=smin(bo,el(a-float3(.19,.05,.10),float3(.135,.075,.18)),.05); add(h,bo*.85*s,196,q);
  float3 ec=float3(.155,.60,.315); add(h,(length(a-ec)-.135)*s,197,q); float3 g=normalize(float3(gz*.8,-.10-.25*max(-mo,0.),1.)); add(h,(length(q-float3(ec.x*side,ec.y,ec.z)-g*.092)-.060)*s,198,q);
  add(h,cap(a,float3(.05,.735-.075*mo,.42),float3(.30,.735+.085*mo,.35),.040,.030)*s,198,q);
  float op=max(mo,0.); add(h,el(q-float3(0,.335,.345),float3(.10+.10*op,.022+.062*op,.055))*s*.8,198,q); if(op>.4) for(int i=-1;i<=1;i++) add(h,rbox(q-float3(.085*i,.372,.392),float3(.032,.026,.014),.012)*s,197,q); }
static void hearts(float3 p,thread H& h,UP u){ for(int i=0;i<5;i++){ float s=u[HEART(i)+3]; if(s<.01) continue; float3 q=(p-float3(u[HEART(i)],u[HEART(i)+1],u[HEART(i)+2]))/s; float b=length(q)-.85; if(b>.15){ h.d=min(h.d,b*s); continue; } q.xy=rot(q.xy,.12*sin(TIME*3.+i*2.1)); float2 k=float2(abs(q.x),q.y+.55); float d; if(k.y+k.x>1.){ d=length(k-float2(.25,.75))-.35355; } else { float2 k2=k-.5*max(k.x+k.y,0.); d=sqrt(min(dot(k-float2(0,1),k-float2(0,1)),dot(k2,k2)))*sign(k.x-k.y); } float puff=.17*sqrt(clamp(-d/.32,0.,1.)); float2 w=float2(d,abs(q.z)-.03-puff); float e=min(max(w.x,w.y),0.)+length(max(w,0.))-.045; add(h,e*.72*s,195,q); } }
static void goldkey(float3 p,thread H& h,UP u){ float s=GKEY(3); if(s<.01) return; float3 q=(p-float3(GKEY(0),GKEY(1),GKEY(2)))/s; float b=length(q)-.75; if(b>.15){ h.d=min(h.d,b*s); return; } q.xz=rot(q.xz,.25); float rg=length(float2(length(q.xy-float2(-.24,0.))-.13,q.z))-.048; float sh=cap(q,float3(-.11,0,0),float3(.34,0,0),.042,.038); float t1=rbox(q-float3(.21,-.075,0),float3(.032,.065,.028),.012); float t2=rbox(q-float3(.31,-.090,0),float3(.032,.080,.028),.012); float d=smin(smin(rg,sh,.025),smin(t1,t2,.02),.02); add(h,d*s,199,q); }
static void goldcard(float3 p,thread H& h,UP u){ float s=GCARD(3); if(s<.01) return; float f=GCARD(4); float3 q=(p-float3(GCARD(0),GCARD(1),GCARD(2)))/s; float b=length(q)-1.05; if(b>.15){ h.d=min(h.d,b*s); return; }
  if(f>.5){ float fr=smin(rbox(q,float3(.66,.27,.038),.025),el(q-float3(0,.28,0),float3(.24,.10,.042)),.04); add(h,fr*s,199,q); add(h,rbox(q-float3(0,0,.018),float3(.54,.17,.032),.015)*s,125,q); add(h,min(rbox(q-float3(0,.055,.046),float3(.38,.024,.014),.008),rbox(q-float3(0,-.055,.046),float3(.28,.022,.014),.008))*s,129,q); }
  else { add(h,rbox(q,float3(.36,.22,.032),.022)*s,125,q); add(h,rbox(q-float3(0,0,.030),float3(.20,.020,.012),.006)*s,129,q); } }
static void goldcoins(float3 p,thread H& h,UP u){ float s=GCOIN(3); if(s<.01) return; float3 q=(p-float3(GCOIN(0),GCOIN(1),GCOIN(2)))/s; float b=length(q)-.65; if(b>.15){ h.d=min(h.d,b*s); return; } float d=min(cyl(q-float3(-.08,.0,.0),.14,.032,.012),min(cyl(q-float3(.10,.06,.04),.14,.032,.012),cyl(q-float3(.01,.12,-.03),.14,.032,.012))); add(h,d*s,199,q); }
static void clothsack(float3 p,thread H& h,UP u){ float s=GSACK(3); if(s<.01) return; float3 q=(p-float3(GSACK(0),GSACK(1),GSACK(2)))/s; float b=length(q)-.95; if(b>.15){ h.d=min(h.d,b*s); return; } float bo=smin(el(q-float3(0,-.08,0),float3(.46,.42,.40)),el(q-float3(0,.34,0),float3(.16,.14,.15)),.06); float ti=cyl(q-float3(0,.22,0),.12,.035,.012); add(h,bo*s,149,q); add(h,ti*s,150,q); }
static void halos(float3 p,thread H& h,UP u){ for(int i=0;i<3;i++){ float s=u[GHALO(i)+3]; if(s<.01) continue; float3 q=(p-float3(u[GHALO(i)],u[GHALO(i)+1],u[GHALO(i)+2]))/s; float b=length(q)-.55; if(b>.15){ h.d=min(h.d,b*s); continue; } q.xy=rot(q.xy,.09*sin(TIME*3.5+i*2.1)); q.yz=rot(q.yz,-.36); float d=length(float2(length(q.xz)-.29,q.y))-.052; add(h,d*s,199,q); } }
static void goldfacecoin(float3 p,thread H& h,UP u){ float s=GFC(3); if(s<.01) return; float3 q=(p-float3(GFC(0),GFC(1),GFC(2)))/s; float b=length(q)-.68; if(b>.15){ h.d=min(h.d,b*s); return; } q.xz=rot(q.xz,GFC(4)); float disc=min(cyl(q.xzy,.45,.058,.015),length(float2(length(q.xy)-.42,abs(q.z)-.062))-.032); float3 fq=float3(q.x,q.y,abs(q.z)-.060); disc=smin(disc,length(fq-float3(0,-.01,.028))-.048,.018); add(h,disc*s,199,q); float eye=length(float3(abs(fq.x)-.13,fq.y-.09,fq.z-.024))-.044; float smile=smax(length(float2(length(fq.xy-float2(0,.04))-.17,fq.z-.022))-.025,fq.y+.02,.012); add(h,min(eye,smile)*s,198,q); }
static void gourd(float3 p,thread H& h,UP u){ float s=GGD(3); if(s<.01) return; float3 q=(p-float3(GGD(0),GGD(1),GGD(2)))/s; float b=length(q)-.65; if(b>.15){ h.d=min(h.d,b*s); return; } if(GGD(4)>.5){ float n=el(q,float3(.36,.42,.34))+.016*sin(q.x*18.)*cos(q.y*16.); add(h,n*.85*s,170,q); } else { float r=.038*cos(atan2(q.z,q.x)*8.); add(h,el(q,float3(.47+r,.36,.47+r))*.85*s,192,q); add(h,cap(q,float3(0,.30,0),float3(.07,.48,.03),.055,.034)*s,162,q); } }
static void stone(float3 p,thread H& h,UP u){ float R=STONER; if(R<.02) return; float3 q=(p-STONE)/R; float b=length(q)-1.12; if(b>.15){ h.d=min(h.d,b*R); return; } q.xz=rot(q.xz,u[212]); float d=el(q,float3(1.,.80,.92)); const float4 F[7]={float4(.80,.45,.40,.80),float4(-.70,.62,.35,.76),float4(.10,.30,.95,.80),float4(-.85,-.25,.46,.84),float4(.55,-.40,.73,.82),float4(.05,.98,.10,.70),float4(.30,.60,-.74,.80)}; for(int i=0;i<7;i++) d=smax(d,dot(q,normalize(F[i].xyz))-F[i].w,.10); d+=.05*(n3(q*2.3+3.)-.5)+.022*(n3(q*7.)-.5); add(h,d*.8*R,194,q); }
static float petals(float3 q,float s,float n){ float a=atan2(q.z,q.x),k=6.28318/n; a=fmod(a+20*k+k*.5,k)-k*.5; float r=length(q.xz); float3 e=float3(cos(a)*r-.105*s,q.y-.018*s-.45*(r*r)/max(s,.1),sin(a)*r); return el(e,float3(.085,.024,.052)*s); }

// 100 floor 101 wall 102 wood 103 lantern 104 flame 105 petal 106 stem 107 centre 108 cloud 110 steam 111 sofa 112 cushion 113 sky 114 leaf 115 pot 116 phone 117 screen 118 bubble 119 red bubble 120 send 121 arrow 122 nail 123 skin 124 rug 125 frame 126 sweater 127 blue petal
static void flowers(float3 p,thread H& h,UP u){ if(HEAV<.01) return; if(p.y>.62){ h.d=min(h.d,p.y-.50); return; } float cs=.46; for(int j=0;j<=1;j++) for(int i=0;i<=1;i++){ float2 g=floor(p.xz/cs-.5)+float2(i,j); float r1=h21(g+3.1),r2=h21(g+8.7),r3=h21(g+1.9); float2 ce=(g+.5+.42*(float2(r1,r2)-.5))*cs; if(ce.y>2.1||ce.y<-1.35) continue; if(length(ce-float2(-.92,.05))<.55||length(ce-float2(1.0,.1))<.92) continue; float dl=length(ce-float2(.1,.3)); float gr=clamp(HEAV*4.2-dl*1.05-r3*.5,0.,1.); if(gr<=0) continue; gr=gr*(1.+.35*sin(gr*3.14159)); float ht=(.16+.16*r3)*gr; float3 q=p-float3(ce.x,0,ce.y); add(h,cap(q,float3(0),float3(.03*(r1-.5),ht,0),.017,.014),106,q); q.y-=ht; q.yz=rot(q.yz,-.55); float s=(1.05+.5*r2)*gr; float3 qq=q; qq.xz=rot(q.xz,r1*3.); add(h,petals(qq,s,5)*.75,r3>.62?127:(r3>.3?105:128),qq); add(h,el(q-float3(0,.03*s,0),float3(.045,.03,.045)*s),107,q); } }
static void flames(float3 p,thread H& h,UP u){ if(HELL<.26) return; float3 q=p-float3(FLCX,0,FLCZ); float R=length(q.xz); float bd=max(max(.50-R,R-1.5),p.y-1.6*HELL); if(bd>.35){ h.d=min(h.d,bd-.2); return; } for(int ring=0;ring<2;ring++){ float N=ring==0?9:13,k=6.28318/N,rr=ring==0?.86:1.24; float a=atan2(q.z,q.x)+ring*.3; float id=floor(a/k); for(int j=-1;j<=1;j++){ float ii=id+j; float r=h21(float2(fmod(ii+N*4,N)+3.,ring+2.)); float an=(ii+.5)*k-ring*.3; float2 ce=float2(cos(an),sin(an))*(rr+.10*(r-.5)); if(ce.y>.42&&ring==0) continue; float hg=clamp((HELL-.25)*2.9-r*1.1,0.,1.)*(.45+.75*r+(ce.y<0?.35:-.12))*(1+.10*sin(TIME*11.+r*40.)); if(ce.y>.42) hg*=.5; add(h,flame(q-float3(ce.x,0,ce.y),hg,r,u),104,q); } } }

// ---- the slot of puppet b as props: 0 berry xyz s, 4 grip xyz, 7 chew, 8 tiger a (xyz yaw pitch mouth stride gx gy lid headyaw), 19 tiger b, 30 mice, 31 berry on the plant, 32 clock hand
#define X(i) u[PU+36+(i)]
#define X3(i) float3(X(i),X((i)+1),X((i)+2))
static void tiger(float3 p,thread H& h,UP x,float bib){
  float3 q=p-float3(x[0],x[1],x[2]); q.xz=rot(q.xz,x[3]); float b=length(q-float3(0,-.35,-.75))-2.05; if(b>.3){ h.d=min(h.d,b); return; } float op=x[5],st=x[6]; bool cr=st<-.5; bool run=st>.01;
  float3 o=cr?float3(0,.32,-.45):float3(0); float3 t=q-o; float gal=run?.07*sin(st*2.):0.; t.y-=gal*smoothstep(-.4,-1.6,q.z);
  float bo=smin(cap(t,float3(0,-.62,-.55),float3(0,-.58,-1.65),.47,.43),cap(t,float3(0,-.12,-.18),float3(0,-.55,-.62),.38,.42),.15); add(h,bo,152,t);
  if(cr){ float3 a=float3(abs(q.x),q.yz); add(h,smin(cap(a,float3(.45,-.38,-.50),float3(.50,-.42,.10),.16,.17),el(a-float3(.50,-.46,.20),float3(.19,.14,.19)),.05),152,q+float3(0,0,.4)); for(int i=0;i<3;i++) add(h,cap(a,float3(.41+.09*i,-.50,.37),float3(.41+.09*i,-.59,.37),.026,.010),167,a); }
  else for(int k=0;k<4;k++){ float sd=(k&1)?-1.:1.,fr=k<2?1.:0.; float ph=st+(k==0?0.:(k==1?.7:(k==2?3.0:3.7))); float sw=run?sin(ph):0.,upk=run?max(cos(ph),0.):0.; float3 hp=float3(.27*sd,-.78,fr>.5?-.55:-1.62),ft=float3(.29*sd,-1.48+.30*upk,hp.z+.10+.62*sw),kn=(hp+ft)*.5+float3(0,0,(fr>.5?.10:-.12)); add(h,smin(smin(cap(t,hp,kn,.22,.165),cap(t,kn,ft,.165,.13),.05),el(t-ft-float3(0,-.05,.08),float3(.16,.10,.21)),.05),152,t); }
  float w=.12*sin(x[7]*3.+x[6]); float3 t0=float3(0,-.42,-2.02),t1=float3(.25+w,-.05,-2.42),t2=float3(.12-w,.55,-2.45); add(h,smin(cap(t,t0,t1,.10,.09),cap(t,t1,t2,.09,.10),.05),152,t);
  if(bib>.5){ float3 bq=t-float3(0,-.70,-.10); bq.yz=rot(bq.yz,.18); add(h,rbox(bq,float3(.27,.31,.035),.03),180,bq); add(h,smin(el(t-float3(.10,-.40,.02),float3(.12,.06,.05)),el(t-float3(-.10,-.40,.02),float3(.12,.06,.05)),.02),180,bq); }
  // head
  float3 e0=q; e0.xz=rot(e0.xz,x[10]); e0.yz=rot(e0.yz,x[4]); q=e0; float hb=length(q)-1.02; if(hb>.15){ h.d=min(h.d,hb); return; } float3 a=float3(abs(q.x),q.yz);
  float d=smin(el(q-float3(0,.06,0),float3(.60,.52,.48)),el(a-float3(.34,-.17,.08),float3(.31,.26,.29)),.14); d=smin(d,length(a-float3(.145,-.155,.44))-.185,.06); d=smin(d,cap(q,float3(0,.10,.44),float3(0,-.02,.56),.09,.10),.08);
  float3 er=a-float3(.43,.47,-.06); er.xy=rot(er.xy,.55); float ea=el(er,float3(.165,.18,.085)); float inn=el(er-float3(0,-.01,.07),float3(.10,.115,.05)); d=smin(d,smax(ea,-inn,.02),.04);
  d=smin(d,length(a-float3(.215,.15,.35))-.17,.05); d=smin(d,el(q-float3(0,-.34-.19*op,.27),float3(.27,.13,.24)),.07);
  float mo=el(q-float3(0,-.335-.075*op,.46),float3(.24-.03*op,.010+.150*op,.30)); float dk=smax(d,-mo,.02); add(h,dk,mo<.004?168:(inn<.03?154:151),q);
  if(op>.12){ add(h,min(cap(a,float3(.125,-.285,.565),float3(.125,-.285-.13*min(op*1.6,1.),.55),.036,.012),cap(a,float3(.11,-.40-.21*op,.44),float3(.11,-.32-.21*op,.45),.030,.012)),167,q); add(h,el(q-float3(0,-.375-.17*op,.36),float3(.14,.045,.20)),165,q); }
  add(h,smin(el(q-float3(0,-.015,.645),float3(.105,.062,.055)),el(q-float3(0,-.055,.645),float3(.05,.05,.045)),.03),153,q);
  float3 e=a-float3(.215,.15,.385); float R=.165; add(h,length(e)-(R-.010),155,q); float ti=-e.x*.42; float up=smax(length(e)-R-.020,-(e.y+ti-mix(.17,-.13,x[9])),.03); add(h,up,156,q);
  for(int i=0;i<3;i++) add(h,cap(a,float3(.20,-.16-.045*i,.58),float3(.62,-.10-.11*i,.46),.011,.006),167,q); }
static void mouse(float3 p,float3 at,float dir,float id,thread H& h,UP u){ float3 q=p-at; if(length(q)>.75){ h.d=min(h.d,length(q)-.62); return; } q.x*=dir; q.xz=rot(q.xz,.42); q/=1.55; float nb=.05*sin(TIME*24.+dir*1.3); float3 k=q-float3(.02,0,0); k.xy=rot(k.xy,-nb*2.);
  float d=smin(el(q-float3(-.12,0,0),float3(.165,.125,.12)),smin(el(k-float3(.06,.055,0),float3(.11,.092,.085)),cap(k,float3(.10,.04,0),float3(.185,.015,0),.05,.025),.03),.05); add(h,d*1.55,id,q); float3 a=float3(k.x,k.y,abs(k.z)); add(h,(el(a-float3(.01,.155,.075),float3(.028,.072,.066)))*1.4,id,q); add(h,(el(a-float3(.028,.155,.076),float3(.020,.050,.045)))*1.4,165,q);
  add(h,(length(a-float3(.108,.085,.062))-.028)*1.55,166,q); add(h,(length(k-float3(.205,.022,0))-.021)*1.55,165,q); add(h,(rbox(k-float3(.175,-.030,0),float3(.010,.022,.016),.006))*1.5,167,q);
  add(h,smin(cap(q,float3(-.26,-.05,0),float3(-.38,-.03,.03),.018,.014),cap(q,float3(-.38,-.03,.03),float3(-.45,.09,.04),.014,.008),.02)*1.5,165,q); float3 f=float3(q.x,q.y,abs(q.z)); add(h,min(el(f-float3(.05,-.10,.07),float3(.045,.025,.03)),el(f-float3(-.14,-.115,.08),float3(.06,.025,.035)))*1.5,165,q); }
static void berry(float3 p,float3 at,float s,thread H& h){ if(s<.02) return; float3 q=(p-at)/s; float b=length(q)-.36; if(b>.12){ h.d=min(h.d,b*s); return; } float d=smin(el(q-float3(0,.03,0),float3(.175,.15,.165)),length(q-float3(0,-.135,0))-.050,.16); add(h,d*s*.9,161,q); for(int i=0;i<6;i++){ float3 e=q-float3(0,.165,0); e.xz=rot(e.xz,i*1.047+.3); e.xy=rot(e.xy,.36); add(h,el(e-float3(.085,.0,0),float3(.095,.018,.042))*s,162,q); } add(h,cap(q,float3(0,.16,0),float3(.03,.27,.0),.018,.014)*s,162,q); }
static void stack(float3 p,float3 at,float hh,float sd,thread H& h){ float3 q=p-at; if(max(abs(q.x)-.6,max(abs(q.z)-.55,q.y-hh-.2))>.2){ h.d=min(h.d,max(abs(q.x)-.6,max(abs(q.z)-.55,q.y-hh-.2))+.05); return; } float id=floor(q.y/.075); float3 k=q; k.x+=.035*sin(id*2.7+sd)+.05*sin(q.y*2.2+sd); k.z+=.03*sin(id*4.1+sd); k.xz=rot(k.xz,.12*sin(id*1.9+sd)); float g=.018*smoothstep(.30,.5,abs(fract(q.y/.075)-.5)); add(h,(rbox(k-float3(0,hh*.5,0),float3(.36,hh*.5,.28),.025)+g)*.6,169,float3(k.x,q.y,k.z)+sd); }
static void baby(float3 p,thread H& h,UP u){ if(B(3)>.02){ float s=B(3); float3 q=(p-float3(B(0),B(1),B(2)))/s; q.xz=rot(q.xz,B(4)); q.xy=rot(q.xy,B(5)); float b=length(q-float3(0,-.18,0))-.62; if(b>.12) h.d=min(h.d,b*s); else { float3 a=float3(abs(q.x),q.yz);
    float d=smin(el(q,float3(.205,.195,.19)),length(a-float3(.10,-.065,.09))-.085,.06); d=smin(d,length(q-float3(0,-.02,.195))-.030,.02); float op=B(6); float mo=el(q-float3(0,-.095-.01*op,.19),float3(.045+.03*op,.008+.05*op,.06)); float dk=smax(d,-mo,.008); add(h,dk*s,mo<.003?168:185,q);
    float ld=B(7); if(ld<.5) add(h,(length(a-float3(.082,.025,.172))-.030)*s,166,q); else { float3 e=a-float3(.082,.030,.178); float ar=length(float2(length(e.xy)-.030,e.z))-.009; ar=max(ar,e.y); add(h,ar*s,166,q); }
    add(h,smin(cap(q,float3(0,.18,.06),float3(.03,.26,.08),.020,.016),cap(q,float3(.03,.26,.08),float3(-.02,.28,.10),.016,.008),.02)*s,186,q);
    float hd=el(q-float3(0,.01,-.035),float3(.245,.250,.225)); hd=smax(hd,-el(q-float3(0,.0,.20),float3(.185,.195,.20)),.03); float bo=cap(q,float3(0,-.22,-.01),float3(0,-.50,.0),.215,.150); hd=smin(hd,bo,.05); hd=max(hd,-(d+.012)); hd+=.010*sin((q.y*1.2+q.x)*22.)*smoothstep(-.12,-.22,q.y); add(h,hd*.85*s,187,q); add(h,smax(bo-.016,abs(q.y+.36+.35*q.x)-.028,.015)*.85*s,188,q); } }
  if(B(11)>.02){ float s=B(11); float3 q=(p-float3(B(8),B(9),B(10)))/s; if(length(q)>.5) h.d=min(h.d,(length(q)-.34)*s); else { float bo=smax(el(q,float3(.20,.17,.20)),-el(q-float3(0,.06,0),float3(.17,.16,.17)),.012); bo=smax(bo,q.y-.07,.012); add(h,bo*.9*s,102,q); add(h,smax(el(q,float3(.185,.155,.185)),abs(q.y-.030)-.012,.01)*.9*s,115,q); } } }
static void house(float3 p,float3 at,float a,float k,thread H& h){ float3 q=p-at; q.xz=rot(q.xz,a); q/=k; float b=length(q-float3(0,1.2,0))-2.3; if(b>.3){ h.d=min(h.d,b*k); return; } add(h,rbox(q-float3(0,.80,0),float3(1.15,.85,.85),.06)*k,189,q); float3 rf=q-float3(0,1.62,0); float3 ar=float3(abs(rf.x),rf.yz); ar.xy=rot(ar.xy,.62); add(h,(rbox(ar-float3(.68,.10,0),float3(.98,.13,1.18),.10))*k,135,ar);
  for(int i=-1;i<=1;i+=2) add(h,rbox(q-float3(1.08*i,.80,.86),float3(.08,.85,.06),.03)*k,102,q); add(h,rbox(q-float3(0,1.45,.87),float3(1.15,.07,.06),.03)*k,102,q); add(h,rbox(q-float3(-.42,.62,.86),float3(.34,.62,.04),.03)*k,146,q); float2 g=float2(abs(fract((q.x+.42)/.23)-.5)*.23,abs(fract(q.y/.31)-.5)*.31); add(h,max(min(g.x,g.y)-.014,max(max(abs(q.x+.42)-.34,abs(q.y-.62)-.62),abs(q.z-.905)-.018))*.8*k,102,q); add(h,rbox(q-float3(.52,.90,.86),float3(.27,.24,.04),.03)*k,136+47,q); }
static void village(float3 p,thread H& h,UP u){
  add(h,13.6-length(p.xz),158,p); add(h,p.y+.05*n2(p.xz*1.3),184,p);
  // the monk's own hut, open at the front, with a little porch
  float3 q=p-float3(0,0,-2.2); if(length(q-float3(0,1.6,0))<3.4){ add(h,rbox(q-float3(0,.12,.95),float3(1.75,.12,1.05),.05),190,q); add(h,rbox(q-float3(0,1.85,-.25),float3(1.70,1.85,.12),.04),189,q); add(h,rbox(q-float3(0,3.10,-.08),float3(1.75,.16,.10),.04),102,q.yxz); float3 ax=float3(abs(q.x),q.yz); add(h,rbox(ax-float3(1.62,1.55,1.75),float3(.09,1.55,.09),.04),102,q); add(h,rbox(ax-float3(1.62,1.55,-.10),float3(.10,1.6,.10),.04),102,q); add(h,rbox(q-float3(0,3.02,1.75),float3(1.95,.09,.10),.04),102,q.yxz);
    float3 w=q-float3(0,1.65,-.12); float rr=length(w.xy); add(h,length(float2(rr-.72,w.z))-.065,102,float3(atan2(w.y,w.x),rr,w.z)); add(h,max(rr-.72,abs(w.z)-.03),146,w); float3 rf=q-float3(0,3.15,.75); rf.yz=rot(rf.yz,-.42); add(h,rbox(rf,float3(2.25,.14,1.55),.10)-.02*n2(p.xz*9.),135,rf.zyx); } else h.d=min(h.d,length(q-float3(0,1.6,0))-3.1);
  house(p,float3(-4.3,0,-4.6),-.45,1.05,h); house(p,float3(4.4,0,-4.9),.45,1.15,h);
  for(int i=0;i<4;i++){ float3 c=i==0?float3(-2.7,0,-3.6):(i==1?float3(2.75,0,-3.9):(i==2?float3(-5.6,0,-2.6):float3(5.7,0,-2.9))); float3 t=p-c; float b=length(t-float3(0,1.5,0))-1.75; if(b>.2){ h.d=min(h.d,b); continue; } add(h,cap(t,float3(0),float3(.05,1.1,0),.13,.09),102,t.yxz); add(h,smin(smin(length(t-float3(0,1.65,0))-.66,length(t-float3(.42,1.40,.1))-.42,.15),smin(length(t-float3(-.45,1.50,.05))-.45,length(t-float3(.05,2.15,0))-.44,.15),.15),i%2==0?191:114,t); }
  for(int i=0;i<2;i++){ float3 q2=p-(i==0?float3(-3.6,7.2,-9.5):float3(3.2,8.4,-9.8)); float b=length(q2)-1.9; if(b>.3){ h.d=min(h.d,b); continue; } add(h,smin(smin(el(q2,float3(1.35,.45,.4)),length(q2-float3(.5,.32,0))-.52,.12),smin(length(q2-float3(-.42,.40,0))-.58,length(q2-float3(-1.0,.05,0))-.40,.12),.12),108,q2*.7); } }
static void bubbles(float3 p,thread H& h,UP u){ for(int i=0;i<5;i++){ float s=B(12+i); if(s<.02) continue; float3 c=i==0?float3(-.98,2.55,.15):(i==1?float3(1.02,2.80,.05):(i==2?float3(-1.12,1.62,.45):(i==3?float3(1.10,1.85,.40):float3(-.10,3.35,-.10)))); c.y+=.03*sin(TIME*2.+i*1.7); float3 q=(p-c)/s; if(length(q)>.95){ h.d=min(h.d,(length(q)-.72)*s); continue; } q.xy=rot(q.xy,(i%2==0?.07:-.07)+.03*sin(TIME*3.+i)); float sd=c.x<0?1.:-1.; float d=rbox(q,float3(.50,.27,.10),.10); d=smin(d,cap(q,float3(.22*sd,-.20,0),float3(.40*sd,-.44,.02),.09,.015),.05); add(h,d*s,i%2==0?119:192,q); for(int j=0;j<3;j++){ float w=j==2?.16:.34; float3 k=q-float3(j==2?-.16:0.,.13-.13*j,.115); k.y-=.022*sin(k.x*26.+j*2.); add(h,(rbox(k,float3(w,.020,.018),.016))*.8*s,121,k); } } }
static void set67(float3 p,thread H& h,UP u){
  UP x=u+PU+36;
  if(SCN==6){
    add(h,13.6-length(p.xz),158,p); add(h,p.y+1.95+.12*n2(p.xz*.8),157,p);
    if(p.z<1.8){ float bu=.55*(n2(p.xy*float2(.75,1.0)+3.)-.5)+.22*(n2(p.xy*float2(2.1,2.6))-.5)+.05*n2(p.xy*7.); float ro=smax(p.y-3.92,p.z-bu,.25); add(h,ro*.62,156+3,p); float gr=smax(p.y-4.05-.03*n2(p.xz*5.),p.z-bu-.16,.18); gr=smax(gr,3.72+.24*n2(float2(p.x*3.2,2.))-p.y,.08); add(h,gr*.62,157,p); } else h.d=min(h.d,p.z-1.3);
    float3 G=X3(4); if(length(G)>.01){ float3 T=float3(-.55,4.10,.42); if(max(abs(p.x+.4)-1.2,p.z-1.9)<.4){ float y=p.y; float rr=.058-.040*X(7)*exp(-pow((y-3.22)/.11,2.))+.007*sin(y*21.); float3 c1=T,c2=G,c3=G+float3(.05,-.75,.05),c4=G+float3(-.04,-1.35,.0); float v=min(cap(p,c1,c2,0,0),min(cap(p,c2,c3,0,0),cap(p,c3,c4,0,.02)))-rr; add(h,v*.85,160,p); add(h,cap(p,T+float3(0,-.05,0),float3(-.55,4.05,-.6),.058,.05),160,p);
        for(int i=0;i<4;i++){ float yy=i==0?3.72:(i==1?2.72:(i==2?G.y-.55:G.y-1.1)); float k=clamp((T.y-yy)/(T.y-G.y),0.,1.); float3 lp=yy>G.y?mix(T,G,k):float3(G.x+.03,yy,G.z+.04); float3 q=p-lp; q.xy=rot(q.xy,(i%2==0?.5:2.5)); add(h,el(q-float3(.15,0,.04),float3(.14,.028,.075)),162,q); }
        if(X(7)>.15) for(int i=0;i<4;i++){ float an=i*1.7; float3 c=mix(T,G,clamp((T.y-3.22)/(T.y-G.y),0.,1.)); add(h,cap(p,c+float3(.03*cos(an),.06,.03*sin(an)),c+float3(.13*cos(an),.01+.05*sin(an*3.),.10*abs(sin(an))),.012,.005),163,p); } } else h.d=min(h.d,max(max(abs(p.x+.4)-1.2,p.z-1.9),.2)); 
      if(X(30)>.5){ float3 c=mix(T,G,clamp((T.y-3.22)/(T.y-G.y),0.,1.)); for(int s=-1;s<=1;s+=2) add(h,rbox(p-float3(-.55+.50*s,2.96,.25),float3(.30,.075,.36),.06)-.02*n2(p.xz*6.),159,p); mouse(p,float3(c.x-.36,3.21,c.z+.02),1.,163,h,u); mouse(p,float3(c.x+.36,3.21,c.z+.02),-1.,164,h,u); } }
    { float3 q=p-float3(1.06,2.02,.30); float b=length(q)-.62; if(b>.2) h.d=min(h.d,b); else { for(int i=0;i<6;i++){ float an=-.5+i*.80; float3 e=q; e.xy=rot(e.xy,-an); e.xz=rot(e.xz,-.35); add(h,el(e-float3(.24,0,0),float3(.18,.10,.030)),162,e); } add(h,cap(q,float3(0,0,.02),float3(0,-.05,.22),.022,.018),162,q); add(h,min(length(q-float3(.10,.16,.12))-.045,1e3),107,q); for(int i=0;i<5;i++){ float an=i*1.2566; add(h,el(q-float3(.10+.075*cos(an),.16+.075*sin(an),.11),float3(.05,.05,.022)),115,q); } } berry(p,float3(1.06,1.73,.52),1.40*X(31),h); }
    for(int i=0;i<3;i++){ float3 c=i==0?float3(-3.2,7.3,-9.5):(i==1?float3(3.0,8.6,-10.):float3(-.6,10.2,-10.5)); float3 q=p-c; float b=length(q)-1.9; if(b>.3){ h.d=min(h.d,b); continue; } add(h,smin(smin(el(q,float3(1.35,.45,.4)),length(q-float3(.5,.32,0))-.52,.12),smin(length(q-float3(-.42,.40,0))-.58,length(q-float3(-1.0,.05,0))-.40,.12),.12),108,q*.7); }
  } else {
    add(h,p.y,100,p); add(h,p.z+1.45,171,p);
    float3 q=p-float3(0,0,.72); add(h,rbox(q-float3(0,.90,0),float3(1.78,.065,.52),.045),170,q); add(h,rbox(q-float3(0,.42,.36),float3(1.62,.43,.05),.03),170,q+1.);
    stack(p,float3(-1.16,.965,.55),1.05,1.,h); stack(p,float3(1.20,.965,.52),.85,4.,h);
    float3 pl=p-float3(.40,.965,.92); add(h,smax(el(pl-float3(0,.05,0),float3(.27,.07,.27)),-(el(pl-float3(0,.10,0),float3(.24,.07,.24))),.01),115,pl);
    float3 mg=p-float3(-.52,1.09,.92); float mu=smax(cyl(mg,.115,.13,.03),-cyl(mg-float3(0,.06,0),.090,.12,.02),.01); mu=min(mu,length(float2(length(mg.xy-float2(-.13,0))-.065,mg.z))-.022); add(h,mu,119+62,mg);
    float3 c=p-float3(0,3.12,-1.40); if(length(c)<1.2){ float rr=length(c.xy); float bite=1e5; for(int i=0;i<5;i++) bite=min(bite,length(c-float3(-.20+.10*i,.55-.02*abs(i-2.),.05))-.075); float ri=length(float2(rr-.50,c.z-.05))-.075; float fc=max(rr-.50,abs(c.z)-.06); ri=smax(ri,-bite,.015); fc=smax(fc,-bite,.015); add(h,ri,182,c); add(h,fc,175,c); float an=X(32); float2 m=float2(sin(an),cos(an)),hh=float2(sin(an/12.+4.),cos(an/12.+4.)); add(h,min(cap(c,float3(0,0,.09),float3(m*.36,.09),.028,.020),cap(c,float3(0,0,.09),float3(hh*.24,.09),.034,.026)),166,c); add(h,length(c-float3(0,0,.10))-.05,119+62,c); } else h.d=min(h.d,length(c)-1.0);
    if(X(30)>.5){ mouse(p,float3(-.40,3.66,-1.18),1.,163,h,u); mouse(p,float3(.40,3.66,-1.18),-1.,164,h,u); }
    if(p.z<-.9){ for(int s=-1;s<=1;s+=2){ float3 w=p-float3(1.62*s,2.75,-1.42); float3 aw=float3(abs(w.x),abs(w.y),w.z); add(h,rbox(w,float3(.52,.66,.03),.02),183,w); add(h,min(min(rbox(aw-float3(.54,0,.03),float3(.06,.74,.06),.03),rbox(aw-float3(0,.68,.03),float3(.6,.06,.06),.03)),rbox(w-float3(0,0,.03),float3(.025,.68,.045),.015)),125,w); } }
  }
  berry(p,X3(0),1.40*X(3),h); if(x[8+1]>-50.) tiger(p,h,x+8,0.); if(x[19+1]>-50.) tiger(p,h,x+19,SCN==6?1.:0.); }

#define F3P(i) float3(u[PU+i],u[PU+i+1],u[PU+i+2])
static H sets(float3 p,UP u){
  H h; h.d=1e5; h.m=100; h.q=p;
  if(SCN==2){ // ---- phone close-up: phone lies in the xy plane, screen towards +z ----
    float3 q=p; add(h,rbox(q,float3(1.0,1.95,.11),.10),116,q); add(h,rbox(q-float3(0,0,.075),float3(.90,1.83,.05),.045),117,q);
    add(h,rbox(q-float3(-.25,.92,.14),float3(.56,.20,.075),.075)-.0,118,q); add(h,rbox(q-float3(-.36,.45,.14),float3(.45,.15,.075),.075),118,q+1.);
    if(BUB>.02) add(h,rbox((q-float3(.18,-.08,.15))/BUB,float3(.64,.27,.10),.10)*BUB,119,q); for(int i=0;i<3;i++) add(h,cap(q,float3(-.70,.99-.12*i-(i==2?.36:0.),.215),float3(.12-.2*i+(i==2?.2:0.),.99-.12*i-(i==2?.36:0.),.215),.028,.028),129,q);
    if(BUB>.5){ for(int i=0;i<3;i++) add(h,cap(q,float3(-.32,.06-.13*i,.245),float3(.66-.22*i,.06-.13*i,.245),.030,.030),121,q); }
    float pr=smoothstep(.10,.0,THUMB)*.05; float3 b=q-float3(.42,-.98,.15-pr); add(h,cyl(b.xzy,.27,.085,.05),120,b); add(h,min(cap(b,float3(0,-.13,.09),float3(0,.12,.09),.034,.034),min(cap(b,float3(0,.13,.09),float3(-.11,.02,.09),.034,.034),cap(b,float3(0,.13,.09),float3(.11,.02,.09),.034,.034))),121,b);
    add(h,rbox(q-float3(-.32,-.98,.13),float3(.42,.17,.05),.05),118,q+2.);
    float3 tp=float3(.46,-1.02,.27+THUMB); float th=cap(q,float3(1.25,-2.35,.62),float3(.86,-1.62,.44+.95*THUMB),.33,.235); th=smin(th,cap(q,float3(.86,-1.62,.44+.95*THUMB),tp+float3(.02,-.04,.19),.235,.215),.10); add(h,th,123,q); float3 nq=q-(tp+float3(-.02,.05,.375)); nq.xy=rot(nq.xy,-.55); nq.yz=rot(nq.yz,.18); add(h,el(nq,float3(.115,.165,.045)),122,q);
    float3 fq=q; for(int i=0;i<4;i++){ float y=-.95+.52*i; add(h,smin(cap(fq,float3(-1.42,y-.14,-.12),float3(-1.10,y,.10),.21,.18),cap(fq,float3(-1.10,y,.10),float3(-.84,y+.03,.17),.18,.155),.08),123,q+3.*i); }
    add(h,cap(q,float3(1.7,-3.,-.5),float3(-1.4,-1.8,-.55),.85,.62),123,q);
    if(PFIRE>.01){ for(int i=0;i<9;i++){ float r=h21(float2(i,4.)); add(h,flame(q-float3(-1.0+.25*i,1.80,.02+.12*(r-.5)),PFIRE*(.45+.55*r)*(1+.12*sin(TIME*11.+r*40.)),r,u),104,q); } }
    return h; }
  if(SCN==6||SCN==7){ set67(p,h,u); return h; }
  if(SCN==8){ village(p,h,u); return h; }
  if(SCN==9){ add(h,13.6-length(p.xz),158,p); bubbles(p,h,u); }
  if(SCN>=4){ // sky backdrop with clay stars, the moon
    if(SCN!=9) add(h,p.z+6.,130,p); if(SCN!=9&&p.z<-5.2){ float2 g=floor(p.xy/.62); float2 rr=float2(h21(g+2.3),h21(g+7.9)); if(h21(g+4.4)>.42){ float3 st=float3((g+.5+.55*(rr-.5))*.62,-5.96); add(h,length(p-st)-(.022+.034*rr.x*rr.y),131,p); } }
    if(MOONR>.01){ float3 q=p-MOONC; float b=length(q)-MOONR; if(b<.3){ float3 n=q/MOONR; float cr=0.; const float4 C[7]={float4(-.35,.35,.87,.24),float4(.30,.10,.95,.17),float4(.05,-.42,.90,.22),float4(-.52,-.18,.83,.13),float4(.42,.52,.74,.13),float4(.55,-.30,.78,.11),float4(-.08,.68,.73,.10)}; for(int i=0;i<7;i++){ float k=length(n-normalize(C[i].xyz)); cr+=.055*smoothstep(C[i].w,C[i].w*.55,k)-.022*smoothstep(.05,.0,abs(k-C[i].w*1.05)); } add(h,(b+cr*MOONR)*.85,132,q); } else h.d=min(h.d,b*.9); }
    if(SCN==4){ float gr=el(p-float3(0,-2.6,-.6),float3(7.,2.62,3.6)); add(h,gr,133,p); float m1=el(p-float3(-3.0,-.7,-5.3),float3(2.5,2.9,.9)),m2=el(p-float3(3.4,-1.1,-5.2),float3(2.6,2.6,.8)); add(h,smin(m1,m2,.4)*.9,134,p);
      float3 hq=p-float3(-2.05,.0,-2.5); if(length(hq-float3(0,.5,0))<1.7){ add(h,rbox(hq-float3(0,.36,0),float3(.52,.44,.42),.05),102,hq); float3 rf=hq-float3(0,.98,0); float3 ar=float3(abs(rf.x),rf.yz); ar.xy=rot(ar.xy,.72); add(h,rbox(ar-float3(.36,.10,0),float3(.52,.09,.62),.07),135,ar); add(h,rbox(hq-float3(.12,.42,.42),float3(.15,.17,.03),.02),136,hq); } else h.d=min(h.d,max(length(hq-float3(0,.5,0))-1.4,.15));
      for(int i=0;i<3;i++){ float3 tq=p-(i==0?float3(2.35,-.05,-2.4):(i==1?float3(3.05,-.2,-3.0):float3(-3.3,-.2,-3.1))); float b=length(tq-float3(0,.9,0))-1.15; if(b>.2){ h.d=min(h.d,b); continue; } add(h,cap(tq,float3(0),float3(0,.5,0),.08,.07),102,tq.yxz); float pn=1e5; for(int j=0;j<3;j++) pn=smin(pn,cap(tq,float3(0,.50+.42*j,0),float3(0,.92+.42*j,0),.50-.12*j,.10),.05); add(h,pn*.85,114,tq); } }
    else { add(h,p.y,137,p); for(int i=0;i<5;i++){ float r=h21(float2(i,3.)); float3 bq=p-float3(-3.9+1.95*i,0,-4.05-.25*r); float bh=1.25+1.35*r-(i==2?.9:0.); add(h,rbox(bq-float3(0,bh*.5,0),float3(.80,bh*.5+.06,.4),.06),138,float3(bq.x+i*7.,bq.y,bq.z)); }
      float3 b=p-float3(0,.0,-.42); for(int i=0;i<3;i++){ add(h,rbox(b-float3(0,.47,-.18+.24*i),float3(1.45,.045,.10),.03),139,b); add(h,rbox(b-float3(0,.78+.20*i,-.42-.03*i),float3(1.45,.075,.04),.03),139,b+float3(i,0,0)); } float3 ab=float3(abs(b.x)-1.15,b.yz); add(h,min(rbox(ab-float3(0,.22,.05),float3(.05,.25,.34),.03),rbox(ab-float3(0,.75,-.48),float3(.05,.55,.045),.03)),140,ab);
      float3 lq=p-float3(1.95,0,-1.1); add(h,min(cap(lq,float3(0),float3(0,2.95,0),.075,.05),min(cap(lq,float3(0,2.95,0),float3(-.32,3.16,.1),.05,.04),cyl(lq-float3(0,.07,0),.17,.07,.04))),140,lq); add(h,el(lq-float3(-.42,3.0,.12),float3(.20,.17,.20)),103,lq); add(h,cap(lq,float3(-.42,3.16,.12),float3(-.42,3.10,.12),.09,.20),140,lq);
      if(CLOTH>2.5){ float3 x=p-(F3P(0)+float3(0,.40,.44)); float bx=rbox(x,float3(.34,.21,.24),.03); bx=max(bx,-rbox(x-float3(0,.10,0),float3(.29,.21,.19),.02)); add(h,bx,141,x); add(h,cap(x,float3(-.13,-.05,.0),float3(-.13,.10,.0),.085,.11),115,x); for(int i=0;i<5;i++){ float3 e=x-float3(-.13,.14,0); e.xz=rot(e.xz,i*1.26); e.xy=rot(e.xy,-.55); add(h,el(e-float3(0,.15,0),float3(.055,.15,.022)),114,e); } float3 fr=x-float3(.14,.16,.02); fr.xy=rot(fr.xy,-.25); add(h,rbox(fr,float3(.105,.14,.022),.015),125,fr); add(h,rbox(fr-float3(0,0,.014),float3(.075,.108,.018),.008),113,fr+9.); } }
    float cx=mix(.15,3.9,AUX); if(SCN==5&&AUX<.99&&MOONR>.01){ float3 q=p-MOONC-float3(cx,-.12,1.55); float cl=smin(smin(el(q,float3(1.35,.46,.3)),length(q-float3(.55,.34,0))-.52,.12),smin(length(q-float3(-.42,.42,0))-.60,length(q-float3(-1.02,.05,0))-.40,.12),.12); add(h,cl,142,q*.7); }
  } else add(h,p.y,SCN==3?143:100,p);
  if(SCN>=4){}
  else if(SCN==3){ // a bare hut
    add(h,p.z+1.75,144,p); float3 dq=p-float3(1.55,1.12,-1.75); if(p.z<-1.){ for(int i=0;i<4;i++) add(h,rbox(p-float3(-2.7+1.5*i+(i==3?.6:0.),3.2,-1.68),float3(.085,3.4,.09),.035),102,p.yxz); add(h,min(rbox(p-float3(0,2.62,-1.66),float3(3.4,.10,.10),.04),rbox(p-float3(0,3.95,-1.62),float3(3.4,.13,.13),.05)),102,p);
      add(h,rbox(p-float3(1.05,1.25,-1.70),float3(.66,1.27,.02),.01),145,dq); float3 sd=p-float3(1.05-1.18*min(AUX,1.),1.25,-1.62); add(h,rbox(sd,float3(.64,1.25,.03),.02),146,sd); float3 as=sd; as.x=abs(fract(sd.x/.42+.5)-.5)*.42; float ay=abs(fract(sd.y/.5+.5)-.5)*.5; float gb=max(min(as.x,ay)-.016,max(max(abs(sd.x)-.64,abs(sd.y)-1.25),abs(sd.z-.03)-.02)); add(h,gb*.8,102,sd);
      float3 wq=p-float3(-1.62,1.85,-1.70); add(h,rbox(wq,float3(.46,.42,.03),.02),145,wq); float3 aw=float3(abs(wq.x),abs(wq.y),wq.z); add(h,min(min(rbox(aw-float3(.48,0,.03),float3(.05,.5,.05),.03),rbox(aw-float3(0,.44,.03),float3(.52,.05,.05),.03)),rbox(wq-float3(0,0,.03),float3(.03,.42,.03),.015)),102,wq); }
    float3 ch=p-(LAMP>.01?float3(-1.95,.0,-1.05):float3(-.95,.0,.05)); if(length(ch-float3(0,.4,0))<1.6){ float bx=rbox(ch-float3(0,.29,0),float3(.50,.29,.32),.04); bx=max(bx,-rbox(ch-float3(0,.45,0),float3(.43,.38,.25),.03)); add(h,bx,147,ch); float3 ld=ch-float3(0,.58,-.32); ld.yz=rot(ld.yz,1.9*clamp(AUX-1.,0.,1.)); add(h,rbox(ld-float3(0,.03,.32),float3(.53,.045,.35),.035),147,ld); add(h,rbox(ch-float3(0,.44,.33),float3(.07,.08,.02),.015),13,ch); } else h.d=min(h.d,max(length(ch-float3(0,.4,0))-1.35,.12));
    float3 bw=p-float3(.95,.0,.75); add(h,max(el(bw-float3(0,.15,0),float3(.21,.16,.21)),-el(bw-float3(0,.21,0),float3(.17,.15,.17))),102,bw);
    if(STEAM>.01){ float f=STEAM; float3 mq=p-float3(-.95+.34*sin(f*6.5),.72+1.75*f,.22+.12*f); mq.xz=rot(mq.xz,.5*sin(f*4.)); float wa=.30+.60*sin(f*26.); float3 aq=float3(abs(mq.x),mq.yz); aq.xy=rot(aq.xy,-wa); add(h,el(aq-float3(.085,0,0),float3(.095,.014,.075)),148,mq); add(h,el(mq,float3(.022,.022,.075)),102,mq); } }
  else if(SCN==0){
    float wz=p.z+1.75; add(h,wz,101,p); if(p.z<-.9){ // back wall with beams, round window, lanterns
      float3 a=float3(abs(p.x),p.yz); add(h,rbox(a-float3(2.35,2.,-1.62),float3(.17,2.6,.17),.05),102,p.yxz); add(h,rbox(p-float3(0,3.55,-1.62),float3(3.6,.16,.18),.05),102,p); add(h,rbox(p-float3(0,.16,-1.66),float3(3.6,.16,.12),.04),102,p);
      float3 w=p-float3(.0,2.25,-1.72); float r=length(w.xy); add(h,length(float2(r-.88,w.z))-.075,102,float3(atan2(w.y,w.x)*1.,r,w.z)); if(r<.9){ add(h,max(r-.88,abs(w.z)-.045),113,w); add(h,smin(cap(w,float3(-.55,-.75,.06),float3(.05,-.1,.06),.06,.045),cap(w,float3(.05,-.1,.06),float3(-.12,.35,.06),.045,.03),.05),102,w.yxz); add(h,min(min(el(w-float3(-.16,.40,.09),float3(.34,.13,.07)),el(w-float3(.30,.02,.09),float3(.30,.11,.07))),el(w-float3(-.42,-.12,.09),float3(.24,.10,.07))),114,w); } }
    float3 a=float3(abs(p.x)-1.62,p.y-2.72,p.z+.75); if(length(a)<1.){ float ln=el(a,float3(.25,.31,.25)); ln+=.010*cos(a.y*46.); add(h,ln*.8,103,a); add(h,min(cyl(a-float3(0,.30,0),.11,.03,.015),cyl(a+float3(0,.30,0),.11,.03,.015)),102,a); add(h,cap(a,float3(0,.3,0),float3(0,2.,0),.010,.010),102,a); } else h.d=min(h.d,max(length(a)-.6,.1));
    flowers(p,h,u); flames(p,h,u);
    if(HEAV>.02&&p.y>1.7){ for(int i=0;i<5;i++){ float s=(i%2==0)?1.:-1.; float3 ce=float3(s*(3.8-2.55*smoothstep(.1+.08*i,.75+.05*i,HEAV))+.25*i*s*.4,2.35+.33*i-.1*s,-.9-.13*i); float3 q=p-ce; float b=length(q)-.8; if(b>.2){ h.d=min(h.d,b); continue; } float cl=smin(smin(el(q,float3(.40,.19,.2)),length(q-float3(.22,.10,0))-.19,.06),smin(length(q-float3(-.16,.15,0))-.22,length(q-float3(-.38,.0,0))-.15,.06),.06); add(h,cl,108,q); } }
  } else {
    add(h,p.z+1.55,101,p); float3 q=p-float3(0,.0,-.55); // sofa
    float so=rbox(q-float3(0,.30,.05),float3(1.75,.22,.62),.12); add(h,so,111,q); add(h,rbox(q-float3(0,.82,-.52),float3(1.75,.55,.20),.17),111,q+1.); add(h,rbox(float3(abs(q.x),q.yz)-float3(1.72,.52,.05),float3(.20,.44,.64),.17),111,q+2.);
    float3 cq=q-float3(-1.12,.80,-.12); cq.xy=rot(cq.xy,.3); cq.yz=rot(cq.yz,-.3); add(h,rbox(cq,float3(.34,.34,.13),.12),112,cq);
    if(p.z<-.7){ float3 w=p-float3(-.95,2.55,-1.52); add(h,rbox(w,float3(.72,.82,.03),.02),113,w); float3 aw=float3(abs(w.x),abs(w.y),w.z); add(h,min(rbox(aw-float3(.74,0,.03),float3(.065,.9,.07),.03),min(rbox(aw-float3(0,.84,.03),float3(.8,.065,.07),.03),min(rbox(w-float3(0,0,.03),float3(.03,.84,.05),.02),rbox(w-float3(0,0,.03),float3(.74,.03,.05),.02)))),125,w);
      float3 fr=p-float3(1.05,2.55,-1.50); add(h,rbox(fr,float3(.40,.50,.04),.03),125,fr); add(h,rbox(fr-float3(0,0,.03),float3(.33,.43,.03),.01),113,fr+9.); add(h,length(fr-float3(0,.02,.055)-float3(0,0,-.06))-.19,107,fr); }
    float3 pl=p-float3(2.35,0,-.75); if(length(pl-float3(0,.8,0))<1.5){ add(h,cap(pl,float3(0,.08,0),float3(0,.42,0),.20,.27),115,pl); for(int i=0;i<7;i++){ float an=i*2.4,ti=.35+.10*i; float3 e=pl-float3(0,.45,0); e.xz=rot(e.xz,an); e.xy=rot(e.xy,-ti*.9+.9); add(h,smin(cap(e,float3(0),float3(0,.42,0),.018,.015),el(e-float3(0,.66,0),float3(.15,.30,.035)),.03),114,e); } } else h.d=min(h.d,max(length(pl-float3(0,.8,0))-1.3,.12));
    if(PHONE>1.5){ float3 q2=p-float3(.62,.565,.02)-PHOFF; q2.xz=rot(q2.xz,.4); if(DING>.01){ add(h,rbox(q2-float3(0,.026,0),float3(.108,.008,.215),.006),117,q2); float3 q3=p-float3(.62,.565,.02)-PHOFF; for(int i=-1;i<=1;i++){ float an=i*.62; float2 dr=float2(sin(an),cos(an)); float3 k0=float3(dr*(.36+.12*DING),.10),k1=float3(dr*(.42+.34*DING),.10); add(h,cap(q3,k0,k1,.042*DING,.030*DING),13,q3); } } add(h,rbox(q2,float3(.13,.028,.25),.025),116,q2); if(PBLOOM>.01){ float g=PBLOOM*(1+.35*sin(PBLOOM*3.14159)); float3 f=q2-float3(0,.02,0); add(h,cap(f,float3(0),float3(.03,.34*g,0),.018,.015),106,f); f.y-=.34*g; f.yz=rot(f.yz,-.7); add(h,petals(f,1.55*g,6)*.75,105,f); add(h,el(f-float3(0,.04,0),float3(.07,.045,.07)*g),107,f); } }
  }

  for(int j=0;j<2;j++) if(j==0?(PHONE>.5&&PHONE<1.5):(PHONEB>.5)){ UP c=u+PU+36*j; float pk=SIZE(j); float3 t=(p-F3(0))/pk; t.xz=rot(t.xz,c[3]); t.yz=rot(t.yz,-c[4]); t-=(F3(23)+F3(29))*.5+float3(0,.10,.10); t.yz=rot(t.yz,.45); add(h,rbox(t,float3(.125,.235,.026),.024)*pk,116,t); add(h,rbox(t+float3(0,0,.016),float3(.108,.215,.016),.012)*pk,117,t); }
  if(CLOTH>.5&&CLOTH<2.5){ UP c=u+PU+(CLOTH>1.5?36:0); float3 t=p-F3(0); t.xz=rot(t.xz,c[3]); t.yz=rot(t.yz,-c[4]); t.xy=rot(t.xy,c[5]); t-=(F3(23)+F3(29))*.5+float3(0,.07,.05); add(h,smin(rbox(t,float3(.25,.055,.17),.05),rbox(t-float3(.01,.095,.0),float3(.225,.05,.155),.048),.02),149,t); add(h,rbox(t-float3(0,.05,.0),float3(.045,.118,.18),.03),150,t); }
  if(PIPE>.5){ UP c=u+PU+(PIPE>1.5?36:0); float3 t=p-F3(0); t.xz=rot(t.xz,c[3]); t.yz=rot(t.yz,-c[4]); t.xy=rot(t.xy,c[5]); float3 w=normalize(PIPED),a=F3(29)-w*.17,b=F3(29)+w*.83; float bd=cap(t,a,b,.16,.16); if(bd>.15) h.d=min(h.d,bd); else { float z=dot(t-a,w); float3 n=normalize(cross(cross(w,float3(0,1,.35)),w));
    add(h,(cap(t,a+w*.10,b-w*.08,.040,.040)-.012*smoothstep(.035,.0,abs(fract(z/.19)-.5)*.19))*.9,193,float3(z,t.y,t.z)); add(h,cap(t,a,a+w*.10,.022,.036),13,t); add(h,cap(t,b-w*.09,b,.044,.040),13,t); add(h,cap(t,b,b+n*.075,.045,.066),13,t); } }
  if(STARS>.01){ UP c=u+PU; float3 o=p-F3(0)-float3(0,1.86,.05); if(length(o)>.95) h.d=min(h.d,length(o)-.80); else for(int i=0;i<4;i++){ float an=TIME*4.6+i*1.5708; float3 q=o-float3(.56*cos(an),.05*sin(an*2.),.50*sin(an)); q.xy=rot(q.xy,TIME*3.+i); float s=.125*STARS+.001; add(h,star(q,s,.035*STARS)*.8,13,q); } }
  if(SCN==3&&FOUR>.5&&FOUR<1.5) add(h,rbox(p-float3(0,.44,-1.05),float3(1.75,.44,.72),.05),147,p-float3(0,.44,-1.05));
  if(SCN==3&&LAMP>.01){ float3 q=p-LAMPP; if(length(q)<.6){ add(h,(el(q,float3(.17,.20,.17))+.006*cos(q.y*70.))*.85,103,q); add(h,min(cyl(q-float3(0,.20,0),.08,.022,.012),cyl(q+float3(0,.20,0),.08,.022,.012)),102,q); add(h,cap(q,float3(0,.2,0),float3(0,.40,0),.010,.010),102,q); } else h.d=min(h.d,max(length(q)-.42,.1)); }
  if(STEAM>.01&&SCN<2){ UP c=u+PU; float3 b=F3(0)+float3(0,1.22,0); for(int s=-1;s<=1;s+=2) for(int i=0;i<4;i++){ float f=fract(STEAM*1.6+i*.25); float3 o=b+float3(0,.02,0); float2 dx=float2(.50+.55*f,0); dx=float2(cos(-c[3])*dx.x,-sin(-c[3])*dx.x*-1.); o+=float3(dx.x*s,.05+.42*f*f+.03*i,dx.y*s*-1.); add(h,length(p-o)-(.045+.10*f)*smoothstep(1.,.7,f)*smoothstep(0.,.1,f),110,p-o); } }
  return h; }

// ---- clay surface: thumb dents, tool strokes, fingerprints ----
static float clayH(float3 q,float s){ float a=n3(q*7.)*.9+n3(q*float3(34.,9.,34.)+4.)*.22+n3(q*62.)*.09; float3 g=q*3.1; float3 i=floor(g),f=fract(g)-.5; float r=h31(i+5.); if(r>.45){ float3 o=(float3(h31(i+1.),h31(i+2.),h31(i+3.))-.5)*.35; float3 k=f-o; float d=length(k*float3(1.,.72,1.)); float w=d*150.+2.6*n3(k*9.)*3.14; a+=.030*sin(w*.62)*smoothstep(.36,.18,d)*(r-.30)*1.6; } a+=.12*n3(q*11.+s*3.7); return a; }
struct Mat{ float3 a; float ro,sss,sp,bump; float3 e; };
static float3 pick(int t,float3 a,float3 b,float3 c){ return t==0?a:(t==1?b:c); }
static Mat mat(H h,float3 p,UP u){
  Mat m; m.a=.5; m.ro=.55; m.sss=.25; m.sp=.55; m.bump=1.; m.e=0; float id=h.m; float3 q=h.q;
  if(id<90||id>230){ int i=id>230?int((id-160)/40+.01):(id>40?1:0); UP c=u+PU+36*i; int ty=int(c[35]); int k=int(id-(i<2?40*i:160+40*i)+.5); float fl=c[34];
    if(ty>2){ float3 sk=ty==3?float3(.50,.21,.10):(ty==7?float3(.55,.25,.13):float3(.62,.28,.14)); bool und=ty==5||ty==6;
      if(k==1&&ty<12){ m.a=sk; if(ty==3) m.a=mix(m.a,float3(.26,.15,.12),.55*smoothstep(.10,-.16,q.y+.10*abs(q.x))*step(abs(q.x),1.)*step(-.60,q.y)); if(ty>3&&abs(q.x)<1.) m.a=mix(m.a,float3(.80,.20,.13),.55*smoothstep(.17,.04,length(float3(abs(q.x),q.yz)-float3(.28,-.17,.36)))); if(ty==7) m.a=mix(m.a,float3(.78,.045,.025),(abs(q.x)>1.6?0.:1.)*fl*.75); m.sss=.55; m.sp=.6; return m; }
      if(ty>11){ int j=ty-12; float3 v=float3(-1.);   // 12 round (saffron), 13 thin (teal), 14 wide (red), 15 small (blue)
        if(k==1) v=mix(j==0?float3(.66,.31,.16):(j==1?float3(.60,.30,.17):(j==2?float3(.50,.20,.095):float3(.68,.34,.19))),float3(.78,.045,.025),(abs(q.x)>1.6?0.:1.)*fl*.8);
        else if(k==3) v=j==1?float3(.10,.085,.08):float3(.030,.022,.020); else if(k==4||k==7){ v=j==0?float3(.86,.44,.03):(j==1?float3(.02,.33,.31):(j==2?float3(.60,.050,.040):float3(.085,.16,.50))); if(k==7) v*=.82; } else if(k==5) v=float3(.84,.76,.58); else if(k==6) v=j==0?float3(.50,.09,.04):(j==1?float3(.80,.42,.05):(j==2?float3(.10,.07,.09):float3(.85,.50,.10))); else if(k==12) v=float3(.40,.24,.12);
        if(v.x>=0.){ m.a=v*(.92+.16*n3(q*9.)); if(k==1){ m.sss=.55; m.sp=.6; if(abs(q.x)<1.) m.a=mix(m.a,float3(.80,.20,.13),.5*smoothstep(.17,.04,length(float3(abs(q.x),q.yz)-float3(.28,-.17,.36)))); } else { m.ro=.75; m.sp=.4; } return m; } }
      if(ty==8){ float3 v; if(k==3) v=float3(.030,.018,.014); else if(k==4) v=float3(.012,.30,.32); else if(k==5) v=float3(.86,.80,.66); else if(k==6) v=float3(.80,.40,.03); else if(k==7) v=float3(.72,.60,.40); else if(k==11) v=float3(.22,.09,.035); else v=float3(-1.); if(k==18){ float R=length(q.xz); v=float3(.80,.55,.18)*(.72+.38*smoothstep(-.5,.7,sin(R*78.)))*(.85+.25*n3(float3(atan2(q.x,q.z)*22.,R*4.,1.))); } if(v.x>=0.){ m.a=v; m.ro=.75; m.sp=.4; m.bump=k==18?.6:1.; return m; } }
      if(ty>8&&ty<12){ bool wo=ty==9,fa=ty==10; float3 v=float3(-1.); if(k==3) v=wo?float3(.020,.014,.020):float3(.24,.22,.21); else if(k==4||k==7){ v=wo?float3(.86,.30,.36):(fa?float3(.30,.13,.055):float3(.10,.26,.16)); float2 g=q.xy*(wo?5.5:4.5); float dd=length(fract(g+float2(.5*fmod(floor(g.y)+20.,2.),0.))-.5); if(!fa) v=mix(v,wo?float3(.95,.84,.70):float3(.62,.56,.22),smoothstep(.17,.13,dd)*step(-.62,q.y)); else v*=.8+.4*smoothstep(-.4,.4,sin(q.x*34.)); } else if(k==5) v=wo?float3(.92,.86,.74):(fa?float3(.55,.46,.30):float3(.80,.70,.46)); else if(k==6) v=wo?float3(.36,.10,.40):(fa?float3(.05,.12,.22):float3(.72,.25,.05)); else if(k==11) v=float3(.13,.055,.03); else if(k==12) v=float3(.95,.88,.82); if(k==1&&fl>.01){ m.a=mix(sk,float3(.78,.045,.025),(abs(q.x)>1.6?0.:1.)*fl*.8); m.sss=.55; m.sp=.6; return m; } if(v.x>=0.){ m.a=v*(.9+.2*n3(q*9.)); m.ro=.75; m.sp=.4; if(k==3) m.bump=1.5; return m; } }
      if(k==3){ m.a=ty==7?float3(.022,.020,.045):(ty==3?float3(.02):float3(.16,.13,.12)); m.a*=.75+.5*n3(q*float3(60,14,60)); m.ro=.7; m.sp=.35; m.bump=1.6; return m; }
      if(k==4||k==7){ float pa=smoothstep(.46,.50,n2(q.xy*4.2+7.)); m.a=ty==3?float3(.050,.055,.085):(und?float3(.82,.76,.64):(ty==7?(k==4?float3(.62,.055,.045):float3(.045,.06,.13)):mix(float3(.30,.29,.10),float3(.46,.27,.10),pa*step(.35,abs(q.x)+.2*q.y)))); if(k==7&&ty==4) m.a=mix(float3(.27,.26,.09),float3(.44,.25,.09),step(.72,n2(floor(q.xy*4.)*3.1))); m.ro=.75; m.sp=.4; return m; }
      if(k==5){ m.a=ty==3?float3(.13,.14,.19):(und?float3(.70,.64,.52):(ty==7?float3(.80,.45,.04):float3(.70,.62,.46))); m.ro=.7; return m; }
      if(k==6){ m.a=ty==3?float3(.40,.05,.04):float3(.52,.36,.15); return m; }
      if(k==11){ m.a=ty==7?float3(.16,.07,.03):float3(.04,.03,.03); return m; }
      if(k==18){ float an=atan2(q.x,q.z+.02); float2 g=float2(an*4.4,q.y*8.2); g.x+=.5*fmod(floor(g.y)+20.,2.); float d2=length(fract(g)-.5); m.a=mix(float3(.80,.80,.76),float3(.045,.12,.34),smoothstep(.20,.24,d2)); m.ro=.7; m.sp=.4; return m; } }
    if(k==1){ m.a=pick(ty,float3(.62,.27,.13),float3(.56,.215,.085),float3(.40,.165,.075)); m.a=mix(m.a,float3(.78,.045,.025),(abs(q.x)>1.6?0.:1.)*fl*(ty==1?.92:.75)); m.a=mix(m.a,m.a*float3(1.15,.72,.65),.5*smoothstep(.22,.05,length(float3(abs(q.x),q.yz)-float3(.27,-.18,.33)))); m.sss=.55; m.sp=.6; }
    else if(k==2){ float3 e=float3(abs(q.x),q.yz)-float3(.187,.10,.385); float s=q.x<0?-1.:1.; e.x*=s; float3 g=normalize(float3(c[9],c[10],1.)); float dt=dot(normalize(e),g); m.a=mix(float3(.86,.82,.72),float3(.012),smoothstep(.930,.940,dt)); m.bump=.25; m.ro=dt>.92?.2:.35; m.sp=1.; m.sss=.2; }
    else if(k==3){ m.a=pick(ty,float3(.8),float3(.018,.016,.02),float3(.10,.035,.018)); m.a*=.75+.5*n3(q*float3(60,14,60)); m.ro=.75; m.sp=.3; m.bump=1.8; }
    else if(k==4){ m.a=pick(ty,float3(.20,.055,.20),float3(.030,.075,.27),float3(.80,.42,.03)); if(ty==2){ m.a*=.80+.30*smoothstep(-.6,.6,cos(q.y*75.+1.2*cos(q.x*62.))); m.bump=1.2; m.ro=.8; } }
    else if(k==5) m.a=pick(ty,float3(.80,.72,.55),float3(.82,.78,.68),float3(.72,.36,.025));
    else if(k==6) m.a=pick(ty,float3(.78,.36,.03),float3(.60,.055,.035),float3(.5));
    else if(k==7) m.a=pick(ty,float3(.17,.048,.175),float3(.20,.19,.20),float3(.06,.12,.26));
    else if(k==8) m.a=float3(.012,.23,.23)*(1.+.0*q.x);
    else if(k==9){ m.a=float3(.09,.010,.012); m.sp=.2; }
    else if(k==10){ m.a=float3(.88,.84,.72); m.bump=.4; }
    else if(k==11){ m.a=pick(ty,float3(.1),float3(.035,.022,.02),float3(.75,.72,.66)); m.ro=.35; }
    else if(k==12) m.a=float3(.70,.13,.05);
    else if(k==13){ m.a=float3(.85,.52,.10); m.ro=.22; m.sp=1.6; }
    else if(k==14){ m.a=float3(.80,.78,.72)*(.85+.25*n3(q*float3(70,16,70))); m.bump=1.7; }
    else if(k==16) m.a=float3(.70,.16,.14);
    else if(k==17){ m.a=float3(.62,.66,.70); m.ro=.16; m.sp=2.2; m.bump=.3; m.sss=0; } return m; }
  int k=int(id+.5);
  if(k==100){ if(SCN==0){ float2 g=abs(fract(p.xz*float2(.8,.8)+float2(.5,.2))-.5); float2 c=floor(p.xz*.8+float2(.5,.2)); m.a=mix(float3(.20,.24,.075),float3(.29,.29,.10),h21(c))*(.86+.25*n3(p*float3(4,1,60))); m.a*=mix(.30,1.,smoothstep(.0,.028,.5-max(g.x,g.y))); } else m.a=mix(float3(.55,.36,.20),float3(.62,.42,.25),step(.5,fract(p.x*1.3)))*(.85+.3*n3(p*float3(30,1,3))); m.ro=.7; }
  else if(k==101){ m.a=SCN==0?float3(.72,.27,.075):float3(.085,.40,.35); m.a*=.9+.2*n3(p*2.3); m.bump=.9; m.ro=.85; }
  else if(k==102){ m.a=float3(.20,.070,.032)*(.7+.6*n3(q*float3(5,40,40))); m.ro=.5; }
  else if(k==103){ m.a=float3(.90,.70,.42); m.e=float3(1.,.55,.20)*.55*(1-.6*HELL); if(SCN==3&&FOUR>.5){ float z=clamp(1.-abs(p.y-LAMPP.y)*2.6,0.,1.); m.a=float3(.62,.36,.13); m.e=mix(float3(.95,.30,.05),float3(1.5,.86,.32),z)*LAMP*1.75; } }
  else if(k==104){ float y=SCN==2?clamp((q.y-1.8)/.8,0.,1.):clamp(p.y/1.1,0.,1.); m.a=mix(float3(.95,.52,.03),float3(.86,.07,.01),smoothstep(.0,.65,y)); m.e=mix(float3(1.4,.55,.05),float3(1.0,.07,.01),smoothstep(0.,.8,y))*.75; m.sss=.8; }
  else if(k==105) m.a=float3(.88,.26,.36); else if(k==127) m.a=float3(.10,.34,.72); else if(k==128) m.a=float3(.90,.84,.76);
  else if(k==106||k==114){ m.a=k==106?float3(.12,.36,.06):float3(.055,.24,.085); m.a*=.8+.4*n3(q*20.); }
  else if(k==107) m.a=float3(.95,.58,.04);
  else if(k==108||k==110){ m.a=k==108?float3(.94,.87,.84):float3(.90,.88,.86); m.sss=.8; m.e=k==108?float3(.10,.07,.05):float3(.04); }
  else if(k==111){ m.a=float3(.70,.115,.065); m.ro=.8; } else if(k==112) m.a=float3(.92,.78,.52);
  else if(k==113){ float y=clamp(q.y*.5+.5,0.,1.); m.a=0; float3 s=mix(float3(.55,.85,.88),float3(.20,.55,.80),y); if(q.x>5) s=float3(.12,.18,.42); m.a=s*.45; m.e=s*(q.x>5?.05:.42)*(1-.8*HELL); m.e=mix(m.e,float3(.7,.10,.02),HELL*.7); }
  else if(k==115) m.a=float3(.82,.80,.74); else if(k==125) m.a=float3(.88,.84,.76);
  else if(k==116){ m.a=float3(.022,.024,.032); m.ro=.3; } else if(k==117){ m.a=float3(.10,.13,.20); m.e=float3(.10,.16,.26)*(SCN==2?.45:2.2)*(1-.3*PFIRE); m.ro=.3; m.bump=.4; }
  else if(k==118) m.a=float3(.52,.58,.68); else if(k==129) m.a=float3(.24,.28,.36); else if(k==119){ m.a=float3(.84,.07,.035); m.e=float3(.25,.01,.0); } else if(k==120){ m.a=float3(.05,.40,.85); m.a=mix(m.a,float3(.88,.10,.03),PFIRE); m.e=m.a*.25; }
  else if(k==121) m.a=float3(.90,.87,.80); else if(k==122){ m.a=float3(.72,.36,.24); m.ro=.3; m.bump=.4; }
  else if(k==123){ m.a=mix(float3(.42,.175,.08),float3(.66,.075,.03),.45*PFIRE); m.sss=.55; m.bump=1.35; }
  else if(k==151||k==152){ float3 of=float3(.88,.33,.035),wh=float3(.90,.80,.62),bl=float3(.022,.016,.018); float3 a=float3(abs(q.x),q.yz); m.a=of; float w=0,b=0; if(k==151){ w=max(smoothstep(.29,.22,length(a-float3(.14,-.20,.46))),smoothstep(.02,-.05,q.y+.30)*step(0.,q.z)); w=max(w,smoothstep(.27,.22,length((a-float3(.24,.20,.40))*float3(1.,.85,.7)))); w=max(w,smoothstep(.20,.12,length(a-float3(.58,-.22,.12)))*.9);
      b=smoothstep(.30,.50,sin((q.y+.42*a.x)*30.+.6))*smoothstep(.27,.31,q.y+.10*a.x)*smoothstep(.34,.28,a.x); b=max(b,smoothstep(.15,.40,sin((q.y-.35*a.x)*25.))*smoothstep(.40,.45,a.x)*smoothstep(.26,.18,q.y)*step(-.42,q.y)); if(a.y>.42&&a.x>.33) b=max(b,smoothstep(.06,.0,abs(length(a.xy-float2(.43,.47))-.17)-.02)*step(q.z,-.06)); }
    else { w=smoothstep(-.80,-.90,q.y)*step(-1.15,q.y)*step(a.x,.26); b=smoothstep(.35,.55,sin(q.z*13.+1.6*sin(q.y*4.+a.x*3.)))*(1-w); if(q.z<-2.1) b=smoothstep(.0,.2,sin(q.y*15.)); if(q.y<-1.0) b=smoothstep(.45,.6,sin(q.y*26.)); }
    m.a=mix(mix(of,wh,w),bl,b); m.a*=.88+.24*n3(q*float3(40,12,40)); m.ro=.8; m.sp=.35; m.bump=1.5; m.sss=.4; }
  else if(k==153){ m.a=float3(.80,.20,.20); m.ro=.3; m.sp=1.; } else if(k==154) m.a=float3(.80,.42,.32); else if(k==156){ m.a=float3(.90,.40,.06); m.ro=.7; }
  else if(k==155){ float3 e=float3(abs(q.x),q.yz)-float3(.215,.15,.385); float sg=q.x<0?-1.:1.; e.x*=sg; UP x=u+PU+36; float3 g=normalize(float3(X(p.x*(SCN==7?1.:0.)+(p.y<1.8&&SCN==6?1.:0.)>.2?26:15),X(p.x*(SCN==7?1.:0.)+(p.y<1.8&&SCN==6?1.:0.)>.2?27:16),1.)); float dt=dot(normalize(e),g); m.a=mix(float3(.95,.80,.22),float3(.012),smoothstep(.945,.955,dt)); m.a=mix(m.a,float3(.90,.86,.74),smoothstep(.80,.78,dt)); m.bump=.25; m.ro=.3; m.sp=1.; }
  else if(k==157){ m.a=mix(float3(.13,.33,.045),float3(.25,.46,.07),n2(p.xz*2.1)); m.a*=.8+.4*n3(p*float3(26,8,26)); m.bump=2.2; m.ro=.85; m.sp=.25; }
  else if(k==158){ float y=clamp((p.y+2.)/14.,0.,1.); float3 s=mix(float3(.98,.80,.52),float3(.30,.72,.84),smoothstep(.10,.42,y)); s=mix(s,float3(.10,.42,.74),smoothstep(.4,1.,y)); float an=atan2(p.x,-p.z)*13.; s*=.86+.28*n3(float3(an*.7+1.4*n2(float2(an,p.y)*.4),p.y*1.9,1.)); m.a=0; m.e=s*.88; m.bump=1.2; }
  else if(k==159){ float ly=p.y*2.6+1.3*n2(p.xy*.9); m.a=mix(float3(.60,.25,.10),float3(.74,.40,.19),smoothstep(.35,.65,fract(ly))); m.a=mix(m.a,float3(.42,.15,.09),smoothstep(.86,.98,fract(ly*.5+.2))); m.a*=.82+.3*n3(p*3.); m.bump=1.8; m.ro=.85; m.sp=.3; }
  else if(k==160){ m.a=mix(float3(.17,.27,.05),float3(.30,.20,.06),n3(q*float3(20,5,20))); m.bump=1.6; } else if(k==161){ float an=atan2(q.x,q.z)*1.75; float2 g=float2(an,q.y*15.); g.x+=.5*fmod(floor(g.y)+20.,2.); float2 f=fract(g)-.5; float dd=length(f*float2(.9,.75)); m.a=mix(float3(.86,.022,.022),float3(.95,.72,.22),smoothstep(.15,.10,dd)); m.a=mix(m.a,float3(.90,.45,.25),.35*smoothstep(.10,.18,q.y)); m.ro=.28; m.sp=1.3; m.sss=.5; m.bump=.6; }
  else if(k==162){ m.a=float3(.085,.34,.05)*(.8+.4*n3(q*24.)); } else if(k==163) m.a=float3(.86,.82,.74); else if(k==164){ m.a=float3(.050,.045,.055); m.sp=.8; } else if(k==165) m.a=float3(.84,.36,.34); else if(k==166){ m.a=float3(.015); m.ro=.18; m.sp=1.5; }
  else if(k==167) m.a=float3(.92,.88,.76); else if(k==168) m.a=float3(.16,.015,.018); else if(k==169){ m.a=mix(float3(.86,.83,.74),float3(.62,.70,.80),step(.80,h21(float2(floor((q.y)/.075),3.)))); m.a*=.55+.45*smoothstep(.5,.36,abs(fract(q.y/.075)-.5)); m.ro=.85; m.bump=.7; }
  else if(k==170){ m.a=float3(.46,.20,.075)*(.7+.6*n3(q*float3(4,40,40))); m.ro=.45; } else if(k==171){ m.a=float3(.36,.27,.62)*(.9+.2*n3(p*2.3)); m.ro=.85; m.bump=.9; } else if(k==175){ m.a=float3(.92,.88,.78); float rr=length(q.xy); float an=atan2(q.y,q.x)*12./6.28318; if(rr>.36&&rr<.43&&abs(fract(an+.5)-.5)<.10) m.a=float3(.05); }
  else if(k==180){ m.a=float3(.90,.86,.78); float2 g=step(.5,fract(q.xy*6.)); m.a=mix(m.a,float3(.80,.06,.05),.5*(g.x+g.y)); m.ro=.8; } else if(k==181) m.a=float3(.82,.10,.06); else if(k==182){ m.a=float3(.035,.24,.36); m.ro=.4; } else if(k==183){ float y=clamp(q.y*.7+.5,0.,1.); float3 s=mix(float3(.95,.55,.28),float3(.30,.32,.62),y); m.a=s*.3; m.e=s*.42; }
  else if(k==184){ float w=n2(p.xz*1.1)*.5; float path=smoothstep(1.55,1.15,abs(p.x+.35*sin(p.z*.6))+w-.2); path=max(path,smoothstep(.9,.6,abs(p.z-1.0)+w-.2)); m.a=mix(mix(float3(.15,.36,.05),float3(.27,.47,.08),n2(p.xz*2.1)),float3(.74,.50,.27),path); m.a*=.85+.3*n3(p*float3(22,8,22)); m.bump=1.9; m.ro=.88; m.sp=.2; }
  else if(k==185){ m.a=float3(.80,.42,.26); m.a=mix(m.a,float3(.90,.25,.18),.6*smoothstep(.10,.03,length(float3(abs(q.x),q.yz)-float3(.115,-.06,.165)))); m.sss=.7; m.sp=.6; } else if(k==186) m.a=float3(.05,.03,.02); else if(k==187){ m.a=float3(.90,.74,.38); float2 g=q.xy*9.; if(length(fract(g)-.5)<.16) m.a=float3(.95,.92,.84); m.ro=.85; } else if(k==188) m.a=float3(.20,.45,.62);
  else if(k==189){ m.a=float3(.80,.62,.40)*(.9+.2*n3(p*2.3)); m.ro=.88; } else if(k==190){ m.a=float3(.44,.20,.08)*(.7+.6*n3(q*float3(4,40,40))); m.a*=mix(.45,1.,smoothstep(.0,.03,.5-abs(fract(q.x*2.2)-.5))); m.ro=.55; } else if(k==191){ m.a=float3(.90,.50,.55)*(.85+.3*n3(q*7.)); m.bump=2.4; m.sss=.5; } else if(k==192) m.a=float3(.90,.50,.05);
  else if(k==130){ float y=clamp(p.y/7.5,0.,1.); m.a=0; float3 s=mix(float3(.16,.13,.34),float3(.018,.030,.115),smoothstep(0.,.75,y)); s*=.82+.42*n3(float3(p.xy*float2(.8,2.4)+1.6*n2(p.xy*.5),1.)); if(MOONR>.01){ float d=length(p.xy-(MOONC.xy+(MOONC.xy-float2(0,1.6))*.13))-MOONR; s+=float3(.30,.34,.42)*.62*exp(-max(d,0.)*1.05)*(SCN==5?(.35+.65*AUX):1.); } m.e=s; m.a=s*.35; m.bump=1.4; }
  else if(k==131){ m.a=.9; m.e=float3(1.,.92,.68)*(.75+.5*sin(TIME*3.+p.x*9.)); } else if(k==132){ m.a=float3(.90,.84,.62); m.e=float3(1.,.93,.70)*(.62+.30*n3(q*2.2)); m.ro=.9; m.bump=1.4; m.sp=.1; }
  else if(k==133){ m.a=mix(float3(.045,.15,.085),float3(.09,.23,.10),n2(p.xz*2.4)); m.bump=2.2; m.ro=.9; m.sp=.2; } else if(k==134){ m.a=float3(.075,.09,.24); m.ro=.9; m.bump=1.6; } else if(k==135){ m.a=float3(.34,.22,.085)*(.7+.6*n3(q*float3(8,30,46))); m.bump=2.; m.ro=.9; }
  else if(k==136){ m.a=.5; m.e=float3(1.,.55,.16)*1.1; } else if(k==137){ float2 g=abs(fract(p.xz*float2(1.1,1.5)+float2(.5*fmod(floor(p.z*1.5)+40.,2.),0))-.5); m.a=float3(.20,.20,.27)*mix(1.,.45,smoothstep(.465,.485,max(g.x,g.y))); m.ro=.6; }
  else if(k==138){ int bi=int(floor((q.x+1.)/7.+.1)); float2 g=float2(fract(q.x/.40+.5),fract(q.y/.46)); float2 gi=float2(floor(q.x/.40+.5),floor(q.y/.46)); bool wi=abs(g.x-.5)<.27&&abs(g.y-.5)<.30&&q.z>.3; float on=step(.45,h21(gi+bi*3.7)); m.a=mix(float3(.10,.085,.21),float3(.17,.10,.22),h21(float2(bi,9.))); if(wi){ m.a=float3(.05,.06,.12); m.e=float3(1.,.60,.20)*.62*on; } m.bump=1.3; }
  else if(k==139){ m.a=float3(.36,.14,.05)*(.7+.6*n3(q*float3(5,50,50))); m.ro=.55; } else if(k==140){ m.a=float3(.035,.07,.075); m.ro=.4; } else if(k==141){ m.a=float3(.52,.31,.14); m.ro=.9; m.sp=.2; } else if(k==142){ m.a=float3(.26,.28,.42); m.e=float3(.05,.06,.10); m.ro=.9; m.sss=.7; }
  else if(k==143){ m.a=mix(float3(.30,.16,.075),float3(.38,.21,.10),step(.5,fract(p.x*1.15)))*(.75+.4*n3(p*float3(34,1,3))); m.a*=mix(.35,1.,smoothstep(.0,.03,.5-abs(fract(p.x*1.15*1.)-.5)+.0)); m.ro=.65; } else if(k==144){ m.a=float3(.52,.30,.13)*(.85+.3*n3(p*2.1)); m.bump=1.3; m.ro=.9; }
  else if(k==145){ float3 s=mix(float3(.10,.14,.36),float3(.03,.05,.17),clamp(q.y*.6+.5,0.,1.)); float2 g=floor(p.xy/.27); if(h21(g+1.7)>.62) s+=float3(1.,.92,.7)*smoothstep(.035,.018,length(p.xy-(g+.5+.5*(float2(h21(g),h21(g+5.))-.5))*.27)); m.a=0; m.e=s; } else if(k==146){ m.a=float3(.72,.66,.52); m.e=float3(.10,.13,.22)*.5; m.ro=.9; }
  else if(k==147){ m.a=float3(.27,.095,.035)*(.7+.6*n3(q*float3(5,40,40))); m.ro=.45; } else if(k==148){ m.a=float3(.78,.70,.52); } else if(k==149){ m.a=mix(float3(.30,.29,.10),float3(.46,.27,.10),step(.6,n2(floor(q.xz*7.)*3.1))); m.ro=.8; } else if(k==150) m.a=float3(.52,.36,.15);
  else if(k==193){ m.a=float3(.66,.47,.13)*(.8+.4*n3(q*float3(4,40,40))); m.a*=mix(.55,1.,smoothstep(.0,.03,abs(fract(q.x/.19)-.5)*.19)); m.ro=.4; }
  else if(k==196){ m.a=mix(float3(.80,.045,.030),float3(1.0,.42,.03),smoothstep(.75,1.35,q.y))*(.92+.16*n3(q*9.)); m.e=float3(.09,.012,.0); m.sss=.45; m.sp=.7; }
  else if(k==197){ m.a=float3(.93,.91,.86); m.ro=.3; m.bump=.25; }
  else if(k==198){ m.a=float3(.020,.012,.012); m.ro=.35; m.bump=.3; }
  else if(k==195){ m.a=float3(.88,.11,.20)*(.92+.16*n3(q*9.)); m.e=float3(.10,.005,.015); m.sss=.5; m.sp=.8; }
  else if(k==199){ m.a=float3(.95,.66,.16); m.ro=.22; m.sp=1.5; m.e=float3(.16,.09,.01); }
  else if(k==194){ float v=n3(q*3.1); m.a=mix(float3(.25,.26,.29),float3(.46,.45,.44),v)*(.82+.36*n3(q*17.)); m.a=mix(m.a,float3(.12,.12,.14),smoothstep(.70,.80,n3(q*13.+4.))*.6); m.a=mix(m.a,float3(.36,.30,.22),smoothstep(.55,.75,n3(q*2.1+9.))*.6); m.a=mix(m.a,float3(.17,.20,.08),smoothstep(.70,.82,n3(q*5.2+2.)+.10*q.y)*.55); m.bump=2.; m.ro=.85; m.sp=.3; m.sss=.05; }
  return m; }

// one copy of the scene code for every ray: the puppets are drawn in one loop, which keeps the compile short
__attribute__((noinline)) static H map(float3 p,UP u){ H h=sets(p,u); int np=SCN==2?0:((SCN==6||SCN==7)?1:((SCN==8||(SCN==3&&FOUR>.5&&FOUR<1.5))?4:2)); if((SCN==0||SCN==4)&&FOUR>.5) np=4; for(int i=0;i<np;i++){ float k=SIZE(i); float3 o=float3(u[PU+36*i],u[PU+36*i+1],u[PU+36*i+2]); H g=puppet(o+(p-o)/k,i,u); g.d*=k; h=mn(h,g); } if(SCN==3||SCN==8) baby(p,h,u); stone(p,h,u); zzz(p,h,u); hearts(p,h,u); temper(p,h,u); goldkey(p,h,u); goldcard(p,h,u); goldcoins(p,h,u); clothsack(p,h,u); halos(p,h,u); goldfacecoin(p,h,u); gourd(p,h,u); return h; }
static float3 nrm(float3 p,float e,UP u){ float2 k=float2(1,-1); return normalize(k.xyy*map(p+k.xyy*e,u).d+k.yyx*map(p+k.yyx*e,u).d+k.yxy*map(p+k.yxy*e,u).d+k.xxx*map(p+k.xxx*e,u).d); }
static float shadow(float3 o,float3 d,float mx,float k,UP u){ float r=1,t=.018+.05*h31(o*913.7+d); for(int i=0;i<34;i++){ float h=map(o+d*t,u).d; r=min(r,k*h/t); if(r<.01||t>mx) break; t+=clamp(h,.03,.35); } r=clamp(r,0.,1.); return r*r*(3-2*r); }
static float ao(float3 p,float3 n,UP u){ float s=0,w=1; for(int i=1;i<=4;i++){ float h=.045*i*i*.55+.015; s+=(h-map(p+n*h,u).d)*w; w*=.62; } return clamp(1-1.9*s,0.,1.); }

static float3 shade(float3 o,float3 d,UP u,float jit){
  float t=.05; H h; bool hit=false; for(int i=0;i<140;i++){ h=map(o+d*t,u); if(h.d<.0007*t+.0003){ hit=true; break; } t+=h.d*.92; if(t>(SCN==6?44.:(SCN>3?26.:16.))) break; }
  float3 bg=SCN==2?mix(float3(.055,.16,.15),float3(.13,.30,.27),clamp(d.y*1.6+.5,0.,1.)):float3(.3,.15,.08); if(SCN==2) bg=mix(bg,float3(.30,.03,.01),PFIRE*.8); if(SCN==6) bg=float3(.10,.42,.74)*.88; if(!hit&&t<15.&&h.d<.02) hit=true; if(!hit) return bg;
  float3 p=o+d*t; Mat m=mat(h,p,u); float3 n0=nrm(p,max(.0012,.0007*t),u),n=n0;
  { float e=.0035; float3 q=h.q; float b=clayH(q,SEED); float3 up=abs(n.y)<.9?float3(0,1,0):float3(1,0,0),a=normalize(cross(up,n)),c=cross(n,a); float ba=clayH(q+a*e,SEED)-b,bc=clayH(q+c*e,SEED)-b; float amt=.030*m.bump; n=normalize(n-(a*ba+c*bc)/e*amt); m.a*=.90+.20*b*.8; }
  float3 key=normalize(SCN==2?float3(-.45,.75,.85):float3(-.55,.95,.85)); float3 kc=mix(float3(1.,.91,.78)*1.95,float3(1.,.24,.08)*1.35,HELL); kc=mix(kc,float3(1.,.84,.62)*2.25,HEAV); if(SCN==2) kc=mix(kc,float3(1.,.35,.15)*1.8,PFIRE*.75);
  float3 nc=SCN==3?float3(.55,.70,1.05)*.95:float3(.55,.70,1.05)*1.30; kc=mix(kc,nc,NIGHT); if(SCN==3) key=normalize(mix(key,float3(.65,.9,.35),NIGHT)); if(SCN>3) key=normalize(float3(-.50,.85,.75));
  float a=ao(p,n0,u); float nl=dot(n,key); float sh=nl>-.35?shadow(p+n0*.012,key,5.,5.5,u):0.; float wr=max((nl+m.sss*.45)/(1+m.sss*.45),0.);
  float3 c=m.a*kc*wr*mix(float3(sh),pow(float3(sh),float3(.75,1.,1.1)),m.sss);
  float3 amT=mix(float3(.52,.60,.68),float3(.22,.04,.05),HELL),amB=mix(float3(.40,.26,.16),float3(.75,.16,.03),HELL); amT=mix(amT,float3(.80,.66,.62),HEAV); if(SCN==2) { amT=mix(float3(.45,.60,.66),float3(.4,.10,.07),PFIRE*.7); amB=mix(float3(.20,.28,.30),float3(.3,.05,.02),PFIRE); }
  amT=mix(amT,float3(.20,.28,.56),NIGHT); amB=mix(amB,float3(.13,.12,.26),NIGHT);
  c+=m.a*mix(amB,amT,.5+.5*n.y)*a*.62;
  if(LAMP>.01){ float3 v=LAMPP-p; float r2=dot(v,v); v/=sqrt(r2); float ls=1.; c+=m.a*float3(1.,.60,.24)*LAMP*max(dot(n,v)*.8+.2,0.)*ls/(.30+r2)*3.0*mix(.6,1.,a); }
  float3 fl=normalize(float3(.9,.25,.65)); c+=m.a*mix(mix(float3(.40,.46,.55),float3(.7,.10,.03),HELL),float3(.20,.26,.46),NIGHT)*max(dot(n,fl)*.7+.3,0.)*a*.42;                      // fill card
  float3 rm=normalize(float3(.55,.55,-.75)); c+=(m.a*.7+.05)*mix(mix(float3(1.,.86,.66),float3(1.6,.30,.05),HELL),float3(.75,.95,1.45)*1.25,NIGHT)*pow(1-max(dot(n,-d),0.),2.6)*max(dot(n,rm)*.6+.4,0.)*a*1.0;   // rim
  if(HELL>.01||(PFIRE>.01&&SCN==1)){ float3 lp=HELL>.01?float3(FLCX,.45,FLCZ+.75):u[PU]+float3(0,1.,.6); float3 v=lp-p; float r2=dot(v,v); c+=m.a*float3(1.9,.52,.08)*max(HELL,PFIRE*.35)*(.85+.15*sin(TIME*13.))*max(dot(n,v/sqrt(r2))*.75+.25,0.)/(.35+r2)*a*1.5; }
  if(GLOW>.01&&SCN==1){ UP q=u+PU; float3 lp=float3(q[0],q[1]+.55,q[2]+.55); float3 v=lp-p; float r2=dot(v,v); c+=m.a*float3(.45,.7,1.1)*GLOW*max(dot(n,v/sqrt(r2)),0.)/(.25+r2)*.35*a; }
  float3 hv=normalize(key-d); float g=mix(260.,9.,sqrt(m.ro)); c+=kc*sh*m.sp*.040*(g+8.)/12.*pow(max(dot(n,hv),0.),g)*max(nl,0.); float3 rr=reflect(d,n); float fr=pow(1-max(dot(n,-d),0.),5.); c+=(mix(amB,amT,clamp(rr.y*.8+.5,0.,1.))*.8+smoothstep(.80,.93,dot(rr,normalize(float3(-.6,.7,.55))))*kc*.6*(1-m.ro))*(.035+.35*fr*(1-m.ro))*m.sp*a*(m.ro<.2?2.6:1.);
  return c+m.e; }

kernel void trace(constant float* u [[buffer(0)]], device float4* acc [[buffer(1)]], constant uint4& A [[buffer(3)]], uint2 id [[thread_position_in_grid]]){
  uint2 px=uint2(id.x,id.y+A.z); float2 R=float2(A.xy); float s=float(A.w); float r1=h31(float3(px.x,px.y,s*7.+1.)),r2=h31(float3(px.y,px.x,s*13.+5.));
  float2 j=fract(float2(.5+s*.7548777,.5+s*.5698403)); float2 q=(2*(float2(px)+j)-R)/R.y; q.y=-q.y; q=rot(q,ROLL);
  float3 o=CAM,f=normalize(TGT-CAM),rt=normalize(cross(f,float3(0,1,0))); float3 up=cross(rt,f); float3 d=normalize(f*FOV+rt*q.x+up*q.y);
  if(APR>0){ float3 fp=o+d*(FOC/dot(d,f)); float a=6.2831*fract(r1+s*.618034),r=sqrt(fract(r2+s*.7548777))*APR; o+=rt*cos(a)*r+up*sin(a)*r; d=normalize(fp-o); }
  float3 c=shade(o,d,u,0); if(any(isnan(c))) c=0; acc[px.y*A.x+px.x]+=float4(min(c,8.),1); }
static float3 aces(float3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
kernel void resolve(constant float* u [[buffer(0)]], device float4* acc [[buffer(1)]], device uchar4* out [[buffer(2)]], constant uint4& A [[buffer(3)]], uint2 px [[thread_position_in_grid]]){
  int W=A.x,H=A.y; float3 c=acc[px.y*W+px.x].rgb/float(A.w); float3 b=0; float w=0; float sc=W/1080.; float ja=6.28*h21(float2(px));
  for(int i=0;i<24;i++){ float r=pow((i+.5)/24.,1.6)*90.*sc,a=i*2.39996+ja*.15; int2 q=int2(px)+int2(r*cos(a),r*sin(a)); if(q.x<0||q.y<0||q.x>=W||q.y>=H) continue; float3 v=acc[q.y*W+q.x].rgb/float(A.w); float g=1./(1+r*.05/sc); b+=max(v-1.1,0.)*g; w+=g; } c+=min(b/max(w,1e-3),3.)*.35;
  float2 v=(float2(px)/float2(W,H)-.5)*float2(1.,1.1); c*=1-.55*dot(v,v); c=aces(c*EXPO*.82); c=pow(c,1/2.2); c=mix(float3(dot(c,float3(.3,.59,.11))),c,1.16); c+=(h31(float3(float2(px),fract(TIME)*91.))-.5)*.014; out[px.y*W+px.x]=uchar4(uchar3(clamp(c,0.,1.)*255.+.5),255); }
