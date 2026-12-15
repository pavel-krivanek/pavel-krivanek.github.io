/* Pitch detector adapted from supplied Pitch & Drone PWA. */
(function(g){
"use strict";
const MIN_FREQUENCY=55, MAX_FREQUENCY=1500;
function downsampleAndHighPass(input, sampleRate) {
  // Reduce the computation needed for YIN. An averaging filter helps prevent
  // strong higher harmonics from aliasing into the downsampled signal.
  const factor = Math.max(1, Math.floor(sampleRate / 12000));
  const rate = sampleRate / factor;
  const output = new Float32Array(Math.floor(input.length / factor));
  const r = Math.exp(-2 * Math.PI * 25 / rate);
  let previousInput = 0, previousOutput = 0;
  for (let i = 0, p = 0; i < output.length; i++) {
    let sum = 0;
    for (let k = 0; k < factor; k++) sum += input[p++];
    const x = sum / factor;
    const y = x - previousInput + r * previousOutput;
    output[i] = y;
    previousInput = x;
    previousOutput = y;
  }
  return { samples: output, rate };
}

// YIN: estimates the fundamental period using a cumulative-mean-normalized
// difference function. More reliable for instruments with strong harmonics
// than identifying the tallest FFT peak.
function yinFrame(samples, start, rate, windowSize, minLag, maxLag) {
  const length = windowSize - maxLag;
  let energy = 0;
  for (let i = 0; i < windowSize; i++) {
    const v = samples[start + i];
    energy += v * v;
  }
  const rms = Math.sqrt(energy / windowSize);
  if (rms < 0.0025) return null;

  const differences = new Float64Array(maxLag + 1);
  for (let lag = 1; lag <= maxLag; lag++) {
    let difference = 0;
    for (let i = 0; i < length; i++) {
      const delta = samples[start + i] - samples[start + i + lag];
      difference += delta * delta;
    }
    differences[lag] = difference;
  }

  const normalized = new Float64Array(maxLag + 1);
  let cumulative = 0;
  normalized[0] = 1;
  for (let lag = 1; lag <= maxLag; lag++) {
    cumulative += differences[lag];
    normalized[lag] = cumulative > 1e-20 ? differences[lag] * lag / cumulative : 1;
  }

  const threshold = 0.14;
  let bestLag = -1;
  for (let lag = minLag; lag < maxLag; lag++) {
    if (normalized[lag] < threshold) {
      while (lag + 1 <= maxLag && normalized[lag + 1] < normalized[lag]) lag++;
      bestLag = lag;
      break;
    }
  }
  if (bestLag === -1) {
    let lowest = Infinity;
    for (let lag = minLag; lag <= maxLag; lag++) {
      if (normalized[lag] < lowest) {
        lowest = normalized[lag];
        bestLag = lag;
      }
    }
    if (lowest > 0.22) return null;
  }
  const confidence = 1 - normalized[bestLag];
  if (confidence < 0.78) return null;

  // Three-point parabolic interpolation gives sub-sample period resolution.
  let refinedLag = bestLag;
  if (bestLag > 1 && bestLag < maxLag) {
    const a = normalized[bestLag - 1];
    const b = normalized[bestLag];
    const c = normalized[bestLag + 1];
    const denominator = a - 2 * b + c;
    if (Math.abs(denominator) > 1e-12) {
      refinedLag += Math.max(-1, Math.min(1, 0.5 * (a - c) / denominator));
    }
  }
  const frequency = rate / refinedLag;
  if (frequency < MIN_FREQUENCY || frequency > MAX_FREQUENCY) return null;
  return { frequency, confidence };
}


const modes={major:[0,2,4,5,7,9,11],minor:[0,2,3,5,7,8,10],harmonic:[0,2,3,5,7,8,11],dorian:[0,2,3,5,7,9,10],mixolydian:[0,2,4,5,7,9,10]};
const letters='CDEFGAB', natural=[0,2,4,5,7,9,11], mod=(n,m)=>((n%m)+m)%m;
const hz=m=>440*2**((m-69)/12), midi=f=>69+12*Math.log2(f/440), cents=(f,t)=>1200*Math.log2(f/t);
const spell=a=>a===0?'':a===1?'♯':a===-1?'♭':a===2?'𝄪':a===-2?'𝄫':(a>0?'♯':'♭').repeat(Math.abs(a));
function tonic(key,oct){const l=letters.indexOf(key[0]), a=key.includes('#')?1:key.includes('b')?-1:0;return {dia:oct*7+l,midi:12*(oct+1)+natural[l]+a};}
function note(s,input){const item=typeof input==='number'?{d:input,shift:0}:(input||{}), d=Number(item.d??item.degree??0), shift=Number(item.shift??item.alt??0);const t=tonic(s.key,s.octave), dia=t.dia+d, oct=Math.floor(dia/7), l=mod(dia,7), baseMidi=t.midi+12*Math.floor(d/7)+modes[s.mode][mod(d,7)], m=baseMidi+shift, a=m-(12*(oct+1)+natural[l]);return {d,shift,dia,midi:m,a,letter:letters[l],oct,name:letters[l]+spell(a)+oct,f:hz(m)*2**(s.offset/1200)};}
function signature(s){const o={};for(let d=0;d<7;d++){const n=note({...s,mode:s.mode==='harmonic'?'minor':s.mode},d);o[n.letter]=n.a;}return o;}
function generate(s,random=Math.random){
 const degrees=Array.from({length:s.high-s.low+1},(_,i)=>s.low+i),memo=new Map();
 const allowed=(a,b)=>Math.abs(a-b)<=s.leap&&(s.repeats||a!==b);
 function viable(p,remaining){if(remaining===0)return !s.endTonic||p===0;const k=p+':'+remaining;if(memo.has(k))return memo.get(k);const ok=degrees.some(d=>allowed(p,d)&&viable(d,remaining-1));memo.set(k,ok);return ok;}
 const starts=(s.startTonic?[0]:degrees).filter(d=>viable(d,s.count-1));if(!starts.length)throw Error('Range, length and interval settings leave no possible melody.');
 const out=[starts[Math.floor(random()*starts.length)]];
 for(let i=1;i<s.count;i++){const p=out.at(-1),opts=degrees.filter(d=>allowed(p,d)&&viable(d,s.count-1-i)).map(d=>{const diff=Math.abs(d-p);return [d,(diff===0?.35:diff===1?4:diff===2?1.8:.6)*(d===0?1.18:1)];});let r=random()*opts.reduce((a,b)=>a+b[1],0),next=opts.at(-1)[0];for(const [d,w] of opts){r-=w;if(r<0){next=d;break;}}out.push(next);}const chance=Math.max(0,Math.min(100,Number(s.accidentals)||0))/100;if(!chance)return out;return out.map((d,i)=>{if((s.startTonic&&i===0)||(s.endTonic&&i===out.length-1&&d===0)||random()>=chance)return d;const shifts=[-1,1].filter(shift=>{const n=note(s,{d,shift});return Math.abs(n.a)<=1&&n.f>=MIN_FREQUENCY&&n.f<=MAX_FREQUENCY;});if(!shifts.length)return d;return {d,shift:shifts[Math.floor(random()*shifts.length)]};});
}
// Chromatic intervals, spelled by their diatonic size (tritone = augmented fourth).
const intervals=[['m2','Minor second',1,1],['M2','Major second',2,1],['m3','Minor third',3,2],['M3','Major third',4,2],['P4','Perfect fourth',5,3],['TT','Tritone (aug. fourth)',6,3],['P5','Perfect fifth',7,4],['m6','Minor sixth',8,5],['M6','Major sixth',9,5],['m7','Minor seventh',10,6],['M7','Major seventh',11,6],['P8','Octave',12,7]];
const fixedSyllables=['Do','Re','Mi','Fa','Sol','La','Ti'];
function solfege(s,n){if(s.solfege==='fixed')return fixedSyllables[letters.indexOf(n.letter)]+spell(n.a);const t=tonic(s.key,s.octave),d=mod(n.dia-t.dia,7),pitch=mod(n.midi-t.midi,12),delta=mod(pitch-natural[d]+6,12)-6;return fixedSyllables[d]+spell(delta);}
function spelledNote(m,dia,offset=0){const oct=Math.floor(dia/7),l=mod(dia,7),a=m-(12*(oct+1)+natural[l]);return {dia,midi:m,a,letter:letters[l],oct,name:letters[l]+spell(a)+oct,f:hz(m)*2**(offset/1200)};}
function intervalRange(s){const base=tonic(s.key,s.octave).midi,min=Math.ceil(midi(55)-s.offset/100),max=Math.floor(midi(1500)-s.offset/100),span=Math.min(s.intervalSpan,max-min),lo=Math.max(min,Math.min(base,max-span));return {lo,hi:lo+span};}
function intervalOptions(s){const {lo,hi}=intervalRange(s);return intervals.flatMap(([id,label,semitones,steps])=>[1,-1].filter(dir=>s[dir===1?'intervalUp':'intervalDown'].split(',').includes(id)&&hi-lo>=semitones).map(dir=>({id,label,semitones,steps,dir,lo,hi})));}
function generateInterval(s,random=Math.random,previous=null){const opts=intervalOptions(s);if(!opts.length)throw Error('Select at least one interval that fits the sounding range.');const pick=a=>a[Math.floor(random()*a.length)],choices=opts.map(o=>{const roots=[];for(let m=o.lo;m<=o.hi;m++){const target=m+o.dir*o.semitones;if(target<o.lo||target>o.hi)continue;const candidates=[];for(let dia=(Math.floor(m/12)-2)*7;dia<=(Math.floor(m/12))*7;dia++){const a=spelledNote(m,dia,s.offset),b=spelledNote(target,dia+o.dir*o.steps,s.offset);if(Math.abs(a.a)<=1&&Math.abs(b.a)<=2)candidates.push({first:a,second:b});}candidates.sort((a,b)=>Math.abs(a.first.a)*3+Math.abs(a.second.a)-(Math.abs(b.first.a)*3+Math.abs(b.second.a)));if(candidates.length)roots.push({...o,...candidates[0]});}return roots;}).filter(a=>a.length);const alternatives=choices.map(a=>a.filter(q=>!previous||q.first.midi!==previous.first.midi||q.id!==previous.id||q.dir!==previous.dir)).filter(a=>a.length);return pick(pick(alternatives.length?alternatives:choices));}
function intervalSolfege(q,n,style){if(style==='fixed')return fixedSyllables[letters.indexOf(n.letter)]+spell(n.a);const d=mod(n.dia-q.first.dia,7),p=mod(n.midi-q.first.midi,12);return fixedSyllables[d]+spell(mod(p-natural[d]+6,12)-6);}
function detect(raw,rate,gate=.006,minConfidence=.82){let e=0,avg=0;for(const x of raw)avg+=x;avg/=raw.length;for(const x of raw)e+=(x-avg)**2;const rms=Math.sqrt(e/raw.length);if(rms<gate)return {rms,pitch:null};const ds=downsampleAndHighPass(raw,rate), w=Math.min(ds.samples.length,Math.round(ds.rate*.105)), min=Math.max(2,Math.floor(ds.rate/MAX_FREQUENCY)), max=Math.min(Math.floor(w/3),Math.ceil(ds.rate/MIN_FREQUENCY));const p=yinFrame(ds.samples,ds.samples.length-w,ds.rate,w,min,max);return {rms,pitch:p&&p.confidence>=minConfidence?p:null};}
// A rolling PCM window, fed only by actual audio input callbacks.
class PCMWindow {
 constructor(size){this.data=new Float32Array(size);this.filled=0;this.sequence=0;}
 push(block){const n=Math.min(block.length,this.data.length);this.data.copyWithin(0,n);this.data.set(block.subarray(block.length-n),this.data.length-n);this.filled=Math.min(this.data.length,this.filled+n);this.sequence++;}
 get ready(){return this.filled===this.data.length;}
}
class Hold {
 constructor(){this.reset();}
 reset(){this.last=null;this.ms=0;this.bad=0;this.wasGood=false;}
 update(time,good,grace=0){const dt=this.last===null?0:time-this.last;this.last=time;if(dt<0||dt>200){this.ms=0;this.bad=0;this.wasGood=false;return this.ms;}if(good){if(this.wasGood)this.ms+=dt;this.bad=0;}else{this.bad+=dt;if(!grace||this.bad>grace)this.ms=0;}this.wasGood=good;return this.ms;}
}
const api={modes,letters,natural,mod,hz,midi,cents,spell,tonic,note,signature,generate,intervals,intervalRange,intervalOptions,generateInterval,solfege,intervalSolfege,detect,PCMWindow,Hold};if(typeof module!=='undefined')module.exports=api;else g.Core=api;
})(typeof window==='undefined'?globalThis:window);
