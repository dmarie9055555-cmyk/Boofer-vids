globalThis.window=globalThis;globalThis.self=globalThis;globalThis.document={createElementNS:()=>({addEventListener(){},removeEventListener(){},set src(v){}})};
const N='/home/claude/film4/nm/node_modules/three/';const THREE=await import(N+'build/three.module.js');const{FBXLoader}=await import(N+'examples/jsm/loaders/FBXLoader.js');import fs from 'fs';
const out={};let rest=null;
for(const f of['UAL1_Standard','UAL2_Standard']){const b=fs.readFileSync(`/home/claude/dl/hc/com.humanoid.clips/Models/${f}.fbx`);const g=new FBXLoader().parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),'');g.updateMatrixWorld(true);
 if(!rest){rest={};g.traverse(o=>{if(o.isBone||o.name)rest[o.name]={p:o.position.toArray(),q:o.quaternion.toArray(),s:o.scale.toArray(),par:o.parent?.name}})}
 for(const a of g.animations){const tr={};for(const t of a.tracks){const i=t.name.lastIndexOf('.');tr[t.name.slice(0,i)]??={};tr[t.name.slice(0,i)][t.name.slice(i+1)]={t:Array.from(t.times),v:Array.from(t.values)}}out[a.name.replace(/^.*\|/,'')]={d:a.duration,tr}}}
fs.writeFileSync('clips.json',JSON.stringify({rest,clips:out}));console.log(Object.entries(out).map(([k,v])=>k+':'+v.d.toFixed(1)).join(' '));console.log(Object.keys(rest).slice(0,12),rest.pelvis,rest.root,rest.spine_01,rest.upperarm_l);console.log(Object.keys(out.Walk_Loop?.tr??Object.values(out)[0].tr).length)
