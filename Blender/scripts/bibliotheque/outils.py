# Outils communs de la bibliothèque : chaque objet est construit en une seule maille, matières partagées.
import bpy,bmesh,random
from math import sin,cos,pi,atan2,sqrt,radians as rad
from mathutils import Matrix,Vector as V,Euler
from contextlib import contextmanager
PAL=dict(peau1='F2BE94',peau2='EFB58C',peau3='C98A5E',peau4='8A5636',peau5='5E3A26',noir='231A1E',blanc='FFFFFF',creme='FFF1D2',ivoire='F3E6C8',papier='F3DEB0',papier2='D9B878',
 brun='6B4128',brun2='8A5A36',sombre='4A2C1C',bois='A9683A',bois2='985A31',boisc='C99A66',boisc2='BC8C59',chatain='7A4526',blond='E3B557',roux='B9552A',gris='8FA0BC',grisf='5C6C8C',grisc='C9D3E4',argente='D5D9E2',noirc='2B2A33',
 pierre='DDD8CC',pierre2='B9B2A3',pierre3='8E887C',quai='B7AFA2',quai2='A0988C',brique='B5573C',brique2='9E4831',tuile='C4553A',ardoise='5B6478',chaume='D8B25E',
 rouge='D8322F',bordeaux='8E2B34',orange='F28A2B',jaune='FFCB3D',dore='F0B53A',vert='3F9B57',vertf='2C6E49',vertc='8CC26A',olive='7D8450',kaki='A3956A',turq='2FA39A',bleu='2E6FC4',marine='22305E',ciel='7FC4E8',violet='7A4FA8',lilas='B79AD6',sable='E8CF97',sable2='D9BB7C',neige='F4F8FF',terre='8A6242',herbe='7DB65A',herbe2='6CA44C',
 metal='AEB6C2',acier='76808F',fer='4C5563',bronze='9C7A3C',cuivre='C9743F',verre='A9D8EA',vitre='4C5A73',eau='2C8FB0',ecume='D9F2F5',glace='B5DDEC',os='F1EAD8',feu='FF8A1F',feu2='FFD23B',lumiere='FFE48A',cire='FBF3DC',trou='1C1418',mur1='E8B45A',mur2='D98C5F',mur3='EAD9B5',mur4='B9CBB5')
RUG=dict(metal=.3,acier=.35,fer=.45,bronze=.35,cuivre=.35,dore=.35,argente=.3,eau=.12,verre=.1,vitre=.4,noir=.25,neige=.8)
EM=dict(feu=.7,feu2=.9,lumiere=1.0,blanc=.06)
def lin(h):return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)
def mat(n):
    m=bpy.data.materials.get('B_'+n)
    if m:return m
    m=bpy.data.materials.new('B_'+n);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(PAL[n]);b.inputs['Roughness'].default_value=RUG.get(n,.7);m.diffuse_color=lin(PAL[n])
    if n in EM:b.inputs['Emission Color'].default_value=lin(PAL[n]);b.inputs['Emission Strength'].default_value=EM[n]
    return m
class Etat:pass
E=Etat()
def debut():E.v=[];E.f=[];E.fm=[];E.ms=[];E.g={};E.T=[Matrix()];E.grp=None
@contextmanager
def at(loc=(0,0,0),rot=(0,0,0),s=1):
    s=s if hasattr(s,'__len__') else(s,)*3
    E.T.append(E.T[-1]@Matrix.Translation(loc)@Euler([rad(a) for a in rot]).to_matrix().to_4x4()@Matrix.Diagonal((*s,1)));yield;E.T.pop()
@contextmanager
def os_(n):a=E.grp;E.grp=n;yield;E.grp=a
def poly(v,f,m):
    b=len(E.v);T=E.T[-1];E.v+=[T@V(p) for p in v];E.f+=[tuple(b+i for i in q) for q in f]
    if m not in E.ms:E.ms.append(m)
    E.fm+=[E.ms.index(m)]*len(f)
    if E.grp:E.g.setdefault(E.grp,[]).extend(range(b,b+len(v)))
def grille(R,S_,f):   # faces d'un tore ouvert R anneaux de S_ points
    return [(i*S_+j,i*S_+(j+1)%S_,(i+1)*S_+(j+1)%S_,(i+1)*S_+j) for i in range(R-1) for j in range(S_)]
def ell(c,r,m,rot=(0,0,0),seg=20):
    r=r if hasattr(r,'__len__') else(r,)*3;R=max(6,seg//2);v=[]
    with at(c,rot):
        for i in range(1,R):
            for j in range(seg):a=pi*i/R;t=2*pi*j/seg;v.append((r[0]*sin(a)*cos(t),r[1]*sin(a)*sin(t),r[2]*cos(a)))
        f=grille(R-1,seg,0);n=len(v);v+=[(0,0,r[2]),(0,0,-r[2])]
        for j in range(seg):k=(j+1)%seg;f+=[(n,k,j),(n+1,(R-2)*seg+j,(R-2)*seg+k)]
        poly(v,f,m)
def rev(p,m,loc=(0,0,0),rot=(0,0,0),seg=24,sy=1):
    v=[(r*cos(2*pi*j/seg),r*sy*sin(2*pi*j/seg),z) for r,z in p for j in range(seg)];L=len(p)
    with at(loc,rot):poly(v,grille(L,seg,0)+([] if p[0]==p[-1] else [tuple(range(seg)),tuple(range((L-1)*seg,L*seg))]),m)
def liss(p,k=5):   # profil adouci (Catmull-Rom)
    q=[p[0]]+list(p)+[p[-1]];o=[]
    for i in range(1,len(q)-2):
        for j in range(k):
            t=j/k;o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(*q[i-1:i+3])))
    return [(max(.002,r),z) for r,z in o+[p[-1]]]
def cyl(c,r,h,m,rot=(0,0,0),seg=24,r2=None,b=None):   # base en c, axe Z
    r2=r if r2 is None else r2;b=min(.02,h*.2,r*.3) if b is None else b
    rev([(max(r-b,.001),0),(r,b),(r2,h-b),(max(r2-b,.001),h)],m,c,rot,seg)
def tub(pts,r,m,r2=None,seg=10,rond=True):
    pts=[V(p) for p in pts];n=len(pts);r2=r if r2 is None else r2;v=[];u=None
    for i,p in enumerate(pts):
        t=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized()
        if u is None:u=t.orthogonal().normalized()
        u=(u-t*u.dot(t)).normalized();w=t.cross(u);q=r+(r2-r)*i/(n-1);v+=[p+(u*cos(2*pi*j/seg)+w*sin(2*pi*j/seg))*q for j in range(seg)]
    poly(v,grille(n,seg,0)+[tuple(range(seg)),tuple(range((n-1)*seg,n*seg))],m)
    if rond:ell(pts[0],r,m,seg=seg);ell(pts[-1],r2,m,seg=seg)
def _bm(v,f,bev,m,seg=2):
    d=bmesh.new();q=[d.verts.new(p) for p in v];[d.faces.new([q[i] for i in g]) for g in f];d.normal_update()
    if bev:bmesh.ops.bevel(d,geom=[e for e in d.edges if e.calc_face_angle(0)>.5],offset=bev,segments=seg,affect='EDGES',profile=.5)
    d.verts.index_update();poly([p.co.copy() for p in d.verts],[tuple(p.index for p in g.verts) for g in d.faces],m);d.free()
def box(c,s,m,bev=None,rot=(0,0,0)):
    E.k=(getattr(E,'k',0)+1)%7;x,y,z=(a/2*(1-.0009*E.k)-.0002*E.k*(a>.1) for a in s)   # évite les faces confondues
    bev=min(.03,min(s)*.2) if bev is None else bev
    with at(c,rot):_bm([(i*x,j*y,l*z) for i in(-1,1) for j in(-1,1) for l in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],bev,m)
def pri(p,e,m,c=(0,0,0),rot=(0,0,0),bev=0):   # contour (x,z) épaissi selon Y
    n=len(p)
    with at(c,rot):_bm([(x,-e/2,z) for x,z in p]+[(x,e/2,z) for x,z in p],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],bev,m)
def tore(c,R,r,m,rot=(0,0,0),seg=28,s2=10,a0=0,a1=360):
    n=seg;plein=a1-a0>=360
    with at(c,rot):
        pts=[(R*cos(rad(a0+(a1-a0)*i/n)),R*sin(rad(a0+(a1-a0)*i/n)),0) for i in range(n+(0 if plein else 1))]
        if not plein:return tub(pts,r,m,seg=s2)
        v=[((R+r*cos(2*pi*j/s2))*cos(2*pi*i/n),(R+r*cos(2*pi*j/s2))*sin(2*pi*i/n),r*sin(2*pi*j/s2)) for i in range(n) for j in range(s2)]
        poly(v,[(i*s2+j,i*s2+(j+1)%s2,(i+1)%n*s2+(j+1)%s2,(i+1)%n*s2+j) for i in range(n) for j in range(s2)],m)
def txt(t,c,h,m,e=.04,rot=(0,0,0)):
    cu=bpy.data.curves.new('t','FONT');cu.body=t;cu.size=h;cu.extrude=e/2;cu.align_x='CENTER';cu.align_y='CENTER';o=bpy.data.objects.new('t',cu);d=o.to_mesh()
    with at(c,rot):
        with at(rot=(90,0,0)):poly([p.co.copy() for p in d.vertices],[tuple(p.vertices) for p in d.polygons],m)
    o.to_mesh_clear();bpy.data.objects.remove(o);bpy.data.curves.remove(cu)
def finir(nom):
    d=bpy.data.meshes.new(nom);d.from_pydata(E.v,[],E.f)
    for m in E.ms:d.materials.append(mat(m))
    d.polygons.foreach_set('material_index',E.fm);b=bmesh.new();b.from_mesh(d);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(d);b.free()
    d.shade_smooth();d.set_sharp_from_angle(angle=rad(40));d.update();o=bpy.data.objects.new(nom,d)
    for g,i in E.g.items():o.vertex_groups.new(name=g).add(i,1,'REPLACE')
    return o
def squelette(nom,os):   # tous les os pointent vers +Y : axes locaux = axes du monde
    a=bpy.data.armatures.new(nom);r=bpy.data.objects.new(nom,a);bpy.context.scene.collection.objects.link(r);bpy.context.view_layer.objects.active=r
    bpy.ops.object.mode_set(mode='EDIT');L=.12
    for n,(p,h) in os.items():b=a.edit_bones.new(n);b.head=h;b.tail=V(h)+V((0,L,0));b.roll=0;b.parent=a.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT');bpy.context.scene.collection.objects.unlink(r);a.display_type='STICK'
    for b in r.pose.bones:b.rotation_mode='XYZ'
    return r
def lier(o,r):o.parent=r;m=o.modifiers.new('Squelette','ARMATURE');m.object=r
CAT={}
def A(cat,nom):
    def d(f):CAT.setdefault(cat,[]).append((nom,f));return f
    return d
