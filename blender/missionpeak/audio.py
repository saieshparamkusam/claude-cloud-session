"""Original soundtrack, synthesised. 120 BPM, D major, 30 s. Reads cues.json (written by build.py), writes soundtrack.wav."""
import numpy as np, json, os, wave
from scipy.signal import butter, sosfilt
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; N=SR*30; rng=np.random.default_rng(7)
mus=np.zeros((N,2)); fx=np.zeros((N,2)); send=np.zeros((N,2))
T=lambda d:np.arange(int(d*SR))/SR
def put(b,x,t,g=1,pan=0,rv=0):
    i=int(t*SR); x=x[:max(0,N-i)]; s=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g; b[i:i+len(x)]+=s; send[i:i+len(x)]+=s*rv
filt=lambda x,f,k:sosfilt(butter(2,f,k,fs=SR,output='sos'),x); hz=lambda m:440*2**((m-69)/12)
def kick(): t=T(.32); return np.sin(2*np.pi*(48*t+ (150-48)/32*(1-np.exp(-32*t))))*np.exp(-11*t)
def clap(): t=T(.22); return filt(rng.normal(size=len(t)),[900,5200],'band')*(np.exp(-24*t)+.6*np.exp(-160*np.abs(t-.012)))
def hat(d=.05): t=T(d); return filt(rng.normal(size=len(t)),7500,'high')*np.exp(-t*4/d)
def pluck(m,d=.5): t=T(d); f=hz(m); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+4*k))/k**1.4 for k in range(1,7))*np.minimum(1,t/.003)
def bell(m,d=1.2): t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t+1.6*np.exp(-6*t)*np.sin(2*np.pi*3.01*f*t))*np.exp(-4*t))*np.minimum(1,t/.002)
def pad(ms,d): t=T(d); return filt(sum(np.sin(2*np.pi*hz(m)*q*t+k)+.3*np.sin(4*np.pi*hz(m)*q*t) for m in ms for k,q in enumerate((.997,1,1.004))),1800,'low')*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.25)
def bass(m,d): t=T(d); f=hz(m); return np.tanh(1.6*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)))*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.03)*np.exp(-1.2*t)
CH=[(38,[62,66,69,73]),(35,[59,62,66,69]),(43,[59,62,67,71]),(33,[57,61,64,69])]          # Dmaj7 Bm7 G A
MEL=[[74,None,78,81,None,78,76,None],[74,None,76,78,None,74,73,None],[71,None,74,79,None,78,76,None],[73,76,None,81,None,76,73,76]]
for b in range(15):
    t0=b*2; r,ch=CH[b%4] if b<14 else CH[0]; full=2<=b<13; put(mus,pad(ch,2.1),t0,.05,0,.5)
    if b>=14: break
    for k in range(4):
        t=t0+k*.5
        if b>=1 and not(b==11 and k>1): put(mus,kick(),t,.75)
        if full and k%2: put(mus,clap(),t,.32,0,.25)
        if full: put(mus,hat(),t+.25,.16,.3); put(mus,hat(.03),t+.125,.06,-.3); put(mus,hat(.03),t+.375,.06,-.3)
    if b>=1:
        for k,(s,d) in enumerate(((0,.4),(.75,.2),(1,.4),(1.5,.22),(1.75,.22))): put(mus,bass(r+(12 if k==3 else 0),d),t0+s,.3)
    for k in range(8):
        for j,m in enumerate(ch):
            if (k in(0,3,6)): put(mus,pluck(m,.45),t0+k*.25+j*.006,.085,(j-1.5)*.3,.3)
        m=MEL[b%4][k]
        if m and b>=2: put(mus,bell(m),t0+k*.25,.075,.2,.5)
for j,m in enumerate((62,66,69,74,78,81)): put(mus,bell(m,2.4),28+j*.07,.09,(j-2.5)*.2,.8)
put(mus,bass(26+12,1.8),28,.35); put(mus,kick(),28,.8)
for t0,k,v in json.load(open(f'{H}/cues.json')):
    if k=='pop': t=T(.11); f=420+500*v; put(fx,np.sin(2*np.pi*(f*t+f*3.2*t*t))*np.exp(-34*t),t0,.20,(v-.5)*.8,.15)
    if k=='ding': put(fx,bell(86,1.)+.6*bell(93,1.),t0,.13*v,.1,.5)
    if k=='whoosh':
        t=T(.6); n=rng.normal(size=len(t)); e=np.exp(-((t-.27)/.12)**2); x=sum(filt(n,[lo,lo*2.2],'band')*np.exp(-((t-c)/.13)**2) for lo,c in((350,.14),(900,.24),(2200,.34)))*e; put(fx,x,max(0,t0-.05),.5,0,.3)
    if k=='rise': t=T(1.4); put(fx,np.sin(2*np.pi*(300*t+240*t*t))*(.5+.5*np.sign(np.sin(2*np.pi*14*t)))*np.minimum(1,(1.4-t)/.1),t0,.05,0,.3); put(fx,bell(86,1.),t0+1.4,.13,0,.5)
    if k=='impact': t=T(1.6); put(fx,np.sin(2*np.pi*(42*t+3*(1-np.exp(-20*t))))*np.exp(-3*t)+.12*filt(rng.normal(size=len(t)),900,'low')*np.exp(-7*t),t0,.8,0,.4)
    if k=='drive': t=T(1.7); put(fx,filt(np.sign(np.sin(2*np.pi*np.cumsum(60+45*np.exp(-((t-.5)/.4)**2)+50*np.maximum(0,t-1.2))/SR))+.3*rng.normal(size=len(t)),420,'low')*np.minimum(1,t/.2)*np.minimum(1,(1.7-t)/.3),t0,.10)
t=T(1.8); ir=np.stack([rng.normal(size=len(t))*np.exp(-3.6*t) for _ in(0,1)],1); m=N+len(t)
wet=np.stack([np.fft.irfft(np.fft.rfft(filt(send[:,c],220,'high'),m)*np.fft.rfft(ir[:,c],m),m)[:N] for c in(0,1)],1)*.022
duck=1-.35*np.exp(-6*((np.arange(N)/SR)%.5)); duck[:SR*2]=1; duck[SR*28:]=1
x=mus*duck[:,None]+fx+wet; x=np.tanh(x*1.25); x*=.89/np.abs(x).max(); x[-SR//2:]*=np.linspace(1,0,SR//2)[:,None]
w=wave.open(f'{H}/soundtrack.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
