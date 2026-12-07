'use strict';
const assert=require('node:assert/strict'), C=require('../core.js');
const base={key:'C',octave:3,mode:'major',low:0,high:4,count:12,leap:2,accidentals:0,startTonic:true,endTonic:true,repeats:false,offset:0};
assert.deepEqual([0,1,2,3,4].map(d=>C.note(base,d).name),['C3','D3','E3','F3','G3']);
assert.equal(C.note(base,-1).name,'B2');assert.equal(C.note(base,7).name,'C4');assert.equal(C.note({...base,key:'F',mode:'minor'},2).name,'A♭3');assert.equal(C.note(base,{d:1,shift:1}).name,'D♯3');
assert.equal(C.signature({...base,key:'G'}).F,1);assert.equal(C.signature({...base,key:'A',mode:'harmonic'}).G,0);assert.equal(C.note({...base,key:'A',mode:'harmonic'},6).a,1);
assert.ok(Math.abs(C.note({...base,offset:100},0).f-C.hz(49))<1e-8);
let generated=0;for(const low of [-3,0,1])for(const high of [2,4,8])for(const count of [4,5,12,64])for(const leap of [1,2,4])for(const repeats of [true,false])for(let i=0;i<5;i++){const s={...base,low,high,count,leap,repeats,startTonic:low<=0,endTonic:low<=0};let reachable=new Set(s.startTonic?[0]:Array.from({length:high-low+1},(_,j)=>low+j));for(let j=1;j<count;j++){let next=new Set();for(const a of reachable)for(let d=low;d<=high;d++)if(Math.abs(a-d)<=leap&&(repeats||a!==d))next.add(d);reachable=next;}if(s.endTonic&&!reachable.has(0)){assert.throws(()=>C.generate(s),/no possible/);continue;}const n=C.generate(s);assert.equal(n.length,count);if(s.startTonic)assert.equal(n[0],0);if(s.endTonic)assert.equal(n.at(-1),0);assert.ok(n.every(d=>d>=low&&d<=high));assert.ok(n.slice(1).every((d,i)=>Math.abs(d-n[i])<=leap&&(repeats||d!==n[i])));generated++;}
assert.throws(()=>C.generate({...base,low:0,high:1,count:4,leap:1}),/no possible/);
let detected=0;for(const rate of [44100,48000])for(const f of [60,82.4,110,146.8,196,220,261.63,329.63,392,440,523.25,880,1200])for(const harmonic of [false,true]){const raw=Float32Array.from({length:8192},(_,i)=>{const a=2*Math.PI*f*i/rate;return harmonic?.06*Math.sin(a)+.11*Math.sin(2*a)+.035*Math.sin(3*a):.12*Math.sin(a);});const r=C.detect(raw,rate);assert.ok(r.pitch,`no pitch ${f} ${rate}`);assert.ok(Math.abs(C.cents(r.pitch.frequency,f))<12,`pitch ${f}: ${r.pitch.frequency}`);detected++;}
assert.equal(C.detect(new Float32Array(8192),48000).pitch,null);let seed=42;const noise=Float32Array.from({length:8192},()=>{seed=(1664525*seed+1013904223)>>>0;return (seed/2**32-.5)*.2;});assert.equal(C.detect(noise,48000).pitch,null);
const h=new C.Hold();for(let i=0;i<=15;i++)assert.equal(h.update(i*50,true),i*50);assert.equal(h.ms,750);h.update(800,false);assert.equal(h.ms,0);assert.equal(h.update(850,true),0);assert.equal(h.update(900,true),50);assert.equal(h.update(1200,true),0);h.reset();h.update(0,true,100);h.update(50,true,100);h.update(100,false,100);h.update(150,true,100);assert.equal(h.ms,50);h.update(200,true,100);assert.equal(h.ms,100);h.update(250,false,100);h.update(300,false,100);h.update(350,false,100);assert.equal(h.ms,0);
console.log(`PASS: ${generated} melodies; ${detected} synthetic fundamental/harmonic signals; silence, noise, scale spelling, custom tuning, strict hold and dropout grace.`);

const chromatic=C.generate({...base,accidentals:100,repeats:true,count:16});
assert.equal(chromatic.length,16);
assert.ok(chromatic.some(n=>typeof n==='object'&&n.shift!==0));
assert.ok(chromatic.every(n=>Math.abs(C.note(base,n).a)<=1));

const pcm=new C.PCMWindow(5);assert.equal(pcm.ready,false);pcm.push(Float32Array.of(1,2));assert.equal(pcm.ready,false);pcm.push(Float32Array.of(3,4,5));assert.equal(pcm.ready,true);assert.deepEqual([...pcm.data],[1,2,3,4,5]);pcm.push(Float32Array.of(6,7));assert.deepEqual([...pcm.data],[3,4,5,6,7]);pcm.push(Float32Array.of(8,9,10,11,12,13));assert.deepEqual([...pcm.data],[9,10,11,12,13]);assert.equal(pcm.sequence,4);console.log('PASS: rolling PCM input window.');
