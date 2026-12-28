import bpy, math, sys, random
from math import sin,cos,pi,radians as rad
from mathutils import Vector,Euler,Matrix
MODE=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath='/home/claude/m/out/mascotte_v3.blend')
S=bpy.context.scene; random.seed(4)
R=bpy.data.objects['Squelette'];P=R.pose.bones
for o in list(bpy.data.objects):
    if o.type=='LIGHT':bpy.data.objects.remove(o)
def col(n):
    c=bpy.data.collections.new(n);S.collection.children.link(c);return c
DEC,MUR,CH=col('Décor'),col('Mur'),col('Chemin');cur=DEC
def lin(h): return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)
_m={}
def mat(h,r=.8,e=0):
    if (h,e) in _m:return _m[h,e]
    m=bpy.data.materials.new('D_'+h);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(h);b.inputs['Roughness'].default_value=r
    if e:b.inputs['Emission Color'].default_value=lin(h);b.inputs['Emission Strength'].default_value=e
    m.diffuse_color=lin(h);_m[h,e]=m;return m
def put(n,v,f,h,smooth=False,bev=0,e=0,par=None,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1)):
    d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update()
    import bmesh
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(d);bm.free()
    for p in d.polygons:p.use_smooth=smooth
    d.materials.append(mat(h,.8,e));o=bpy.data.objects.new(n,d);cur.objects.link(o);o.location=loc;o.rotation_euler=rot;o.scale=sc;o.parent=par
    if bev:m=o.modifiers.new('Biseau','BEVEL');m.width=bev;m.segments=2
    return o
def box(n,c,s,h,bev=.02,**k):
    x,y,z=(a/2 for a in s);v=[(i*x,j*y,l*z) for i in(-1,1) for j in(-1,1) for l in(-1,1)]
    return put(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],h,bev=bev,loc=c,**k)
def lathe(n,prof,h,c=(0,0,0),seg=16,smooth=True,**k):
    v=[(r*cos(2*pi*j/seg),r*sin(2*pi*j/seg),z) for r,z in prof for j in range(seg)];L=len(prof)
    f=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(L-1) for j in range(seg)]+[tuple(range(seg)),tuple(range((L-1)*seg,L*seg))]
    return put(n,v,f,h,smooth=smooth,loc=c,**k)
def ball(n,c,r,h,seg=20,**k):
    pr=[(max(.001,sin(pi*i/12)),-cos(pi*i/12)) for i in range(13)]
    return lathe(n,pr,h,c,seg,sc=r if hasattr(r,'__len__') else (r,)*3,**k)
# --- sol
put('Herbe',[(-60,-20,0),(60,-20,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],'86BF5A')
def w(x,s):return s*(.78+.07*sin(x*1.9+s)+.05*sin(x*4.1))
xs=[-9+.2*i for i in range(91)]
put('Sentier',[(x,w(x,-1),.012) for x in xs]+[(x,w(x,1),.012) for x in xs],[(i,i+1,i+92,i+91) for i in range(90)],'D9B884')
for i in range(34):
    x=random.uniform(-6,6);y=random.uniform(-.65,.65);r=random.uniform(.05,.12)
    if abs(x-1)>.35: ball('Caillou',(x,y,.012),(r,r*.75,.022),random.choice(['C6A26F','CDB48D','BFA078']),12)
def tuft(x,y,s):
    v=[];f=[]
    for k in range(5):
        a=random.uniform(0,6.28);dx,dy=cos(a)*.05*s,sin(a)*.05*s;t=random.uniform(.12,.22)*s;b=len(v)
        v+=[(dx-.022*s,dy,0),(dx+.022*s,dy,0),(dx,dy+.02*s,0),(dx*2.6,dy*2.6,t)];f+=[(b,b+1,b+3),(b+1,b+2,b+3),(b+2,b,b+3)]
    put('Touffe',v,f,random.choice(['6CA846','78B44E','5F9A40']),loc=(x,y,0))
for i in range(170):
    x=random.uniform(-6,7);y=random.choice([random.uniform(-4.5,-.98),random.uniform(1.0,4)])
    tuft(x,y,random.uniform(.8,1.5))
    if i%6==0:
        h=random.choice(['F7F2E6','F3C84B','E98BB0']);x+=.12;lathe('Tige',[(.008,0),(.008,.16)],'5F9A40',(x,y,0),6);ball('Fleur',(x,y,.18),(.04,.04,.028),h,10)
# --- maisons
def house(x,y,W,D,H,rh,rz,wall,roof):
    e=bpy.data.objects.new('Maison',None);cur.objects.link(e);e.location=(x,y,0);e.rotation_euler=(0,0,rz);k=dict(par=e)
    put('Murs',[(-W/2,-D/2,0),(W/2,-D/2,0),(W/2,D/2,0),(-W/2,D/2,0),(-W/2,-D/2,H),(W/2,-D/2,H),(W/2,D/2,H),(-W/2,D/2,H),(0,-D/2,H+rh),(0,D/2,H+rh)],
      [(0,1,5,8,4),(2,3,7,9,6),(1,2,6,5),(3,0,4,7),(4,8,9,7),(5,6,9,8)],wall,**k)
    ang=math.atan2(rh,W/2);L=math.hypot(rh,W/2)+.4
    for s in(1,-1):
        c=Vector((s*(W/4+.12),0,H+rh/2-.02));N=6
        for i in range(N):   # rangs de tuiles
            t=(i+.5)/N-.5;off=Vector((s*cos(ang),0,-sin(ang)))*t*L+Vector((s*sin(ang),0,cos(ang)))*.09
            box('Tuiles',c+off,(L/N+.07,D+.5,.11),roof,.03,rot=(0,s*(ang+.07),0),**k)
    box('Faitage',(0,0,H+rh+.17),(.34,D+.56,.2),roof,.06,**k)
    b='6B4630';f=-D/2-.03
    for px in(-W/2+.08,W/2-.08):box('Poutre',(px,f,H/2),(.17,.12,H),b,**k)
    for z in(.08,H*.55,H):box('Poutre',(0,f,z),(W,.11,.15),b,**k)
    box('Poutre',(0,f,H+rh*.42),(.14,.1,rh*.84),b,**k)
    box('Porte',(-W*.2,f-.02,.62),(.72,.1,1.24),'8A5634',.05,**k);ball('Poignee',(-W*.2+.24,f-.1,.62),.04,'F1BF3A',10,**k)
    for wx,wz in((W*.23,H*.32),(-W*.22,H*.78),(W*.22,H*.78)):
        box('Cadre',(wx,f-.02,wz),(.68,.1,.62),b,**k);box('Vitre',(wx,f-.05,wz),(.52,.08,.46),'FFDF8A',.01,e=.5,**k)
        box('Croisillon',(wx,f-.1,wz),(.05,.03,.46),b,.005,**k);box('Croisillon',(wx,f-.1,wz),(.52,.03,.05),b,.005,**k)
    box('Cheminee',(W*.27,.3,H+rh*.75),(.42,.42,1.3),'93887F',.04,**k)
house(-2.1,5.2,3.3,3,2.7,1.9,.12,'F2E3C2','6B6F92');house(2.6,6.6,3.6,3,3.0,2.1,-.14,'E9D4B4','4F7FA3');house(-6.6,8.5,3.6,3,2.8,2,.3,'EFDDBB','5F8A8B');house(7,9,3.6,3,2.8,2,-.3,'F2E3C2','6B6F92')
def tree(x,y,s):
    lathe('Tronc',[(.2*s,0),(.13*s,.4*s),(.11*s,1.5*s)],'7A5236',(x,y,0),12)
    for dx,dy,dz,r in((0,0,2.1,.85),(.55,-.1,1.75,.58),(-.55,.05,1.8,.6),(.1,-.25,2.65,.55)):ball('Feuillage',(x+dx*s,y+dy*s,dz*s),r*s,random.choice(['5E9E45','69AB4C','559240']))
tree(.45,8.6,1.7);tree(-4.6,4.6,1.1);tree(5.2,4.4,1.15);tree(-1,12,2.1);tree(4.6,12,2)
for x,y,r,h in((-9,34,13,'8DC68C'),(10,38,15,'7DB98A'),(0,46,17,'A3D0B0')):ball('Colline',(x,y,-3),(r,8,r*.72),h,40)
for x,z,s in((-4.5,14.5,1.1),(3.6,17,1.3),(9,13,1),(-10,18,1.2)):
    for dx,dz,r in((0,0,1),(1.1,-.15,.75),(-1.1,-.2,.7),(.5,.4,.75)):ball('Nuage',(x+dx*s,30,z+dz*s),(r*s*1.15,r*s*.6,r*s*.75),'FFFFFF',e=.25)
for i in range(6):  # clôture
    x=-5.6+i*.62;box('Piquet',(x,1.75,.36),(.13,.1,.72),'A9774A',.03,rot=(0,random.uniform(-.05,.05),0))
for z in(.28,.54):box('Traverse',(-4.05,1.7,z),(3.4,.06,.1),'B98655')
def barrel(x,y):
    lathe('Tonneau',[(.2,0),(.25,.02),(.31,.32),(.25,.64),(.21,.65),(.2,.61)],'9C673D',(x,y,0),20)
    for z,r in((.14,.285),(.5,.285)):lathe('Cercle',[(r-.03,z-.03),(r,z-.03),(r,z+.03),(r-.03,z+.03)],'5C5B63',(x,y,0),20)
barrel(-1.35,1.65);barrel(-.75,1.95)
# coffre = destination
box('Coffre',(2.55,.1,.24),(.78,.52,.46),'8C5631',.03)
v=[(sx*.39,-.26*cos(pi*i/10),.26*sin(pi*i/10)) for sx in(-1,1) for i in range(11)]
put('Couvercle',v,[(i,i+1,i+12,i+11) for i in range(10)]+[tuple(range(11)),tuple(range(11,22)),(0,10,21,11)],'9C6238',loc=(2.55,.1,.47),bev=.015)
for dx in(-.27,.27):box('Ferrure',(2.55+dx,.1,.25),(.08,.56,.5),'F1BF3A',.01)
box('Serrure',(2.55,-.18,.44),(.16,.07,.2),'F1BF3A',.02)
# --- mur
cur=MUR;WX=1.0
for r in range(8):
    y=-.5;first=True
    while y<2.0:
        L=random.uniform(.42,.62)*(.55 if first and r%2 else 1);first=False;L=min(L,2.05-y)
        box('Pierre',(WX+random.uniform(-.012,.012),y+L/2,.13+r*.25),(.34,L-.02,.235),random.choice(['9A97A3','8B8893','A6A3AD','928D97']),.035);y+=L
for i in range(5):box('Chaperon',(WX,-.25+i*.55,2.06),(.46,.53,.13),'B4B0B8',.03)
box('Mortier',(WX,.77,1.0),(.27,2.45,1.98),'6F6B76',0)
# --- animation
S.render.fps=24;S.frame_start,S.frame_end=1,341
a=bpy.data.actions.new('scene_mur');a.use_fake_user=True;R.animation_data.action=a
MO=('b_neutre','b_rire','b_oh','b_onde','b_parle','b_e','b_triste')
TOMBE=[8,14,20,24,24,22,18,12,8,4]
def tg(sx=0,sh=(0,)*10):return {'tige%d'%(i+1):(sx,sh[i],0) for i in range(10)}
def body(fr,rot={},loc={},T=None):
    rot={**rot,**(T or tg())}
    for p in P:
        n=p.name
        if n in MO or n=='quest' or n[:4] in('oeil','joie'):continue
        b=p.bone.matrix_local.to_3x3();p.rotation_quaternion=(b.inverted()@Euler([rad(t) for t in rot.get(n,(0,0,0))]).to_matrix()@b).to_quaternion()
        p.location=b.inverted()@Vector(loc.get(n,(0,0,0)));p.scale=(1,1,1)
        for k in('rotation_quaternion','location'):p.keyframe_insert(k,frame=fr)
def sc(n,fr,s):
    P[n].scale=s if hasattr(s,'__len__') else (max(s,.001),)*3;P[n].keyframe_insert('scale',frame=fr)
def mouth(fr,m):
    for n in MO:sc(n,fr,float(n==m))
def eyes(fr,s):
    for n in('oeilG','oeilD'):sc(n,fr,s)
def blink(fr):
    eyes(fr-2,1);eyes(fr,(1,.08,1));eyes(fr+2,1)
def root(fr,x,ang,z=0):
    R.location=(x,0,z);R.rotation_euler=(0,0,rad(ang));R.keyframe_insert('location',frame=fr);R.keyframe_insert('rotation_euler',frame=fr)
for n in('joieG','joieD'):sc(n,1,0)
def walk(k,h,h2=0):return dict(T=tg(-3+(2 if h>0 else -1)),rot=dict(jambeG=(-30*k,0,0),jambeD=(30*k,0,0),molletG=(8+14*max(0,-k)+(26 if k==0 and h2 else 0),0,0),molletD=(8+14*max(0,k)+(26 if k==0 and not h2 else 0),0,0),brasG=(32*k,8,0),brasD=(-32*k,-8,0),avantbrasG=(-26-12*k,0,0),avantbrasD=(-26+12*k,0,0),corps=(4,0,0),tete=(-2,3*k,0)),loc=dict(racine=(0,0,h)))
def push(k,h):return dict(T=tg(-1.5+(1.5 if h>0 else -1.5)),rot=dict(avantbrasG=(-18-10*k,0,0),avantbrasD=(-18+10*k,0,0),molletG=(10+14*max(0,-k),0,0),molletD=(10+14*max(0,k),0,0),corps=(13,0,0),tete=(-6,2*k,0),brasG=(-74-8*k,0,0),brasD=(-66+8*k,0,0),jambeG=(-32*k,0,0),jambeD=(32*k,0,0),sourcilG=(0,16,0),sourcilD=(0,-16,0)),loc=dict(racine=(0,0,h),sourcilG=(0,-.01,.01),sourcilD=(0,-.01,.01)))
XC=.01;A0=60;HIT=65
root(1,-2.95,A0);root(HIT,XC,A0)
for c in R.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
    if c.data_path=='location':
        for k in c.keyframe_points:k.interpolation='LINEAR'
for i in range(16):
    k=(1,0,-1,0)[i%4] if i%2==0 else 0
    body(1+i*4,**walk((1 if i%4==0 else -1) if i%2==0 else 0,-.03 if i%2==0 else .02,i%4==3)) if 1+i*4<HIT else None
mouth(1,'b_neutre');eyes(1,1);blink(30)
# choc
body(HIT,T=tg(5),rot=dict(corps=(10,0,0),tete=(4,0,0),jambeG=(-20,0,0),jambeD=(20,0,0)))
body(HIT+4,T=tg(-6),rot=dict(avantbrasG=(-30,-40,0),avantbrasD=(-30,40,0),corps=(-10,0,0),tete=(-9,0,0),brasG=(-40,-40,0),brasD=(-40,40,0)),loc=dict(racine=(0,.10,.05),sourcilG=(0,-.02,.045),sourcilD=(0,-.02,.045)))
body(HIT+16,T=tg(1),rot=dict(corps=(-3,0,0),tete=(-2,0,0),brasG=(-15,-15,0),brasD=(-15,15,0)),loc=dict(racine=(0,.05,0),sourcilG=(0,-.02,.045),sourcilD=(0,-.02,.045)))
mouth(HIT,'b_oh');eyes(HIT,1);eyes(HIT+3,1.22);eyes(HIT+18,1.22);eyes(HIT+21,1)
# il insiste
T0=HIT+22;mouth(T0-2,'b_onde')
for i in range(42):body(T0+i*4,**push((1 if i%4==0 else -1) if i%2==0 else 0,-.02 if i%2==0 else .02))
for b_ in(24,70,118,126):blink(T0+b_)
# se tourne vers nous
T1=T0+168
root(T1,XC,A0);root(T1+10,XC-.12,8)
lost=lambda k:dict(rot=dict(brasG=(0,-18-3*k,0),brasD=(0,18+3*k,0),avantbrasG=(-25,-60-4*k,0),avantbrasD=(-25,60+4*k,0),tete=(0,10+3*k,-4),sourcilG=(0,14,0),sourcilD=(0,-14,0)),loc=dict(sourcilG=(0,-.012,.03),sourcilD=(0,-.012,.03)))
body(T1+10,rot=dict(brasG=(0,5,0),brasD=(0,-5,0)));body(T1+18,**lost(1));body(T1+26,**lost(0));body(T1+42,**lost(.7))
sad=lambda k:dict(T=tg(0,[a*(1+.05*k) for a in TOMBE]),rot=dict(corps=(7+k,0,0),tete=(12+2*k,0,0),brasG=(-6,16,0),brasD=(-6,-16,0),avantbrasG=(-6,0,0),avantbrasD=(-6,0,0),sourcilG=(0,18,0),sourcilD=(0,-18,0)),loc=dict(sourcilG=(0,-.01,.012),sourcilD=(0,-.01,.012)))
body(T1+58,**sad(1));body(T1+66,**sad(0));body(341,**sad(.6));mouth(T1+48,'b_triste')
for f_,s_ in((1,1),(HIT,1),(HIT+4,1.25),(HIT+10,1),(T1+6,1),(T1+10,0),(T1+45,0),(T1+49,1.1),(T1+53,1)):sc('tige1',f_,s_)
for f_,s_ in((1,0),(T1+9,0),(T1+14,1.25),(T1+19,1),(T1+42,1),(T1+46,0)):sc('quest',f_,s_)
blink(T1+30);blink(T1+64)
for c in a.layers[0].strips[0].channelbags[0].fcurves:
    if any('"%s"'%m in c.data_path for m in MO):
        for k in c.keyframe_points:k.interpolation='CONSTANT'
# --- chemin calculé
cur=CH
for i in range(11):
    x=.62+i*.15
    o=ball('Point_%02d'%i,(x,-.0,.12),.045,'22E0FF',12,e=2.2);f=T0+102+i*3
    if x>WX+.17 or x<WX-.17: pass
    for fr,s in((1,0),(f,0),(f+3,.065),(f+6,.045)):o.scale=(s,)*3;o.keyframe_insert('scale',frame=fr)
# version visible devant le mur : le trait passe « à travers »
for i in range(3):
    o=ball('Point_mur_%d'%i,(WX-.12+i*.12,-.53,.12),.045,'FF4B4B',12,e=2);f=T0+108+i*3
    for fr,s in((1,0),(f,0),(f+3,.08),(f+6,.05)):o.scale=(s,)*3;o.keyframe_insert('scale',frame=fr)
v=[];N=40
for r,z in((.52,.02),(.60,.02),(.60,.05),(.52,.05)):v+=[(r*cos(2*pi*j/N),r*sin(2*pi*j/N),z) for j in range(N)]
o=put('Cible',v,[(q*N+j,q*N+(j+1)%N,((q+1)%4)*N+(j+1)%N,((q+1)%4)*N+j) for q in range(4) for j in range(N)],'22E0FF',e=2,loc=(2.55,.1,0));f=T0+136
for fr,s in((1,.001),(f,.001),(f+5,1.15),(f+9,1),(f+24,1.1),(f+40,1)):o.scale=(s,)*3;o.keyframe_insert('scale',frame=fr)
# --- caméra, lumière
cam=S.camera;cd=cam.data;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.lens=42
def ck(fr,x,y,z,tz):
    tz+=.16;z+=.1
    cam.location=(x,y,z);cam.rotation_euler=(Vector((x+.0,0,tz))-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr)
ck(1,-1.55,-9.2,2.3,1.65);ck(HIT,-.05,-9.2,2.3,1.65)
for i,(d,e) in enumerate(((.07,-.05),(-.05,.04),(.03,-.02),(0,0))):ck(HIT+2+i*2,-.05+d,-9.2,2.3+e,1.65+e)
ck(T0+96,-.05,-8.7,2.3,1.65);ck(T0+120,.95,-13.4,2.9,1.75);ck(T1,.95,-13.4,2.9,1.75);ck(T1+24,.05,-8.2,2.1,1.62);ck(341,.0,-7.4,2.0,1.60)
l=bpy.data.lights.new('Soleil','SUN');l.energy=3.0;l.angle=rad(4);l.color=(1,.93,.8);o=bpy.data.objects.new('Soleil',l);S.collection.objects.link(o);o.rotation_euler=Vector((.45,.75,-.8)).to_track_quat('-Z','Y').to_euler()
l2=bpy.data.lights.new('Visage','AREA');l2.energy=150;l2.size=3;l2.color=(1,.95,.88);o2=bpy.data.objects.new('Visage',l2);S.collection.objects.link(o2);o2.location=(.4,-5.5,2.2);o2.rotation_euler=(Vector((-.2,0,1.4))-o2.location).to_track_quat('-Z','Y').to_euler()
bg=next(x for x in S.world.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=lin('8FD0F5');bg.inputs[1].default_value=.85
t=S.world.node_tree;O=next(x for x in t.nodes if x.type=='OUTPUT_WORLD');b2=t.nodes.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,.93,.84,1);b2.inputs[1].default_value=.42
mx=t.nodes.new('ShaderNodeMixShader');lp=t.nodes.new('ShaderNodeLightPath');t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);t.links.new(b2.outputs[0],mx.inputs[1]);t.links.new(bg.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],O.inputs[0])
S.render.film_transparent=False;S.render.resolution_x,S.render.resolution_y=1080,1920
if MODE=='save':
    S.render.resolution_percentage=100;S.render.engine='BLENDER_EEVEE';S.frame_set(1)
    S.render.image_settings.media_type='VIDEO';S.render.image_settings.file_format='FFMPEG';S.render.ffmpeg.format='MPEG4';S.render.ffmpeg.codec='H264';S.render.ffmpeg.constant_rate_factor='HIGH';S.render.filepath='//histoire_du_mur_v3_image.mp4'
    bpy.ops.wm.save_as_mainfile(filepath='/home/claude/m/out/histoire_du_mur_v3.blend');print('SAVED',S.render.engine)
else:
    S.render.engine='CYCLES';S.cycles.samples=int(sys.argv[3]);S.cycles.max_bounces=3;S.cycles.use_denoising=True;S.render.use_persistent_data=True
    S.render.image_settings.color_mode='RGB';S.render.resolution_percentage=int(sys.argv[2])
    import os,time
    fr=[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else range(1,342,2)
    for n in fr:
        fp=f'{sys.argv[4]}/{n:04d}.png'
        if os.path.exists(fp) and len(sys.argv)<=5:continue
        t=time.time();S.frame_set(n);S.render.filepath=fp;bpy.ops.render.render(write_still=True);print('T',n,round(time.time()-t,1),flush=True)
