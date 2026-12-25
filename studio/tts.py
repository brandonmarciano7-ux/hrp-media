import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
S=json.load(open('script.json'));sr=24000;out=[];t=0.6;tl=[];prev=None
out.append(np.zeros(int(sr*0.6),dtype=np.float32))
for sec,txt in S:
  if prev and sec!=prev:
    out.append(np.zeros(int(sr*0.85),dtype=np.float32));t+=0.85
  a,sr=k.create(txt,voice='af_heart',speed=0.94,lang='en-us')
  a=a.astype(np.float32)
  tl.append({'sec':sec,'text':txt,'start':round(t,3),'end':round(t+len(a)/sr,3)})
  out.append(a);t+=len(a)/sr
  g=0.36;out.append(np.zeros(int(sr*g),dtype=np.float32));t+=g;prev=sec
out.append(np.zeros(int(sr*1.5),dtype=np.float32));t+=1.5
y=np.concatenate(out);y=y/max(1e-6,np.abs(y).max())*0.89
sf.write('voice.wav',y,sr);json.dump(tl,open('timeline.json','w'),indent=0)
print('total',round(t,2))
