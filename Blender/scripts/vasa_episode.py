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
        if not voiles:
            for zz,k in((zb+(H_-zb)*.50,1),(zb+(H_-zb)*.86,.62)):tube('fe',[V((x+.38,w_*k*(-.92+1.84*q/16),zz-.16-.05*abs(sin(q*1.57)))) for q in range(17)],.17,'voile','x')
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
def bonhomme(c,hat,rx=0,run=0,leve=0):
    begin();lathe('b',[(.05,.42),(.21,.44),(.23,.62),(.20,.86),(.13,1.02),(.05,1.05)],c,'x',seg=20);ell('t',(0,0,1.23),(.20,.19,.21),'peau_','x',seg=22)
    for s in(1,-1):
        ell('o',(s*.075,-.178,1.25),(.026,.014,.036),'noir','x',seg=12);tube('j',[V((s*.10,0,.46)),V((s*.10,-s*run*.22,.22)),V((s*.10,-s*run*.16+(.10 if s*run<0 else 0),.06))],.062,'noirc','x')
        if leve in(s,2):tube('br',[V((s*.20,0,.92)),V((s*.36,-.04,1.14)),V((s*.38,-.06,1.44))],.052,c,'x');ell('m',(s*.38,-.06,1.50),(.065,)*3,'peau_','x',seg=12)
        else:tube('br',[V((s*.20,0,.92)),V((s*.30,s*run*.16,.72)),V((s*.27,s*run*.26-.04,.60 if not run else .76))],.052,c,'x');ell('m',(s*.27,s*run*.26-.05,.57 if not run else .78),(.06,)*3,'peau_','x',seg=12)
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

mm('toit','129E93',.5,.5);mm('sable','8B5CFF',.4,.8);mm('plate','4B4794',.6);mm('fond','3B3790',.9);mm('blancE','FFFFFF',.5,1.0);mm('lambris','7B4A2C',.7);mm('lambris2','693D24',.7);mm('tapis','8E2B34',.9);mm('nappe','23406E',.8);mm('goutte','7FD0EE',.1);mm('ruban','2E6FC4',.6)
FPS=24
def T(s):return int(round(s*FPS))+1
R=P=None
def acteur(loc,rz,s=1):
    global R,P
    with bpy.data.libraries.load('/home/claude/m/out/coucou.blend') as (a,b):b.objects=['Squelette','Coucou']
    for o in b.objects:C.objects.link(o)
    R=b.objects[0];P=R.pose.bones;a=bpy.data.actions.new('coucou_episode');a.use_fake_user=True;R.animation_data.action=a;R.location=loc;R.rotation_euler=(0,0,rad(rz));R.scale=(s,)*3;return R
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

def obj(o,t,loc=None,rz=None,sc=None,rot=None):
    f=T(t)
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)
    if rz is not None:o.rotation_euler=(o.rotation_euler[0],o.rotation_euler[1],rad(rz));o.keyframe_insert('rotation_euler',frame=f)
    if rot is not None:o.rotation_euler=[rad(a) for a in rot];o.keyframe_insert('rotation_euler',frame=f)
    if sc is not None:o.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc;o.keyframe_insert('scale',frame=f)
def fcs(o):
    ad=o.animation_data
    return [fc for l_ in ad.action.layers for st in l_.strips for cb in st.channelbags for fc in cb.fcurves] if ad and ad.action else []
def interp(o,mode,paths=None):
    for fc in fcs(o):
        if paths is None or fc.data_path in paths:
            for k in fc.keyframe_points:k.interpolation=mode
CAM=[]
def plan(t0,t1,p0,c0,l0,p1=None,c1=None,l1=None):CAM.append((t0,t1,p0,c0,l0,p1 or p0,c1 or c0,l1 or l0))
def cadrer():
    for i,(t0,t1,p0,c0,l0,p1,c1,l1) in enumerate(CAM):
        a,b=T(t0),T(t1)-1
        for f_,p,c_,l_ in((a,p0,c0,l0),(b,p1,c1,l1)):
            cam.location=p;cam.rotation_euler=(V(c_)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=l_
            cam.keyframe_insert('location',frame=f_);cam.keyframe_insert('rotation_euler',frame=f_);cd.keyframe_insert('lens',frame=f_)
    interp(cam,'LINEAR');interp(cd,'LINEAR')
def montrer(o,ivs,t0,t1,s=1):  # visible seulement dans les intervalles
    ks=[(t0-.05,0 if not any(a<=t0<b for a,b in ivs) else 1)]
    for a,b in ivs:ks+=[(a,1),(b,0)]
    for t_,v_ in ks:o.hide_render=not v_;o.hide_viewport=not v_;o.keyframe_insert('hide_render',frame=T(t_));o.keyframe_insert('hide_viewport',frame=T(t_))
def marcher(t0,t1,p0,p1,rz,pas=5):  # Coucou se dandine
    n=max(1,int((t1-t0)*FPS/pas))
    for i in range(n+1):
        t_=t0+(t1-t0)*i/n;q=i/n;obj(R,t_,V(p0).lerp(V(p1),q),rz);K('racine',T(t_),(0,0,0),(0,(6 if i%2 else -6) if 0<i<n else 0,0),1)
        for L,s in(('G',1),('D',-1)):K('patte'+L,T(t_),None,((22 if i%2 else -22)*s if 0<i<n else 0,0,0),1)
SC=sys.argv[1]
S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.max_bounces=3;S.cycles.use_denoising=True;S.view_settings.view_transform='Standard';S.render.resolution_x,S.render.resolution_y=1080,1920;S.render.resolution_percentage=40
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

if SC=='1_voyage':
    A,B=0,9.2;fd=M['fond'];bs=next(x for x in fd.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color']
    begin();P_=[(-30,-14,0),(30,-14,0)]
    v=[];n=18
    pr=[(-16,0)]+[(6+4*sin(pi/2*i/10),4-4*cos(pi/2*i/10)) for i in range(11)]+[(10,40)]
    for y,z in pr:v+=[V((-40,y,z)),V((40,y,z))]
    mesh('cy',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)],'fond','x');end(0,'Studio')
    begin();lathe('pl',[(.02,0),(1.45,0),(1.5,.05),(1.5,.12),(1.45,.16),(.02,.16)],'plate','x',seg=72);lathe('an',[(1.28,.155),(1.36,.155),(1.36,.185),(1.28,.185),(1.28,.155)],'blancE','x',seg=72);end(0,'Plateforme')
    fo=bpy.data.fonts.load([f for f in __import__('glob').glob('/usr/share/fonts/**/*.ttf',recursive=True) if f.endswith('LiberationSans-Bold.ttf')][0])
    yrs=[2026,1969,1889,1804,1789,1715,1666,1643,1628];tk=7.55;cuts=[-1]+[tk+i*.14 for i in range(8)]+[20]
    for i,y in enumerate(yrs):
        cu=bpy.data.curves.new('an%d'%y,'FONT');cu.body=str(y);cu.font=fo;cu.size=1.25;cu.align_x='CENTER';cu.extrude=.07;cu.bevel_depth=.012;to=bpy.data.objects.new('An%d'%y,cu);C.objects.link(to);bpy.context.view_layer.update()
        d=bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(to);to=bpy.data.objects.new('An%d'%y,d);C.objects.link(to);d.materials.clear();d.materials.append(M['blancE']);to.location=(0,1.6,3.25);to.rotation_euler=(pi/2,0,0)
        montrer(to,[(cuts[i],cuts[i+1])],A,B)
        if y==1628:obj(to,cuts[i],sc=1.0);obj(to,cuts[i]+.12,sc=1.35);obj(to,cuts[i]+.35,sc=1)
    begin()
    for q in range(4):tube('sp',[V(((.9+i*.035)*cos(2*pi*q/4+i*.10),1.0,1.5+(.9+i*.035)*sin(2*pi*q/4+i*.10))) for i in range(80)],.045,('orf','toit','sable','blancE')[q],'x')
    sp=end(0,'Spirale');sp.data.transform(Matrix.Translation((0,-1.0,-1.5)));obj(sp,7.45,(0,1.0,1.5),sc=.01,rot=(0,0,0));obj(sp,7.8,sc=1);obj(sp,8.4,sc=1.25);obj(sp,8.65,sc=2.6,rot=(0,-420,0));montrer(sp,[(7.45,8.65)],A,B);interp(sp,'LINEAR',['rotation_euler'])
    for t_,c_ in((0,'3B3790'),(8.0,'3B3790'),(8.12,'FFFFFF'),(8.3,'1F86AE'),(9.2,'1F86AE')):bs.default_value=lin(c_);bs.keyframe_insert('default_value',frame=T(t_))
    acteur((0,0,.16),14);rest(1);f=T
    look(f(1.0));look(f(1.25),0,.05);lids(f(1.0),'blase');head(f(1.0));head(f(1.25),1,(-9,0,0));look(f(2.2),0,.05);head(f(2.2),1,(-9,0,0));look(f(2.45),.0,0);head(f(2.45),1,(0,0,0))
    look(f(3.7));look(f(3.9),0,.05);head(f(3.7));head(f(3.95),1,(-9,0,0));look(f(4.7),0,.05);head(f(4.7),1,(-9,0,0));look(f(4.9));head(f(5.0),1,(4,0,0),.03)
    lids(f(5.2),'blase');lids(f(5.4),'ferme');lids(f(5.9),'ferme');lids(f(6.1),'blase');K('maison',f(5.2),(0,0,0),(0,0,0),1);K('maison',f(5.45),(0,0,.02),(0,0,0),(1,1,1.04));K('maison',f(5.95),(0,0,-.02),(0,0,0),(1.02,1.02,.96));K('maison',f(6.2),(0,0,0),(0,0,0),1);wings(f(5.95),-52);wings(f(5.2),-38);wings(f(6.6),-38)
    for i in range(8):K('balancier',f(i*.8),None,(0,14 if i%2 else -14,0))
    lids(f(6.75),'blase');lids(f(6.88),'grand');look(f(6.88),0,0,.8);wings(f(6.95),42);hands(f(6.7),-52,60);hands(f(7.1),40,900);hands(f(8.5),1500,9400);hands(f(8.8),1570,9660);head(f(6.95),1,(-5,0,0),-.04)
    for i in range(9):K('maison',f(6.9)+2*i,(0,0,0),(0,3.5 if i%2 else -3.5,0),1)
    K('maison',f(7.55),(0,0,0),(0,0,0),1);head(f(7.2),1,(0,0,0),-.03);head(f(7.35),0);wings(f(7.2),42);wings(f(7.42),-62);shut(f(7.33),1);shut(f(7.46),0)
    body(f(7.45));body(f(7.55),(0,0,0),(1.12,1.12,.82));body(f(7.7),(0,0,80),(.9,.9,1.18),.25);body(f(8.1),(0,0,820),(.82,.82,.96),.55);body(f(8.55),(0,0,1420),(.92,.92,1.14),.2);body(f(8.67),(0,0,1440),(1.16,1.16,.78),0);body(f(8.85),(0,0,1440),(.97,.97,1.04),0);body(f(9.0),(0,0,1440),1,0)
    plan(0,5.7,(0,-9.4,1.9),(0,0,2.0),40,(0,-8.6,1.9),(0,0,1.95),40);plan(5.7,9.2,(0,-8.3,1.9),(0,0,1.95),40,(0,-9.0,1.9),(0,0,2.05),40)
elif SC=='2_quai':
    A,B=9.2,20.3;navire(False);mer();ville();nuages();begin()
    for i in range(24):
        for j in range(11):box((-24+i*2.1+(j%2),-4.6-j*1.25,-.35),(2.06,1.2,1.4),random.choice(['quai','quai2']),'x',.05)
    for x in(-6,0,6):lathe('bi',[(.26,.3),(.22,.75),(.34,.85),(.34,.98),(.1,1.02)],'noirc','x',Matrix.Translation((x,-4.45,0)),18)
    lathe('to',[(.34,.35),(.46,.75),(.46,.95),(.34,1.35),(.30,1.32)],'coque','x',Matrix.Translation((-3.6,-6.0,0)),20);box((-2.6,-5.9,.75),(.9,.8,.8),'coque2','x',.03);box((-2.6,-5.9,1.18),(.96,.86,.08),'sombre','x',.02)
    box((-1.0,-4.4,1.5),(.9,3.6,.10),'pont','x',.02,(rad(40),0,0))
    end(0,'Quai');Z=.35;acteur((-7.4,-8.6,Z),-20);f=T
    rest(f(9.2)-1);lids(f(9.2),'grand');shut(f(9.2),0);head(f(9.2),0);wings(f(9.2),-62);shut(f(9.33),0);shut(f(9.46),1.12);shut(f(9.6),1);head(f(9.4),0);head(f(9.56),1,(-6,0,0),-.12);head(f(9.75));wings(f(9.4),-62);wings(f(9.58),48);wings(f(9.95),-38);hands(f(9.2),-30,200)
    obj(R,10.1,(-7.4,-8.6,Z),-20);obj(R,10.5,(-7.4,-8.6,Z),-98);lids(f(10.2),'grand');head(f(10.4));head(f(11.2),1,(-16,0,0));head(f(13.2),1,(-34,0,0),.02);look(f(10.4));look(f(13.2),0,.04,.85);beak(f(11.5),0);beak(f(13.0),22);beak(f(13.9),22);beak(f(14.2),0)
    head(f(14.0),1,(-34,0,0),.02);head(f(14.5));look(f(14.0),0,.04,.85);look(f(14.5));obj(R,14.1,(-7.4,-8.6,Z),-98);obj(R,14.6,(-7.4,-8.6,Z),-26);lids(f(14.2),'grand');lids(f(14.7),'triste');wings(f(14.2),-38);wings(f(14.8),-54)
    lids(f(16.35),'triste');lids(f(16.5),'grand')
    for i,a in enumerate((0,24,-24,22,-22,14,0)):head(f(16.55+i*.17),1,(0,0,a))
    lids(f(17.7),'grand');lids(f(17.9),'blase');look(f(18.1));look(f(18.55),.0,0);look(f(18.7),-.035,0);look(f(19.0),-.035,0);look(f(19.15));lids(f(18.7),'blase');lids(f(19.0),'triste');head(f(18.5));head(f(18.9),1,(8,0,0),.03)
    obj(R,19.0,(-7.4,-8.6,Z),-26);marcher(19.1,20.3,(-7.4,-8.6,Z),(-8.6,-6.2,Z),-20,4)
    plan(9.2,15.5,(-13.2,-17.8,1.05),(-5.2,-2,6.4),19.5,(-12.7,-17.0,1.05),(-5.4,-2,6.0),19.5);plan(15.5,20.3,(-9.6,-14.2,1.9),(-7.5,-8.3,1.75),30,(-9.5,-13.7,1.85),(-7.6,-8.2,1.7),30)
elif SC=='3_pont':
    A,B=20.3,54.6;begin();nb=22
    for i in range(nb):box((-5.5+11*(i+.5)/nb,-3.5,-.06),(11/nb-.02,30,.12),'pont' if i%2 else 'pont2','x',.012)
    box((0,-3.5,-.6),(11.6,30,.9),'coque','x',.02)
    for s in(1,-1):
        box((s*5.6,-3.5,.45),(.22,30,1.1),'peint','x',.03);box((s*5.6,-3.5,1.06),(.38,30,.14),'dore','x',.03)
        for k in range(6):
            y=-3.6+k*2.3;lathe('ca',[(.02,-.15),(.13,-.12),(.20,0),(.17,.7),(.14,1.3),(.18,1.36),(.18,1.46),(.08,1.46)],'bronze','x',Matrix.Translation((s*4.1,y,.52))@Matrix.Rotation(s*pi/2,4,'Y'),18);box((s*4.35,y,.30),(.8,.42,.24),'sombre','x',.03)
            for q in(-.24,.24):
                for x_ in(4.05,4.65):lathe('ro',[(.02,0),(.15,0),(.15,.07),(.02,.07)],'noirc','x',Matrix.Translation((s*x_,y+q,.15))@Matrix.Rotation(pi/2,4,'X'),16)
    lathe('ma',[(.42,0),(.38,9),(.36,14)],'sombre','x',Matrix.Translation((0,6.4,0)),24);box((0,6.4,.12),(1.5,1.5,.25),'coque','x',.04)
    box((0,10.8,1.6),(11.4,.4,3.2),'coque','x',.05);box((0,10.55,3.2),(11.6,.6,.2),'dore','x',.03)
    for x in(-2.6,2.6):box((x,10.5,1.2),(1.3,.15,2.2),'peint','x',.04)
    for x in(-4.3,0,4.3):box((x,10.5,1.9),(.8,.15,.8),'vfen','x',.03)
    pt=end(0,'PontDecor');e=bpy.data.objects.new('Roulis',None);C.objects.link(e);pt.parent=e
    col=(('suede','bonnet'),('voile2','non'),('laurier','bonnet'),('mur2','non'),('mur1','bonnet'));st=[bonhomme(c_,h_,200) for c_,h_ in col];ru=[bonhomme(c_,h_,200,1) for c_,h_ in col]
    PS=((28.6,30.1,1,-1),(31.2,32.7,-1,1),(34.2,35.7,1,-1));rng=random.Random(5)
    for r_ in range(6):
        for q in range(5):
            i=(r_*2+q)%5;ox=-1.25+q*.62+rng.uniform(-.09,.09);y=.3+r_*.92+rng.uniform(-.1,.1);s_=inst(st[i],(1.75+ox,y,0),rng.uniform(-35,10));d_=inst(ru[i],(1.75+ox,y,0),74);s_.parent=e;d_.parent=e
            obj(s_,20.3,(1.75+ox,y,0));sd=1;run=[]
            for a,b,x0,x1 in PS:
                da=rng.uniform(0,.22);a_,b_=a+da,b+da;run.append((a_,b_));obj(s_,a_,(1.75*x0+ox,y,0));obj(s_,b_,(1.75*x1+ox,y,0),rng.uniform(-30,30));n=9
                for j in range(n+1):obj(d_,a_+(b_-a_)*j/n,(1.75*(x0+(x1-x0)*j/n)+ox,y,.13 if j%2 else 0),74*(1 if x1>x0 else -1)+(7 if j%2 else -7))
            interp(s_,'CONSTANT',['rotation_euler']);sv=[(20.3,run[0][0]),(run[0][1],run[1][0]),(run[1][1],run[2][0]),(run[2][1],60)];montrer(s_,sv,A,B);montrer(d_,run,A,B)
    a0=bonhomme('suede','amiral',200);a1=bonhomme('suede','amiral',200,0,2);am=inst(a0,(3.0,-.75,0),-24,1.15);ah=inst(a1,(3.0,-.75,0),-24,1.15);am.parent=e;ah.parent=e;montrer(am,[(20.3,36.15),(39.2,60)],A,B);montrer(ah,[(36.15,39.2)],A,B)
    for t_,z in((36.15,0),(36.3,.35),(36.45,0),(36.6,.25),(36.75,0)):obj(ah,t_,(3.0,-.75,z))
    obj(am,43.55,(3.0,-.75,0),-24);obj(am,43.6,(-2.45,-.9,0),38);interp(am,'CONSTANT')
    for t_,a in((20.3,0),(22,1.2),(24,-1.2),(26,1.2),(28.7,0),(30.2,-8),(30.9,-6),(31.4,-6),(32.8,14),(33.6,11),(34.4,11),(35.8,-22),(36.4,-21),(37.3,10),(38.2,-5),(39.0,2.5),(39.8,0),(44,1),(48,-1),(52,1),(54.6,0)):obj(e,t_,rot=(0,a,0))
    acteur((-.75,-1.7,0),12);R.parent=e;f=T;rest(f(20.3));obj(R,20.3,(-.75,-1.7,0),12)
    look(f(21.0));look(f(21.4),.045,0);head(f(21.0));head(f(21.5),1,(0,0,32));look(f(23.4),.045,0);head(f(23.4),1,(0,0,32));look(f(23.8));head(f(23.9),1,(0,0,-6));lids(f(26.9),'blase');lids(f(27.3),'grand');look(f(27.3),0,0,.8);head(f(27.0),1,(0,0,-6));head(f(27.4),1,(-6,0,0),-.05);wings(f(27.0),-38);wings(f(27.5),30);wings(f(28.3),-20)
    lids(f(28.4),'grand');obj(R,28.45,(-.75,-1.7,0),12)
    marcher(28.65,30.15,(-.75,-1.7,0),(-2.3,-1.7,0),-62,4)
    obj(R,30.7,(-2.3,-1.7,0),10);marcher(31.25,32.75,(-2.3,-1.7,0),(2.1,-1.7,0),62,4);wings(f(31.2),-20)
    for i in range(8):wings(f(31.3+i*.18),55 if i%2 else 0)
    obj(R,33.1,(2.5,-1.7,0),14);wings(f(33.2),30);obj(R,34.2,(2.5,-1.7,0),14);obj(R,34.5,(1.9,-1.7,0),10);obj(R,35.75,(-2.75,-1.7,0),-12);K('racine',f(34.3),(0,0,0),(0,0,0),1);K('racine',f(34.7),(0,0,0),(0,16,0),1);K('racine',f(35.8),(0,0,0),(0,20,0),1);K('racine',f(36.6),(0,0,0),(0,10,0),1);K('racine',f(37.3),(0,0,0),(0,-6,0),1);K('racine',f(38.6),(0,0,0),(0,0,0),1)
    for i in range(12):wings(f(34.3+i*.15),70 if i%2 else 15)
    beak(f(34.2),0);beak(f(34.6),40);beak(f(36.2),40);beak(f(36.6),0);wings(f(36.3),60);wings(f(38.4),-38);obj(R,36.8,(-2.75,-1.7,0),-12);obj(R,37.6,(-1.6,-1.7,0),6);obj(R,38.8,(-.9,-1.7,0),8)
    lids(f(38.6),'grand');lids(f(39.1),'ferme');wings(f(38.9),-38,-38);wings(f(39.2),-38,80);wings(f(39.45),-38,58);wings(f(39.7),-38,80);wings(f(40.1),-38,-38);head(f(38.8));head(f(39.2),1,(6,0,0));head(f(39.8),1,(6,0,0));lids(f(39.9),'ferme');lids(f(40.2),'content' if False else 'grand');head(f(40.3));K('maison',f(39.1),(0,0,.02),(0,0,0),(1,1,1.04));K('maison',f(39.8),(0,0,-.02),(0,0,0),(1.02,1.02,.96));K('maison',f(40.2),(0,0,0),(0,0,0),1)
    lids(f(42.5),'grand');lids(f(42.95),'grand');K('paupD',f(43.15),(0,-.004,-.03),(0,0,0),(1,1.0,1.5));K('paupD',f(43.55),(0,-.004,-.03),(0,0,0),(1,1.0,1.5));K('paupG',f(43.55),(0,.09,.03),(0,0,0),(.75,.75,.45));lids(f(43.62),'triste')
    head(f(44.0));head(f(44.4),1,(0,0,-34));look(f(43.7));look(f(44.4),-.045,.02);head(f(45.6),1,(0,0,-34));look(f(45.6),-.045,.02);head(f(46.0));look(f(46.0));lids(f(47.8),'triste');lids(f(48.6),'grand')
    head(f(49.1));head(f(49.4),1,(-5,0,0),-.05);beak(f(49.15),0);beak(f(49.4),36);wings(f(49.1),-38);wings(f(49.4),-38,35);head(f(49.8),1,(-3,0,0),-.05);head(f(50.05),1,(0,0,-36));look(f(49.8));look(f(50.05),-.045,.02);head(f(50.5),1,(0,0,-36));look(f(50.5),-.045,.02);head(f(50.8),1,(0,0,36));look(f(50.8),.045,0);head(f(51.25),1,(0,0,36));look(f(51.25),.045,0);head(f(51.55));look(f(51.55));beak(f(51.6),36);beak(f(52.0),0);wings(f(51.6),-38,35);wings(f(52.1),-46);lids(f(51.6),'grand');lids(f(52.05),'triste')
    lids(f(53.0),'triste');lids(f(53.5),'blase');head(f(53.0));head(f(53.6),1,(10,0,0),-.02);look(f(53.0));look(f(53.6),0,.035);K('paupG',f(54.0),(0,-.004,-.02),(0,0,0),(1,1,1.3));K('paupD',f(54.0),(0,-.004,-.02),(0,0,0),(1,1,1.3))
    plan(20.3,28.5,(-.4,-13.0,3.6),(.2,1.5,1.7),30,(-.4,-11.6,3.3),(.1,1.2,1.6),30);plan(28.5,36.1,(0,-14.2,4.5),(0,1.4,1.7),28.5);plan(36.1,39.0,(1.2,-10.4,2.5),(1.95,-.6,1.6),30,(1.2,-9.8,2.4),(1.8,-.6,1.55),30);plan(39.0,43.6,(-.9,-8.6,2.0),(-.9,-1.6,1.45),36,(-.9,-7.6,1.9),(-.9,-1.6,1.45),36);plan(43.6,48.1,(-1.5,-9.0,2.2),(-1.6,-1.2,1.35),33,(-1.5,-8.6,2.2),(-1.6,-1.2,1.35),33);plan(48.1,54.6,(-.7,-6.9,1.75),(-.95,-1.6,1.42),35,(-.7,-5.9,1.7),(-.95,-1.6,1.45),35);mer(-3.5);nuages()
elif SC in('4_mer','5_epave'):
    A,B=(54.6,69.4) if SC=='4_mer' else (69.4,75.2);e=navire();mer(0,.20,120);ville(46);nuages()
    if SC=='4_mer':
        for t_,p,rot in((54.6,(-9,3,-.1),(0,0,28)),(59.2,(-1.6,3,-.1),(2,0,31)),(59.6,(-1.2,3,-.1),(3,0,31)),(60.9,(-.4,3,-.25),(17,0,32)),(61.4,(-.1,3,-.25),(16,0,32)),(62.4,(.3,3,-.1),(2,0,33)),(66.0,(1.0,3,-.1),(3,0,33)),(66.6,(1.2,3,-.4),(15,0,33)),(67.6,(1.4,3,-1.6),(35,0,33)),(68.4,(1.4,3.2,-3.4),(44,0,33)),(69.4,(1.4,3.6,-7.4),(50,1,33))):obj(e,t_,p,rot=rot)
        begin()
        for i in range(60):
            x=random.uniform(-10.5,10.5);ell('ec',(x,-2.9+.5*abs(x)/10+random.uniform(-.3,.3),.0),(random.uniform(.25,.6),random.uniform(.2,.4),.10),'ecume','x',seg=10)
        ec=end(0,'Ecume');ec.location=(-9,3,.12)
        for t_,p,s_ in((54.6,(-9,3,.12),.95),(62.4,(.3,3,.12),.95),(66,(1.0,3,.12),1),(68.2,(1.4,2.2,.12),1.12),(69.4,(1.4,2.5,.12),1.0)):obj(ec,t_,p,31,s_)
        begin();box((-6,-30.6,.9),(26,3.4,3.0),'quai','x',.06);end(0,'Jetee');ppl=[bonhomme(c_,h_,200,0,l_) for c_,h_,l_ in(('peint','chapeau',1),('laurier','non',2),('mur1','bonnet',0),('suede','chapeau',2),('voile2','non',1),('mur2','bonnet',2))]
        calm=[bonhomme(c_,h_,200) for c_,h_ in(('peint','chapeau'),('laurier','non'),('mur1','bonnet'),('suede','chapeau'),('voile2','non'),('mur2','bonnet'))]
        for i in range(15):
            q_=inst(calm[i%6],(-14.2+i*1.15,-29.6,2.4),180+random.uniform(-25,25),1.0);montrer(q_,[(60.6,99)],A,B)
            o=inst(ppl[i%6],(-14.2+i*1.15+random.uniform(-.15,.15),-29.6+random.uniform(-.25,.25),2.4),180+random.uniform(-25,25),1.0);ph=random.uniform(0,.4)
            for j in range(12):obj(o,54.6+ph+j*.24,(o.location[0],o.location[1],2.4+(.22 if j%2 else 0)))
            montrer(o,[(54.6,60.6)],A,B)
        acteur((-8.6,-.6,5.55),-30,1.05);R.parent=e;f=T;rest(f(54.6));lids(f(54.6),'triste')
        for i in range(10):wings(f(55.6+i*.3),-38,70 if i%2 else 35)
        wings(f(58.8),-38);lids(f(59.2),'triste');lids(f(59.6),'grand')
        for i in range(6):wings(f(60.2+i*.2),65 if i%2 else 20)
        wings(f(61.8),40);wings(f(62.5),20);lids(f(62.5),'grand');lids(f(62.75),'ferme');K('maison',f(62.5),(0,0,.03),(0,0,0),(1,1,1.05));K('maison',f(63.1),(0,0,-.02),(0,0,0),(1.02,1.02,.95));K('maison',f(63.5),(0,0,0),(0,0,0),1);wings(f(63.1),-54);beak(f(62.5),0);beak(f(62.75),14);beak(f(63.2),0);lids(f(63.4),'ferme');lids(f(63.7),'grand');look(f(63.7));look(f(64.25));look(f(64.45),0,-.045);head(f(64.2));head(f(64.5),1,(11,0,0));lids(f(64.3),'grand');lids(f(64.5),'blase');look(f(65.0),0,-.045);head(f(65.0),1,(11,0,0));look(f(65.15));head(f(65.2));head(f(65.55));head(f(65.72),0);shut(f(65.68),1);shut(f(65.84),0);wings(f(65.5),-54);wings(f(65.8),-64);hands(f(54.6),-52,60);hands(f(69.4),-20,440)
        obj(R,54.6,(-8.6,-.6,5.55),-30)
        bpy.context.view_layer.update();S.frame_set(T(63.6));pc=e.matrix_world@V((-8.6,-.6,5.55))
        plan(54.6,62.45,(-7,-37,6.0),(-2.2,0,7.4),25,(-6.2,-36,5.8),(-1.4,0,7.2),25);plan(62.45,66.1,pc+V((1.0,-6.8,2.5)),pc+V((.1,0,1.15)),36,pc+V((1.0,-6.0,2.3)),pc+V((.1,0,1.15)),36);plan(66.1,69.4,(-6,-34,5.2),(-.6,0,6.4),25,(-5.6,-33,5.0),(-.4,0,5.2),25)
    else:
        obj(e,69.4,(3,16,-10.6),rot=(9,2,24));obj(e,75.2,(3,16,-10.9),rot=(9.6,2,24));bg.inputs[0].default_value=lin('A9C3D0');l.energy=2.1;b2.inputs[0].default_value=(.92,.97,1,1)
        acteur((-1.5,-7.5,-.62),-14,1.0);f=T;rest(f(69.4));shut(f(69.4),0);head(f(69.4),0);wings(f(69.4),-60)
        for i in range(6):obj(R,69.4+i*1.2,(-1.5+.05*i,-7.5,-.62+(.10 if i%2 else -.04)),-14+i*1.2);K('racine',T(69.4+i*1.2),(0,0,0),(5 if i%2 else -5,6 if i%2 else -4,0),1)
        begin()
        for x,y,rz in((1.8,-5.2,20),(-4.2,-3.5,-35),(3.6,-1.5,60)):box((x,y,.12),(1.9,.34,.16),'coque','x',.03,(0,0,rad(rz)))
        end(0,'Debris');plan(69.4,75.2,(-1.6,-21,4.6),(.6,6,4.2),28,(-1.6,-19.6,4.3),(.6,6,4.2),28)
elif SC=='6_enquete':
    A,B=75.2,94.5;begin()
    for i in range(20):box((-7.6+i*.8,0,-.05),(.78,24,.1),'pont' if i%2 else 'pont2','x',.01)
    for i in range(16):box((-6+i*.8,6.0,5),(.77,.2,10),'lambris' if i%2 else 'lambris2','x',.02)
    box((0,6.2,5),(14,.2,10),'lambris2','x',.02);box((0,12,-.12),(30,40,.1),'pont2','x',.01)
    for z in(1.0,5.6,9.6):box((0,5.85,z),(13,.2,.16),'dore','x',.03)
    for s in(1,-1):
        box((s*6.3,0,5),(.2,14,10),'lambris2','x',.02);box((s*3.9,5.8,3.5),(1.5,.12,2.4),'dore','x',.04);box((s*3.9,5.74,3.5),(1.3,.12,2.2),'vfen','x',.02)
    # portrait du roi
    box((0,5.78,3.75),(2.3,.14,2.9),'dore','x',.06);box((0,5.70,3.75),(2.0,.12,2.6),'tapis','x',.02);ell('r',(0,5.60,3.05),(.72,.12,.62),'suede','x');ell('r',(0,5.55,3.98),(.40,.14,.46),'peau_','x')
    for s in(1,-1):ell('r',(s*.14,5.42,4.04),(.045,.03,.06),'noir','x',seg=14)
    lathe('co',[(.30,0),(.34,.05),(.36,.30),(.30,.28),(.28,.05)],'orf','x',Matrix.Translation((0,5.55,4.36)),20);tube('mo',[V((-.20,5.41,3.86)),V((0,5.39,3.92)),V((.20,5.41,3.86))],.05,'cheveux','x');ell('ba',(0,5.44,3.66),(.10,.06,.18),'cheveux','x')
    box((0,3.4,.62),(7.4,1.1,1.25),'nappe','x',.05);box((0,3.4,1.27),(7.7,1.3,.09),'lambris','x',.03);box((0,1.0,.02),(3.4,3.2,.03),'tapis','x',.01)
    for x in(-2.2,.6,2.4):box((x,3.1,1.35),(.55,.4,.05),'voile','x',.01,(0,0,rad(x*9)))
    end(0,'Salle')
    def medaille():
        begin();box((0,0,.10),(.12,.02,.20),'ruban','x',.006);disc_=lathe('d',[(.005,0),(.10,0),(.11,.012),(.10,.03),(.005,.03)],'orf','x',Matrix.Translation((0,.01,-.06))@Matrix.Rotation(pi/2,4,'X'),24);return end(0,'Medaille')
    md=medaille();md.location=(200,0,0)
    co_=[];mds=[]
    for i,(x,c_) in enumerate(zip((-2.9,-1.45,0,1.45,2.9),('noirc','suede','noirc','peint','noirc'))):
        o=inst(bonhomme(c_,'amiral' if i==2 else 'chapeau',200),(x,4.35,.55),0,1.15);co_.append(o)
        for t_,a in((75.2,-x*7),(77.3,-x*7),(77.6,-30-x*4),(79.4,-30-x*4),(79.8,30-x*4),(82.8,30-x*4),(83.4,-x*7),(84.5,-x*7),(84.8,(75 if i%2 else -75)),(85.8,(75 if i%2 else -75)),(86.3,-x*5)):obj(o,t_,rz=a)
        mds.append((o,.17,-.235,.86))
    cp0=inst(bonhomme('laurier','chapeau',200),(-1.72,.35,0),34,1.2);cp1=inst(bonhomme('laurier','chapeau',200,0,-1),(-1.72,.35,0),34,1.2);montrer(cp0,[(75.2,78.6),(83.2,99)],A,B);montrer(cp1,[(78.6,83.2)],A,B)
    cs0=inst(bonhomme('mur1','bonnet',200),(1.72,.35,0),-34,1.2);cs1=inst(bonhomme('mur1','bonnet',200,0,1),(1.72,.35,0),-34,1.2);montrer(cs0,[(75.2,81.2),(83.2,99)],A,B);montrer(cs1,[(81.2,83.2)],A,B);mds+=[(cp0,.12,-.235,.86),(cs0,.12,-.235,.86)]
    for i,(o,dx,dy,dz) in enumerate(mds):
        m=inst(md,(dx-.05,dy-.02,dz));m.parent=o;t_=86.5+i*.12;obj(m,t_,sc=.001);obj(m,t_+.12,sc=1.7);obj(m,t_+.25,sc=1.25);montrer(m,[(t_,99)],A,B)
    acteur((0,-1.2,.03),0);f=T;rest(f(75.2));lids(f(75.2),'triste');obj(R,75.2,(0,-1.2,.03),8)
    begin();lathe('fl',[(.01,0),(.75,0),(.72,.02),(.01,.025)],'goutte','x',Matrix.Translation((0,-1.25,.045))@Matrix.Scale(.95,4),40);end(0,'Flaque')
    begin();ell('g',(0,0,0),(.03,.03,.045),'goutte','x',seg=12);g0=end(0,'Goutte');g0.location=(200,0,0)
    for i in range(9):
        x,y=random.choice([(-.62,-1.5),(.62,-1.5),(-.45,-1.5),(.45,-1.48),(-.6,-1.0),(.6,-1.0)]);g=inst(g0,(x,y,1.12));t_=75.3+i*.55
        while t_<92:g.location=(x,y,1.12);g.keyframe_insert('location',frame=T(t_));g.location=(x,y,.05);g.keyframe_insert('location',frame=T(t_)+8);g.location=(x,y,-1);g.keyframe_insert('location',frame=T(t_)+9);t_+=random.uniform(1.4,2.4)
        for fc in fcs(g):
            for k in fc.keyframe_points:k.interpolation='QUAD' if k.co.y>.5 else 'CONSTANT'
    look(f(77.2));look(f(77.5),-.04,0);head(f(77.2));head(f(77.6),1,(0,0,-38));look(f(78.7),-.04,0);head(f(78.7),1,(0,0,-38));head(f(79.0),1,(-14,0,-30));look(f(79.0),-.02,.045);head(f(79.4),1,(-14,0,-30));look(f(79.4),-.02,.045);lids(f(77.4),'triste');lids(f(78.8),'triste');lids(f(79.0),'blase')
    head(f(79.75),1,(0,0,38));look(f(79.75),.04,0);head(f(81.2),1,(0,0,38));look(f(81.2),.04,0);obj(R,81.3,(0,-1.2,.03),8);obj(R,81.65,(0,-1.2,.03),62);head(f(81.7),1,(-20,0,10));look(f(81.7),0,.04);obj(R,82.8,(0,-1.2,.03),62);head(f(82.8),1,(-20,0,10));look(f(82.8),0,.04);obj(R,83.2,(0,-1.2,.03),4);head(f(83.2));look(f(83.2));lids(f(83.0),'blase')
    look(f(84.9));look(f(85.15),-.045,0);look(f(85.5),-.045,0);look(f(85.65),.045,0);look(f(86.0),.045,0);look(f(86.2))
    m=inst(md,(0,0,0));bpy.context.view_layer.update();m.parent=R;m.location=(-.36,-.36,.98);t_=87.7;obj(m,t_,sc=.001);obj(m,t_+.14,sc=1.9);obj(m,t_+.3,sc=1.3);montrer(m,[(t_,99)],A,B)
    lids(f(87.6),'blase');lids(f(87.8),'grand');K('maison',f(87.65),(0,0,0),(0,0,0),1);K('maison',f(87.8),(0,0,-.03),(0,0,0),(1.05,1.05,.93));K('maison',f(88.0),(0,0,0),(0,0,0),1);head(f(88.1));head(f(88.5),1,(14,0,-10));look(f(88.1));look(f(88.5),-.035,-.045);head(f(89.3),1,(14,0,-10));look(f(89.3),-.035,-.045);lids(f(88.9),'grand');lids(f(89.2),'blase');head(f(89.7));look(f(89.7))
    lids(f(91.2),'blase');K('paupG',f(91.45),(0,-.004,-.02),(0,0,0),(1,1,1.3));K('paupD',f(91.45),(0,-.004,-.02),(0,0,0),(1,1,1.3))
    head(f(92.7));head(f(92.88),0);shut(f(92.85),1);shut(f(93.0),0);wings(f(92.7),-38);wings(f(92.95),-64);K('maison',f(92.95),(0,0,0),(0,0,0),1);K('maison',f(93.05),(0,0,-.03),(0,0,0),(1.05,1.05,.93));K('maison',f(93.2),(0,0,0),(0,0,0),1)
    for t_,a in((92.9,0),(93.05,28),(93.35,-20),(93.65,13),(93.95,-7),(94.25,0)):obj(m,t_,rot=(0,a,0))
    so.rotation_euler=V((.35,.80,-.62)).to_track_quat('-Z','Y').to_euler();l.energy=2.4;ar=bpy.data.lights.new('Salle','AREA');ar.energy=420;ar.size=5;ar.color=(1,.88,.7);ao=bpy.data.objects.new('Salle',ar);C.objects.link(ao);ao.location=(0,-3,7);ao.rotation_euler=(V((0,1.5,1))-ao.location).to_track_quat('-Z','Y').to_euler()
    plan(75.2,81.15,(0,-10.4,2.7),(0,1.6,2.35),31,(0,-9.9,2.6),(0,1.6,2.35),31);plan(81.15,83.3,(.2,-8.4,1.7),(.35,2.5,2.55),30);plan(83.3,87.5,(0,-9.9,2.6),(0,1.6,2.35),31,(0,-9.2,2.5),(0,1.6,2.25),31);plan(87.5,94.5,(.2,-6.9,1.75),(.05,-1.2,1.35),34,(.2,-6.0,1.65),(.05,-1.2,1.35),34)
cadrer();S.render.fps=24;S.frame_start,S.frame_end=T(A),T(B)-1
if sys.argv[2]=='save':
    S.render.engine='BLENDER_EEVEE';S.render.resolution_percentage=100;S.render.image_settings.media_type='VIDEO';S.render.image_settings.file_format='FFMPEG';S.render.ffmpeg.format='MPEG4';S.render.ffmpeg.codec='H264';S.render.ffmpeg.constant_rate_factor='HIGH';S.render.filepath='//'+SC+'.mp4';S.frame_set(T(A))
    try:S.eevee.taa_render_samples=32
    except Exception as x:print(x)
    bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/m/ep/{SC}.blend')
else:
    S.render.resolution_percentage=int(sys.argv[4]);S.cycles.samples=10;S.render.use_persistent_data=True
    for t_ in sys.argv[2].split(','):S.frame_set(T(float(t_)));S.render.filepath=f'{sys.argv[3]}/{float(t_):06.2f}.png';bpy.ops.render.render(write_still=True)
