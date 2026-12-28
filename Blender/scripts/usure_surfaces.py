# Casse les aplats des grandes surfaces du Vasa : bruit procédural à trois échelles
# (grandes plages, variation moyenne, grain fin), en mètres, selon la matière.
#   blender -b scene.blend -P usure_surfaces.py -- sortie.blend
# Interrupteur : Propriétés > Scène > Propriétés personnalisées > « Usure des surfaces ».
# Décoché, les couleurs et la rugosité d'origine reviennent exactement.
import bpy,sys,random
PROP='Usure des surfaces';GROUPE='Usure 3 échelles';ATTR='piece'

# Matière : tailles (m) grand, moyen, fin · étirement dans le sens du fil · forces grand, moyen, fin
#           teintes claire et sombre (multiplicateurs linéaires) · couleur d'usure, quantité · variation de rugosité
def mt(g,m,f,fil,fg,fm,ff,clair,sombre,use,qu,ru):return dict(g=g,m=m,f=f,fil=fil,fg=fg,fm=fm,ff=ff,clair=clair,sombre=sombre,use=use,qu=qu,ru=ru)
def bois(g,m,f,axe,use='B9A58A',qu=.35,k=1):
    fil=[1,1,1]
    if axe:fil['XYZ'.index(axe)]=9
    return mt(g,m,f,fil,.50*k,.55*k,.38*k,(1.32,1.27,1.18),(.56,.52,.50),use,qu,.10)
def pierre(g,m,f,qu=.40):return mt(g,m,f,(1,1,1),.50,.38,.22,(1.22,1.21,1.18),(.60,.60,.60),'7F8468',qu,.06)
def enduit(g,m,f):return mt(g,m,f,(1,1,1.8),.55,.42,.25,(1.18,1.17,1.15),(.66,.62,.58),'A8977C',.40,.06)
def peinture(g,m,f,use='8A5230',qu=.40):return mt(g,m,f,(1,1,1),.50,.40,.28,(1.30,1.36,1.36),(.62,.58,.58),use,qu,.12)
def toile(g,m,f,use='C6AE80',qu=.35):return mt(g,m,f,(1,1,1.6),.45,.38,.30,(1.10,1.10,1.10),(.74,.70,.62),use,qu,.05)
def tissu(g,m,f,use,qu=.35):return mt(g,m,f,(1,1,1),.50,.42,.40,(1.35,1.33,1.30),(.62,.60,.62),use,qu,.05)
EAU=mt(22,5,.7,(2.2,1,1),.80,.55,.28,(1.35,1.24,1.18),(.58,.70,.76),'6FB4C6',.22,.05)
MURS={k:enduit(5,1.1,.14) for k in('mur1','mur2','mur3','mur4')}
PONT={k:bois(4,.5,.024,'Y','C9BBA0',.40) for k in('pont','pont2')}
# Objet -> matériau -> réglage. Personnages, Coucou, dorures, cordages, drapeaux et petits objets restent intacts.
REGLAGES={
 'Studio':{'fond':mt(6,1.6,.07,(1,1,1),.34,.22,.16,(1.30,1.28,1.24),(.66,.66,.70),'3B3790',0,.05)},
 'Plateforme':{'plate':mt(1.2,.30,.018,(1,1,1),.34,.32,.24,(1.35,1.33,1.28),(.62,.62,.66),'8C88B8',.18,.10)},
 'Coque':{'coque':bois(5,.8,.045,'X',k=.9),'coque2':bois(5,.8,.045,'X',k=.9),'sombre':bois(5,.8,.045,'X','6E5440',.25),'peint':peinture(4,.6,.04)},
 'Pont':{k:bois(3.5,.45,.03,'X','C9BBA0',.35) for k in('pont','pont2')},
 'Greement':{'sombre':bois(3,.5,.03,'Z','6E5440',.25),'peint':peinture(2.5,.5,.035),'voile':toile(2,.5,.05)},
 'Voile':{k:toile(3.2,.9,.06) for k in('voile','voile2')},
 'Mer':{'eau':EAU},
 'Ville':{**MURS,'ardoise':mt(3,.6,.10,(1,1,1),.50,.50,.35,(1.35,1.34,1.30),(.58,.58,.60),'7E8470',.40,.08),'vertp':mt(3,.8,.12,(1,1,2.5),.50,.45,.25,(1.28,1.24,1.22),(.55,.60,.60),'7CBFA4',.45,.10),
  'foret':mt(9,2.5,.45,(1,1,1),.60,.50,.35,(1.32,1.24,1.02),(.52,.62,.55),'8FA35E',.35,0),'quai':pierre(9,1.5,.14)},
 'Quai':{'quai':pierre(6,.75,.035),'quai2':pierre(6,.75,.035),'pont':bois(2,.4,.024,'Y')},
 'Jetee':{'quai':pierre(5,.8,.05)},
 'PontDecor':{**PONT,'coque':bois(3.5,.6,.035,'X'),'sombre':bois(3,.5,.03,'Z','6E5440',.25),'peint':peinture(3,.55,.03)},
 'Salle':{**{k:bois(4,.5,.024,'Y','C9A878',.35) for k in('pont','pont2')},**{k:bois(3.5,.55,.028,'Z','9A6A45',.25) for k in('lambris','lambris2')},
  'nappe':tissu(2,.45,.02,'4C658C',.30),'tapis':tissu(1.5,.35,.018,'A65B58',.35)},
}
def lin(h):return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)

def groupe(nom=GROUPE,objets=False,repos=False):   # objets : variante de la bibliothèque (bibliotheque/usure_bibliotheque.py) · repos : variante de Coucou, calée sur sa pose de repos (coucou_matieres.py)
    g=bpy.data.node_groups.new(nom,'ShaderNodeTree');N=g.nodes;L=g.links.new;I=g.interface
    def ent(n,t,d,mn=None,mx=None):
        s=I.new_socket(n,in_out='INPUT',socket_type='NodeSocket'+t);s.default_value=d
        if mn is not None:s.min_value=mn
        if mx is not None:s.max_value=mx
    ent('Couleur','Color',(.5,.5,.5,1));ent('Rugosité','Float',.7,0,1)
    for n in('Grand (m)','Moyen (m)','Fin (m)'):ent(n,'Float',1,.001)
    ent('Sens du fil','Vector',(1,1,1))
    for n in('Force grand','Force moyen','Force fin'):ent(n,'Float',.4,0,1)
    ent('Teinte claire','Vector',(1.2,1.2,1.2));ent('Teinte sombre','Vector',(.6,.6,.6))
    ent("Couleur d'usure",'Color',(.5,.4,.3,1));ent("Quantité d'usure",'Float',.3,0,1);ent('Variation de rugosité','Float',.08,0,1)
    if objets and not repos:ent('Calé sur le monde','Float',0,0,1)
    I.new_socket('Couleur',in_out='OUTPUT',socket_type='NodeSocketColor');I.new_socket('Rugosité',in_out='OUTPUT',socket_type='NodeSocketFloat')
    E=N.new('NodeGroupInput');O=N.new('NodeGroupOutput');e=E.outputs
    def lie(n,i,v):
        if isinstance(v,bpy.types.NodeSocket):L(v,n.inputs[i])
        else:n.inputs[i].default_value=v
    def M(op,a,b=0,c=0,cl=False):
        n=N.new('ShaderNodeMath');n.operation=op;n.use_clamp=cl
        for i,v in enumerate((a,b,c)):lie(n,i,v)
        return n.outputs[0]
    def VM(op,a,b):n=N.new('ShaderNodeVectorMath');n.operation=op;lie(n,0,a);lie(n,1,b);return n.outputs[0]
    def mel(f,a,b,borne=False):
        n=N.new('ShaderNodeMix');n.data_type='RGBA';n.clamp_result=borne;ii=[s for s in n.inputs if s.enabled]
        for s,v in zip(ii,(f,a,b)):
            if isinstance(v,bpy.types.NodeSocket):L(v,s)
            else:s.default_value=v
        return next(s for s in n.outputs if s.enabled)
    def bruit(v,taille,detail):  # ramené à environ -1..1
        n=N.new('ShaderNodeTexNoise');n.noise_dimensions='3D';L(v,n.inputs['Vector']);L(M('DIVIDE',1,taille),n.inputs['Scale']);n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.55
        r=N.new('ShaderNodeMapRange');r.clamp=True;L(n.outputs[0],r.inputs[0])
        for i,x in((1,.28),(2,.72),(3,-1),(4,1)):r.inputs[i].default_value=x
        return r.outputs[0]
    if repos:tc=N.new('ShaderNodeAttribute');tc.attribute_type='GEOMETRY';tc.attribute_name='repos';tc=tc.outputs['Vector']   # position avant l'armature : les taches suivent chaque membre
    else:tc=N.new('ShaderNodeTexCoord').outputs['Object']  # suit l'objet : rien ne glisse quand le navire bouge
    a=N.new('ShaderNodeAttribute');a.attribute_type='GEOMETRY';a.attribute_name=ATTR
    cb=N.new('ShaderNodeCombineXYZ')
    for i,k in enumerate((53.1,97.3,131.7)):L(M('MULTIPLY',a.outputs['Fac'],k),cb.inputs[i])
    if objets and repos:
        f=N.new('ShaderNodeAttribute');f.attribute_type='GEOMETRY';f.attribute_name='fil';d=VM('NORMALIZE',f.outputs['Vector'],(0,0,0))
    elif objets:
        md=e['Calé sur le monde'];inv=M('SUBTRACT',1,md)
        def choix(x,y):  # x si attaché à l'objet, y si calé sur le monde
            u=N.new('ShaderNodeVectorMath');u.operation='SCALE';L(x,u.inputs[0]);L(inv,u.inputs['Scale']);v=N.new('ShaderNodeVectorMath');v.operation='SCALE';L(y,v.inputs[0]);L(md,v.inputs['Scale']);return VM('ADD',u.outputs[0],v.outputs[0])
        al=N.new('ShaderNodeCombineXYZ');hz=N.new('ShaderNodeObjectInfo').outputs['Random']
        for i,k in enumerate((61.7,83.9,45.3)):L(M('MULTIPLY',hz,k),al.inputs[i])
        tc=choix(VM('ADD',tc,al.outputs[0]),N.new('ShaderNodeNewGeometry').outputs['Position'])  # deux exemplaires du même objet ne se ressemblent pas
        f=N.new('ShaderNodeAttribute');f.attribute_type='GEOMETRY';f.attribute_name='fil'
        t=N.new('ShaderNodeVectorTransform');t.vector_type='VECTOR';t.convert_from='OBJECT';t.convert_to='WORLD';L(f.outputs['Vector'],t.inputs[0])
        d=VM('NORMALIZE',choix(f.outputs['Vector'],t.outputs[0]),(0,0,0))
    if objets:
        dot=N.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';L(tc,dot.inputs[0]);L(d,dot.inputs[1])
        x=N.new('ShaderNodeSeparateXYZ');L(e['Sens du fil'],x.inputs[0]);k=M('MULTIPLY',dot.outputs['Value'],M('SUBTRACT',1,M('DIVIDE',1,x.outputs[0])))
        q=N.new('ShaderNodeVectorMath');q.operation='SCALE';L(d,q.inputs[0]);L(k,q.inputs['Scale']);et=VM('SUBTRACT',tc,q.outputs[0])
    else:et=VM('DIVIDE',tc,e['Sens du fil'])
    pf=VM('ADD',et,cb.outputs[0])  # chaque planche, pierre ou maison a son propre dessin
    G=bruit(tc,e['Grand (m)'],2);Y=bruit(pf,e['Moyen (m)'],2);F=bruit(pf,e['Fin (m)'],2)
    t=M('ADD',M('ADD',M('MULTIPLY',G,e['Force grand']),M('MULTIPLY',Y,e['Force moyen'])),M('MULTIPLY',F,e['Force fin']))
    c=mel(M('MAXIMUM',t,0,cl=True),e['Couleur'],VM('MULTIPLY',e['Couleur'],e['Teinte claire']),True)
    c=mel(M('MAXIMUM',M('MULTIPLY',t,-1),0,cl=True),c,VM('MULTIPLY',e['Couleur'],e['Teinte sombre']),True)
    w=N.new('ShaderNodeMapRange');w.interpolation_type='SMOOTHSTEP';w.clamp=True
    L(M('ADD',M('ADD',M('MULTIPLY',Y,.65),M('MULTIPLY',G,.40)),M('MULTIPLY',F,.25)),w.inputs[0]);w.inputs[1].default_value=.25;w.inputs[2].default_value=.85
    wq=M('MULTIPLY',w.outputs[0],e["Quantité d'usure"]);c=mel(wq,c,e["Couleur d'usure"],True)
    s=N.new('ShaderNodeAttribute');s.attribute_type='VIEW_LAYER';s.attribute_name=PROP;s.label='Interrupteur';on=s.outputs['Fac']
    if objets:on=M('ADD',on,M('SUBTRACT',1,s.outputs['Alpha']),cl=True)  # case absente de la scène : usure visible
    L(mel(on,e['Couleur'],c),O.inputs[0])
    dr=M('MULTIPLY',M('ADD',M('MULTIPLY',G,.6),M('MULTIPLY',Y,.4)),e['Variation de rugosité'])
    L(M('ADD',e['Rugosité'],M('MULTIPLY',on,dr),cl=True),O.inputs[1])
    for i,n in enumerate(N):n.location=(220*(i//5),-190*(i%5))
    return g

def pieces(o):  # un nombre aléatoire par pièce (planche, pierre, maison), rangé dans le maillage
    d=o.data;nom=o.name.split('.')[0]
    if nom=='Coque':cle=[(i//1920,i%30) for i in range(len(d.polygons))]   # une rangée de bordé = une pièce
    elif nom=='Pont':cle=[i%8 for i in range(len(d.polygons))]
    else:
        P=list(range(len(d.vertices)))
        def r(x):
            while P[x]!=x:P[x]=P[P[x]];x=P[x]
            return x
        for q in d.polygons:
            v=q.vertices;a=r(v[0])
            for w in v[1:]:
                b=r(w)
                if a!=b:P[b]=a
        cle=[r(q.vertices[0]) for q in d.polygons]
    rng=random.Random(1628);T={k:rng.random() for k in sorted(set(cle))}
    if ATTR in d.attributes:d.attributes.remove(d.attributes[ATTR])
    d.attributes.new(ATTR,'FLOAT','FACE').data.foreach_set('value',[T[k] for k in cle])

def courbes(nt):
    ad=nt.animation_data
    return [f for l in ad.action.layers for s in l.strips for c in s.channelbags for f in c.fcurves] if ad and ad.action else []

def habiller(o,slot,r,g):
    m=slot.material.copy();m.name=f'{slot.material.name} · {o.name}';nt=m.node_tree
    b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED');n=nt.nodes.new('ShaderNodeGroup');n.node_tree=g;n.name=n.label='Usure';n.width=230;n.location=(b.location.x-300,b.location.y);i=n.inputs
    i['Couleur'].default_value=b.inputs['Base Color'].default_value;i['Rugosité'].default_value=b.inputs['Roughness'].default_value
    for k,q in(('Grand (m)','g'),('Moyen (m)','m'),('Fin (m)','f'),('Sens du fil','fil'),('Force grand','fg'),('Force moyen','fm'),('Force fin','ff'),('Teinte claire','clair'),('Teinte sombre','sombre'),("Quantité d'usure",'qu'),('Variation de rugosité','ru')):i[k].default_value=r[q]
    i["Couleur d'usure"].default_value=lin(r['use'])
    if courbes(nt):   # couleur animée (fond du studio) : l'animation passe par l'entrée du groupe
        nt.animation_data.action=nt.animation_data.action.copy()
        for f in courbes(nt):
            if f.data_path==f'nodes["{b.name}"].inputs[0].default_value':f.data_path='nodes["Usure"].inputs[0].default_value'
    nt.links.new(n.outputs[0],b.inputs['Base Color']);nt.links.new(n.outputs[1],b.inputs['Roughness']);slot.material=m

def appliquer(S):
    if GROUPE in bpy.data.node_groups:print('Déjà appliqué, rien à faire.');return 0
    g=groupe();S[PROP]=True;S.id_properties_ui(PROP).update(description='Bruit à trois échelles sur les grandes surfaces. Décocher pour revoir les aplats.');k=0
    for o in list(S.objects):
        r=REGLAGES.get(o.name.split('.')[0])
        if o.type!='MESH' or not r:continue
        if any(abs(x-1)>1e-3 for x in o.matrix_world.to_scale()):print('Attention, échelle différente de 1 :',o.name)
        faits=0
        for s in o.material_slots:
            if s.material and s.material.name in r:habiller(o,s,r[s.material.name],g);faits+=1
        if faits:pieces(o);k+=faits
    print(f'Usure : {k} matériaux');return k

if __name__=='__main__':
    n=appliquer(bpy.context.scene);a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if a and n:bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a[0]),compress=True)
