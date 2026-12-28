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
def box(c,sz,m,bev=.02,rot=(0,0,0)):
    T=Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4();x,y,z=(a/2 for a in sz);v=[T@V((i*x,j*y,l*z)) for i in(-1,1) for j in(-1,1) for l in(-1,1)]
    o=mesh('bx',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,'x')
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,affect='EDGES',profile=.5);bm.to_mesh(o.data);bm.free();o.vertex_groups.clear();o.vertex_groups.new(name='x').add(range(len(o.data.vertices)),1,'REPLACE')
    for p in o.data.polygons:p.use_smooth=False
    return o
def disc(c,r_,th,m,rot=pi/2,seg=48):return lathe('d',[(.005,0),(r_*.96,0),(r_,th*.3),(r_,th*.7),(r_*.96,th),(.005,th)],m,'x',Matrix.Translation(c)@Matrix.Rotation(rot,4,'X'),seg)
def bird_eyes(cx,cy,cz,wide=False,k=1):
    for s in(1,-1):
        ell('oe',(cx+s*.135*k,cy-.235*k,cz+.05*k),(.125*k,.07*k,.13*k),'blanc','x',(0,0,s*.38),40);ell('pu',(cx+s*.118*k,cy-.300*k,cz+.045*k),((.05 if wide else .062)*k,.022*k,(.055 if wide else .072)*k),'noir','x',(0,0,s*.3));ell('re',(cx+s*.118*k+.02*k,cy-.323*k,cz+.075*k),(.018*k,.01,.02*k),'blanc','x',seg=12)
        if not wide:ell('pa',(cx+s*.137*k,cy-.232*k,cz+.125*k),(.138*k,.086*k,.075*k),'plume2','x',(0,s*.16,s*.38),32)
# --- 1. COUCOU : l'oiseau dont la maison-horloge est la machine
def coucou(x,voyage=False):
    begin();z0=.42;W_,D_,H_=.86,.56,.74
    box((0,0,z0+H_/2),(W_,D_,H_),'bois',.03)
    v=[(-W_/2,-D_/2,z0+H_-.02),(W_/2,-D_/2,z0+H_-.02),(0,-D_/2,z0+H_+.50),(-W_/2,D_/2,z0+H_-.02),(W_/2,D_/2,z0+H_-.02),(0,D_/2,z0+H_+.50)]
    o=mesh('pg',[V(q) for q in v],[(0,1,2),(3,5,4),(0,3,4,1),(0,2,5,3),(1,4,5,2)],'bois','x')
    for p in o.data.polygons:p.use_smooth=False
    an=math.atan2(.52,W_/2);L_=math.hypot(.52,W_/2)+.20
    for s in(1,-1):
        for i in range(5):
            tt=(i+.5)/5-.5;c=V((s*(W_/4+.055),0,z0+H_+.235))+V((s*cos(an),0,-sin(an)))*tt*L_+V((s*sin(an),0,cos(an)))*(.045+.006*i*0)
            box(c,(L_/5+.05,D_+.20,.085),'toit',.022,(0,s*(an+.07),0))
    box((0,0,z0+H_+.60),(.13,D_+.24,.13),'toit',.035)
    box((0,0,z0-.01),(W_+.10,D_+.10,.09),'bois2',.025)
    for s in(1,-1):box((s*(W_/2-.03),-D_/2-.015,z0+H_/2),(.09,.07,H_),'bois2',.02)
    # cadran
    cz=z0+.34;disc((0,-D_/2+.005,cz),.285,.06,'laiton');disc((0,-D_/2-.045,cz),.245,.02,'cadran')
    for i in range(12):
        a=2*pi*i/12;R0=.205;tube('h',[V((R0*sin(a),-D_/2-.072,cz+R0*cos(a))),V(((R0-(.05 if i%3==0 else .025))*sin(a),-D_/2-.072,cz+(R0-(.05 if i%3==0 else .025))*cos(a)))],.011 if i%3==0 else .007,'encre','x')
    A=[(rad(-52),.12,.016),(rad(60),.17,.012)] if not voyage else [(rad(200),.12,.016),(rad(-100),.17,.012)]
    for a,l_,r_ in A:tube('ai',[V((0,-D_/2-.09,cz)),V((l_*sin(a),-D_/2-.09,cz+l_*cos(a)))],r_,'plume','x')
    ell('ax',(0,-D_/2-.095,cz),(.028,.018,.028),'laiton','x',seg=16)
    # porte ouverte + tête qui sort
    hz=z0+H_+.10;disc((0,-D_/2+.02,hz),.262,.05,'bois2');disc((0,-D_/2-.025,hz),.225,.012,'encre')
    hy=-D_/2-(.24 if voyage else .10);ell('co',(0,(hy-D_/2)/2+.02,hz-.02),(.175,.22,.175),'plume','x',seg=36)
    ell('te',(0,hy,hz+.05),(.255,.245,.245),'plume','x',seg=48)
    bird_eyes(0,hy,hz+.05,voyage)
    lathe('be',[(.075,0),(.066,.05),(.040,.13),(.006,.19)],'becj','x',Matrix.Translation((0,hy-.215,hz-.005))@Matrix.Rotation(rad(88),4,'X'),24)
    if voyage:lathe('be2',[(.05,0),(.045,.05),(.025,.10),(.004,.14)],'becj','x',Matrix.Translation((0,hy-.19,hz-.075))@Matrix.Rotation(rad(48),4,'X'),20)
    for dx,l_,hh in((0,0,.16),(.05,.09,.11),(-.05,-.08,.11)):tube('hu',[V((dx+l_*(q/8)**1.3,hy+.03+.05*(q/8)**2,hz+.27+hh*q/8)) for q in range(9)],.026,'plume2','x')
    # ailes
    for s in(1,-1):
        up=rad(62) if voyage else rad(-20)
        for i,(l_,a) in enumerate(((.30,0),(.27,.34),(.22,.68))):
            aa=up-a*(1 if voyage else .55);c=V((s*(W_/2+.04+cos(aa)*l_*.75),.02,z0+.42+sin(aa)*l_*.75));ell('w',c,(l_*.62,.05,.085),'plume' if i%2==0 else 'plume2','x',(0,-s*aa,0),24)
    # pattes, balancier, poids
    for s in(1,-1):
        tube('pt',[V((s*.20,0,z0)),V((s*.20,0,.07))],.036,'becj','x')
        for q in(-.10,0,.10):tube('do',[V((s*.20,0,.055)),V((s*.20+q,-.19+abs(q)*.45,.035))],.032,'becj','x')
    sw=rad(26) if voyage else rad(-10);tube('ba',[V((0,-.12,z0)),V((.24*sin(sw),-.12,z0-.24*cos(sw)))],.012,'laiton','x');disc((.27*sin(sw),-.10,z0-.27*cos(sw)),.07,.03,'laiton',seg=32)
    return end(x,'coucou'+('_v' if voyage else ''))
# --- 2. SABLIER : il se retourne pour changer d'époque
def sablier(x,voyage=False):
    begin();zb,zt=.46,1.72;zm=(zb+zt)/2
    prof=[(.10,zb+.02),(.33,zb+.05),(.385,zb+.17),(.37,zb+.32),(.24,zb+.49),(.095,zm-.05),(.07,zm),(.095,zm+.05),(.24,zt-.49),(.37,zt-.32),(.385,zt-.17),(.33,zt-.05),(.10,zt-.02)]
    def cr(P_,n=8):
        o=[]
        for i in range(len(P_)-1):
            p0,p1,p2,p3=P_[max(0,i-1)],P_[i],P_[i+1],P_[min(len(P_)-1,i+2)]
            for q in range(n):
                u=q/n;o.append(tuple(.5*(2*p1[k]+(p2[k]-p0[k])*u+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*u*u+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*u**3) for k in(0,1)))
        return o+[P_[-1]]
    lathe('v',cr(prof),'verre','x',seg=64)
    sab=lambda lo,hi:[(max(.004,r_-.028),z) for r_,z in cr(prof) if lo<=z<=hi]
    b=sab(zb+.05,zb+.30);lathe('sb',[(.01,zb+.04)]+b+[(.22,zb+.40),(.08,zb+.48),(.01,zb+.50)],'sable','x',seg=48)
    u=sab(zm+.02,zt-.44);lathe('sh',u+[(u[-1][0]*.55,zt-.455),(.02,zt-.48)],'sable','x',seg=48);tube('fil',[V((0,0,zm+.03)),V((0,0,zb+.48))],.013,'sable','x')
    for z in(zb-.06,zt-.02):lathe('ca',[(.02,z),(.42,z),(.455,z+.02),(.455,z+.07),(.42,z+.09),(.02,z+.09)],'laiton','x',seg=56)
    for a in(rad(35),rad(145)):lathe('mt',[(.028,zb+.02),(.045,zb+.12),(.026,zb+.3),(.040,zm),(.026,zt-.3),(.045,zt-.12),(.028,zt-.02)],'bois','x',Matrix.Translation((.415*cos(a),.415*sin(a),0)),20)
    for s in(1,-1):
        eye(s*.15,-.365,zt-.24,(.078,.035,.115 if not voyage else .13),rz=s*.4);tube('sr',[V((s*(.155+q),-.385+abs(q)*.4,zt-.055+.02*(1-(q/.07)**2)+(.0 if not voyage else .0))) for q in[-.07,-.035,0,.035,.07]],.017,'encre','x')
    if voyage:ell('bo',(0,-.37,zt-.40),(.045,.025,.055),'encre','x')
    else:tube('bo',[V((q,-.375+q*q*1.4,zt-.40+3*q*q)) for q in[-.08+.02*i for i in range(9)]],.015,'encre','x')
    for s in(1,-1):
        P_=[V((s*.44,-.05,zm+.02)),V((s*.62,-.08,zm-.10 if not voyage else zm+.12)),V((s*(.60 if not voyage else .78),-.16,zm-.27 if not voyage else zm+.32))];tube('br',P_,.034,'encre','x');ell('m',P_[-1]+V((0,0,-.03 if not voyage else .04)),(.075,.06,.075),'blanc','x')
        tube('j',[V((s*.17,0,zb-.05)),V((s*(.17 if not voyage else .22),0,.10))],.040,'encre','x');ell('p',(s*(.17 if not voyage else .23),-.06,.07),(.11,.17,.08),'marine','x');ell('p2',(s*(.17 if not voyage else .23),-.06,.02),(.115,.175,.025),'blanc','x')
    return end(x,'sablier'+('_v' if voyage else ''))
coucou(0);coucou(0,True);sablier(0);sablier(0,True)
# spirale temporelle pour les vues « voyage »
begin()
for q in range(3):
    P_=[]
    for i in range(70):
        a=2*pi*(q/3)+i*.105;r_=.35+i*.0165;P_.append(V((r_*cos(a),1.0,1.0+r_*sin(a))))
    lock_=tube('sp',P_,.028,('sable','orf','toit')[q],'x')
sp=end(0,'spirale');groups.pop()
S.render.engine='CYCLES';S.cycles.samples=40;S.cycles.use_denoising=True;S.view_settings.view_transform='Standard';S.render.image_settings.file_format='PNG'
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;bg=next(x for x in W.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(1,.97,.93,1);bg.inputs[1].default_value=.5
def area(p,e,sz,c):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;l.color=c;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p;o.rotation_euler=(V((0,0,1))-V(p)).to_track_quat('-Z','Y').to_euler()
area((-3,-4,4.5),240,2.5,(1,.95,.88));area((4,-3,2),70,3,(.8,.9,1));area((2,4,4),240,2,(1,.93,.8))
bpy.ops.mesh.primitive_plane_add(size=60);fl=bpy.context.object
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);C.objects.link(cam);S.camera=cam;cd.lens=70;cam.location=(0,-7.6,1.7);cam.rotation_euler=(V((0,0,1.02))-cam.location).to_track_quat('-Z','Y').to_euler()
S.render.resolution_x,S.render.resolution_y=640,800;cd.lens=88
S.render.resolution_x,S.render.resolution_y=760,950;cd.lens=74
for g,a,col in zip(groups,(20,-8,18,-10),('35327A','35327A','1F8A8C','1F8A8C')):
    for o in groups:o.hide_render=o is not g
    v_=g.name.endswith('_v');sp.hide_render=not v_
    g.rotation_mode='XYZ';g.rotation_euler=(0,rad(-14 if g.name=='coucou_v' else 0),rad(a));g.location=(0,0,.12 if v_ else 0)
    if g.name=='sablier_v':T_=Matrix.Translation((0,0,1.05))@Matrix.Rotation(rad(128),4,'Y')@Matrix.Rotation(rad(a),4,'Z')@Matrix.Translation((0,0,-1.05));g.matrix_world=T_
    fl.hide_render=True;S.render.film_transparent=True;bg.inputs[0].default_value=(1,.98,.96,1);bg.inputs[1].default_value=.55
    S.render.filepath=f'/home/claude/m/t/t_{g.name}.png';bpy.ops.render.render(write_still=True)
fl.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/m/out/voyageurs_du_temps.blend')
