import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
S=json.load(open('script2.json'));sr=24000;out=[np.zeros(int(sr*0.25),np.float32)];t=0.25;tl=[];prev=None
for sec,txt,beat in S:
  if prev and sec!=prev:out.append(np.zeros(int(sr*0.3),np.float32));t+=0.3
  a,sr=k.create(txt,voice='af_heart',speed=1.12,lang='en-us');a=a.astype(np.float32)
  # trim silence
  idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-200):idx[-1]+800]
  tl.append({'sec':sec,'text':txt,'beat':beat,'start':round(t,3),'end':round(t+len(a)/sr,3)})
  out.append(a);t+=len(a)/sr;g=0.1;out.append(np.zeros(int(sr*g),np.float32));t+=g;prev=sec
out.append(np.zeros(int(sr*2.0),np.float32));t+=2.0
y=np.concatenate(out);y=y/np.abs(y).max()*0.9;sf.write('voice2.wav',y,sr);json.dump(tl,open('timeline2.json','w'))
print('total',round(t,2))
