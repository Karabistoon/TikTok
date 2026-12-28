# Construit la bibliothèque : un fichier .blend par catégorie, des vignettes, un index et des planches.
# Usage : python3 construire.py DOSSIER [catégorie ...]      (module bpy, ou : blender -b --python construire.py -- DOSSIER)
import sys,os,json,uuid;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from outils import *;import rendu,vivants,objets3,usure_bibliotheque as usure,relief_bibliotheque as relief,brillance_bibliotheque as brillance,modeles_bibliotheque as modeles,translucide_bibliotheque as translucide
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
D=os.path.abspath(arg[0]);seul=arg[1:];VI=os.path.join(D,'Vignettes');os.makedirs(VI,exist_ok=True);TX=os.path.join(D,'Textures')
CATS={'Personnages':vivants.PERSOS,'Animaux':vivants.ANIM,**{k:v for k,v in CAT.items()}}
FICH={'Personnages':'personnages','Animaux':'animaux','Bâtiments':'batiments','Mobilier':'mobilier','Véhicules':'vehicules','Nature':'nature','Accessoires':'accessoires','Symboles':'symboles','Décors':'decors'}
idc=lambda c:str(uuid.uuid5(uuid.NAMESPACE_URL,'tiktok-coucou/'+c))
open(os.path.join(D,'blender_assets.cats.txt'),'w').write('VERSION 1\n\n'+''.join(f'{idc(c)}:{c}:{c}\n' for c in list(CATS)+['Animations']))
def nomf(n):
    import unicodedata;return''.join(ch if ch.isalnum() else '-' for ch in unicodedata.normalize('NFD',n) if not unicodedata.combining(ch)).strip('-').lower()
def navire_vasa():
    src=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','Épisodes','01 - Le Vasa','vasa_quai.blend')
    with bpy.data.libraries.load(src) as(a,b):b.objects=[n for n in a.objects]
    e=next(o for o in b.objects if o.name.startswith('Vasa'));P=[o for o in b.objects if o.parent==e and o.type=='MESH'];C=bpy.context.scene.collection
    for o in P:C.objects.link(o);o.parent=None;o.matrix_world=Matrix();o.select_set(True)
    bpy.context.view_layer.objects.active=P[0];bpy.ops.object.join();o=P[0];o.name='Vasa';o.data.name='Vasa';o.data.transform(Matrix.Rotation(-pi/2,4,'Z')@Matrix.Translation((0,0,1.3)));C.objects.unlink(o)
    for x in b.objects:
        try:
            if x!=o:bpy.data.objects.remove(x)
        except ReferenceError:pass
    for a_ in list(bpy.data.actions):bpy.data.actions.remove(a_)
    o.vertex_groups.clear();return o
p_index=os.path.join(D,'index.json');index=json.load(open(p_index)) if os.path.exists(p_index) else {}
for cat,L in CATS.items():
    if seul and cat not in seul:continue
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;cam,aides=rendu.scene();L=list(L);faits=[];usure.case(S);relief.textures(TX);relief.case(S);brillance.textures(TX);brillance.case(S);modeles.case(S);translucide.case(S);S[relief.FOCALE]=70/36*256   # vignettes : objectif de 70 mm, 256 pixels
    if cat=='Véhicules':L.append(('Vasa',navire_vasa))
    for i,(nom,f) in enumerate(L):
        r=f();obs=r if isinstance(r,list) else [r];c=bpy.data.collections.new(nom);S.collection.children.link(c)
        for o in obs:c.objects.link(o);usure.habiller(o,nom,cat);relief.habiller(o,nom,cat,TX);brillance.habiller(o,nom,cat,TX);usure.tenue(o,nom,cat);translucide.habiller(o,nom,cat);modeles.habiller(o,nom)
        if cat in('Personnages','Animaux') and i==0:pass
        img=os.path.join(VI,nomf(nom)+'.png');rendu.vignette(obs,cam,img);bb=[o.matrix_world@V(q) for o in obs if o.type=='MESH' for q in o.bound_box];t=[max(q[k] for q in bb)-min(q[k] for q in bb) for k in range(3)]
        c.hide_render=True;faits.append((nom,c,obs,img,t));index[nom]=dict(fichier=FICH[cat]+'.blend',categorie=cat,taille=[round(x,2) for x in t],vignette=nomf(nom)+'.png')
    if cat=='Personnages':vivants.actions_perso(faits[0][2][0])
    if cat=='Animaux':
        q=next(x for x in faits if x[0]=='Cheval brun')[2][0];b=next(x for x in faits if x[0]=='Émeu')[2][0];vivants.actions_animal(q,b)
    for nom,c,obs,img,t in faits:
        for o in obs:
            if o.type=='ARMATURE':
                o.animation_data_clear()
                for b in o.pose.bones:b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
    for o in aides:bpy.data.objects.remove(o)
    # présentation en rangées, avec point d'insertion au pied de chaque objet
    x=y=h=0;W=max(12,sum(f[4][0]+.6 for f in faits)/max(3,sqrt(len(faits))*.8))
    for nom,c,obs,img,t in faits:
        l,p=t[0]+.6,t[1]+.8
        if x+l>W:x=0;y+=h;h=0
        r=obs[0];r.location=(x+l/2,y+p/2,0);c.instance_offset=r.location;x+=l;h=max(h,p);c.hide_render=False
        c.asset_mark();c.asset_data.catalog_id=idc(cat);c.asset_data.author='Coucou';c.asset_data.tags.new(cat)
        with bpy.context.temp_override(id=c):bpy.ops.ed.lib_id_load_custom_preview(filepath=img)
    for a in bpy.data.actions:
        a.asset_mark();a.asset_data.catalog_id=idc('Animations')
        index.setdefault('_animations',{})[a.name]=dict(fichier=FICH[cat]+'.blend',images=int(a.frame_end-a.frame_start))
    for w in list(bpy.data.worlds):bpy.data.worlds.remove(w)
    del S[relief.FOCALE];bpy.ops.outliner.orphans_purge(do_recursive=True);relief.chemins();brillance.chemins();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,FICH[cat]+'.blend'),compress=True,relative_remap=False);print('#',cat,len(faits),round(os.path.getsize(os.path.join(D,FICH[cat]+'.blend'))/1e6,2),'Mo',flush=True)
    json.dump(index,open(p_index,'w'),ensure_ascii=False,indent=1)
