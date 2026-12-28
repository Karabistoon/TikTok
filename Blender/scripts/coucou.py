import bpy, math, sys
from math import sin,cos,pi,radians as rad,sqrt
from mathutils import Matrix,Vector,Euler,Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection
def lin(h): return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)
def mat(n,h,r=.65,e=0):
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=r
    if e: b.inputs['Emission Color'].default_value=lin(h); b.inputs['Emission Strength'].default_value=e
    m.diffuse_color=lin(h); return m
M=dict(peau=mat('Peau','F2BE94'),nez=mat('Nez','E89F78'),cheveux=mat('Cheveux','9A4A24',.5),tunique=mat('Tunique','2B3F78'),
 col=mat('Liseré','FFF1D2'),cuir=mat('Cuir','6B4128',.55),pantalon=mat('Pantalon','8C8FA3'),noir=mat('Noir','231A1E',.25),
 blanc=mat('Blanc','FFFFFF',.3,.4),bouche=mat('Bouche','6E1F28'),joue=mat('Joues','F09A7E'),iris=mat('Iris','8A4B22',.2),piece=mat('Pièce','FFC42E',.8),capuche=mat('Capuche','F01F35',.55),ombre=mat('Doublure','D98A00',.8),or_=mat('Quête','FFC21F',.35,.45))
parts=[]
def fin(o,m,b,smooth=True):
    o.data.materials.clear(); o.data.materials.append(M[m])
    for p in o.data.polygons: p.use_smooth=smooth; p.material_index=0
    g=o.vertex_groups.new(name=b); g.add(range(len(o.data.vertices)),1,'REPLACE'); parts.append(o); return o
def mesh(n,v,f,m,b):
    d=bpy.data.meshes.new(n); d.from_pydata(v,[],f); d.update()
    o=bpy.data.objects.new(n,d); C.objects.link(o)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(d); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(d); bm.free()
    return fin(o,m,b)
def ell(n,c,r,m,b,rot=(0,0,0),seg=32):
    T=Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4()
    v=[];f=[];R=seg//2
    for i in range(1,R):
        for j in range(seg):
            a=pi*i/R;t=2*pi*j/seg; v.append(T@Vector((r[0]*sin(a)*cos(t),r[1]*sin(a)*sin(t),r[2]*cos(a))))
    top=len(v);v+= [T@Vector((0,0,r[2])),T@Vector((0,0,-r[2]))]
    for i in range(R-2):
        for j in range(seg):
            k=(j+1)%seg; f.append((i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j))
    for j in range(seg):
        k=(j+1)%seg; f.append((top,k,j)); f.append((top+1,(R-2)*seg+j,(R-2)*seg+k))
    return mesh(n,v,f,m,b)
def fold(t,z):return 1+.028*cos(8*t+.5)*max(0,min(1,(.60-z)/.24))
def lathe(n,prof,m,b,T=Matrix(),seg=40,sy=1,pli=False):
    v=[];f=[];L=len(prof)
    for r0,z in prof:
        for j in range(seg):
            t=2*pi*j/seg; r=r0*(fold(t,z) if pli else 1); v.append(T@Vector((r*cos(t),r*sy*sin(t),z)))
    for i in range(L-1):
        for j in range(seg):
            k=(j+1)%seg; f.append((i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j))
    f+= [tuple(range(seg)),tuple(range((L-1)*seg,L*seg))]
    return mesh(n,v,f,m,b)
def tube(n,pts,r,m,b,ends=True):
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=5; cu.use_fill_caps=True
    s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new(n,cu); C.objects.link(o); bpy.context.view_layer.update()
    d=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    o=bpy.data.objects.new(n,d); C.objects.link(o); fin(o,m,b)
    if ends:
        for q in (pts[0],pts[-1]): ell(n+'_e',q,(r,r,r),m,b,seg=12)

def mm(k,c,r=.6,e=0):M[k]=mat(k,c,r,e)
for k,c,r in(('drap','F4F6FF',.7),('marine','22305E',.6),('orf','FFC22E',.35),('rouge','E8283C',.5),('pierre','DDD8CC',.85),('pierre2','B9B2A3',.9),('fissure','6F675A',.9),('laurier','3F9B57',.5),
 ('papier','F3DEB0',.8),('papier2','D9B878',.8),('encre','2A2230',.4),('gris','8FA0BC',.6),('gris2','5C6C8C',.6),('grisc','C9D3E4',.6),('vertp','2FA37C',.3),('violetp','8A4FB5',.3),('orange','FF7A1C',.3),('rose','F08A8A',.6),('bec','3C3A46',.4)):mm(k,c,r)
import random;random.seed(2)
X=0;groups=[]
def begin():parts.clear()
def end(x,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();o=parts[0];o.name=name;groups.append(o);parts.clear();return o
V=Vector
def eye(x,y,z,r=(.075,.035,.105),lid=None,rz=0,c='noir'):
    ell('o',(x,y,z),r,c,'x',(0,0,rz));ell('o',(x+.024,y-r[1]*.98,z+r[2]*.38),(r[0]*.3,.012,r[2]*.24),'blanc','x',seg=16)
def bicorne(cx,cy,cz,k=1,tilt=0):
    T=Matrix.Translation((cx,cy,cz))@Matrix.Rotation(tilt,4,'Y')
    v=[];f=[];N=40;pr=[(1,.02),(1,.06),(.93,.085),(.6,.12),(0,.13)]
    def out(t):  # contour : base creuse, haut bombé
        a=2*pi*t;x=.56*cos(a);z=.34*sin(a) if sin(a)>0 else -.03*sin(-a)*0+.10*(abs(cos(a))**2-1)*-.2
        return x*k,(z if sin(a)>0 else .02*cos(a)**2)*k
    for side in(-1,1):
        for q,d in pr:
            for j in range(N):x,z=out(j/N);v.append(T@V((x*q,side*d*k,(z-.10*k)*q+.10*k)))
    P_=len(pr)
    for s_ in(0,1):
        b=s_*P_*N
        for i in range(P_-1):
            for j in range(N):l=(j+1)%N;f.append((b+i*N+j,b+i*N+l,b+(i+1)*N+l,b+(i+1)*N+j))
    for j in range(N):l=(j+1)%N;f.append((j,l,P_*N+l,P_*N+j))
    mesh('Bicorne',v,f,'marine','x')
    tube('g',[T@V((.56*k*cos(a),-.045*k,.34*k*sin(a))) for a in[pi*i/30 for i in range(31)]],.022*k,'orf','x')
    for r_,c in((.095,'rouge'),(.065,'blanc'),(.035,'marine')):ell('c',T@V((.0,-.125*k-(.1-r_)*.35,.15*k)),(r_*k,.03,r_*k),c,'x',seg=24)
def legs(z,c,shoe,dx=.13,th=.035):
    for s in(1,-1):tube('j',[V((s*dx,0,z)),V((s*dx,0,.08))],th,c,'x');ell('p',(s*dx,-.05,.06),(.095,.15,.07),shoe,'x')

for k,c,r in(('bois','8A5230',.6),('bois2','5E3720',.6),('toit','129E93',.5),('cadran','FFF4DC',.5),('plume','FF3C9E',.6),('plume2','CF1C78',.6),('ventre','FFD9B0',.7),('becj','FFC21F',.4),('laiton','E9B23C',.3),('sable','8B5CFF',.4)):mm(k,c,r,1.1 if k=='sable' else 0)
g_=bpy.data.materials.new('Verre');g_.use_nodes=True;b_=next(x for x in g_.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b_.inputs['Base Color'].default_value=lin('DDF6FF');b_.inputs['Roughness'].default_value=.05;b_.inputs['Alpha'].default_value=.22;b_.inputs['Emission Color'].default_value=lin('BDEBFF');b_.inputs['Emission Strength'].default_value=.12;M['verre']=g_

def box(c,sz,m,b,bev=.02,rot=(0,0,0)):
    T=Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4();x,y,z=(a/2 for a in sz);v=[T@V((i*x,j*y,l*z)) for i in(-1,1) for j in(-1,1) for l in(-1,1)]
    o=mesh('bx',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,b)
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,affect='EDGES',profile=.5);bm.to_mesh(o.data);bm.free();o.vertex_groups.clear();o.vertex_groups.new(name=b).add(range(len(o.data.vertices)),1,'REPLACE')
    for p in o.data.polygons:p.use_smooth=False
    return o
def disc(c,r_,th,m,b,rot=pi/2,seg=48):return lathe('d',[(.005,0),(r_*.96,0),(r_,th*.3),(r_,th*.7),(r_*.96,th),(.005,th)],m,b,Matrix.Translation(c)@Matrix.Rotation(rot,4,'X'),seg)
begin();z0=.42;W_,D_,H_=.86,.56,.74;F=-D_/2;MA='maison'
box((0,0,z0+H_/2),(W_,D_,H_),'bois',MA,.03)
v=[(-W_/2,F,z0+H_-.02),(W_/2,F,z0+H_-.02),(0,F,z0+H_+.50),(-W_/2,-F,z0+H_-.02),(W_/2,-F,z0+H_-.02),(0,-F,z0+H_+.50)]
o=mesh('pg',[V(q) for q in v],[(0,1,2),(3,5,4),(0,3,4,1),(0,2,5,3),(1,4,5,2)],'bois',MA)
for p in o.data.polygons:p.use_smooth=False
an=math.atan2(.52,W_/2);L_=math.hypot(.52,W_/2)+.20
for s in(1,-1):
    for i in range(5):
        tt=(i+.5)/5-.5;c=V((s*(W_/4+.055),0,z0+H_+.235))+V((s*cos(an),0,-sin(an)))*tt*L_+V((s*sin(an),0,cos(an)))*.045
        box(c,(L_/5+.05,D_+.24,.085),'toit',MA,.024,(0,s*(an+.07),0))
    box((s*(W_/2-.03),F-.015,z0+H_/2),(.09,.07,H_),'bois2',MA,.02)
    # feuilles sculptées au bas de la façade
    for k,(dx,dz,ro) in enumerate(((.0,0,.5),(.075,.035,1.0),(-.035,.075,-.1))):ell('fe',(s*(W_/2-.10-dx),F-.045,z0+.10+dz),(.062,.02,.030),'toit',MA,(0,s*ro,0),20)
box((0,0,z0+H_+.60),(.13,D_+.28,.13),'toit',MA,.035);box((0,0,z0-.01),(W_+.10,D_+.10,.09),'bois2',MA,.025)
# cheminée laiton
lathe('ch',[(.05,0),(.052,.17),(.075,.18),(.08,.21),(.06,.235),(.045,.20)],'laiton',MA,Matrix.Translation((.27,.10,z0+H_+.33)),24)
# cadran
cz=z0+.33;disc((0,F+.005,cz),.285,.06,'laiton',MA);disc((0,F-.045,cz),.245,.02,'cadran',MA)
for i in range(12):
    a=2*pi*i/12;R0=.208;l_=.05 if i%3==0 else .025;tube('h',[V((R0*sin(a),F-.072,cz+R0*cos(a))),V(((R0-l_)*sin(a),F-.072,cz+(R0-l_)*cos(a)))],.011 if i%3==0 else .007,'encre',MA)
for b,l_,r_,y in(('aigH',.115,.017,.086),('aigM',.168,.012,.098)):
    tube('ai',[V((0,F-y,cz)),V((0,F-y,cz+l_))],r_,'plume',b);ell('ap',(0,F-y,cz+l_),(r_*2,.010,r_*2.4),'plume',b,seg=16)
ell('ax',(0,F-.105,cz),(.028,.018,.028),'laiton',MA,seg=16)
# ouverture + volets ronds
hz=z0+H_+.10;disc((0,F+.02,hz),.270,.05,'bois2',MA);disc((0,F-.025,hz),.228,.012,'encre',MA)
for s,b in((1,'voletG'),(-1,'voletD')):
    n=18;pr=[(0,V((0,0,-.228)))]+[(0,V((s*.228*cos(t),0,.228*sin(t)))) for t in[-pi/2+pi*i/n for i in range(1,n)]]+[(0,V((0,0,.228)))]
    pts=[p for _,p in pr];v=[V((p.x,F-.048,hz+p.z)) for p in pts]+[V((p.x,F-.080,hz+p.z)) for p in pts];N=len(pts)
    o=mesh('vo',v,[tuple(range(N)),tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)],'toit',b)
    for p in o.data.polygons:p.use_smooth=False
    ell('po',(s*.045,F-.092,hz),(.022,.018,.022),'laiton',b,seg=14);tube('ra',[V((s*.03,F-.083,hz+.10)),V((s*.185,F-.083,hz+.10))],.007,'bois2',b);tube('ra',[V((s*.03,F-.083,hz-.10)),V((s*.185,F-.083,hz-.10))],.007,'bois2',b)
# tête
hy=F-.10;TE='tete';HZ=hz+.05
lathe('co',[(.12,-.02),(.165,0),(.175,.10),(.17,.24),(.12,.30)],'plume','cou',Matrix.Translation((0,F+.16,hz-.02))@Matrix.Rotation(pi/2,4,'X'),32)
ell('te',(0,hy,HZ),(.255,.245,.245),'plume',TE,seg=56);ell('jo',(0,hy-.02,HZ-.10),(.205,.21,.13),'plume',TE,seg=36)
for s,L in((1,'G'),(-1,'D')):
    ell('oe',(s*.135,hy-.235,HZ+.05),(.125,.07,.13),'blanc',TE,(0,0,s*.38),44)
    ell('pu',(s*.118,hy-.300,HZ+.045),(.062,.022,.072),'noir','pup'+L,(0,0,s*.3));ell('re',(s*.118+.02,hy-.323,HZ+.075),(.018,.01,.02),'blanc','pup'+L,seg=12)
    ell('pa',(s*.137,hy-.232,HZ+.125),(.138,.086,.075),'plume2','paup'+L,(0,s*.16,s*.38),36)
    ell('jr',(s*.215,hy-.165,HZ-.085),(.040,.022,.026),'plume2',TE,(0,0,s*.85),16)
lathe('be',[(.076,0),(.070,.05),(.046,.12),(.020,.175),(.004,.19)],'becj',TE,Matrix.Translation((0,hy-.215,HZ-.045))@Matrix.Rotation(rad(84),4,'X'),28)
lathe('b2',[(.060,0),(.054,.045),(.030,.10),(.004,.135)],'becj','bec',Matrix.Translation((0,hy-.205,HZ-.085))@Matrix.Rotation(rad(80),4,'X'),24);ell('la',(0,hy-.255,HZ-.078),(.036,.055,.013),'rouge','bec',seg=16)
for dx,l_,hh in((0,.01,.17),(.05,.10,.12),(-.05,-.09,.12)):lock_=[V((dx+l_*(q/10)**1.3,hy+.03+.05*(q/10)**2,HZ+.215+hh*q/10)) for q in range(11)];[ell('hu',p,((.034*(1-(i/10)**2*.75)),)*3,'plume2',TE,seg=12) for i,p in enumerate(lock_)]
# ailes, pattes, balancier, clé
for s,L in((1,'G'),(-1,'D')):
    b='aile'+L;ell('ep',(s*(W_/2+.03),0,z0+.42),(.07,.08,.08),'plume',b,seg=20)
    for i,(l_,a) in enumerate(((.33,0),(.29,.32),(.24,.64))):
        aa=-a*.8;c=V((s*(W_/2+.05+cos(aa)*l_*.55),.0,z0+.42+sin(aa)*l_*.55));ell('w',c,(l_*.60,.045,.078),'plume' if i%2==0 else 'plume2',b,(0,-s*aa,0),26)
    b='patte'+L;tube('pt',[V((s*.20,0,z0)),V((s*.20,0,.07))],.036,'becj',b)
    for q in(-.10,0,.10):tube('do',[V((s*.20,0,.055)),V((s*.20+q,-.19+abs(q)*.45,.035))],.032,'becj',b)
tube('ba',[V((0,-.12,z0)),V((0,-.12,z0-.22))],.012,'laiton','balancier');disc((0,-.10,z0-.25),.07,.03,'laiton','balancier',seg=32)
tube('cl',[V((0,.26,z0+.40)),V((0,.42,z0+.40))],.022,'laiton','cle')
for s in(1,-1):tube('cl',[V((s*(.075+.055*cos(t)),.44,z0+.40+.06*sin(t))) for t in[2*pi*i/20 for i in range(21)]],.018,'laiton','cle')
B=end(0,'Coucou');B.vertex_groups
A=bpy.data.armatures.new('Squelette');R=bpy.data.objects.new('Squelette',A);C.objects.link(R);bpy.context.view_layer.objects.active=R;bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h_,p=None):
    b=A.edit_bones.new(n);b.head=h_;b.tail=V(h_)+V((0,.12,0))
    if p:b.parent=A.edit_bones[p]
bone('racine',(0,0,0));bone('maison',(0,0,z0-.05),'racine')
bone('cou',(0,F+.16,hz-.02),'maison');bone('tete',(0,hy,HZ-.12),'maison');bone('bec',(0,hy-.19,HZ-.07),'tete')
for s,L in((1,'G'),(-1,'D')):
    bone('pup'+L,(s*.118,hy-.30,HZ+.045),'tete');bone('paup'+L,(s*.137,hy-.232,HZ+.125),'tete');bone('aile'+L,(s*(W_/2+.02),0,z0+.42),'maison');bone('patte'+L,(s*.20,0,z0),'racine');bone('volet'+L,(s*.236,F-.05,hz),'maison')
bone('aigH',(0,F-.086,cz),'maison');bone('aigM',(0,F-.098,cz),'maison');bone('balancier',(0,-.12,z0),'maison');bone('cle',(0,.30,z0+.40),'maison')
bpy.ops.object.mode_set(mode='OBJECT');B.parent=R;B.modifiers.new('Squelette','ARMATURE').object=R
P=R.pose.bones
for p in P:p.rotation_mode='XYZ'
R.animation_data_create()
def act(n):a=bpy.data.actions.new(n);a.use_fake_user=True;R.animation_data.action=a;return a
def K(b,fr,loc=None,rot=None,sc=None):
    p=P[b]
    if loc is not None:p.location=loc;p.keyframe_insert('location',frame=fr)
    if rot is not None:p.rotation_euler=[rad(a) for a in rot];p.keyframe_insert('rotation_euler',frame=fr)
    if sc is not None:p.scale=sc if hasattr(sc,'__len__') else (sc,)*3;p.keyframe_insert('scale',frame=fr)
OUV=132
def lids(fr,m):  # blase / grand / ferme / content
    for s,L in((1,'G'),(-1,'D')):
        l,r_,c={'blase':((0,0,0),(0,0,0),1),'grand':((0,.09,.03),(0,0,0),(.75,.75,.45)),'ferme':((0,-.012,-.075),(0,0,0),(1.0,1.02,2.0)),'triste':((0,0,.012),(0,s*22,0),1)}[m];K('paup'+L,fr,l,r_,c)
def look(fr,x=0,z=0,k=1):
    for L in'GD':K('pup'+L,fr,(x,0,z),None,k)
def wings(fr,a,b=None):K('aileG',fr,None,(0,-a,0));K('aileD',fr,None,(0,(a if b is None else b),0))
def shut(fr,o):
    q=(1-.86*min(1,o),1,1-.25*min(1,o));K('voletG',fr,None,(0,0,-OUV*o),q);K('voletD',fr,None,(0,0,OUV*o),q)
def head(fr,o=1,rot=(0,0,0),dy=0):  # o=1 sortie, 0 rentrée
    K('tete',fr,(0,(1-o)*.42+dy,-(1-o)*.05),rot,.62+.38*o);K('cou',fr,(0,(1-o)*.22+dy*.5,0),None,(.6+.4*o,.6+.4*o-dy*2,.6+.4*o))
def hands(fr,h_,m_):K('aigH',fr,None,(0,h_,0));K('aigM',fr,None,(0,m_,0))
def beak(fr,a):K('bec',fr,None,(a,0,0))
def body(fr,rot=(0,0,0),sc=1,z=0,x=0):K('racine',fr,(x,0,z),rot,sc)
def rest(fr,m='blase',**k):
    lids(fr,m);look(fr);wings(fr,-38);shut(fr,1);head(fr);hands(fr,-52,60);beak(fr,0);body(fr);K('balancier',fr,None,(0,0,0));K('cle',fr,None,(0,0,0));K('maison',fr,(0,0,0),(0,0,0),1)
    for L in'GD':K('patte'+L,fr,(0,0,0),(0,0,0),1)
acts={}
for n in('blase','surpris','parle','content','inquiet'):
    acts[n]=act('pose_'+n);rest(1)
    if n=='surpris':lids(1,'grand');look(1,0,0,.82);wings(1,38);beak(1,34);head(1,1,(-4,0,0),-.05)
    if n=='parle':beak(1,32);wings(1,-30,18);head(1,1,(0,-5,6));look(1,.012,.0)
    if n=='content':lids(1,'grand');wings(1,52);beak(1,20);body(1,(0,0,0),1,.14);[K('patte'+L,1,None,(28,0,0)) for L in'GD']
    if n=='inquiet':lids(1,'triste');look(1,-.03,-.03);wings(1,-52);head(1,1,(10,8,0),.05)
acts['repos']=act('anim_repos')
for f_,k in((1,0),(25,1),(49,0)):
    rest(f_) if f_==1 else None
    K('maison',f_,(0,0,.012*k),(0,0,0));head(f_,1,(1.5*k,2-4*k,0));wings(f_,-38+5*k);K('balancier',f_,None,(0,18-36*k,0))
# le voyage : 120 images
acts['voyage']=act('anim_voyage');rest(1);K('balancier',1,None,(0,16,0));K('balancier',9,None,(0,-16,0));K('balancier',17,None,(0,16,0));K('balancier',26,None,(0,-22,0));K('balancier',34,None,(0,30,0))
lids(8,'blase');look(8);head(8);look(12,0,-.045);head(12,1,(9,0,0));look(20,0,-.045);head(20,1,(9,0,0));lids(20,'blase')
lids(23,'grand');look(23,0,0,.8);head(23,1,(-5,0,0),-.04);wings(20,-38);wings(24,42);beak(20,0);beak(24,22);hands(12,-52,60);hands(24,-20,460);hands(40,900,5200);hands(62,1800,10400);hands(72,1860,10860)
for i,f_ in enumerate(range(24,38,2)):K('maison',f_,(0,0,0),(0,(3.5 if i%2 else -3.5),0))
K('maison',38,(0,0,0),(0,0,0));K('cle',22,None,(0,0,0));K('cle',62,None,(0,-1440,0))
lids(32,'grand');head(32,1,(0,0,0),-.03);head(36,0);beak(32,20);beak(36,0);wings(32,42);wings(38,-62);shut(35,1);shut(39,0)
body(37);body(40,(0,0,0),(1.12,1.12,.82));body(43,(0,0,60),(.90,.90,1.18),.25);body(52,(0,0,900),(.8,.8,.95),.62);body(61,(0,0,1760),(.92,.92,1.14),.25);body(64,(0,0,1800),(1.16,1.16,.78),0);body(68,(0,0,1800),(.96,.96,1.05),0);body(72,(0,0,1800),1,0)
for L in'GD':K('patte'+L,40,None,(0,0,0),1);K('patte'+L,44,None,(35,0,0),(1,1,.5));K('patte'+L,59,None,(35,0,0),(1,1,.5));K('patte'+L,63,None,(0,0,0),1)
shut(73,0);shut(76,1.12);shut(79,1);head(74,0);head(78,1,(-6,0,0),-.13);head(82,1,(0,0,0),.02);wings(74,-62);wings(78,60);lids(74,'grand');look(74,0,0,1)
for a,b_ in((77,42),(82,3),(86,42),(91,0)):beak(a,b_)
head(86,1,(-5,0,0),-.10);head(91,1,(0,0,0),0);wings(86,55);wings(95,-38)
lids(93,'grand');lids(97,'ferme');lids(101,'blase');look(97);look(103,.032,0);look(109,.032,0);look(113,-.032,0);look(120,-.032,0);head(97);head(103,1,(0,0,-9));head(109,1,(0,0,-9));head(113,1,(0,0,9));head(120,1,(0,0,9))
K('balancier',72,None,(0,30,0));K('balancier',82,None,(0,-24,0));K('balancier',92,None,(0,18,0));K('balancier',102,None,(0,-14,0));K('balancier',112,None,(0,12,0))
for q in range(1):pass
S.render.engine='CYCLES';S.cycles.samples=40;S.cycles.use_denoising=True;S.view_settings.view_transform='Standard';S.render.image_settings.file_format='PNG'
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;bg=next(x for x in W.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(1,.97,.93,1);bg.inputs[1].default_value=.5
def area(p,e,sz,c):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;l.color=c;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p;o.rotation_euler=(V((0,0,1))-V(p)).to_track_quat('-Z','Y').to_euler()
area((-3,-4,4.5),240,2.5,(1,.95,.88));area((4,-3,2),70,3,(.8,.9,1));area((2,4,4),240,2,(1,.93,.8))
bpy.ops.mesh.primitive_plane_add(size=60);fl=bpy.context.object
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);C.objects.link(cam);S.camera=cam;cd.lens=70;cam.location=(0,-7.6,1.7);cam.rotation_euler=(V((0,0,1.02))-cam.location).to_track_quat('-Z','Y').to_euler()
S.render.resolution_x,S.render.resolution_y=640,800;cd.lens=88
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import coucou_matieres
def habiller(sortie):coucou_matieres.R.textures(coucou_matieres.TEXTURES);coucou_matieres.B.textures(coucou_matieres.TEXTURES);coucou_matieres.habiller(B,coucou_matieres.TEXTURES);coucou_matieres.polir(B,coucou_matieres.TEXTURES);coucou_matieres.finir(S,sortie)   # usure, relief et brillance ; après l'export .glb, qui garde les couleurs unies
S.render.fps=24;fl.hide_render=True;S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';bg.inputs[0].default_value=(1,.98,.96,1);bg.inputs[1].default_value=.55
S.frame_start,S.frame_end=1,48;R.animation_data.action=acts['repos'];S.frame_set(1);S.render.resolution_x,S.render.resolution_y=760,950;cd.lens=74
if sys.argv[1]=='poses':
    bpy.ops.object.select_all(action='DESELECT');R.select_set(True);B.select_set(True);bpy.context.view_layer.objects.active=R
    bpy.ops.export_scene.gltf(filepath='out/coucou.glb',use_selection=True,export_animation_mode='ACTIONS')
    habiller('/home/claude/m/out/coucou.blend');bpy.ops.wm.save_as_mainfile(filepath='/home/claude/m/out/coucou.blend',relative_remap=False)
    for n,a in(('blase',18),('surpris',-10),('parle',14),('content',0),('inquiet',16)):
        R.animation_data.action=acts[n];S.frame_set(1);R.rotation_euler=(0,0,rad(a));S.render.filepath=f'/home/claude/m/out/coucou_{n}.png';bpy.ops.render.render(write_still=True)
    print('TRIS',sum(len(p.vertices)-2 for p in B.data.polygons))
else:
    habiller(sys.argv[2]+'/x');S.cycles.samples=14;S.render.use_persistent_data=True;R.animation_data.action=acts['voyage'];R.rotation_euler=(0,0,rad(14))
    S.render.resolution_x,S.render.resolution_y=540,960;cd.lens=76;cam.location=(0,-7.6,1.9);cam.rotation_euler=(V((0,0,1.22))-cam.location).to_track_quat('-Z','Y').to_euler()
    fr=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else range(1,121,2)
    for n in fr:S.frame_set(n);S.render.filepath=f'{sys.argv[2]}/{n:04d}.png';bpy.ops.render.render(write_still=True)
