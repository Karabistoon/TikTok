import sys;sys.path.insert(0,'../../Bibliothèque')
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
from bibliotheque import *;from math import *
S=bpy.context.scene;C=S.collection
def lin(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in(0,2,4))+(1,)
pave('Sol pavé',5,4,(0,3,0));pave('Sol en herbe',9,5,(0,20,-.05));pave("Surface d'eau",9,1,(0,12.6,-.25))
for i,n in enumerate(('Maison à pignon brique','Maison à pignon jaune','Maison à pignon bleue')):prendre(n,(-5.6+2.45*i,7.4,0))
prendre('Taverne',(4.9,7.2,0),-14);prendre('Moulin à vent',(2.2,19,0),s=1.5);prendre('Champ de tulipes',(-1,17,0),s=1.5);prendre('Champ de tulipes',(5.5,17,0),s=1.5)
for x,y,z,s in((-6,34,12,2.2),(4,36,15,2.8),(12,34,11,2)):prendre('Nuage',(x,y,z),s=s)
prendre('Étal de marché',(.7,3.2,0),s=1.15);prendre('Tonneau',(2.6,3.0,0));prendre('Caisse',(2.5,1.9,0),20);prendre('Tas de pièces',(-.55,1.25,0));prendre('Lampadaire',(-3.2,4.2,0));prendre('Charrette',(-3.7,2.2,0),30)
m=prendre('Marchand',(.7,4.2,0));jouer(m,'Perso_Acclame',1,240)
a=prendre('Bourgeoise',(-1.15,1.9,0),28);jouer(a,'Perso_Pointe',1,240);b=prendre('Noble',(.75,1.0,0),-28);tenir(b,prendre('Tulipe flammée',s=1.25),loc=(0,-.03,-.12));jouer(b,'Perso_Parle',1,240)
p=prendre('Paysan',(0,0,0));aller(p,(-4.5,-.2,0),(2.5,-.2,0),1,97)
foule(['Mousquetaire','Vieille dame','Marin','Paysanne','Moine','Garçon'],[(-2.3,3.5,0),(-1.5,4.3,0),(2.1,4.9,0),(3.4,3.8,0),(3.9,2.4,0),(1.75,.4,0)],'Perso_Danse',vers=(0,3))
d=prendre('Chien',(-2.1,.7,0),30);jouer(d,'Quadrupède_Repos',1,240);prendre('Pigeon',(1.5,-.7,0),-30);e=prendre('Émeu',(-3.3,.9,0),40);jouer(e,'Oiseau_Repos',1,240)
S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.view_settings.view_transform='Standard';S.render.resolution_x,S.render.resolution_y=1080,1920;S.render.resolution_percentage=50
W=bpy.data.worlds.new('M');S.world=W;W.use_nodes=True;bg=next(x for x in W.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=lin('9AD3EE');bg.inputs[1].default_value=.8
l=bpy.data.lights.new('S','SUN');l.energy=3;l.angle=radians(4);l.color=(1,.93,.82);o=bpy.data.objects.new('S',l);C.objects.link(o);o.rotation_euler=Vector((.5,.72,-.8)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('C');k=bpy.data.objects.new('C',c);C.objects.link(k);S.camera=k;c.lens=33;c.sensor_fit='VERTICAL';c.sensor_height=24;k.location=(-1.6,-10.5,3.6);k.rotation_euler=(Vector((.1,4,3.2))-k.location).to_track_quat('-Z','Y').to_euler()
eclairage()   # image HDRI à la place du ciel uni, soleil recalé dessus ; eclairage(False) pour comparer
ombres()      # sous EEVEE : nettes au contact, floues au loin ; ombres(False) pour comparer
reflets()     # sous EEVEE : vrai reflet de la scène dans les vitres et l'eau, une fois la caméra posée ; reflets(False) pour comparer
print('objets',len(bpy.data.objects),'matières',len(bpy.data.materials))
for f in(30,40):S.frame_set(f);S.render.filepath=f'//demo_{f}.png';bpy.ops.render.render(write_still=True)
