import numpy as np,wave,subprocess
SR=48000;D=94.5;N=int(D*SR);rng=np.random.default_rng(3)
def rd(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
n1,n2=rd('voix/n1.mp3'),rd('voix/n2.mp3');vo=np.zeros(N);ref=np.sqrt(np.mean(n1[np.abs(n1)>.02]**2));n2=n2*ref/np.sqrt(np.mean(n2[np.abs(n2)>.02]**2))
seg=[(n1,0,5.36,.2),(n1,5.98,7.6,5.85),(n1,9.42,15.1,9.5),(n1,16.22,16.88,15.9),(n1,18.15,18.62,18.1),(n1,20.0,25.32,20.5),(n1,26.58,28.03,26.55),
(n2,0,1.98,28.6),(n2,2.86,3.82,31.2),(n2,4.28,5.32,32.6),(n2,6.12,7.16,34.2),(n2,8.4,9.42,36.2),(n2,9.66,11.46,37.4),(n2,12.49,13.79,40.1),(n2,14.6,15.26,41.9),(n2,16.4,20.53,43.7),(n2,21.46,22.44,48.2),(n2,23.52,24.66,52.3),(n2,25.8,29.64,54.9),(n2,30.62,31.35,59.2),(n2,31.62,34.05,60.1),(n2,34.8,35.77,63.4),(n2,36.55,41.55,66.3),(n2,42.57,44.35,72.0),(n2,45.35,52.83,75.5),(n2,53.6,55.5,83.4),(n2,56.07,58.8,85.9),(n2,59.7,60.9,90.0),(n2,61.43,62.56,91.5)]
for a,s,e,t in seg:
    y=a[int(s*SR):int(e*SR)].copy();k=int(.012*SR);y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);i=int(t*SR);vo[i:i+len(y)]+=y[:N-i]
fx=np.zeros(N)
def add(y,t,g):i=int(t*SR);e=min(N,i+len(y));fx[i:e]+=y[:e-i]*g
def X(d):return np.arange(int(d*SR))/SR
def tick(f=1700):x=X(.05);return(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.7*x))*np.exp(-x*130)
def thud(f,d=.25):x=X(d);return np.sin(2*np.pi*(f*x+18*(1-np.exp(-x*30))/30))*np.exp(-x*18)+.2*rng.normal(0,1,len(x))*np.exp(-x*90)
def noise(d,w,env):x=X(d);y=np.convolve(rng.normal(0,1,len(x)),np.ones(w)/w,'same')*np.sqrt(w);return y*env(x/d)
def clac():return thud(230,.12)+.5*tick(900)[:int(.05*SR)].repeat(1).__class__(0) if False else thud(230,.12)
def grince(d,f0,f1):x=X(d);f=f0+(f1-f0)*x/d+12*np.sin(2*np.pi*5*x);ph=np.cumsum(f)/SR;return (2*(ph%1)-1)*(.5+.5*np.sign(np.sin(2*np.pi*(17+6*x)*x)))*np.sin(np.pi*x/d)
def pop():x=X(.09);return np.sin(2*np.pi*(420*x+2600*x*x))*np.exp(-x*32)
for i in range(8):add(tick(1900 if i%2 else 1500),i*.8,.10)
t=6.95
while t<7.45:add(tick(),t,.13);t+=max(.03,.09-(t-6.95)*.12)
add(clac(),7.44,.35);x=X(1.15);f=180+620*np.sin(np.pi*x/1.15)**2;add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x/1.15),7.5,.10);add(noise(1.2,30,lambda u:np.sin(np.pi*u)**1.5),7.5,.10);add(thud(80,.4),8.62,.55)
add(clac(),9.44,.3);add(pop(),9.52,.25)
# port : mer et mouettes
def mer_(a,b,g):x=X(b-a);y=np.convolve(rng.normal(0,1,len(x)),np.ones(60)/60,'same')*7.7*(.55+.45*np.sin(2*np.pi*x/5.2));k=int(.3*SR);y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);add(y,a,g)
mer_(9.2,20.3,.018);mer_(20.3,54.6,.012);mer_(54.6,69.4,.026);mer_(69.4,75.4,.030)
for t in(11.3,14.9,19.4,56.6):
    for q in(0,.32):x=X(.26);f=1500-1500*x+260*np.sin(2*np.pi*9*x);add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x/.26),t+q,.022)
# course des marins
for a,b,g in((28.6,30.25,.05),(31.2,32.85,.065),(34.2,35.85,.08)):
    for k in range(int((b-a)*42)):add(thud(rng.uniform(90,160),.09),a+rng.uniform(0,b-a),g)
add(grince(1.2,95,70),29.6,.035);add(grince(1.4,100,62),32.1,.055);add(grince(1.9,110,48),35.0,.09);add(grince(1.4,60,90),36.8,.05)
for t in(16.55,16.72,16.89,17.06,17.23):add(pop()*.5,t,.10)
add(pop(),49.3,.12);add(clac()*.6,51.95,.2)
# rafales
for a,d,g in((59.3,2.4,.10),(65.6,3.4,.17)):add(noise(d,14,lambda u:np.sin(np.pi*u)**.8),a,g)
add(grince(1.2,90,60),60.2,.05);add(clac(),65.82,.35);add(grince(2.2,100,38),66.6,.09);add(noise(2.6,40,lambda u:np.minimum(1,u*4)*(1-u)),67.3,.16)
for t in(75.4,76.2,77.4,78.5,80.1,81.6,84.0,85.6):x=X(.07);add(np.sin(2*np.pi*(900*x+5200*x*x))*np.exp(-x*50),t,.07)
for i in range(7):add(tick(2600),86.5+i*.12,.10)
add(tick(2600),87.75,.22);add(thud(140,.2),87.8,.2);add(clac(),93.0,.45)
for q in range(6):add(tick(2300+60*q)*(.7**q),93.08+q*.16,.14)
mu=rd('t/mep.wav')[:N];mu=np.pad(mu,(0,N-len(mu)));tt=np.arange(N)/SR
env=np.interp(tt,[0,.5,68.6,70.2,74.8,76.2,93.0,94.4],[.2,1,1,0,0,.8,.8,0])
b=int(.02*SR);p=np.sqrt(np.convolve(vo**2,np.ones(b)/b,'same'));act=np.convolve((p>.012).astype(float),np.ones(int(.35*SR))/int(.35*SR),'same');duck=1-.62*np.clip(act*1.6,0,1)
mix=vo*.95/np.abs(vo).max()*.9+fx*1.0+mu*.20*env*duck
mix/=max(1,np.abs(mix).max()/.95);w=wave.open('t/ep.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes());print('ok',len(mix)/SR)
