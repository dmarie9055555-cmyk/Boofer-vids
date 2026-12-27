import {THREE,scene,mat,chamfer,cbox,rng,lerp,clamp,ss,mx,Bag,Cyl,Sph,Cone,Tor,Tex,PI,C,V,Scatter} from './core.mjs';import {G,FR,n2} from './giant.mjs';
export const S={},P={};
export const MW={o:mat({grain:.32,gs:1.3,bump:1,rim:.5}),t:mat({grain:.36,gs:3,rim:.7,spec:.35,gloss:24}),w:mat({grain:.45,gs:4,rim:.5}),s:mat({grain:.24,gs:1.4,rim:.4}),v:mat({grain:.35,gs:1.4,veg:1,wind:.004,rim:.6}),l:mat({color:'#ffcf6a',unlit:1,emis:1,grain:0,rim:0,cast:0}),k:mat({color:'#3a1c34',unlit:1,grain:0,rim:0}),m:mat({grain:.12,gs:6,spec:.9,gloss:34,rim:.6}),c:mat({grain:.2,gs:14,fill:.7,rim:.7})};
export const lights=v=>{MW.l.emis=v};
const WL=['#f8e2bd','#f3bd8c','#ee9f86','#f7cf86','#f9ead0','#e8b7a4'],RF=['#17918b','#1f7f9e','#2aa38c','#176f86'],DR=['#d8453a','#17918b','#f2b33a','#3a5fb0'];
// a bent horn roof of glazed tiles
const horn=(b,M,r,h,c,bend=1)=>{const n=9;for(let i=0;i<n;i++){const t=i/n,k=1-t,x=bend*h*.34*t*t,rr=r*Math.pow(k,.8)+.05,r1=r*Math.pow(Math.max(.02,k-1.25/n),.8)+.03;b.add('t',Cyl(r1,rr,h/n*1.22,14),M.clone().multiply(mx(x,h*(t+.5/n),0,0,i*.2,-bend*.55*t)),C(c).multiplyScalar(.86+.16*(i%2)+t*.2))}b.add('m',Sph(.17,10,8),M.clone().multiply(mx(bend*h*.38,h*1.0,0)),'#ffd05a')};
export const house=(b,x,y,z,s,yaw,sd,o={})=>{const r=rng(sd*37+5),M=mx(x,y,z,0,yaw,0,s,s,s),A=(k,g,m,c)=>b.add(k,g,M.clone().multiply(m),c),wc=o.wc??WL[r()*6|0],w=5.0+r()*1.4,d=4.6+r()*.8,h=3.2+r()*.7,n=o.n??(1+(r()*2.4|0)),dc=DR[r()*4|0],rc=RF[r()*4|0];
 let y0=0,ww=w,dd=d,ox=0;for(let i=0;i<n;i++){const c=i?WL[r()*6|0]:wc,hh=i?2.5+r()*.6:h;A('o',chamfer(ww,hh,dd,.14),mx(ox,y0+hh/2,i?-.25:0),c);A('o',chamfer(ww+.28,.24,dd+.28,.06),mx(ox,y0+hh,i?-.25:0),C(c).multiplyScalar(1.1));const zf=dd/2+(i?-.25:0);
  const win=(X,Y,big)=>{A('w',chamfer(.95,1.15,.14,.03),mx(ox+X,Y,zf+.02),'#fff3da');A('w',Cyl(.47,.47,.14,14),mx(ox+X,Y+.55,zf+.02,PI/2),'#fff3da');A('l',chamfer(.7,.98,.1,.02),mx(ox+X,Y,zf+.07),'#fff');A('l',Cyl(.35,.35,.1,14),mx(ox+X,Y+.5,zf+.07,PI/2),'#fff');A('w',chamfer(.06,1.3,.08,.01),mx(ox+X,Y+.15,zf+.12),dc);A('w',chamfer(.72,.06,.08,.01),mx(ox+X,Y+.15,zf+.12),dc);if(big){A('w',chamfer(1.15,.2,.4,.04),mx(ox+X,Y-.68,zf+.2),dc);for(let k=0;k<4;k++)A('v',FR[k],mx(ox+X-.4+k*.27,Y-.5,zf+.25,0,k,0,.17,.17,.17),['#ff6f91','#3f9a6a','#ffd05a','#3f9a6a'][k])}};
  if(!i){A('w',chamfer(1.5,2.2,.2,.04),mx(-ww*.18,1.1,zf+.02),'#fff3da');A('w',chamfer(1.2,2.05,.16,.04),mx(-ww*.18,1.02,zf+.08),dc);A('m',Sph(.07,7,5),mx(-ww*.18+.42,1.05,zf+.2),'#ffd05a');A('s',chamfer(1.9,.18,1,.05),mx(-ww*.18,.09,zf+.45),'#dba884');win(ww*.26,1.75,1);if(r()<.7)for(let k=0;k<6;k++)A('c',chamfer(.34,.06,1.1,.02),mx(-ww*.18-.85+k*.34,2.62,zf+.5,.42),k%2?'#fff3da':dc)}else{win(-ww*.22,y0+1.35,r()<.5);win(ww*.22,y0+1.35,r()<.5)}
  for(const q of[-1,1])for(let k=-1;k<2;k+=2){A('w',chamfer(.12,1.1,.85,.03),mx(ox+q*ww/2,y0+1.7,k*dd*.24),'#fff3da');A('l',chamfer(.12,.9,.62,.02),mx(ox+q*(ww/2+.04),y0+1.7,k*dd*.24),'#fff')}
  y0+=hh;ox+=(r()-.5)*.7;ww*=.74;dd*=.76}
 if(!o.flat)horn(b,M.clone().multiply(mx(ox*.8,y0+.05,-.25)),ww*.62,3.2+r()*1.6,rc,r()<.5?1:-1);else A('o',chamfer(ww*.5,.5,dd*.5,.05),mx(0,y0+.2,0),wc)};
export const hT=(x,z)=>{const r=Math.hypot(x,z);return ss(56,120,r)*(9*n2(x*.02+3,z*.02)+5*n2(x*.05,z*.05+7))};
const terr=(x0,x1,z0,z1,nx,nz,h,col,m)=>{const g=new THREE.PlaneGeometry(1,1,nx,nz),p=g.attributes.position,c=new Float32Array(p.count*3),nn=g.attributes.normal,e=(x1-x0)/nx*.7;for(let i=0;i<p.count;i++){const x=lerp(x0,x1,p.getX(i)+.5),z=lerp(z0,z1,.5-p.getY(i)),y=h(x,z);p.setXYZ(i,x,y,z);const v=V(h(x-e,z)-h(x+e,z),2*e,h(x,z-e)-h(x,z+e)).normalize();nn.setXYZ(i,v.x,v.y,v.z);C(col(x,z,y,v.y)).toArray(c,i*3)}g.setAttribute('color',new THREE.BufferAttribute(c,3));return new THREE.Mesh(g,m)};
// the tower: helix(k) gives a step position
export const TW=[12,-13],TH=24,PL=2.4,TR=2.7;export const helix=k=>{const a=k*.21+.6,r=TR+.72;return[TW[0]+Math.sin(a)*r,PL+k*.31,TW[1]+Math.cos(a)*r,a]};export const TOP=PL+TH+.5;
export const ST={x:12,z0:-4.2,n:10,h:.24,d:.42};// grand stairs, going up towards -z
export const stairY=z=>clamp(Math.ceil((ST.z0-z)/ST.d)*ST.h,0,PL);
export function buildTown(){const g=S.T=G(scene),b=new Bag(),r=rng(12);
 g.add(terr(-200,200,-200,200,150,150,(x,z)=>hT(x,z)-.03,(x,z,y,ny)=>{const k=n2(x*.09,z*.09);return y>1?(k>.5?'#e8a878':'#e09a70'):k>.5?'#e8bd84':'#dfae76'},mat({grain:.4,gs:.8,bump:1,rim:.25})));
 // plaza: rings of pale slabs
 const T=[];for(let i=0;i<14;i++){const R=8.0+i*.92;const n=Math.round(2*PI*R/1.15);for(let j=0;j<n;j++){const a=j/n*2*PI+i*.37,k=.9+r()*.2,x=Math.sin(a)*R,z=Math.cos(a)*R;if(x>5.4&&z<-3.6)continue;T.push({x,y:.01+r()*.012,z,yaw:a,sx:1.06,sz:.84,c:[k*1.02,k*.98,k*.94]})}}for(let z=21;z<60;z+=.98)for(let i=-3;i<=3;i++){const k=.9+r()*.2;T.push({x:i*1.06+(Math.round(z/.98)%2?.5:0),y:.01+r()*.012,z,yaw:0,sx:.98,sz:.88,c:[k*1.02,k*.98,k*.94]})}
 g.add(new Scatter(chamfer(1,.05,1,.02),mat({color:'#eec38a',grain:.2,gs:3,rim:.35,cast:0}),T));
 // the sundial
 b.add('s',Cyl(7.2,7.5,.22,48),mx(0,.05,0),'#fbeccd');b.add('t',Cyl(6.7,6.7,.03,48),mx(0,.172,0),'#f7d79c');b.add('t',Cyl(5.6,5.6,.03,48),mx(0,.182,0),'#fbeccd');for(let i=0;i<12;i++){const a=i/12*2*PI;b.add('t',chamfer(i%3?.22:.42,.03,i%3?.7:1.0,.01),mx(Math.sin(a)*6.12,.196,Math.cos(a)*6.12,0,a,0),i%3?'#17918b':'#d8453a')}for(let i=0;i<16;i++){const a=(i+.5)/16*2*PI;b.add('t',new THREE.ConeGeometry(.3,1.5,3),mx(Math.sin(a)*2.6,.19,Math.cos(a)*2.6,PI/2,0,-a,1,1,.05).premultiply(mx(0,0,0)),i%2?'#f2b33a':'#ee9f86')}
 {const s=new THREE.Shape();s.moveTo(-1.6,0);s.lineTo(1.9,0);s.lineTo(1.1,5.4);s.quadraticCurveTo(.5,2.4,-1.6,0);const e=new THREE.ExtrudeGeometry(s,{depth:.3,bevelEnabled:true,bevelSize:.05,bevelThickness:.05,bevelSegments:1,curveSegments:10});P.gn=G(g);const q=new Bag();q.add('m',e,mx(0,.18,0,0,-PI/2,0).multiply(mx(0,0,-.15)),'#e8a93a');q.add('m',Sph(.36,14,10),mx(0,5.6,1.05),'#ffd97a');q.bake(MW,P.gn)}
 // houses
 let k=0;const put=(x,z,s=1,o={})=>{k++;house(b,x,hT(x,z),z,s,o.yaw??Math.atan2(-x,-z),o.sd??k,o)};
 for(const a of[-34,-62,-90,-118,-146,62,90,118,146]){const A=(180-a)*PI/180,R=20.5;const x=Math.sin(A)*R,z=Math.cos(A)*R;if(x>3&&z<-3)continue;put(x,z,1.05,{n:1+(k%2)})}
 put(-9,-19.5,1,{n:1});put(1.5,-21.5,1,{n:1});put(21,-2,1,{n:2});
 for(let i=0;i<20;i++){const A=(i+.5)/20*2*PI,x=Math.sin(A)*30,z=Math.cos(A)*30;if(Math.abs(x)<8&&z>0)continue;put(x,z,1+r()*.3,{n:z<-10?1+(i%2):undefined})}
 for(let i=0;i<28;i++){const A=(i+.3)/28*2*PI,x=Math.sin(A)*42,z=Math.cos(A)*42;if(Math.abs(x)<9&&z>0)continue;if(Math.abs(x+4)<12&&z<0)continue;put(x,z,1.05+r()*.35)}
 // plateau, stairs, tower
 b.add('o',chamfer(13,PL,12.6,.15),mx(12.4,PL/2,-14.7),'#f3bd8c');b.add('s',chamfer(13.4,.2,13,.05),mx(12.4,PL-.05,-14.7),'#fbeccd');for(let i=0;i<ST.n;i++)b.add('s',chamfer(5,ST.h*(i+1),ST.d*1.02,.03),mx(ST.x,ST.h*(i+1)/2,ST.z0-ST.d*(i+.5)),i%2?'#fbeccd':'#f5dfb8');for(const s of[-1,1]){b.add('o',chamfer(.6,1.2,4.6,.08),mx(ST.x+s*2.8,1.0,-6.2,-.52+.0),'#ee9f86');b.add('o',chamfer(.9,1.5,.9,.08),mx(ST.x+s*2.8,.75,-3.7),'#ee9f86');b.add('l',Sph(.32,12,9),mx(ST.x+s*2.8,1.8,-3.7),'#fff')}
 b.add('o',Cyl(TR-.12,TR+.1,TH,30),mx(TW[0],PL+TH/2,TW[1]),'#f9ead0');for(let i=0;i<7;i++)b.add('o',Cyl(TR+.06,TR+.06,.3,30),mx(TW[0],PL+1.6+i*3.4,TW[1]),i%2?'#d8453a':'#17918b');for(let i=0;i<72;i++){const[x,y,z,a]=helix(i);b.add('s',chamfer(1.5,.2,.86,.04),mx(x,y-.1,z,0,a+PI/2,0),i%2?'#fbeccd':'#f3d2a0');if(i%3===0)b.add('w',Cyl(.05,.05,.9,6),mx(TW[0]+Math.sin(a)*(TR+1.4),y+.4,TW[1]+Math.cos(a)*(TR+1.4)),'#d8453a')}
 b.add('s',Cyl(4.6,3.0,.9,32),mx(TW[0],PL+TH,TW[1]),'#f3bd8c');b.add('c',Cyl(4.7,4.7,.16,32),mx(TW[0],TOP-.06,TW[1]),'#d99c74');
 // the white wall on top, facing the way Milo stands
 const wl=P.wall=[TW[0]+2.4,TOP,TW[1]-1.9];b.add('c',chamfer(4.4,3.6,.4,.08),mx(wl[0],wl[1]+1.8,wl[2],0,-.75,0),'#fdf1da');b.add('t',chamfer(4.8,.3,.8,.06),mx(wl[0],wl[1]+3.7,wl[2],0,-.75,0),'#17918b');for(let i=0;i<18;i++){const a=i/18*2*PI;const x=Math.sin(a)*4.45,z=Math.cos(a)*4.45;if(x*.7-z*.7>2.2||(z>2.4&&Math.abs(x)<2.6))continue;b.add('w',Cyl(.09,.12,.9,8),mx(TW[0]+x,TOP+.45,TW[1]+z),'#d8453a');b.add('m',Sph(.13,8,6),mx(TW[0]+x,TOP+.95,TW[1]+z),'#ffd05a')}
 // flags on strings and round lamps
 const str=(a,c,n=18)=>{for(let i=0;i<=n;i++){const t=i/n,x=lerp(a[0],c[0],t),z=lerp(a[2],c[2],t),y=lerp(a[1],c[1],t)-Math.sin(t*PI)*1.6;b.add('w',Sph(.04,4,3),mx(x,y,z),'#5a3040');if(i%2)b.add('c',new THREE.ConeGeometry(.26,.62,3),mx(x,y-.34,z,PI,0,0,1,1,.12),['#d8453a','#17918b','#f2b33a','#fff3da','#3a5fb0'][i%5])}};str([-17,6.6,-8],[-14,6.6,12]);str([15,6.6,10],[17.5,6.8,-2]);str([-14,6.6,12],[-3.5,5.6,24]);str([14,6.6,12],[3.5,5.6,24]);
 P.lampP=[];for(let i=0;i<10;i++){const a=(i+.5)/10*2*PI,x=Math.sin(a)*13.6,z=Math.cos(a)*13.6;if(x>5&&z<-2)continue;b.add('w',Cyl(.09,.14,3,8),mx(x,1.5,z),'#176f86');b.add('w',Tor(.42,.05,6,16),mx(x,3.35,z),'#176f86');b.add('l',Sph(.32,14,10),mx(x,3.35,z),'#fff');P.lampP.push([x,3.35,z])}
 // umbrella pines and pots
 const veg=new Bag(),pine=(x,z,s)=>{const y=hT(x,z);veg.add('w',Cyl(.14*s,.24*s,4.4*s,8),mx(x,y+2.2*s,z,.05,0,.06),'#8a4a3a');for(let i=0;i<4;i++){const a=i*1.6;veg.add('v',FR[i%4],mx(x+Math.cos(a)*1.0*s*(i>0),y+(4.6+.25*i)*s,z+Math.sin(a)*1.0*s*(i>0),0,i,0,1.7*s,.55*s,1.7*s),['#2f8a72','#3f9c7c','#287a68','#4fae88'][i])}};
 for(const[x,z,s]of[[-13.5,-11.5,1],[-12.5,15.5,1.1],[13,15,1],[16.5,4.5,.9],[-16,2,.8],[5.4,-15.8,.8]])pine(x,z,s);for(let i=0;i<60;i++){const a=r()*6.283,R=52+r()*70,x=Math.sin(a)*R,z=Math.cos(a)*R;if(Math.abs(x)<9&&z>0)continue;pine(x,z,1.2+r())}
 for(let i=0;i<22;i++){const a=(i+.5)/22*2*PI,x=Math.sin(a)*16.4,z=Math.cos(a)*16.4;if(x>4&&z<-2||(Math.abs(x)<4.5&&z>0))continue;veg.add('o',Cyl(.34,.24,.6,10),mx(x,.3,z),['#d8453a','#3a5fb0','#f2b33a'][i%3]);veg.add('v',FR[i%4],mx(x,.85,z,0,i,0,.42,.42,.42),i%3?'#3f9c7c':'#ff7f9a')}
 veg.bake(MW,g,50);
 // far sandstone arches
 for(let i=0;i<16;i++){const a=i/16*6.283+r()*.25,R=170+r()*30,x=Math.sin(a)*R,z=Math.cos(a)*R,h=14+r()*24;for(let j=0;j<5;j++)b.add('s',Cyl(6+r()*7,8+r()*7,h/5*1.1,9),mx(x,h/5*(j+.5)+4,z,0,i+j*.3,0),['#d9805a','#e0916a','#cf7452'][j%3])}
 b.bake(MW,g,40)}
// ---- Milo's bedroom. back wall at z=-2.6 is the picture wall
export const ZW=-2.6,BY=.62;
export function buildRoom(){const g=S.R=G(scene),b=new Bag();for(let i=0;i<14;i++)b.add('w',chamfer(.62,.12,7,.02),mx(-4.03+i*.62,-.06,.5),i%2?'#c98654':'#bd7a4a');b.add('c',chamfer(9.4,4.6,.3,.05),mx(0,2.2,ZW-.15),'#fbe0ae');for(const s of[-1,1])b.add('c',chamfer(.3,4.6,7.4,.05),mx(s*4.3,2.2,.8),'#f4c48a');b.add('w',chamfer(9.2,.26,.1,.02),mx(0,.13,ZW+.05),'#17918b');b.add('c',chamfer(9.4,.3,7.6,.05),mx(0,4.6,.8),'#f3d6a6');
 // rug
 b.add('c',Cyl(1.9,1.9,.05,30),mx(1.7,.03,.9),'#d8453a');b.add('c',Cyl(1.5,1.5,.055,30),mx(1.7,.032,.9),'#f0d4a0');b.add('c',Cyl(1.1,1.1,.06,30),mx(1.7,.034,.9),'#17918b');
 // shelf with things, on the left wall and corner
 b.add('w',chamfer(1.5,.1,.45,.02),mx(-3.2,2.5,ZW+.3),'#8a4a3a');for(let i=0;i<6;i++)b.add('c',chamfer(.14,.4+.1*(i%3),.3,.02),mx(-3.7+i*.17,2.78,ZW+.3,0,0,i===5?-.25:0),['#d8453a','#17918b','#f2b33a','#3a5fb0','#ff8fa8','#fff0d0'][i]);b.add('m',Sph(.2,14,10),mx(-2.65,2.76,ZW+.3),'#e8a93a');
 // round window on the right wall side
 b.add('w',Tor(.72,.1,8,28),mx(3.25,2.6,ZW+.03),'#d8453a');b.add('k',Cyl(.68,.68,.06,28),mx(3.25,2.6,ZW+.0,PI/2),'#5a2a5e');b.add('w',chamfer(.07,1.36,.06,.01),mx(3.25,2.6,ZW+.06),'#d8453a');b.add('w',chamfer(1.36,.07,.06,.01),mx(3.25,2.6,ZW+.06),'#d8453a');
 // desk and trash side
 b.add('w',chamfer(1.5,.12,.8,.03),mx(3.3,1.0,-1.9),'#8a4a3a');for(const s of[-1,1])b.add('w',chamfer(.1,1,.7,.02),mx(3.3+s*.65,.5,-1.9),'#8a4a3a');b.add('c',chamfer(.5,.08,.4,.02),mx(3.1,1.1,-1.8,0,.3,0),'#3a5fb0');b.add('c',chamfer(.45,.07,.36,.02),mx(3.12,1.18,-1.8,0,.05,0),'#f2b33a');b.bake(MW,g);
 // bed: head to the left, seen from the side
 const q=P.bed=G(g,-1.3,0,-1.35),k=new Bag();k.add('w',chamfer(3.3,.34,1.75,.06),mx(0,.32,0),'#17918b');k.add('w',chamfer(.18,1.5,1.85,.07),mx(-1.68,.75,0),'#17918b');k.add('w',chamfer(.18,.85,1.85,.07),mx(1.68,.42,0),'#17918b');for(const x of[-1,1])for(const z of[-1,1])k.add('m',Sph(.12,8,6),mx(x*1.68,x<0?1.55:.9,z*.8),'#ffd05a');k.add('c',chamfer(3.15,.3,1.62,.12),mx(0,.55,0),'#fff6e6');k.add('c',chamfer(.75,.24,1.2,.11),mx(-1.2,.78,0,0,0,.16),'#ffb0b8');k.bake(MW,q);
 P.blanket=G(q);const bb=new Bag();bb.add('c',chamfer(1.9,.22,1.84,.09),mx(.62,.70,0),'#d8453a');for(let i=0;i<5;i++)bb.add('c',chamfer(.14,.235,1.86,.03),mx(-.1+i*.38,.70,0),'#ffd97a');bb.add('c',chamfer(1.9,.5,.1,.04),mx(.62,.48,.9),'#d8453a');bb.bake(MW,P.blanket);g.visible=false}
