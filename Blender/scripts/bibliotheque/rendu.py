# Vignettes : une image par objet
from outils import *
def scene():
    S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=14;S.cycles.max_bounces=3;S.cycles.use_denoising=True;S.view_settings.view_transform='Standard';S.render.resolution_x=S.render.resolution_y=256;S.render.use_persistent_data=False
    W=bpy.data.worlds.new('Vignette');S.world=W;W.use_nodes=True;b=next(x for x in W.node_tree.nodes if x.type=='BACKGROUND');b.inputs[0].default_value=(1,.96,.90,1);b.inputs[1].default_value=.65
    l=bpy.data.lights.new('S','SUN');l.energy=3;l.angle=rad(5);l.color=(1,.94,.84);so=bpy.data.objects.new('S',l);S.collection.objects.link(so);so.rotation_euler=V((.55,.75,-.85)).to_track_quat('-Z','Y').to_euler()
    c=bpy.data.cameras.new('C');cam=bpy.data.objects.new('C',c);S.collection.objects.link(cam);S.camera=cam;c.lens=70;c.clip_end=2000
    d=bpy.data.meshes.new('sol');d.from_pydata([(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)],[],[(0,1,2,3)]);PAL['fondv']='8FB3CC';d.materials.append(mat('fondv'));sol=bpy.data.objects.new('sol',d);S.collection.objects.link(sol)
    return cam,[so,cam,sol]
def vignette(obs,cam,out,direction=(-.5,-1,.42)):
    bpy.context.view_layer.update();p=[o.matrix_world@V(c) for o in obs if o.type=='MESH' for c in o.bound_box];lo=V(min(q[i] for q in p) for i in range(3));hi=V(max(q[i] for q in p) for i in range(3));m=(lo+hi)/2;r=(hi-lo).length/2
    s_=bpy.data.objects.get('sol')
    if s_:s_.location.z=min(0,lo.z-.002)
    d=V(direction).normalized();cam.location=m+d*(r/.232);cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.render.filepath=out;bpy.ops.render.render(write_still=True)
