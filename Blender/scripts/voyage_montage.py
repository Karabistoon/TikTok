import numpy as np,wave,math,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920
fp=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if f.endswith('LiberationSans-Bold.ttf') or f.endswith('DejaVuSans-Bold.ttf')][0]
A,B_=(59,55,144),(23,120,160);CX,CY=540,1010
def z(f):
    k=[(1,0),(40,0),(43,.25),(52,.62),(61,.25),(64,0),(200,0)]
    for (a,x),(b,y) in zip(k,k[1:]):
        if a<=f<=b:return x+(y-x)*(f-a)/(b-a)
for f in range(1,121,2):
    im=Image.new('RGB',(W,H),A);d=ImageDraw.Draw(im)
    p=max(0,min(1,(f-47)/9));p=p*p*(3-2*p)
    if p>0:R=1300*p;d.ellipse((CX-R,CY-R,CX+R,CY+R),fill=B_)
    if 39<=f<=64:
        k=min(1,(f-39)/6)*min(1,(64-f)/6)
        for q,c in enumerate(((255,196,46),(24,170,155),(190,130,255),(255,255,255))):
            pts=[]
            for i in range(90):
                a=2*math.pi*q/4+i*.09-f*.22;r=250+i*7.5*k;pts.append((CX+r*math.cos(a),CY-20+r*math.sin(a)))
            d.line(pts,fill=tuple(int(c[j]*k+(A if p<.5 else B_)[j]*(1-k)) for j in range(3)),width=int(16*k)+1,joint='curve')
    t=max(0,min(1,(f-40)/22));t=t*t*(3-2*t);yr=round(2026-398*t);sz=230
    if 62<=f<=70:sz=int(230*(1+.22*math.sin(math.pi*(f-62)/8)))
    F=ImageFont.truetype(fp,sz);s=str(yr);w=d.textlength(s,font=F);yo=0 if not 40<f<62 else int(9*math.sin(f*2.1))
    h=z(f);sh=Image.new('L',(W//4,H//4),0);r=230*(1-.45*h);ImageDraw.Draw(sh).ellipse(((CX-r)/4,(1530-r*.17)/4,(CX+r)/4,(1530+r*.17)/4),fill=int(110*(1-.6*h)));sh=sh.filter(ImageFilter.GaussianBlur(7)).resize((W,H));im.paste((0,0,0),(0,0),sh)
    m=Image.open(f't/v/{f:04d}.png').convert('RGBA').resize((W,H),Image.LANCZOS);im.paste(m,(0,0),m);ImageDraw.Draw(im).text((CX-w/2,330-sz/2+yo),s,font=F,fill=(255,255,255),stroke_width=10 if 40<f<64 else 0,stroke_fill=(30,27,80));im.save(f't/w/{(f-1)//2:04d}.jpg',quality=95)
SR=44100;N=int(5*SR);a=np.zeros(N);rng=np.random.default_rng(1)
def add(y,f,g):i=int((f-1)/24*SR);e=min(N,i+len(y));a[i:e]+=y[:e-i]*g
def tick(fr):n=int(.05*SR);x=np.arange(n)/SR;return (np.sin(2*np.pi*fr*x)+.4*np.sin(2*np.pi*fr*2.7*x))*np.exp(-x*130)
for i,f in enumerate((1,9,17)):add(tick(1900 if i%2 else 1500),f,.30)
f=23.
while f<40:add(tick(1700),f,.28);f+=max(.7,3-(f-23)*.15)
n=int(1.0*SR);x=np.arange(n)/SR;fq=180+620*np.sin(np.pi*x/1.0)**2;y=np.sin(2*np.pi*np.cumsum(fq)/SR)*np.sin(np.pi*x)**1.2;nz=np.convolve(rng.normal(0,1,n),np.ones(24)/24,'same')*np.sin(np.pi*x)**1.5;add(y*.35+nz*1.2,40,.34)
def thud(f0,dur=.22):n=int(dur*SR);x=np.arange(n)/SR;return np.sin(2*np.pi*(f0*x+18*(1-np.exp(-x*30))/30))*np.exp(-x*20)+.25*rng.normal(0,1,n)*np.exp(-x*90)
add(thud(150),39,.55);add(thud(75,.35),63,.8);add(thud(210),76,.4)
def flute(fr,dur):
    n=int(dur*SR);x=np.arange(n)/SR;e=np.minimum(1,x/.025)*np.minimum(1,(dur-x)/.09);return (np.sin(2*np.pi*fr*x)+.22*np.sin(4*np.pi*fr*x)+.08*np.sin(6*np.pi*fr*x)+.05*rng.normal(0,1,n))*e
add(flute(740,.20),77,.42);add(flute(587,.34),86,.42)
for k in(.11,.19):s=int(k*SR);a[s:]+=.16*a[:-s]
for i,f in enumerate((102,112)):add(tick(1900 if i%2 else 1500),f,.30)
a/=np.abs(a).max()/.8;w=wave.open('t/voyage.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype('<i2').tobytes())
