# Usure à trois échelles sur les grandes surfaces des objets de la bibliothèque.
#   blender -b batiments.blend -P usure_bibliotheque.py -- sortie.blend
#   blender -b personnages.blend -P usure_bibliotheque.py -- sortie.blend tenues   (vêtements, pelages et plumages, plus discret)
# construire.py l'applique tout seul aux nouveaux objets. Même case que dans les scènes : « Usure des surfaces ».
import bpy,sys,os,random,json
from math import log2
ICI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(ICI,'..'))
from usure_surfaces import groupe,lin,PROP,ATTR
import numpy as np
GROUPE='Usure 3 échelles (objets)'
CATS=('Bâtiments','Décors','Véhicules','Mobilier','Nature')
# Matière : grand max (m), moyen/grand, fin min et max (m), étirement du fil, forces g m f, teintes claire et sombre, usure, quantité, rugosité
MATIERES=dict(
 bois=(4.5,.14,.014,.040,9,.48,.52,.36,(1.32,1.27,1.18),(.56,.52,.50),'B9A58A',.32,.10),
 pierre=(6,.16,.016,.050,1,.50,.40,.24,(1.22,1.21,1.18),(.60,.60,.60),'7F8468',.40,.06),
 calcaire=(5,.18,.016,.060,1,.50,.42,.28,(1.14,1.12,1.08),(.64,.60,.56),'B08E58',.40,.06),
 marbre=(4,.20,.014,.030,1,.44,.46,.18,(1.10,1.10,1.10),(.60,.60,.63),'A9A79C',.25,.08),
 roche=(9,.25,.020,.110,1,.55,.50,.32,(1.30,1.28,1.24),(.52,.52,.54),'7C8068',.40,.05),
 brique=(5,.15,.014,.045,1,.50,.50,.32,(1.30,1.26,1.22),(.58,.55,.55),'B79C88',.38,.06),
 enduit=(5,.22,.018,.090,1,.52,.42,.24,(1.18,1.17,1.15),(.66,.62,.58),'A8977C',.38,.06),
 toit=(4,.20,.018,.070,1,.50,.50,.32,(1.33,1.31,1.28),(.58,.57,.58),'7E8470',.38,.08),
 chaume=(3,.20,.014,.035,1,.50,.50,.45,(1.22,1.20,1.14),(.55,.52,.46),'8E8560',.40,.04),
 peinture=(4,.15,.014,.040,1,.46,.40,.26,(1.28,1.30,1.30),(.62,.60,.60),'8A6A50',.32,.12),
 tole=(4,.15,.012,.035,1,.44,.40,.24,(1.28,1.28,1.28),(.62,.62,.64),'7A5038',.28,.14),
 metal=(3,.18,.010,.030,1,.44,.44,.28,(1.25,1.25,1.25),(.60,.60,.62),'7A4E36',.30,.16),
 bronze=(2,.20,.010,.030,1,.44,.44,.26,(1.25,1.22,1.15),(.58,.60,.60),'6F9A82',.45,.16),
 toile=(3.2,.27,.014,.050,1,.42,.38,.28,(1.15,1.14,1.12),(.72,.69,.64),'B7A077',.25,.05),
 tissu=(2,.24,.012,.022,1,.46,.40,.36,(1.32,1.30,1.28),(.62,.60,.62),None,0,.05),
 feuillage=(4,.24,.025,.110,1,.55,.52,.36,(1.36,1.26,1.02),(.50,.60,.54),'A3AC55',.28,0),
 herbe=(7,.20,.030,.060,1,.58,.52,.40,(1.32,1.24,1.02),(.54,.64,.56),'A8A862',.32,0),
 terre=(6,.18,.018,.040,1,.52,.50,.36,(1.30,1.27,1.22),(.56,.53,.50),'A58B68',.32,.05),
 sable=(7,.20,.014,.028,1,.42,.40,.30,(1.12,1.11,1.08),(.74,.71,.66),'CBB08A',.25,.03),
 neige=(8,.20,.020,.045,1,.58,.50,.26,(1.04,1.04,1.04),(.50,.63,.82),'B9D0E8',.35,.10),
 glace=(3,.25,.015,.050,1,.46,.46,.22,(1.20,1.16,1.12),(.62,.74,.82),'E6F4F8',.40,.15),
 eau=(14,.28,.040,.500,1,.70,.50,.26,(1.35,1.24,1.18),(.58,.70,.76),'6FB4C6',.22,.05))
FROIDES='bleu marine turq violet gris grisf grisc'.split()   # l'usure brune y virerait au mauve : gris neutre à la place
def _t(m,noms):return{n:m for n in noms.split()}
BASE={**_t('bois','brun brun2 sombre bois bois2 boisc boisc2 coque coque2 pont pont2'),**_t('pierre','pierre pierre2 pierre3 quai quai2'),**_t('brique','brique brique2'),**_t('toit','tuile ardoise'),
 **_t('enduit','mur1 mur2 mur3 mur4 creme'),**_t('metal','metal acier fer'),**_t('bronze','bronze cuivre'),**_t('toile','voile voile2'),**_t('sable','sable sable2'),**_t('peinture','peint'),**_t('herbe','herbe herbe2'),
 'chaume':'chaume','terre':'terre','neige':'neige','glace':'glace','eau':'eau'}
COULEURS='rouge bordeaux orange jaune vertf vert vertc bleu marine turq violet blanc noirc gris grisc grisf olive kaki'
PAR_CAT={'Bâtiments':_t('peinture',COULEURS),'Décors':_t('peinture',COULEURS),'Mobilier':_t('peinture',COULEURS),'Véhicules':_t('tole',COULEURS+' creme'),
 'Nature':{**_t('feuillage','vert vertf vertc olive orange jaune tuile'),**_t('herbe','herbe herbe2')}}
TOILES='rouge creme bleu'
PAR_OBJET={'Volcan':{'sombre':'roche','gris':None},'Montagne enneigée':{'grisf':'roche'},'Rocher':{'pierre3':'roche'},'Gros rocher':{'pierre3':'roche'},'Cailloux':_t('roche','pierre2 pierre3'),'Arbre mort':{'grisf':'bois'},'Bouleau':{'blanc':'bois'},
 'Pyramide':_t('calcaire','sable sable2'),'Obélisque':_t('calcaire','sable sable2 terre'),'Temple grec':{'blanc':'marbre'},'Arc de triomphe':{'blanc':'marbre'},'Banque':{'blanc':'marbre'},'Sol en damier':_t('marbre','blanc noirc'),
 'Maison à pignon bleue':{'gris':'enduit'},'Église':{'orange':None},'Gratte-ciel':{'grisf':'enduit','grisc':'enduit'},'Tente de campagne':_t('toile','kaki olive'),'Chapiteau rayé':_t('toile',TOILES),
 'Sol en terre':{'brun2':'terre'},'Sol en herbe':{'vert':'herbe'},'Champ de tulipes':{'rouge':None,'jaune':None,'orange':None},
 'Fenêtre avec rideaux':{'rouge':'tissu'},'Scène de théâtre':_t('tissu','bordeaux rouge'),'Lit':_t('tissu','blanc bleu creme'),'Lit à baldaquin':_t('tissu','blanc bordeaux creme'),'Table de banquet':_t('tissu','creme rouge'),'Tapis rouge':{'rouge':'tissu'},
 'Trône':_t('tissu','bordeaux rouge'),'Tribune du juge':{'bordeaux':'tissu'},'Étal de marché':{**_t('toile','rouge creme'),'orange':None,'vertc':None},'Sacs de sable':_t('toile','sable2 boisc2'),'Tableau encadré':{'marine':None,'rouge':None,'gris':None},'Bibliothèque':{k:None for k in COULEURS.split()+['creme','mur1']},
 'Horloge comtoise':{'creme':None},'Bateau en silhouette':{'creme':'toile'},'Biplan':{'creme':'toile'},'Camion plateau':{'brun':None},'Montgolfière':_t('toile','bleu dore rouge'),'Dirigeable':_t('toile','grisc rouge'),'Drakkar':{**_t('toile','creme rouge'),**_t('peinture','jaune bleu')},'Galère antique':{'creme':'toile','bleu':'peinture'},'Voilier marchand':{'creme':'toile','rouge':'peinture'},'Barque':{},'Carrosse':_t('peinture','bleu marine rouge'),
 'Charrette':{},'Vasa':{'pont':'bois'}}
SANS={'Nuage','Nuage long',"Nuage d'orage",'Soleil','Croissant de lune','Étoile','Éclair','Flamme','Fumée','Feu de camp','Tableau encadré'}
def monde(nom):return nom.startswith('Sol ') or nom=="Surface d'eau" or nom.startswith('Mur ') and nom!='Mur de rempart'   # posés côte à côte : le bruit doit se suivre
def matiere(cat,nom,coul):
    for t in(PAR_OBJET.get(nom,{}),PAR_CAT.get(cat,{}),BASE):
        if coul in t:return t[coul]
def tailles(mt,D):
    q=MATIERES[mt];g=max(.5,min(q[0],.45*D));return g,g*q[1],max(q[2],min(q[3],D/170))
def _groupe():return bpy.data.node_groups.get(GROUPE) or groupe(GROUPE,True)
def variante(m,mt,D,mo):   # une matière partagée par taille d'objet, comme dans le reste de la bibliothèque
    nom=f"{m.name.split('.')[0]} usure {mt} {D} m"+(' monde' if mo else '');x=bpy.data.materials.get(nom)
    if x:return x
    x=m.copy();x.name=nom;nt=x.node_tree;b=next(k for k in nt.nodes if k.type=='BSDF_PRINCIPLED');n=nt.nodes.new('ShaderNodeGroup');n.node_tree=_groupe();n.name=n.label='Usure';n.width=230;n.location=(b.location.x-300,b.location.y);i=n.inputs;q=MATIERES[mt]
    i['Couleur'].default_value=b.inputs['Base Color'].default_value;i['Rugosité'].default_value=b.inputs['Roughness'].default_value
    g,mo_,f=tailles(mt,D)
    for k,v in(('Grand (m)',g),('Moyen (m)',mo_),('Fin (m)',f),('Sens du fil',(q[4],1,1)),('Force grand',q[5]),('Force moyen',q[6]),('Force fin',q[7]),('Teinte claire',q[8]),('Teinte sombre',q[9]),("Quantité d'usure",q[11]),('Variation de rugosité',q[12]),('Calé sur le monde',float(mo))):i[k].default_value=v
    u=q[10];cl=m.name.split('.')[0].removeprefix('B_')
    if u and mt in('peinture','tole','toile') and cl in FROIDES:u='5C6880' if cl=='marine' else '98A1A6'
    if mt=='marbre' and cl=='noirc':u='5E5D66'
    if u:i["Couleur d'usure"].default_value=lin(u)
    nt.links.new(n.outputs[0],b.inputs['Base Color']);nt.links.new(n.outputs[1],b.inputs['Roughness']);return x
# Vêtements, pelages, plumages : grand, moyen, fin (m), forces g m f, teintes claire et sombre. Pas de salissure, pas de peau ni d'yeux.
TENUES={'laine':(.50,.11,.013,.36,.34,.24,(1.22,1.20,1.17),(.70,.69,.72)),'coton':(.45,.10,.012,.28,.28,.18,(1.05,1.05,1.05),(.85,.82,.77)),'soie':(.60,.14,.012,.32,.24,.12,(1.20,1.18,1.15),(.74,.73,.76)),'velours':(.40,.10,.012,.40,.36,.26,(1.26,1.22,1.20),(.66,.65,.68)),
 'cuir':(.35,.09,.012,.40,.40,.26,(1.28,1.24,1.18),(.64,.62,.60)),'toile enduite':(.50,.12,.012,.30,.28,.16,(1.16,1.15,1.13),(.76,.75,.74)),'pelage':(.60,.13,.016,.42,.38,.30,(1.24,1.20,1.14),(.68,.66,.64)),'plumage':(.30,.07,.012,.32,.30,.24,(1.10,1.10,1.10),(.74,.75,.78))}
def tenue(o,nom,cat):   # calée sur la pose de repos, comme Coucou : les nuances suivent les bras et les jambes
    if o.type!='MESH' or cat not in('Personnages','Animaux') or 'repos' in o.data.attributes:return 0
    d=o.data;aire=[0.]*max(1,len(d.materials));n=0
    for q in d.polygons:aire[q.material_index]+=q.area
    for k,m in enumerate(list(d.materials)):
        t=m and aire[k]>=.02 and ' usure ' not in m.name and ' brillance ' in m.name and next((c for c in sorted(TENUES,key=len,reverse=True) if m.name.split(' brillance ')[1].startswith(c) and not m.name.split(' brillance ')[1].startswith(c+' ciré')),None)
        if not t:continue
        a,b_=m.name.split(' ',1);x=bpy.data.materials.get(f'{a} usure {t} {b_}')
        if not x:
            x=m.copy();x.name=f'{a} usure {t} {b_}';q=TENUES[t];nt=x.node_tree;b=next(z for z in nt.nodes if z.type=='BSDF_PRINCIPLED');G='Usure 3 échelles (pose de repos)';g=nt.nodes.new('ShaderNodeGroup');g.node_tree=bpy.data.node_groups.get(G) or groupe(G,True,True);g.name=g.label='Usure';g.width=230;g.location=(b.location.x-300,b.location.y+260);i=g.inputs
            i['Couleur'].default_value=b.inputs['Base Color'].default_value
            for u,v in(('Grand (m)',q[0]),('Moyen (m)',q[1]),('Fin (m)',q[2]),('Sens du fil',(1,1,1)),('Force grand',q[3]),('Force moyen',q[4]),('Force fin',q[5]),('Teinte claire',q[6]),('Teinte sombre',q[7]),("Quantité d'usure",0),('Variation de rugosité',0)):i[u].default_value=v
            nt.links.new(g.outputs[0],b.inputs['Base Color'])
        d.materials[k]=x;n+=1
    if n:
        pieces(d,nom);v=[random.Random(nom+(m.name.split(' ')[0] if m else '')).random() for m in d.materials];mi=np.empty(len(d.polygons),np.int32);d.polygons.foreach_get('material_index',mi);d.attributes[ATTR].data.foreach_set('value',np.array(v,np.float32)[mi])   # une nuance par couleur : tablier et poche superposés ne se découpent pas
        co=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',co);d.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',co)
    return n
def pieces(d,graine=1628):   # par pièce (planche, pierre, brique) : un nombre au hasard et le sens du fil
    P=list(range(len(d.vertices)*max(1,len(d.materials))));nm=max(1,len(d.materials));co=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    def r(x):
        while P[x]!=x:P[x]=P[P[x]];x=P[x]
        return x
    for q in d.polygons:
        a=r(q.vertices[0]*nm+q.material_index)
        for w in q.vertices[1:]:
            b=r(w*nm+q.material_index)
            if a!=b:P[b]=a
    cle=[r(q.vertices[0]*nm+q.material_index) for q in d.polygons];S={}
    for k,q in zip(cle,d.polygons):S.setdefault(k,set()).update(q.vertices)
    rng=random.Random(graine);A={};F={}
    for k in sorted(S):
        A[k]=rng.random();p=co[list(S[k])];e=np.ptp(p,axis=0);w,v=np.linalg.eigh(np.cov((p-p.mean(0)).T))
        F[k]=(v[:,2],v[:,1]) if w[2]>1.35*max(w[1],1e-12) else np.eye(3)[[1,0] if e[2]==e.min() else [2,0]]
    def sens(k,n):   # face en bout de fil : on couche le fil dans le plan de la face
        a,b=F[k];return b if abs(a@n)>.8 else a
    for n in(ATTR,'fil'):
        if n in d.attributes:d.attributes.remove(d.attributes[n])
    d.attributes.new(ATTR,'FLOAT','FACE').data.foreach_set('value',[A[k] for k in cle]);d.attributes.new('fil','FLOAT_VECTOR','FACE').data.foreach_set('vector',np.array([sens(k,np.array(q.normal)) for k,q in zip(cle,d.polygons)],np.float32).ravel())
def habiller(o,nom,cat):
    if o.type!='MESH' or cat not in CATS or nom in SANS:return 0
    d=o.data;aire=[0.]*max(1,len(d.materials))
    for q in d.polygons:aire[q.material_index]+=q.area
    if not d.vertices:return 0
    co=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',co);D=float(max(np.ptp(co.reshape(-1,3),axis=0)))
    if sum(aire)<2 or D<.7:return 0
    D=2**round(log2(max(1,D)));mo=monde(nom);n=0
    if mo:D=16 if nom.startswith('Sol ') else 32 if nom=="Surface d'eau" else 8
    for k,m in enumerate(list(d.materials)):
        mt=m and aire[k]>=.3 and ' usure ' not in m.name and matiere(cat,nom,m.name.split('.')[0].removeprefix('B_'))
        if mt:d.materials[k]=variante(m,mt,D,mo);n+=1
    if n:pieces(d)
    return n
def case(S):
    S[PROP]=True;S.id_properties_ui(PROP).update(description='Bruit à trois échelles sur les grandes surfaces. Décocher pour revoir les aplats.')
if __name__=='__main__':
    I=json.load(open(os.path.join(ICI,'..','..','..','Bibliothèque','index.json'),encoding='utf-8'));faits=[];a=sys.argv[sys.argv.index('--')+1:]
    f=tenue if 'tenues' in a else habiller
    for c in bpy.data.collections:
        if c.name in I and sum(f(o,c.name,I[c.name]['categorie']) for o in c.objects):faits.append(c.name)
    print('##',os.path.basename(bpy.data.filepath),len(faits),'objets habillés, matières',len([m for m in bpy.data.materials if ' usure ' in m.name]))
    if faits:
        case(bpy.context.scene);bpy.ops.outliner.orphans_purge(do_recursive=True)
        bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[0]),compress=True,relative_remap=False)
