// boofer-studio moves: reusable acting and camera motion. All are pure functions of time, so any frame can be drawn alone.
import {PI,clamp,lerp,ss,back} from './core.mjs';
const S=Math.sin,C=Math.cos;
// anticipation (dips below 0), move, about 15% overshoot, settle at 1
export const pop=(t,d=.45)=>{const x=t/d;if(x<=0)return 0;if(x<.25)return-.14*S(x/.25*PI/2);if(x>=1.6)return 1;const y=(x-.25)/1.35;return lerp(-.14,1,1-Math.pow(1-clamp(y*1.9),3))+.17*S(clamp((y-.35)/.65)*PI)*(y>.35?1-y*.4:0)};
// [head, body] amounts 0..1: head snaps first, body about 5 frames later
export const react=(t,delay=.22)=>[ss(delay,delay+.1,t),back(delay+.16,delay+.42,t)];
export const lag=(i,max=.35)=>((i*.618034)%1)*max; // spread bystanders
export const drift=(T,a=.02,s=0)=>a*S(T*1.7+s)+a*.5*S(T*2.9+s*2); // moving hold, never a dead freeze
// dance: c is a Char already placed with show(); call after it. Two beats per bar step.
export const dance=(c,T,style='bounce',bpm=124,amp=1)=>{const b=T*bpm/60+(c.sp.ph??0)*.03,p=b*PI,hit=Math.pow(Math.abs(C(p)),3),side=Math.floor(b)%2?1:-1,k=ss(0,.45,b%1),sw=lerp(-side,side,k);
 const hips=(d,x=0)=>{c.J.hips.position.y=.68-d;for(const[s,l]of[[1,'L'],[-1,'R']]){c.r('leg'+l,-d*2.6,0,s*.06+x).r('knee'+l,d*5.2).r('foot'+l,-d*2.6)}};
 if(style==='bounce'){hips(.09*hit*amp);c.r('torso',.06*hit,sw*.22*amp,-sw*.07).r('head',-.1*hit,-sw*.15,sw*.1);for(const[s,l]of[[1,'L'],[-1,'R']])c.r('arm'+l,-1.1-.5*s*sw*amp,0,s*.35).r('elb'+l,-1.5+.3*hit)}
 else if(style==='robot'){const q=Math.floor(b*2)%4,e=back(0,.35,(b*2)%1);hips(.03);const A=[[0,-1.5],[-1.5,-1.5],[-1.5,0],[0,0]],a=A[(q+3)%4],z=A[q];c.r('armL',lerp(a[0],z[0],e),0,.12).r('elbL',lerp(a[1],z[1],e)).r('armR',lerp(a[1],z[1],e),0,-.12).r('elbR',lerp(a[0],z[0],e)).r('head',0,lerp([.5,0,-.5,0][(q+3)%4],[.5,0,-.5,0][q],e)).r('torso',0,lerp([-.25,0,.25,0][(q+3)%4],[-.25,0,.25,0][q],e))}
 else if(style==='wave'){hips(.04+.03*hit);for(const[s,l]of[[1,'L'],[-1,'R']])c.r('arm'+l,0,0,s*(1.45+.4*S(p+(s>0?0:PI)))).r('elb'+l,0,0,s*.75*S(p-1+(s>0?0:PI))).r('hand'+l,0,0,s*.7*S(p-1.8));c.r('torso',0,0,.12*S(p)).r('head',0,0,-.16*S(p-.5))}
 else if(style==='stomp'){const u=Math.max(0,S(p*1)),L=side>0?'L':'R',O=side>0?'R':'L';hips(.05*hit);c.r('leg'+L,-1.25*u*amp).r('knee'+L,1.5*u*amp).r('arm'+O,-2.5*u,0,O==='L'?.2:-.2).r('elb'+O,-.5).r('arm'+L,-.4,0,L==='L'?.5:-.5).r('elb'+L,-1.4).r('torso',.1*hit,side*.12*u).r('head',.12*hit)}
 else{hips(.05*hit);c.root.rotation.y+=2*PI*ss(0,1,(b/4)%1);for(const[s,l]of[[1,'L'],[-1,'R']])c.r('arm'+l,0,0,s*(1.1+.35*hit)).r('elb'+l,0,0,s*.3);c.r('head',-.08)}
 return c};
// camera helpers: p = position, q = target, both [x,y,z]. Each returns {p,q}
const mix=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
export const push=(p,q,u,amt=.28)=>({p:mix(p,q,amt*ss(0,1,u)),q});
export const reveal=(p,q,u,times=2.5)=>({p:mix(q,p,lerp(1,times,1-Math.pow(1-clamp(u),3))),q});
export const crash=(p,q,t,amt=.45,at=0)=>({p:mix(p,q,amt*back(at,at+.13,t)),q});
export const orbit=(p,q,u,deg=35)=>{const a=(ss(0,1,u)-.5)*deg*PI/180,x=p[0]-q[0],z=p[2]-q[2];return{p:[q[0]+x*C(a)+z*S(a),p[1],q[2]-x*S(a)+z*C(a)],q}};
export const whip=(p,q0,q1,t,d=.27)=>({p,q:mix(q0,q1,ss(0,d,t))});
export const shake=(t,k=.8)=>t<0?0:k*Math.exp(-t*7); // give this to SK
