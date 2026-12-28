# Roughness maps raccordables des surfaces proches de la caméra, en niveaux de gris.
#   blender -b --python brillance_textures.py -- DOSSIER_TEXTURES [carte ...]
# Gris moyen (128) = roughness de la matière inchangée · plus clair = plus mat · plus sombre = plus brillant.
import sys,os,zlib,struct
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from relief_textures import grille,bruit,lisse,dou
# carte : largeur et hauteur du carreau (m), taille du détail (m, sert à l'effacement au loin), pixels par mètre
CARTES=dict(doigts=(.8,.8,.006,1280),poli=(2,2,.008,1024),passage=(8,8,.020,256),humide=(8,8,.020,256))
def _tampon(c,T,x,y,r,f,op=np.maximum):   # pose f(dx,dy) autour de (x,y), en bouclant sur les bords du carreau
    p=T[3];h,w=c.shape;s=int(r*p)+2;i=int(x*p);j=int(y*p);q,t=np.meshgrid(np.arange(-s,s+1)/p,np.arange(-s,s+1)/p);k=np.ix_((j+np.arange(-s,s+1))%h,(i+np.arange(-s,s+1))%w);c[k]=op(c[k],f(q,t))
def _tour(q,t,a):return q*np.cos(a)+t*np.sin(a),-q*np.sin(a)+t*np.cos(a)
def carte(n,T,g):   # de -1 (plus brillant) à 1 (plus mat)
    if n=='doigts':T=(.5,.5,0,2048)   # dessiné à taille réelle, posé 1,6 fois plus grand : les personnages ont de grosses mains
    X,Y,p=grille(T)
    if n=='doigts':   # film gras, empreintes par groupes de doigts, traînées
        c=np.zeros_like(X);appui=dou(bruit(T,.006,.006,g),-1.6,.4)
        def doigt(x,y,a,e):
            la,lo=.0088*e,.0126*e;s1,s2,ph=g.uniform(-.3,.3),g.uniform(.15,.5),g.uniform(0,6)
            def f(q,t):
                u,v=_tour(q,t,a);bord=1-dou(np.hypot(u/la,v/lo),.72,1.05);r=np.hypot(u*1.25+.0012*np.sin(v*420+ph),(v+.003*s1*20*.05)*(1-.35*s2));return bord*(.62+.38*np.cos(2*np.pi*r/.0019))
            _tampon(c,T,x,y,.016*e,f)
        for k in range(9):
            x,y,a=g.uniform(0,T[0]),g.uniform(0,T[1]),g.uniform(0,2*np.pi)
            for i in range(int(g.integers(1,5))):d=(i-1)*.0215;doigt((x+d*np.cos(a)+g.normal(0,.002))%T[0],(y+d*np.sin(a)-.005*(i-1)**2+g.normal(0,.002))%T[1],a+g.normal(0,.12),g.uniform(.88,1.12))
        c*=.35+.65*appui;tr=np.zeros_like(X)
        for k in range(5):   # traînées : doigt glissé
            a,L,b=g.uniform(0,2*np.pi),g.uniform(.030,.055),g.uniform(.006,.009);ph=g.uniform(0,6,5)
            def f(q,t):u,v=_tour(q,t,a);s=.72+.28*sum(np.sin(v*w+z) for w,z in zip((1500,2300,3100,4100,900),ph))/2.2;return .62*s*(1-dou(np.abs(v)/b,.55,1))*(1-dou(np.abs(u)/L,.35,1))
            _tampon(tr,T,g.uniform(0,T[0]),g.uniform(0,T[1]),.06,f)
        return np.maximum(np.maximum(c,tr),.26*dou(bruit(T,.075,.075,g),.1,1.7))
    if n in('poli','passage'):   # plages lustrées par les mains ou les pas, puis rayures fines plus mates
        k=1 if n=='poli' else 5;z=bruit(T,.26*k,.15*k,g)+.35*bruit(T,.07*k,.05*k,g);c=-.95*np.clip((z+.5)/3.2,0,1)**1.15+.28*np.clip((-z-.4)/2.6,0,1);r=np.zeros_like(X)
        for i in range(150 if n=='poli' else 260):
            a=g.normal(0,.35) if g.random()<.7 else g.uniform(0,np.pi);L=g.uniform(.02,.11)*(1 if n=='poli' else 3.5);b=.0011 if n=='poli' else .0055;m=g.uniform(.35,.95);cb=g.uniform(-2,2)
            def f(q,t):u,v=_tour(q,t,a);v=v+cb*u*u;return m*np.exp(-(v/b)**2)*(1-dou(np.abs(u)/L,.5,1))
            _tampon(r,T,g.uniform(0,T[0]),g.uniform(0,T[1]),L,f)
        return c+r*.75
    if n=='humide':   # flaques au bord net, halo humide, éclaboussures autour
        z=bruit(T,1.5,1.2,g)+.42*bruit(T,.40,.34,g)+.16*bruit(T,.10,.09,g);fl=dou(z,.62,.74);halo=.50*dou(z,-.20,.66);e=np.zeros_like(X)
        for i in range(1500):
            x,y=g.uniform(0,T[0]),g.uniform(0,T[1]);v=z[int(y*p)%z.shape[0],int(x*p)%z.shape[1]]
            if -.35<v<.62 and g.random()<.35+v:r=g.uniform(.008,.034);_tampon(e,T,x,y,r*1.2,lambda q,t:.85*(1-dou(np.hypot(q,t)/r,.75,1.05)))
        return -np.maximum(np.maximum(fl,halo),e)
def _png(f,a):   # PNG 8 bits en niveaux de gris, sans métadonnées
    h,w=a.shape;b=a.astype(np.int16);d=np.empty((h,w+1),np.uint8);d[:,0]=1;d[:,1]=b[:,0];d[:,2:]=(b[:,1:]-b[:,:-1])&255
    c=lambda t,x:struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x));open(f,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+c(b'IDAT',zlib.compress(d.tobytes(),9))+c(b'IEND',b''))
def ecrire(n,dossier):
    T=CARTES[n];c=np.clip(carte(n,T,np.random.default_rng(sum(map(ord,n))*7919)),-1,1);a=np.clip(np.rint(127.5+127.5*c+.01),0,255).astype(np.uint8);f=os.path.join(dossier,f'brillance_{n}.png');_png(f,a[::-1])   # le PNG commence par le haut
    print(f'## {n:8s} {a.shape[1]}x{a.shape[0]} moyenne {a.mean():.0f} | plus mat {100*(a>140).mean():.0f} % | plus brillant {100*(a<115).mean():.0f} % | {os.path.getsize(f)/1e6:.2f} Mo',flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];os.makedirs(a[0],exist_ok=True)
    for n in a[1:] or CARTES:ecrire(n,a[0])
