import numpy as np,soundfile as sf,json
sr=24000;tl=json.load(open('timeline3.json'));D=tl[-1]['end']+3;n=int(sr*D);y=np.zeros(n)
prog=[[261.63,329.63,392],[196,246.94,293.66],[220,261.63,329.63],[174.61,220,261.63]];bass=[130.81,98,110,87.31]
bt=60/96
def add(s,sig):
  s=int(s*sr);e=min(n,s+len(sig))
  if s<n:y[s:e]+=sig[:e-s]
def pluck(f,d=1.2,a=.12):
  t=np.arange(int(d*sr))/sr;return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t))*np.exp(-t*4.5)*a
pat=[0,1,2,1,0,2,1,2]
for k in range(int(D/(bt/2))):
  tb=k*bt/2;bar=int(tb/(4*bt));ch=prog[bar%4]
  if tb<.4:continue
  add(tb,pluck(ch[pat[k%8]]*2,a=.09 if k%2 else .12))
  if k%8==0:add(tb,pluck(bass[bar%4],2.4,.22))
  if k%4==2:add(tb,pluck(bass[bar%4]*1.5,1.2,.08))
# soft shaker
rng=np.random.default_rng(1)
for k in range(int(D/(bt/2))):
  tb=k*bt/2
  if tb<.4:continue
  t=np.arange(int(.05*sr))/sr;x=rng.standard_normal(len(t))*np.exp(-t*80)*.025;add(tb,np.diff(np.concatenate([[0],x])))
fo=int(3*sr);y[-fo:]*=np.linspace(1,0,fo);y[:int(.5*sr)]*=np.linspace(0,1,int(.5*sr))
y/=np.abs(y).max()
v,_=sf.read('voice3.wav');v=np.pad(v,(0,max(0,n-len(v))))[:n]
env=np.convolve(np.abs(v),np.ones(int(sr*.25))/int(sr*.25),'same');env/=env.max();duck=1-.5*np.clip(env*6,0,1)
mix=v+y*.17*duck;mix/=np.abs(mix).max()/.95;sf.write('mix3.wav',np.stack([mix,mix],1),sr);print('dur',D)
