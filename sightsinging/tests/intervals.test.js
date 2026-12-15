'use strict';
const assert=require('node:assert/strict'), C=require('../core');
const ids=C.intervals.map(i=>i[0]).join(',');
const base={key:'C',octave:3,offset:0,intervalSpan:12,intervalUp:ids,intervalDown:ids,mode:'major',solfege:'movable'};
let state=12345;const random=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/2**32);
for(const key of ['C','F#','Bb'])for(const octave of [2,3,4,5])for(const offset of [-1200,0,31,1200])for(const [id,,semis,steps] of C.intervals)for(const dir of [1,-1]){
 const s={...base,key,octave,offset,intervalUp:dir===1?id:'',intervalDown:dir===-1?id:''};
 const q=C.generateInterval(s,random),{lo,hi}=C.intervalRange(s);
 assert.equal(q.id,id);assert.equal(q.dir,dir);assert.equal(q.second.midi-q.first.midi,dir*semis);assert.equal(q.second.dia-q.first.dia,dir*steps);
 for(const n of [q.first,q.second]){assert.ok(n.midi>=lo&&n.midi<=hi);assert.ok(n.f>=55-1e-8&&n.f<=1500+1e-8);assert.ok(Math.abs(n.a)<=2);}
 assert.ok(Math.abs(C.cents(q.second.f,q.first.f)-dir*semis*100)<1e-8);assert.equal(C.intervalSolfege(q,q.first,'movable'),'Do');
}
const octaveOnly={...base,intervalUp:'P8',intervalDown:''};const q=C.generateInterval(octaveOnly,random);assert.equal(C.generateInterval(octaveOnly,random,q).id,'P8');assert.equal(q.first.midi,48);assert.equal(q.second.midi,60);assert.equal(C.intervalSolfege(q,q.second,'movable'),'Do');
const s={...base,intervalUp:'M3',intervalDown:'m3'};let last=null;for(let i=0;i<200;i++){const q=C.generateInterval(s,random,last);assert.ok(q.dir===1&&q.id==='M3'||q.dir===-1&&q.id==='m3');if(last)assert.ok(q.first.midi!==last.first.midi||q.id!==last.id||q.dir!==last.dir);last=q;}
assert.throws(()=>C.generateInterval({...base,intervalUp:'',intervalDown:''}),/Select at least one/);
assert.equal(C.solfege({...base,key:'D'},C.note({...base,key:'D'},0)),'Do');assert.equal(C.solfege({...base,key:'D',solfege:'fixed'},C.note({...base,key:'D'},0)),'Re');assert.equal(C.solfege({...base,mode:'minor'},C.note({...base,mode:'minor'},2)),'Mi♭');
console.log('PASS: all 24 directed intervals across keys, registers and custom tuning; correct written interval size, range, frequency, selection, repeat avoidance and solfège.');
