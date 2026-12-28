// a desert town upholstered like armchairs: tufted velvet houses, a quilted street, red cliffs all round
import {THREE,scene,mat,chamfer,cbox,rng,lerp,clamp,mx,Bag,Cyl,Sph,Cone,Tor,Tex,PI,C,V,Scatter} from './core.mjs';import {G,FR,n2} from './giant.mjs';
export const S={},P={};
export const MW={o:mat({grain:.16,gs:2,rim:.5,fill:.15}),v:mat({grain:.30,gs:9,rim:1.5,fill:.22}),w:mat({grain:.35,gs:5,rim:.5,fill:.15}),f:mat({grain:.35,gs:1.4,veg:1,wind:.004,rim:.6}),l:mat({color:'#ffd98a',unlit:1,emis:.35,grain:0,rim:0,cast:0}),m:mat({grain:.08,gs:6,spec:.9,gloss:34,rim:.8,fill:.3}),c:mat({grain:.18,gs:14,fill:.55,rim:.6}),r:mat({grain:.34,gs:.20,rim:.35,fill:.1}),y:mat({color:'#9fd8e0',unlit:1,emis:.05,grain:0,rim:0,cast:0}),k:mat({color:'#24181c',unlit:1,grain:0,rim:0})};
const BR='#e6b040',CRM='#fff0d6';export const COL=['#177f86','#e39a1c','#7c2f74','#2f56a8','#d8453a','#f0dcb8'];
// tufted panel: diamonds and buttons on a w x h face, looking along +z
export const tuft=(A,w,h,z,c,cut=()=>false,s=1.0)=>{const nx=Math.round(w/s),ny=Math.round(h/s),dx=w/nx,dy=h/ny,L=C(c).multiplyScalar(1.08);for(let j=0;j<=ny*2;j++)for(let i=0;i<=nx;i++){const x=-w/2+(i+(j%2?.5:0))*dx,y=j*dy/2;if(x>w/2+.01)continue;if(x>-w/2+.2&&x<w/2-.2&&y>.2&&y<h-.2&&!cut(x,y))A('v',cbox(dx*.70,dy*.70,.44,.20,4),mx(x,y,z,0,0,PI/4),L);const bx=x+dx/2;if(bx<w/2-.1&&y>.1&&y<h-.1&&!cut(bx,y))A('m',Sph(.085,8,6),mx(bx,y,z+.12,0,0,0,1,1,.6),BR)}};
// one armchair house, front towards +z. s = 1: about 7 wide, 9 high
export const HTOP=8.75;
export const chair=(b,x,y,z,s,yaw,c,o={})=>{const M=mx(x,y,z,0,yaw,0,s,s,s),A=(k,g,m,col)=>b.add(k,g,M.clone().multiply(m),col),dk=C(c).multiplyScalar(.70);
 for(const q of[-1,1])for(const u of[-1,1])A('w',Cyl(.24,.13,.7,12),mx(q*2.9,.3,u*1.9),'#5a3222');
 A('v',cbox(5.0,2.7,4.6,.45,5),mx(0,1.95,.1),c);A('v',cbox(4.9,.85,4.9,.38,5),mx(0,3.35,.25),C(c).lerp(C(CRM),.22));
 for(const q of[-1,1]){A('v',cbox(1.35,3.5,5.0,.5,5),mx(q*2.95,2.35,.2),c);A('v',Cyl(.86,.86,5.2,24),mx(q*3.05,4.05,.2,PI/2),c);A('v',Cyl(.62,.62,.12,22),mx(q*3.05,4.05,2.84,PI/2),dk);A('m',Tor(.70,.07,8,24),mx(q*3.05,4.05,2.84),BR);A('m',Sph(.13,10,8),mx(q*3.05,4.05,2.92),BR)}
 A('v',cbox(6.3,5.6,1.7,.75,6),mx(0,5.9,-1.75),c);A('v',cbox(6.7,.9,1.9,.42,5),mx(0,8.25,-1.75),dk);
 const win=(X,Y)=>Math.abs(X)<1.25&&Y>1.0&&Y<3.6;tuft((k,g,m,col)=>A(k,g,mx(0,3.9,-.92).multiply(m),col),5.4,4.0,0,c,win,1.05);
 A('w',cbox(2.0,2.3,.22,.1),mx(0,6.15,-.80),CRM);A('l',cbox(1.6,1.9,.1,.06),mx(0,6.15,-.70),'#fff');A('w',cbox(.12,1.9,.08,.02),mx(0,6.15,-.64),CRM);A('w',cbox(1.6,.12,.08,.02),mx(0,6.15,-.64),CRM);
 // front door in the seat
 A('w',cbox(1.75,2.35,.25,.12),mx(0,1.55,2.36),CRM);A('w',cbox(1.35,2.05,.2,.08),mx(0,1.42,2.44),o.door??dk);A('m',Sph(.09,8,6),mx(.42,1.4,2.58),BR);for(let i=0;i<14;i++)A('m',Sph(.055,6,5),mx(-2.35+i*.36,.78,2.42),BR);
 for(let i=0;i<30;i++)A('c',cbox(.12,.36,.06,.02),mx(-3.4+i*.235,.62,2.72),i%2?BR:CRM)};
const pom=(b,x,z,s,i)=>{b.add('w',Cyl(.11*s,.15*s,2.2*s,8),mx(x,1.0*s,z),'#6a4030');b.add('c',cbox(.52*s,.95*s,.52*s,.2*s,4),mx(x,.75*s,z,0,i),['#f0dcb8','#e39a1c','#2f56a8'][i%3]);for(const h of[.5,1.0])b.add('c',Tor(.29*s,.035*s,6,16),mx(x,h*s,z,PI/2),'#7c2f74');for(let k=0;k<7;k++){const a=k*2.4,r=k?.42*s:0;b.add('f',FR[k%4],mx(x+Math.cos(a)*r,(2.45+.24*(k%3))*s,z+Math.sin(a)*r,k,i,0,.62*s,.58*s,.62*s),['#b8a83a','#cdb848','#a4983a'][k%3])}};
const lamp=(b,x,z)=>{b.add('m',Cyl(.06,.09,3.4,10),mx(x,1.7,z),'#4a2a4a');b.add('c',cbox(.42,1.3,.42,.17,4),mx(x,.8,z),'#f0dcb8');b.add('c',Tor(.24,.035,6,16),mx(x,.8,z,PI/2),'#d8453a');b.add('l',Sph(.26,14,10),mx(x,3.6,z),'#fff');b.add('m',Cyl(.05,.34,.22,14),mx(x,3.88,z),'#4a2a4a')};
// quilted ground
const quilt=(g,x0,x1,z0,z1,s,cols,sd,skip)=>{const r=rng(sd),L=[],B=[];for(let z=z0;z<z1;z+=s)for(let x=x0;x<x1;x+=s){if(skip?.(x,z))continue;const i=Math.round((x-x0)/s),j=Math.round((z-z0)/s),c=C(cols[(i+j)%2]).multiplyScalar(.92+r()*.14);L.push({x,y:-.17,z,c:[c.r,c.g,c.b],sx:1,sz:1});B.push({x:x+s/2,y:-.075,z:z+s/2})}g.add(new Scatter(cbox(s*1.0,.36,s*1.0,.17,4),mat({color:'#fff',grain:.22,gs:7,rim:.5,fill:.10}),L));g.add(new Scatter(Sph(.075,8,6),mat({color:BR,spec:.8,gloss:30,grain:0}),B))};
export const HOUSES=[[-10.2,-7,1.0,PI/2-.62,0],[10.4,-6.5,1.05,-(PI/2-.62),1],[-10.4,3.2,1.05,PI/2-.5,2],[10.2,4,1.0,-(PI/2-.5),3],[-10.2,13.6,1.0,PI/2-.45,4],[10.4,14.4,1.06,-(PI/2-.45),0],[-10.4,24,1.05,PI/2-.4,1],[10.2,24.8,1.0,-(PI/2-.4),2]];
const butte=(b,x,z,w,h,sd,o={})=>{const r=rng(sd*13+3),cs=['#b8482c','#c95a34','#a63e2a','#d87242','#b34a30','#e08a52'];let y=o.y??-3;const n=7;for(let i=0;i<n;i++){const k=i/(n-1),hh=h/n*1.04,ww=w*(1.34-.42*Math.sqrt(k))*(.93+.14*r());for(let j=0;j<3;j++){const a=j*2.1+sd;b.add('r',Cyl(ww*.40*(.92+.1*r()),ww*.44,hh,9),mx(x+Math.cos(a)*ww*.16,y+hh/2,z+Math.sin(a)*ww*.13,0,r()*3,0),C(cs[(i+sd)%6]).multiplyScalar(.93+.1*r()))}y+=hh*.98}for(let i=0;i<9;i++){const a=r()*6.28,R=w*(.62+.2*r());b.add('r',FR[i%4],mx(x+Math.cos(a)*R,(o.y??-3)+1.5,z+Math.sin(a)*R,i,i,0,w*.10,w*.08,w*.10),cs[i%6])}};
export function buildDesert(){const g=S.D=G(scene),b=new Bag(),r=rng(8);
 const fl=new THREE.Mesh(new THREE.CircleGeometry(900,60),mat({color:'#b06a4c',grain:.34,gs:.10,rim:0,cast:0}));fl.rotation.x=-PI/2;fl.position.y=-.55;g.add(fl);
 for(const[x,z,w,h,s]of[[-92,-150,44,74,0],[88,-170,50,92,1],[-190,-230,70,120,2],[185,-240,76,108,3],[34,-330,64,130,4],[-60,-360,80,104,5],[-120,-40,40,58,6],[125,-50,44,66,7],[-140,70,50,60,8],[140,80,48,70,9],[60,190,60,64,10],[-60,200,66,80,11],[-280,-60,70,90,12],[290,-90,74,104,13]])butte(b,x,z,w,h,s);
 for(let i=0;i<120;i++){const a=r()*6.283,R=46+r()*110,s=.5+r()*2.2;b.add('r',FR[i%4],mx(Math.cos(a)*R,-.4,Math.sin(a)*R,i,i,0,s,s*.7,s),['#b8482c','#c95a34','#a63e2a'][i%3])}
 for(let i=0;i<90;i++){const a=r()*6.283,R=42+r()*70,s=.5+r()*.8;for(let k=0;k<3;k++)b.add('f',FR[(i+k)%4],mx(Math.cos(a)*R+k*.5*s,.0,Math.sin(a)*R+(k%2)*.4,k,i,0,s*.8,s*.55,s*.8),['#a89a48','#8f8a44','#c0a850'][i%3])}
 b.bake(MW,g,120)}
export function buildTown(){const g=S.T=G(scene),b=new Bag(),r=rng(12);
 quilt(g,-34,34,-20,40,1.45,['#c98f6a','#9c5644'],5);
 HOUSES.forEach(([x,z,s,yaw,c])=>chair(b,x,0,z,s,yaw,COL[c],{door:COL[(c+4)%6]}));
 // second row, seen over the roofs
 for(let i=0;i<8;i++){const q=i%2?1:-1;chair(b,q*(22+r()*3),0,-10+(i>>1)*13+r()*3,1.15+r()*.25,-q*(PI/2-.3),COL[(i*2+1)%6])}
 // gate at the desert end: two giant bolsters and a pennant line
 for(const q of[-1,1]){b.add('v',Cyl(1.0,1.0,8.4,26),mx(q*8.2,4.0,-19),COL[4]);for(const h of[.6,3.2,5.8,8.0])b.add('m',Tor(1.0,.12,8,26),mx(q*8.2,h,-19,PI/2),BR);b.add('m',Sph(.75,16,12),mx(q*8.2,8.8,-19),BR);b.add('v',cbox(8,2.6,1.2,.5,5),mx(q*13,1.1,-19),COL[5]);b.add('v',cbox(9,2.6,1.2,.5,5),mx(q*22,1.1,-19),COL[3])}
 for(let i=0;i<8;i++){const s=i%2?1:-1,z=[-11.5,-1.2,8.8,19][i>>1];lamp(b,s*5.7,z)}for(let i=0;i<10;i++){const s=i%2?1:-1,z=[-14,-2.2,8.2,18.6,29.5][i>>1];pom(b,s*7.0,z,1.0+r()*.25,i)}
 // piles of cushions along the pavement
 for(let i=0;i<14;i++){const s=i%2?1:-1,z=-9+(i>>1)*5.2+r();for(let k=0;k<3;k++)b.add('c',cbox(1.15,.36,.85,.17,4),mx(s*(5.6+r()*.5),.18+k*.32,z+(r()-.5)*.3,(r()-.5)*.1,r()*3,(r()-.5)*.1),COL[(i+k*2)%6])}
 // cushion bunting across the street
 for(const z of[-5,11]){const b=new Bag();for(let i=0;i<=20;i++){const u=i/20,x=lerp(-7.6,7.6,u),y=7.6-1.7*Math.sin(u*PI);b.add('c',cbox(.78,.05,.04,.01),mx(x,y+.02,z,0,0,-Math.cos(u*PI)*.33),CRM);if(i%2)b.add('c',cbox(.6,.6,.24,.11,4),mx(x,y-.36,z,0,0,PI/4),COL[(i>>1)%6])}const e=G(g);b.bake(MW,e);(P.bunt??=[]).push(e)}
 b.bake(MW,g,34);
 // the hall with forty stairs (only for the mayor)
 const h=P.hall=G(g),q=new Bag();for(let i=0;i<40;i++)q.add('v',cbox(9,.30,.62,.08,3),mx(0,.05+i*.26,-6-i*.42),i%2?'#7c2f74':'#6a2664');for(let i=0;i<40;i++)q.add('v',cbox(3.2,.32,.66,.08,3),mx(0,.075+i*.26,-5.99-i*.42),'#e39a1c');for(const s of[-1,1])for(let i=0;i<14;i++)q.add('c',cbox(.9,.9,1.5,.35,4),mx(s*4.7,.5+i*.78,-6-i*1.26,.55),i%2?COL[0]:CRM);
 q.add('v',cbox(12,12,8,1.2),mx(0,4.0,-27),'#5a2050');chair(q,0,10.2,-26.5,1.55,0,COL[4]);q.bake(MW,h);h.visible=false;
 // ramps
 const ramp=(w,l,hh,c)=>{const e=new THREE.Group(),bb=new Bag(),a=Math.atan2(hh,l),L=Math.hypot(hh,l);bb.add('w',cbox(w,.12,L,.03),mx(0,hh/2,0,a),c);for(const s of[-1,1]){bb.add('w',cbox(.12,hh,.12,.03),mx(s*(w/2-.1),hh/2,-l/2+.1),'#8a5232');bb.add('w',cbox(.12,hh*.55,.12,.03),mx(s*(w/2-.1),hh*.27,0),'#8a5232')}for(let i=0;i<Math.round(L/.45);i++)bb.add('w',cbox(w+.03,.03,.06,.01),mx(0,hh/2+.07*Math.cos(a)+(i*.45-L/2+.2)*-Math.sin(a),(i*.45-L/2+.2)*Math.cos(a)+.07*Math.sin(a),a),'#9a5c34');bb.bake(MW,e);e.visible=false;g.add(e);return e};P.r1=ramp(1.9,2.6,1.1,'#dca25c');P.r2=ramp(2.6,6.4,3.9,'#dca25c');
 // bench
 const bn=P.bench=G(g),bq=new Bag();bq.add('v',cbox(3.0,.42,1.05,.18,5),mx(0,.55,0),COL[0]);bq.add('v',cbox(3.1,1.25,.36,.17,5),mx(0,1.15,-.52),COL[0]);tuft((k,gg,m,c)=>bq.add(k,gg,mx(0,.72,-.36).multiply(m).multiply(mx(0,0,0,0,0,0,1,1,.35)),c),2.8,.95,0,COL[0],()=>false,.48);for(const s of[-1,1]){bq.add('v',Cyl(.2,.2,1.1,16),mx(s*1.52,1.0,0,PI/2),COL[0]);bq.add('v',cbox(.3,.7,1.0,.1),mx(s*1.52,.6,0),COL[0]);for(const u of[-1,1])bq.add('w',Cyl(.07,.05,.34,8),mx(s*1.3,.17,u*.36),'#5a3222')}bq.bake(MW,bn);bn.visible=false;
 // bakery stall and a cafe table
 const ov=P.oven=G(g),ob=new Bag();ob.add('v',cbox(3.4,1.05,1.2,.2,4),mx(0,.52,0),COL[1]);ob.add('w',cbox(3.6,.12,1.35,.04),mx(0,1.09,0),CRM);for(const s of[-1,1])ob.add('w',cbox(.12,2.9,.12,.03),mx(s*1.7,1.45,-.5),CRM);for(let i=0;i<8;i++)ob.add('v',cbox(.47,.16,1.7,.07),mx(-1.65+i*.47,2.95,.05,.22),i%2?CRM:COL[4]);for(let i=0;i<5;i++)ob.add('c',Sph(.2,12,9),mx(-1.4+i*.3,1.28,-.3,0,0,0,1.3,.8,.9),'#d8904a');ob.bake(MW,ov);ov.visible=false;
 const tb=P.table=G(g),t2=new Bag();t2.add('v',Cyl(.72,.72,.16,28),mx(0,.92,0),CRM);t2.add('m',Cyl(.06,.06,.9,10),mx(0,.45,0),'#4a2a4a');t2.add('v',Cyl(.4,.46,.12,20),mx(0,.05,0),COL[4]);t2.bake(MW,tb);tb.visible=false}
// loose cushions, drawn from a list
export const CUSH=new Scatter(cbox(1.15,.42,.9,.20,5),mat({color:'#fff',grain:.18,gs:12,fill:.55,rim:.7}),[{x:0,y:0,z:0}]);scene.add(CUSH);
