import numpy as np,soundfile as sf
sr=24000;D=122.5;n=int(sr*D);t=np.arange(n)/sr;y=np.zeros(n,np.float32)
def note(f):return f
# Am - F - C - G, 8s per chord
prog=[[220,261.63,329.63],[174.61,220,261.63],[196,261.63,329.63],[196,246.94,293.66]]
bass=[110,87.31,130.81,98]
seg=8.0
for i in range(int(D/seg)+1):
  s=int(i*seg*sr);e=min(n,int((i*seg+seg+1.5)*sr))
  if s>=n:break
  tt=np.arange(e-s)/sr;env=np.minimum(1,tt/2.0)*np.minimum(1,np.maximum(0,(seg+1.5-tt))/2.0)
  ch=prog[i%4];sig=np.zeros(e-s)
  for f in ch:
    for d in (-0.6,0.6):sig+=np.sin(2*np.pi*(f+d)*tt)*0.18
    sig+=np.sin(2*np.pi*f*2*tt)*0.03
  sig+=np.sin(2*np.pi*bass[i%4]*tt)*0.25
  y[s:e]+=(sig*env).astype(np.float32)
# soft pluck arpeggio on 8ths for motion
step=0.5
for k in range(int(D/step)):
  s=int(k*step*sr);ln=int(0.9*sr);e=min(n,s+ln)
  ch=prog[int(k*step/seg)%4];f=ch[k%3]*2
  tt=np.arange(e-s)/sr;y[s:e]+=(np.sin(2*np.pi*f*tt)*np.exp(-tt*5)*0.07).astype(np.float32)
# simple lowpass
from numpy.fft import rfft,irfft
Y=rfft(y);fr=np.fft.rfftfreq(n,1/sr);Y*=1/(1+(fr/1800)**4);y=irfft(Y,n).astype(np.float32)
fade=np.ones(n);fi=int(2*sr);fo=int(3*sr);fade[:fi]=np.linspace(0,1,fi);fade[-fo:]=np.linspace(1,0,fo)
y*=fade;y=y/np.abs(y).max()*0.9
sf.write('music.wav',y,sr);print('ok')
