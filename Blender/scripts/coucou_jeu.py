# Faire jouer Coucou dans n'importe quelle scène : mêmes gestes que dans l'introduction, en secondes au lieu d'images.
#   import coucou_jeu; c = coucou_jeu.Coucou((0, 0, 0), rz=-10); c.repos(0); c.paupieres(1.2, 'grand'); c.tete(1.4, (0, 0, 25))
# Angles : tete (x : + baisse, y : penche, z : + tourne vers la droite de l'écran quand il est de face). ailes : -62 fermées, -38 repos, 64 levées.
# Le toit et les volets cachent la tête au-delà de 30° de rotation : préférer le corps entier (poser) pour regarder derrière lui.
import bpy,os
from math import radians as rad
RACINE=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));FICHIER=os.path.join(RACINE,'Personnages','coucou.blend');FPS=24
PAUP={'blase':((0,0,0),(0,0,0),1),'grand':((0,.09,.03),(0,0,0),(.75,.75,.45)),'ferme':((0,-.012,-.075),(0,0,0),(1.0,1.02,2.0)),'triste':((0,0,.012),(0,22,0),1)}
def image(t):return int(round(t*FPS))+1
class Coucou:
    def __init__(c,loc=(0,0,0),rz=0,s=1,parent=None):
        with bpy.data.libraries.load(FICHIER) as(a,b):b.objects=['Squelette','Coucou']
        for o in b.objects:bpy.context.scene.collection.objects.link(o)
        c.r=b.objects[0];c.P=c.r.pose.bones;c.r.animation_data_create().action=bpy.data.actions.new('coucou_jeu');c.r.parent=parent;c.r.location=loc;c.r.rotation_euler=(0,0,rad(rz));c.r.scale=(s,)*3;c.s=s;c.loc=tuple(loc);c.rz=rz
    def K(c,b,t,loc=None,rot=None,sc=None):
        p=c.P[b];f=image(t)
        if loc is not None:p.location=loc;p.keyframe_insert('location',frame=f)
        if rot is not None:p.rotation_euler=[rad(a) for a in rot];p.keyframe_insert('rotation_euler',frame=f)
        if sc is not None:p.scale=sc if hasattr(sc,'__len__') else(sc,)*3;p.keyframe_insert('scale',frame=f)
    def paupieres(c,t,g,d=None):   # d : l'autre œil, pour un clin d'œil
        for L,m,s in(('G',g,1),('D',d or g,-1)):l,r,k=PAUP[m];c.K('paup'+L,t,l,(r[0],s*r[1],r[2]),k)
    def regard(c,t,x=0,z=0,k=1):
        for L in'GD':c.K('pup'+L,t,(x,0,z),None,k)
    def ailes(c,t,a,b=None):c.K('aileG',t,None,(0,-a,0));c.K('aileD',t,None,(0,a if b is None else b,0))
    def volets(c,t,o,o2=None):
        for L,s,x in(('G',-1,o),('D',1,o if o2 is None else o2)):c.K('volet'+L,t,None,(0,0,s*132*x),(1-.86*min(1,x),1,1-.25*min(1,x)))
    def tete(c,t,rot=(0,0,0),dy=0,o=1):   # o : 1 sortie, 0 rentrée
        c.K('tete',t,(0,(1-o)*.42+dy,-(1-o)*.05),rot,.62+.38*o);c.K('cou',t,(0,(1-o)*.22+dy*.5,0),None,(.6+.4*o,.6+.4*o-dy*2,.6+.4*o))
    def aiguilles(c,t,h=-52,m=60):c.K('aigH',t,None,(0,h,0));c.K('aigM',t,None,(0,m,0))
    def bec(c,t,a):c.K('bec',t,None,(a,0,0))
    def maison(c,t,z=0,rot=0,sc=1):c.K('maison',t,(0,0,z),(0,rot,0),sc)
    def poser(c,t,loc=None,rz=None):   # place le corps entier
        if loc is not None:c.loc=tuple(loc)
        if rz is not None:c.rz=rz
        c.r.location=c.loc;c.r.rotation_euler=(0,0,rad(c.rz))
        for p in('location','rotation_euler'):c.r.keyframe_insert(p,frame=image(t))
    def repos(c,t,m='blase'):
        c.paupieres(t,m);c.regard(t);c.ailes(t,-38);c.volets(t,1);c.tete(t);c.aiguilles(t);c.bec(t,0);c.maison(t);c.K('racine',t,(0,0,0),(0,0,0),1);c.K('cle',t,None,(0,0,0));c.K('balancier',t,None,(0,0,0));c.poser(t)
        for L in'GD':c.K('patte'+L,t,(0,0,0),(0,0,0),1)
    def ferme(c,t):c.repos(t,'grand');c.volets(t,0);c.tete(t,o=0);c.ailes(t,-62)
    def sortir(c,t):   # volets fermés à t, sorti un quart de seconde plus tard
        c.ferme(t);c.volets(t+.12,0);c.volets(t+.25,1.12);c.volets(t+.40,1);c.tete(t+.17,o=0);c.tete(t+.33,(-6,0,0),-.12);c.tete(t+.52);c.ailes(t+.17,-62);c.ailes(t+.35,48);c.ailes(t+.72,-38)
    def balancer(c,t0,t1,pas=.42):
        for i in range(int((t1-t0)/pas)+1):c.K('balancier',t0+i*pas,None,(0,14 if i%2 else -14,0))
    def cligner(c,t,m='blase'):c.paupieres(t,m);c.paupieres(t+.08,'ferme');c.paupieres(t+.18,m)
    def sursaut(c,t,k=1):   # un choc à côté de lui
        c.maison(t);c.maison(t+.08,.06*k,0,(.96,.96,1.07));c.maison(t+.2,0,0,(1.05,1.05,.94));c.maison(t+.34)
    def marcher(c,t0,t1,a,b,rz,pas=.21):   # il se dandine
        n=max(2,round((t1-t0)/pas))
        for i in range(n+1):
            q=i/n;t=t0+(t1-t0)*q;m=0<i<n;c.poser(t,[u+(v-u)*q for u,v in zip(a,b)],rz);c.K('racine',t,(0,0,0),(0,(6 if i%2 else -6) if m else 0,0),1)
            for L,s in(('G',1),('D',-1)):c.K('patte'+L,t,None,((22 if i%2 else -22)*s if m else 0,0,0),1)
