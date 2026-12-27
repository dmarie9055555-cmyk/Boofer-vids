import {E,V,C,camera} from './core.mjs';import {inkOn} from './ink.mjs';import * as N from './giant.mjs';
export const set=(i,a)=>E.set(a,i);let T=0,F=0;export const clock=(t,f)=>{T=t;F=f;E[15]=E[16]=t};
export const env=(o={})=>{const l=V(...(o.sun??[-.45,.8,.55])).normalize(),h=c=>{const q=C(c);return[q.r,q.g,q.b]};set(19,[l.x,l.y,l.z,l.x,l.y,l.z]);set(25,h(o.lit??'#fff4e4'));set(28,[.3,.3,.4,.2,.2,.3]);set(34,h(o.sky??'#8fc3ea'));set(37,h(o.sky2??'#e8efe6'));set(40,[0,0,0]);set(43,[.3,.3,.5]);E[46]=0;E[52]=0;E[53]=0;E[60]=0;E[61]=0;E[62]=0;E[63]=0;set(111,[1,o.sat??1.05,0,0,0,1,1,1,o.vig??.2,o.focus??4,o.dof??0,0,.12,0,0,1,1,1,1.2,.014]);E[131]=F%997;set(132,[0,o.zoom??0,0,0,0,0,0]);set(72,[0,0,0]);for(let j=0;j<4;j++)set(83+j*7,[0,0,0,0,0,0,1]);E[17]=1;inkOn(o)};
export const sh=(e,x,y,z)=>{E[65]=e;set(66,[x,y,z])};
const nn=(t,s)=>N.n2(t,s*7.3)*2-1;
export const cam=(p,q,f=40,roll=0,sk=0,near=.05)=>{const d=Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2]),k=d*.0022+sk*d*.02;camera.position.set(p[0]+nn(T,1)*k,p[1]+nn(T*1.2,2)*k,p[2]);camera.target.set(q[0]+nn(T*(sk?18:1.1),3)*k,q[1]+nn(T*(sk?21:1),4)*k,q[2]);const g=camera.target.clone().sub(camera.position).normalize();camera.up.set(0,1,0).applyAxisAngle(g,roll);camera.fov=f;camera.near=near};
export{N};
