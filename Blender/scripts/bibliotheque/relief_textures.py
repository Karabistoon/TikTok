# Normal maps raccordables de la bibliothèque, une par motif, calculées à partir d'une carte de hauteur en mètres.
#   blender -b --python relief_textures.py -- DOSSIER_TEXTURES [motif ...]
# Densité commune : 1024 pixels par mètre (256 pour l'eau, dont les vagues sont bien plus larges). Convention OpenGL (vert vers le haut).
import bpy,sys,os
import numpy as np
PPM=1024
# motif : largeur et hauteur du carreau (m), taille du plus petit détail utile (m, sert à l'atténuation au loin), pixels par mètre
MOTIFS=dict(bois=(2,1,.007),joints=(2,1,.040),brique=(2,1,.022),toit=(1,1,.030),chaume=(1,1,.009),enduit=(1,1,.030),pierre=(1,1,.016),roche=(1,1,.045),
 metal=(1,1,.035),toles=(2,1,.022),toile=(1,1,.0156),tissu=(1,1,.0104),feuilles=(1,1,.045),herbe=(1,1,.014),sable=(1,1,.040),eau=(4,4,.16,256),plumes=(1,1,.020),ecailles=(1,1,.010))   # plumes et écailles : Coucou
def grille(T):
    p=T[3] if len(T)>3 else PPM;w,h=int(T[0]*p),int(T[1]*p);x=(np.arange(w)+.5)/p;y=(np.arange(h)+.5)/p;return (*np.meshgrid(x,y),p)
def bruit(T,lx,ly,g,pente=0):   # bruit périodique, longueurs de corrélation lx et ly en mètres, écart type 1
    p=T[3] if len(T)>3 else PPM;w,h=int(T[0]*p),int(T[1]*p);fx=np.fft.rfftfreq(w,1/p);fy=np.fft.fftfreq(h,1/p)[:,None]
    q=(fx*lx)**2+(fy*ly)**2;f=np.exp(-q*2.5) if not pente else (1+q*4)**(-pente/2);f=f*(q>0)
    a=np.fft.irfft2(np.fft.rfft2(g.standard_normal((h,w)))*f,s=(h,w));return a/a.std()
def lisse(a,T,l):   # flou gaussien périodique de largeur l (m)
    p=T[3] if len(T)>3 else PPM;h,w=a.shape;fx=np.fft.rfftfreq(w,1/p);fy=np.fft.fftfreq(h,1/p)[:,None];return np.fft.irfft2(np.fft.rfft2(a)*np.exp(-2*(np.pi*l)**2*(fx**2+fy**2)),s=(h,w))
def lire(a,x,y,T):   # lecture bilinéaire périodique
    p=T[3] if len(T)>3 else PPM;h,w=a.shape;x=x*p-.5;y=y*p-.5;i=np.floor(x).astype(int);j=np.floor(y).astype(int);u=x-i;v=y-j
    return (a[j%h,i%w]*(1-u)+a[j%h,(i+1)%w]*u)*(1-v)+(a[(j+1)%h,i%w]*(1-u)+a[(j+1)%h,(i+1)%w]*u)*v
def dou(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def blocs(T,X,Y,haut,larg,g,irr=0,decal=.5):   # appareil en rangées : distance au bord et numéro de chaque bloc
    r=np.floor(Y/haut).astype(int);nr=round(T[1]/haut);n=round(T[0]/larg);D=np.empty_like(X);I=np.empty_like(r);U=np.empty_like(X)
    for k in range(nr):
        c=np.arange(n)*larg+(decal*larg if k%2 else 0)+g.uniform(-irr,irr,n)*larg;c=np.sort(c%T[0]);m=r==k;x=X[m];i=np.searchsorted(c,x)-1;g0=np.where(i<0,c[-1]-T[0],c[i]);d=np.where(i+1<n,c[(i+1)%n],c[0]+T[0]);d=np.where(i<0,c[0],d)
        D[m]=np.minimum(x-g0,d-x);U[m]=x-(g0+d)/2;I[m]=k*n+i%n
    y=Y-r*haut;return D,np.minimum(y,haut-y),I,U,y-haut/2
def creux(dx,dy,joint,bord):   # profil d'un joint : fond plat puis arête adoucie, angles arrondis
    a=np.clip((joint+bord-dx)/bord,0,None);b=np.clip((joint+bord-dy)/bord,0,None);return -dou(np.hypot(a,b),0,1)
def hauteur(n,T,g):   # hauteur en mètres
    X,Y,p=grille(T)
    if n=='bois':   # fibres dans le sens U : veines larges, fil serré, pores en creux
        o=bruit(T,.9,.16,g)*.012;y=Y+o;veine=lire(bruit(T,1.1,.034,g),X,y,T);fil=lire(bruit(T,.42,.0075,g),X,y,T);pore=lire(bruit(T,.13,.0050,g),X,y,T)
        return .00075*veine+.00036*fil-.00075*dou(pore,1.2,2.4)
    if n=='joints':   # pierres de taille, 50 x 25 cm
        dx,dy,i,u,v=blocs(T,X,Y,.25,.5,g,.10);t=g.uniform(-1,1,(3,99));c=creux(dx,dy,.005,.022);return .0095*c+.006*(t[0][i]*u+t[1][i]*v*1.4)*(1+c)+.0011*bruit(T,.10,.10,g)+.00030*bruit(T,.02,.02,g)
    if n=='brique':   # 40 x 12,5 cm, proche des briques modélisées de la bibliothèque
        dx,dy,i,u,v=blocs(T,X,Y,.125,.4,g);t=g.uniform(-1,1,(3,99));c=creux(dx,dy,.0045,.012);return .0062*c+.0036*(t[0][i]*u+t[1][i]*v*2)*(1+c)+.00045*bruit(T,.03,.03,g)+.00020*bruit(T,.010,.010,g)
    if n=='toit':   # tuiles plates en rangées de 25 cm, bord bas en surépaisseur (V monte vers le faîte)
        dx,dy,i,u,v=blocs(T,X,Y,.25,.2,g,.05);y=Y%.25;t=g.uniform(-1,1,(3,99));return .011*(1-y/.25)*dou(y,0,.014)+.0040*creux(dx,np.full_like(dx,9),.003,.010)*dou(y,0,.02)+.008*t[0][i]*u+.0005*bruit(T,.05,.03,g)
    if n=='chaume':   # brins couchés dans le sens de la pente (V)
        o=bruit(T,.12,.5,g)*.010;x=X+o;return .0016*lire(bruit(T,.011,.30,g),x,Y,T)+.0011*lire(bruit(T,.0065,.12,g),x,Y,T)+.0020*bruit(T,.05,.16,g)
    if n=='enduit':return .0011*bruit(T,.16,.10,g)+.00042*bruit(T,.045,.030,g)+.00010*bruit(T,.010,.010,g)-.0006*dou(bruit(T,.035,.022,g),1.3,2.6)
    if n=='pierre':   # pierre piquée : petits creux
        return .00070*bruit(T,.060,.060,g)-.0011*dou(bruit(T,.017,.017,g),.9,2.4)+.00018*bruit(T,.009,.009,g)
    if n=='roche':   # facettes et fissures
        return .0050*bruit(T,.30,.30,g,1.9)+.0075*np.sqrt(bruit(T,.26,.20,g)**2+.01)+.0026*np.sqrt(bruit(T,.10,.08,g)**2+.02)+.00030*bruit(T,.022,.022,g)
    if n=='metal':return .00042*bruit(T,.11,.11,g)+.00016*bruit(T,.045,.045,g)
    if n=='toles':   # plaques de 1 m x 50 cm, bords à recouvrement et rivets
        dx,dy,i,u,v=blocs(T,X,Y,.5,1,g);h=.0030*creux(dx,dy,.0015,.007);pas=.0625
        for a,b in((dy,X),(dx,Y)):h=np.maximum(h,.0042*np.sqrt(np.clip(1-((a-.034)**2+((b+pas/2)%pas-pas/2)**2)/.0095**2,0,None))*(np.minimum(dx,dy)>.02))
        return h+.00035*bruit(T,.20,.20,g)
    if n=='toile':   # armure toile : un fil dessus, un fil dessous (fils de 7,8 mm)
        f=1/128;a,b=X/f,Y/f;c=np.sin(np.pi*a)*np.sin(np.pi*b);tr=np.abs(np.sin(np.pi*b))**.7*(.5+.5*np.sin(np.pi*(a+.5))*np.where(np.floor(b)%2>0,1,-1));ch=np.abs(np.sin(np.pi*a))**.7*(.5-.5*np.sin(np.pi*(b+.5))*np.where(np.floor(a)%2>0,1,-1))
        return .0021*np.maximum(tr,ch)*(1+.12*bruit(T,.18,.012,g))+.0011*bruit(T,.14,.10,g)
    if n=='tissu':   # sergé : côtes obliques, plus fin que la toile
        f=1/96;d=(X+Y)/f;return .0013*np.abs(np.sin(np.pi*d))**.8*(1+.15*np.sin(2*np.pi*(X-Y)/f*2))*(1+.10*bruit(T,.05,.05,g))+.0009*bruit(T,.12,.12,g)
    if n in('feuilles','herbe'):   # petites feuilles bombées, ou brins d'herbe, qui se recouvrent
        h=np.zeros_like(X);nb,L,l0,e0=(1300,.054,.030,.0085) if n=='feuilles' else (5200,.055,.0062,.0048)
        for k in range(nb):
            cx,cy,a,z=g.uniform(0,1),g.uniform(0,1),g.uniform(0,2*np.pi),g.uniform(0,.006);l,m=L*g.uniform(.8,1.25),l0*g.uniform(.8,1.2);s=int(l*p)+2;i=(np.arange(-s,s+1)+int(cx*p))%X.shape[1];j=(np.arange(-s,s+1)+int(cy*p))%X.shape[0];q,r=np.meshgrid(np.arange(-s,s+1)/p,np.arange(-s,s+1)/p)
            u=q*np.cos(a)+r*np.sin(a);v=-q*np.sin(a)+r*np.cos(a);e=1-(u/l)**2-(v/m)**2*(1+.35*u/l);f=z+e0*np.sqrt(np.clip(e,0,None)+.02)-(.0011*np.exp(-(v/.0040)**2) if n=='feuilles' else 0);w=np.ix_(j,i);h[w]=np.where(e>0,np.maximum(h[w],f),h[w])
        return lisse(h,T,.0022)
    if n=='sable':   # rides de vent, sept ondulations par mètre
        o=bruit(T,.45,.45,g)*.028;s=(Y+o)*7;return .0045*(np.sin(2*np.pi*s)+.28*np.sin(4*np.pi*s+.9))*(.75+.25*np.tanh(bruit(T,.4,.4,g)))+.00016*bruit(T,.010,.010,g)
    if n=='plumes':   # plumes en rangs serrés : pointe vers le bas (-V), chacune passe sur celle d'en dessous
        nx,ny=25,22;px,py=1/nx,1/ny;h=np.full_like(X,-1.);J=g.uniform(-1,1,(4,ny,nx));r0=np.floor(Y/py).astype(int);fait=np.zeros(X.shape,bool)
        for k in range(1,-3,-1):   # du rang du dessus au rang du dessous ; la première plume qui couvre le point gagne
            r=r0+k;q=r%ny;c=np.round(X/px-.5*(q%2)).astype(int);i=c%nx;x=X-(c+.5*(q%2))*px-J[0][q,i]*.10*px;y=Y-r*py-J[1][q,i]*.12*py
            l=.62*px;t=np.clip(y/(1.0*py),0,1);b=l*np.sqrt(np.clip(1-(1-t)**2,0,1));ok=(np.abs(x)<b)&(y>0)&(y<3*py)&~fait
            z=.0030*(1-y/(3*py))+.0026*(1-(x/l)**2)-.0008*np.exp(-(x/.0014)**2)+.00034*np.sin(2*np.pi*(y+np.abs(x)*1.3)/.0064)+J[2][q,i]*.00035+J[3][q,i]*x*.03;h=np.where(ok,z,h);fait|=ok
        return lisse(np.where(fait,h,0),T,.0016)
    if n=='ecailles':   # pattes d'oiseau : plaques larges et courtes, bombées
        dx,dy,i,u,v=blocs(T,X,Y,1/48,1/8,g,.08);return .0024*creux(dx,dy,.0006,.0065)+.0004*(1-(v*96)**2)+.00012*bruit(T,.012,.012,g)
    if n=='eau':return .020*bruit(T,1.5,.75,g)+.0075*bruit(T,.62,.36,g)+.0022*bruit(T,.28,.22,g)
def normale(h,p):   # dérivées centrées périodiques
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*p/2;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*p/2;n=np.stack([-gx,-gy,np.ones_like(h)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True),np.hypot(gx,gy)
def ecrire(n,dossier):
    T=MOTIFS[n];g=np.random.default_rng(sum(map(ord,n))*7919);T_=(T[0],T[1],T[2])+T[3:];h=hauteur(n,T_,g);N,s=normale(h,T[3] if len(T)>3 else PPM);H,L=h.shape
    a=np.ones((H,L,4),np.float32);a[...,:3]=N*.5+.5;i=bpy.data.images.new('relief_'+n,L,H,alpha=False,float_buffer=False);i.colorspace_settings.name='Non-Color';i.pixels.foreach_set(a.ravel());f=os.path.join(dossier,f'relief_{n}.png');i.file_format='PNG';i.filepath_raw=f;i.save();bpy.data.images.remove(i)
    print(f'## {n:9s} {L}x{H} pente moyenne {s.mean():.3f} p99 {np.percentile(s,99):.2f} {os.path.getsize(f)/1e6:.2f} Mo',flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];os.makedirs(a[0],exist_ok=True)
    for n in a[1:] or MOTIFS:ecrire(n,a[0])
