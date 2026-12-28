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
def box(c,sz,m,b,bev=.02,rot=(0,0,0)):
    T=Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4();x,y,z=(a/2 for a in sz);v=[T@V((i*x,j*y,l*z)) for i in(-1,1) for j in(-1,1) for l in(-1,1)]
    o=mesh('bx',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,b)
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,affect='EDGES',profile=.5);bm.to_mesh(o.data);bm.free();o.vertex_groups.clear();o.vertex_groups.new(name=b).add(range(len(o.data.vertices)),1,'REPLACE')
    for p in o.data.polygons:p.use_smooth=False
    return o

import sys
for k,c,r in(('coque','A9683A',.7),('coque2','985A31',.7),('sombre','4A2C1C',.7),('peint','B5372F',.6),('dore','F0B53A',.35),('voile','FBF1DA',.85),('voile2','EADBBB',.85),('suede','1F62A8',.6),('sjaune','FFCB3D',.6),('bronze','9C7A3C',.35),('eau','2C8FB0',.12),('ecume','D9F2F5',.6),('quai','B7AFA2',.9),('quai2','A0988C',.9),('pont','C99A66',.75),('pont2','BC8C59',.75),('trou','1C1418',.8),('peau_','EFB58C',.7),('mur1','E8B45A',.8),('mur2','D98C5F',.8),('mur3','EAD9B5',.8),('mur4','B9CBB5',.8),('ardoise','5B6478',.8),('vfen','4C5A73',.4),('corde','6B5238',.9),('foret','6B9C6E',.9),('noirc','2B2A33',.7)):mm(k,c,r)
def multi(n,v,f,mi,ms,smooth=True):
    d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);C.objects.link(o)
    for m in ms:d.materials.append(M[m])
    import bmesh
    for p,i in zip(d.polygons,mi):p.material_index=i;p.use_smooth=smooth
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(d);bm.free();return o
def hb(u):
    a=.70+.30*sin(min(u/.4,1)*pi/2);return 2.7*(a if u<.6 else max(0,cos((u-.6)/.4*pi/2))**.62)
def zr(u):return 3.6+3.1*max(0,(.36-u)/.36)**1.15+1.3*max(0,(u-.72)/.28)**1.5
def zk(u):return -1.3+3.4*max(0,(u-.80)/.20)**2
def ss(v):return (v/.45)**.5 if v<.45 else 1-.26*((v-.45)/.55)**1.3
def hull(u,v):return V((-11+22*u,hb(u)*ss(v),zk(u)+(zr(u)-zk(u))*v))
def hy_(x,z):u=(x+11)/22;v=(z-zk(u))/(zr(u)-zk(u));return hb(u)*ss(max(0,min(1,v)))
def navire(voiles=True):
    objs=[];NU,NV=64,30;v=[];f=[];mi=[]
    for sd in(1,-1):
        b=len(v)
        for i in range(NU+1):
            for j in range(NV+1):p=hull(i/NU,j/NV);v.append(V((p.x,sd*p.y,p.z)))
        for i in range(NU):
            for j in range(NV):
                a=b+i*(NV+1)+j;f.append((a,a+1,a+NV+2,a+NV+1));vv=(j+.5)/NV
                mi.append(3 if vv>.80 and i/NU<.36 else 2 if j in(12,17,22) else 4 if j==25 and i/NU<.36 else j%2)
    objs.append(multi('Coque',v,f,mi,('coque','coque2','sombre','peint','dore')))
    v=[];f=[];mi=[]   # pont
    for i in range(NU+1):
        u=i/NU;p=hull(u,1);z=zr(u)-.55
        for q in range(9):v.append(V((p.x,(-1+2*q/8)*p.y*.985,z)))
    for i in range(NU):
        for q in range(8):a=i*9+q;f.append((a,a+1,a+10,a+9));mi.append(q%2)
    objs.append(multi('Pont',v,f,mi,('pont','pont2'),False))
    begin()
    # tableau arrière
    pr=[hull(0,j/NV) for j in range(NV+1)];pts=[V((-11.02,p.y,p.z)) for p in pr]+[V((-11.02,-p.y,p.z)) for p in reversed(pr)];mesh('tab',pts,[tuple(range(len(pts)))],'peint','x')
    for z in(4.6,5.6):
        for y in(-1.1,-.37,.37,1.1):box((-11.06,y,z),(.10,.42,.55),'dore','x',.02);box((-11.12,y,z),(.06,.30,.42),'vfen','x',.01)
    for z in(3.95,5.1,6.15):box((-11.08,0,z),(.16,3.1,.12),'dore','x',.03)
    for y in(-1.5,1.5):ell('lan',(-11.15,y,7.0),(.20,.20,.30),'dore','x',seg=16)
    ell('blason',(-11.16,0,6.65),(.10,.5,.45),'suede','x',seg=24);box((-11.25,0,6.65),(.05,.12,.8),'sjaune','x',.01);box((-11.25,0,6.65),(.05,.8,.12),'sjaune','x',.01)
    for sd in(1,-1):   # lisses, sabords, canons
        for vv,r_,m in((1.0,.09,'dore'),(.80,.055,'dore')):tube('li',[V((p.x,sd*p.y*1.01,p.z)) for p in[hull(.0+.985*i/50,vv) for i in range(51)]],r_,m,'x')
        for row,z0_ in((0,.95),(1,2.15)):
            for k in range(11-row):
                x=-7.6+1.42*k+row*.7;y=hy_(x,z0_);z=z0_+.10*abs(x)/8
                box((x,sd*(y+.0),z),(.56,.14,.52),'sombre','x',.02);box((x,sd*(y+.045),z),(.42,.10,.38),'trou','x',.01)
                box((x,sd*(y+.24),z+.36),(.52,.42,.06),'peint','x',.015,(sd*rad(24),0,0))
                lathe('ca',[(.02,0),(.085,0),(.08,.5),(.10,.52),(.10,.60),(.05,.60),(.05,.52)],'bronze','x',Matrix.Translation((x,sd*(y-.02),z-.03))@Matrix.Rotation(-sd*pi/2,4,'X'),16)
        for k in range(9):  # sculptures dorées
            x=-10.5+.62*k;u=(x+11)/22;p=hull(u,.90);ell('sc',(x,sd*(p.y+.05),p.z),(.10,.09,.26),'dore','x',seg=14);ell('sc',(x,sd*(p.y+.07),p.z+.32),(.10,.09,.11),'dore','x',seg=14)
    # poulaine et lion
    tube('bs',[V((9.8,0,4.2)),V((15.6,0,7.4))],.17,'sombre','x');tube('po',[V((10.2,0,3.0)),V((12.6,0,3.7)),V((13.2,0,4.3))],.22,'peint','x')
    ell('li',(13.0,0,4.35),(.55,.30,.36),'dore','x',(0,rad(-25),0),24);ell('li',(13.5,0,4.85),(.36,.36,.36),'dore','x',seg=20);ell('li',(13.8,0,4.8),(.20,.17,.15),'dore','x',seg=16)
    # mâts, vergues, haubans
    for x,H_,w_ in((-6.2,13.5,3.2),(-.4,18.0,4.6),(5.6,15.5,4.0)):
        zb=zr((x+11)/22)-.6;lathe('ma',[(.27,zb),(.20,zb+(H_-zb)*.6),(.09,H_),(.01,H_+.05)],'sombre','x',Matrix.Translation((x,0,0)),16)
        lathe('hu',[(.2,0),(.55,.25),(.6,.55),(.5,.55),(.2,.3)],'coque','x',Matrix.Translation((x,0,zb+(H_-zb)*.56)),20)
        for zz,k in((zb+(H_-zb)*.50,1),(zb+(H_-zb)*.86,.62)):tube('ve',[V((x+.3,-w_*k,zz)),V((x+.3,w_*k,zz))],.10,'sombre','x')
        for sd in(1,-1):
            for q in range(4):p=hull(max(0,min(1,(x-.9+.55*q+11)/22)),1);tube('ha',[V((p.x,sd*p.y,p.z)),V((x,sd*.1,zb+(H_-zb)*.55))],.022,'corde','x')
        N_=14;P_=[V((x-.0-.1*0,0,H_))]
        gv=[V((x-1.5*i/N_,.14*sin(i*.8),H_+.05-.80*j/5-.10*sin(i*.6)*i/N_)) for j in range(6) for i in range(N_+1)]
        fl_=multi('Pavillon',gv,[(j*(N_+1)+i,j*(N_+1)+i+1,(j+1)*(N_+1)+i+1,(j+1)*(N_+1)+i) for j in range(5) for i in range(N_)],[1 if j==2 or i in(4,5) else 0 for j in range(5) for i in range(N_)],('suede','sjaune'));objs.append(fl_)
        if voiles:
            for zt_,zb_,wt,wb in((zb+(H_-zb)*.49,zb+1.5,w_*.94,w_*.98),(zb+(H_-zb)*.85,zb+(H_-zb)*.53,w_*.58,w_*.90)):
                A_=16;B2=12;sv=[]
                for j in range(B2+1):
                    for i in range(A_+1):t_=j/B2;s_=-1+2*i/A_;w2=wt+(wb-wt)*t_;sv.append(V((x+.42+1.25*sin(pi*(.12+.80*t_))*(1-.55*s_*s_),s_*w2,zt_+(zb_-zt_)*t_+.25*s_*s_*t_)))
                objs.append(multi('Voile',sv,[(j*(A_+1)+i,j*(A_+1)+i+1,(j+1)*(A_+1)+i+1,(j+1)*(A_+1)+i) for j in range(B2) for i in range(A_)],[(i//2)%2 for j in range(B2) for i in range(A_)],('voile','voile2')))
    objs.append(end(0,'Greement'))
    e=bpy.data.objects.new('Vasa',None);C.objects.link(e)
    for o in objs:o.parent=e
    return e
def bonhomme(c,hat,rx=0,run=0):
    begin();lathe('b',[(.05,.42),(.21,.44),(.23,.62),(.20,.86),(.13,1.02),(.05,1.05)],c,'x',seg=20);ell('t',(0,0,1.23),(.20,.19,.21),'peau_','x',seg=22)
    for s in(1,-1):
        ell('o',(s*.075,-.178,1.25),(.026,.014,.036),'noir','x',seg=12);tube('j',[V((s*.10,0,.46)),V((s*.10,-s*run*.22,.22)),V((s*.10,-s*run*.16+(.10 if s*run<0 else 0),.06))],.062,'noirc','x')
        tube('br',[V((s*.20,0,.92)),V((s*.30,s*run*.16,.72)),V((s*.27,s*run*.26-.04,.60 if not run else .76))],.052,c,'x');ell('m',(s*.27,s*run*.26-.05,.57 if not run else .78),(.06,)*3,'peau_','x',seg=12)
    ell('n',(0,-.20,1.20),(.035,.03,.03),'nez','x',seg=12)
    if hat=='bonnet':lathe('h',[(.205,1.29),(.215,1.34),(.17,1.45),(.06,1.52),(.01,1.53)],'peint','x',seg=20)
    elif hat=='chapeau':lathe('h',[(.02,1.34),(.36,1.34),(.36,1.37),(.17,1.38),(.15,1.56),(.02,1.57)],'noirc','x',seg=24)
    elif hat=='amiral':
        lathe('h',[(.02,1.34),(.42,1.35),(.42,1.38),(.19,1.39),(.17,1.58),(.02,1.59)],'suede','x',seg=24);tube('pl',[V((.12,.05,1.42)),V((.26,.12,1.70)),V((.42,.16,1.66))],.05,'voile','x');lathe('fr',[(.14,1.00),(.27,.97),(.28,1.01),(.14,1.06)],'voile','x',seg=24);tube('mo',[V((-.10,-.20,1.155)),V((0,-.215,1.17)),V((.10,-.20,1.155))],.022,'cheveux','x')
    else:lathe('h',[(.21,1.27),(.215,1.36),(.15,1.44),(.02,1.46)],'cheveux','x',Matrix.Translation((0,.02,0)),20)
    o=end(rx,'Bonhomme');o.location=(rx,0,0);return o
def inst(o,loc,rz=0,s=1):
    n=bpy.data.objects.new(o.name,o.data);C.objects.link(n);n.location=loc;n.rotation_euler=(0,0,rad(rz));n.scale=(s,)*3;return n
def coucou(loc,rz,pose,s=1):
    with bpy.data.libraries.load('/home/claude/m/out/coucou.blend') as (a,b):b.objects=['Squelette','Coucou'];b.actions=[n for n in a.actions]
    for o in b.objects:C.objects.link(o)
    r=b.objects[0];r.animation_data.action=next(a for a in b.actions if a.name.startswith(pose));r.location=loc;r.rotation_euler=(0,0,rad(rz));r.scale=(s,)*3;return r
def mer(z=0,amp=.10,n=90,sz=90):
    v=[];f=[]
    for j in range(n+1):
        for i in range(n+1):x=-sz+2*sz*i/n;y=-50+(sz+50)*j/n;v.append(V((x,y,z+amp*(sin(x*.55+y*.3)+.6*sin(x*.9-y*1.1+1)+.4*sin(y*1.7)))))
    for j in range(n):
        for i in range(n):a=j*(n+1)+i;f.append((a,a+1,a+n+2,a+n+1))
    return multi('Mer',v,f,[0]*len(f),('eau',))
def ville(y=34):
    begin()
    for i in range(26):
        x=-44+i*3.5+random.uniform(-.3,.3);w=3.4;H_=random.uniform(3.6,6.4);c=random.choice(['mur1','mur2','mur3','mur4']);box((x,y,H_/2+.4),(w,3,H_),c,'x',.03);zt=H_+.4
        mesh('pi',[V((x-w/2,y-1.5,zt)),V((x+w/2,y-1.5,zt)),V((x,y-1.5,zt+1.7)),V((x-w/2,y+1.5,zt)),V((x+w/2,y+1.5,zt)),V((x,y+1.5,zt+1.7))],[(0,1,2),(3,5,4),(1,4,5,2),(0,2,5,3)],c,'x')
        for s in(1,-1):box((x+s*(w/4+.10),y,zt+.92),(2.62,3.4,.18),'ardoise','x',.02,(0,s*rad(45),0))
        for r_ in range(int(H_//1.5)):
            for q in(-1,0,1):box((x+q*.95,y-1.52,1.4+r_*1.45),(.42,.08,.72),'vfen','x',.01)
    for x,H_ in((-14,15),(9,18)):box((x,y+3,H_/2),(3,3,H_),'mur2','x',.05);lathe('fl',[(2.0,H_),(1.6,H_+1),(.5,H_+4),(.02,H_+10)],'vertp','x',Matrix.Translation((x,y+3,0)),8)
    box((0,y-2.2,.2),(110,3,1.2),'quai','x',.05)
    for x,r_ in((-45,14),(-20,18),(20,20),(48,15)):ell('co',(x,y+26,-3),(r_*1.4,8,r_*.62),'foret','x',seg=32)
    return end(0,'Ville')
SC=sys.argv[1]
S.render.engine='CYCLES';S.cycles.samples=int(sys.argv[3]);S.cycles.max_bounces=3;S.cycles.use_denoising=True;S.view_settings.view_transform='Standard';S.render.resolution_x,S.render.resolution_y=1080,1920;S.render.resolution_percentage=int(sys.argv[2])
W=bpy.data.worlds.new('Monde');S.world=W;W.use_nodes=True;t=W.node_tree;bg=next(x for x in t.nodes if x.type=='BACKGROUND');O=next(x for x in t.nodes if x.type=='OUTPUT_WORLD')
bg.inputs[0].default_value=lin('9AD3EE');bg.inputs[1].default_value=.95;b2=t.nodes.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,.95,.88,1);b2.inputs[1].default_value=.5
mx=t.nodes.new('ShaderNodeMixShader');lp=t.nodes.new('ShaderNodeLightPath');t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);t.links.new(b2.outputs[0],mx.inputs[1]);t.links.new(bg.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],O.inputs[0])
l=bpy.data.lights.new('Soleil','SUN');l.energy=3.0;l.angle=rad(4);l.color=(1,.93,.82);so=bpy.data.objects.new('Soleil',l);C.objects.link(so);so.rotation_euler=V((.5,.72,-.8)).to_track_quat('-Z','Y').to_euler()
cd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',cd);C.objects.link(cam);S.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.clip_end=400
def vue(p,cible,lens):cam.location=p;cam.rotation_euler=(V(cible)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
def nuages():
    begin()
    for x,z,s_ in((-22,34,2.4),(16,40,3),(2,52,2.6)):
        for dx,dz,r_ in((0,0,1),(1.1,-.15,.75),(-1.1,-.2,.7),(.5,.4,.75)):ell('nu',(x+dx*s_,70,z+dz*s_),(r_*s_*1.2,r_*s_*.6,r_*s_*.75),'blanc','x',seg=20)
    end(0,'Nuages')
if SC=='quai':
    navire();mer();ville();nuages();begin()
    for i in range(24):
        for j in range(11):box((-24+i*2.1+(j%2),-4.6-j*1.25,-.35),(2.06,1.2,1.4),random.choice(['quai','quai2']),'x',.05)
    for x in(-6,0,6):lathe('bi',[(.26,.3),(.22,.75),(.34,.85),(.34,.98),(.1,1.02)],'noirc','x',Matrix.Translation((x,-4.45,0)),18)
    for x,y in((4.2,-6.0),(4.9,-5.6),(4.5,-5.9)):pass
    lathe('to',[(.34,.35),(.46,.75),(.46,.95),(.34,1.35),(.30,1.32)],'coque','x',Matrix.Translation((-3.6,-6.0,0)),20);box((-2.6,-5.9,.75),(.9,.8,.8),'coque2','x',.03);box((-2.6,-5.9,1.18),(.96,.86,.08),'sombre','x',.02)
    end(0,'Quai');coucou((-7.4,-8.6,.35),-20,'pose_inquiet')
    vue((-13.2,-17.8,1.05),(-5.2,-2,6.7),19.5)
elif SC=='pont':
    begin();nb=22
    for i in range(nb):box((-5.5+11*(i+.5)/nb,-3.5,-.06),(11/nb-.02,30,.12),'pont' if i%2 else 'pont2','x',.012)
    for s in(1,-1):
        box((s*5.6,-3.5,.45),(.22,30,1.1),'peint','x',.03);box((s*5.6,-3.5,1.06),(.38,30,.14),'dore','x',.03)
        for k in range(6):
            y=-3.6+k*2.3;lathe('ca',[(.02,-.15),(.13,-.12),(.20,0),(.17,.7),(.14,1.3),(.18,1.36),(.18,1.46),(.08,1.46)],'bronze','x',Matrix.Translation((s*4.1,y,.52))@Matrix.Rotation(s*pi/2,4,'Y'),18);box((s*4.35,y,.30),(.8,.42,.24),'sombre','x',.03)
            for q in(-.24,.24):
                for x_ in(4.05,4.65):disc_=lathe('ro',[(.02,0),(.15,0),(.15,.07),(.02,.07)],'noirc','x',Matrix.Translation((s*x_,y+q,.15))@Matrix.Rotation(pi/2,4,'X'),16)
    lathe('ma',[(.42,0),(.38,9)],'sombre','x',Matrix.Translation((0,5.2,0)),24);box((0,5.2,.12),(1.5,1.5,.25),'coque','x',.04)
    box((0,10.8,1.6),(11.4,.4,3.2),'coque','x',.05);box((0,10.55,3.2),(11.6,.6,.2),'dore','x',.03)
    for x in(-2.6,2.6):box((x,10.5,1.2),(1.3,.15,2.2),'peint','x',.04)
    for x in(-4.3,0,4.3):box((x,10.5,1.9),(.8,.15,.8),'vfen','x',.03)
    pt=end(0,'PontDecor')
    men=[bonhomme(c,h,200) for c,h in(('suede','bonnet'),('voile2','non'),('laurier','bonnet'),('mur2','non'),('peint','chapeau'))];runs=[bonhomme(c,h,200,1) for c,h in(('suede','bonnet'),('voile2','non'),('laurier','non'),('mur2','bonnet'))]
    ob=[pt];k=0
    for r_ in range(6):
        for q in range(5):o=inst(runs[k%4],(1.0+q*.66+random.uniform(-.1,.1)+.15*(r_%2),.1+r_*1.02+random.uniform(-.1,.1),0),74+random.uniform(-8,8));ob.append(o);k+=1
    am=bonhomme('suede','amiral',200);ob.append(inst(am,(-3.0,1.2,0),30,1.12))
    cc=coucou((-.55,-1.2,0),32,'pose_surpris');ob.append(cc)
    e=bpy.data.objects.new('Roulis',None);C.objects.link(e)
    for o in ob:o.parent=e
    e.rotation_euler=(0,rad(13),0);mer(-3.5);nuages()
    vue((-.5,-14.5,4.4),(.35,2.4,1.7),29)
elif SC=='mer':
    e=navire();e.rotation_euler=(rad(27),0,rad(33));e.location=(0,3,-.9);mer(0,.22);ville(46);nuages()
    begin()
    for i in range(46):
        a=random.uniform(0,2*pi);x=random.uniform(-10,10);ell('ec',(x*cos(rad(33))+1.4+random.uniform(-.8,.8),3+x*sin(rad(33))-2.7+random.uniform(-.5,.5),.15),(random.uniform(.3,.7),random.uniform(.2,.4),.12),'ecume','x',seg=12)
    end(0,'Ecume');c_=coucou((-8.6,-.7,5.35),-38,'pose_surpris',1.05);c_.parent=e
    vue((-6,-36,5.5),(-1.2,0,7.6),25)
S.render.filepath=f'/home/claude/m/t/vasa_{SC}.png';bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/m/out/vasa_{SC}.blend')
