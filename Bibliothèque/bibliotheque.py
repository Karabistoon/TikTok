"""Réutiliser les objets de la bibliothèque dans une scène.

    from bibliotheque import *
    m = prendre('Marchand', (0, 0, 0), rz=20)        # pose un objet, rz en degrés, s = échelle
    jouer(m, 'Perso_Parle', debut=1, fin=120)         # animation en boucle
    tenir(m, prendre('Tulipe rouge'))                 # met un objet dans la main
    aller(m, (0, 0, 0), (3, 0, 0), 1, 72)             # marche d'un point à un autre
    foule(['Paysan', 'Paysanne'], [(x, 2, 0) for x in range(5)], 'Perso_Acclame')
    aretes(False)                                     # coupe le petit chanfrein des arêtes vives ; aretes() le remet
    usure(False)                                      # coupe l'usure des surfaces (True : la remet)
    relief(False)                                     # coupe le relief des matières ; relief() le remet et l'accorde à la caméra
    brillance(False)                                  # revient à la brillance uniforme ; brillance() remet une roughness par matière
    occlusion(False)                                  # coupe l'ombre des recoins et des contacts ; occlusion() la remet, occlusion(rayon=.5) l'élargit
    eclairage()                                       # image HDRI à la place du monde uni, soleil calé dessus ; eclairage(False) revient à l'ancienne lumière
    ombres()                                          # ombres nettes au contact, floues au loin ; ombres(False) revient aux anciennes
    reflets()                                         # vrai reflet de la scène dans l'eau, les vitres, les sols lisses et le miroir ; reflets(False) le coupe
    particules()                                      # braises et fumée des feux, poussière sous les pas ; particules(air=30) ajoute des grains dans la lumière ; particules(False) les coupe
    translucide(False)                                # coupe la lumière qui traverse la peau, les feuilles, la cire et les tissus fins ; translucide() la remet
    brume()                                           # brume légère au loin ; brume(rayons=True) : rais de lumière en intérieur ; brume(False) la coupe
    flou(.4)                                          # flou de mouvement, de 0 (aucun) à 1 ; flou(.4, sujet=r) garde r net
    etalonnage()                                      # contraste, hautes lumières, teintes, vignettage et grain légers ; etalonnage(False) le coupe
"""
import bpy,json,os,random
from math import radians,atan2,degrees,pi,sin,cos
from mathutils import Matrix,Vector
ICI=os.path.dirname(os.path.abspath(__file__))
DOSSIER=next((d for d in(ICI,os.path.join(ICI,'..'),os.path.join(ICI,'..','..','Bibliothèque')) if os.path.exists(os.path.join(d,'index.json'))),ICI)
INDEX=json.load(open(os.path.join(DOSSIER,'index.json'),encoding='utf-8'));ANIMS=INDEX.pop('_animations');_m={}
def chercher(mot):return[n for n,i in INDEX.items() if mot.lower() in(n+' '+i['categorie']).lower()]
ARETES='Arêtes adoucies'
def aretes(oui=True,scene=None):
    """Interrupteur du chanfrein posé sur les arêtes vives (modificateur Biseau des objets, allumé tant que la case n'existe pas)."""
    s=scene or bpy.context.scene;s[ARETES]=bool(oui);s.id_properties_ui(ARETES).update(description='Petit chanfrein sur les arêtes vives, pour accrocher la lumière. Décocher pour revoir les arêtes coupantes.');s.update_tag()
USURE='Usure des surfaces'
def usure(oui=True,scene=None):
    """Interrupteur : propriété de scène « Usure des surfaces » (Propriétés > Scène > Propriétés personnalisées)."""
    s=scene or bpy.context.scene;s[USURE]=bool(oui);s.id_properties_ui(USURE).update(description='Bruit à trois échelles sur les grandes surfaces. Décocher pour revoir les aplats.');s.update_tag()
RELIEF='Relief des matières';FOCALE='Relief focale (px)'
def relief(oui=True,scene=None):
    """Interrupteur du relief (normal maps). À rappeler après un changement d'objectif ou de format : l'atténuation au loin
    se règle sur la caméra active. Sans caméra, elle suppose l'objectif de la série (30 mm en 1080 x 1920)."""
    s=scene or bpy.context.scene;s[RELIEF]=bool(oui);s.id_properties_ui(RELIEF).update(description='Normal maps des matières (fibres, joints, trames). Décocher pour revoir les surfaces lisses.');_focale(s);s.update_tag()
BRILLANCE='Brillance des matières'
def brillance(oui=True,scene=None):
    """Interrupteur de la brillance : roughness propre à chaque matière, plus traces de doigts, zones polies et humidité de près.
    À rappeler après un changement d'objectif ou de format, comme relief()."""
    s=scene or bpy.context.scene;s[BRILLANCE]=bool(oui);s.id_properties_ui(BRILLANCE).update(description='Roughness propre à chaque matière, avec traces de doigts, zones polies et humidité de près. Décocher pour revoir la brillance uniforme.');_focale(s);s.update_tag()
def _focale(s):   # taille à l'écran, pour effacer relief et cartes de brillance au loin
    c=s.camera
    if c and c.type=='CAMERA' and c.data.type=='PERSP':
        c=c.data;x,y=s.render.resolution_x,s.render.resolution_y;v=c.sensor_fit=='VERTICAL';s[FOCALE]=c.lens*(y/c.sensor_height if v else (x if c.sensor_fit=='HORIZONTAL' else max(x,y))/c.sensor_width)
def occlusion(oui=True,scene=None,rayon=None):
    """Occlusion ambiante en espace écran d'EEVEE (balayage d'horizon, comme GTAO), débruitée : recoins et points de contact.
    Elle n'assombrit que la lumière du monde, pas le soleil ni les lampes. À la main : case « Raytracing » des propriétés de rendu.
    rayon en mètres : .30 par défaut, un cinquième d'un personnage. À agrandir ou réduire si la scène n'est pas à l'échelle 1 unité = 1 m."""
    s=scene or bpy.context.scene;e=s.eevee;o=e.ray_tracing_options;r=rayon or (e.fast_gi_distance if e.fast_gi_method=='AMBIENT_OCCLUSION_ONLY' and e.fast_gi_distance>.001 else 0) or .30
    e.use_raytracing=bool(oui);e.use_fast_gi=True;e.fast_gi_method='AMBIENT_OCCLUSION_ONLY';e.fast_gi_distance=r
    e.fast_gi_thickness_near=r/15                     # plus épais, les joints des sols tournent au trait noir
    e.fast_gi_resolution='2';e.fast_gi_ray_count=2;e.fast_gi_step_count=8;e.fast_gi_quality=.25;e.fast_gi_bias=.05
    e.ray_tracing_method='PROBE';o.trace_max_roughness=0   # garde les reflets d'avant : pas de reflets d'écran en plus
    o.use_denoise=o.denoise_spatial=o.denoise_temporal=o.denoise_bilateral=True
    if s.get(REFLETS):                                  # reflets() passe par le même moteur : il reste allumé, l'occlusion s'y coupe par son rayon
        s['reflets avant']=dict(trace=e.use_raytracing,methode='PROBE',seuil=0.,resolution=o.resolution_scale,rayon=r);_tracer(e)
        if not oui:e.use_raytracing=True;e.fast_gi_distance=.0001
REFLETS='Reflets de la scène'
CIEL='Éclairage HDRI';CIELS=os.path.join(DOSSIER,'Ciels');CIEL_DEFAUT='port_de_stockholm_15h30'
def _panorama(i):
    """Sépare le soleil du reste d'un panorama : direction, énergie, plafond, et lumière du ciel sur une surface face au soleil."""
    import numpy as np
    x,y=i.size;b=np.empty(x*y*4,np.float32);i.pixels.foreach_get(b);b=b.reshape(y,x,4)[...,:3].astype(np.float64);el=((np.arange(y)+.5)/y-.5)*np.pi;az=(.5-(np.arange(x)+.5)/x)*2*np.pi;c=np.cos(el)[:,None]
    D=np.stack([c*np.cos(az),c*np.sin(az),np.repeat(np.sin(el)[:,None],x,1)],-1);om=c*(np.pi/y)*(2*np.pi/x);L=np.array((.2126,.7152,.0722));Y=b@L;moy=(np.minimum(Y,np.percentile(Y,99.5))*om).sum()/(4*np.pi)
    plafond=20*moy;g=np.minimum(1,plafond/np.maximum(b.max(-1),1e-9))[...,None];e=b*(1-g)*om[...,None];n=D[np.unravel_index(Y.argmax(),Y.shape)];v=((e@L)*(D@n>.985))[...,None]*D;d=v.sum((0,1));k=np.linalg.norm(d);d=d/k if k>0 else n
    return dict(dir=Vector(d),soleil=e.sum((0,1)),plafond=float(plafond),ciel=float((((b*g)@L)*om*np.clip(D@d,0,None)).sum()),lum=L)
def _piloter(o,prop,expr,s,case=None):   # suit une case de scène, sans script : l'interrupteur marche aussi à la main
    o.driver_remove(prop);d=o.driver_add(prop).driver;v=d.variables.new();v.name='v';v.targets[0].id_type='SCENE';v.targets[0].id=s;v.targets[0].data_path='["%s"]'%(case or CIEL);d.expression=expr
def eclairage(ciel=True,scene=None,tourner=None,exposition=0,soleil=.5,fond=False,lampes=('SUN',)):
    """Image HDRI pour la lumière ambiante et les reflets, à la place du monde uni. À appeler quand la scène est éclairée.
    Interrupteur : propriété de scène « Éclairage HDRI », ou eclairage(False) / eclairage(True).
    ciel : nom d'une image de Bibliothèque/Ciels, ou chemin d'une autre. Le soleil de la scène est remplacé par une lampe à la place du
    soleil de l'image, de même teinte ; le disque est retiré de l'image pour ne pas compter deux fois.
    tourner : degrés, tourne l'image et le soleil ensemble. Par défaut le soleil garde le côté qu'il avait dans la scène.
    exposition : en diaphragmes ; à 0, une surface claire face au soleil arrive juste sous le blanc. soleil : 1 = contraste réel de l'image.
    fond=True montre l'image derrière la scène ; sinon la caméra garde le fond d'avant. lampes : types de lampes remplacés."""
    s=scene or bpy.context.scene;w=s.world;monte=bool(w and 'ciel' in w)
    if ciel is False or (ciel is True and monte):
        if monte:s[CIEL]=bool(ciel);s.update_tag()
        return
    if monte:   # on change d'image : retour à l'état d'avant
        s.world=w['monde'];bpy.data.worlds.remove(w);w=s.world
        for o in list(s.objects):
            if o.get('ciel')=='soleil':l=o.data;bpy.data.objects.remove(o);bpy.data.lights.remove(l)
            elif o.get('ciel')=='avant':o.driver_remove('hide_render');o.driver_remove('hide_viewport');o.hide_render=o.hide_viewport=False;del o['ciel']
    f=CIEL_DEFAUT if ciel is True else ciel;f=f if os.path.exists(f) else os.path.join(CIELS,f+('' if f.endswith(('.exr','.hdr')) else '.exr'));i=bpy.data.images.load(f,check_existing=True);P=_panorama(i)
    if bpy.data.filepath:
        try:i.filepath=bpy.path.relpath(i.filepath)
        except ValueError:pass                            # autre disque
    s[CIEL]=True;s.id_properties_ui(CIEL).update(description="Lumière ambiante, reflets et soleil tirés de l'image HDRI. Décocher pour revoir le monde uni et l'ancienne lumière.")
    V=[o for o in s.objects if o.type=='LIGHT' and o.data.type in lampes and not o.hide_render];S=max((o for o in V if o.data.type=='SUN'),key=lambda o:o.data.energy,default=None);bpy.context.view_layer.update()
    d=P['dir'];E=P['soleil']*soleil;a=S.matrix_world.to_quaternion()@Vector((0,0,1)) if S else d
    t=radians(tourner) if tourner is not None else atan2(a.y,a.x)-atan2(d.y,d.x);d=Matrix.Rotation(t,3,'Z')@d
    k=pi/(.74*(float(E@P['lum'])+P['ciel']))*2**exposition
    for o in V:o['ciel']='avant';_piloter(o,'hide_render','v',s);_piloter(o,'hide_viewport','v',s)
    m=max(E)
    if m>0:l=bpy.data.lights.new('Soleil HDRI','SUN');l.energy=k*m;l.color=[c/m for c in E];l.angle=S.data.angle if S else .07;o=bpy.data.objects.new('Soleil HDRI',l);o['ciel']='soleil';s.collection.objects.link(o);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.location=d*10;_piloter(o,'hide_render','1-v',s);_piloter(o,'hide_viewport','1-v',s)
    n=w.copy() if w else bpy.data.worlds.new('Monde');n.name='Ciel HDRI';n['ciel']=os.path.basename(f);n['monde']=w;s.world=n;n.use_nodes=True;T=n.node_tree;A=lambda ty,**q:(lambda x:([setattr(x,a_,b_) for a_,b_ in q.items()],x)[1])(T.nodes.new(ty));J=T.links.new
    so=T.get_output_node('ALL') or A('ShaderNodeOutputWorld');av=so.inputs['Surface'].links[0].from_socket if so.inputs['Surface'].links else A('ShaderNodeBackground').outputs[0]
    g=A('ShaderNodeTexCoord');mp=A('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,-t);im=A('ShaderNodeTexEnvironment',image=i);hs=A('ShaderNodeSeparateColor',mode='HSV');pl=A('ShaderNodeMath',operation='MINIMUM',label='Sans le disque du soleil');pl.inputs[1].default_value=P['plafond'];rg=A('ShaderNodeCombineColor',mode='HSV')   # plafonne la valeur, garde la teinte
    bg=A('ShaderNodeBackground');bg.inputs[1].default_value=k;J(g.outputs['Generated'],mp.inputs[0]);J(mp.outputs[0],im.inputs[0]);J(im.outputs[0],hs.inputs[0]);J(hs.outputs[2],pl.inputs[0]);J(hs.outputs[0],rg.inputs[0]);J(hs.outputs[1],rg.inputs[1]);J(pl.outputs[0],rg.inputs[2]);J(rg.outputs[0],bg.inputs[0]);r=bg.outputs[0]
    if not fond:mx=A('ShaderNodeMixShader',label='Fond inchangé');J(A('ShaderNodeLightPath').outputs['Is Camera Ray'],mx.inputs[0]);J(r,mx.inputs[1]);J(av,mx.inputs[2]);r=mx.outputs[0]
    mx=A('ShaderNodeMixShader',label=CIEL);J(av,mx.inputs[1]);J(r,mx.inputs[2]);J(mx.outputs[0],so.inputs['Surface']);_piloter(mx.inputs[0],'default_value','v',s)
    for q,x in enumerate((g,mp,im,hs,pl,rg,bg)):x.location=(-1700+220*q,-400)
    if OMBRES in s:ombres(s[OMBRES],s)                    # le nouveau soleil suit la même case
    s.update_tag();return bpy.data.objects.get('Soleil HDRI')
OMBRES='Ombres progressives'
def ombres(oui=True,scene=None):
    """Ombres portées dont le flou grandit avec la distance à l'objet (comme PCSS). À appeler quand les lampes sont posées,
    et à rappeler si on en ajoute. Interrupteur : propriété de scène « Ombres progressives », ou ombres(False) / ombres(True).
    La largeur du flou vient de la taille de la lampe : Angle pour un soleil, Rayon ou Taille pour les autres.
    EEVEE recalcule l'ombre depuis un point différent de la lampe à chaque échantillon, et serre de lui-même la résolution près de la caméra."""
    s=scene or bpy.context.scene;s[OMBRES]=bool(oui);s.id_properties_ui(OMBRES).update(description="Ombres nettes au contact, floues au loin, au bord stable. Décocher pour revoir les anciennes.");e=s.eevee
    if oui:e.use_shadows=True;e.use_shadow_jitter_viewport=True   # sinon la vue 3D garde les anciennes ombres
    for l in {o.data for o in s.objects if o.type=='LIGHT'}:
        if 'ombres' in l:continue
        l['ombres']=1
        for p,n in(('use_shadow',1),('use_shadow_jitter',1),     # toutes les lampes projettent une ombre
                   ('shadow_jitter_overblur',3),                 # fond les 32 ombres superposées ; plus haut, le bord tremble
                   ('shadow_filter_radius',0),                   # ce filtre élargissait le contact et suivait la grille : bord instable, lumière sous les objets
                   ('shadow_maximum_resolution',.00025)):        # 0,25 mm au lieu de 1 : ne joue qu'en gros plan
            a=getattr(l,p);_piloter(l,p,'max(v,%d)'%a if isinstance(a,bool) else '%r+v*%r'%(a,n-a),s,OMBRES)
    m=[o.name for o in s.objects if o.type=='MESH' and not o.visible_shadow and not o.hide_render and not o.get('particules') and not o.get('brume')]
    if m:print('ombres() : ces objets ne projettent pas d\'ombre (Propriétés d\'objet > Visibilité > Ombre) :',m)
    s.update_tag()
PLANS=('miroir','marbre','verre','vitre','écran','céramique','glace')   # assez lisses pour une sonde plane ; l'eau et le parquet se contentent de la trace à l'écran
def _tracer(e):o=e.ray_tracing_options;e.ray_tracing_method='SCREEN';o.trace_max_roughness=.5;o.resolution_scale='2'
def _anime(o):
    while o:
        a=o.animation_data
        if o.constraints or a and(a.action or a.nla_tracks or a.drivers) or o.parent_type=='BONE':return True
        o=o.parent
    return False
def _surfaces(s):
    """Plans lisses d'au moins 0,25 m² : faces coplanaires réunies, d'un objet à l'autre si rien ne bouge. Rectangle dans le repère de l'objet porteur."""
    import numpy as np
    G={}
    for o in s.objects:
        if o.type!='MESH' or o.hide_render or any(m.type=='ARMATURE' for m in o.modifiers):continue
        Q={i:c for i,x in enumerate(o.material_slots) if x.material and ' brillance ' in x.material.name for c in PLANS if x.material.name.split(' brillance ')[1].startswith(c)}
        if not Q:continue
        d=o.data;n=len(d.polygons);L=lambda c,a,k,t=np.float32:(lambda x:(c.foreach_get(a,x),x)[1])(np.empty(len(c)*k,t));mi=L(d.polygons,'material_index',1,np.int32);z=np.isin(mi,list(Q))
        if not z.any():continue
        bouge=_anime(o);M=np.array(Matrix() if bouge else o.matrix_world);S=np.array(o.matrix_world.to_scale()) if bouge else np.ones(3);co=(np.c_[L(d.vertices,'co',3).reshape(-1,3),np.ones(len(d.vertices))]@M.T)[:,:3]*S
        N=L(d.polygons,'normal',3).reshape(-1,3)@np.linalg.inv(M[:3,:3])/S;N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;A=L(d.polygons,'area',1)*abs(np.linalg.det(M[:3,:3])*S.prod())**(2/3)
        vi=L(d.loops,'vertex_index',1,np.int32);deb=L(d.polygons,'loop_start',1,np.int32);tot=L(d.polygons,'loop_total',1,np.int32)
        for f in np.nonzero(z)[0]:p=co[vi[deb[f]:deb[f]+tot[f]]];G.setdefault((o if bouge else None,*(np.round(N[f],2)+0.)),[]).append((float(p.mean(0)@N[f]),float(A[f]),p,N[f],Q[mi[f]]))
    R=[]
    for (o,*_),F in G.items():
        F.sort(key=lambda x:x[0]);c=[0]+[i for i in range(1,len(F)) if F[i][0]-F[i-1][0]>.02]+[len(F)]
        for a,b in zip(c,c[1:]):
            F_=F[a:b];aire=sum(x[1] for x in F_)
            if aire<.25:continue
            n=Vector(F_[0][3]);u=(Vector((0,0,1)).cross(n) if abs(n.z)<.99 else Vector((1,0,0))).normalized();v=n.cross(u);P=np.concatenate([x[2] for x in F_]);x,y=P@np.array(u),P@np.array(v)
            R.append(dict(porteur=o,n=n,u=u,v=v,c=u*float(x.min()+x.max())/2+v*float(y.min()+y.max())/2+n*F_[-1][0],l=float(np.ptp(x)),h=float(np.ptp(y)),aire=aire,genre=max(F_,key=lambda x:x[1])[4]))
    return R
def _vue(s,p):
    """Part de l'image qu'occupe un plan, et part de lumière qu'il y reflète (Fresnel). 0 s'il est hors champ ou vu de dos."""
    import numpy as np
    k=s.camera;W=p['porteur'].matrix_world.normalized() if p['porteur'] else Matrix();c,u,v,n=W@p['c'],W.to_3x3()@p['u'],W.to_3x3()@p['v'],W.to_3x3()@p['n'];g=(np.arange(60)+.5)/60-.5;a,b=np.meshgrid(g*p['l'],g*p['h']);X=np.array(c)+a.reshape(-1,1)*np.array(u)+b.reshape(-1,1)*np.array(v)
    I=k.matrix_world.normalized().inverted();x=X@np.array(I.to_3x3()).T+np.array(I.translation);F=k.data.view_frame(scene=s);e=Vector(k.matrix_world.translation);D=np.array(e)-X;r=np.linalg.norm(D,axis=1);cs=D@np.array(n)/r;z=-x[:,2]
    if k.data.type!='PERSP':return 1.,1.                          # caméra sans perspective : on garde le plan
    fx=[q.x/-q.z for q in F];fy=[q.y/-q.z for q in F];ok=(z>.05)&(cs>0);z=np.where(ok,z,1);ok&=(x[:,0]/z>min(fx))&(x[:,0]/z<max(fx))&(x[:,1]/z>min(fy))&(x[:,1]/z<max(fy))
    if not ok.any():return 0.,0.
    q=(p['aire']/3600*cs*r/z**3)[ok];q*=min(1,(max(fx)-min(fx))*(max(fy)-min(fy))/q.sum());t=1/((max(fx)-min(fx))*(max(fy)-min(fy)));return float(q.sum()*t),float((q*(.9 if p['genre']=='miroir' else .04+.96*(1-cs[ok])**5)).sum()*t)
def reflets(oui=True,scene=None,sondes=2):
    """Vrai reflet de la scène sur les surfaces lisses, sous EEVEE. À appeler quand la caméra est posée, et à rappeler si elle ou le décor change.
    Partout : reflet tracé à l'écran en demi-résolution, déformé par la normal map, flouté par la roughness, dosé par Fresnel.
    En plus, les plans très lisses qui comptent le plus dans l'image (sol de marbre, miroir, vitre) reçoivent une sonde plane, qui voit aussi hors cadre.
    Chaque sonde redessine la scène : « sondes » en fixe le nombre maximum, et elles s'éteignent quand leur surface sort du champ.
    reflets(False) rend l'image d'avant. La case « Reflets de la scène » coupe seulement les sondes et le miroir : Blender ne permet pas d'y relier la trace."""
    s=scene or bpy.context.scene;e=s.eevee;o=e.ray_tracing_options
    for x in [x for x in s.objects if x.get('reflet')]:d=x.data;bpy.data.objects.remove(x);bpy.data.lightprobes.remove(d)
    if not oui:
        if 'reflets avant' in s:a=s['reflets avant'];e.use_raytracing=bool(a['trace']);e.ray_tracing_method=a['methode'];o.trace_max_roughness=a['seuil'];o.resolution_scale=a['resolution'];e.fast_gi_distance=a['rayon'];del s['reflets avant']
        s[REFLETS]=False;s.update_tag();return []
    if 'reflets avant' not in s:s['reflets avant']=dict(trace=e.use_raytracing,methode=e.ray_tracing_method,seuil=o.trace_max_roughness,resolution=o.resolution_scale,rayon=e.fast_gi_distance)
    s[REFLETS]=True;s.id_properties_ui(REFLETS).update(description="Sondes planes et miroir. Pour revoir tout le rendu d'avant : reflets(False) ; ou à la main, Raytracing : Method = Light Probe et Max Roughness = 0.")
    if not s['reflets avant']['trace']:occlusion(False,s)   # moteur allumé pour les reflets seuls, sans ajouter d'occlusion
    _tracer(e);R=[]
    if sondes and s.camera:
        bpy.context.view_layer.update();P=_surfaces(s);im=s.frame_current;fixe=not(_anime(s.camera) or s.camera.data.animation_data or any(m.camera for m in s.timeline_markers) or any(p['porteur'] for p in P))
        pas=max(1,(s.frame_end-s.frame_start)//60);T=[im] if fixe or not P else sorted({*range(s.frame_start,s.frame_end+1,pas),s.frame_end});V=[]
        for t in T:
            if not fixe:s.frame_set(t)
            V.append([_vue(s,p) for p in P])
        if not fixe:s.frame_set(im)
        for p,vu in zip(P,zip(*V)):p['image']=max(x[0] for x in vu);p['poids']=max(x[1] for x in vu);p['vu']=[x[0]>0 for x in vu]
        for p in sorted((p for p in P if p['poids']>=.004),key=lambda p:-p['poids'])[:sondes]:
            J=[]                                              # images où la surface est dans le champ, avec une marge
            for t,x in zip(T,p['vu']):
                if x:J=J[:-1]+[(J[-1][0],t+pas)] if J and t-pas<=J[-1][1] else J+[(t-pas,t+pas)]
            while len(J)>6:i=min(range(1,len(J)),key=lambda i:J[i][0]-J[i-1][1]);J[i-1:i+1]=[(J[i-1][0],J[i][1])]
            d=bpy.data.lightprobes.new('Reflet '+p['genre'],'PLANE');d.influence_distance=.05;x=bpy.data.objects.new(d.name,d);x['reflet']=1;s.collection.objects.link(x)
            m=Matrix((p['u'],p['v'],p['n'])).transposed().to_4x4();m.translation=p['c']+p['n']*.005
            if p['porteur']:x.parent=p['porteur'];x.matrix_parent_inverse=Matrix.Diagonal((*(1/k for k in p['porteur'].matrix_world.to_scale()),1))
            x.matrix_basis=m@Matrix.Diagonal((p['l']/2,p['h']/2,1,1));q='not v' if fixe or all(p['vu']) else 'not(v and('+' or '.join('%d<=frame<=%d'%j for j in J)+'))'
            _piloter(x,'hide_render',q,s,REFLETS);_piloter(x,'hide_viewport',q,s,REFLETS);x['image']=p['image'];x['poids']=p['poids'];R.append(x)
        s['reflets plans']=' | '.join('%s %.2f m2, %.1f %% de l\'image, poids %.4f'%(p['genre'],p['aire'],100*p['image'],p['poids']) for p in sorted(P,key=lambda p:-p['poids'])[:8])
    s.update_tag();return R
PARTICULES='Particules'
FEUX={'Feu de camp':(1,1),'Torche':(.6,1),'Flamme':(1,1),'Cheminée':(.8,0),'Bombe':(.5,0),'Volcan':(3,3)}   # braises, fumée (0 : aucune, la cheminée l'avale)
POUDREUX=('pavé','pierre','terre','sable','gravier','neige','herbe','paille','chaume','brique','roche')   # sols qui poudrent sous les pas ; ni marbre, ni parquet, ni tapis
def _matiere_particule(nom,sorte):
    m=bpy.data.materials.get(nom)
    if m:return m
    m=bpy.data.materials.new(nom);m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;J=t.links.new;at=lambda a:(lambda n:(setattr(n,'attribute_type','INSTANCER'),setattr(n,'attribute_name',a),n)[2])(N('ShaderNodeAttribute'))
    so=N('ShaderNodeOutputMaterial');f=at('fondu');c=at('teinte')
    if sorte=='braise':
        e=N('ShaderNodeEmission');J(c.outputs['Color'],e.inputs[0]);J(f.outputs['Fac'],e.inputs[1]);J(e.outputs[0],so.inputs[0])
    else:   # fumée, grain : boule à bord fondu : dense au centre, transparente au contour
        w=N('ShaderNodeLayerWeight');w.inputs[0].default_value=.5;i=N('ShaderNodeMath');i.operation='SUBTRACT';i.inputs[0].default_value=1;J(w.outputs['Facing'],i.inputs[1]);q=N('ShaderNodeMath');q.operation='POWER';J(i.outputs[0],q.inputs[0]);q.inputs[1].default_value=2.4
        a=N('ShaderNodeMath');a.operation='MULTIPLY';J(q.outputs[0],a.inputs[0]);J(f.outputs['Fac'],a.inputs[1]);x=N('ShaderNodeMixShader');b=N('ShaderNodeEmission' if sorte=='grain' else 'ShaderNodeBsdfDiffuse');J(c.outputs['Color'],b.inputs[0]);J(a.outputs[0],x.inputs[0]);J(N('ShaderNodeBsdfTransparent').outputs[0],x.inputs[1]);J(b.outputs[0],x.inputs[2]);J(x.outputs[0],so.inputs[0])
        m.surface_render_method='BLENDED';m.use_transparency_overlap=False
    return m
def _groupe_particules():
    """Tout le mouvement se calcule depuis l'image courante : aucune simulation à cuire, et une image rendue seule est identique."""
    g=bpy.data.node_groups.get(PARTICULES)
    if g:return g
    g=bpy.data.node_groups.new(PARTICULES,'GeometryNodeTree');g.is_modifier=True;I=g.interface;I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    J=g.links.new
    def N(t,**q):
        n=g.nodes.new(t)
        for a,b in q.items():setattr(n,a,b)
        return n
    def lit(nom,ty='FLOAT'):n=N('GeometryNodeInputNamedAttribute',data_type=ty);n.inputs[0].default_value=nom;return n.outputs[0]
    def M(op,*v,vec=False):
        n=N('ShaderNodeVectorMath' if vec else 'ShaderNodeMath',operation=op)
        for i,x in enumerate(v):
            if hasattr(x,'node'):J(x,n.inputs[i])
            elif x is not None:n.inputs[i].default_value=x
        return n.outputs[1 if vec and op in('LENGTH','DOT_PRODUCT') else 0]
    def fois(v,k):n=N('ShaderNodeVectorMath',operation='SCALE');J(v,n.inputs[0]);J(k,n.inputs['Scale']);return n.outputs[0]
    e=N('NodeGroupInput');s=N('NodeGroupOutput');vie=lit('vie');h=lit('hasard');gr=lit('gonfle');fl=lit('flotte')
    age=M('DIVIDE',M('SUBTRACT',N('GeometryNodeInputSceneTime').outputs['Frame'],lit('naissance')),lit('cadence'));k0=M('DIVIDE',age,vie);k=M('MINIMUM',M('MAXIMUM',k0,0.),1.);age=M('MULTIPLY',k,vie)
    vif=M('MULTIPLY',M('GREATER_THAN',k0,0.),M('LESS_THAN',k0,.999))   # taille nulle avant et après : la liste reste la même d'une image à l'autre, sinon le flou de mouvement relierait des grains différents
    dep=fois(lit('vitesse','FLOAT_VECTOR'),M('MULTIPLY',age,M('SUBTRACT',1.,M('MULTIPLY',M('MULTIPLY',k,.5),lit('frein')))))
    no=N('ShaderNodeTexNoise',noise_dimensions='4D');no.inputs['Scale'].default_value=1.3;no.inputs['Detail'].default_value=1;ou=N('ShaderNodeCombineXYZ');J(M('MULTIPLY',h,97.),ou.inputs[0]);J(M('MULTIPLY',h,31.),ou.inputs[1]);J(ou.outputs[0],no.inputs['Vector']);J(M('MULTIPLY',age,lit('rythme')),no.inputs['W'])
    re=fois(M('SUBTRACT',no.outputs[1],(.5,.5,.5),vec=True),M('MULTIPLY',lit('remous'),M('MINIMUM',1.,M('ADD',k,fl))))
    po=N('GeometryNodeSetPosition');J(e.outputs[0],po.inputs[0]);J(M('ADD',dep,re,vec=True),po.inputs['Offset'])
    # fondu : apparaît vite, s'efface doucement ; les grains en suspension scintillent un peu
    fo=M('MULTIPLY',lit('force'),M('MULTIPLY',M('MINIMUM',1.,M('ADD',M('MULTIPLY',k,8.),fl)),M('POWER',M('SUBTRACT',1.,k),1.3)))
    ta=M('MULTIPLY',M('MULTIPLY',vif,lit('taille')),M('ADD',M('MULTIPLY',M('SUBTRACT',1.,gr),M('SUBTRACT',1.,k)),M('MULTIPLY',gr,M('ADD',.3,M('MULTIPLY',.7,M('SQRT',k))))))
    x=po.outputs[0]
    for nom,ty,v in(('fondu','FLOAT',fo),('teinte','FLOAT_VECTOR',lit('teinte','FLOAT_VECTOR'))):
        q=N('GeometryNodeStoreNamedAttribute',data_type=ty,domain='POINT');J(x,q.inputs[0]);q.inputs['Name'].default_value=nom;J(v,q.inputs['Value']);x=q.outputs[0]
    pt=N('GeometryNodeMeshToPoints');J(x,pt.inputs[0]);jo=N('GeometryNodeJoinGeometry');ge=lit('genre')
    for i,(nom,sorte,sub) in enumerate((('Particule lumineuse','braise',1),('Particule de fumée','fumee',3),('Grain de poussière','grain',2))):
        b=N('GeometryNodeMeshIcoSphere');b.inputs[0].default_value=1;b.inputs[1].default_value=sub;l=N('GeometryNodeSetShadeSmooth');J(b.outputs[0],l.inputs[0]);ma=N('GeometryNodeSetMaterial');J(l.outputs[0],ma.inputs[0]);ma.inputs['Material'].default_value=_matiere_particule(nom,sorte)
        c=N('FunctionNodeCompare',data_type='FLOAT',operation='EQUAL');J(ge,c.inputs[0]);c.inputs[1].default_value=i;c.inputs['Epsilon'].default_value=.1;n=N('GeometryNodeInstanceOnPoints');J(pt.outputs[0],n.inputs[0]);J(c.outputs[0],n.inputs['Selection']);J(ma.outputs[0],n.inputs['Instance']);J(ta,n.inputs['Scale']);J(n.outputs[0],jo.inputs[0])
    J(jo.outputs[0],s.inputs[0])
    for i,n in enumerate(g.nodes):n.location=(220*(i//6),-190*(i%6))
    return g
def _sol(s,g,p):   # matière du sol sous un point, sans compter les personnages
    o=Vector(p)+Vector((0,0,.05))
    for _ in range(8):
        ok,q,n,i,x,m=s.ray_cast(g,o,(0,0,-1),distance=.4)
        if not ok:return None
        if not any(y.type=='ARMATURE' for y in x.modifiers) and n.z>.3:
            d=x.evaluated_get(g).data;return (d.materials[d.polygons[i].material_index] if i<len(d.polygons) and d.materials else None),q
        o=q-Vector((0,0,.002))
    return None
def particules(oui=True,scene=None,air=0,vent=(.10,.06,0),graine=1628):
    """Particules liées à ce qui se passe dans la scène. À appeler quand les objets et les animations sont posés, et à rappeler s'ils changent.
    Feux de la bibliothèque (feu de camp, torche, cheminée, flamme, bombe, volcan) : braises et fumée, qui restent en l'air si la flamme bouge.
    Personnages, animaux et Coucou : un peu de poussière à chaque pied qui se pose, seulement sur les sols qui poudrent, à la couleur du sol.
    air : nombre de grains en suspension devant la caméra, pour un intérieur (30 suffit). vent : m/s.
    Rien n'est simulé : tout se déduit du numéro d'image. Interrupteur : propriété de scène « Particules », ou particules(False)."""
    s=scene or bpy.context.scene;s[PARTICULES]=bool(oui);s.id_properties_ui(PARTICULES).update(description='Braises, fumée, poussière des pas et grains en suspension.')
    if not oui:s.update_tag();return None
    for o in [o for o in s.objects if o.get('particules')]:d=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(d)
    g=random.Random(graine);u=g.uniform;fps=s.render.fps/s.render.fps_base;im=s.frame_current;P=[];a,b=s.frame_start,s.frame_end
    def pose(p,ne,vie,v,taille,genre,teinte,force,gonfle=0,frein=0,remous=0,rythme=1,flotte=0):P.append((tuple(p),ne,vie,tuple(v),taille,genre,tuple(teinte),force,gonfle,frein,remous,rythme,flotte,g.random(),fps))
    F=[]
    for o in s.objects:
        n=o.get('objet') or o.name.split('.')[0]
        if n not in FEUX or o.hide_render:continue
        for x in(o,*o.children_recursive):
            if x.type!='MESH':continue
            K=[i for i,m in enumerate(x.data.materials) if m and m.name.split(' ')[0] in('B_feu','B_feu2')];v=[x.data.vertices[j].co for f in x.data.polygons if f.material_index in K for j in f.vertices]
            if v:F.append((x,Vector([(min(c[i] for c in v)+max(c[i] for c in v))/2 for i in range(3)]),Vector([max(c[i] for c in v)-min(c[i] for c in v) for i in range(3)]),FEUX[n]))
    R=[]
    for o in s.objects:
        if o.type!='ARMATURE' or o.hide_render or not _anime(o):continue
        O=[q for q in o.pose.bones if q.name.startswith(('Tibia','Patte','patte'))]
        if O:h=max((c.dimensions.z for c in o.children if c.type=='MESH'),default=1.6);R.append((o,O,max(.4,min(2,h/1.6)),{q.name:[] for q in O}))
    T=range(a-int(3*fps),b+1) if F and any(_anime(f[0]) for f in F) else range(a,b+1);M={i:[] for i in range(len(F))};bouge=bool(R) or T.start!=a
    for t in T if bouge else ():   # une seule lecture de l'animation pour tout le monde
        s.frame_set(t)
        for i,f in enumerate(F):M[i].append(f[0].matrix_world.copy())
        if t>=a:
            for o,O,h,D in R:
                for q in O:D[q.name].append(o.matrix_world@q.tail)
    if bouge:s.frame_set(im)
    for i,(o,c,d,(br,fu)) in enumerate(F):
        m0=o.matrix_world;e=m0.to_scale().z;t=a-3*fps;ou=lambda t:M[i][max(0,min(len(M[i])-1,int(t)-T.start))] if M[i] and _anime(o) else m0
        while t<b:   # braises
            m=ou(t);p=m@Vector((c.x+u(-.35,.35)*d.x,c.y+u(-.3,.3)*d.y,c.z+u(-.3,.25)*d.z));k=u(0,1);pose(p,t,u(.7,1.5)*(.55 if not fu else 1),(vent[0]*.8+u(-.12,.12),vent[1]*.8+u(-.12,.12),u(.55,1.0)*(.6 if not fu else 1)),u(.011,.020)*max(.75,e)*(1 if br<2 else 6),0,(1,.17+.16*k,.015+.02*k),u(3.5,5.5),0,.4,.35*e,1.4);t+=u(.7,1.9)/br/max(.5,min(1.5,e))
        t=a-3*fps
        while fu and t<b:
            m=ou(t);p=m@Vector((c.x+u(-.12,.12)*d.x,c.y+u(-.12,.12)*d.y,c.z+.42*d.z));k=u(.42,.6);pose(p,t,u(2.0,2.9),(vent[0]+u(-.03,.03),vent[1]+u(-.03,.03),u(.38,.52)),u(.24,.36)*e*fu,1,(k,k,k*1.03),u(.26,.38),1,.35,.55*e,.7);t+=u(1.2,2.2)
    dg=bpy.context.evaluated_depsgraph_get()
    for o,O,h,D in R:
        for q in O:
            L=D[q.name];bas=min(p.z for p in L);haut=False
            for i in range(1,len(L)-1):
                if L[i].z>bas+.035*h:haut=True
                elif haut and L[i].z<=bas+.018*h:   # le pied s'est levé, il vient de se poser
                    haut=False;x=_sol(s,dg,L[i])
                    if not x:continue
                    ma,sol=x;cl=ma.name.split(' brillance ')[1] if ma and ' brillance ' in ma.name else ''
                    if cl and not cl.startswith(POUDREUX):continue
                    co=ma.diffuse_color[:3] if cl else (.5,.45,.38);co=[min(.85,.45*z+.40*w) for z,w in zip(co,(1,.93,.83))]
                    for _ in range(7):an=u(0,2*pi);r=u(.03,.09)*h;from_=Vector((r*sin(an),r*cos(an),.02));pose(sol+from_,a+i+u(-.5,1),u(.55,1.0),(sin(an)*u(.12,.30)*h,cos(an)*u(.12,.30)*h,u(.06,.20)*h),u(.07,.13)*h,1,co,u(.55,.80),1,1,.10*h,1)
    c=s.camera
    if air and c:
        k=c.matrix_world.normalized();f=c.data.view_frame(scene=s)
        for _ in range(int(air)):z=u(2.4,6);x=[f[0].x+(f[2].x-f[0].x)*g.random(),f[0].y+(f[2].y-f[0].y)*g.random()];q=-f[0].z;pose(k@Vector((x[0]/q*z,x[1]/q*z,-z)),a-1e4,1e9,(0,0,0),u(.003,.006)*z**.5,2,(1,.93,.80),u(.25,.55),0,0,.9,.06,1)
    if not P:s.update_tag();return None
    me=bpy.data.meshes.new(PARTICULES);me.vertices.add(len(P));me.vertices.foreach_set('co',[z for p in P for z in p[0]])
    for i,(n,ty) in enumerate((('naissance','FLOAT'),('vie','FLOAT'),('vitesse','FLOAT_VECTOR'),('taille','FLOAT'),('genre','FLOAT'),('teinte','FLOAT_VECTOR'),('force','FLOAT'),('gonfle','FLOAT'),('frein','FLOAT'),('remous','FLOAT'),('rythme','FLOAT'),('flotte','FLOAT'),('hasard','FLOAT'),('cadence','FLOAT')),1):
        me.attributes.new(n,ty,'POINT').data.foreach_set('vector' if 'V' in ty else 'value',[z for p in P for z in(p[i] if 'V' in ty else (p[i],))])
    o=bpy.data.objects.new(PARTICULES,me);o['particules']=len(P);s.collection.objects.link(o);m=o.modifiers.new(PARTICULES,'NODES');m.node_group=_groupe_particules()
    o.visible_shadow=o.visible_glossy=False;o.hide_select=True;_piloter(o,'hide_render','not v',s,PARTICULES);_piloter(o,'hide_viewport','not v',s,PARTICULES);s.update_tag();return o
TRANSLUCIDE='Lumière traversante'
def translucide(oui=True,scene=None):
    """Interrupteur de la lumière qui traverse la peau, les feuilles, les pétales, la cire et les tissus fins (subsurface scattering)."""
    s=scene or bpy.context.scene;s[TRANSLUCIDE]=bool(oui);s.id_properties_ui(TRANSLUCIDE).update(description='Lumière qui traverse la peau, les feuilles, les pétales, la cire et les tissus fins. Décocher pour revoir les matières opaques.');s.update_tag()
BRUME='Lumière volumétrique'
def brume(oui=True,scene=None,densite=1,depuis=6,rayons=False,teinte=(1,.95,.88)):
    """Air légèrement visible. Dehors : une brume qui ne commence qu'à « depuis » mètres de la caméra, pour détacher le sujet du fond.
    rayons=True, pour un intérieur : des rais de lumière parallèles au soleil, comme par de hautes fenêtres hors champ.
    À appeler quand la caméra et la lumière sont posées. densite : 1 = 0,45 % de lumière diffusée par mètre. Interrupteur : propriété de scène
    « Lumière volumétrique », ou brume(False) ; décochée, elle ne coûte rien."""
    s=scene or bpy.context.scene;s[BRUME]=bool(oui);s.id_properties_ui(BRUME).update(description="Brume légère au loin, ou rais de lumière en intérieur. Décocher pour revoir l'air transparent.")
    if not oui:s.update_tag();return None
    for o in [o for o in s.objects if o.get('brume')]:
        d=o.data;m=d.materials[0];bpy.data.objects.remove(o);bpy.data.meshes.remove(d);bpy.data.materials.remove(m)
    c=s.camera;e=s.eevee;bpy.context.view_layer.update();k=c.matrix_world.translation if c else Vector((0,-8,1.5));S=max((o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render),key=lambda o:o.data.energy,default=None)
    e.volumetric_tile_size='8';e.volumetric_samples=32;e.volumetric_sample_distribution=.6;e.use_volumetric_shadows=False;e.volumetric_start=.5;e.volumetric_end=60 if not rayons else 16
    l=60 if not rayons else 14;me=bpy.data.meshes.new(BRUME);me.from_pydata([(x*l,y*l,z) for x in(-1,1) for y in(-1,1) for z in(-2,l*.5)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    m=bpy.data.materials.new(BRUME);m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;J=t.links.new
    def M(op,a,b=None,cl=False):
        n=N('ShaderNodeMath');n.operation=op;n.use_clamp=cl
        for i,x in enumerate((a,b)):
            if hasattr(x,'node'):J(x,n.inputs[i])
            elif x is not None:n.inputs[i].default_value=x
        return n.outputs[0]
    g=N('ShaderNodeNewGeometry').outputs['Position'];so=N('ShaderNodeOutputMaterial');v=N('ShaderNodeVolumeScatter');v.inputs['Color'].default_value=(*teinte,1);v.inputs['Anisotropy'].default_value=.25
    n=N('ShaderNodeVectorMath');n.operation='DISTANCE';J(g,n.inputs[0]);n.inputs[1].default_value=k;dist=n.outputs['Value']
    z=N('ShaderNodeSeparateXYZ');J(g,z.inputs[0]);haut=M('POWER',2.718,M('MULTIPLY',z.outputs[2],-1/(9 if not rayons else 6)))   # plus dense près du sol
    if rayons:   # nappes de densité qui contiennent la direction du soleil et celle du regard : elles se lisent comme des rais obliques
        d=(S.matrix_world.to_3x3()@Vector((0,0,1))) if S else Vector((-.5,-.5,.7));a=d.cross(c.matrix_world.to_3x3()@Vector((0,0,1)) if c else Vector((0,-1,0)));a=a.normalized() if a.length>.05 else Vector((1,0,0))
        q=N('ShaderNodeVectorMath');q.operation='DOT_PRODUCT';J(g,q.inputs[0]);q.inputs[1].default_value=a;x=N('ShaderNodeTexNoise');x.noise_dimensions='1D';x.inputs['Scale'].default_value=1.5;x.inputs['Detail'].default_value=1;J(q.outputs['Value'],x.inputs['W'])
        r=N('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';J(x.outputs[0],r.inputs[0]);r.inputs[1].default_value=.47;r.inputs[2].default_value=.60;f=N('ShaderNodeMapRange');f.interpolation_type='SMOOTHSTEP';J(dist,f.inputs[0]);f.inputs[1].default_value=depuis*.8;f.inputs[2].default_value=depuis*1.15   # rien devant le sujet
        den=M('MULTIPLY',M('MULTIPLY',M('MULTIPLY',r.outputs[0],f.outputs[0]),haut),.075*densite)
    else:
        r=N('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';J(dist,r.inputs[0]);r.inputs[1].default_value=depuis;r.inputs[2].default_value=depuis*3;den=M('MULTIPLY',M('MULTIPLY',r.outputs[0],haut),.0045*densite)
    J(den,v.inputs['Density']);J(v.outputs[0],so.inputs['Volume']);me.materials.append(m)
    o=bpy.data.objects.new(BRUME,me);o['brume']=1;s.collection.objects.link(o);o.location=(k.x,k.y,0);o.display_type='BOUNDS';o.hide_select=True;o.visible_shadow=False
    _piloter(o,'hide_render','not v',s,BRUME);_piloter(o,'hide_viewport','not v',s,BRUME);s.update_tag();return o
def flou(quantite=.4,scene=None,sujet=None,net=3):
    """Flou de mouvement d'EEVEE. quantite : part de l'image pendant laquelle l'obturateur reste ouvert, de 0 (aucun flou) à 1 ; .5 = cinéma.
    Ce qui ne bouge pas à l'écran reste net : décor en plan fixe, ou sujet suivi par la caméra.
    sujet : objet (ou liste) à garder net même s'il traverse le cadre, par exemple le squelette de Coucou. EEVEE ne sait pas épargner un seul
    objet : l'obturateur se referme donc, image par image, pour que sa tête et son corps ne filent jamais de plus de « net » pixels.
    À rappeler si l'animation change. Interrupteur : case « Motion Blur » des propriétés de rendu, ou flou(0) / flou(False)."""
    s=scene or bpy.context.scene;r=s.render;q=.4 if quantite is True else float(quantite);c=s.camera
    if s.get('flou images'):
        a,b=s['flou images'];del s['flou images']
        for f in range(a,b+1):
            try:r.keyframe_delete('motion_blur_shutter',frame=f)
            except RuntimeError:pass
    r.use_motion_blur=q>0
    if q<=0:return
    r.motion_blur_shutter=min(1,q);r.motion_blur_position='CENTER';s.eevee.motion_blur_steps=1;s.eevee.motion_blur_max=32;s.eevee.motion_blur_depth_scale=100
    if not sujet or not c:return
    from bpy_extras.object_utils import world_to_camera_view as vue
    L=list(sujet) if isinstance(sujet,(list,tuple)) else [sujet];im=s.frame_current;P=[];T=range(s.frame_start-1,s.frame_end+2);x,y=r.resolution_x,r.resolution_y
    for f in T:
        s.frame_set(f);P.append([(v.x*x,v.y*y) for o in L for p in([o.matrix_world@b.head for b in o.pose.bones if b.name in('Tete','tete','Corps','maison')] if o.type=='ARMATURE' else [o.matrix_world.translation]) for v in(vue(s,c,p),)])
    s.frame_set(im);V=[max((((a[0]-b[0])**2+(a[1]-b[1])**2)**.5 for a,b in zip(p,n)),default=0)/2 for p,n in zip(P,P[2:])]   # pixels par image
    for f,v in zip(range(s.frame_start,s.frame_end+1),V):r.motion_blur_shutter=min(q,1,net/max(v,.001));r.keyframe_insert('motion_blur_shutter',frame=f)
    s['flou images']=(s.frame_start,s.frame_end);s.frame_set(im)
ETALONNAGE='Étalonnage'
def _groupe_etalonnage():
    g=bpy.data.node_groups.get(ETALONNAGE)
    if g:return g
    g=bpy.data.node_groups.new(ETALONNAGE,'CompositorNodeTree');I=g.interface;I.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');I.new_socket('Image',in_out='INPUT',socket_type='NodeSocketColor')
    for n,v,a,b in(('Actif',1,0,1),('Contraste',.15,-.5,.5),('Hautes lumières',.80,.3,1),('Chaleur',.4,0,2),('Vignettage',.15,0,1),('Grain',.05,0,.3)):x=I.new_socket(n,in_out='INPUT',socket_type='NodeSocketFloat');x.default_value=v;x.min_value=a;x.max_value=b
    N=g.nodes.new;J=g.links.new;e=N('NodeGroupInput');s=N('NodeGroupOutput');E=lambda n:e.outputs[n]
    def M(op,*v,cl=False):
        n=N('ShaderNodeMath');n.operation=op;n.use_clamp=cl
        for i,x in enumerate(v):
            if hasattr(x,'node'):J(x,n.inputs[i])
            else:n.inputs[i].default_value=x
        return n.outputs[0]
    def mix(f,a,b):   # nombres
        return M('ADD',M('MULTIPLY',a,M('SUBTRACT',1.,f)),M('MULTIPLY',b,f))
    q=N('CompositorNodeSeparateColor');J(E('Image'),q.inputs[0]);C=[q.outputs[i] for i in range(3)];L=M('MAXIMUM',M('ADD',M('ADD',M('MULTIPLY',C[0],.2126),M('MULTIPLY',C[1],.7152)),M('MULTIPLY',C[2],.0722)),1e-4)
    k=M('SMOOTH_MIN',M('POWER',M('DIVIDE',L,.18),E('Contraste')),1.03,.12)                                        # contraste sur la clarté seule : la teinte ne bouge pas. Il creuse les ombres sans pousser les clairs, sinon l'usure des murs blancs s'efface
    t=M('SMOOTH_MIN',M('SQRT',L),1.,.1)                                                 # 0 dans l'ombre, 1 en pleine lumière
    T=[M('ADD',1.,M('MULTIPLY',E('Chaleur'),mix(t,a,b))) for a,b in((-.05,.035),(-.005,.005),(.07,-.05))]   # ombres froides, lumières chaudes
    co=N('CompositorNodeImageCoordinates');J(E('Image'),co.inputs[0]);d=N('ShaderNodeVectorMath');d.operation='DISTANCE';J(co.outputs['Normalized'],d.inputs[0]);d.inputs[1].default_value=(.5,.5,0);r=N('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';J(d.outputs['Value'],r.inputs[0]);r.inputs[1].default_value=.30;r.inputs[2].default_value=.72;vi=M('SUBTRACT',1.,M('MULTIPLY',r.outputs[0],E('Vignettage')))
    kv=M('MULTIPLY',k,vi);C=[M('MULTIPLY',M('MULTIPLY',c,kv),x) for c,x in zip(C,T)]
    # hautes lumières : au-delà du seuil, le canal le plus fort tend vers 1 sans l'atteindre et les deux autres suivent (formule Khronos PBR Neutral)
    p=M('MAXIMUM',M('MAXIMUM',M('MAXIMUM',C[0],C[1]),C[2]),1e-4);h=E('Hautes lumières');D=M('SUBTRACT',1.0001,h);pn=M('SUBTRACT',1.,M('DIVIDE',M('MULTIPLY',D,D),M('MAXIMUM',M('SUBTRACT',M('ADD',p,D),h),1e-4)));fort=M('GREATER_THAN',p,h);pf=mix(fort,p,pn);rp=M('DIVIDE',pf,p);bl=M('MULTIPLY',fort,M('SUBTRACT',1.,M('DIVIDE',1.,M('ADD',1.,M('MULTIPLY',.15,M('MAXIMUM',M('SUBTRACT',p,pn),0.))))));A=[mix(bl,M('MULTIPLY',c,rp),pf) for c in C]
    w=N('ShaderNodeMapRange');w.interpolation_type='SMOOTHSTEP';J(p,w.inputs[0]);w.inputs[1].default_value=.8;w.inputs[2].default_value=1.   # au-delà du blanc, canal par canal : les murs clairs gardent leurs nuances et l'orange des flammes vire au jaune au lieu de rosir
    seul=lambda c:mix(M('GREATER_THAN',c,h),c,M('SUBTRACT',1.,M('DIVIDE',M('MULTIPLY',D,D),M('MAXIMUM',M('SUBTRACT',M('ADD',c,D),h),1e-4))));C=[mix(w.outputs[0],a,seul(c)) for a,c in zip(A,C)]
    fr=N('CompositorNodeSceneTime').outputs['Frame'];m=N('ShaderNodeVectorMath');m.operation='SCALE';J(co.outputs['Pixel'],m.inputs[0]);m.inputs['Scale'].default_value=.62;z=N('ShaderNodeCombineXYZ');J(M('MULTIPLY',fr,7.3),z.inputs[2]);a=N('ShaderNodeVectorMath');a.operation='ADD';J(m.outputs[0],a.inputs[0]);J(z.outputs[0],a.inputs[1])
    no=N('ShaderNodeTexNoise');no.noise_dimensions='3D';no.inputs['Scale'].default_value=1;no.inputs['Detail'].default_value=0;J(a.outputs[0],no.inputs['Vector']);gr=M('ADD',1.,M('MULTIPLY',M('SUBTRACT',no.outputs[0],.5),M('MULTIPLY',E('Grain'),M('SUBTRACT',9.,M('MULTIPLY',t,7.)))))   # plus présent dans les tons sombres, change à chaque image
    u=N('CompositorNodeCombineColor');[J(M('MULTIPLY',c,gr),u.inputs[i]) for i,c in enumerate(C)];J(q.outputs[3],u.inputs[3])
    x=N('ShaderNodeMix');x.data_type='RGBA';J(E('Actif'),x.inputs[0]);J(E('Image'),x.inputs[6]);J(u.outputs[0],x.inputs[7]);J(x.outputs[2],s.inputs[0])
    for i,n in enumerate(g.nodes):n.location=(200*(i//8),-170*(i%8))
    return g
def etalonnage(oui=True,scene=None,contraste=None,lumieres=None,chaleur=None,vignettage=None,grain=None):
    """Étalonnage léger, en dernier : contraste, hautes lumières retenues (rien ne brûle, les teintes restent), ombres un peu froides et lumières
    un peu chaudes, coins à peine assombris, grain fin. À poser sur une vue « Standard » : le rose de Coucou n'y bouge presque pas.
    Tout se règle sur le nœud « Étalonnage » du compositing, ou ici ; 0 coupe chaque effet (lumieres=1 : hautes lumières brutes).
    Interrupteur : propriété de scène « Étalonnage », ou etalonnage(False)."""
    s=scene or bpy.context.scene;s[ETALONNAGE]=bool(oui);s.id_properties_ui(ETALONNAGE).update(description='Contraste, hautes lumières, teintes, vignettage et grain. Décocher pour revoir le rendu brut.');t=s.compositing_node_group
    n=next((n for n in t.nodes if n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith(ETALONNAGE)),None) if t else None
    if not oui and not n:return None
    if not t:
        t=bpy.data.node_groups.new('Compositing','CompositorNodeTree');t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');a=t.nodes.new('CompositorNodeRLayers');a.scene=s;z=t.nodes.new('NodeGroupOutput');z.location=(700,0);t.links.new(a.outputs[0],z.inputs[0]);s.compositing_node_group=t
    if not n:   # juste avant la sortie, après ce que la scène fait déjà
        z=next(x for x in t.nodes if x.type=='GROUP_OUTPUT');av=z.inputs[0].links[0].from_socket;n=t.nodes.new('CompositorNodeGroup');n.node_tree=_groupe_etalonnage();n.name=n.label=ETALONNAGE;n.width=220;n.location=(z.location.x-300,z.location.y);t.links.new(av,n.inputs['Image']);t.links.new(n.outputs[0],z.inputs[0]);_piloter(n.inputs['Actif'],'default_value','v',s,ETALONNAGE)
    for k,v in(('Contraste',contraste),('Hautes lumières',lumieres),('Chaleur',chaleur),('Vignettage',vignettage),('Grain',grain)):
        if v is not None:n.inputs[k].default_value=v
    s.render.use_compositing=True;s.render.compositor_device='GPU';s.update_tag();return n
def _charger(nom):
    if nom not in INDEX:raise KeyError(f"« {nom} » absent. Proches : {chercher(nom[:4])[:8]}")
    if nom in _m:
        try:_m[nom].name;return _m[nom]
        except ReferenceError:pass
    avant=set(bpy.data.materials);ga=set(bpy.data.node_groups);ia=set(bpy.data.images)
    with bpy.data.libraries.load(os.path.join(DOSSIER,INDEX[nom]['fichier'])) as(a,b):b.collections=[nom]
    c=b.collections[0];c.asset_clear()
    for m in set(bpy.data.materials)-avant:      # une seule copie de chaque matière
        base=m.name.split('.')[0]
        if base!=m.name and base in bpy.data.materials:m.user_remap(bpy.data.materials[base]);bpy.data.materials.remove(m)
    for g in set(bpy.data.node_groups)-ga:        # des groupes d'usure, de relief et de brillance
        base=g.name.split('.')[0]
        if base!=g.name and base in bpy.data.node_groups:g.user_remap(bpy.data.node_groups[base]);bpy.data.node_groups.remove(g)
    for i in set(bpy.data.images)-ia:             # et des cartes
        base=i.name.split('.')[0]
        if base!=i.name and base.startswith(('relief_','brillance_')) and base in bpy.data.images:i.user_remap(bpy.data.images[base]);bpy.data.images.remove(i)
    M=[m.name for o in c.objects if o.type=='MESH' for m in o.data.materials if m]
    if RELIEF not in bpy.context.scene and any(' relief ' in m for m in M):bpy.context.scene[RELIEF]=True
    if USURE not in bpy.context.scene and any(' usure ' in m for m in M):usure()
    if BRILLANCE not in bpy.context.scene and any(' brillance ' in m for m in M):bpy.context.scene[BRILLANCE]=True
    e=bpy.context.scene.eevee
    if not e.use_raytracing and e.fast_gi_method!='AMBIENT_OCCLUSION_ONLY':occlusion()   # une seule fois : ni rallumée si on l'a coupée, ni imposée à un raytracing déjà réglé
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
