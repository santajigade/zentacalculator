# Original soundtrack generator (no licensed samples). 96 BPM, one bar = 2.5 s, so scene cuts on 2.5 s multiples land on bars.
# python3 music.py out.wav [--dur 32.5] [--cuts 5,12.5,17.5,22.5,27.5] [--cta 27.5] [--seed 7]
import numpy as np, scipy.signal as ss, sys, argparse
from scipy.io import wavfile
ap=argparse.ArgumentParser();ap.add_argument('out');ap.add_argument('--dur',type=float,default=32.5);ap.add_argument('--cuts',default='5,12.5,17.5,22.5,27.5');ap.add_argument('--cta',type=float,default=27.5);ap.add_argument('--seed',type=int,default=7)
A=ap.parse_args()
SR=48000; BPM=96; beat=60/BPM; bar=4*beat; DUR=A.dur
N=int(SR*(DUR+0.0)); L=np.zeros((N,2))
rng=np.random.default_rng(A.seed)
def midi(m): return 440*2**((m-69)/12)
def add(sig,t0,pan=0.0,gain=1.0):
    i=int(t0*SR); j=min(N,i+len(sig))
    if j<=i: return
    s=sig[:j-i]*gain
    L[i:j,0]+=s*np.sqrt(0.5*(1-pan)); L[i:j,1]+=s*np.sqrt(0.5*(1+pan))
def env(n,a,d,s,r,hold):
    t=np.arange(n)/SR; e=np.ones(n)*s
    e[t<a]=t[t<a]/a
    m=(t>=a)&(t<a+d); e[m]=1-(1-s)*(t[m]-a)/d
    rr=t>hold; e[rr]=s*np.exp(-(t[rr]-hold)/r)
    return e
def lp(x,fc,order=2): b,a=ss.butter(order,fc/(SR/2)); return ss.lfilter(b,a,x)
def hp(x,fc,order=2): b,a=ss.butter(order,fc/(SR/2),'high'); return ss.lfilter(b,a,x)
# progression (midi notes), one chord per bar: Fmaj7 Am7 Cmaj7 G6 ...
PROG=[([[53,57,60,64],[57,60,64,67],[48,55,59,64],[55,59,62,64]],[41,45,48,43]),   # Fmaj7 Am7 Cmaj7 G6
      ([[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,66]],[45,41,48,43]),   # Am7 Fmaj7 Cmaj7 G
      ([[50,53,57,60],[55,58,62,65],[48,52,55,58],[53,57,60,64]],[38,43,48,41]),   # Dm7 Gm7 C7 Fmaj7
      ([[52,55,59,62],[48,52,55,59],[55,59,62,66],[50,54,57,60]],[40,48,43,38])]   # Em7 Cmaj7 G D7
CH,BASS=PROG[A.seed%4]
nb=int(np.ceil(DUR/bar))
def saw(f,n,det=0):
    t=np.arange(n)/SR; ph=rng.random()
    return 2*((f*(1+det)*t+ph)%1)-1
# pad
for b in range(nb):
    t0=b*bar; n=int((bar+1.5)*SR); ch=CH[b%4]
    sig=np.zeros(n)
    for m in ch:
        for det in (-0.004,0,0.0045): sig+=saw(midi(m+12),n,det)
    sig=lp(sig,1400+600*np.sin(b*0.7)**2,2)
    sig*=env(n,0.9,0.5,0.8,0.7,bar)
    add(sig,t0,pan=-0.2 if b%2 else 0.2,gain=0.018)
# pluck arpeggio, 8th notes, from bar 0
pat=[0,1,2,3,2,1,3,2]
for b in range(nb-1):
    ch=CH[b%4]
    for k in range(8):
        t0=b*bar+k*beat/2; m=ch[pat[k]]+24
        n=int(0.6*SR); t=np.arange(n)/SR
        f=midi(m); s=np.sin(2*np.pi*f*t)+0.35*np.sin(4*np.pi*f*t)+0.12*np.sin(6*np.pi*f*t)
        s*=np.exp(-t*7)*np.minimum(1,t/0.003)
        g=0.10 if b>=1 else 0.06*(k+1)/8
        add(s,t0,pan=0.35*np.sin(k),gain=g)
        add(s*0.5,t0+beat*0.75,pan=-0.35*np.sin(k),gain=g*0.45)  # echo
# sub bass from bar 2
for b in range(2,nb-1):
    for k in (0,1.5,2,3):
        t0=b*bar+k*beat; n=int(beat*0.95*SR); t=np.arange(n)/SR
        s=np.sin(2*np.pi*midi(BASS[b%4]-12)*t)+0.25*np.sin(4*np.pi*midi(BASS[b%4]-12)*t)
        s*=np.minimum(1,t/0.01)*np.exp(-t*2.2)
        add(s,t0,gain=0.16)
# kick on beats from bar 2, soft
def kick():
    n=int(0.45*SR); t=np.arange(n)/SR
    f=48+90*np.exp(-t*28); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*7.5)
K=kick()
for b in range(2,nb-1):
    for k in range(4): add(K,b*bar+k*beat,gain=0.42)
# hats 8ths offbeat from bar 4, shaker 16ths subtle
def hat(dec):
    n=int(0.12*SR); t=np.arange(n)/SR
    return hp(rng.standard_normal(n),7000,2)*np.exp(-t*dec)
for b in range(4,nb-1):
    for k in range(8):
        add(hat(55 if k%2 else 90),b*bar+k*beat/2,pan=0.25,gain=0.05 if k%2 else 0.025)
# clap-ish snare on 2 and 4 from bar 6, soft
def clap():
    n=int(0.3*SR); t=np.arange(n)/SR
    x=ss.lfilter(*ss.butter(2,[900/(SR/2),3500/(SR/2)],'band'),rng.standard_normal(n))
    return x*np.exp(-t*16)
for b in range(6,nb-1):
    for k in (1,3): add(clap(),b*bar+k*beat,gain=0.14)
# whoosh into scene changes
def whoosh(l):
    n=int(l*SR); t=np.arange(n)/SR; x=rng.standard_normal(n)
    out=np.zeros(n); seg=1024
    for i in range(0,n,seg):
        fc=300+6000*(i/n)**2; out[i:i+seg]=lp(x[i:i+seg],min(fc,20000),1)[:len(out[i:i+seg])]
    return out*(t/l)**2*0.9
for sc in [float(x) for x in A.cuts.split(',') if x]:
    w=whoosh(1.2); add(w,sc-1.2,pan=0,gain=0.07)
# impact at CTA
n=int(2.5*SR); t=np.arange(n)/SR
imp=np.sin(2*np.pi*(38+30*np.exp(-t*6))*t)*np.exp(-t*2.2)+0.3*lp(rng.standard_normal(n),400)*np.exp(-t*5)
add(imp,A.cta,gain=0.35)
# final chord swell on last bar
b=nb-1; n=int((DUR-b*bar)*SR); ch=CH[0]
sig=sum(np.sin(2*np.pi*midi(m+12)*np.arange(n)/SR) for m in ch)
add(sig*env(n,0.05,0.3,0.6,0.8,0.5),b*bar,gain=0.05)
# reverb: exponentially decaying stereo noise IR
ir_n=int(2.2*SR); tt=np.arange(ir_n)/SR
irL=rng.standard_normal(ir_n)*np.exp(-tt*3.0); irR=rng.standard_normal(ir_n)*np.exp(-tt*3.0)
irL=lp(irL,6000); irR=lp(irR,6000)
wet=np.stack([ss.fftconvolve(L[:,0],irL)[:N],ss.fftconvolve(L[:,1],irR)[:N]],1)
mix=L+wet*0.012
# gentle bus: high-pass 30 Hz, soft clip, fades
mix=np.stack([hp(mix[:,c],30) for c in (0,1)],1)
mix=np.tanh(mix*1.4)/1.4
fade=np.ones(N); fi=int(0.4*SR); fo=int(2.2*SR)
fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo)**1.5
mix*=fade[:,None]
mix/=np.max(np.abs(mix))*1.12
wavfile.write(A.out,SR,(mix*32767).astype(np.int16))
print('ok',N/SR)
