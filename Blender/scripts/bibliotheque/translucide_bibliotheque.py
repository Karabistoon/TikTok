# Lumière qui traverse la peau, les feuilles, les pétales, la cire et les tissus fins (subsurface scattering).
#   blender -b mobilier.blend -P translucide_bibliotheque.py -- sortie.blend
# construire.py l'applique tout seul aux nouveaux objets. À passer après brillance_bibliotheque.py : la classe se lit dans le nom de la matière.
import bpy,os,sys
PROP='Lumière traversante';SUF=' translucide'
# classe : part de lumière qui entre dans la matière, distance parcourue (m), portée du rouge, du vert et du bleu
MATIERES={
 'peau':(.70,.060,(1,.36,.20)),        # rougit au bord de l'ombre
 'muqueuse':(.60,.030,(1,.30,.22)),    # lèvres
 'corne':(.50,.030,(1,.70,.40)),       # bec, cornes, sabots
 'cire':(.90,.060,(1,.62,.35)),
 'feuillage':(.75,.060,(.50,1,.18)),   # jaunit à contre-jour
 'herbe':(.75,.040,(.50,1,.18)),
 'pétale':(.80,.060,(1,.80,.65)),
 'toile':(.70,.060,(1,.90,.72)),       # voiles, tentes, ballons, parasols
 'coton':(.70,.040,(1,.92,.80)),'laine':(.60,.030,(1,.90,.78))}
EPAIS=("Sac d'or",'Sacs de sable','Dirigeable','Biplan','Camion militaire','Lettre scellée','Panier de pommes','Poulet rôti')   # toile bourrée ou tendue sur du plein, cire opaque
VOILAGES={'coton':('Lit à baldaquin',),'laine':('Drapeau','Bannière')}   # coton et laine : fins ici seulement, un vêtement porté ne laisse rien passer
def classe(m):return m.name.split(' brillance ')[1] if m and ' brillance ' in m.name else ''
def _groupe():
    g=bpy.data.node_groups.get(PROP)
    if g:return g
    g=bpy.data.node_groups.new(PROP,'ShaderNodeTree');i=g.interface.new_socket('Part',in_out='INPUT',socket_type='NodeSocketFloat');i.min_value=0;i.max_value=1;g.interface.new_socket('Part',in_out='OUTPUT',socket_type='NodeSocketFloat');N=g.nodes.new;J=g.links.new
    e=N('NodeGroupInput');s=N('NodeGroupOutput');a=N('ShaderNodeAttribute');a.attribute_type='VIEW_LAYER';a.attribute_name=PROP;a.label='Interrupteur'
    v=N('ShaderNodeMath');v.operation='SUBTRACT';v.inputs[0].default_value=1;J(a.outputs['Alpha'],v.inputs[1]);o=N('ShaderNodeMath');o.operation='ADD';o.use_clamp=True;J(a.outputs['Fac'],o.inputs[0]);J(v.outputs[0],o.inputs[1])   # case absente : effet visible
    p=N('ShaderNodeMath');p.operation='MULTIPLY';J(o.outputs[0],p.inputs[0]);J(e.outputs[0],p.inputs[1]);J(p.outputs[0],s.inputs[0])
    for k,n in enumerate((a,v,o,e,p,s)):n.location=(200*k,-150*(n==e))
    return g
def habiller(o,nom,cat=''):
    if o.type!='MESH' or nom in EPAIS or nom.startswith(('Sol ','Colline')):return 0
    n=0
    for i,m in enumerate(o.data.materials):
        c=classe(m);k=next((k for k in MATIERES if c.split(' ')[0]==k),None)
        if not k or m.name.endswith(SUF) or k=='toile' and cat=='Personnages' or k in VOILAGES and not nom.startswith(VOILAGES[k]):continue
        x=bpy.data.materials.get(m.name+SUF)
        if not x:
            x=m.copy();x.name=m.name+SUF;t=x.node_tree;b=next(z for z in t.nodes if z.type=='BSDF_PRINCIPLED');f,d,r=MATIERES[k];g=t.nodes.new('ShaderNodeGroup');g.node_tree=_groupe();g.name=g.label=PROP;g.inputs[0].default_value=f;g.location=(b.location.x-260,b.location.y-420)
            t.links.new(g.outputs[0],b.inputs['Subsurface Weight']);b.inputs['Subsurface Scale'].default_value=d;b.inputs['Subsurface Radius'].default_value=r
            x.use_thickness_from_shadow=True   # épaisseur lue dans l'ombre : juste pour un voile comme pour une tête, proche de Cycles
        o.data.materials[i]=x;n+=1
    return n
def case(S):S[PROP]=True;S.id_properties_ui(PROP).update(description='Lumière qui traverse la peau, les feuilles, les pétales, la cire et les tissus fins. Décocher pour revoir les matières opaques.')
if __name__=='__main__':
    s=os.path.abspath(sys.argv[sys.argv.index('--')+1]);T=[]
    for c in bpy.data.collections:
        if c.asset_data and sum(habiller(o,c.name,os.path.basename(bpy.data.filepath).split('.')[0].capitalize()) for o in c.objects):T.append(c.name)
    print('##',os.path.basename(bpy.data.filepath),len(T),'objets,',sum(m.name.endswith(SUF) for m in bpy.data.materials),'matières')
    if T:case(bpy.context.scene);bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=s,compress=True,relative_remap=False)
