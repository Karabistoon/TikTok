# Relief des matières de la bibliothèque : normal maps, sans un polygone de plus.
#   blender -b mobilier.blend -P relief_bibliotheque.py -- sortie.blend      (textures lues dans le dossier Textures/ voisin de la sortie)
# construire.py l'applique tout seul aux nouveaux objets, après l'usure. Case de scène : « Relief des matières ».
# - UV « Relief » en mètres : 1024 pixels par mètre pour tous les objets (256 pour l'eau).
# - Texture en interpolation linéaire : Blender utilise alors ses mipmaps (jamais « Le plus proche », qui les coupe).
# - Au loin, la force baisse quand le détail passe sous 3 pixels à l'écran, et s'annule à 1 pixel.
import bpy,sys,os,random,json
import numpy as np
ICI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,ICI)
import usure_bibliotheque as usure
import relief_textures
from relief_textures import MOTIFS
PROP='Relief des matières';FOCALE='Relief focale (px)';F0=2400.;GROUPE='Relief au loin';UV='Relief'   # 2400 px : objectif de 30 mm en 1080 x 1920
# Matière d'usure -> motif, force
MOTIF=dict(bois=('bois',1),pierre=('pierre',1),calcaire=('pierre',1),marbre=('pierre',.25),roche=('roche',1),brique=('brique',1),enduit=('enduit',1),toit=('toit',1),chaume=('chaume',.6),peinture=('bois',.5),tole=('metal',1),
 metal=('metal',1),bronze=('metal',1.4),toile=('toile',.8),tissu=('tissu',.8),feuillage=('feuilles',.9),herbe=('herbe',.8),terre=('pierre',1.6),sable=('sable',.8),neige=('enduit',1),glace=('roche',.35),eau=('eau',1))
def _t(v,noms):return{n:v for n in noms.split()}
J=('joints',1);G=('pierre',1);TOLES=('toles',1);TOIT=('toit',1);DRAP=('tissu',.8);TOILE=('toile',.8);PEINT=('bois',.5);CUIR=('pierre',.4)
COULEURS='rouge bordeaux orange jaune vertf vert vertc bleu marine turq violet lilas ciel gris grisc grisf olive kaki creme ivoire blanc'
# Les joints ne vont que sur les murs lisses : pas sur les pierres et briques déjà modélisées, ni sur les marches et corniches.
PAR_OBJET={
 'Arc de triomphe':{'pierre':J},'Banque':{'pierre':J},'Château':{'pierre2':J,'bleu':TOIT,'rouge':DRAP},'Tour de château':{'pierre2':J,'bleu':TOIT,'rouge':DRAP},'Porte de château':{'pierre2':J},'Mur de rempart':{'pierre2':J},'Église':{'pierre':J,'blanc':None},
 'Immeuble parisien':{'mur3':('joints',.8)},'Kiosque':{'pierre2':J,'vertf':TOIT},'Phare':{'pierre2':J,'blanc':('enduit',1),'rouge':('enduit',1),'noirc':('metal',1),'creme':PEINT},'Pont de pierre':{'pierre2':J},'Puits':{'pierre2':J},'Taverne':{'pierre2':('joints',1,'cale')},'Temple grec':{'pierre2':J},
 'Chaumière':{'pierre2':J,'creme':('enduit',1)},'Moulin à vent':{'creme':('enduit',1)},'Pyramide':_t(('joints',1,'cale'),'sable sable2'),'Pagode':{'vertf':TOIT},'Grange':{'bordeaux':('bois',1)},'Gratte-ciel':_t(('enduit',.7),'grisf grisc'),'Usine':{'grisf':('metal',1)},
 'Cheminée':{'pierre2':J},'Arche':{'pierre2':J},'Mur en brique':_t(G,'brique brique2'),'Mur à rayures':_t(('enduit',.7),'turq creme'),'Sol en herbe':{'vert':None},
 'Paquebot':_t(TOLES,'noirc blanc rouge orange'),'Locomotive à vapeur':{'vertf':TOLES,'noirc':TOLES},'Wagon':{'bordeaux':TOLES,'noirc':TOLES},'Fusée':{'blanc':TOLES},'Camion militaire':{'kaki':TOILE,'noirc':None},'Camion plateau':{'noirc':None,'brun':CUIR},'Vélo':{'noirc':None,'rouge':None},'Vasa':{'corde':None},
 'Lampadaire':{'noirc':('metal',1)},'Barbelés':{'fer':None},'Clôture grillagée':{'metal':None},'Mitrailleuse 1930':{'noirc':('metal',1)},'Tapis rouge':{'rouge':('toile',1)},'Feu de camp':{'pierre3':('roche',1),'brun':('bois',1)},'Tableau encadré':{'dore':None},
 'Palmier':_t(('bois',.8),'vert vertf'),'Cactus':{'vert':None,'vertf':None},'Champ de tulipes':{'vert':None},'Rocher':{'pierre3':('roche',1)},
 'Pain':{'boisc':None},'Baguettes':{'boisc':None},'Poulet rôti':{'cuivre':None},"Sac d'or":{'boisc':TOILE},'Panier de pommes':{'boisc':TOILE},'Valise':_t(CUIR,'brun brun2'),'Appareil photo ancien':{'brun':CUIR},
 'Livre fermé':{'bordeaux':CUIR},'Livre ouvert':{'bordeaux':CUIR},'Pile de livres':_t(CUIR,'bleu vertf rouge mur1'),'Drapeau blanc':{'blanc':DRAP},'Drapeau rouge':{'rouge':DRAP},'Drapeau français':_t(DRAP,'marine blanc rouge'),'Bannière':{'bleu':DRAP},'Parapluie':_t(DRAP,'rouge bordeaux'),
 'Moine':{'brun':DRAP},'Encapuchonné':{'sombre':DRAP},"Homme d'affaires 1900":{'noirc':DRAP},'Juge':{'noirc':DRAP},'Médecin de la peste':{'noirc':DRAP,'brun':CUIR},'Journaliste':_t(DRAP,'boisc brun2'),'Paysanne':{'mur2':DRAP},'Paysan':{'vert':DRAP,'chaume':('chaume',.4)},
 'Soldat XVIIe':_t(DRAP,'mur1 sombre'),'Vieil homme':{'brun2':DRAP},'Aviateur':{'brun':CUIR},'Viking':{'brun':CUIR},
 'Boulets de canon':{'noirc':('metal',1.5)},'Boulet de prisonnier':{'noirc':('metal',1.5)},'Bombe':{'noirc':('metal',1.5)},'Lingots':{},'Fromage':{'mur1':None}}
SANS={'Nuage','Nuage long',"Nuage d'orage",'Soleil','Croissant de lune','Étoile','Éclair','Flamme','Fumée','Tulipe rouge','Tulipe jaune','Tulipe violette','Tulipe flammée','Bulbe de tulipe','Marguerite','Tournesol','Champignon','Blé',"Touffe d'herbe"}
PETIT=.045;PETITS={'Étal de marché':.2,'Juge':.2,'Médecin de la peste':.2,'Journaliste':.2}   # m² : une pièce plus petite (boucle, pomme, bouton) n'est pas taillée dans l'étoffe, ni les bottes de la couleur de la robe
def relief(cat,nom,coul):
    if nom in SANS or cat in('Animaux','Symboles'):return None   # pelages, plumes et pictogrammes restent lisses
    o=PAR_OBJET.get(nom,{})
    if coul in o:return o[coul]
    if cat=='Personnages':return DRAP if coul in COULEURS.split() and coul!='gris' else ('metal',1.4) if coul in('acier','metal','fer') else None   # vêtements et armures ; ni peau, ni cheveux, ni bottes
    if cat=='Accessoires':
        m=usure.BASE.get(coul);return MOTIF[m] if m in('bois','metal','bronze','pierre','chaume','toile') else None
    if cat=='Bâtiments' and coul=='creme' and 'creme' not in usure.PAR_OBJET.get(nom,{}):return PEINT   # encadrements de fenêtres
    m=usure.matiere(cat,nom,coul);return MOTIF[m] if m else None

# ---------- UV en mètres
def _n(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def ilots(d):
    nm=max(1,len(d.materials));P=list(range(len(d.vertices)*nm))
    def r(x):
        while P[x]!=x:P[x]=P[P[x]];x=P[x]
        return x
    for q in d.polygons:
        a=r(q.vertices[0]*nm+q.material_index)
        for w in q.vertices[1:]:
            b=r(w*nm+q.material_index)
            if a!=b:P[b]=a
    return np.array([r(q.vertices[0]*nm+q.material_index) for q in d.polygons])
def _lire(c,a,n,t=np.float32):x=np.empty(len(c)*n,t);c.foreach_get(a,x);return x.reshape(-1,n) if n>1 else x
def deplier(d,choix,nom,UV=UV,MOTIFS=MOTIFS):   # choix : {emplacement de matière: (motif, force, options)} · UV, MOTIFS : autre couche et autres carreaux (brillance_bibliotheque.py)
    co=_lire(d.vertices,'co',3).astype(float);no=_lire(d.polygons,'normal',3).astype(float);ai=_lire(d.polygons,'area',1);mi=_lire(d.polygons,'material_index',1,np.int32);ds=_lire(d.polygons,'loop_start',1,np.int32);nb=_lire(d.polygons,'loop_total',1,np.int32);lv=_lire(d.loops,'vertex_index',1,np.int32);ce=_lire(d.polygons,'center',3).astype(float)
    lf=np.repeat(np.arange(len(nb)),nb);assert (ds==np.concatenate([[0],np.cumsum(nb)[:-1]])).all()
    avait='fil' in d.attributes
    if not avait and any(c[0]=='bois' for c in choix.values()):
        usure.pieces(d);fil=_lire(d.attributes['fil'].data,'vector',3).astype(float)
        for n in(usure.ATTR,'fil'):d.attributes.remove(d.attributes[n])
    else:fil=_lire(d.attributes['fil'].data,'vector',3).astype(float) if avait else None
    cle=ilots(d);uv=np.zeros((len(lv),2));Z=np.array((0,0,1.));rng=random.Random(1628);continu=usure.monde(nom)
    for k,c in choix.items():
        m=c[0];T=MOTIFS[m];F=np.nonzero(mi==k)[0];bois=m=='bois';iso=m in('pierre','roche','metal','enduit','feuilles','herbe','eau','sable')
        ax=_n(fil[F]) if bois else np.tile(Z,(len(F),1));g={}
        for f,a in zip(F,ax):g.setdefault((cle[f],*np.round(a,2)) if bois else (cle[f],),[]).append(f)
        for q in sorted(g):
            f=np.array(g[q]);a=_n(fil[f[0]]) if bois else Z;n=no[f];A=ai[f]
            e1=_n(np.cross(a,np.eye(3)[np.argmin(np.abs(a))]));e2=np.cross(a,e1);x,y=n@e1,n@e2;h=np.hypot(x,y);p=A*h+1e-12;R=(p*np.exp(4j*np.arctan2(y,x))).sum()/p.sum();t=np.angle(R)/4
            b=np.cos(t)*e1+np.sin(t)*e2;c0=np.cross(a,b);rond=abs(R)<.6 and len(f)>5
            L=np.isin(lf,f) if len(f)<len(nb) else np.ones(len(lf),bool);l=np.nonzero(L)[0];s=lf[l];P=co[lv[l]];N=no[s];na,nb_,nc=N@a,np.abs(N@b),np.abs(N@c0);plat=np.abs(na)>(.995 if m=='toit' else .85)
            if rond and not iso:   # colonne, tour, tronc, robe : on déroule autour de l'axe, coupure à l'arrière
                o=(ce[f]*p[:,None]).sum(0)/p.sum();rel=ce[f]-o;r=(np.hypot(rel@e1,rel@e2)*p).sum()/p.sum();q1=P-o;q0=ce[s]-o
                ref=np.arctan2(-e2[1],-e1[1]) if not bois else 0;w=lambda z:(z+np.pi)%(2*np.pi)-np.pi
                pf=w(np.arctan2(q0@e2,q0@e1)-ref);pc=pf+w(np.arctan2(q1@e2,q1@e1)-ref-pf);tr=pc*r;le=P@a/max(.35,float((A*h).sum()/A.sum()) if not bois else 1)
                if m not in('joints','brique','toit') and not bois:tr=np.where(plat,P@b,tr);le=np.where(plat,P@c0,le)
                elif not bois:le=np.where(plat,np.hypot(q1@e1,q1@e2),le)   # margelle, dessus de tour : joints rayonnants
            elif iso:   # projection sur la face dominante
                tr=np.where((np.abs(na)>=nb_)&(np.abs(na)>=nc),P@b,np.where(nb_>=nc,P@c0,P@b));le=np.where((np.abs(na)>=nb_)&(np.abs(na)>=nc),P@c0,P@a)
            else:
                tr=np.where(nb_>=nc,P@c0,P@b);pente=_n(a-N*na[:,None]);le=P@a if bois else np.where(plat,P@c0,(P*pente).sum(1))
                if not bois:tr=np.where(plat,P@b,tr)
            if 'cale' in c:z=P[:,2];z0,z1=z.min(),z.max();le=np.where(plat,le,(z-z0)/max(z1-z0,1e-6)*max(1,round((z1-z0)/.25))*.25)
            if bois:tr,le=le,tr   # fibres : U dans le sens du fil
            if bois or m in('doigts','poli') or (m in('pierre','roche','metal') and not(continu and A.sum()>4)):tr=tr+rng.random()*T[0];le=le+rng.random()*T[1]
            uv[l,0]=tr/T[0];uv[l,1]=le/T[1]
    act=d.uv_layers.active_index;ren=next((i for i,u in enumerate(d.uv_layers) if u.active_render),0);deja=len(d.uv_layers)
    if UV in d.uv_layers:d.uv_layers.remove(d.uv_layers[UV])
    d.uv_layers.new(name=UV,do_init=False);d.uv_layers[UV].uv.foreach_set('vector',uv.astype(np.float32).ravel())
    if deja:d.uv_layers.active_index=act;d.uv_layers[ren].active_render=True

def separer(d,ch,nom):   # les petites pièces de la couleur d'une étoffe gardent leur matière lisse, dans un emplacement à part
    E={k for k,c in ch.items() if c[0] in('tissu','toile')}
    if not E:return
    cle=ilots(d);A=_lire(d.polygons,'area',1);mi=_lire(d.polygons,'material_index',1,np.int32);s=np.bincount(cle,A)[cle]
    for k in E:
        f=(mi==k)&(s<PETITS.get(nom,PETIT))
        if f[mi==k].all():del ch[k]
        elif f.any():d.materials.append(d.materials[k]);mi[f]=len(d.materials)-1
    d.polygons.foreach_set('material_index',mi)
# ---------- matières
def _groupe(GROUPE=GROUPE,PROP=PROP):   # la brillance en a sa copie, avec sa propre case
    g=bpy.data.node_groups.get(GROUPE)
    if g:return g
    g=bpy.data.node_groups.new(GROUPE,'ShaderNodeTree');N=g.nodes;L=g.links.new
    for n,v,x in(('Force',1,4),('Détail (m)',.02,10)):s=g.interface.new_socket(n,in_out='INPUT',socket_type='NodeSocketFloat');s.default_value=v;s.min_value=0;s.max_value=x
    g.interface.new_socket('Force',in_out='OUTPUT',socket_type='NodeSocketFloat');E=N.new('NodeGroupInput');O=N.new('NodeGroupOutput')
    def M(op,a,b=0,cl=False):
        n=N.new('ShaderNodeMath');n.operation=op;n.use_clamp=cl
        for i,v in enumerate((a,b)):
            if isinstance(v,bpy.types.NodeSocket):L(v,n.inputs[i])
            else:n.inputs[i].default_value=v
        return n.outputs[0]
    def scene(p,defaut):   # propriété de la scène, ou valeur par défaut si elle n'existe pas
        n=N.new('ShaderNodeAttribute');n.attribute_type='VIEW_LAYER';n.attribute_name=p;n.label=p;return M('ADD',n.outputs['Fac'],M('MULTIPLY',M('SUBTRACT',1,n.outputs['Alpha']),defaut))
    on=M('MINIMUM',scene(PROP,1),1);geo=N.new('ShaderNodeNewGeometry');dot=N.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';L(geo.outputs['Normal'],dot.inputs[0]);L(geo.outputs['Incoming'],dot.inputs[1])
    biais=M('MAXIMUM',M('ABSOLUTE',dot.outputs['Value']),.25)   # une surface vue de biais est tassée à l'écran
    px=M('DIVIDE',M('MULTIPLY',M('MULTIPLY',E.outputs[1],scene(FOCALE,F0)),biais),M('MAXIMUM',N.new('ShaderNodeCameraData').outputs['View Distance'],.01))
    r=N.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.clamp=True;r.label='1 à 3 pixels';L(px,r.inputs[0])
    for i,v in((1,1),(2,3),(3,0),(4,1)):r.inputs[i].default_value=v
    L(M('MULTIPLY',M('MULTIPLY',E.outputs[0],r.outputs[0]),on),O.inputs[0])
    for i,n in enumerate(N):n.location=(200*(i//4),-180*(i%4))
    return g
def textures(dossier):   # fabrique les cartes qui manquent
    os.makedirs(dossier,exist_ok=True)
    for m in MOTIFS:
        if not os.path.exists(os.path.join(dossier,f'relief_{m}.png')):relief_textures.ecrire(m,dossier)
def _image(m,dossier):
    n='relief_'+m;i=bpy.data.images.get(n)
    if not i:i=bpy.data.images.load(os.path.join(dossier,n+'.png'));i.name=n;i.colorspace_settings.name='Non-Color'
    return i
def variante(m,c,dossier):
    nom=f"{m.name.split('.')[0]} relief {c[0]} {round(100*c[1])}";x=bpy.data.materials.get(nom)
    if x:return x
    x=m.copy();x.name=nom;nt=x.node_tree;b=next(k for k in nt.nodes if k.type=='BSDF_PRINCIPLED');X,Y=b.location.x-300,b.location.y-420
    u=nt.nodes.new('ShaderNodeUVMap');u.uv_map=UV;t=nt.nodes.new('ShaderNodeTexImage');t.image=_image(c[0],dossier);t.interpolation='Linear';t.extension='REPEAT';t.name=t.label='Relief'
    g=nt.nodes.new('ShaderNodeGroup');g.node_tree=_groupe();g.name=g.label=GROUPE;g.inputs[0].default_value=c[1];g.inputs[1].default_value=MOTIFS[c[0]][2];n=nt.nodes.new('ShaderNodeNormalMap');n.space='TANGENT';n.uv_map=UV
    for k,p in((u,(X-520,Y)),(t,(X-320,Y)),(g,(X-320,Y+190)),(n,(X,Y))):k.location=p
    L=nt.links.new;L(u.outputs[0],t.inputs[0]);L(t.outputs[0],n.inputs['Color']);L(g.outputs[0],n.inputs['Strength']);L(n.outputs[0],b.inputs['Normal']);return x
def habiller(o,nom,cat,dossier):
    if o.type!='MESH' or not len(o.data.polygons):return 0
    d=o.data;aire=np.bincount(_lire(d.polygons,'material_index',1,np.int32),_lire(d.polygons,'area',1),max(1,len(d.materials)));ch={}
    for k,m in enumerate(d.materials):
        c=m and aire[k]>=.05 and ' relief ' not in m.name and relief(cat,nom,m.name.split('.')[0].split(' usure ')[0].removeprefix('B_'))
        if c and any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes):ch[k]=c
    separer(d,ch,nom)
    if not ch:return 0
    deplier(d,ch,nom)
    for k,c in ch.items():d.materials[k]=variante(d.materials[k],c,dossier)
    return len(ch)
def case(S):
    S[PROP]=True;S.id_properties_ui(PROP).update(description='Normal maps des matières (fibres, joints, trames). Décocher pour revoir les surfaces lisses.')
def chemins():   # chemins relatifs : rien de personnel dans les fichiers
    for i in bpy.data.images:
        if i.name.startswith('relief_'):i.filepath='//Textures/'+i.name.split('.')[0]+'.png'
if __name__=='__main__':
    I=json.load(open(os.path.join(ICI,'..','..','..','Bibliothèque','index.json'),encoding='utf-8'));a=sys.argv[sys.argv.index('--')+1:];s=os.path.abspath(a[0]);T=os.path.join(os.path.dirname(s),'Textures');faits=[]
    for c in bpy.data.collections:
        if c.name in I and sum(habiller(o,c.name,I[c.name]['categorie'],T) for o in c.objects):faits.append(c.name)
    print('##',os.path.basename(bpy.data.filepath),len(faits),'objets, matières',sum(' relief ' in m.name for m in bpy.data.materials),'textures',sum(i.name.startswith('relief_') for i in bpy.data.images))
    if faits:
        case(bpy.context.scene);bpy.ops.outliner.orphans_purge(do_recursive=True);chemins()
        bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=s,compress=True,relative_remap=False)
