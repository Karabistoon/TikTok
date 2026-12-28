# Corrections de modèle de la bibliothèque : normales, faces nulles, contact au sol, joints des sols, arêtes adoucies.
#   blender -b mobilier.blend -P modeles_bibliotheque.py -- sortie.blend
# construire.py l'applique tout seul aux nouveaux objets, en dernier. Case de scène : « Arêtes adoucies » (absente = allumée).
# Seules les arêtes sont réversibles par la case. Le reste corrige des défauts et ne change pas la forme.
import bpy,bmesh,sys,os
from math import radians
PROP='Arêtes adoucies';MOD='Arêtes adoucies'
ANGLE=70          # degrés : au-dessus, l'arête est vive ; les chanfreins déjà modelés (45°) ne bougent pas
LARGEUR=.012      # largeur du chanfrein, en part de la plus grande dimension
MAXI=.02          # et jamais plus de 2 cm
FLOTTENT=('Crâne','Poisson','Poulet rôti',"Pièce d'or",'Médaille','Mégaphone','Parchemin','Journal','Boussole','Clé')
JOINTS={'Sol en parquet':('B_joint bois',(.035,.018,.010,1),-.03),'Sol en damier':('B_joint marbre',(.10,.095,.085,1),-.03)}   # sous les lames, on voyait le vide
SANS=('Barbelés','Clôture grillagée','Blé',"Touffe d'herbe",'Sol en herbe','Flamme','Éclair')   # trop fins : le chanfrein les mangerait
def _ilots(b):
    vu=set()
    for f in b.faces:
        if f in vu:continue
        P=[f];I=[];vu.add(f)
        while P:
            g=P.pop();I.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in vu:vu.add(h);P.append(h)
        yield I
def corriger(o,nom):
    """Rend (pièces retournées, faces nulles, descente en mm, joint ajouté)."""
    d=o.data;b=bmesh.new();b.from_mesh(d);inv=[]
    for I in _ilots(b):
        if any(len(e.link_faces)==1 for f in I for e in f.edges):continue
        if sum(f.calc_area()*f.normal.dot(f.calc_center_median()) for f in I)<-1e-7 and sum(f.calc_area()*f.normal.dot(f.calc_center_median()-I[0].calc_center_median()) for f in I)<0:inv+=I
    n=len(inv)
    if inv:bmesh.ops.reverse_faces(b,faces=inv)
    nul=[f for f in b.faces if f.calc_area()<1e-10];bmesh.ops.delete(b,geom=nul,context='FACES_ONLY');z=0
    if nom in FLOTTENT:
        z=min(v.co.z for v in b.verts)
        for v in b.verts:v.co.z-=z
    j=nom in JOINTS and not any(m and m.name.startswith('B_joint') for m in d.materials)
    if j:
        t,c,h=JOINTS[nom];m=bpy.data.materials.get(t) or bpy.data.materials.new(t);m.use_nodes=True;p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=.95;m.diffuse_color=c
        d.materials.append(m);f=b.faces.new([b.verts.new(q) for q in((-2,-2,h),(2,-2,h),(2,2,h),(-2,2,h))]);f.material_index=len(d.materials)-1;f.smooth=True
    if inv or nul or z or j:b.to_mesh(d);d.update()
    b.free();return n,len(nul),round(1000*z,1),j
def vives(o):
    b=bmesh.new();b.from_mesh(o.data);t=max(o.dimensions) or 1;n=sum(e.calc_length()>.03*t and e.calc_face_angle(0)>radians(ANGLE) for e in b.edges if len(e.link_faces)==2);b.free();return n
def adoucir(o,nom):
    if nom in SANS or MOD in o.modifiers or any(m.type=='ARMATURE' for m in o.modifiers) or not vives(o):return False
    m=o.modifiers.new(MOD,'BEVEL');m.limit_method='ANGLE';m.angle_limit=radians(ANGLE);m.width=min(MAXI,LARGEUR*max(o.dimensions));m.segments=2;m.use_clamp_overlap=True;m.harden_normals=True
    for p in('show_render','show_viewport'):piloter(m,p)
    return True
def piloter(m,p):   # suit la case de la scène où l'objet est posé, sans y attacher celle du fichier d'origine
    d=m.driver_add(p).driver;d.type='AVERAGE';v=d.variables.new();v.type='CONTEXT_PROP';t=v.targets[0];t.context_property='ACTIVE_SCENE';t.data_path='["%s"]'%PROP;t.use_fallback_value=True;t.fallback_value=1
def habiller(o,nom):
    if o.type!='MESH' or not len(o.data.polygons):return None
    bpy.context.view_layer.update();r=corriger(o,nom);return(*r,adoucir(o,nom))
def case(S):S[PROP]=True;S.id_properties_ui(PROP).update(description='Petit chanfrein sur les arêtes vives, pour accrocher la lumière. Décocher pour revoir les arêtes coupantes.')
if __name__=='__main__':
    s=os.path.abspath(sys.argv[sys.argv.index('--')+1]);T=[]
    for c in bpy.data.collections:
        if c.asset_data:
            for o in c.objects:
                r=habiller(o,c.name)
                if r and any(r):T.append((c.name,*r))
    print('##',os.path.basename(bpy.data.filepath),'corrigés :',[t[:5] for t in T if any(t[1:5])],'| arêtes adoucies sur',sum(t[5] for t in T),'objets');case(bpy.context.scene)
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=s,compress=True,relative_remap=False)
