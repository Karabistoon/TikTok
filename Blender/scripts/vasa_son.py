import numpy as np,wave,subprocess
SR=48000;D=94.5;N=int(D*SR);rng=np.random.default_rng(3)
def rd(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
ru=rd('voix/rudy.mp3');vo=np.zeros(N)
# narration de Rudy : (debut, fin dans la prise, instant dans la video)
seg=[(0,5.2,.2),(5.42,7.1,5.85),(8.46,14.72,9.5),(15.98,16.8,15.9),(18.0,18.5,18.1),(19.65,25.1,20.5),(25.53,26.92,26.55),(27.87,30.05,28.6),(30.86,33.35,31.2),(34.15,35.35,34.2),(36.14,37.28,36.2),(37.51,39.45,37.5),(40.38,41.75,40.1),(42.03,42.7,41.95),(43.73,47.95,43.7),(48.4,49.42,48.2),(50.23,51.61,52.3),(52.47,56.55,54.9),(57.35,58.12,59.2),(58.3,60.52,60.1),(61.26,62.38,63.4),(63.16,68.58,66.3),(69.5,71.24,72.0),(72.2,79.93,75.5),(80.56,82.67,83.4),(82.95,85.82,85.9),(86.46,87.95,90.0),(88.09,89.35,91.6)]
for s,e,t in seg:
    y=ru[int(s*SR):int(e*SR)].copy();k=int(.012*SR);y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);i=int(t*SR);vo[i:i+len(y)]+=y[:N-i]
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
# musique : "The Builder", Kevin MacLeod (incompetech.com), CC BY 4.0
st=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','mus/builder.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
mu=np.zeros((N,2));tt=np.arange(N)/SR
o=int(1.02*SR);k=int(70*SR);mu[o:k]=st[:k-o]            # le morceau demarre pour de bon a l'arrivee (8,6 s)
i=int(75.4*SR);d=int((112.98-93.02)*SR);mu[i:]=st[i+d:N+d]   # derniere note sur les volets qui claquent (93 s)
env=np.interp(tt,[0,36.15,36.22,42.85,42.95,68.2,69.6,75.4,75.6,94.0,94.45],[1,1,0,0,1,1,0,0,1,1,0])
b=int(.02*SR);p=np.convolve(vo**2,np.ones(b)/b,'same')**.5;w_=int(.3*SR);act=np.convolve((p>.012).astype(float),np.ones(w_)/w_,'same');duck=1-.60*np.clip(act*1.6,0,1)
rms=lambda x:np.sqrt(np.mean(x[np.abs(x)>.02]**2))
voix=vo*(.17/rms(vo));m2=mu*(.085/rms(mu))*(env*duck)[:,None]
fd=1-.72*np.clip(act*1.6,0,1);f2=fx*.8*fd
mix=(voix+f2)[:,None]+m2
e=lambda x,a,b_:20*np.log10(np.sqrt(np.mean(x[int(a*SR):int(b_*SR)]**2))+1e-9)
print('voix/musique pendant la parole',round(e(voix,10,15)),round(e(m2,10,15)),'| musique seule',round(e(m2,17,18)))
print('voix/bruitages au naufrage',round(e(voix,66.3,69)),round(e(fx*.8,66.3,69)),'->',round(e(f2,66.3,69)))
mix=np.tanh(mix*1.0/.9)*.9
w=wave.open('t/ep2.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes());print('ok',len(mix)/SR)