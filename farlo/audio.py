"""Score, sound effects and voiceover mix for the Farlo film; everything but the voice is synthesised."""
import numpy as np, soundfile as sf, os
from scipy.signal import butter, sosfilt, resample_poly
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; DUR=[60,120,92,84,96,84,76,108]; ST=np.cumsum([0]+DUR)/24; N=int(SR*(ST[-1]+.0))
rng=np.random.default_rng(1); music=np.zeros((N,2)); fx=np.zeros((N,2)); vo=np.zeros(N)
def add(b,t,x,g=1,pan=0):
    i=int(t*SR); 
    if i<0 or i>=N: return
    x=x[:N-i]; b[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4); b[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)
T=lambda d: np.arange(int(d*SR))/SR
def filt(x,f,k): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
hz=lambda m: 440*2**((m-69)/12)
def pluck(m,d=.5): t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*9)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*16))*np.exp(-t*7)*np.minimum(1,t/.003)
def pad(ms,d): t=T(d); e=np.minimum(1,t/.25)*np.minimum(1,(d-t)/.3); return sum(np.sin(2*np.pi*hz(m)*t+p)+.4*np.sin(2*np.pi*hz(m)*1.004*t) for p,m in enumerate(ms))*e
def bass(m,d=.24): t=T(d); f=hz(m); return np.tanh(1.6*(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)))*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.05)
def kick(): t=T(.3); return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))/2.2))*np.exp(-t*11)
def clap(): t=T(.18); return filt(rng.normal(size=len(t)),[900,5000],'band')*np.exp(-t*26)
def hat(): t=T(.05); return filt(rng.normal(size=len(t)),7000,'high')*np.exp(-t*90)
def popx(p=1): t=T(.12); return np.sin(2*np.pi*(380*p*t+1500*p*t*t))*np.exp(-t*34)*np.minimum(1,t/.002)
def whoosh(d=.6,up=True):
    t=T(d); x=rng.normal(size=len(t)); a=filt(x,[250,900],'band'); b=filt(x,[1200,5000],'band'); m=t/d; m=m if up else 1-m; return (a*(1-m)+b*m)*np.sin(np.pi*t/d)**2
def bell(m): t=T(1.4); f=hz(m); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*4)+.25*np.sin(2*np.pi*f*3.02*t)*np.exp(-t*7))*np.exp(-t*3.4)
def thud(): t=T(.35); return np.sin(2*np.pi*(70*t-40*t*t))*np.exp(-t*12)
def click(): t=T(.03); return filt(rng.normal(size=len(t)),2500,'high')*np.exp(-t*160)
at=lambda s,f: ST[s-1]+(f-1)/24
# music: 120 bpm, so 12 frames per beat; the groove enters on the reveal
B=.5; R0=ST[2]; ch=[(60,64,67,71),(57,60,64,67),(65,69,72,76),(67,71,74,77)]
for k in range(4):                                # muted intro, tense in the clutter shot
    t0=k*2; c=[(57,60,64),(57,60,64),(53,57,60),(55,59,62)][k]; add(music,t0,pad(c,min(2.1,R0-t0)),.028) if t0<R0-.3 else None
    if t0>=2:
        for e in range(8):
            if t0+e*.25<R0-.45: add(music,t0+e*.25,pluck(c[e%3]+12,.2),.07+.012*(t0-2+e*.25),(-1)**e*.4)
bars=int(np.ceil((ST[-1]-R0)/(4*B)))
for b in range(bars):
    t0=R0+b*4*B; c=ch[b%4]; last=t0>ST[-1]-3
    add(music,t0,pad(c,4*B+.15),.022)
    for e in range(8):
        t=t0+e*B/2
        if t>ST[-1]-1.6: continue
        add(music,t,pluck(c[[0,2,1,3,2,1,3,2][e]]+12),.085,(-1)**e*.45)
        if not last:
            add(music,t,hat(),.05 if e%2 else .025,.2)
            if e in(0,3,4,6): add(music,t,bass(c[0]-24),.13)
            if e%4==0: add(music,t,kick(),.34)
            if e%4==2: add(music,t,clap(),.10)
add(music,ST[-1]-1.6,sum(np.pad(bell(m),(0,0)) for m in(60,64,67,72)),.06)
# effects, on the same frames the animation uses
add(fx,at(1,18),popx(.9),.3,.4); add(fx,at(1,13),popx(1.3),.14); add(fx,at(1,16),popx(1.5),.14); add(fx,at(1,22),bell(79),.05,.4)
for i in range(22): add(fx,at(2,int(10+i*2.9)),popx(.75+(i*7%10)/13),.17,(-1)**i*.5)
add(fx,at(2,104),whoosh(.75),.34); add(fx,at(2,76),thud(),.3)
add(fx,at(3,1),whoosh(.9,False),.22); add(fx,at(3,1),thud(),.5); add(fx,at(3,24),bell(84),.08,-.3)
for i in range(5): add(fx,at(3,30+i*2),popx(.9+i*.12),.16,.3)
for i in range(4): add(fx,at(3,34+i*4),popx(1.2),.09,(-1)**i*.7)
add(fx,at(4,1),whoosh(1.1,False),.24)
for f,p in((37,-.4),(47,.4)): add(fx,at(4,f-9),whoosh(.35),.1,p); add(fx,at(4,f-2),thud(),.4,p); add(fx,at(4,f-2),popx(.7),.2,p)
for i in range(21): add(fx,at(4,44+int(i*.9)),click(),.1,-.4+i*.04)
add(fx,at(5,1),whoosh(.7,False),.2)
for i in range(3): p=.5 if i%2 else -.5; add(fx,at(5,16+i*9),whoosh(.4),.17,p); add(fx,at(5,28+i*9),thud(),.22); add(fx,at(5,53+i*5),bell(76+[0,4,7][i]),.07)
for i in range(4): add(fx,at(5,30+i*5),popx(1.1),.09,(-1)**(i+1)*.7)
for f in(1,10,16): add(fx,at(6,f),popx(.7+f/40),.22,{1:0,10:-.5,16:.5}[f])
for f,p in((20,0),(36,-.5),(43,.5)): add(fx,at(6,f),popx(1.4),.2,p); add(fx,at(6,f+1),bell(79+f%5),.035,p)
for i in range(3): add(fx,at(6,44+i*5),thud(),.16,[0,-.5,.5][i])
add(fx,at(7,1),whoosh(1.5),.36,-.3); add(fx,at(7,52),whoosh(1.1),.42,.4)
add(fx,at(8,4),popx(.7),.25,-.3); add(fx,at(8,2),whoosh(.6,False),.2)
for i in range(5): add(fx,at(8,12+i*2),popx(.9+i*.12),.15,.2)
add(fx,at(8,34),bell(72),.07); add(fx,at(8,46),popx(1),.2); add(fx,at(8,80),click(),.5); add(fx,at(8,82),bell(84),.09)
# voice
for i,o in enumerate((.35,.2,.3,.3,.35,.35,.45,.55)):
    x,sr=sf.read(f'{H}/vo/{i+1}.wav'); x=resample_poly(x,SR,sr); x=filt(x,80,'high'); x=x/np.sqrt(np.mean(x[np.abs(x)>.02]**2))*.115; k=int((ST[i]+o)*SR); assert ST[i]+o+len(x)/SR<=ST[i+1]+.05,(i+1,len(x)/SR)
    vo[k:k+len(x)]+=x[:N-k]
env=np.abs(vo); w=int(.12*SR); env=np.convolve(env,np.ones(w)/w,'same'); duck=1-.55*np.clip(env/.05,0,1)
NOFX=bool(os.environ.get('NOFX'))  # NOFX=1 writes music and voice only
if NOFX: fx[:]=0
mix=music*1.05*duck[:,None]+fx*.8*(1-.35*np.clip(env/.05,0,1))[:,None]+vo[:,None]*1.35
fo=int(.5*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
mix=np.tanh(mix*1.25/ .95)*.95; mix*=.89/np.abs(mix).max(); sf.write(f'{H}/out/mix'+('_nofx' if NOFX else '')+'.wav',mix,SR); print('peak',np.abs(mix).max(),'rms',np.sqrt((mix**2).mean()))
