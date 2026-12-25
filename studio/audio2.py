import numpy as np,soundfile as sf,json
sr=24000;tl=json.load(open('timeline2.json'));D=tl[-1]['end']+2.0;n=int(sr*D);rng=np.random.default_rng(3)
bpm=124;bt=60/bpm
def add(y,s,sig):
  s=int(s*sr);e=min(len(y),s+len(sig));
  if s<len(y): y[s:e]+=sig[:e-s]
def kick():
  t=np.arange(int(.35*sr))/sr;f=50+120*np.exp(-t*30);ph=2*np.pi*np.cumsum(f)/sr;return np.sin(ph)*np.exp(-t*9)*0.9
def hat():
  t=np.arange(int(.06*sr))/sr;x=rng.standard_normal(len(t));x=np.diff(np.concatenate([[0],x]));return x*np.exp(-t*60)*0.12
def snare():
  t=np.arange(int(.2*sr))/sr;x=rng.standard_normal(len(t))*np.exp(-t*22)*0.35+np.sin(2*np.pi*190*t)*np.exp(-t*25)*0.3;return x
prog=[[220,261.63,329.63],[174.61,220,261.63],[130.81*2,329.63/2*2,196],[196,246.94,293.66]];bass=[55,43.65,65.41,49]
mus=np.zeros(n)
beats=int(D/bt)
for b in range(beats):
  tb=b*bt; bar=b//4; ch=bar%4
  if tb<1.0: continue
  add(mus,tb,kick()*(0.8 if b%4 in(0,2) else 0.0))
  if b%4 in (1,3): add(mus,tb,snare())
  add(mus,tb,hat());add(mus,tb+bt/2,hat()*0.7)
  t=np.arange(int(bt*sr))/sr;f=bass[ch];add(mus,tb+bt/2*(b%2),np.sign(np.sin(2*np.pi*f*t))*0.05*np.exp(-t*4))
# pad
for bar in range(int(D/(4*bt))+1):
  t=np.arange(int(4*bt*sr))/sr;sig=sum(np.sin(2*np.pi*f*t)*0.05 for f in prog[bar%4]);env=np.minimum(1,t/.3)*np.minimum(1,(4*bt-t)/.3);add(mus,bar*4*bt,sig*env)
from numpy.fft import rfft,irfft
M=rfft(mus);fr=np.fft.rfftfreq(n,1/sr);M*=1/(1+(fr/6000)**4);mus=irfft(M,n)
mus/=np.abs(mus).max()
# sfx
sfx=np.zeros(n)
def whoosh(d=.32):
  t=np.arange(int(d*sr))/sr;x=rng.standard_normal(len(t));X=rfft(x);f=np.fft.rfftfreq(len(x),1/sr);X*=np.exp(-((f-2500)/1800)**2);x=irfft(X,len(x));env=np.sin(np.pi*t/d)**2;return x/np.abs(x).max()*env*0.35
def boom():
  t=np.arange(int(1.0*sr))/sr;f=35+80*np.exp(-t*12);s=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*3.5);nz=rng.standard_normal(len(t))*np.exp(-t*18)*.3;return (s+nz)*0.9
def tick():
  t=np.arange(int(.03*sr))/sr;return np.sin(2*np.pi*1800*t)*np.exp(-t*120)*0.25
for i,s in enumerate(tl):
  if i>0: add(sfx,max(0,s['start']-0.18),whoosh())
  if s['beat'].get('impact'): add(sfx,s['start']+0.05,boom())
  if s['beat']['t'] in('stack','chips','num'): pass
v,_=sf.read('voice2.wav');v=np.pad(v,(0,max(0,n-len(v))))[:n]
env=np.convolve(np.abs(v),np.ones(int(sr*.2))/int(sr*.2),'same');env/=env.max();duck=1-0.6*np.clip(env*6,0,1)
fade=np.ones(n);fade[-int(2.5*sr):]=np.linspace(1,0,int(2.5*sr))
mix=v*1.0+mus*0.13*duck*fade+sfx*0.55
mix/=np.abs(mix).max()/0.95;sf.write('mix2.wav',np.stack([mix,mix],1),sr);print('dur',D)
