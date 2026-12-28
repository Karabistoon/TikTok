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
# A. fantôme témoin
begin();v=[];f=[];N=96;pr=[(.02,1.72),(.16,1.70),(.29,1.63),(.39,1.52),(.455,1.36),(.475,1.18),(.48,1.0),(.49,.8),(.51,.6),(.55,.42),(.60,.27),(.56,.26),(.40,.5)]
for r1,z in pr:
    w_=max(0,min(1,(.95-z)/.6))
    for j in range(N):t=2*pi*j/N;q=r1*(1+.075*w_*cos(7*t));v.append(V((q*cos(t)+.10*w_*w_,q*.86*sin(t),z+.05*w_*sin(7*t+1))))
v.append(V((0,0,1.725)))
for i in range(len(pr)-1):
    for j in range(N):l=(j+1)%N;f.append((i*N+j,i*N+l,(i+1)*N+l,(i+1)*N+j))
for j in range(N):f.append((len(v)-1,j,(j+1)%N))
mesh('F',v,f,'drap','x')
for s in(1,-1):
    eye(s*.17,-.385,1.24,(.085,.035,.13),rz=s*.4);ell('jo',(s*.30,-.315,1.06),(.06,.02,.035),'joue','x',(0,0,s*.7))
    lathe('b',[(.02,.0),(.09,.03),(.10,.12),(.085,.22),(.045,.29),(.01,.31)],'drap','x',Matrix.Translation((s*.42,-.1,.93))@Matrix.Rotation(s*rad(118 if s>0 else 125),4,'Y'),24)
ell('bo',(0,-.415,1.05),(.045,.025,.06),'noir','x');bicorne(0,-.02,1.56,1.0,rad(-6));end(0,'fantome')
# B. buste antique sur pattes
begin()
lathe('t',[(.10,1.86),(.24,1.82),(.34,1.70),(.385,1.52),(.375,1.34),(.33,1.18),(.25,1.05),(.17,.98),(.16,.88),(.19,.80)],'pierre','x',seg=48,sy=.95)
lathe('bu',[(.05,.86),(.20,.85),(.34,.80),(.45,.70),(.47,.58),(.40,.44),(.28,.36),(.10,.34)],'pierre','x',seg=48,sy=.62)
lathe('so',[(.20,.36),(.24,.35),(.24,.30),(.19,.28),(.19,.24),(.28,.22),(.28,.16),(.1,.16)],'pierre2','x',seg=40)
for i in range(120):
    a=random.uniform(0,2*pi);b=random.uniform(.0,1.25);d=V((sin(b)*cos(a),sin(b)*sin(a),cos(b)))
    if d.y<-.35 and d.z<.62:continue
    r_=random.uniform(.065,.095);ell('bc',(d.x*.38,d.y*.37,1.50+d.z*.36),(r_,)*3,'pierre','x',seg=10)
for s in(1,-1):
    eye(s*.145,-.335,1.42,(.062,.03,.075),rz=s*.4);
    ell('pau',(s*.147,-.332,1.475),(.092,.055,.05),'pierre','x',(0,s*.12,s*.4));tube('sr',[V((s*(.145+q),-.362+abs(q)*.35,1.555+.02*(1-(q/.09)**2)-s*0)) for q in[-.09,-.045,0,.045,.09]],.022,'pierre2','x')
    ell('or',(s*.385,.02,1.40),(.05,.06,.09),'pierre','x')
    tube('j',[V((s*.12,0,.18)),V((s*.12,0,.08))],.05,'pierre2','x');ell('p',(s*.13,-.06,.07),(.115,.175,.08),'rouge','x');ell('p2',(s*.13,-.06,.025),(.12,.18,.03),'blanc','x')
ell('nez',(0,-.37,1.33),(.045,.03,.045),'pierre2','x');tube('bou',[V((x,-.352+x*x*1.2,1.185+.05*x)) for x in[-.09,-.045,0,.045,.09]],.016,'fissure','x')
tube('fi',[V((.20,-.325,1.66)),V((.17,-.345,1.60)),V((.215,-.335,1.55)),V((.235,-.325,1.51))],.007,'fissure','x');tube('fi',[V((-.28,-.215,.70)),V((-.21,-.255,.64)),V((-.24,-.255,.57)),V((-.17,-.275,.50))],.007,'fissure','x')
for i in range(15):
    a=rad(-200+220*i/14)
    for u in(0,1):ell('l',(.415*cos(a),.40*sin(a),1.66+.05*u+.03*sin(a)*-1),(.075,.025,.035),'laurier','x',(0,(-.5 if u else .5),a+pi/2),10)
end(1,'buste')
# C. parchemin
begin();v=[];f=[];G=24
for j in range(G+1):
    for i in range(G+1):
        x=-.40+.8*i/G;z=.52+1.02*j/G;v.append(V((x+.012*sin(z*14),-.12-.07*cos(x*3.2)+.02*sin(z*5),z)))
n0=len(v);v+=[q+V((0,.05,0)) for q in v]
for j in range(G):
    for i in range(G):a=j*(G+1)+i;f.append((a,a+1,a+G+2,a+G+1));f.append((n0+a,n0+a+G+1,n0+a+G+2,n0+a+1))
for i in range(G):
    for a,b_ in((i,i+1),(G*(G+1)+i+1,G*(G+1)+i)):f.append((a,n0+a,n0+b_,b_))
    a,b_=i*(G+1),(i+1)*(G+1);f.append((b_,n0+b_,n0+a,a));f.append((a+G,n0+a+G,n0+b_+G,b_+G))
mesh('pa',v,f,'papier','x')
for z in(1.60,.48):
    lathe('ro',[(.02,-.47),(.115,-.47),(.125,-.45),(.125,.45),(.115,.47),(.02,.47)],'papier2','x',Matrix.Translation((0,-.10,z))@Matrix.Rotation(pi/2,4,'Y'),32)
    for s in(1,-1):lathe('bt',[(.05,0),(.055,.06),(.075,.09),(.06,.14),(.01,.15)],'cuir','x',Matrix.Translation((s*.47,-.10,z))@Matrix.Rotation(s*pi/2,4,'Y'),20)
for s in(1,-1):eye(s*.15,-.20,1.20,(.07,.03,.105));tube('sr',[V((s*(.15+q),-.205,1.385+.025*(1-(q/.08)**2))) for q in[-.08,-.04,0,.04,.08]],.018,'encre','x')
tube('bo',[V((x,-.215,1.03+3*x*x)) for x in[-.1+.02*i for i in range(11)]],.016,'encre','x')
for z,w_ in((.86,.26),(.79,.29),(.72,.20)):tube('li',[V((-.29+w_*2*q/12*.9,-.185-.02*cos(q),z+.006*sin(q*2))) for q in range(13)],.008,'papier2','x')
for r_,y,c in((.115,-.215,'rouge'),(.075,-.245,'rouge')):lathe('sc',[(.01,0),(r_,0),(r_*1.03,.02),(r_*.9,.04),(.01,.04)],c,'x',Matrix.Translation((.23,y+.03,.70))@Matrix.Rotation(pi/2,4,'X'),24)
for dx in(-.035,.045):mesh('ru',[V((.23+dx-.035,-.19,.64)),V((.23+dx+.035,-.19,.64)),V((.23+dx*2+.035,-.23,.40)),V((.23+dx*2,-.23,.44)),V((.23+dx*2-.035,-.23,.40))],[(0,1,2,3,4)],'rouge','x')
tube('br',[V((.42,-.12,1.02)),V((.60,-.14,1.08)),V((.66,-.16,1.28))],.03,'encre','x');ell('m',(.67,-.16,1.34),(.07,.055,.07),'blanc','x');tube('br',[V((-.42,-.12,1.02)),V((-.58,-.14,.90)),V((-.50,-.20,.76))],.03,'encre','x');ell('m',(-.47,-.21,.74),(.07,.055,.07),'blanc','x')
legs(.42,'encre','encre');end(2,'parchemin')
# D. pigeon
begin()
ell('co',(0,.06,.66),(.44,.52,.44),'gris','x',(rad(-12),0,0),48);ell('ve',(0,-.13,.66),(.35,.36,.36),'grisc','x',seg=40)
lathe('cou',[(.36,.86),(.335,.95),(.30,1.04),(.275,1.14),(.26,1.24)],'vertp','x',Matrix.Translation((0,-.10,0)),40);lathe('cou2',[(.385,.80),(.40,.84),(.385,.90),(.35,.93)],'violetp','x',Matrix.Translation((0,-.10,0)),40)
ell('te',(0,-.12,1.36),(.31,.30,.29),'gris','x',seg=40)
for s in(1,-1):
    ell('oe',(s*.17,-.345,1.42),(.115,.06,.115),'orange','x',(0,0,s*.45));ell('pu',(s*.172,-.397,1.415),(.052,.022,.058),'noir','x',(0,0,s*.45));ell('re',(s*.172+.018,-.418,1.44),(.016,.01,.018),'blanc','x',seg=12)
    ell('pa',(s*.172,-.342,1.485),(.128,.078,.07),'gris2','x',(0,s*.18,s*.45))
    ell('ai',(s*.40,.10,.68),(.10,.40,.28),'gris2','x',(rad(-16),0,s*.10));ell('ba',(s*.475,.10,.66),(.035,.07,.21),'encre','x',(rad(-16),0,0));ell('ba',(s*.465,.27,.62),(.035,.06,.18),'encre','x',(rad(-16),0,0))
    tube('pt',[V((s*.15,0,.30)),V((s*.15,0,.06))],.035,'rose','x')
    for q in(-.09,0,.09):tube('do',[V((s*.15,0,.05)),V((s*.15+q,-.17+abs(q)*.4,.03))],.027,'rose','x')
ell('ci',(0,-.425,1.325),(.07,.055,.045),'blanc','x');lathe('be',[(.055,0),(.05,.05),(.03,.13),(.005,.17)],'bec','x',Matrix.Translation((0,-.43,1.29))@Matrix.Rotation(rad(105),4,'X'),20)
ell('qu',(0,.56,.52),(.17,.30,.05),'gris2','x',(rad(-22),0,0))
T=Matrix.Translation((.07,-.10,1.60))@Matrix.Rotation(rad(12),4,'Y');v=[];f=[];N=60
for r_,zf in((.19,0),(.215,1),(.185,1),(.165,0)):
    for j in range(N):t=2*pi*j/N;v.append(T@V((r_*cos(t),r_*sin(t),(.10+.13*abs(((j/N*5)%1)*2-1))*zf)))
for a,b_ in((0,1),(1,2),(2,3),(3,0)):
    for j in range(N):l=(j+1)%N;f.append((a*N+j,a*N+l,b_*N+l,b_*N+j))
o=mesh('cr',v,f,'orf','x')
for p in o.data.polygons:p.use_smooth=False
for q in range(5):
    t=2*pi*q/5;ell('jw',T@V((.215*cos(t),.215*sin(t),.25)),(.035,)*3,'rouge','x',seg=12)
end(3,'pigeon')
S.render.engine='CYCLES';S.cycles.samples=40;S.cycles.use_denoising=True;S.view_settings.view_transform='Standard';S.render.image_settings.file_format='PNG'
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;bg=next(x for x in W.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(1,.97,.93,1);bg.inputs[1].default_value=.5
def area(p,e,sz,c):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;l.color=c;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p;o.rotation_euler=(V((0,0,1))-V(p)).to_track_quat('-Z','Y').to_euler()
area((-3,-4,4.5),240,2.5,(1,.95,.88));area((4,-3,2),70,3,(.8,.9,1));area((2,4,4),240,2,(1,.93,.8))
bpy.ops.mesh.primitive_plane_add(size=60);fl=bpy.context.object
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);C.objects.link(cam);S.camera=cam;cd.lens=70;cam.location=(0,-7.6,1.7);cam.rotation_euler=(V((0,0,1.02))-cam.location).to_track_quat('-Z','Y').to_euler()
S.render.resolution_x,S.render.resolution_y=640,800;cd.lens=88
for g,a,col in zip(groups,(16,18,14,24),('7C6BE0','F2A03D','3FA7B5','F2C84B')):
    for o in groups:o.hide_render=o is not g
    g.rotation_euler=(0,0,rad(a));fl.data.materials.clear();fl.data.materials.append(mat('fond'+g.name,col,.9))
    fl.hide_render=True;S.render.film_transparent=True;bg.inputs[0].default_value=(1,.98,.96,1);bg.inputs[1].default_value=.55
    S.render.filepath=f'/home/claude/m/t/c_{g.name}.png';bpy.ops.render.render(write_still=True)
fl.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/m/out/concepts_mascotte.blend')
