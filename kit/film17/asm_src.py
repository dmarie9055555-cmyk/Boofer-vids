import re
s=open('/home/claude/film6/town.mjs').read()
i=s.index('export const ALLG=')
s=s[:i]+"""export const PACK=P(a=>{a(caps(.5,.5),0,.62,0,'#d9a05a',0,0,PI/2);a(Tor(.5,.05,8,24),-.2,.62,0,'#8a4f4a',0,PI/2);a(Tor(.5,.05,8,24),.25,.62,0,'#8a4f4a',0,PI/2);a(Cyl(.04,.05,2.6,8),0,1.4,.1,'#8a5640',0,0,.5)});
export const EMPTY=P(a=>{a(bx(.5,.06,.46,.02),0,.48,0,'#c98a4e');a(bx(.5,.6,.06,.02),0,.85,-.21,'#c98a4e');for(const x of[-.2,.2])for(const z of[-.18,.18])a(Cyl(.025,.03,.46,8),x,.24,z,'#8a5640');a(caps(.1,.14),0,.62,.02,'#d8a0c0');a(Sph(.085,14,10),0,.8,.02,'#d8a0c0');for(const s of[-1,1])a(Sph(.035,8,6),s*.07,.87,.02,'#c07fa8')});
export const BIG=grp();const bigT=tx(1024,480,()=>{});{BIG.add(M3(cbox(2.5,1.24,.05,.03),ink('#1f2336',{keep:1})));BIG.add(at(M3(new THREE.PlaneGeometry(2.4,1.12),pic(bigT)),0,0,.04))}let bn=-1;export const bigNum=n=>{if(n===bn)return;bn=n;const g=bigT.g;g.fillStyle='#1f2336';g.fillRect(0,0,1024,480);g.fillStyle='#ffe08a';g.textAlign='center';g.textBaseline='middle';g.font='214px Lilita One';g.fillText(n.toLocaleString('en-US'),512,250);bigT.dirty=true};
"""+s[i:].replace('PRINT,CONE','PRINT,PACK,EMPTY,BIG,CONE')
open('/home/claude/film6/town.mjs','w').write(s)
f=open('/home/claude/film6/film.mjs').read()
f=f.replace("'/home/claude/vg/words.json'","'/home/claude/long/vg/words2.json'").replace("import * as S from './set.mjs';","import * as S from './set.mjs';import * as W_ from './town.mjs';").replace("wd('10',19)","wd('ten',19)")
f=f.replace('const ring=(x,y,z,t','const ringNow=(x,y,z,t');f=f.replace('E[128]=1-ss(d-.2,d-.04,t)','');head,tail=f.split('const END=',1);head=re.sub(r'(?<![A-Za-z])ring\(','ringNow(',head)
flag="""
const FL=(()=>{const p=new THREE.PlaneGeometry(2.1,1.3,16,8),t=new Tex(512,320,(g,A,H)=>{g.fillStyle='#5f8fc0';g.fillRect(0,0,A,H);for(let i=0;i<8;i++)for(let j=0;j<5;j++){if((i+j)%2)continue;g.fillStyle=['#fff0d6','#ff9ab0','#ffd166'][(i+j*2)%3];g.fillRect(i*64,j*64,64,64)}});const m=M3(p,ink('#ffffff',{map:t,dbl:1,keep:1}));scene.add(m);m.visible=false;m.b=Float32Array.from(p.attributes.position.array);return m})();const FLAG=(x,y,z,k,t)=>{FL.visible=true;const a=FL.geometry.attributes.position;for(let i=0;i<a.count;i++){const X=FL.b[i*3],Y=FL.b[i*3+1];a.setXYZ(i,X,Y-.3-.12*Math.cos(X*1.4),.12*Math.sin(X*4+t*8+Y*2))}FL.geometry.computeVertexNormals();FL.geometry.dirty=true;FL.position.set(x,y-.15,z)};
"""
end="""
const END=WD.at(-1)[0]+3.4;SH.forEach((s,i)=>s.d=(SH[i+1]?.t??END)-s.t);
{let p=-1;SH.forEach((s,i)=>{if(s.d<.2||s.t<p)console.error('BAD ORDER',i,s.t,s.d);p=s.t})}
const T8=wd('eight'),T9=wd('nine'),T10=wd('ten',T9);const HBK=[HB.position.clone(),HB.rotation.clone()];
const pose=f=>{F=f;T=f/30;const i=SH.findLastIndex(s=>s.t<=T+1e-6),s=SH[Math.max(0,i)],t=T-s.t;ni=0;for(const c of ALL){c.show(false);c.root.rotation.set(0,0,0)}hero.hs=1;bare(false);for(const g of[FEATHER,...PIL,PG,CHR,CHS,EYE,SKIN,...ZIG,...FB,...PAP,...RING,...TOE,...NOTE,...PLW,...DRUM,...CYM,TUBA,SOCK,HUD,HP,FL,...TEAR,mon.root,...W_.PROPS,...W_.ALLG,W_.SKY,W_.SUN,W_.CLOUDS])g.visible=false;W_.BABY.forEach(b=>b.root.visible=false);W_.HAND.children.forEach(c=>c.visible=true);W_.HAMMER.scale.setScalar(1);W_.SHOE.scale.setScalar(1);mon.ear.forEach(e=>e.visible=true);mitts(false);libV(true);PIL.forEach(p=>p.scale.setScalar(1));EYE.position.set(0,4.8,-28.2);EYE.rotation.set(0,0,0);SKIN.position.set(0,4.4,-37.4);IR.visible=true;S.BOARD.visible=true;S.OUT.visible=true;S.CASE.visible=true;S.CASE.rotation.order='YXZ';lean(0);S.BOARD.rotation.z=0;S.CH.rotation.x=.012*Math.sin(T*.9);S.LAMP.forEach((l,i)=>l.rotation.set(.012*Math.sin(T*1.1+i),0,.012*Math.cos(T*.9+i)));lightsOff(0);{const n=T<T8?7:T<T9-.1?8:T<T10-.1?9:10;S.count(n,n,1)};E[128]=1;clock(T,F);HQ=null;s.fn(t,t/s.d,s.d,p=>wd(p,s.t-.1)-s.t);after();for(const c of ALL)if(c.root.visible)c.skin();N.flushSpr();frame()};
"""
rest=tail[tail.index('const[a,b,o]=process.argv'):]
rest=rest.replace("start();if(a==='mid')","start();if(a==='shots'){for(const i of b.split(',').map(Number)){const q=x=>Math.ceil((x-1e-6)*30),f0=q(SH[i].t),f1=i+1<SH.length?q(SH[i+1].t):Math.ceil(END*30);openOut(`ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -threads 1 -c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv420p ${o}/s${String(i).padStart(3,'0')}.mp4`);for(let f=f0;f<f1;f++)pose(f);closeOut();console.log(i,f0,f1)}}else if(a==='mid')")
rest=rest.replace("snap(`out/i${i}.ppm`)","snap(`${process.env.OUTD??'/home/claude/long/out'}/i${i}.ppm`)")
parts=[open('/home/claude/film6/shots%d.js'%i).read() for i in(1,2,3)]
open('/home/claude/film6/long.mjs','w').write(head+flag+'\n'.join(parts)+end+rest)
