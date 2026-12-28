# Brillance des matières de la bibliothèque : une roughness par matière réelle, et une roughness map sur ce qu'on voit de près.
#   blender -b mobilier.blend -P brillance_bibliotheque.py -- sortie.blend      (cartes lues dans le dossier Textures/ voisin de la sortie)
# construire.py l'applique tout seul aux nouveaux objets, après l'usure et le relief. Case de scène : « Brillance des matières ».
# - Une même couleur sert à plusieurs matières (B_rouge : drapeau, pomme, tôle) : la matière est choisie par objet, couleur et pièce.
# - Case décochée, la roughness d'origine revient. La variation de l'usure s'ajoute dans les deux cas.
# - Les cartes s'effacent au loin, comme le relief : elles ne jouent que sur les surfaces proches de la caméra.
import bpy,sys,os,json
import numpy as np
ICI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,ICI)
import relief_bibliotheque as R,brillance_textures
from brillance_textures import CARTES
from relief_bibliotheque import _lire,FOCALE
PROP='Brillance des matières';GROUPE='Brillance';LOIN='Brillance de près';UV='Brillance';ZONE='zone'
# Matière : roughness, justification, carte de près (nom, force) ou None
D=lambda f:('doigts',f)
P=lambda f:('poli',f)
H=lambda f:('humide',f)
MATIERES={
 'oeil':(.06,"cornée couverte de larmes : reflet net",None),
 'verre':(.06,"surface fondue, sans grain",D(.30)),
 'eau':(.07,"miroir liquide, cassé seulement par les rides",None),
 'vitre':(.13,"verre plat ancien, un peu ondulé et poussiéreux",D(.28)),
 'écran':(.14,"dalle en verre traité, vite marquée par les doigts",D(.34)),
 'céramique':(.15,"émail vitrifié au four",D(.26)),
 'glace':(.20,"glace mouillée en surface, givrée dessous",None),
 'poisson':(.22,"écailles couvertes de mucus",None),
 'laiton':(.23,"or et laiton astiqués",D(.26)),
 'cuir ciré':(.26,"chaussures cirées et brossées",P(.18)),
 'laque':(.27,"laque et vernis en couches poncées",D(.24)),
 'marbre':(.28,"pierre polie, ternie par les pas",('passage',.24)),
 'muqueuse':(.30,"bouche et langue humides",None),
 'acier':(.31,"acier fourbi, micro-rayures d'affûtage",D(.24)),
 'corne':(.34,"bec, sabots, griffes : kératine lisse",None),
 'fruit':(.34,"peau cireuse, lustrée",None),
 'tuile vernissée':(.34,"émail au plomb, lavé par la pluie",None),
 'plastique':(.36,"plastique moulé, brillant doux",D(.22)),
 'cire':(.38,"surface grasse, lumière diffusée",None),
 'tôle peinte':(.38,"peinture émaillée sur métal",D(.20)),
 'parquet':(.40,"bois ciré, lustré dans les passages",('passage',.24)),
 'bois ciré':(.42,"meuble encaustiqué, poli aux bords",P(.20)),
 'pictogramme':(.44,"satiné régulier, lisible sous toutes les lumières",None),
 'cheveux':(.45,"fibre lisse, légèrement grasse",None),
 'os':(.45,"os et ivoire polis",P(.14)),
 'bronze':(.46,"patine oxydée, claire là où on touche",P(.26)),
 'cuir':(.48,"cuir souple tanné, lustré aux plis",P(.22)),
 'soie':(.48,"fils longs et parallèles : reflet satiné",None),
 'feuillage':(.50,"cuticule cireuse des feuilles",None),
 'toile enduite':(.52,"toile vernie ou caoutchoutée, tendue",None),
 'peinture':(.52,"peinture à l'huile sur bois, satinée",P(.16)),
 'peau':(.54,"épiderme mat, léger film gras",None),
 'bois manié':(.55,"manche brut poli par la main",P(.26)),
 'ardoise':(.56,"schiste clivé, plans lisses",None),
 'fromage':(.56,"pâte grasse, croûte sèche",None),
 'fer':(.60,"fer forgé et fonte : calamine, grain noir",P(.18)),
 'bois goudronné':(.62,"bordé imprégné de goudron, embruns",H(.38)),
 'plumage':(.64,"barbes serrées, reflet doux",None),
 'neige':(.66,"cristaux : brillant diffus",None),
 'pavé':(.68,"pierre usée par les pas et les roues",H(.50)),
 'pétale':(.68,"épiderme velouté",None),
 'herbe':(.70,"brins lisses mais orientés en tous sens",None),
 'bois brut':(.76,"bois scié non traité, fibres ouvertes",P(.20)),
 'pelage':(.78,"poils mats, jarre un peu lustrée",None),
 'pain':(.80,"croûte sèche et farinée",None),
 'pont lavé':(.82,"planches poncées au sable et à l'eau salée",None),
 'caoutchouc':(.82,"gomme mate et poussiéreuse",None),
 'terre cuite':(.82,"argile cuite poreuse",None),
 'coton':(.86,"toile fine, fibres courtes",None),
 'pierre':(.86,"pierre taillée poreuse",H(.46)),
 'velours':(.88,"poil dressé qui piège la lumière",None),
 'écorce':(.90,"liège crevassé",None),
 'papier':(.90,"fibres non couchées",None),
 'roche':(.90,"cassure brute",H(.48)),
 'toile':(.90,"chanvre et lin épais, tissage ouvert",None),
 'brique':(.92,"terre cuite granuleuse",H(.42)),
 'laine':(.94,"drap foulé, fibres en tous sens",None),
 'enduit':(.94,"chaux et sable, très mat",None),
 'chaume':(.95,"paille sèche, ombres entre les brins",None),
 'terre':(.96,"poudreuse, humide par plaques",H(.55)),
 'corde':(.96,"chanvre effiloché",None),
 'sable':(.97,"grains secs",None),
 'suie':(.98,"creux noirs et carbone : aucun reflet",None),
 'nuage':(1.,"vapeur et fumée, pas de surface",None)}
def _t(m,noms):return{n:m for n in noms.split()}
BOIS='bois bois2 boisc boisc2 brun brun2 sombre';COULEURS='rouge bordeaux orange jaune vertf vert vertc bleu marine turq violet lilas ciel gris grisc grisf olive kaki creme ivoire blanc noirc noir'
# Couleurs qui n'ont qu'une matière. feu, feu2 et lumiere éclairent : leur roughness ne se voit pas, elle reste d'origine.
FIXE={**_t('pierre','pierre pierre2 pierre3 quai quai2'),**_t('brique','brique brique2'),**_t('sable','sable sable2'),**_t('herbe','herbe herbe2'),**_t('enduit','mur1 mur2 mur3 mur4'),**_t('laiton','dore argente'),**_t('bronze','bronze cuivre'),**_t('acier','metal acier'),**_t('papier','papier papier2'),
 **_t('peau','peau1 peau2 peau3 peau4 peau5'),**_t(None,'feu feu2 lumiere'),**_t('bois goudronné','coque coque2'),**_t('pont lavé','pont pont2'),**_t('toile','voile voile2'),**_t('laine','suede sjaune'),
 'tuile':'terre cuite','ardoise':'ardoise','chaume':'chaume','neige':'neige','glace':'glace','eau':'eau','ecume':'neige','terre':'terre','fer':'fer','verre':'verre','vitre':'vitre','vfen':'vitre','os':'os','cire':'cire','trou':'suie','corde':'corde','peint':'peinture'}
PAR_CAT={'Bâtiments':{**_t('bois brut',BOIS),**_t('peinture',COULEURS)},'Décors':{**_t('bois brut',BOIS),**_t('peinture',COULEURS)},'Mobilier':{**_t('bois ciré',BOIS),**_t('peinture',COULEURS)},'Véhicules':{**_t('bois brut',BOIS),**_t('tôle peinte',COULEURS)},
 'Nature':{**_t('écorce',BOIS),**_t('feuillage',COULEURS),'tuile':'feuillage'},'Accessoires':{**_t('bois manié',BOIS),**_t('tôle peinte',COULEURS)},'Symboles':_t('pictogramme',COULEURS),'Personnages':{**_t('laine',COULEURS),**_t('cuir','brun brun2 sombre'),**_t('bois manié','bois boisc')},'Animaux':_t('pelage',COULEURS+' '+BOIS+' sable2 dore tuile mur2')}
FL='pétale';DR='laine'
PAR_OBJET={
 'Chapiteau rayé':_t('toile','bleu creme rouge'),'Château':{'bleu':'ardoise','rouge':DR},'Tour de château':{'bleu':'ardoise','rouge':DR},'Église':{'blanc':'céramique','noir':'fer',**_t('vitre','ciel orange')},'Chaumière':{'creme':'enduit'},'Moulin à vent':{'creme':'enduit'},'Gratte-ciel':{**_t('enduit','grisf grisc'),'ciel':'vitre'},'Usine':{'grisf':'tôle peinte'},
 'Phare':{**_t('enduit','blanc rouge'),'noirc':'fer'},'Kiosque':{'vertf':'tôle peinte'},'Pagode':{'vertf':'tuile vernissée'},'Tente de campagne':_t('toile','kaki olive'),'Pyramide':_t('pierre','sable sable2'),'Obélisque':_t('pierre','sable sable2'),'Immeuble parisien':{'mur3':'pierre','noirc':'fer'},'Temple grec':{'blanc':'pierre'},'Arc de triomphe':{'blanc':'pierre'},'Banque':{'blanc':'pierre'},
 'Grande porte':{'brun':'bois manié','noir':'fer'},'Mur lambrissé':_t('bois ciré','bois bois2'),'Sol en parquet':_t('parquet','bois bois2 boisc2'),'Sol en damier':_t('marbre','blanc noirc'),'Sol pavé':_t('pavé','pierre2 pierre3 quai quai2'),'Escalier':{'pierre2':'pavé'},'Fenêtre avec rideaux':{'rouge':'velours'},'Mur à rayures':_t('papier','creme turq'),'Bateau en silhouette':{'creme':'toile','sombre':'bois goudronné'},'Sol en herbe':{'vert':'herbe'},'Sol en terre':{'brun2':'terre'},
 'Barque':_t('bois goudronné','bois bois2 boisc'),'Biplan':{'creme':'toile enduite','bois':'bois ciré','brun':'cuir'},'Camion militaire':{'kaki':'toile','noirc':'caoutchouc'},'Camion plateau':{'noirc':'caoutchouc','brun':'cuir'},'Carrosse':{**_t('laque','bleu marine rouge'),'brun':'bois ciré'},'Dirigeable':_t('toile enduite','grisc rouge'),'Drakkar':{**_t('bois goudronné','bois bois2 sombre'),**_t('toile','creme rouge'),**_t('peinture','bleu jaune'),'noir':'suie'},
 'Galère antique':{**_t('bois goudronné','bois bois2 sombre'),'creme':'toile',**_t('peinture','bleu blanc'),'noir':'suie'},'Montgolfière':{**_t('toile enduite','bleu dore rouge'),'brun':'cuir'},'Paquebot':{'boisc':'pont lavé'},'Vasa':{'sombre':'bois goudronné'},'Voilier marchand':{**_t('bois goudronné','bois bois2 sombre'),'creme':'toile',**_t('peinture','rouge orange')},'Voiture moderne':{'noirc':'caoutchouc'},'Vélo':{'noirc':'caoutchouc'},'Fusée':{'ciel':'vitre'},
 'Banc public':{'noirc':'fer'},'Clôture grillagée':{'brun2':'bois brut'},**{n:_t('bois brut','bois bois2 boisc brun') for n in('Barbelés','Barrière en bois','Caisse','Tonneau')},'Étal de marché':{**_t('bois brut','bois bois2 boisc brun'),**_t('toile','rouge creme'),**_t('fruit','orange vertc')},'Bibliothèque':{**_t('cuir','bleu bordeaux marine mur1 olive rouge vertf'),'creme':'papier'},
 'Coffre au trésor':{**_t('bois manié','bois bois2'),'noir':'fer'},'Coffre fermé':{**_t('bois manié','bois bois2'),'noir':'fer'},'Horloge comtoise':{'creme':'céramique','noir':'fer'},'Lampadaire':{'noirc':'fer'},'Lit':_t('coton','blanc bleu creme'),'Lit à baldaquin':{**_t('coton','blanc creme'),'bordeaux':'velours'},'Miroir':{'verre':'verre'},'Podium':{'marine':'laque','cuivre':'laiton'},
 'Sacs de sable':_t('toile','boisc2 sable2'),'Scène de théâtre':{**_t('velours','bordeaux rouge'),**_t('parquet','bois bois2')},'Table de banquet':_t('coton','creme rouge'),'Tableau encadré':_t('laque','gris marine peau2 rouge'),'Tapis rouge':{'rouge':DR},'Tribune du juge':{'bordeaux':'velours'},'Trône':{**_t('velours','bordeaux rouge'),'bleu':'laque'},
 'Arbre mort':{'grisf':'écorce'},'Bouleau':_t('écorce','blanc noirc'),'Buisson fleuri':_t(FL,'blanc jaune lilas'),'Bulbe de tulipe':_t('fruit','brun2 creme'),'Cactus':{'jaune':'corne'},'Champ de tulipes':_t(FL,'blanc jaune orange rouge violet'),'Champignon':{'rouge':'fruit',**_t(FL,'blanc creme')},'Marguerite':_t(FL,'blanc jaune'),'Tournesol':{'jaune':FL},'Tulipe flammée':_t(FL,'blanc rouge'),'Tulipe jaune':{'jaune':FL},'Tulipe rouge':{'rouge':FL},'Tulipe violette':{'violet':FL},
 'Blé':_t('chaume','chaume dore'),'Montagne enneigée':{'grisf':'roche'},'Volcan':{'sombre':'roche','gris':'nuage'},**{n:_t('roche','pierre2 pierre3') for n in('Cailloux','Rocher','Gros rocher','Feu de camp')},**{n:_t('nuage','blanc gris grisf') for n in('Nuage','Nuage long',"Nuage d'orage",'Fumée')},'Croissant de lune':{'jaune':'pictogramme'},'Étoile':{'jaune':'pictogramme'},'Soleil':{'orange':'pictogramme'},
 'Appareil photo ancien':{**_t('bois ciré','bois brun2'),'brun':'cuir'},'Assiette et couverts':{'blanc':'céramique'},'Baguettes':_t('pain','boisc creme'),'Pain':_t('pain','boisc creme'),'Bannière':{'bleu':DR},'Drapeau blanc':{'blanc':DR},'Drapeau français':_t(DR,'blanc marine rouge'),'Drapeau rouge':{'rouge':DR},'Bombe':{'noirc':'fer','creme':'corde'},'Boulet de prisonnier':{'noirc':'fer'},'Boulets de canon':{'noirc':'fer'},'Mitrailleuse 1930':{'noirc':'fer'},'Bouclier':_t('peinture','bleu creme'),
 'Boussole':{'creme':'céramique'},'Bouteille':{'vertf':'verre','boisc':'bois brut','creme':'papier'},'Cadeau':{'bleu':'plastique','jaune':'soie'},'Cadenas':{'noirc':'suie'},'Calice':{'bordeaux':'eau','rouge':'laque'},'Carte au trésor':_t('papier','brun rouge vertc'),'Chope de bière':{'blanc':'neige'},'Couronne':_t('laque','bleu rouge'),'Fiole':{'boisc':'bois brut','vertc':'eau'},'Fromage':_t('fromage','jaune mur1'),'Globe terrestre':_t('laque','bleu vert'),
 'Journal':_t('papier','creme gris grisf noirc'),'Lanterne':{'noirc':'fer'},'Lettre scellée':{'rouge':'cire'},**{n:{**_t('cuir','bordeaux bleu rouge vertf mur1'),**_t('papier','creme grisf')} for n in('Livre fermé','Livre ouvert','Pile de livres')},'Longue-vue':{'brun':'cuir'},'Luth':{**_t('bois ciré','bois2 boisc brun'),'creme':'os'},'Maillet de juge':_t('bois ciré','brun brun2'),'Médaille':{**_t('soie','bleu rouge'),'jaune':'laiton'},'Mégaphone':_t('plastique','blanc noirc rouge'),
 'Ordinateur portable':{**_t('écran','bleu noirc'),**_t('plastique','blanc gris')},'Pancarte vierge':{'bois2':'bois brut','creme':'peinture'},'Panier de pommes':{**_t('bois brut','boisc brun2'),'rouge':'fruit','vertc':'feuillage'},'Panneau directionnel':_t('bois brut','bois brun'),'Parapluie':{**_t('toile enduite','bordeaux rouge'),'noirc':'fer'},'Parchemin':{'rouge':'soie'},"Pièce d'or":{'jaune':'laiton'},'Plume et encrier':{**_t('plumage','blanc creme'),'marine':'verre'},'Poisson':{**_t('poisson','blanc gris grisf'),'noir':'oeil'},
 'Poulet rôti':{'cuivre':'fruit','creme':'céramique','vert':'feuillage'},"Sac d'or":{'boisc':'toile','brun':'cuir'},'Smartphone':_t('écran','bleu ciel jaune noirc orange rouge vert violet'),'Tambour':{**_t('cuir','blanc creme'),'rouge':'laque','boisc':'bois ciré'},'Torche':{'brun':'bois brut'},'Trophée':{'brun':'bois ciré'},'Téléphone à cadran':_t('plastique','creme noirc'),'Valise':_t('cuir','brun brun2'),"Écran d'ordinateur":{'ciel':'écran','noirc':'plastique'},'Épée':{'brun':'cuir'},'Pelle':{'brun':'bois manié'},
 'Moine':{'brun':DR},'Encapuchonné':{'sombre':DR},'Soldat XVIIe':_t(DR,'sombre mur1'),'Paysanne':{'mur2':DR},'Égyptien':{'bleu':'laque'},'Pirate':{'noir':'cuir'},'Scientifique':{'gris':'plastique'},'Journaliste':{'brun2':DR,'boisc':DR},'Paysan':{'brun2':DR},'Vieil homme':{'brun2':DR},'Viking':{'brun2':DR},'Médecin de la peste':{'boisc':'cuir','trou':'verre'},'Roi':{'bleu':'soie','bordeaux':'velours'},'Reine':{'vertf':'soie'},'Noble':{'marine':'soie'},'Bourgeoise':{'violet':'soie'},'Danseuse':{'orange':'soie'},'Évêque':{'bordeaux':'soie'},'Mousquetaire':{'jaune':'soie'},'Astronaute':{**_t('toile enduite','blanc grisc grisf orange'),'rouge':'plastique'},
 'Cochon':_t('peau','peau1 mur2'),'Rat':{'peau2':'peau'},'Éléphant':_t('pelage','gris'),'Mouton':{'ivoire':DR},'Émeu':{'ciel':'peau','orange':'oeil'},'Chien':{'rouge':'cuir'},
 'Ampoule':{'jaune':'verre','noirc':'plastique'},'Gouttes de sueur':{'ciel':'eau'},'Explosion':{'blanc':'nuage'}}
OISEAUX='Canard Coq Corbeau Mouette Pigeon Poule Émeu'.split();CHEVEUX='chatain blond roux noir gris grisc blanc'.split()
# Proche de la caméra : ce qu'on tient, ce sur quoi on marche ou s'assied, les tenues. Les façades et les grands véhicules restent sans carte.
PRES=('Accessoires','Mobilier','Décors','Personnages');AUSSI={'Puits','Barque','Vélo','Charrette','Cailloux','Rocher','Gros rocher','Feu de camp'};SANS={'Bateau en silhouette'}
CARTE_OBJET={'Ponton':{'bois brut':H(.40)},'Escalier':{'pavé':('passage',.24)},'Puits':{'bois brut':P(.20)}}
MIN=.004   # m² : plus petite pièce qui mérite une carte
def matiere(cat,nom,c,g='',aire=1,zmax=9):   # g : os de la pièce · aire : de la pièce (m²) · zmax : son point haut (m)
    if cat=='Personnages':
        if g=='Yeux':return'oeil'
        if g=='Bouche':return'muqueuse'
        if c.startswith('peau'):return'peau'
        if g.startswith('Tibia') and zmax<.13:return{'metal':'acier','dore':'laiton','chaume':'chaume','grisf':'caoutchouc'}.get(c,'cuir ciré')
        if g=='Tete':
            t={('Cuisinier','blanc'):'coton',('Astronaute','blanc'):'plastique',('Évêque','creme'):'soie',('Soldat 1915','olive'):'tôle peinte',('Ouvrier de chantier','jaune'):'plastique',('Samouraï','noirc'):'laque',('Sénateur romain','vert'):'feuillage',('Chevalier','rouge'):'plumage',('Légionnaire','rouge'):'pelage',('Noble','creme'):'plumage',('Mousquetaire','creme'):'plumage'}.get((nom,c))
            if t:return t
            if nom in('Roi','Reine') and c in('rouge','bleu'):return'laque'
            if nom=='Pharaon' and c in('bleu','dore'):return'coton'   # némès
            if c in CHEVEUX or c=='sombre' and nom not in('Encapuchonné','Soldat XVIIe'):return'cheveux'
        if g.startswith('Sourcil'):return'cheveux'
        if g=='MainD':return{'brun':'bois manié','rouge':'laque'}.get(c) or FIXE.get(c) or 'bois manié'
        if g.startswith('Jambe') or g.startswith('Tibia'):
            if c in('brun','brun2','sombre'):return'laine'
        if c=='dore' and aire>.2 and g=='Corps' and nom in('Évêque','Reine'):return'soie'
        if nom in('Roi','Reine') and c in('blanc','noir'):return'pelage'   # hermine
        if c in('blanc','creme') and c not in PAR_OBJET.get(nom,{}):return'coton'
        if nom=='Samouraï' and c=='rouge' or nom=='Samouraï' and c=='noirc' and g=='Corps':return'laque'
    if cat=='Animaux' and c not in PAR_OBJET.get(nom,{}):
        if c in('noir','blanc') and aire<.02 and g=='Tete':return'oeil'
        if nom in OISEAUX:
            if g.startswith('Patte') or c in('orange','jaune') or c in('noirc','grisf') and g=='Tete' and aire<.05 and nom!='Corbeau' or nom=='Corbeau' and c=='grisf':return'corne'
            return'peau' if c=='rouge' else'plumage'
        if g.startswith('Patte') and zmax<.12 and nom not in('Chat','Chien','Rat'):return'corne'
        if c.startswith('peau'):return'peau'
        if c=='os':return'os'
        if g=='Tete' and c in('creme','grisf') and nom in('Vache','Chèvre') and aire<.06:return'corne'
    o=PAR_OBJET.get(nom,{})
    if nom=='Étal de marché' and c=='rouge' and aire<.2:return'fruit'
    if c in o:return o[c]
    k=PAR_CAT.get(cat,{})
    if cat in('Animaux','Nature') and c in k:return k[c]
    return FIXE[c] if c in FIXE else k.get(c)
def carte(cat,nom,m):
    if cat not in PRES and nom not in AUSSI or nom in SANS:return None
    c=CARTE_OBJET.get(nom,{}).get(m,MATIERES[m][2])
    return c

# ---------- groupe de nœuds
def _groupe():
    g=bpy.data.node_groups.get(GROUPE)
    if g:return g
    pres=bpy.data.node_groups.get(LOIN) or R._groupe(LOIN,PROP);g=bpy.data.node_groups.new(GROUPE,'ShaderNodeTree');N=g.nodes;L=g.links.new
    def ent(n,v,a=0,b=1):s=g.interface.new_socket(n,in_out='INPUT',socket_type='NodeSocketFloat');s.default_value=v;s.min_value=a;s.max_value=b
    for q in(('Roughness avant',.7),('Roughness de la matière',.7),('Avec usure',.7),('Carte',.5),('Force de la carte',0),('Détail (m)',.02,0,10),('Bords polis',0),('Selon la hauteur',0)):ent(*q)
    g.interface.new_socket('Roughness',in_out='OUTPUT',socket_type='NodeSocketFloat');E=N.new('NodeGroupInput').outputs;O=N.new('NodeGroupOutput')
    def M(op,a,b=0,c=0,cl=False):
        n=N.new('ShaderNodeMath');n.operation=op;n.use_clamp=cl
        for i,v in enumerate((a,b,c)):
            if isinstance(v,bpy.types.NodeSocket):L(v,n.inputs[i])
            else:n.inputs[i].default_value=v
        return n.outputs[0]
    s=N.new('ShaderNodeAttribute');s.attribute_type='VIEW_LAYER';s.attribute_name=PROP;s.label='Interrupteur';on=M('ADD',s.outputs['Fac'],M('SUBTRACT',1,s.outputs['Alpha']),cl=True)   # case absente : brillance visible
    z=N.new('ShaderNodeAttribute');z.attribute_type='GEOMETRY';z.attribute_name=ZONE;z=z.outputs['Fac'];f=N.new('ShaderNodeGroup');f.node_tree=pres;L(E['Force de la carte'],f.inputs[0]);L(E['Détail (m)'],f.inputs[1])
    c=M('MULTIPLY_ADD',E['Carte'],2,-1);c=M('MULTIPLY',c,M('SUBTRACT',1,M('MULTIPLY',E['Selon la hauteur'],M('SUBTRACT',1,z))));c=M('MAXIMUM',M('SUBTRACT',c,M('MULTIPLY',E['Bords polis'],z)),-1)
    r=M('ADD',E['Avec usure'],M('MULTIPLY',on,M('SUBTRACT',E['Roughness de la matière'],E['Roughness avant'])));r=M('ADD',r,M('MULTIPLY',f.outputs[0],c));bas=M('MULTIPLY',on,.03);L(M('MINIMUM',M('MAXIMUM',r,bas),1),O.inputs[0])
    for i,n in enumerate(N):n.location=(200*(i//4),-180*(i%4))
    return g
def _image(n,dossier):
    n='brillance_'+n;i=bpy.data.images.get(n)
    if not i:i=bpy.data.images.load(os.path.join(dossier,n+'.png'));i.name=n;i.colorspace_settings.name='Non-Color'
    return i
def textures(dossier):
    os.makedirs(dossier,exist_ok=True)
    for n in CARTES:
        if not os.path.exists(os.path.join(dossier,f'brillance_{n}.png')):brillance_textures.ecrire(n,dossier)
def variante(m,mat,ca,dossier,sol=False,r=None):   # sol : carte calée sur le monde, continue d'une dalle à l'autre
    v=MATIERES[mat][0] if r is None else r;nom=f"{m.name.split('.')[0]} brillance {mat}"+(f' {ca[0]} {round(100*ca[1])}' if ca else'')+(' monde' if ca and sol else'');x=bpy.data.materials.get(nom)
    if x:return x
    x=m.copy();x.name=nom;nt=x.node_tree;b=next(k for k in nt.nodes if k.type=='BSDF_PRINCIPLED');s=b.inputs['Roughness'];av=nt.nodes.get('Usure');av=av.inputs['Rugosité'].default_value if av else s.default_value;g=nt.nodes.new('ShaderNodeGroup');g.node_tree=_groupe();g.name=g.label=GROUPE;g.width=210;g.location=(b.location.x-40,b.location.y+330);i=g.inputs;L=nt.links.new
    i['Roughness avant'].default_value=av;i['Roughness de la matière'].default_value=v
    if s.is_linked:L(s.links[0].from_socket,i['Avec usure'])
    else:i['Avec usure'].default_value=av
    if ca:
        n,f=ca;T=CARTES[n];t=nt.nodes.new('ShaderNodeTexImage');t.image=_image(n,dossier);t.interpolation='Linear';t.extension='REPEAT';t.name=t.label='Carte de brillance';t.location=(g.location.x-320,g.location.y);i['Force de la carte'].default_value=f;i['Détail (m)'].default_value=T[2];i['Bords polis'].default_value=.55 if n=='poli' else 0;i['Selon la hauteur'].default_value=1 if n=='humide' else 0
        if sol:p=nt.nodes.new('ShaderNodeNewGeometry');u=nt.nodes.new('ShaderNodeVectorMath');u.operation='SCALE';u.inputs['Scale'].default_value=1/T[0];L(p.outputs['Position'],u.inputs[0]);p.location=(t.location.x-400,t.location.y);u.location=(t.location.x-200,t.location.y)
        else:u=nt.nodes.new('ShaderNodeUVMap');u.uv_map=UV;u.location=(t.location.x-200,t.location.y)
        L(u.outputs[0],t.inputs[0]);L(t.outputs[0],i['Carte'])
    L(g.outputs[0],s);return x
# ---------- géométrie
def zones(d,nom,ch,mi):   # par coin de face : 1 sur les arêtes et les pièces fines (poli), 1 en bas et sur les faces tournées vers le ciel (humidité)
    nb=_lire(d.polygons,'loop_total',1,np.int32);lf=np.repeat(np.arange(len(nb)),nb);A=_lire(d.polygons,'area',1).astype(float);N=_lire(d.polygons,'normal',3).astype(float);C=_lire(d.polygons,'center',3).astype(float);co=_lire(d.vertices,'co',3).astype(float);lv=_lire(d.loops,'vertex_index',1,np.int32);le=_lire(d.loops,'edge_index',1,np.int32)
    o=np.argsort(le,kind='stable');e=le[o];f=lf[o];p=np.nonzero(e[1:]==e[:-1])[0];a,b=f[p],f[p+1];ev=_lire(d.edges,'vertices',2,np.int32)[e[p]];lg=np.linalg.norm(co[ev[:,0]]-co[ev[:,1]],axis=1)
    th=np.arccos(np.clip((N[a]*N[b]).sum(1),-1,1))*np.where(((C[b]-C[a])*N[a]).sum(1)<0,1,-1);k=np.zeros(len(nb));np.add.at(k,a,th*lg);np.add.at(k,b,th*lg);k=k/np.maximum(2*A,1e-9)   # courbure moyenne de la face, en 1/m
    t=np.clip((k-10)/30,0,1);z=(t*t*(3-2*t))[lf]
    hum=np.array([bool(c and c[1] and c[1][0]=='humide') for c in ch])[mi][lf]
    if hum.any():
        if nom.startswith('Sol '):z[hum]=1
        else:h=co[lv][:,2];z0,z1=h.min(),h.max();u=np.clip((N[lf][:,2]-.6)/.3,0,1);z[hum]=np.maximum(np.clip(1-(h-z0)/max(.05,min(.9,.75*(z1-z0))),0,1),.9*u)[hum]
    if ZONE in d.attributes:d.attributes.remove(d.attributes[ZONE])
    d.attributes.new(ZONE,'FLOAT','CORNER').data.foreach_set('value',z.astype(np.float32))
def poser(o,nom,classe,cartes,dossier,sol=False,rug=None):   # classe(couleur, os, aire, zmax) -> matière · cartes(matière) -> (carte, force) ou None
    d=o.data;cle=R.ilots(d);A=_lire(d.polygons,'area',1).astype(float);mi=_lire(d.polygons,'material_index',1,np.int32);nb=_lire(d.polygons,'loop_total',1,np.int32);lf=np.repeat(np.arange(len(nb)),nb);lv=_lire(d.loops,'vertex_index',1,np.int32);z=_lire(d.vertices,'co',3)[:,2];os_=[g.name for g in o.vertex_groups];vg=np.array([v.groups[0].group if v.groups else -1 for v in d.vertices])
    u,f0,inv=np.unique(cle,return_index=True,return_inverse=True);ai=np.bincount(inv,A);zm=np.full(len(u),-1e9);np.maximum.at(zm,inv[lf],z[lv]);deb=_lire(d.polygons,'loop_start',1,np.int32);dep={};ch=[None]*len(d.materials);nouv=mi.copy()
    for i,f in enumerate(f0):
        s=int(mi[f]);m=d.materials[s] if s<len(d.materials) else None
        if not m or ' brillance ' in m.name or not any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes):continue
        g=vg[lv[deb[f]]];c=classe(m.name.split('.')[0].split(' usure')[0].split(' relief')[0].removeprefix('B_'),os_[g] if 0<=g<len(os_) else'',ai[i],zm[i])
        if not c:continue
        ca=cartes(c);dep.setdefault((s,c,ca if ca and ai[i]>=MIN else None),[]).append(i)
    pris=set();n=0;orig=list(d.materials)
    for (s,c,ca),L in sorted(dep.items(),key=lambda x:-ai[x[1]].sum()):
        t=s
        if s in pris or not np.isin(inv[mi==s],[i for q,l in dep.items() if q[0]==s for i in l]).all():d.materials.append(None);ch.append(None);t=len(d.materials)-1
        pris.add(s);d.materials[t]=variante(orig[s],c,ca,dossier,sol,rug and rug.get(c));ch[t]=(c,ca);nouv[np.isin(inv,L)]=t;n+=1
    if not n:return 0
    d.polygons.foreach_set('material_index',nouv);av={t:(c[1][0],) for t,c in enumerate(ch) if c and c[1]}
    if av:
        zones(d,nom,ch,nouv)
        if not sol:R.deplier(d,av,nom,UV,CARTES)
    return n
def miroir(o):   # tain : devient un vrai miroir quand la scène porte la case « Reflets de la scène », cochée par bibliotheque.reflets()
    for q in o.material_slots:
        if q.material and ' brillance verre' in q.material.name:
            m=q.material.copy();m.name='B_miroir brillance miroir doigts 30';q.material=m;N,L=m.node_tree.nodes,m.node_tree.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
            a=N.new('ShaderNodeAttribute');a.attribute_type='VIEW_LAYER';a.attribute_name='Reflets de la scène';x=N.new('ShaderNodeMix');x.data_type='RGBA';x.label='Verre ou tain';x.inputs[6].default_value=b.inputs['Base Color'].default_value;x.inputs[7].default_value=(.90,.93,.92,1)
            L.new(a.outputs['Fac'],x.inputs[0]);L.new(x.outputs[2],b.inputs['Base Color']);L.new(a.outputs['Fac'],b.inputs['Metallic']);a.location=(-700,300);x.location=(-400,300)
def habiller(o,nom,cat,dossier):
    if o.type!='MESH' or not len(o.data.polygons):return 0
    n=poser(o,nom,lambda c,g,a,z:matiere(cat,nom,c,g,a,z),lambda m:carte(cat,nom,m),dossier,nom.startswith('Sol '))
    if nom=='Miroir':miroir(o)
    return n
def case(S):
    S[PROP]=True;S.id_properties_ui(PROP).update(description='Roughness propre à chaque matière, avec traces de doigts, zones polies et humidité de près. Décocher pour revoir la brillance uniforme.')
def chemins(vers='//Textures/'):
    for i in bpy.data.images:
        if i.name.startswith('brillance_'):i.filepath=vers+i.name.split('.')[0]+'.png'
if __name__=='__main__':
    I=json.load(open(os.path.join(ICI,'..','..','..','Bibliothèque','index.json'),encoding='utf-8'));a=sys.argv[sys.argv.index('--')+1:];s=os.path.abspath(a[0]);T=os.path.join(os.path.dirname(s),'Textures');textures(T);faits=[]
    for c in bpy.data.collections:
        if c.name in I and sum(habiller(o,c.name,I[c.name]['categorie'],T) for o in c.objects):faits.append(c.name)
    print('##',os.path.basename(bpy.data.filepath),len(faits),'objets, matières',sum(' brillance ' in m.name for m in bpy.data.materials),'dont avec carte',sum(m.node_tree and 'Carte de brillance' in m.node_tree.nodes for m in bpy.data.materials))
    if faits:
        case(bpy.context.scene);bpy.ops.outliner.orphans_purge(do_recursive=True);chemins()
        bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=s,compress=True,relative_remap=False)
