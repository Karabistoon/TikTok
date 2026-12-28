# Musique originale du projet TikTok : cordes pincées (Karplus-Strong), nappe douce, basse. Aucun échantillon externe.
import numpy as np, wave, sys
SR=44100; D=float(sys.argv[1]); out=sys.argv[2]; rng=np.random.default_rng(7)
L=np.zeros(int((D+4)*SR)); R=L.copy()
f=lambda m:440*2**((m-69)/12)
def pluck(m,dur,bright=.5):
    n=int(dur*SR);p=SR/f(m);N=int(p-.5);fr=p-.5-N
    b=rng.uniform(-1,1,N+1)
    for _ in range(int(4-3*bright)+1): b=.5*(b+np.roll(b,1))
    b-=b.mean();y=np.zeros(n);buf=list(b);prev=0;i=0;dec=.9965
    M=len(buf)
    for k in range(n):
        v=buf[i];nx=buf[(i+1)%M];y[k]=v
        buf[i]=dec*((1-fr*.5)*.5*(v+nx)+fr*.5*.5*(prev+v));prev=v;i=(i+1)%M
    y*=np.minimum(1,np.arange(n)/60)*np.minimum(1,(n-np.arange(n))/3000)
    return y/np.abs(y).max()
def add(y,t,g,pan):
    i=int(t*SR);e=min(len(L),i+len(y))
    if i>=len(L):return
    y=y[:e-i];L[i:e]+=y*g*np.cos(pan*np.pi/2);R[i:e]+=y*g*np.sin(pan*np.pi/2)
def pad(m,dur,g,t):
    n=int(dur*SR);x=np.arange(n)/SR
    e=np.minimum(1,x/.9)*np.minimum(1,(dur-x)/1.1)
    for d,pn in((-.6,.25),(.6,.75)):
        y=sum(np.sin(2*np.pi*(f(m)*k+d)*x)/k**2.2 for k in(1,2,3))*e;add(y,t,g,pn)
beat=60/84; bar=beat*4
prog=[(50,[62,65,69]),(46,[58,62,65]),(53,[60,65,69]),(48,[60,64,67])]   # Dm Bb F C
mel=[[74,None,77,76],[74,None,70,None],[72,None,77,None],[76,74,72,None]]
cache={}
def P(m,d,b):
    if (m,d,b) not in cache:cache[m,d,b]=pluck(m,d,b)
    return cache[m,d,b]
t=0;i=0
while t<D+1:
    r,c=prog[i%4]
    add(P(r-12,2.6,.1),t,.42,.5);add(P(r,2.0,.2),t+2*beat,.2,.5)
    for k,x in enumerate([0,1,2,1,2,1,0,1]): add(P(c[x],1.8,.45),t+k*beat/2+rng.uniform(0,.008),.17*(1.15 if k%4==0 else .9),.32)
    if i>0:
        for k,m in enumerate(mel[i%4]):
            if m:add(P(m,2.2,.8),t+k*beat,.19,.68)
    for m in c:pad(m,bar+1,.022,t)
    t+=bar;i+=1
# petite réverbération
def verb(x,ds):
    y=x.copy()
    for d,g in ds:
        n=int(d*SR);z=np.zeros_like(x);z[n:]=x[:-n];y+=g*z
    return y
L=verb(L,[(.031,.22),(.067,.17),(.113,.13),(.179,.09),(.271,.06)]);R=verb(R,[(.037,.22),(.073,.17),(.127,.13),(.191,.09),(.293,.06)])
n=int(D*SR);X=np.stack([L[:n],R[:n]],1);X/=np.abs(X).max()/.8
x=np.arange(n)/SR;X*=(np.minimum(1,x/.25)*np.clip((D-x)/1.6,0,1))[:,None]
w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((X*32767).astype('<i2').tobytes())
