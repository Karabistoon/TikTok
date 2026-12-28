# Introduction commune à toutes les vidéos, en trois secondes : Coucou jaillit, panique, fait la roue dans le tourbillon, retombe sur l'année.
# Studio, tourbillon et chiffres de l'épisode 1, avec le Coucou et les effets de rendu actuels.
#
# Pour un épisode, depuis la racine du projet :
#   blender -b -P Blender/scripts/intro.py -- episode "Épisodes/02 - La tulipomanie" annee=1637 couleur=C98A3E
#   options : depart=2026 (année en cours par défaut), rendu (lance le rendu)
#   -> Épisodes/02 - La tulipomanie/Scènes/1_intro.blend, copie de Intro/intro.blend réglée pour l'épisode
# Pour refabriquer la scène commune (efface les retouches faites à la main dans Intro/intro.blend) :
#   blender -b -P Blender/scripts/intro.py -- construire
import bpy,sys,os,datetime
import numpy as np
from math import radians as rad,sin,pi
from mathutils import Vector as V
RACINE=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
INTRO=os.path.join(RACINE,'Intro','intro.blend');VASA=os.path.join(RACINE,'Épisodes','01 - Le Vasa','Scènes','1_voyage.blend');COUCOU=os.path.join(RACINE,'Personnages','coucou.blend')
SON=os.path.join(RACINE,'Médias','intro.flac')
DEPART,ARRIVEE,COULEUR="Année de départ","Année d'arrivée","Couleur d'arrivée"   # propriétés de la scène
TOURS=2      # tours de Coucou pendant le voyage, à l'envers des aiguilles
FPS=24;FIN=72                                  # tout est calé en images : 72 images = 3 s
PANIQUE,CLAQUE,DEPLOIE,POSE=17,28,30,56        # il panique, les volets claquent, il décolle, il retombe
lin=lambda h:tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)
def courbes(ident):
    a=ident.animation_data
    return[c for l in a.action.layers for s in l.strips for b in s.channelbags for c in b.fcurves] if a and a.action else []
def piloter(cible,chemin,prop,s):   # suit une propriété de la scène, sans script Python : marche aussi à la main
    d=cible.driver_add(chemin).driver;d.type='AVERAGE';v=d.variables.new();v.targets[0].id_type='SCENE';v.targets[0].id=s;v.targets[0].data_path='["%s"]'%prop

# --- sons -----------------------------------------------------------------------------------------------------------
def sons():
    """Bruitages : volets qui s'ouvrent, aiguilles qui s'emballent, volets qui claquent, souffle, choc et timbre sur l'année."""
    import aud
    R=48000;g=np.random.default_rng(3);x=lambda d:np.arange(int(d*R))/R;I=lambda n:(n-1)/FPS;a=np.zeros(int(FIN/FPS*R))
    def tick(f=1700):t=x(.05);return(np.sin(2*pi*f*t)+.4*np.sin(2*pi*f*2.7*t))*np.exp(-t*130)
    def choc(f,d=.25):t=x(d);return np.sin(2*pi*(f*t+18*(1-np.exp(-t*30))/30))*np.exp(-t*18)+.2*g.normal(0,1,len(t))*np.exp(-t*90)
    def pop():t=x(.09);return np.sin(2*pi*(420*t+2600*t*t))*np.exp(-t*32)
    def timbre(f):t=x(.75);return sum(k*np.sin(2*pi*f*m*t)*np.exp(-t*q) for m,k,q in((1,1,5),(2.76,.45,9),(5.4,.2,16)))*np.minimum(1,(.75-t)/.1)
    def pose(y,t,k):i=int(t*R);y=y[:len(a)-i];a[i:i+len(y)]+=y*k
    pose(choc(230,.12),0,.26);pose(pop(),I(2),.24)
    t=I(PANIQUE)
    while t<I(CLAQUE)-.02:pose(tick(1700+500*(t-I(PANIQUE))),t,.11);t+=max(.028,.085-(t-I(PANIQUE))*.14)
    pose(choc(230,.12),I(CLAQUE),.34)
    d=I(POSE)-I(CLAQUE);t=x(d);u=t/d;pose(np.sin(2*pi*np.cumsum(200+760*np.sin(pi*u*.85)**2)/R)*np.sin(pi*u),I(CLAQUE),.08)
    pose(np.convolve(g.normal(0,1,len(t)),np.ones(26)/26,'same')*26**.5*np.sin(pi*u)**1.3,I(CLAQUE),.10)
    pose(choc(80,.4),I(POSE)-.02,.50);pose(timbre(1175),I(POSE),.10)
    aud.Sound.buffer(np.repeat(a[:,None],2,1).astype(np.float32),R).write(SON,R,aud.CHANNELS_STEREO,aud.FORMAT_S16,aud.CONTAINER_FLAC,aud.CODEC_FLAC)

# --- pièces ---------------------------------------------------------------------------------------------------------
def chiffres():
    """Les dix chiffres gras de l'épisode 1, découpés dans ses années, centrés et posés sur leur ligne."""
    N=[1628,2026,1969,1889,1804,1789,1715,1666,1643]
    with bpy.data.libraries.load(VASA) as(a,b):b.objects=['An%d'%n for n in N]
    A={n:o for n,o in zip(N,b.objects)};c=bpy.data.collections.new('Chiffres');co=lambda o:np.array([v.co for v in o.data.vertices])
    p=co(A[1889]);pas=p[(p[:,0]>.03)&(p[:,0]<.48),0].min()-p[(p[:,0]>-.46)&(p[:,0]<-.01),0].min()          # écart entre les deux 8
    import bmesh
    for d in'0123456789':
        n,k=next((n,str(n).index(d)) for n in N if d in str(n));x0=(k-1.5)*pas;m=bmesh.new();m.from_mesh(A[n].data)
        bmesh.ops.delete(m,geom=[v for v in m.verts if abs(v.co.x-x0)>pas/2],context='VERTS');bmesh.ops.translate(m,verts=m.verts,vec=(-x0,0,0))
        e=bpy.data.meshes.new('Chiffre gras '+d);m.to_mesh(e);m.free();e.materials.append(A[n].data.materials[0]);c.objects.link(bpy.data.objects.new(e.name,e))
    for o in A.values():e=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(e)
    return c,float(pas)
def compteur(s,col,pas):
    """Une année écrite avec les chiffres : départ + avancée x (arrivée - départ), arrondi. De 1 à 9999."""
    g=bpy.data.node_groups.new("Compteur d'années",'GeometryNodeTree');I=g.interface;I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    K={}
    for n,ty in((DEPART,'NodeSocketInt'),(ARRIVEE,'NodeSocketInt'),('Avancée','NodeSocketFloat'),('Chiffres','NodeSocketCollection')):K[n]=I.new_socket(n,in_out='INPUT',socket_type=ty).identifier
    N=g.nodes.new;J=g.links.new;e=N('NodeGroupInput');z=N('NodeGroupOutput')
    def M(op,*v):
        n=N('ShaderNodeMath');n.operation=op
        for i,x in enumerate(v):
            if hasattr(x,'node'):J(x,n.inputs[i])
            else:n.inputs[i].default_value=x
        return n.outputs[0]
    a,b=e.outputs[DEPART],e.outputs[ARRIVEE];an=M('ROUND',M('ADD',a,M('MULTIPLY',M('SUBTRACT',b,a),e.outputs['Avancée'])))
    n=M('ADD',M('ADD',M('ADD',1.,M('GREATER_THAN',an,9.5)),M('GREATER_THAN',an,99.5)),M('GREATER_THAN',an,999.5))   # nombre de chiffres
    l=N('GeometryNodeMeshLine');l.mode='OFFSET';J(n,l.inputs['Count']);d=N('ShaderNodeCombineXYZ');J(M('MULTIPLY',M('SUBTRACT',n,1.),-pas/2),d.inputs[0]);J(d.outputs[0],l.inputs['Start Location']);l.inputs['Offset'].default_value=(pas,0,0)
    r=M('SUBTRACT',M('SUBTRACT',n,1.),N('GeometryNodeInputIndex').outputs[0]);q=M('FLOOR',M('ADD',M('MODULO',M('FLOOR',M('ADD',M('DIVIDE',an,M('ROUND',M('POWER',10.,r))),.0001)),10.),.5))
    c=N('GeometryNodeCollectionInfo');c.transform_space='ORIGINAL';J(e.outputs['Chiffres'],c.inputs['Collection']);c.inputs['Separate Children'].default_value=True;c.inputs['Reset Children'].default_value=True
    p=N('GeometryNodeInstanceOnPoints');p.inputs['Pick Instance'].default_value=True;J(l.outputs[0],p.inputs['Points']);J(c.outputs[0],p.inputs['Instance']);J(q,p.inputs['Instance Index'])
    v=N('GeometryNodeRealizeInstances');J(p.outputs[0],v.inputs[0]);J(v.outputs[0],z.inputs[0])
    for i,x in enumerate(g.nodes):x.location=(200*(i//5),-190*(i%5))
    o=bpy.data.objects.new('Année',bpy.data.meshes.new('Année'));s.collection.objects.link(o);m=o.modifiers.new('Compteur','NODES');m.node_group=g;E=lambda n:getattr(m.properties.inputs,K[n]);E('Chiffres').value=col   # accès de Blender 5.3
    for n in(DEPART,ARRIVEE):piloter(E(n),'value',n,s)
    return o,E('Avancée')
def fond(o):
    """Le fond violet devient blanc au moment du flash, puis prend la couleur d'arrivée, lue dans les propriétés de la scène."""
    m=o.data.materials[0];t=m.node_tree;t.animation_data_clear();u=t.nodes['Usure'].inputs[0]
    def mix(a,b,cles):
        n=t.nodes.new('ShaderNodeMix');n.data_type='RGBA';n.location=(-900+260*len(cles)-520,300)
        for i,x in((6,a),(7,b)):
            if hasattr(x,'node'):t.links.new(x,n.inputs[i])
            else:n.inputs[i].default_value=x
        for i,v in cles:n.inputs[0].default_value=v;n.inputs[0].keyframe_insert('default_value',frame=i)
        return n.outputs[2]
    a=t.nodes.new('ShaderNodeAttribute');a.attribute_type='VIEW_LAYER';a.attribute_name=COULEUR;a.location=(-1200,150)
    t.links.new(mix(mix(lin('3B3790'),a.outputs['Color'],[(41,0),(44,1)]),(1,1,1,1),[(41,0),(44,1),(48,0)]),u)
    for c in courbes(t):
        for k in c.keyframe_points:k.interpolation='LINEAR'

# --- jeu de Coucou, en numéros d'image ------------------------------------------------------------------------------
def jouer(s):
    with bpy.data.libraries.load(COUCOU) as(a,b):b.objects=['Squelette','Coucou']
    for o in b.objects:s.collection.objects.link(o)
    R=b.objects[0];P=R.pose.bones;R.animation_data_create().action=bpy.data.actions.new('coucou_intro');o=bpy.data.objects.new('Pivot du tour',None);o.empty_display_size=.3;s.collection.objects.link(o);R.parent=o;R.location=(0,0,-1);R.rotation_euler=(0,0,rad(10))   # au milieu de la maison, à 1 m de ses pattes
    def K(b,fr,loc=None,rot=None,sc=None):
        p=P[b]
        if loc is not None:p.location=loc;p.keyframe_insert('location',frame=fr)
        if rot is not None:p.rotation_euler=[rad(a) for a in rot];p.keyframe_insert('rotation_euler',frame=fr)
        if sc is not None:p.scale=sc if hasattr(sc,'__len__') else(sc,)*3;p.keyframe_insert('scale',frame=fr)
    def lids(fr,m):
        for L in'GD':K('paup'+L,fr,*{'blase':((0,0,0),(0,0,0),1),'grand':((0,.09,.03),(0,0,0),(.75,.75,.45)),'ferme':((0,-.012,-.075),(0,0,0),(1.0,1.02,2.0))}[m])
    def look(fr,x=0,z=0,k=1):
        for L in'GD':K('pup'+L,fr,(x,0,z),None,k)
    def wings(fr,a):K('aileG',fr,None,(0,-a,0));K('aileD',fr,None,(0,a,0))
    def shut(fr,o):q=(1-.86*min(1,o),1,1-.25*min(1,o));K('voletG',fr,None,(0,0,-132*o),q);K('voletD',fr,None,(0,0,132*o),q)
    def head(fr,o=1,rot=(0,0,0),dy=0):K('tete',fr,(0,(1-o)*.42+dy,-(1-o)*.05),rot,.62+.38*o);K('cou',fr,(0,(1-o)*.22+dy*.5,0),None,(.6+.4*o,.6+.4*o-dy*2,.6+.4*o))   # o : 1 sortie, 0 rentrée
    def hands(fr,h,m):K('aigH',fr,None,(0,h,0));K('aigM',fr,None,(0,m,0))
    def beak(fr,a):K('bec',fr,None,(a,0,0))
    def body(fr,sc=1):K('racine',fr,(0,0,0),(0,0,0),sc)
    def tour(fr,q=0,z=0):o.location=(0,0,1.16+z);o.rotation_euler=(0,-2*pi*TOURS*q,0);o.keyframe_insert('location',frame=fr);o.keyframe_insert('rotation_euler',frame=fr)
    def maison(fr,z=0,rot=0,sc=1):K('maison',fr,(0,0,z),(0,rot,0),sc)
    # il jaillit de ses volets dès la première image
    lids(1,'grand');look(1);shut(1,.45);shut(4,1.12);shut(7,1);head(1,.45);head(4,1,(-7,0,0),-.15);head(7,1,(3,0,0),.03);head(10,1);wings(1,-62);wings(4,64);wings(10,-38);hands(1,-52,60);beak(1,0);beak(3,30);beak(7,0);K('cle',1,None,(0,0,0))
    maison(1,0,0,(.94,.94,1.10));maison(4,0,0,(1.05,1.05,.95));maison(8)
    for L in'GD':K('patte'+L,1,(0,0,0),(0,0,0),1)
    # « Allez, Coucou » : déjà blasé
    lids(7,'grand');lids(9,'ferme');lids(11,'blase');lids(PANIQUE-1,'blase');look(PANIQUE-1);head(PANIQUE-1,1,(4,0,0),.03);wings(PANIQUE-1,-42);hands(PANIQUE-1,-52,60)
    # panique : les aiguilles s'affolent, il rentre, les volets claquent
    lids(PANIQUE+2,'grand');look(PANIQUE+2,0,0,.78);head(PANIQUE+2,1,(-6,0,0),-.06);wings(PANIQUE+2,48);beak(PANIQUE,0);beak(PANIQUE+2,28);beak(PANIQUE+6,24);beak(PANIQUE+8,0);hands(CLAQUE-6,40,900);hands(50,1500,9400);hands(60,1570,9660)
    for i in range(5):maison(PANIQUE+2*i,0,(4.5 if i%2 else -4.5) if i else 0)
    maison(CLAQUE-1);head(CLAQUE-5,1,(0,0,0),-.03);head(CLAQUE-2,0);wings(CLAQUE-4,48);wings(CLAQUE,-62);shut(CLAQUE-3,1);shut(CLAQUE,0)
    # la maison fait la roue face à nous, dans le sens du tourbillon, et retombe sur ses pattes
    d,p=DEPLOIE,POSE;body(1);body(CLAQUE-1);body(d-1,(1.15,1.15,.78));body(d+3,(.90,.90,1.15));body(d+8);body(p-7);body(p-3,(.94,.94,1.10));body(p,(1.20,1.20,.74));body(p+4,(.95,.95,1.07));body(p+8)
    tour(1);tour(d);tour(d+3,.06,.25);tour(d+12,.55,.45);tour(p-5,.97,.24);tour(p-1,1)
    for i in range(3):K('balancier',1+i*.4*FPS,None,(0,16 if i%2 else -16,0))   # un aller-retour, répété sans fin
    for c in courbes(R):
        if 'balancier' in c.data_path:c.modifiers.new('CYCLES')
    return R

# --- scène ----------------------------------------------------------------------------------------------------------
def construire():
    sys.path.insert(0,os.path.join(RACINE,'Bibliothèque'));import bibliotheque as B
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Introduction';r=s.render;r.fps=FPS;s.frame_start,s.frame_end=1,FIN
    s[DEPART]=datetime.date.today().year;s[ARRIVEE]=1628;s[COULEUR]=lin('1F86AE')
    s.id_properties_ui(DEPART).update(min=1,max=9999,description="Année affichée au début : celle de la publication");s.id_properties_ui(ARRIVEE).update(min=1,max=9999,description="Année de l'événement");s.id_properties_ui(COULEUR).update(subtype='COLOR',min=0.,max=1.,description="Fond après le flash : la teinte dominante du premier décor. Jamais de rose")
    r.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32;s.view_settings.view_transform='Standard';r.resolution_x,r.resolution_y=1080,1920
    with bpy.data.libraries.load(VASA) as(a,b):b.objects=['Studio','Plateforme','Spirale'];b.worlds=['Monde']
    st,pl,sp=b.objects;s.world=b.worlds[0]
    for o in b.objects:s.collection.objects.link(o)
    fond(st)
    # année
    col,pas=chiffres();an,av=compteur(s,col,pas);an.location=(0,1.6,3.25);an.rotation_euler=(pi/2,0,0)
    for i,v in enumerate((0,57,137,222,237,311,360,383,398)):av.value=v/398;av.keyframe_insert('value',frame=(1,30,33,36,39,42,46,49,53)[i]-(.5 if i else 0))   # mêmes paliers que l'épisode 1, entre deux images : le flou de mouvement ne mélange pas deux années
    for c in courbes(an):
        for k in c.keyframe_points:k.interpolation='CONSTANT'
    for i,k in((1,1),(52,1),(POSE,1.45),(62,1.06),(FIN,1.12)):an.scale=(k,)*3;an.keyframe_insert('scale',frame=i)   # l'année éclate quand il retombe
    # tourbillon
    sp.animation_data_clear();sp.location=(0,1.0,1.5)
    for i,k in((CLAQUE,.01),(36,1),(50,1.25),(POSE,2.6)):sp.scale=(k,)*3;sp.keyframe_insert('scale',frame=i)
    for i,a in((CLAQUE,0),(POSE,-420)):sp.rotation_euler=(0,rad(a),0);sp.keyframe_insert('rotation_euler',frame=i)
    for i,v in((1,1),(CLAQUE,0),(POSE,1)):sp.hide_render=sp.hide_viewport=bool(v);sp.keyframe_insert('hide_render',frame=i);sp.keyframe_insert('hide_viewport',frame=i)
    for c in courbes(sp):
        if c.data_path=='rotation_euler':
            for k in c.keyframe_points:k.interpolation='LINEAR'
    jouer(s)
    # caméra, sans coupe : elle recule quand il jaillit, fonce sur lui pendant la panique, recule d'un coup au décollage, tressaute au choc, puis se rapproche
    d=bpy.data.cameras.new('Caméra');cam=bpy.data.objects.new('Caméra',d);s.collection.objects.link(cam);s.camera=cam;d.sensor_fit='VERTICAL';d.sensor_height=24;d.lens=40;d.clip_end=400
    for fr,y,z,c in((1,-6.6,1.8,1.8),(5,-7.8,1.9,1.9),(16,-7.4,1.85,1.87),(CLAQUE,-6.7,1.75,1.78),(40,-8.8,1.9,2.0),(POSE-1,-9.0,1.9,2.05),(POSE+1,-8.95,1.9,2.17),(POSE+3,-8.9,1.9,1.98),(POSE+6,-8.8,1.9,2.05),(FIN,-8.3,1.9,2.02)):
        p=(0,y,z);c=(0,0,c)
        cam.location=p;cam.rotation_euler=(V(c)-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr)
    l=bpy.data.lights.new('Soleil','SUN');l.energy=3.0;l.angle=rad(4);l.color=(1,.93,.82);so=bpy.data.objects.new('Soleil',l);s.collection.objects.link(so);so.rotation_euler=V((.5,.72,-.8)).to_track_quat('-Z','Y').to_euler()
    for n,i in(('« Allez, Coucou »',2),('Panique',PANIQUE),('« Lieu, année »',20),('Volets',CLAQUE),('Arrivée',POSE)):s.timeline_markers.new(n,frame=i)
    if not os.path.exists(SON):sons()
    s.sequence_editor_create().strips.new_sound('Bruitages',SON,1,1)
    # effets de la bibliothèque, puis enregistrement
    os.makedirs(os.path.dirname(INTRO),exist_ok=True);sortie(s,'//../Rendus/intro.mp4');enregistrer(INTRO)
    for f in(B.aretes,B.usure,B.relief,B.brillance,B.occlusion,B.translucide):f()
    B.eclairage();B.ombres();B.reflets();B.flou(.4);s.eevee.motion_blur_steps=6;B.etalonnage()   # 6 sous-pas : avec un seul, les bras du tourbillon se déchirent
    s.frame_set(1);enregistrer(INTRO)
def sortie(s,f):
    r=s.render;r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG';g=r.ffmpeg;g.format='MPEG4';g.codec='H264';g.constant_rate_factor='HIGH';g.audio_codec='AAC';g.audio_bitrate=192;g.audio_mixrate=48000;r.filepath=f
def enregistrer(f):   # chemins relatifs au fichier : le dépôt est public
    bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
    for e in bpy.data.screens:   # l'explorateur de fichiers de Blender retient le dossier personnel
        for z in e.areas:
            for x in z.spaces:
                if x.type=='FILE_BROWSER' and x.params:x.params.directory=b'-'*250;x.params.directory=b'//'
    bpy.ops.wm.save_as_mainfile(filepath=f,compress=True);bpy.ops.file.make_paths_relative();bpy.ops.wm.save_as_mainfile(filepath=f,compress=True)

# --- réglage pour un épisode ------------------------------------------------------------------------------------------
def episode(dossier,annee,depart=None,couleur=None,rendu=False):
    if not 1<=int(annee)<=9999:raise SystemExit("annee : de 1 à 9999")
    if not os.path.exists(INTRO):construire()
    bpy.ops.wm.open_mainfile(filepath=INTRO);s=bpy.context.scene;s[ARRIVEE]=int(annee);s[DEPART]=int(depart or datetime.date.today().year)
    if couleur:s[COULEUR]=lin(couleur.lstrip('#'))
    d=os.path.join(os.path.abspath(dossier),'Scènes');os.makedirs(d,exist_ok=True);f=os.path.join(d,'1_intro.blend');sortie(s,'//1_intro.mp4');s.frame_set(1);enregistrer(f)
    print('## %s : %d -> %d, %.2f s'%(f,s[DEPART],s[ARRIVEE],s.frame_end/FPS))
    if rendu:bpy.ops.render.render(animation=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if a[:1]==['construire']:construire()
    elif a[:1]==['episode'] and len(a)>2:episode(a[1],rendu='rendu' in a,**dict(x.split('=') for x in a[2:] if '=' in x))
    else:raise SystemExit('Usage : voir en tête de intro.py')
