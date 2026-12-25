import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
S=json.load(open('script3.json'));sr=24000;out=[np.zeros(int(sr*0.5),np.float32)];t=0.5;tl=[];prev=None
for sec,txt in S:
  if prev and sec!=prev:out.append(np.zeros(int(sr*0.45),np.float32));t+=0.45
  a,sr=k.create(txt,voice='af_heart',speed=1.0,lang='en-us');a=a.astype(np.float32)
  idx=np.where(np.abs(a)>0.01)[0];a=a[max(0,idx[0]-200):idx[-1]+1200]
  tl.append({'sec':sec,'text':txt,'start':round(t,3),'end':round(t+len(a)/sr,3)})
  out.append(a);t+=len(a)/sr;out.append(np.zeros(int(sr*0.22),np.float32));t+=0.22;prev=sec
out.append(np.zeros(int(sr*2.5),np.float32));t+=2.5
y=np.concatenate(out);y=y/np.abs(y).max()*0.9;sf.write('voice3.wav',y,sr);json.dump(tl,open('timeline3.json','w'));print('total',round(t,2))
