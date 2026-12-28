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
# --- tête
HC=Vector((0,0,1.38)); HR=(.56,.51,.50)
def surf(x,dz,off=0):
    k=max(0,1-(x/HR[0])**2-(dz/HR[2])**2); return Vector((x,-(HR[1]+0)*sqrt(k)-off,HC.z+dz))
ell('Tete',HC,HR,'peau','tete',seg=64)
ell('Nez',surf(0,-.115,.012),(.062,.05,.05),'nez','tete')
def decal(n,c,poly,m,b,off=.008,rings=5):
    v=[surf(c[0],c[1],off)];f=[];N=len(poly)
    for i in range(1,rings+1):
        for x,z in poly: v.append(surf(c[0]+x*i/rings,c[1]+z*i/rings,off*(1 if i<rings else -.4)))
    for j in range(N): f.append((0,1+j,1+(j+1)%N))
    for i in range(rings-1):
        for j in range(N):
            k=(j+1)%N; f.append((1+i*N+j,1+i*N+k,1+(i+1)*N+k,1+(i+1)*N+j))
    return mesh(n,v,f,m,b)
el=lambda a,b,N=36:[(a*cos(2*pi*i/N),b*sin(2*pi*i/N)) for i in range(N)]
for s,L in((1,'G'),(-1,'D')):
    p=surf(s*.195,-.03); rz=s*.36
    ell('Oeil',p,(.068,.03,.092),'noir','oeil'+L,(0,0,rz))
    ell('Reflet',p+Vector((.022,-.032,.036)),(.021,.012,.024),'blanc','oeil'+L,(0,0,rz),16)
    ell('Iris',p+Vector((-.002*s,-.0125,-.033)),(.043,.021,.044),'iris','oeil'+L,(0,0,rz),24)
    ell('Reflet2',p+Vector((-.026,-.031,-.034)),(.011,.008,.013),'blanc','oeil'+L,(0,0,rz),12)
    tube('OeilJoie',[surf(s*.195+.075*cos(t),-.055+.075*sin(t),.008) for t in[pi*i/14 for i in range(15)]],.017,'noir','joie'+L)
    tube('Sourcil',[surf(s*.2+x,.112+.025*(1-(x/.085)**2),.014) for x in[-.085+.17*i/10 for i in range(11)]],.021,'cheveux','sourcil'+L)
    decal('Joue',(s*.32,-.155),el(.068,.042),'joue','tete',.006)
mz=-.235
tube('B_neutre',[surf(x,mz-.008+.35*x*x*11,.006) for x in[-.075+.15*i/12 for i in range(13)]],.014,'bouche','b_neutre')
decal('B_rire',(0,mz-.02),[(.125*cos(t),(.028 if sin(t)>0 else .1)*sin(t)) for t in[2*pi*i/48 for i in range(48)]],'bouche','b_rire')
decal('B_rire_l',(0,mz-.078),el(.06,.026),'joue','b_rire',.013,3)
decal('B_oh',(0,mz-.03),el(.05,.068),'bouche','b_oh')
tube('B_onde',[surf(x,mz+.017*sin(x/.1*2*pi*1.0+0),.006) for x in[-.11+.22*i/28 for i in range(29)]],.014,'bouche','b_onde')
decal('B_parle',(0,mz-.02),el(.066,.05),'bouche','b_parle'); decal('B_parle_l',(0,mz-.045),el(.038,.018),'joue','b_parle',.013,3)
decal('B_e',(0,mz-.01),el(.088,.027),'bouche','b_e')
tube('B_triste',[surf(x,mz-.012-.35*x*x*15,.006) for x in[-.075+.15*i/12 for i in range(13)]],.014,'bouche','b_triste')
# cheveux au bol
def lat(a):
    a=abs((a+pi)%(2*pi)-pi); u=min(1,a/(pi/2)); w=max(0,(a-pi/2)/(pi/2))
    front=31-22*(u**4); return rad(front-38*(w*w*(3-2*w)) + (2.6*cos(a*7+.6)*max(0,1-a/1.5)))
v=[];f=[];N=96;prof=[(i/16,1.10) for i in range(1,16)]+[(1.0,1.105),(1.018,1.09),(1.02,1.05),(1.0,.97)]
for u,k in prof:
    for j in range(N):
        a=2*pi*j/N; l=lat(a); th=u*(pi/2-l)
        k2=k+(.013*u*cos(13*a+2.2*u)+.007*u*cos(23*a-1.5*u) if u<=1.0 else .006*cos(13*a+2.2)) if k>1 else k; v.append(HC+Vector((HR[0]*k2*sin(th)*sin(a),-HR[1]*k2*sin(th)*cos(a),HR[2]*k2*cos(th))))
v.append(HC+Vector((0,0,HR[2]*1.10)));t0=len(v)-1
for j in range(N): f.append((t0,j,(j+1)%N))
for i in range(len(prof)-1):
    for j in range(N):
        k=(j+1)%N; f.append((i*N+j,i*N+k,(i+1)*N+k,(i+1)*N+j))
mesh('Cheveux',v,f,'cheveux','tete')
# capuche : coque ouverte autour du visage
v=[];f=[];N=96;Q=[]
def b0(g):
    zz=.60 if sin(g)>0 else .84
    return math.asin(min(.97,1/sqrt((cos(g)/.80)**2+(sin(g)/zz)**2)))
def hp(b,g,k):
    d=Vector((sin(b)*cos(g),-cos(b),sin(b)*sin(g)));u=max(0,d.z)
    k=k+.05*u**9
    return HC+Vector((HR[0]*k*d.x,HR[1]*k*d.y+.02,HR[2]*k*d.z))
R_=[(0,.985,0),(-.035,1.05,0),(-.055,1.12,0),(-.02,1.185,0),(.04,1.19,0),(.09,1.165,0)]+[(None,1.155,i/22) for i in range(3,22)]
for db,k,u in R_:
    for j in range(N):
        g=2*pi*j/N;B0=b0(g);b=B0+db if db is not None else B0+(pi-B0)*u;v.append(hp(b,g,k))
v.append(hp(pi,0,1.155));e=len(v)-1
for i in range(len(R_)-1):
    for j in range(N):k=(j+1)%N;f.append((i*N+j,i*N+k,(i+1)*N+k,(i+1)*N+j))
for j in range(N):f.append((e,(len(R_)-1)*N+j,(len(R_)-1)*N+(j+1)%N))
mesh('Capuche',v,f,'capuche','tete')
# la pointe = trait du « ! »
SZ=2.05;SL=.86;NB=10
def tr(u):return .088+.125*u**.9
pt=[(.03,-.0),(.066,.004),(.084,.022)]+[(tr(t/24),.04+(SL-.17)*t/24) for t in range(0,25)]+[(.213-.085*(1-cos(t)),SL-.13+.125*sin(t)) for t in[pi/2*i/10 for i in range(1,10)]]+[(.11,SL-.002),(.02,SL)]
lathe('Trait',pt,'capuche','tige1',Matrix.Translation((0,.02,SZ)),48)
qp=[Vector((.205*cos(t),.02,SZ+.60+.205*sin(t))) for t in[rad(172-262*i/30) for i in range(31)]]+[Vector((0,.02,SZ+z)) for z in(.33,.24,.14,.06)]
tube('TraitQ',qp,.088,'capuche','quest')
lathe('Lien',[(.05,-.09),(.062,-.07),(.055,-.03),(.055,.03)],'noir','tete',Matrix.Translation((0,.02,SZ)),28)
# --- corps
def dens(pr,n=5):
    o=[]
    for (r1,z1),(r2,z2) in zip(pr,pr[1:]):o+=[(r1+(r2-r1)*i/n,z1+(z2-z1)*i/n) for i in range(n)]
    return o+[pr[-1]]
TP=[(.365,.385),(.358,.42),(.349,.45),(.332,.50),(.315,.56),(.299,.61),(.285,.66),(.270,.72),(.255,.78),(.238,.83),(.215,.87),(.185,.90),(.14,.925),(.05,.94)]
lathe('Tunique',[(.20,.38),(.345,.36)]+TP,'tunique','corps',sy=.85,seg=96,pli=True)
def tsurf(a,z,off):
    for (r1,z1),(r2,z2) in zip(TP,TP[1:]):
        if z1<=z<=z2: q=r1+(r2-r1)*(z-z1)/(z2-z1);break
    q=q*fold(a,z)+off; return Vector((q*cos(a),q*.85*sin(a),z))
A0,A1,Z0,Z1=-pi/2-.84,-pi/2-.38,.42,.555;G=8
gv=[tsurf(A0+(A1-A0)*i/G,Z0+(Z1-Z0)*j/G,.010 if 0<i<G and 0<j<G else .001) for j in range(G+1) for i in range(G+1)]
mesh('Piece',gv,[(j*9+i,j*9+i+1,j*9+i+10,j*9+i+9) for j in range(G) for i in range(G)],'piece','corps')
def st(a,z,da,dz):tube('Point',[tsurf(a-da,z-dz,.010),tsurf(a,z,.014),tsurf(a+da,z+dz,.010)],.0042,'col','corps')
for q in(.18,.5,.82):
    a=A0+(A1-A0)*q;z=Z0+(Z1-Z0)*q
    st(a,Z0,0,.012);st(a,Z1,0,.012);st(A0,z,.034,0);st(A1,z,.034,0)
lathe('Ourlet',[(.33,.352),(.372,.352),(.38,.375),(.372,.402),(.33,.402)],'col','corps',sy=.85,seg=96,pli=True)
lathe('Ceinture',[(.29,.575),(.325,.575),(.33,.60),(.318,.64),(.27,.64)],'cuir','corps',sy=.85)
ell('Boucle',(0,-.283,.607),(.05,.022,.042),'or_','corps')
def zig(t):return 1
v=[];f=[];N=88;pr=[(.13,.965,0),(.20,.945,0),(.262,.89,0),(.300,.82,0),(.322,.755,1),(.316,.735,1),(.285,.75,1),(.20,.86,0)]
for r1,z,w in pr:
    for j in range(N):t=2*pi*j/N;v.append(Vector((r1*cos(t),r1*.92*sin(t),z-(.045*abs(cos(5.5*t+.785))**1.0-.02)*w)))
for i in range(len(pr)-1):
    for j in range(N):k=(j+1)%N;f.append((i*N+j,i*N+k,(i+1)*N+k,(i+1)*N+j))
mesh('Collerette',v,f,'capuche','corps')
ell('Bourse',(.225,-.215,.525),(.068,.05,.075),'cuir','corps')
for s,L in((1,'G'),(-1,'D')):
    lathe('Jambe',dens([(.085,.12),(.1,.15),(.105,.45),(.05,.47)],10),'pantalon','jambe'+L,Matrix.Translation((s*.15,0,0)),24)
    ell('Botte',(s*.15,-.045,.075),(.112,.165,.085),'cuir','jambe'+L)
    lathe('Tige',[(.09,.06),(.112,.08),(.112,.19),(.124,.2),(.124,.225),(.09,.23)],'cuir','jambe'+L,Matrix.Translation((s*.15,0,0)),28)
    T=Matrix.Translation((s*.235,0,.81))@Matrix.Rotation(-s*rad(28),4,'Y')
    lathe('Manche',dens([(.02,.075),(.055,.06),(.078,.02),(.085,-.05),(.098,-.21),(.09,-.225),(.05,-.225)]),'tunique','bras'+L,T,28)
    lathe('Poignet',[(.05,-.2),(.102,-.2),(.108,-.22),(.102,-.245),(.05,-.245)],'col','bras'+L,T,28)
    ell('Main',T@Vector((0,0,-.30)),(.083,.083,.088),'peau','bras'+L)
    ell('Pouce',T@Vector((-s*.03,-.075,-.285)),(.03,.036,.036),'peau','bras'+L)
ELB=.115;KNEE=.30
def split(o,A,B,h):
    gA=o.vertex_groups[A];gB=o.vertex_groups.new(name=B)
    for q in o.data.vertices:
        w=max(0,min(1,h(q.co)));w=w*w*(3-2*w);gA.add([q.index],1-w,'REPLACE');gB.add([q.index],w,'REPLACE')
for o in parts:
    g=o.vertex_groups[0].name
    if g[:4]=='bras':
        L=g[4];sg=1 if L=='G' else -1;S0=Vector((sg*.235,0,.81));ax=Vector((sg*sin(rad(28)),0,-cos(rad(28))))
        split(o,g,'avantbras'+L,lambda c:((c-S0).dot(ax)-ELB)/.07+.5)
    elif g[:5]=='jambe':split(o,g,'mollet'+g[5],lambda c:(KNEE-c.z)/.07+.5)
# --- marqueurs de quête
o=next(o for o in parts if o.name=='Trait')
o.vertex_groups.clear();G_=[o.vertex_groups.new(name='tige%d'%(i+1)) for i in range(NB)]
for q in o.data.vertices:
    u=max(0,min(NB-1e-4,(q.co.z-SZ)/SL*NB-.5)) if q.co.z>SZ else 0
    i=int(u);w=u-i;w=w*w*(3-2*w)
    if i+1<NB:G_[i].add([q.index],1-w,'REPLACE');G_[i+1].add([q.index],w,'REPLACE')
    else:G_[i].add([q.index],1,'REPLACE')
# --- armature
A=bpy.data.armatures.new('Squelette'); R=bpy.data.objects.new('Squelette',A); C.objects.link(R)
bpy.context.view_layer.objects.active=R; bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,p=None):
    b=A.edit_bones.new(n); b.head=h; b.tail=t
    if p: b.parent=A.edit_bones[p]
bone('racine',(0,0,0),(0,0,.2)); A.edit_bones['racine'].use_deform=False
bone('corps',(0,0,.42),(0,0,.88),'racine'); bone('tete',(0,0,.92),(0,0,1.8),'corps')
for s,L in((1,'G'),(-1,'D')):
    bone('jambe'+L,(s*.15,0,.43),(s*.15,0,.05),'racine')
    bone('bras'+L,(s*.235,0,.81),(s*(.235+.33*sin(rad(28))),0,.81-.33*cos(rad(28))),'corps')
    bone('avantbras'+L,(s*(.235+.115*sin(rad(28))),0,.81-.115*cos(rad(28))),(s*(.235+.33*sin(rad(28))),0,.81-.33*cos(rad(28))),'bras'+L)
    bone('mollet'+L,(s*.15,0,.30),(s*.15,0,.05),'jambe'+L)
    for n,x,z in(('oeil',.195,-.03),('joie',.195,-.03),('sourcil',.2,.14)):
        p=surf(s*x,z); bone(n+L,p,p+Vector((0,0,.08)),'tete')
for n in('b_neutre','b_rire','b_oh','b_onde','b_parle','b_e','b_triste'):
    p=surf(0,mz); bone(n,p,p+Vector((0,0,.08)),'tete')
bone('quest',(0,.02,SZ),(0,.02,SZ+.3),'tete')
for i in range(NB): bone('tige%d'%(i+1),(0,.02,SZ+SL*i/NB),(0,.02,SZ+SL*(i+1)/NB),'tete' if i==0 else 'tige%d'%i)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
B=parts[0]; bpy.context.view_layer.objects.active=B; bpy.ops.object.join(); B.name='Mascotte'; B.data.name='Mascotte'
B.parent=R; B.modifiers.new('Squelette','ARMATURE').object=R
# --- poses : rotations en degrés dans les axes du monde, relatives au parent
P=R.pose.bones
for p in P:p.rotation_mode='QUATERNION'
MO=('b_neutre','b_rire','b_oh','b_onde','b_parle','b_e','b_triste')
EXCL=[0]*NB; QUEST=[0]*NB+[0]; TOMBE=[8,14,20,24,24,22,18,12,8,4]; MOU=[4,6,8,9,9,8,7,6,5,4]
def tige(sh,face=0,sx=0,ep=1):
    # sh : angle de chaque segment (droite +) ; face : fait pivoter la forme vers la caméra
    d={}
    for i,a in enumerate(sh[:NB]):d['tige%d'%(i+1)]=(sx,a,0)
    return d
def setp(fr,rot={},loc={},mouth='b_neutre',eye=1,joy=False,mark='m_excl',ms=1,T=EXCL,ep=1,sx=0):
    rot={**rot,**tige(T,sx=sx)}
    for p in P:
        b=p.bone.matrix_local.to_3x3(); r=Euler([rad(a) for a in rot.get(p.name,(0,0,0))]).to_matrix()
        p.rotation_quaternion=(b.inverted()@r@b).to_quaternion(); p.location=b.inverted()@Vector(loc.get(p.name,(0,0,0)))
        s=1;n=p.name
        if n in MO:s=float(n==mouth)
        elif n[:4]=='oeil':s=0 if joy else eye
        elif n[:4]=='joie':s=float(joy)
        p.scale=(max(s,.001),)*3
        if n=='quest':p.scale=(1.0 if T is QUEST else .001,)*3
        if T is QUEST and n=='tige1':p.scale=(.001,)*3
        elif n[:4]=='tige':p.scale=(ep,1.28 if ep<.8 else 1,ep) if n=='tige1' else (1,1,1)
        for k in('rotation_quaternion','location','scale'):p.keyframe_insert(k,frame=fr)
R.animation_data_create()
def act(n):
    a=bpy.data.actions.new(n);a.use_fake_user=True;R.animation_data.action=a;return a
POSES=dict(
 neutre=dict(rot=dict(brasG=(0,12,0),brasD=(0,-12,0),avantbrasG=(-14,0,0),avantbrasD=(-14,0,0),tete=(0,3,0),sourcilG=(0,7,0),sourcilD=(0,-7,0)),loc=dict(sourcilG=(0,-.012,.016),sourcilD=(0,-.012,.016))),
 content=dict(rot=dict(brasG=(0,-92,0),brasD=(0,92,0),avantbrasG=(0,-48,0),avantbrasD=(0,48,0),molletG=(22,0,0),molletD=(22,0,0),tete=(-5,-5,0),jambeG=(0,-10,0),jambeD=(0,10,0)),loc=dict(racine=(0,0,.12),sourcilG=(0,-.012,.03),sourcilD=(0,-.012,.03)),mouth='b_rire',joy=True,T=[-3]*10),
 surpris=dict(rot=dict(brasG=(-25,-30,0),brasD=(-25,30,0),avantbrasG=(-30,-55,0),avantbrasD=(-30,55,0),corps=(-6,0,0),tete=(-4,0,0)),loc=dict(sourcilG=(0,-.02,.045),sourcilD=(0,-.02,.045)),mouth='b_oh',eye=1.22,ep=1.12),
 perdu=dict(rot=dict(brasG=(0,-18,0),brasD=(0,18,0),avantbrasG=(-25,-62,0),avantbrasD=(-25,62,0),tete=(0,13,-8),sourcilG=(0,14,0),sourcilD=(0,-14,0)),loc=dict(sourcilG=(0,-.012,.03)),mouth='b_onde',T=QUEST,ep=.50),
 coince=dict(rot=dict(corps=(13,0,0),brasG=(-78,0,0),brasD=(-62,0,0),jambeG=(-34,0,0),jambeD=(26,0,0),molletG=(24,0,0),molletD=(22,0,0),avantbrasG=(-18,0,0),avantbrasD=(-24,0,0),tete=(-6,0,0),sourcilG=(0,16,0),sourcilD=(0,-16,0)),loc=dict(racine=(0,0,.0)),mouth='b_onde',eye=1,sx=-3,T=[0]*10))
POSES['triste']=dict(rot=dict(corps=(7,0,0),tete=(12,0,0),brasG=(-6,16,0),brasD=(-6,-16,0),avantbrasG=(-6,0,0),avantbrasD=(-6,0,0),sourcilG=(0,18,0),sourcilD=(0,-18,0)),loc=dict(sourcilG=(0,-.01,.012),sourcilD=(0,-.01,.012)),mouth='b_triste',T=TOMBE,ep=.92)
POSES['explique']=dict(rot=dict(tete=(0,-6,-6),brasD=(-20,20,0),avantbrasD=(-45,70,0),brasG=(0,-4,0),avantbrasG=(-40,30,0),sourcilG=(0,-6,0)),loc=dict(sourcilG=(0,-.015,.03),sourcilD=(0,-.008,.012)),mouth='b_parle',T=[-2]*10)
acts={}
for n,d in POSES.items(): acts[n]=act('pose_'+n); setp(1,**d)
def loop(n,frames):
    acts[n]=act(n)
    for fr,d in frames:setp(fr,**d)
idle=lambda k:dict(T=[1.2-2.4*k]*10,rot=dict(brasG=(0,12-5*k,0),brasD=(0,-12+5*k,0),avantbrasG=(-14,0,0),avantbrasD=(-14,0,0),sourcilG=(0,7,0),sourcilD=(0,-7,0),tete=(1.5*k,3-6*k,0)),loc=dict(sourcilG=(0,-.012,.016),sourcilD=(0,-.012,.016),corps=(0,0,.014*k)))
loop('anim_repos',[(1,idle(0)),(25,idle(1)),(49,idle(0))])
def walk(k,h,h2=False):return dict(sx=-2.4+(1.4 if h>0 else -.8),rot=dict(jambeG=(-30*k,0,0),jambeD=(30*k,0,0),molletG=(8+14*max(0,-k)+(26 if k==0 and h2 else 0),0,0),molletD=(8+14*max(0,k)+(26 if k==0 and not h2 else 0),0,0),brasG=(32*k,8,0),brasD=(-32*k,-8,0),avantbrasG=(-26-12*k,0,0),avantbrasD=(-26+12*k,0,0),corps=(4,0,0),tete=(-2,3*k,0)),loc=dict(racine=(0,0,h)))
loop('anim_marche',[(1,walk(1,-.03)),(7,walk(0,.02)),(13,walk(-1,-.03)),(19,walk(0,.02,True)),(25,walk(1,-.03))])
# --- scène
S.render.engine='CYCLES'; S.cycles.samples=int(sys.argv[2]); S.cycles.use_denoising=True; S.render.film_transparent=True
S.view_settings.view_transform='Standard'; S.render.fps=24; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
S.render.resolution_x,S.render.resolution_y=1080,1440; S.render.resolution_percentage=int(sys.argv[1])
W=bpy.data.worlds.new('Monde');S.world=W;W.use_nodes=True
bg=next(x for x in W.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.9,.95,1,1);bg.inputs[1].default_value=.45
def area(n,p,e,sz,c):
    l=bpy.data.lights.new(n,'AREA');l.energy=e;l.size=sz;l.color=c;o=bpy.data.objects.new(n,l);C.objects.link(o);o.location=p
    o.rotation_euler=(Vector((0,0,1.2))-Vector(p)).to_track_quat('-Z','Y').to_euler()
area('Principale',(-3,-4,4.5),260,2.5,(1,.95,.88));area('Appoint',(4,-3,2),70,3,(.8,.9,1));area('Contour',(2,4,4),260,2,(1,.93,.8))
cd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',cd);C.objects.link(cam);S.camera=cam;cd.lens=76
cam.location=(0,-10.4,1.75);cam.rotation_euler=(Vector((0,0,1.42))-cam.location).to_track_quat('-Z','Y').to_euler();cd.sensor_fit='VERTICAL';cd.sensor_height=25
# export
R.animation_data.action=acts['anim_repos'];S.frame_start,S.frame_end=1,48;S.frame_set(1)
bpy.ops.object.select_all(action='DESELECT');R.select_set(True);B.select_set(True)
bpy.ops.export_scene.gltf(filepath='out/mascotte_v3.glb',use_selection=True,export_animation_mode='ACTIONS',export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/m/out/mascotte_v3.blend')
print('TRIS',sum(len(p.vertices)-2 for p in B.data.polygons))
# rendus
wall=[]
def rd(n,ang,name):
    R.animation_data.action=acts[n];S.frame_set(1);R.rotation_euler=(0,0,rad(ang));S.render.filepath=f'/home/claude/m/out/v3_{name}.png';bpy.ops.render.render(write_still=True)
for n,a in(('neutre',18),('content',0),('surpris',-12),('perdu',12),('triste',14),('explique',-14)):rd(n,a,'pose_'+n)
for a in(0,45,90,180):rd('neutre',a,'tour_%d'%a)
cam.location=(0,-5.2,1.45);cam.rotation_euler=(Vector((0,0,1.42))-cam.location).to_track_quat('-Z','Y').to_euler();rd('neutre',20,'visage')
cam.location=(0,-10.4,1.75);cam.rotation_euler=(Vector((0,0,1.42))-cam.location).to_track_quat('-Z','Y').to_euler()
mw=[mat('Pierre%d'%i,h,.9) for i,h in enumerate(('8D8A92','9C98A0','7F7C86'))]
for r in range(9):
    for c in range(3):
        y0=-.45+(c-.5+(.5 if r%2 else 0))*.42
        bpy.ops.mesh.primitive_cube_add(size=1,location=(.88,y0,.12+r*.245));o=bpy.context.object;o.scale=(.3,.415,.243)
        o.data.materials.append(mw[(r*2+c)%3]);m=o.modifiers.new('b','BEVEL');m.width=.03;m.segments=3
R.location.x=.0

wx=[o for o in bpy.data.objects if o.name.startswith('Cube')]
rd('coince',52,'pose_coince')

if len(sys.argv)>3:
    for o in list(bpy.data.objects):
        if o.name.startswith('Cube'):o.hide_render=True
    S.render.resolution_percentage=25;R.rotation_euler=(0,0,rad(50));R.animation_data.action=acts['anim_marche']
    for f in(1,4,7,10,13):
        S.frame_set(f);S.render.filepath=f'/home/claude/m/t/w{f:02d}.png';bpy.ops.render.render(write_still=True)
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='out/mascotte_v3.glb')
    print('GLB',[a.name for a in bpy.data.actions],[(o.name,o.type) for o in bpy.data.objects])

for o in wx:o.hide_render=True
R.location.x=0;R.rotation_euler=(0,0,rad(50));S.render.resolution_percentage=30;R.animation_data.action=acts['anim_marche']
for f in(1,4,7,10,13,16,19,22):
    S.frame_set(f);S.render.filepath=f'/home/claude/m/t/m{f:02d}.png';bpy.ops.render.render(write_still=True)
