# Épisode 2, la guerre des émeus : construit et anime les plans, un fichier Blender par plan, calés sur minutage.json.
# Depuis la racine du projet (l'introduction, elle, vient de intro.py) :
#   blender -b -P Blender/scripts/emeus_episode.py -- toutes                  construit tout dans Scènes/
#   blender -b -P Blender/scripts/emeus_episode.py -- 9_camion test=.5,2 sortie=/tmp   construit un plan et rend des images test
#   options : rendu (vidéo du plan), pct=50 (taille des tests), sans=particules,flou
import bpy,sys,os,random
from math import radians as rad,sin,cos,pi,degrees,atan2
from mathutils import Vector as V
ICI=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[ICI,os.path.join(ICI,'..','..','Bibliothèque')]
import bibliotheque as B,emeus_minutage as TT,intro
from bibliotheque import prendre as p,jouer,aller
from coucou_jeu import Coucou,image as im
from intro import lin,courbes
FPS=24;SC=os.path.join(TT.EP,'Scènes');T0,DUREE,DEBUT,phrase=TT.T0,TT.DUREE,TT.DEBUT,TT.phrase

# --- décor commun ----------------------------------------------------------------------------------------------------
def uni(n,h,r=.85,e=0):
    m=bpy.data.materials.get(n)
    if m:return m
    m=bpy.data.materials.new(n);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=lin(h);b.inputs['Roughness'].default_value=r;m.diffuse_color=lin(h)
    if e:b.inputs['Emission Color'].default_value=lin(h);b.inputs['Emission Strength'].default_value=e
    return m
def nuance(n,a,b,taille,etire=(1,1,1)):   # deux teintes mêlées par un bruit, calé sur le monde
    m=bpy.data.materials.get(n)
    if m:return m
    m=uni(n,a,.95);t=m.node_tree;N=t.nodes.new;s=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');g=N('ShaderNodeNewGeometry');mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=etire;x=N('ShaderNodeTexNoise');x.inputs['Scale'].default_value=taille;x.inputs['Detail'].default_value=5;k=N('ShaderNodeMix');k.data_type='RGBA';k.inputs[6].default_value=lin(a);k.inputs[7].default_value=lin(b);r=N('ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.65
    J=t.links.new;J(g.outputs['Position'],mp.inputs[0]);J(mp.outputs[0],x.inputs['Vector']);J(x.outputs[0],r.inputs[0]);J(r.outputs[0],k.inputs[0]);J(k.outputs[2],s.inputs['Base Color']);return m
def objet(n,v,f,m,lisse=True):
    d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.materials.append(m);d.polygons.foreach_set('use_smooth',[lisse]*len(f));d.update();o=bpy.data.objects.new(n,d);bpy.context.scene.collection.objects.link(o);return o
def nappe(n,x0,x1,y0,y1,z,m,pas=3,bosse=0,jupe=False):
    X=max(1,int((x1-x0)/pas));Y=max(1,int((y1-y0)/pas));P=[(x0+(x1-x0)*i/X,y0+(y1-y0)*j/Y,z+bosse*(sin(i*.9+j*.4)+sin(j*1.3-i*.35))/2) for j in range(Y+1) for i in range(X+1)]
    if jupe:P=[(x,y0-.02,-.1) for x,_,_ in P[:X+1]]+P;Y+=1
    return objet(n,P,[(j*(X+1)+i,j*(X+1)+i+1,(j+1)*(X+1)+i+1,(j+1)*(X+1)+i) for j in range(Y) for i in range(X)],m)
def boule(n,c,r,m,seg=32):
    R=seg//2;P=[(c[0]+r[0]*sin(pi*i/R)*cos(2*pi*j/seg),c[1]+r[1]*sin(pi*i/R)*sin(2*pi*j/seg),c[2]+r[2]*cos(pi*i/R)) for i in range(R+1) for j in range(seg)]
    return objet(n,P,[(i*seg+j,(i+1)*seg+j,(i+1)*seg+(j+1)%seg,i*seg+(j+1)%seg) for i in range(R) for j in range(seg)],m)
def ciel(haut='5FAFE4',bas='F4DDB2',force=1.):   # dégradé vu par la caméra ; la lumière vient de l'image HDRI de la bibliothèque
    w=bpy.data.worlds.new('Monde');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;N=t.nodes.new;J=t.links.new;b=next(x for x in t.nodes if x.type=='BACKGROUND');g=N('ShaderNodeTexCoord');s=N('ShaderNodeSeparateXYZ');r=N('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[1].default_value=-.02;r.inputs[2].default_value=.42;k=N('ShaderNodeMix');k.data_type='RGBA';k.inputs[6].default_value=lin(bas);k.inputs[7].default_value=lin(haut)
    J(g.outputs['Generated'],s.inputs[0]);J(s.outputs[2],r.inputs[0]);J(r.outputs[0],k.inputs[0]);J(k.outputs[2],b.inputs[0]);b.inputs[1].default_value=force
def soleil(d=(.5,.72,-.8),e=3.,c=(1,.93,.82)):
    l=bpy.data.lights.new('Soleil','SUN');l.energy=e;l.angle=rad(4);l.color=c;o=bpy.data.objects.new('Soleil',l);bpy.context.scene.collection.objects.link(o);o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler();return o
def sol(n,places):   # dalles soudées, grandes faces planes : lissées, elles prennent un dégradé et le raccord se voit
    L=[p(n,q) for q in places];bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    L[0].data=L[0].data.copy();bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join()
    for q in L[0].data.polygons:
        if q.area>1:q.use_smooth=False
    return L[0]
_B={}
def ble(places,g=random.Random(7),h=.85,loin=8):   # touffes de blé ; allégées au-delà de « loin » mètres de la caméra
    if 'pres' not in _B:
        o=p('Blé',(0,0,-50));_B['pres']=o;d=o.copy();d.data=o.data.copy();bpy.context.scene.collection.objects.link(d);m=d.modifiers.new('Allège','DECIMATE');m.ratio=.16;bpy.context.view_layer.update();e=bpy.data.meshes.new_from_object(d.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(d);e.name='Blé au loin';l=o.copy();l.data=e;l.modifiers.clear();bpy.context.scene.collection.objects.link(l);_B['loin']=l
    c=_B.get('cam',(0,-6))
    for x,y in places:
        o=_B['pres' if (x-c[0])**2+(y-c[1])**2<loin**2 else 'loin'].copy();bpy.context.scene.collection.objects.link(o);k=h*g.uniform(.86,1.12);o.location=(x,y,0);o.scale=(k*1.05,k*1.05,k);o.rotation_euler=(rad(g.uniform(-5,5)),rad(g.uniform(-5,5)),g.uniform(0,6.28))
def champ(x0,x1,y0,y1,pas=.5,sauf=lambda x,y:False,g=random.Random(11)):
    L=[];y=y0
    while y<y1:
        x=x0+g.uniform(0,pas)
        while x<x1:
            a,b=x+g.uniform(-.14,.14),y+g.uniform(-.14,.14)
            if not sauf(a,b):L.append((a,b))
            x+=pas
        y+=pas*.8
    return L
def cone(cam,cible,lens,marge=.8):   # ne garde que ce que la caméra peut voir
    a=atan2(cible[0]-cam[0],cible[1]-cam[1]);k=12*1080/1920/lens
    def f(x,y):
        dx,dy=x-cam[0],y-cam[1];l=dx*sin(a)+dy*cos(a);t=dx*cos(a)-dy*sin(a);return l>.4 and abs(t)<l*k+marge
    return f
def campagne(terre=(range(-2,3),range(-2,4)),arbres=((-7,30,2.2),(5.5,24,1.8),(12,38,2.6),(-13,42,2.4),(1.8,46,2.2)),bord=24,soir=False,centre=(0,0)):
    ciel(*(('6A79B8','FFB066',1.) if soir else ()));soleil(*(((-.75,-.55,-.22),3.2,(1,.62,.34)) if soir else ()))
    nappe('Terre',-60,60,-20,90,-.06,nuance('Terre sèche','B98B57','9C7044',.25),6)
    sol('Sol en terre',[(centre[0]+3.96*i,centre[1]+3.96*j,-.03) for i in terre[0] for j in terre[1]])
    nappe('Mer de blé',-70,70,bord,95,.70,nuance('Blé au loin','DDA94B','BF8A35',.5,(1,.35,1)),1.6,.10,jupe=True)
    for x,y,r in((-30,96,24),(8,104,30),(42,98,22)):boule('Colline sèche',(x,y,-3),(r*1.5,9,r*.36),nuance('Colline sèche','A89A5C','8C8450',.08))
    for x,y,s in arbres:p('Eucalyptus',(x,y,.2),(x*37)%360,s)
    if not soir:
        for x,y,z,s in((-12,80,27,5),(13,84,33,6),(-3,88,43,4.5)):p('Nuage',(x,y,z),0,s)
def cadrer(*plans):   # (seconde, position, cible, objectif)
    c=bpy.context.scene.camera
    for t,a,b,l in plans:c.location=a;c.rotation_euler=(V(b)-V(a)).to_track_quat('-Z','Y').to_euler();c.data.lens=l;c.keyframe_insert('location',frame=im(t));c.keyframe_insert('rotation_euler',frame=im(t));c.data.keyframe_insert('lens',frame=im(t))
def cle(o,t,loc=None,rot=None,s=None,mode=None):
    f=im(t)
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)
    if rot is not None:o.rotation_euler=[rad(a) for a in rot];o.keyframe_insert('rotation_euler',frame=f)
    if s is not None:o.scale=s if hasattr(s,'__len__') else(s,)*3;o.keyframe_insert('scale',frame=f)
    if mode:
        for c in courbes(o):
            for k in c.keyframe_points:k.interpolation=mode
def os_(r,b,t,rot):q=r.pose.bones[b];q.rotation_euler=[rad(a) for a in rot];q.keyframe_insert('rotation_euler',frame=im(t))
def surgir(o,t,loc,h=2.2,d=.16):   # monte de sous le blé avec un petit dépassement
    x,y,z=loc;cle(o,0,(x,y,z-h));cle(o,t,(x,y,z-h));cle(o,t+d,(x,y,z+.12));cle(o,t+d+.12,(x,y,z))
def tomber(o,t,loc,h=5,d=.22):x,y,z=loc;cle(o,0,(x,y,z+h));cle(o,t-d,(x,y,z+h));cle(o,t,(x,y,z),mode='LINEAR')
def eclore(o,t,s,d=.10):   # apparaît d'un coup, un peu trop grand, puis se cale
    cle(o,0,s=.001);cle(o,t,s=.001);cle(o,t+d,s=s*1.22);cle(o,t+d+.12,s=s)
def nombre(txt,c,s,t):
    e=bpy.data.objects.new('Nombre '+txt,None);bpy.context.scene.collection.objects.link(e);e.location=c;w=.47
    for i,ch in enumerate(txt):
        o=p("Point d'interrogation" if ch=='?' else 'Chiffre '+ch,((i-(len(txt)-1)/2)*w+(.10 if ch=='?' else 0),0,0),0,.60 if ch=='?' else 1);o.parent=e;o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(uni('Chiffres','A8371C',.5))
    eclore(e,t,s);return e
FIN=lambda:bpy.context.scene.frame_end+2
def emeu(loc,rz=0,s=1,anim='Oiseau_Repos',v=1,dec=0):r=p('Émeu',loc,rz,s);jouer(r,anim,1-dec,FIN()+dec,v) if anim else None;return r
def soldat(loc,rz=0,anim='Perso_Repos',v=1,dec=0):r=p('Soldat 1930',loc,rz);jouer(r,anim,1-dec,FIN()+dec,v) if anim else None;return r

# --- plans -----------------------------------------------------------------------------------------------------------
def accroche(D):
    _B['cam']=(.25,-3.7);campagne();v=cone((.25,-3.7),(0,0),38,.6);ble([q for q in champ(-6,6,-2.2,23,.46) if v(*q) and not(5.2<q[1]<8.6) and not(abs(q[0])<.42 and q[1]<.6)])
    r=emeu((0,0,0),0,1,None);t1=phrase(0,1)
    for t,a in((0,(66,0,4)),(.10,(66,0,4)),(.42,(-6,0,0)),(.60,(0,0,0)),(t1+.15,(0,0,0)),(t1+.55,(3,17,0)),(D,(3,17,0))):os_(r,'Tete',t,a)
    for k in range(12):   # il mâche en nous fixant
        t=.75+k*.24
        if t<t1:os_(r,'Tete',t,(4 if k%2 else -1,0,2 if k%4<2 else -2))
    for t,a in((0,(18,0,0)),(.10,(18,0,0)),(.45,(0,0,0))):os_(r,'Corps',t,a)
    s=p('Soldat 1930');aller(s,(3.4,7.0,0),(-4.2,6.4,0),im(1.1),im(3.3),'Perso_Panique',1.2)
    for i,(d,y) in enumerate(((.55,7.6),(.85,6.2),(1.2,7.2))):e=p('Émeu');aller(e,(3.6,y,0),(-4.4,y-.4,0),im(1.1+d),im(3.3+d*.8),'Oiseau_Course',1.5)
    cadrer((0,(.25,-3.7,1.62),(0,0,1.42),38),(D,(.12,-3.0,1.70),(0,0,1.52),38));return dict(sujet=r)
def champ_(D):
    a=DEBUT[2]-T0['2_champ'];c0,c1=(0,-5.7,1.75),(0,-8.4,3.5);_B['cam']=(0,-6.5);campagne();v=cone(c1,(0,6),28,.6)
    ble([q for q in champ(-7,7,-5.2,23.5,.47) if v(*q) and not(q[0]**2+q[1]**2<.95**2) and not(abs(q[0])<.85 and -3.0<q[1]<0) and not(abs(q[0])<1.6 and q[1]<-3.0)],loin=9)
    g=random.Random(5);n=a+1.15;e=p('Émeu',(1.10,1.0,0),-28);surgir(e,n,(1.10,1.0,0))
    for t,q in((0,(0,0,0)),(n+.3,(0,0,0)),(n+.6,(6,0,-20)),(n+1.4,(6,0,-20)),(n+1.7,(0,0,0))):os_(e,'Tete',t,q)
    P=[(-1.35,2.3),(.35,3.2),(1.9,3.6),(-.75,4.4),(-2.2,5.0),(1.2,5.4)];Q=[(g.uniform(-.34,.34)*(y+8.5),y) for y in[6.4+.42*i for i in range(40)]]
    for i,(x,y) in enumerate(P+Q):
        t=n+.55+.10*i if i<len(P) else n+1.05+.75*(i-len(P))/len(Q)+g.uniform(0,.15);r=p('Émeu',(x,y,0),g.uniform(-35,35),g.uniform(.92,1.08));jouer(r,'Oiseau_Repos',1-g.randint(0,60),FIN()+70);surgir(r,t,(x,y,0))
    c=Coucou();c.sortir(0);c.balancer(0,D);c.paupieres(a+.3,'grand');c.paupieres(a+.45,'blase');c.paupieres(n+.25,'blase');c.paupieres(n+.35,'grand');c.regard(n+.2);c.regard(n+.4,.035,0,.85);c.tete(n+.2);c.tete(n+.42,(0,0,26));c.tete(n+1.0,(0,0,26));c.tete(n+1.25,(0,0,-26));c.regard(n+1.0,.035,0,.85);c.regard(n+1.25,-.035,0,.85);c.tete(n+1.85,(0,0,-26));c.regard(n+1.85,-.035,0,.85);c.tete(n+2.1);c.regard(n+2.1);c.paupieres(n+2.05,'grand');c.paupieres(n+2.2,'triste');c.ailes(n+1.9,-38);c.ailes(n+2.2,-56)
    cadrer((0,c0,(0,0,1.18),30),(n+.45,(0,-5.9,1.8),(0,0,1.18),30),(n+1.7,c1,(0,3.0,.95),28),(D,(0,-8.6,3.6),(0,3.0,.95),28));return dict(sujet=c.r)
def ministre(D):
    a=DEBUT[3]-T0['3_ministre'];b=phrase(3,1)-T0['3_ministre'];ciel('5FAFE4','CFE6F2');soleil((.45,.8,-.75))
    for i in(-1,0,1):
        for j in(-1,0,1):p('Sol en parquet',(4*i,4*j-1,0))
        p('Mur lambrissé',(4*i,3.2,0));p('Mur à rayures',(4*i,3.2,2.49));p('Mur à rayures',(4*i,3.2,4.90))
    H=.95;P=[(x,y,z) for z in(0,H) for x,y in((-1.9,.55),(1.9,.55),(1.9,3.1),(-1.9,3.1))];objet('Estrade',P,[(0,1,5,4),(1,2,6,5),(3,0,4,7),(4,5,6,7)],uni('Estrade','7A4526',.45),False)
    p('Bureau',(0,1.05,H),0,1.15);p('Globe terrestre',(.74,1.05,H+.86),20,.8);p('Pile de livres',(-.72,1.1,H+.86),10,.7);p('Fenêtre avec rideaux',(-2.35,3.1,.6));p('Fenêtre avec rideaux',(2.35,3.1,.6))
    m=p("Homme d'affaires 1900",(0,1.9,H),0,1.05);jouer(m,'Perso_Réfléchit',1,im(b));jouer(m,'Perso_Repos',im(b),FIN())
    for t,x in((b-.05,0),(b+.12,20),(b+.28,-4),(b+.44,20),(b+.62,0),(D,0)):os_(m,'Tete',t,(x,0,0))
    for n,x,rz in(('Paysan',-1.24,150),('Ouvrier',1.18,-138)):r=p(n,(x,-.15,0),rz);jouer(r,'Perso_Parle',1,im(b+.35),1.3);jouer(r,'Perso_Acclame',im(b+.35),FIN())
    h=bpy.data.objects.new('Demande',None);bpy.context.scene.collection.objects.link(h);h.location=(-.98,.30,2.35);q=p('Bulle de dialogue',(0,0,0),0,1.05);q.parent=h;w=p('Mitrailleuse 1930',(.10,-.20,.42),-62,.36);w.parent=h;eclore(h,a+.75,1);cle(h,b-.05,s=1);cle(h,b+.08,s=.001)
    k=p('Coche',(.95,.9,2.72),0,.95);k.visible_shadow=False;eclore(k,b+.35,.95)
    c=Coucou((0,-1.55,0),24,.92);c.repos(0);c.balancer(0,D);c.tete(0,(-6,0,16));c.regard(0,.02);c.paupieres(a+1.45,'blase');c.paupieres(a+1.6,'grand');c.bec(a+1.5,0);c.bec(a+1.7,20);c.bec(b,20);c.bec(b+.2,0)
    c.tete(b+.75,(-6,0,16));c.regard(b+.75,.02);c.poser(b+.75);c.poser(b+1.10,rz=0);c.tete(b+1.10,(2,0,0));c.regard(b+1.10);c.paupieres(b+1.0,'grand');c.paupieres(b+1.2,'ferme');c.paupieres(b+1.38,'blase');c.ailes(b+1.1,-38);c.ailes(b+1.35,-56)
    cadrer((0,(0,-7.9,2.45),(0,0,1.62),30),(D,(0,-7.3,2.4),(0,0,1.64),30));return dict(sujet=c.r)
def soldats(D):
    o=T0['4_soldats'];t0,t1,t2=(phrase(4,k)-o for k in range(3));_B['cam']=(0,-7);campagne();v=cone((0,-7.4),(0,0),30,.6);ble([q for q in champ(-7,7,3.2,23,.5) if v(*q)])
    for i,(x,y) in enumerate(((-1.46,1.5),(-.72,1.85),(.02,1.5))):r=soldat((x,y,0),0,'Perso_Repos',1,9*i);tomber(r,t0+.18+.24*i,(x,y,0))
    for i,(x,rz) in enumerate(((-1.12,-8),(-.32,8))):r=p('Mitrailleuse 1930',(x,.25,0),rz,.9);tomber(r,t1+.28+.34*i,(x,.25,0))
    for i,(x,y,z,rz) in enumerate(((-1.12,-1.55,0,8),(-.62,-1.6,0,-6),(-.10,-1.55,0,5),(-.88,-1.57,.44,-7),(-.36,-1.57,.44,9))):r=p('Caisse',(x,y,z),rz,.60);tomber(r,t2+.16+.17*i,(x,y,z))
    c=Coucou((.74,-.25,0),-4);c.repos(0);c.balancer(0,D)
    for k,(t,s) in enumerate([(t0+.18+.24*i,.5) for i in range(3)]+[(t1+.28,1),(t1+.62,1)]+[(t2+.16+.17*i,1) for i in range(5)]):c.sursaut(t,s*.8) if k in(3,4,5,8) else None
    for t,z in((t0,0),(t0+.25,-24),(t1+.9,-26),(t2+1.0,-26),(t2+1.3,0)):c.tete(t,(0,0,z));c.regard(t,z/24*.03)
    c.paupieres(t1+.25,'blase');c.paupieres(t1+.33,'grand');c.paupieres(t2+1.15,'grand');c.paupieres(t2+1.35,'blase');c.ailes(t2+.1,-38);c.ailes(t2+.3,30);c.ailes(t2+1.1,30);c.ailes(t2+1.4,-45)
    cadrer((0,(0,-7.8,2.35),(0,0,1.12),30),(D,(0,-7.3,2.25),(0,0,1.12),30));return dict(sujet=c.r)
def autres(D):
    o=T0['5_autres_oiseaux'];a=DEBUT[5]-o;b=phrase(5,1)-o;f=TT.FIN[5]-o;_B['cam']=(0,-4.4);campagne();v=cone((0,-4.4),(0,0),30,.7);ble([q for q in champ(-6,6,-1.6,23,.46) if v(*q) and not(q[0]**2+q[1]**2<.80**2) and not(abs(q[0])<.8 and q[1]<0) and not(.2<q[0]<2.2 and .9<q[1]<4.4)])
    m=p('Mitrailleuse 1930',(1.02,2.0,0),0,1.0);s=soldat((1.02,3.05,0),0)
    # le canon le vise, s'écarte pendant la phrase, puis revient sur lui
    for t,z in((0,-22),(b-.1,-22),(b+.75,-78),(f+.35,-78),(f+.85,-22),(D,-22)):
        cle(m,t,rot=(0,0,z));q=rad(z);cle(s,t,(1.02-1.0*sin(q),2.0+1.0*cos(q),0),(0,0,z))
    for x,y,rz in((-1.55,6.5,40),(-2.4,8.5,20),(-.9,9.5,-30)):emeu((x,y,0),rz,1,'Oiseau_Picore',1,int(x*-9))
    c=Coucou();c.repos(0);c.balancer(0,D,.5);c.paupieres(b+.2,'blase');c.paupieres(b+.4,'triste')
    c.ailes(b+.55,-38);c.ailes(b+.95,-38,58);c.ailes(f+.25,-38,58);c.ailes(f+.5,-50,-50);c.tete(b+.55);c.tete(b+.95,(8,0,-27));c.regard(b+.95,-.03,-.02);c.regard(b+.55);c.tete(f+.10,(8,0,-27));c.regard(f+.10,-.03,-.02);c.tete(f+.35);c.regard(f+.35)
    c.paupieres(f+.10,'triste');c.paupieres(f+.32,'grand');c.regard(f+.9,.0,0,.75)
    c.poser(f+1.0);c.poser(min(D-.12,f+1.55),(0,0,-.74))   # il disparaît doucement dans le blé
    ble([(-.78+.26*i+.13*(j%2),-.62-.24*j) for j in range(3) for i in range(7)],random.Random(3),.60)
    cadrer((0,(0,-4.7,1.60),(0,0,1.16),30),(D,(0,-4.2,1.55),(0,0,1.16),30));return dict(sujet=c.r)
def premier_jour(D):
    o=T0['6_premier_jour'];t0,t1,t2=(phrase(6,k)-o for k in range(3));_B['cam']=(0,-7.5);campagne(terre=(range(-2,3),range(-2,6)));v=cone((0,-7.8),(0,5),30,.6);ble([q for q in champ(-14,14,-1.5,23,.55) if v(*q) and(abs(q[0])>1.9+.10*(q[1]+2) or q[1]>20.5)]);g=random.Random(8)
    tir=[t1+.08+.125*i for i in range(9)]
    for s,x in((-1,-.95),(1,.95)):
        m=p('Mitrailleuse 1930',(x,-1.7,0),180);w=soldat((x,-2.75,0),180);L=bpy.data.lights.new('Éclair','POINT');L.color=(1,.75,.35);L.shadow_soft_size=.2;l=bpy.data.objects.new('Éclair',L);bpy.context.scene.collection.objects.link(l);l.location=(x,-.2,1.1);k=p('Explosion',(x,-.42,.70),180,.42)
        cle(k,0,s=.001);L.energy=0;L.keyframe_insert('energy',frame=1)
        for i,t in enumerate(tir):
            t+=.06*(s>0)
            for dt,e in((-.04,0),(0,1),(.05,0)):cle(k,t+dt,s=max(.001,e*(.40+.12*(i%2))));L.energy=140*e;L.keyframe_insert('energy',frame=im(t+dt))
            cle(m,t-.04,(x,-1.7,0));cle(m,t,(x,-1.80,0));cle(m,t+.05,(x,-1.7,0))
        for c in courbes(k)+courbes(L):
            for q in c.keyframe_points:q.interpolation='CONSTANT'
    j=soldat((0,-2.2,0),180,'Perso_Pointe')
    for i in range(30):
        y=5+i*.42;x=g.uniform(-1,1)*(1.0+.12*y);d=t1+.22+g.uniform(0,.28);s=1 if x>0 else -1
        if i==9:   # celui-là n'a pas bougé
            r=p('Émeu',(0,7.2,0),0);os_(r,'Tete',0,(68,0,0));os_(r,'Corps',0,(20,0,0));os_(r,'Tete',t2+1.15,(68,0,0));os_(r,'Corps',t2+1.15,(20,0,0));os_(r,'Tete',t2+1.45,(-5,0,0));os_(r,'Corps',t2+1.45,(0,0,0));os_(r,'Tete',t2+1.6,(0,0,0));continue
        r=p('Émeu',(x,y,0),g.uniform(-60,60));jouer(r,'Oiseau_Repos',1-g.randint(0,50),im(d));a,b=(x,y,0),(x+s*g.uniform(9,11),y+g.uniform(-1.5,3),0);aller(r,a,b,im(d),im(d+g.uniform(1.25,1.6)),'Oiseau_Course',1.7)
        z=r.rotation_euler.z;r.rotation_euler.z=g.uniform(-1,1);r.keyframe_insert('rotation_euler',frame=1);r.keyframe_insert('rotation_euler',frame=im(d)-1);r.rotation_euler.z=z;r.keyframe_insert('rotation_euler',frame=im(d)+2)
    cadrer((0,(0,-7.8,2.75),(0,4,1.0),30),(t1,(0,-7.6,2.7),(0,4,1.0),30),(D,(0,-6.7,2.5),(0,4.4,1.0),30));return dict(particules=True)
def embuscade(D):
    c1=(0,-6.9,2.45);_B['cam']=(0,-5);campagne(terre=(range(-2,3),range(-2,1)));v=cone(c1,(0,3),30,.7);ble([q for q in champ(-12,12,1.6,23.5,.5) if v(*q) and abs(q[0]-.1)>1.55+.16*q[1]]+[(-1.9,-.6),(1.95,-.5),(2.0,-1.1),(-2.0,-1.3)]);g=random.Random(9)
    for i in(-1,0,1):
        for j in range(2):p("Surface d'eau",(4*i,4.2+4*j,.10))
    nappe('Vase',-60,60,1.0,2.2,.0,uni('Vase','8A6A45',.5),6);nappe('Rive',-60,60,10.2,40,.09,nuance('Rive','C29A62','A67C4C',.3),6)
    for x in(-1.27,1.27):p('Sacs de sable',(x,.45,0),0)
    m=p('Mitrailleuse 1930',(-.78,-.25,0),180);s=soldat((-.78,-1.25,0),180)
    for i in range(46):
        y=10.6+.42*i;x=g.uniform(-1,1)*(1.0+.20*y);r=p('Émeu',(x,y,.1),0,g.uniform(.92,1.08));d=g.uniform(1.2,1.7)*D;aller(r,(x,y,.1),(x*.9,y-d,.1),1,im(D)+1,'Oiseau_Marche',1.5);r.animation_data.nla_tracks[-1].strips[0].frame_start_ui=1-g.randint(0,19)
    c=Coucou((.50,-.72,0),-6);c.repos(0,'grand');c.balancer(0,D);a=phrase(7,1)-T0['7_embuscade']
    c.tete(0,(-4,0,0));c.regard(0,.03,.0);c.tete(a+.2,(-4,0,0));c.regard(a+.2,.03,.0);c.tete(a+.45,(-10,0,27));c.regard(a+.45,.04,.02,.85);c.tete(a+1.05,(-10,0,27));c.regard(a+1.05,.04,.02,.85);c.tete(a+1.25);c.regard(a+1.25,0,0,.8)
    c.paupieres(a+1.3,'grand');c.paupieres(a+1.5,'ferme');c.ailes(a+1.2,-38);c.ailes(a+1.5,66)
    cadrer((0,c1,(.02,1.5,1.18),30),(D,(0,-6.3,2.3),(.02,1.5,1.16),30));return dict(sujet=c.r,reflets=True)
def enrayee(D):
    c1=(0,-6.0,1.9);_B['cam']=(0,-4.6);campagne();v=cone(c1,(0,0),30,.7);ble([q for q in champ(-7,7,2.6,23,.5) if v(*q)])
    for x in(-1.27,1.27):p('Sacs de sable',(x,-.55,0),0)
    a=.35;m=p('Mitrailleuse 1930',(-.50,.30,0),0);s=p('Soldat 1930',(-.50,1.32,0),0);jouer(s,'Perso_Colère',1,im(a+.95));jouer(s,'Perso_Repos',im(a+.95),FIN())
    for i in range(9):cle(m,a-.2+i*.13,rot=(0,(3 if i%2 else -3) if i<8 else 0,(4 if i%3 else -4) if i<8 else 0))
    f=p('Fumée',(-.50,-.85,1.0),0,.2);cle(f,0,s=.001);cle(f,a+.05,(-.50,-.85,1.0),s=.001);cle(f,a+.25,(-.50,-.86,1.05),s=.16);cle(f,a+1.2,(-.44,-.84,1.75),s=.20);cle(f,a+1.5,(-.42,-.84,1.95),s=.001)
    e=p('Émeu',(-2.6,-1.05,0),90);aller(e,(-2.7,-1.05,0),(-1.42,-1.05,0),im(a+.35),im(a+1.0),None,1.7);jouer(e,'Oiseau_Repos',im(a+1.0),FIN()+80)
    for t,q in((0,(0,0,0)),(a+.95,(0,0,0)),(a+1.2,(38,0,0)),(a+1.35,(33,0,-4)),(a+1.65,(38,0,4)),(a+1.85,(36,0,0)),(a+2.05,(20,0,-22)),(D,(20,0,-22))):os_(e,'Tete',t,q)
    for x,y,rz in((1.5,6,30),(.6,8,-20),(-1.6,9,10),(2.5,10,0)):emeu((x,y,0),rz,1,'Oiseau_Repos',1,int(9*y))
    c=Coucou((.62,.28,0),0);c.repos(0,'ferme');c.ailes(0,66);c.ailes(a+1.0,66);c.ailes(a+1.3,10);c.balancer(0,D);c.tete(0,(6,0,0));c.tete(a+1.0,(6,0,0));c.tete(a+1.35,(4,0,-25));c.paupieres(a+.85,'ferme');c.paupieres(a+1.0,'ferme','grand');c.paupieres(a+1.45,'ferme','grand');c.paupieres(a+1.58,'grand');c.regard(a+.9);c.regard(a+1.35,-.04,.01,.8)
    cadrer((0,(0,-6.1,1.95),(0,0,1.12),30),(D,(0,-5.6,1.85),(0,0,1.14),30));return dict(sujet=c.r)
def camion(D,vit=6.5,long=40):   # tout ce qui roule est accroché à « Route » ; le décor ne bouge pas
    _B['cam']=(0,-long/2);campagne(terre=(range(-1,2),range(-int(long/4)-2,6)),bord=26,arbres=((-6.5,14,1.9),(6,9,1.6),(-7.5,2,1.7),(7.4,-4,2.0),(-6,-9,1.5),(-9,24,2.4),(8.5,21,2.2),(2.5,40,2.4)))
    g=random.Random(12);L=[]
    for q in champ(-7.5,7.5,-long*.72,26,.62):
        if abs(q[0])>3.3+.25*sin(q[1]) or q[1]>23.5:L.append(q)
    ble(L,g,.85,0)
    for i in range(16):p('Cailloux',(g.choice((-1,1))*g.uniform(2.6,3.1),-long*.7+i*3.2,-.02),g.uniform(0,360),g.uniform(.4,.7))
    r=bpy.data.objects.new('Route',None);S=bpy.context.scene;S.collection.objects.link(r);cle(r,0,(0,0,0));cle(r,D,(0,-vit*D,0),mode='LINEAR');S.camera.parent=r
    t=p('Camion plateau',(0,0,0),0,1.25);t.parent=r;n=int(D*8)
    for i in range(n+1):cle(t,i/8,(0,0,.03+.035*((i*7)%3-1)),(1.3*((i*5)%3-1),1.5*((i*3)%4-1.5),0))
    m=p('Mitrailleuse 1930',(.40,.72,.86),10,.8);m.parent=t;s=p('Soldat 1930',(.42,1.58,.86),4,.8);s.parent=t;jouer(s,'Perso_Panique',1,FIN(),.8)
    for i in range(n+1):cle(m,i/8,rot=(5*((i*5)%3-1),0,10+9*((i*7)%4-1.5)))
    c=Coucou((-.16,-.50,.80),0,.60,t);c.repos(0,'grand');c.balancer(0,D,.16);return r,t,m,s,c
def coureur(r,pts,s=1,v=1.9,dec=0):   # émeu qui court à côté du camion : (seconde, x, y) par rapport au camion
    e=p('Émeu',(0,0,0),0,s);e.parent=r;jouer(e,'Oiseau_Course',1-dec,FIN()+dec,v)
    for t,x,y in pts:cle(e,t,(x,y,0))
    return e
def camion_large(D):
    r,t,m,s,c=camion(D);b=phrase(8,1)-T0['9_camion']
    e=coureur(r,((0,1.60,5.5),(b-.2,1.52,3.0),(b+.8,1.50,-.9),(b+1.45,1.50,-1.6),(D,1.35,-7.0)))
    for u,q in((0,(0,0,0)),(b+.55,(0,0,0)),(b+.80,(0,0,-62)),(b+1.35,(0,0,-62)),(b+1.55,(0,0,0))):os_(e,'Tete',u,q)
    coureur(r,((0,-1.9,9),(b+.3,-1.95,3.5),(D,-2.0,-6.5)),1.05,2,4);coureur(r,((0,2.6,11),(D,2.4,-3.5)),.95,2,7);coureur(r,((0,-2.7,12),(D,-2.5,-1.5)),1,2,2);coureur(r,((0,1.9,14),(D,1.95,2.5)),1,1.9,9)
    c.tete(b+.5);c.regard(b+.5);c.tete(b+.80,(0,0,28));c.regard(b+.80,.04);c.tete(b+1.35,(0,0,28));c.regard(b+1.35,.04);c.tete(b+1.6,(0,0,6));c.regard(b+1.6,.0,.0);c.paupieres(b+.9,'grand');c.paupieres(b+1.1,'blase');c.ailes(0,-20)
    cadrer((0,(1.6,-9.7,3.0),(.36,-.2,1.45),30),(D,(1.3,-8.9,2.8),(.36,-.2,1.48),30));return dict(sujet=None,particules=True)
def camion_pres(D):
    r,t,m,s,c=camion(D);a=TT.FIN[9]-T0['10_accelere'];e=coureur(r,((0,1.42,.1),(a,1.36,-.55),(D,1.38,-.40)),1,1.7)
    for u,q in((0,(0,0,-58)),(a+.9,(4,0,-58)),(D,(8,0,-66))):os_(e,'Tete',u,q)
    coureur(r,((0,-2.3,8),(D,-2.2,1.5)),1,2,5)
    c.repos(0,'blase');c.ailes(0,-20);c.tete(a-.25);c.regard(a-.25);c.paupieres(a-.2,'blase');c.paupieres(a-.05,'grand')
    c.tete(a+.05,(-3,0,0));c.tete(a+.30,(17,0,-10));c.regard(a+.05);c.regard(a+.30,-.02,-.05);c.tete(a+.72,(17,0,-10));c.regard(a+.72,-.02,-.05);c.tete(a+.95,(-2,0,0));c.regard(a+.95,0,0,.7);c.ailes(a+.72,-20);c.ailes(a+.95,66);c.bec(a+.75,0);c.bec(a+.95,30);c.aiguilles(a+.8);c.aiguilles(D,300,1500)
    cadrer((0,(.9,-6.1,2.65),(.44,-.6,1.66),30),(D,(.75,-5.4,2.5),(.40,-.6,1.70),30));return dict(sujet=None,particules=True)
def semaine(D):
    o=T0['11_semaine'];tb,te=(t-o for t in TT.NOMBRES);_B['cam']=(0,-7.6);campagne();v=cone((0,-7.8),(0,0),30,.6);ble([q for q in champ(-7,7,2.4,23,.5) if v(*q)]);g=random.Random(2)
    p('Tas de douilles',(-.98,.45,0))
    nombre('2500',(0,.6,3.12),1.08,tb);nombre('200?',(0,.6,2.26),1.08,te)
    e=emeu((1.05,.7,0),-14,1,None)
    for t,q in((0,(62,0,0)),(te-.3,(66,0,0)),(te+.05,(-22,0,0)),(te+.6,(-22,0,0)),(te+.9,(0,0,-14))):os_(e,'Tete',t,q)
    c=Coucou((0,-1.05,0),0);c.repos(0);c.balancer(0,D)
    for t,z,x in((tb-.1,0,0),(tb+.2,-26,4),(te-.2,-26,4),(te+.12,26,-8),(te+.65,26,-8),(te+.9,0,2)):c.tete(t,(x,0,z));c.regard(t,z/26*.035,.02 if x<0 else 0)
    c.paupieres(tb,'blase');c.paupieres(tb+.2,'grand');c.paupieres(te+.7,'grand');c.paupieres(te+.95,'blase')
    cadrer((0,(0,-8.2,2.2),(0,0,1.55),30),(D,(0,-7.7,2.15),(0,0,1.57),30));return dict(sujet=c.r)
def rappel(D):
    o=T0['12_rappel'];a=.1;st=DEBUT[11]+.55-o;f=TT.FIN[11]-o;_B['cam']=(0,-6.6);campagne();v=cone((0,-6.8),(0,0),30,1.2);ble([q for q in champ(-8,8,3.6,23,.5) if v(*q)]+[q for q in champ(-3,3,-3.4,-2.5,.5) if v(*q)],h=.62)
    for i,x in enumerate((.9,.05,-.8)):   # les soldats partent, s'arrêtent, reviennent
        r=p('Soldat 1930');u=x+1.15*(st+.12*i)*.62;aller(r,(x-.6,1.75+.25*(i%2),0),(u,1.75+.25*(i%2),0),1,im(st+.1*i),None,1.25);jouer(r,'Perso_Repos',im(st+.1*i),im(st+.8+.1*i))
        w=u-1.15*(D-st-.8)*.75;y=1.75+.25*(i%2);cle(r,st+.8+.1*i,(u,y,0));cle(r,D,(w,y,0));z=degrees(r.rotation_euler.z);cle(r,0,rot=(0,0,z));cle(r,st+.45+.1*i,rot=(0,0,z));cle(r,st+.8+.1*i,rot=(0,0,z-180));jouer(r,'Perso_Marche',im(st+.8+.1*i),FIN(),1.25)
        for k in courbes(r):
            if k.data_path=='location':
                for q in k.keyframe_points:q.interpolation='LINEAR'
    c=Coucou((-1.0,0,0),62);c.repos(0,'grand');c.balancer(0,D);x1=-1.0+.36*st;c.marcher(0,st,(-1.0,0,0),(x1,0,0),62);s=p('Valise',(0,0,0),0,1.0);s.parent=c.r;s.location=(-.98,-.12,.30)
    for i in range(int(D*3)+1):cle(s,i/3,(-.98,-.12,.30+(.05 if i%2 else 0)),(0,5 if i%2 else -5,0))
    c.paupieres(0,'grand');c.bec(0,14);c.ailes(0,30,-20);c.ailes(st*.5,44,-20);c.ailes(st,30,-20);c.bec(st-.1,14);c.bec(st+.05,0);c.tete(st);c.paupieres(st,'grand');c.paupieres(st+.25,'grand');c.paupieres(st+.45,'blase');c.tete(st+.12,(-4,0,0),-.05);c.tete(st+.5,(4,0,-20));c.regard(st+.2);c.regard(st+.5,-.03);c.tete(st+.95,(4,0,-20));c.regard(st+.95,-.03);c.ailes(st+.5,-56,-20)
    c.poser(st+.95,rz=62);c.poser(st+1.35,rz=-58);c.tete(st+1.35,(20,0,0),.04);c.regard(st+1.35,0,-.03);c.marcher(st+1.4,D,(x1,0,0),(x1-.55,0,0),-58,.30)
    cadrer((0,(0,-6.9,1.9),(0,0,1.16),30),(D,(0,-6.3,1.85),(0,0,1.16),30));return dict(sujet=c.r)
def soir(D):
    _B['cam']=(0,-7);campagne(soir=True,arbres=((-3.6,20,1.9),(4.6,26,2.1),(9,38,2.6),(-11,42,2.4)));v=cone((0,-8.6),(0,6),30,.6);ble([q for q in champ(-9,9,1.6,23.5,.5) if v(*q)]);g=random.Random(6)
    for i in range(16):x,y=g.uniform(-1,1)*4.2,g.uniform(9,21);r=p('Émeu',(x,y,0),g.uniform(-180,180));jouer(r,('Oiseau_Repos','Oiseau_Picore')[i%3==0],1-g.randint(0,70),FIN()+70,.6)
    p('Soleil',(1.9,88,13),0,5) if 0 else boule('Disque du soleil',(-9,92,9.5),(5.2,.4,5.2),uni('Soleil du soir','FFD27A',.9,1.6))
    for x,y,rz in((.62,.35,172),(1.35,.95,186)):soldat((x,y,0),rz,'Perso_Repos',.5,int(20*x))
    c=Coucou((-.72,-.1,0),163);c.repos(0);c.ailes(0,-56);c.tete(0,(8,0,0));c.balancer(0,D,.8)
    cadrer((0,(0,-7.4,2.15),(0,1.5,1.42),30),(D,(0,-6.7,2.1),(0,1.5,1.46),30));return dict(sujet=None,hdri=False)
def cloture(D):
    o=T0['14_cloture'];b=phrase(13,1)-o;h=DEBUT[14]-o;k=phrase(14,1)-o;f=TT.FIN[14]-o;_B['cam']=(0,-5.8);campagne();v=cone((0,-6.2),(0,0),30,.7);ble([q for q in champ(-5,5,-2.9,-1.55,.44) if v(*q)],h=.55);g=random.Random(3)
    for i,x in enumerate((-4,0,4)):r=p('Clôture grillagée',(x+1,-.95,0));surgir(r,b+.10+.17*i,(x+1,-.95,0),2.4,.14)
    E=[]
    for i,(x,y,rz,s) in enumerate(((-1.05,1.35,30,1),(1.10,1.55,-34,1.03),(.12,2.9,10,1),(-1.9,3.6,60,.95),(1.9,4.0,-50,1),(-.8,5.4,0,1),(.9,6.4,20,1),(2.6,7.2,0,1),(-2.4,7.6,0,1))):r=p('Émeu',(x,y,0),rz,s);jouer(r,'Oiseau_Picore' if i%2 else 'Oiseau_Repos',1-9*i,im(k)+3*i);E.append((r,x,y,rz))
    for i,(r,x,y,rz) in enumerate(E):   # ils se tournent tous vers lui
        u=k+.05*i;z=max(-70,min(70,degrees(atan2(-x,y))-rz));os_(r,'Tete',u,(0,0,0));os_(r,'Tete',u+.25,(14 if y<2 else 6,0,z));os_(r,'Tete',D,(14 if y<2 else 6,0,z))
        r.pose.bones['Tete'].keyframe_insert('rotation_euler',frame=im(D))
    c=Coucou();c.repos(0);c.balancer(0,D);c.tete(b+.05);c.paupieres(b+.05,'blase');c.paupieres(b+.18,'grand');c.sursaut(b+.25,.7);c.paupieres(b+.8,'grand');c.paupieres(b+1.0,'blase')
    for i in range(5):c.tete(b+1.05+.21*i,(13 if i%2 else -3,0,0))   # il approuve
    c.tete(h+.1,(-3,0,0));c.regard(h+.1);c.tete(k+.2);c.regard(k+.2);c.tete(k+.45,(12,0,-18));c.regard(k+.45,-.02,-.04);c.tete(k+.75,(12,0,18));c.regard(k+.75,.02,-.04);c.paupieres(k+.3,'blase');c.paupieres(k+.5,'grand')
    c.tete(k+1.0,(12,0,18));c.regard(k+1.0,.02,-.04);c.poser(k+1.0);c.poser(k+1.25,rz=-42);c.tete(k+1.25,(-6,0,-26));c.regard(k+1.25,-.045,.02);c.poser(k+1.65,rz=-42);c.tete(k+1.65,(-6,0,-26));c.regard(k+1.65,-.045,.02);c.poser(k+1.9,rz=0);c.tete(k+1.9);c.regard(k+1.9);c.paupieres(k+1.75,'grand');c.paupieres(k+1.95,'blase')
    z=max(D-1.05,k+2.15);c.volets(z,1,1);c.volets(z+.16,0,1);c.tete(z+.18);c.tete(z+.42,o=0);c.volets(z+.36,0,1);c.volets(z+.55,0,0);c.ailes(z+.2,-38);c.ailes(z+.5,-62)
    cadrer((0,(0,-6.2,1.75),(0,0,1.18),30),(k+1.0,(0,-5.8,1.7),(0,0,1.18),30),(D,(0,-5.3,1.65),(0,0,1.18),30));return dict(sujet=c.r)
PLANS={'0_accroche':accroche,'2_champ':champ_,'3_ministre':ministre,'4_soldats':soldats,'5_autres_oiseaux':autres,'6_premier_jour':premier_jour,'7_embuscade':embuscade,'8_enrayee':enrayee,'9_camion':camion_large,'10_accelere':camion_pres,'11_semaine':semaine,'12_rappel':rappel,'13_soir':soir,'14_cloture':cloture}

# --- montage du plan, effets, enregistrement -----------------------------------------------------------------------------
def construire(n,sans=()):
    bpy.ops.wm.read_factory_settings(use_empty=True);B._m.clear();_B.clear();S=bpy.context.scene;S.name=n;r=S.render;r.fps=FPS;D=DUREE[n];S.frame_start,S.frame_end=1,round(D*FPS)
    r.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=32;S.view_settings.view_transform='Standard';r.resolution_x,r.resolution_y=1080,1920
    d=bpy.data.cameras.new('Caméra');k=bpy.data.objects.new('Caméra',d);S.collection.objects.link(k);S.camera=k;d.sensor_fit='VERTICAL';d.sensor_height=24;d.clip_end=400
    q=PLANS[n](D) or {}
    for o in(_B.get('pres'),_B.get('loin')):
        if o:bpy.data.objects.remove(o)
    S.frame_set(1);os.makedirs(SC,exist_ok=True);f=os.path.join(SC,n+'.blend');intro.sortie(S,'//%s.mp4'%n);r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.audio_codec='NONE';intro.enregistrer(f)
    for g in(B.aretes,B.usure,B.relief,B.brillance,B.occlusion,B.translucide):g()
    if q.get('hdri',True):B.eclairage(exposition=.15)
    B.ombres()
    if q.get('reflets'):B.reflets()
    if q.get('particules') and 'particules' not in sans:B.particules()
    if 'flou' not in sans:B.flou(.4,sujet=q.get('sujet'))
    B.etalonnage();S.frame_set(1);intro.enregistrer(f);print('##',n,S.frame_end,'images,',len(S.objects),'objets,',round(os.path.getsize(f)/1e6,1),'Mo',flush=True);return S
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];o=dict(x.split('=',1) for x in a if '=' in x);N=list(PLANS) if 'toutes' in a else [x for x in a if x in PLANS]
    for n in N:
        S=construire(n,o.get('sans','').split(','))
        if 'test' in o:
            r=S.render;r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG';r.resolution_percentage=int(o.get('pct',40))
            for t in o['test'].split(','):
                S.frame_set(min(S.frame_end,im(float(t)*(DUREE[n] if 'part' in a else 1))));r.filepath=os.path.join(o.get('sortie',SC),'%s_%05.2f.png'%(n,float(t)));bpy.ops.render.render(write_still=True)
        elif 'rendu' in a:bpy.ops.render.render(animation=True)
