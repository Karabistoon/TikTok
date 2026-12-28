# Usure, relief et brillance de Coucou, comme sur la bibliothèque : mêmes matières, mêmes cartes, mêmes cases de scène.
#   blender -b coucou.blend -P coucou_matieres.py -- sortie.blend
# coucou.py l'applique tout seul avant d'enregistrer. Cases : « Usure des surfaces », « Relief des matières », « Brillance des matières ».
# - L'usure est calée sur la pose de repos (attribut « repos ») : les taches suivent les ailes, la tête et la maison qui tourne.
# - Elle est la même dans toutes les scènes : c'est toujours le même Coucou.
# - Sans relief : yeux, pupilles, bec, joues, huppe, cadran, aiguilles et chiffres. Yeux, pupilles et chiffres n'ont pas d'usure non plus.
import bpy,sys,os
import numpy as np
ICI=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[ICI,os.path.join(ICI,'bibliotheque')]
from usure_surfaces import groupe,lin,ATTR
import usure_bibliotheque as U,relief_bibliotheque as R,relief_textures,brillance_bibliotheque as B,translucide_bibliotheque as T
GROUPE='Usure 3 échelles (pose de repos)';REPOS='repos'
# Usure : tailles grand, moyen, fin (m), étirement du fil, forces g m f, teintes claire et sombre, couleur d'usure, quantité, rugosité
USURE=dict(
 bois=(.70,.12,.014,9,.44,.50,.34,(1.32,1.27,1.18),(.58,.54,.52),'B9A58A',.30,.10),
 peint=(.55,.10,.012,3,.42,.38,.26,(1.26,1.28,1.28),(.64,.62,.62),'8A6A50',.34,.12),
 laiton=(.40,.07,.010,1,.42,.42,.26,(1.20,1.18,1.12),(.62,.62,.58),'7E8A5E',.34,.16),
 email=(.35,.08,.010,1,.30,.26,.14,(1.02,1.02,1.02),(.86,.83,.74),'C9AE78',.22,.08),
 plumes=(.30,.07,.012,1,.40,.36,.26,(1.06,1.55,1.18),(.74,.62,.70),None,0,.06),   # le rose garde sa teinte : seule la clarté bouge
 corne=(.25,.06,.010,1,.24,.16,.08,(1.08,1.10,1.15),(.78,.72,.64),None,0,.05))
PEAU={'bois':'bois','bois2':'bois','toit':'peint','laiton':'laiton','cadran':'email','plume':'plumes','plume2':'plumes','becj':'corne'}
# Relief : motif de la bibliothèque et force. Plumes et écailles sont réservées à Coucou.
BOIS=('bois',1);PEINT=('bois',.6);LAITON=('metal',1.4);PLUMES=('plumes',.75);ECAILLES=('ecailles',.35)
def relief(mat,os_,aire):
    if mat in('bois','bois2'):return BOIS if aire>.03 else None
    if mat=='toit':return PEINT if aire>.05 else None          # toit et volets ; pas les feuilles sculptées
    if mat=='laiton':return LAITON if aire>.02 else None
    if mat in('plume','plume2'):return PLUMES if aire>.035 else None   # ni aiguilles, ni joues, ni huppe
    if mat=='becj':return ECAILLES if os_.startswith('patte') else None
# Brillance : matières de brillance_bibliotheque.py. Les cartes vont où on touche : bois, laiton, cadran.
MATIERE={'bois':'bois ciré','bois2':'bois ciré','toit':'peinture','laiton':'laiton','cadran':'céramique','encre':'laque','plume':'plumage','plume2':'plumage','becj':'corne','Blanc':'oeil','Noir':'oeil','rouge':'muqueuse'}
def matiere(c,os_,aire,zmax):
    if os_ in('aigH','aigM') and c.startswith('plume'):return'laque'     # aiguilles émaillées
    if c=='becj' and os_.startswith('patte'):return'cuir'                # écailles des pattes, moins lisses que le bec
    return MATIERE.get(c)
def polir(o,dossier):n=B.poser(o,'Coucou',matiere,lambda m:B.MATIERES[m][2] if m in('bois ciré','laiton','céramique','peinture') else None,dossier);return n+T.habiller(o,'Coucou')   # puis la lumière qui traverse le bec, les pattes et la langue
def _usure(m,q):
    g=bpy.data.node_groups.get(GROUPE) or groupe(GROUPE,True,True);nt=m.node_tree;b=next(k for k in nt.nodes if k.type=='BSDF_PRINCIPLED');n=nt.nodes.new('ShaderNodeGroup');n.node_tree=g;n.name=n.label='Usure';n.width=230;n.location=(b.location.x-300,b.location.y);i=n.inputs;i['Couleur'].default_value=b.inputs['Base Color'].default_value;i['Rugosité'].default_value=b.inputs['Roughness'].default_value
    for k,v in(('Grand (m)',q[0]),('Moyen (m)',q[1]),('Fin (m)',q[2]),('Sens du fil',(q[3],1,1)),('Force grand',q[4]),('Force moyen',q[5]),('Force fin',q[6]),('Teinte claire',q[7]),('Teinte sombre',q[8]),("Quantité d'usure",q[10]),('Variation de rugosité',q[11])):i[k].default_value=v
    if q[9]:i["Couleur d'usure"].default_value=lin(q[9])
    nt.links.new(n.outputs[0],b.inputs['Base Color']);nt.links.new(n.outputs[1],b.inputs['Roughness'])
def _axe(P,o,a,ref):   # déroulé autour de l'axe a : angle (coupure à l'opposé de ref) et rayon
    r=R._n(ref-a*(ref@a));t=np.cross(a,r);q=P-o;return np.arctan2(q@t,q@r),np.hypot(q@t,q@r),q@a
def habiller(o,dossier):
    d=o.data
    if REPOS in d.attributes:print('Coucou est déjà habillé.');return 0
    noms=[m.name for m in d.materials];mi=R._lire(d.polygons,'material_index',1,np.int32);A=R._lire(d.polygons,'area',1);cle=R.ilots(d);aire=np.bincount(cle,A)[cle];vg=np.array([v.groups[0].group for v in d.vertices]);co=R._lire(d.vertices,'co',3).astype(float)
    lv=R._lire(d.loops,'vertex_index',1,np.int32);nb=R._lire(d.polygons,'loop_total',1,np.int32);deb=R._lire(d.polygons,'loop_start',1,np.int32);lf=np.repeat(np.arange(len(nb)),nb);os_=[g.name for g in o.vertex_groups];fos=vg[lv[deb]]
    # 1. un emplacement de matière par couple (couleur, relief)
    choix={};pris={};nouv=mi.copy()
    for c in np.unique(cle):
        f=np.nonzero(cle==c)[0];n=noms[mi[f[0]]]
        if n not in PEAU:continue
        r=relief(n,os_[fos[f[0]]],aire[f[0]]);nouv[f]=pris.setdefault((n,r),len(pris))+1000
    libre={}
    for (n,r),k in pris.items():
        s=noms.index(n)
        if s in libre:d.materials.append(None);s=len(d.materials)-1
        libre[s]=1;m=bpy.data.materials[n].copy();m.name=f'{n} usure Coucou'+('' if r else ' lisse');_usure(m,USURE[PEAU[n]])
        if r:m=R.variante(m,r,dossier);choix[s]=r
        d.materials[s]=m;nouv[nouv==k+1000]=s
    d.polygons.foreach_set('material_index',nouv)
    # 2. pièces, sens du fil, position de repos
    U.pieces(d);fil=R._lire(d.attributes['fil'].data,'vector',3);no=R._lire(d.polygons,'normal',3)
    corps=np.array([noms[k]=='bois' for k in mi]);fil[corps]=np.where(np.abs(no[corps][:,2:])>.8,(1,0,0),(0,0,1))   # maison et pignon : planches debout
    d.attributes['fil'].data.foreach_set('vector',fil.astype(np.float32).ravel());d.attributes.new(REPOS,'FLOAT_VECTOR','POINT').data.foreach_set('vector',co.astype(np.float32).ravel())
    # 3. UV « Relief » : la bibliothèque déroule bois et laiton ; plumes et écailles ont leur sens de pousse
    R.deplier(d,{s:c for s,c in choix.items() if c[0] not in('plumes','ecailles')},'Coucou');uv=R._lire(d.uv_layers[R.UV].uv,'vector',2).astype(float);Y=np.array((0,1.,0));Z=np.array((0,0,1.));ce=R._lire(d.polygons,'center',3).astype(float);w=lambda z:(z+np.pi)%(2*np.pi)-np.pi
    tete=None
    for s,c in choix.items():
        if c[0] not in('plumes','ecailles'):continue
        for k in sorted(np.unique(cle[nouv==s]),key=lambda k:-aire[cle==k][0]):
            F=cle==k;l=np.nonzero(F[lf])[0];P=co[lv[l]];C=ce[lf[l]];b=os_[fos[np.nonzero(F)[0][0]]];v=co[np.unique(lv[l])];o_=(v.max(0)+v.min(0))/2;rng=np.random.default_rng(int(k))
            if c[0]=='ecailles':   # pattes et doigts : plaques en travers, coupure derrière ou dessous
                e,q=np.linalg.eigh(np.cov((v-v.mean(0)).T));a=q[:,2]*np.sign(q[:,2]@np.array((.01,-.1,1)) or 1);ref=-Y if abs(a[2])>.7 else Z;t0,r0,_=_axe(C,o_,a,ref);t1,r1,h=_axe(P,o_,a,ref);t=t0+w(t1-t0);x=t*np.median(r1);y=h
            elif b.startswith('paup'):x=P[:,0];y=P[:,2]+.4*P[:,1]     # paupières : de face, vers les cils
            elif b in('tete','cou'):   # la tête : les plumes partent du bec vers l'arrière, coupure sous le menton
                if tete is None and b=='tete':tete=o_
                q0=tete if tete is not None and b=='tete' else o_;t0,_,_=_axe(C,q0,Y,Z);t1,r1,h=_axe(P,q0,Y,Z);ra=.25 if b=='tete' else .17;t=t0+w(t1-t0);x=t*ra;y=-ra*np.arctan2(h,r1) if b=='tete' else -h
            else:   # ailes : pointes vers l'extérieur
                e,q=np.linalg.eigh(np.cov((v-v.mean(0)).T));a=q[:,2] if e[2]>1.5*e[1] else np.array((np.sign(o_[0]),0,0));a=a*np.sign(a[0]*o_[0] or 1);y=-(P-o_)@a;x=(P-o_)@R._n(np.cross(a,Y));x=x+.3*P[:,1];x=x+rng.random();y=y+rng.random()
            uv[l,0]=x;uv[l,1]=y
    d.uv_layers[R.UV].uv.foreach_set('vector',uv.astype(np.float32).ravel());u=d.uv_layers['UVMap'];d.uv_layers.active=u;u.active_render=True;return len(choix)
TEXTURES=os.path.normpath(os.path.join(ICI,'..','..','Bibliothèque','Textures'))
def _scene(S,ciels):   # occlusion, ombres progressives et reflets (sous EEVEE), éclairage HDRI de la bibliothèque ; le soleil vient de face, un peu à gauche, à la place des trois lampes
    import importlib.util as I;q=I.spec_from_file_location('bibliotheque_scene',os.path.join(ICI,'..','..','Bibliothèque','bibliotheque.py'));m=I.module_from_spec(q);q.loader.exec_module(m);m.occlusion(True,S)
    if not(S.world and 'ciel' in S.world):m.eclairage(True,S,tourner=47,exposition=-.2,lampes=('SUN','AREA'))
    m.ombres(True,S);m.reflets(True,S);m.flou(.4,S);m.etalonnage(True,S)
    for n in S.world.node_tree.nodes:
        if n.type=='TEX_ENVIRONMENT':n.image.filepath=ciels+os.path.basename(n.image.filepath.replace('\\','/'))
def finir(S,sortie):   # cases de scène, atténuation réglée sur la caméra, chemins relatifs au fichier de sortie
    vers='//'+os.path.relpath(TEXTURES,os.path.dirname(os.path.abspath(sortie))).replace('\\','/')+'/'
    U.case(S);R.case(S);B.case(S);T.case(S);B.chemins(vers);_scene(S,vers.replace('/Textures/','/Ciels/'));c=S.camera and S.camera.data;x,y=S.render.resolution_x,S.render.resolution_y
    if c:S[R.FOCALE]=c.lens*max(x,y)/c.sensor_width
    for i in bpy.data.images:
        if i.name.startswith('relief_'):i.filepath=vers+i.name.split('.')[0]+'.png'
if __name__=='__main__':
    s=os.path.abspath(sys.argv[sys.argv.index('--')+1]);o=bpy.data.objects['Coucou'];R.textures(TEXTURES);B.textures(TEXTURES)
    n=habiller(o,TEXTURES)+polir(o,TEXTURES)   # 0 : Coucou était déjà habillé, seuls les réglages de scène sont refaits
    finir(bpy.context.scene,s);print('## Coucou :',len(o.data.materials),'emplacements |',[m.name for m in o.data.materials]);bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=s,compress=True,relative_remap=False)
