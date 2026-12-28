"""Réutiliser les objets de la bibliothèque dans une scène.

    from bibliotheque import *
    m = prendre('Marchand', (0, 0, 0), rz=20)        # pose un objet, rz en degrés, s = échelle
    jouer(m, 'Perso_Parle', debut=1, fin=120)         # animation en boucle
    tenir(m, prendre('Tulipe rouge'))                 # met un objet dans la main
    aller(m, (0, 0, 0), (3, 0, 0), 1, 72)             # marche d'un point à un autre
    foule(['Paysan', 'Paysanne'], [(x, 2, 0) for x in range(5)], 'Perso_Acclame')
"""
import bpy,json,os,random
from math import radians,atan2,degrees
from mathutils import Matrix,Vector
ICI=os.path.dirname(os.path.abspath(__file__))
DOSSIER=next((d for d in(ICI,os.path.join(ICI,'..'),os.path.join(ICI,'..','..','Bibliothèque')) if os.path.exists(os.path.join(d,'index.json'))),ICI)
INDEX=json.load(open(os.path.join(DOSSIER,'index.json'),encoding='utf-8'));ANIMS=INDEX.pop('_animations');_m={}
def chercher(mot):return[n for n,i in INDEX.items() if mot.lower() in(n+' '+i['categorie']).lower()]
def _charger(nom):
    if nom not in INDEX:raise KeyError(f"« {nom} » absent. Proches : {chercher(nom[:4])[:8]}")
    if nom in _m:
        try:_m[nom].name;return _m[nom]
        except ReferenceError:pass
    avant=set(bpy.data.materials)
    with bpy.data.libraries.load(os.path.join(DOSSIER,INDEX[nom]['fichier'])) as(a,b):b.collections=[nom]
    c=b.collections[0];c.asset_clear()
    for m in set(bpy.data.materials)-avant:      # une seule copie de chaque matière
        base=m.name.split('.')[0]
        if base!=m.name and base in bpy.data.materials:m.user_remap(bpy.data.materials[base]);bpy.data.materials.remove(m)
    _m[nom]=c;return c
def prendre(nom,loc=(0,0,0),rz=0,s=1,collection=None):
    c=_charger(nom);dest=collection or bpy.context.scene.collection;cop={}
    for o in c.objects:n=o.copy();cop[o]=n;dest.objects.link(n)
    for o,n in cop.items():
        if o.parent in cop:n.parent=cop[o.parent]
        for m in n.modifiers:
            if m.type=='ARMATURE' and m.object in cop:m.object=cop[m.object]
    r=next(n for n in cop.values() if n.parent is None);r.location=loc;r.rotation_euler=(0,0,radians(rz));r.scale=[k*s for k in r.scale];r['objet']=nom;return r
def _action(nom):
    if nom not in ANIMS:raise KeyError(f"Animation « {nom} » absente. Disponibles : {list(ANIMS)}")
    a=bpy.data.actions.get(nom)
    if not a:
        with bpy.data.libraries.load(os.path.join(DOSSIER,ANIMS[nom]['fichier'])) as(x,b):b.actions=[nom]
        a=b.actions[0]
    return a
def jouer(r,anim,debut=1,fin=None,vitesse=1,decalage=0):
    """Pose l'animation en boucle. Des appels successifs s'enchaînent sur la même ligne de temps."""
    a=_action(anim);n=ANIMS[anim]['images'];ad=r.animation_data or r.animation_data_create();fin=fin or debut+n/vitesse;t=ad.nla_tracks.new();t.name=anim
    b=t.strips.new(anim,int(debut),a)
    if hasattr(b,'action_slot') and len(a.slots):b.action_slot=a.slots[0]
    b.scale=1/vitesse;b.action_frame_start=1;b.action_frame_end=1+n;b.repeat=max(.01,(fin-debut)*vitesse/n);b.extrapolation='NOTHING';b.blend_type='REPLACE'
    if decalage and fin-debut>2*n:b.frame_start_ui=debut-decalage%n
    return r
def aller(r,a,b,debut,fin,anim=None,vitesse=1):
    """Déplace un personnage ou un animal d'un point à un autre en marchant."""
    d=Vector(b)-Vector(a);rz=degrees(atan2(d.y,d.x))+90;r.rotation_euler=(0,0,radians(rz))
    for f,p in((debut,a),(fin,b)):r.location=p;r.keyframe_insert('location',frame=f)
    act=r.animation_data.action
    for l in act.layers:
        for s in l.strips:
            for bag in s.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
    if anim is None:
        c=INDEX[r['objet']];anim='Perso_Marche' if c['categorie']=='Personnages' else('Oiseau_Marche' if 'AileG' in r.pose.bones else 'Quadrupède_Marche')
    return jouer(r,anim,debut,fin,vitesse)
def tenir(r,objet,main='D',loc=(0,0,0),rot=(0,0,0)):
    """Attache un objet à la main d'un personnage (D : sa main droite, G : sa gauche)."""
    b=r.data.bones['Main'+main];objet.parent=r;objet.parent_type='BONE';objet.parent_bone=b.name
    objet.matrix_parent_inverse=Matrix.Translation((0,-b.length,0));objet.location=loc;objet.rotation_euler=[radians(x) for x in rot];return objet
def foule(noms,places,anim='Perso_Repos',debut=1,fin=240,vers=None,graine=1):
    """Remplit des places avec des personnages variés, légèrement désynchronisés."""
    g=random.Random(graine);L=[]
    for i,p in enumerate(places):
        rz=g.uniform(-12,12)+(degrees(atan2(vers[1]-p[1],vers[0]-p[0]))+90 if vers else 0);r=prendre(noms[i%len(noms)],p,rz);jouer(r,anim,debut-g.randint(0,20),fin,g.uniform(.9,1.1));L.append(r)
    return L
def pave(nom,nx,ny,centre=(0,0,0)):
    """Répète une dalle de 4 x 4 (sols de la catégorie Décors)."""
    return[prendre(nom,(centre[0]+4*(i-(nx-1)/2),centre[1]+4*(j-(ny-1)/2),centre[2])) for i in range(nx) for j in range(ny)]
