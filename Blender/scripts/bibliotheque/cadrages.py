# Trois cadrages de référence pour juger un effet : toujours les mêmes objets, la même caméra, la même image.
#   blender --factory-startup -b -P cadrages.py -- quai sortie.png [etape=8] [sans=reflets,ombres] [pct=50] [image=30] [mesures=5] [moteur=CYCLES]
# vues : quai (dehors, au loin), salle (dedans, sol poli), portrait (de près). etape=N allume les effets des étapes 2 à N de RENDU.md.
import bpy,sys,os,time,statistics
from math import radians
from mathutils import Vector as V
ICI=os.path.dirname(os.path.abspath(__file__));RACINE=os.path.normpath(os.path.join(ICI,'..','..','..'));sys.path.insert(0,os.environ.get('BIBLIOTHEQUE',os.path.join(RACINE,'Bibliothèque')))
import bibliotheque as B
from bibliotheque import prendre as p,jouer,aller,tenir
COUCOU=os.environ.get('COUCOU',os.path.join(RACINE,'Personnages','coucou.blend'))
IMAGE=30   # image rendue ; les animations tournent de 1 à 60
def coucou(x=0,y=0,z=0,rz=0,pose='pose_blase'):
    S=bpy.context.scene
    with bpy.data.libraries.load(COUCOU) as(a,b):b.objects=['Squelette','Coucou'];b.actions=[pose]
    for o in b.objects:S.collection.objects.link(o)
    r,o=b.objects;a=b.actions[0];r.animation_data_create();r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];r.location=(x,y,0);r.rotation_euler.z+=radians(rz);bpy.context.view_layer.update()
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();r.location.z=z-min((e.matrix_world@v.co).z for v in m.vertices);return r
def sol(n,X,Y,z=0):[p(n,(4*i,4*j,z)) for i in X for j in Y]
def quai():
    sol('Sol pavé',range(-2,3),range(-1,2),-.02);sol("Surface d'eau",range(-4,6),range(2,9),-.55)
    p('Maison à pignon brique',(-5.6,3.2,0),62);p('Maison à pignon jaune',(-6.6,6,0),62);p('Ponton',(2.6,7.6,-.5));p('Barque',(-.9,8.3,-.5),70);p('Voilier marchand',(4.6,15,-.6),35);p('Vasa',(-4,31,-1.2),75)
    coucou(0,.2);m=p('Marchand',(1.2,1,0),-20);jouer(m,'Perso_Parle',1,60);n=p('Marin',(-2.6,3.4,0));aller(n,(-2.4,4.2,0),(.2,4.0,0),1,60)
    p('Tonneau',(1.75,2.3,0));p('Caisse',(2.6,1.6,0),20);p('Lanterne',(1.75,2.3,.86));p('Feu de camp',(-1.3,1.5,0),0,.6);p('Seau',(-1.15,-.3,0));p('Tulipe rouge',(.8,-.3,0),10);p('Buisson fleuri',(3.6,2.6,0))
    o=p('Mouette',(-.9,3,2.75),-60);jouer(o,'Oiseau_Vole',1,60)
    return(0,1.0,1.15),(-.10,-1,.16),7.8
def salle():
    sol('Sol en damier',range(-1,2),range(-1,2))
    for i in(-1,0,1):p('Mur lambrissé',(4*i,5.2,0));p('Mur à rayures',(4*i,5.2,2.45))
    p('Tapis rouge',(0,1.6,.004));p('Trône',(.2,3.9,0));p('Fenêtre avec rideaux',(-2.2,5,1.2));p('Cheminée',(2.9,4.7,0));p('Miroir',(-2.2,3.6,0),28);p('Lustre',(0,2.2,2.55));p('Colonne',(3.1,1.9,0),0,.9)
    coucou(-.1,.6);r=p('Reine',(1.2,1.5,0),-20);jouer(r,'Perso_Salue',1,60);k=p('Roi',(-1.25,1.9,0),22);jouer(k,'Perso_Repos',1,60)
    p('Chandelier',(1.05,-.1,0));p('Globe terrestre',(-1.2,.2,0))
    return(0,1.4,1.12),(-.16,-1,.12),7.2
def portrait():
    sol('Sol en parquet',range(-1,2),range(-1,2));p('Buisson fleuri',(-1.35,1.5,0),0,1.3);p('Tournesol',(-1.15,1.1,0),-10,1.1);p('Mur en brique',(0,3.6,0));p('Mur en brique',(4,3.6,0));p('Mur en brique',(-4,3.6,0))
    coucou(-.22,.45,0,8);r=p('Paysanne',(.64,.1,0),-22);tenir(r,p('Tulipe rouge'));jouer(r,'Perso_Repos',1,60)
    p('Tonneau',(-.66,-.35,0),0,.62);p('Bougie',(-.66,-.35,.533),0,1.1)
    return(.02,0,.98),(.05,-1,.12),4.0
VUES=dict(quai=quai,salle=salle,portrait=portrait)
def monter(vue,etape=99,sans=(),pct=50,image=IMAGE):
    bpy.ops.wm.read_factory_settings(use_empty=True);B._m.clear();S=bpy.context.scene;S.frame_start,S.frame_end=1,60;S.render.fps=24;c,d,l=VUES[vue]()
    w=bpy.data.worlds.new('Monde');S.world=w;w.use_nodes=True;b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(.75,.88,1,1);b.inputs[1].default_value=.6
    s=bpy.data.lights.new('Soleil','SUN');s.energy=2.6;s.angle=.09;s.color=(1,.94,.84);o=bpy.data.objects.new('Soleil',s);S.collection.objects.link(o);o.rotation_euler=V((.55,.62,-.75)).to_track_quat('-Z','Y').to_euler()
    k=bpy.data.cameras.new('Caméra');o=bpy.data.objects.new('Caméra',k);S.collection.objects.link(o);S.camera=o;k.sensor_fit='VERTICAL';k.sensor_height=24;k.lens=30;d=V(d).normalized();o.location=V(c)+d*l;o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    r=S.render;r.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=32;S.view_settings.view_transform='Standard';r.resolution_x,r.resolution_y=1080,1920;r.resolution_percentage=int(pct);r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';S.frame_set(int(image));effets(etape,sans,vue);return S
REGLAGES={6:lambda v:dict(fond=True),9:lambda v:dict(air=dict(quai=0,salle=30,portrait=0)[v]),11:lambda v:dict(rayons=v=='salle',depuis=dict(quai=8,salle=6,portrait=4)[v])}   # 6 : le ciel du port se voit derrière la scène
def effets(etape=99,sans=(),vue='quai'):   # dans l'ordre des étapes de RENDU.md
    for n,f in ((1,B.aretes),(2,B.usure),(3,B.relief),(4,B.brillance),(5,B.occlusion),(10,B.translucide)):f(etape>=n and f.__name__ not in sans)
    for n,f in ((6,'eclairage'),(7,'ombres'),(8,'reflets'),(9,'particules'),(11,'brume'),(12,'flou'),(13,'etalonnage')):
        if etape>=n and f not in sans and hasattr(B,f):getattr(B,f)(**(REGLAGES[n](vue) if n in REGLAGES else {}))
def tirer(f):S=bpy.context.scene;S.render.filepath=os.path.abspath(f);t=time.time();bpy.ops.render.render(write_still=True);return time.time()-t
def gpu(n=128):
    S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=n;S.cycles.use_denoising=True;q=bpy.context.preferences.addons['cycles'].preferences
    for t in('OPTIX','HIP','METAL','ONEAPI'):
        try:q.compute_device_type=t;q.refresh_devices()
        except TypeError:continue
        L=[d for d in q.devices if d.type==t and 'Graphics' not in d.name] or [d for d in q.devices if d.type==t]
        if L:
            for d in q.devices:d.use=d in L
            S.cycles.device='GPU';return
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];o=dict(x.split('=') for x in a[2:]);S=monter(a[0],int(o.get('etape',99)),o.get('sans','').split(','),o.get('pct',50),o.get('image',IMAGE))
    if o.get('moteur')=='CYCLES':gpu()
    t=tirer(a[1]);n=int(o.get('mesures',0))
    if n:t=statistics.median(tirer(a[1]) for _ in range(n))
    if o.get('bilan'):
        M=[x for x in S.objects if x.type=='MESH'];g=bpy.context.evaluated_depsgraph_get();print('## %s : %d objets, %d triangles, %d matières, lumières %s, caméra %.0f mm à %.1f m, champ %.0f°'%(a[0],len(M),sum(len(p.vertices)-2 for x in M for p in x.evaluated_get(g).data.polygons),len({m for x in M for m in x.data.materials}),[(l.name,round(l.data.energy,2)) for l in S.objects if l.type=='LIGHT' and not l.hide_render],S.camera.data.lens,S.camera.location.length,2*57.3*__import__('math').atan(12/S.camera.data.lens)))
    print('## %s étape %s sans %s : %.3f s par image'%(a[0],o.get('etape','toutes'),o.get('sans','rien'),t))
