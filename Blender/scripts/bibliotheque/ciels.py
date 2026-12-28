# Images HDRI (panoramas équirectangulaires, valeurs linéaires) d'un lieu à une heure donnée.
# blender -b -P ciels.py -- "Port de Stockholm" 1628-08-20 15.5 [sortie.exr]   date grégorienne, heure solaire
# Ciel physique de Blender à la hauteur exacte du soleil, décor fait avec la bibliothèque. Nord = +Y, est = +X.
# L'image garde le disque du soleil : bibliotheque.eclairage() y mesure sa direction, sa teinte et sa force.
import bpy,sys,os,math,datetime,random,unicodedata,re
import numpy as np
from mathutils import Vector
ICI=os.path.dirname(os.path.abspath(__file__));BIB=os.path.normpath(os.path.join(ICI,'..','..','..','Bibliothèque'));sys.path.insert(0,BIB)
LARGEUR=2048;DISQUE=math.radians(2.2)   # soleil dessiné plus large, Blender garde la même énergie : le vrai disque dépasse ce qu'un .exr 16 bits peut stocker
def soleil(lat,date,heure):   # hauteur et azimut (depuis le nord, vers l'est), en radians
    j=date.timetuple().tm_yday;d=math.radians(23.45*math.sin(2*math.pi*(284+j)/365));H=math.radians(15*(heure-12));f=math.radians(lat)
    return math.asin(math.sin(f)*math.sin(d)+math.cos(f)*math.cos(d)*math.cos(H)),(math.pi+math.atan2(math.sin(H),math.cos(H)*math.sin(f)-math.tan(d)*math.cos(f)))%(2*math.pi)
def port(B,az):
    """Quai pavé, ville à l'ouest, eau à l'est et au sud, collines sur l'autre rive. Évocation, pas reconstitution."""
    g=random.Random(1628);p=B.prendre
    for i in range(9):
        for j in range(24):p('Sol pavé',(2-4*i,4*j-46,0))
    for i in range(14):
        for j in range(24):p("Surface d'eau",(6+4*i,4*j-46,-.9))
    for n,x0,x1,y0,y1,z,c,r in(('mer',-900,900,-900,900,-.93,(.03,.22,.34),.12),('ville',-900,-33,-900,900,-.06,(.22,.19,.15),.9),('rive',-34,60,49,900,-.06,(.22,.19,.15),.9),('quai',-34,3.9,-900,-49,-.06,(.25,.24,.22),.8)):   # jusqu'à l'horizon
        m=bpy.data.meshes.new(n);m.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[],[(0,1,2,3)]);k=bpy.data.materials.new(n);k.use_nodes=True;b=next(x for x in k.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=c+(1,);b.inputs['Roughness'].default_value=r;m.materials.append(k);bpy.context.scene.collection.objects.link(bpy.data.objects.new(n,m))
    M=('Maison à pignon brique','Maison à pignon jaune','Maison à pignon bleue','Maison à colombages')
    for k in range(26):p(M[k%3 if g.random()<.8 else 3],(-34-g.random(),-44+3.6*k,0),90)
    for k in range(18):p(M[g.randrange(4)],(-46-4*g.random(),-46+5.4*k,0),90,1.25)
    p('Église',(-52,26,0),90,1.8);p('Tour de château',(-46,-30,0),90,1.3)
    for k in range(12):p(M[g.randrange(4)],(-30+5*k,52+2*g.random(),0),0)
    for x,y,r in((9,18,8),(26,-26,60),(70,30,-40)):p('Voilier marchand',(x,y,-.9),r)
    for x,y in((1,8),(1.4,9),(-1,-9),(.8,-10)):p('Tonneau',(x,y,0))
    for x,y in((-2,10),(-3,-8)):p('Caisse',(x,y,0),g.randrange(90))
    for k in range(20):
        a=math.radians(-150+13*k+g.uniform(-4,4))+math.pi/2;r=g.uniform(170,230);x,y=r*math.cos(a),r*math.sin(a)
        if x>60 or y<-90:p('Colline',(x,y,-3),g.randrange(360),g.uniform(3,5))
    for k in range(16):   # nuages épars, jamais devant le soleil
        a=2*math.pi*k/16+g.uniform(-.15,.15);h=math.radians(g.uniform(13,48));b=math.pi/2-a
        if abs((b-az+math.pi)%(2*math.pi)-math.pi)<.55:continue
        p(('Nuage','Nuage long')[k%2],(420*math.cos(h)*math.cos(a),420*math.cos(h)*math.sin(a),420*math.sin(h)),math.degrees(a)-90,g.uniform(16,30))
LIEUX={'Port de Stockholm':dict(lat=59.33,decor=port,brume=1.6)}
def _rendu(S,f,n,transparent):
    S.render.film_transparent=transparent;S.cycles.samples=n;S.render.filepath=f;bpy.ops.render.render(write_still=True);i=bpy.data.images.load(f,check_existing=False);x,y=i.size;b=np.empty(x*y*4,np.float32);i.pixels.foreach_get(b);bpy.data.images.remove(i);os.remove(f);return b.reshape(y,x,4)
def fabriquer(lieu,date,heure,sortie):
    L=LIEUX[lieu];el,az=soleil(L['lat'],date,heure);bpy.ops.wm.read_factory_settings(use_empty=True);import bibliotheque as B;S=bpy.context.scene;L['decor'](B,az)
    w=bpy.data.worlds.new('ciel');S.world=w;w.use_nodes=True;nt=w.node_tree;bg=next(n for n in nt.nodes if n.type=='BACKGROUND');k=nt.nodes.new('ShaderNodeTexSky');k.sky_type='MULTIPLE_SCATTERING';k.sun_disc=True;k.sun_elevation=el;k.sun_rotation=az;k.sun_size=DISQUE;k.aerosol_density=L['brume'];k.altitude=5;nt.links.new(k.outputs[0],bg.inputs[0])
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;o.location=(-2,2,1.7);o.rotation_euler=(math.pi/2,0,-math.pi/2);c.type='PANO';c.panorama_type='EQUIRECTANGULAR';c.clip_end=5000
    S.render.engine='CYCLES';S.cycles.max_bounces=5;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=LARGEUR,LARGEUR//2;S.render.resolution_percentage=100;S.view_settings.view_transform='Raw'
    r=S.render.image_settings;r.file_format='OPEN_EXR';r.color_mode='RGBA';r.color_depth='32';r.exr_codec='ZIP'
    try:
        P=bpy.context.preferences.addons['cycles'].preferences
        for t in('HIP','OPTIX','CUDA','METAL','ONEAPI'):
            try:P.compute_device_type=t
            except TypeError:continue
            P.refresh_devices();D=[d for d in P.devices if d.type==t]
            if D:
                for d in P.devices:d.use=d in D and 'Graphics' not in d.name
                S.cycles.device='GPU';break
    except Exception as x:print('# carte graphique indisponible',x)
    T=os.path.join(os.path.dirname(sortie),'_essai.exr');O=_rendu(S,T,192,True)
    for q in list(S.objects):
        if q!=o:q.hide_render=True
    S.cycles.use_denoising=False;C=_rendu(S,T,256,False)[...,:3];a=np.clip(O[...,3:],0,1);I=O[...,:3]+(1-a)*C
    y=I.shape[0];om=np.cos((np.arange(y)+.5)/y*math.pi-math.pi/2)[:,None];Y=I@np.array((.2126,.7152,.0722));cap=np.percentile(Y,99.5);I=I/((np.minimum(Y,cap)*om).sum()/(om.sum()*I.shape[1]));assert I.max()<6e4,'soleil trop vif pour un .exr 16 bits'
    i=bpy.data.images.new('hdri',I.shape[1],y,float_buffer=True,is_data=False);i.colorspace_settings.name='Linear Rec.709';i.pixels.foreach_set(np.dstack([I,np.ones(I.shape[:2])]).astype(np.float32).ravel());r.color_mode='RGB';r.color_depth='16';r.exr_codec='DWAA';i.save_render(sortie,scene=S)
    print('## %s, %s, %.2f h solaire : soleil à %.1f° de hauteur, azimut %.1f° -> %s (%.1f Mo)'%(lieu,date,heure,math.degrees(el),math.degrees(az),os.path.basename(sortie),os.path.getsize(sortie)/1e6))
def fichier(lieu,heure):n=unicodedata.normalize('NFD',lieu).encode('ascii','ignore').decode().lower();return re.sub(r'\W+','_',n)+'_%dh%02d.exr'%(int(heure),round(60*(heure%1)))
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];h=float(a[2]);s=os.path.abspath(a[3]) if len(a)>3 else os.path.join(BIB,'Ciels',fichier(a[0],h));os.makedirs(os.path.dirname(s),exist_ok=True);fabriquer(a[0],datetime.date.fromisoformat(a[1]),h,s)
