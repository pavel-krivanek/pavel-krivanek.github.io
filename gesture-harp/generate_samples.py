"""Regenerate the original synthesized sample bank. Requires numpy, scipy, ffmpeg."""
import numpy as np, subprocess, base64, json, pathlib
from scipy.signal import butter, sosfilt
ROOT=pathlib.Path(__file__).parent
SR=24000
rng=np.random.default_rng(8149)
anchors=[29,36,43,50,57,64,71,78,85,92,99,106,113]
params={'harp':(3.6,.23,1.9,0.000025),'guitar':(2.4,.19,1.25,0.00003),'steel':(3.0,.13,1.5,0.000045),'piano':(3.8,.1,1.7,0.00018),'celesta':(2.8,.17,1.45,0.00008)}

def sample(kind,m):
 duration,pos,decay,stiff=params[kind];f=440*2**((m-69)/12);t=np.arange(int(duration*SR))/SR;y=np.zeros_like(t);pitch_decay=np.clip((440/f)**.17,.54,1.5)
 for h in range(1,min(30,int(SR*.46/f))+1):
  freq=f*h*np.sqrt(1+stiff*h*h)
  if freq>SR*.47:break
  if kind=='piano':amp=(1/h**.8)*np.exp(-h/10)*(0.75+0.25*np.sin(h*1.1)**2); tau=decay*pitch_decay/(1+.38*(h-1)); detunes=[-1.6,0,1.8] if m>=48 else [-.6,.6]
  elif kind=='celesta':amp=({1:1,2:.12,3:.34,4:.05,5:.11,6:.045}.get(h,.015/h));tau=decay*pitch_decay/(1+.63*(h-1));detunes=[0]
  else:
   amp=np.sin(np.pi*h*pos)/(h**(1.3 if kind=='harp' else 1.08));tau=decay*pitch_decay/(1+(.5 if kind=='guitar' else .31)*(h-1));detunes=[0]
   if kind in ('guitar','steel'):amp*=.7+.55*np.exp(-((freq-200)/125)**2)+.32*np.exp(-((freq-430)/260)**2)
  for det in detunes:
   phase=rng.uniform(-.12,.12) if kind=='piano' else 0
   y+=amp/len(detunes)*np.sin(2*np.pi*freq*2**(det/1200)*t+phase)*np.exp(-t/max(.025,tau))
 # brief excitation transient, softer on harp/celesta
 noise=rng.normal(size=len(t));noise=sosfilt(butter(2,[900,8500],btype='bandpass',fs=SR,output='sos'),noise)
 y+=noise*np.exp(-t/(.012 if kind=='piano' else .006))*({'piano':.10,'guitar':.055,'steel':.09,'harp':.027,'celesta':.025}[kind])
 # soundboard/body resonance modes, very quiet
 for body in ([102,197,389] if kind in ('guitar','steel') else [135,285,520]):
  if body<f*.45:continue
  y+=.012*np.sin(2*np.pi*body*t)*np.exp(-t/.09)
 y*=np.minimum(1,t/(.003 if kind=='piano' else .0015));y*=np.minimum(1,(duration-t)/.10);y*=.83/max(.01,np.max(np.abs(y)))
 raw=(y*32767).astype('<i2').tobytes();data=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','libmp3lame','-b:a','32k','-f','mp3','pipe:1'],input=raw,stdout=subprocess.PIPE,check=True).stdout
 return base64.b64encode(data).decode()
if __name__=='__main__':
 import re
 bank={k:{m:sample(k,m) for m in anchors if k!='guitar' or m<=85} for k in params}
 p=ROOT/'index.html';s=p.read_text();s=re.sub(r'const AUDIO_BANK=/\*SAMPLES\*/.*?;\n',lambda _: 'const AUDIO_BANK=/*SAMPLES*/'+json.dumps(bank,separators=(',',':'))+';\n',s,count=1);p.write_text(s)
 print('Bank generated:',p.stat().st_size,'bytes')
