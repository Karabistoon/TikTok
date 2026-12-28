# Ajoute (ou remplace) quelques objets dans la bibliothèque existante, sans reconstruire les autres.
# Usage, depuis la racine du projet : blender -b -P Blender/scripts/bibliotheque/ajouter.py -- Bibliothèque "Mitrailleuse 1930" "Clôture grillagée"
# Les objets se décrivent comme les autres, dans objets3.py. Le catalogue (Catalogue.md) se complète à la main ; les planches se refont avec planches.py.
# Usure, relief, brillance, lumière traversante et arêtes se posent d'office, d'après la couleur et la catégorie. Si une matière est fausse (pneu en tôle, siège en bois),
# la préciser dans la table PAR_OBJET du script concerné (usure_, relief_ ou brillance_bibliotheque.py), puis relancer.
import sys,os,json,uuid;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from outils import *;import rendu,objets3,usure_bibliotheque as usure,relief_bibliotheque as relief,brillance_bibliotheque as brillance,modeles_bibliotheque as modeles,translucide_bibliotheque as translucide
arg=sys.argv[sys.argv.index('--')+1:];D=os.path.abspath(arg[0]);noms=arg[1:];TX=os.path.join(D,'Textures');VI=os.path.join(D,'Vignettes');os.makedirs(VI,exist_ok=True)
FICH={'Bâtiments':'batiments','Mobilier':'mobilier','Véhicules':'vehicules','Nature':'nature','Accessoires':'accessoires','Symboles':'symboles','Décors':'decors'}
def nomf(n):
    import unicodedata;return''.join(ch if ch.isalnum() else '-' for ch in unicodedata.normalize('NFD',n) if not unicodedata.combining(ch)).strip('-').lower()
p=os.path.join(D,'index.json');index=json.load(open(p,encoding='utf-8'))
for cat,L in CAT.items():
    L=[(n,f) for n,f in L if n in noms]
    if not L:continue
    F=os.path.join(D,FICH[cat]+'.blend');bpy.ops.wm.open_mainfile(filepath=F);S=bpy.context.scene;avant={c.name for c in bpy.data.collections if c.asset_data}
    for nom,f in L:
        if nom in bpy.data.collections:
            c=bpy.data.collections[nom]
            for o in list(c.objects):bpy.data.objects.remove(o)
            bpy.data.collections.remove(c)
        cat_id=next(c.asset_data.catalog_id for c in bpy.data.collections if c.asset_data)
        o=f();c=bpy.data.collections.new(nom);S.collection.children.link(c);c.objects.link(o)
        usure.habiller(o,nom,cat);relief.habiller(o,nom,cat,TX);brillance.habiller(o,nom,cat,TX);usure.tenue(o,nom,cat);translucide.habiller(o,nom,cat);modeles.habiller(o,nom)
        bpy.context.view_layer.update();b=[o.matrix_world@V(q) for q in o.bound_box];t=[max(q[k] for q in b)-min(q[k] for q in b) for k in range(3)]
        img=os.path.join(VI,nomf(nom)+'.png');T=bpy.data.scenes.new('Vignette');av=set(bpy.data.objects);bpy.context.window.scene=T
        for m in(usure,relief,brillance,modeles,translucide):m.case(T)
        T[relief.FOCALE]=70/36*256;cam,aides=rendu.scene();T.collection.children.link(c);rendu.vignette([o],cam,img);T.collection.children.unlink(c);bpy.context.window.scene=S
        for x in set(bpy.data.objects)-av:bpy.data.objects.remove(x)
        w=T.world;bpy.data.scenes.remove(T);bpy.data.worlds.remove(w)
        y=max((x.matrix_world@V(q)).y for x in S.objects if x!=o for q in x.bound_box);o.location=(t[0]/2,y+1+t[1]/2,0);c.instance_offset=o.location   # à la suite des autres
        c.asset_mark();c.asset_data.catalog_id=cat_id;c.asset_data.author='Coucou';c.asset_data.tags.new(cat)
        with bpy.context.temp_override(id=c):bpy.ops.ed.lib_id_load_custom_preview(filepath=img)
        index[nom]=dict(fichier=FICH[cat]+'.blend',categorie=cat,taille=[round(x,2) for x in t],vignette=nomf(nom)+'.png');print('##',nom,index[nom]['taille'],sum(len(q.vertices)-2 for q in o.data.polygons),'triangles',[m.name for m in o.data.materials])
    a=index.pop('_animations');index['_animations']=a
    assert avant<={c.name for c in bpy.data.collections if c.asset_data}
    bpy.ops.outliner.orphans_purge(do_recursive=True);relief.chemins();brillance.chemins();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=F,compress=True,relative_remap=False)
    json.dump(index,open(p,'w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=1)
