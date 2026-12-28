# Épisode 2, la guerre des émeus : bruitages, musique, sous-titres et assemblage des plans rendus.
# Depuis la racine du projet, une fois tous les plans rendus dans Scènes/ :
#   blender -b --factory-startup -P Blender/scripts/emeus_montage.py -- musique=<The Builder.mp3> voix=<prise.mp3 ou dossier> sortie=Rendus/ep02_emeus.mp4
#   voix : un fichier, déjà calé par caler_voix.py, ou un dossier de phrases 0_0.wav, 0_1.wav... Sans elle, le montage est muet de narrateur.
#   options : son (s'arrête après le mixage), sans=soustitres
import bpy,sys,os,wave,re
import numpy as np,aud
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emeus_minutage as TT
from emeus_minutage import T0,DUREE,DEBUT,FIN,TOTAL,phrase,phrases,mots,RACINE,EP
a=sys.argv[sys.argv.index('--')+1:];o=dict(x.split('=',1) for x in a if '=' in x)
SR=48000;N=int(TOTAL*SR);rng=np.random.default_rng(3);pi=np.pi
def lire(f,mono=True):
    s=aud.Sound.file(os.path.abspath(f));r=s.specs[0]
    if r!=SR:s=s.resample(SR,aud.RESAMPLE_HIGH if hasattr(aud,'RESAMPLE_HIGH') else 3)
    d=np.array(s.data(),np.float32).reshape(-1,int(s.specs[1]));return d.mean(1) if mono else(d if d.shape[1]==2 else np.repeat(d[:,:1],2,1))
fx=np.zeros(N+SR*4)
def add(y,t,g):
    i=int(t*SR)
    if i>=0:fx[i:i+len(y)]+=y*g
X=lambda d:np.arange(int(d*SR))/SR
def tick(f=1700):x=X(.05);return(np.sin(2*pi*f*x)+.4*np.sin(2*pi*f*2.7*x))*np.exp(-x*130)
def thud(f,d=.25):x=X(d);return np.sin(2*pi*(f*x+18*(1-np.exp(-x*30))/30))*np.exp(-x*18)+.2*rng.normal(0,1,len(x))*np.exp(-x*90)
def bruit(d,w,env):x=X(d);y=np.convolve(rng.normal(0,1,len(x)),np.ones(w)/w,'same')*np.sqrt(w);return y*env(x/d)
def pop():x=X(.09);return np.sin(2*pi*(420*x+2600*x*x))*np.exp(-x*32)
def clac():return thud(230,.12)
def glisse(d,f0,f1):x=X(d);return np.sin(2*pi*np.cumsum(f0+(f1-f0)*x/d)/SR)*np.sin(pi*x/d)
def metal(f,d=.35):x=X(d);return sum(k*np.sin(2*pi*f*m*x)*np.exp(-x*v) for m,k,v in((1,1,14),(2.76,.6,20),(5.4,.35,32)))
def cloche(f):x=X(.9);return sum(k*np.sin(2*pi*f*m*x)*np.exp(-x*v) for m,k,v in((1,1,5),(2,.4,8),(3,.2,11)))
def tir():x=X(.13);return(np.convolve(rng.normal(0,1,len(x)),np.ones(5)/5,'same')*2.2+.9*np.sin(2*pi*(120*x-260*x*x)))*np.exp(-x*42)
def course(a,b,n,g,f=(70,120)):   # beaucoup de pattes ; le volume monte puis redescend
    for t in np.sort(rng.uniform(a,b,n)):add(thud(rng.uniform(*f),.10),t,g*(.35+.65*np.sin(pi*(t-a)/(b-a))))
def vent(a,b,g,w=90):
    x=X(b-a);y=np.convolve(rng.normal(0,1,len(x)),np.ones(w)/w,'same')*np.sqrt(w)*(.6+.4*np.sin(2*pi*x/3.7));k=int(.25*SR);y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);add(y,a,g)
# --- bruitages, aux mêmes instants que les gestes de emeus_episode.py
T=T0['0_accroche'];vent(0,T0['1_intro'],.010)
for k in range(12):
    t=.75+k*.24
    if t<phrase(0,1):add(bruit(.07,6,lambda u:(1-u)**3),t,.030)
course(1.1,3.4,34,.10,(150,240));course(1.6,4.1,60,.16)
i=os.path.join(RACINE,'Médias','intro.flac');add(lire(i),T0['1_intro'],.9)
T=T0['2_champ'];n=DEBUT[2]-T+1.15;vent(T,T0['3_ministre'],.010);add(clac(),T+.14,.30);add(pop(),T+.24,.25);add(pop(),T+n+.05,.30)
for k in range(6):add(pop(),T+n+.58+.10*k,.16)
for k in range(40):add(pop()*(.6+.4*rng.random()),T+n+1.05+.75*k/40+rng.uniform(0,.15),.05)
course(T+n+.5,T+n+2.1,60,.07)
T=T0['3_ministre'];b=phrase(3,1);t=DEBUT[3]+.75;add(pop(),t,.30);add(pop()*.6,b,.2)
for k in(0,.32):add(thud(330,.10),b+.12+k,.10)
add(cloche(880),b+.38,.10);add(cloche(1318),b+.46,.10);course(b+.5,b+1.3,14,.05,(180,300))
T=T0['4_soldats'];vent(T,T0['5_autres_oiseaux'],.010);t0,t1,t2=(phrase(4,k) for k in range(3))
for k in range(3):add(thud(120,.22),t0+.18+.24*k,.34)
for k in range(2):add(thud(85,.3),t1+.28+.34*k,.38);add(metal(420),t1+.28+.34*k,.09)
for k in range(5):add(thud(150-8*k,.2),t2+.16+.17*k,.34);add(tick(700),t2+.17+.17*k,.08)
T=T0['5_autres_oiseaux'];b=phrase(5,1);f=FIN[5];vent(T,T0['6_premier_jour'],.012)
add(glisse(.75,300,240),b-.05,.018);add(glisse(.45,240,330),f+.38,.030);add(metal(620,.2),f+.85,.10);add(glisse(.55,900,260),f+1.0,.045);add(bruit(.6,8,lambda u:np.sin(pi*u)),f+1.0,.040)
T=T0['6_premier_jour'];vent(T,T0['7_embuscade'],.010);t1,t2=phrase(6,1),phrase(6,2)
for k in range(9):add(tir(),t1+.08+.125*k,.15);add(tir(),t1+.14+.125*k,.11)
for k in range(14):add(tick(rng.uniform(2300,3200)),t1+.25+.11*k,.035)
course(t1+.25,t1+2.1,150,.13);add(bruit(1.3,30,lambda u:np.sin(pi*u)**1.4),t1+.3,.09);add(pop(),t2+1.32,.28)
T=T0['7_embuscade'];vent(T,T0['8_enrayee'],.010)
for k in range(int(DUREE['7_embuscade']/.052)):t=T+k*.052;add(thud(rng.uniform(70,130),.09),t,.035+.075*(t-T)/DUREE['7_embuscade'])
T=T0['8_enrayee'];vent(T,T0['9_camion'],.010)
for k in range(8):add(tick(1100 if k%2 else 900),T+.15+.13*k,.20);add(metal(300,.10),T+.15+.13*k,.05)
add(bruit(.4,14,lambda u:(1-u)**2),T+.42,.16)
for x in(1.55,2.0):add(metal(760,.25),T+x,.15);add(tick(1500),T+x,.12)
T,U=T0['9_camion'],T0['11_semaine'];x=X(U-T);f=46+7*np.clip(x/3.8,0,1)+1.5*np.sin(2*pi*3.1*x);ph=np.cumsum(f)/SR;m=(2*(ph%1)-1)+.6*(2*((ph*2.01)%1)-1);m=np.convolve(m,np.ones(28)/28,'same')*(.8+.2*np.sin(2*pi*ph/2));k=int(.08*SR);m[:k]*=np.linspace(0,1,k);m[-k:]*=np.linspace(1,0,k);add(m,T,.085)
for k in range(int((U-T)/.17)):add(metal(rng.uniform(260,520),.12),T+k*.17+rng.uniform(0,.06),.022)
course(T+.2,T0['10_accelere'],110,.13);course(T0['10_accelere'],U-.05,60,.10);b=phrase(8,1);add(bruit(.5,20,lambda u:np.sin(pi*u)),b+1.5,.09)
t=FIN[9];add(tick(2300),t-.05,.12);add(glisse(.5,520,1250),t+.72,.07)
for k in range(10):add(tick(2000+90*k),t+.85+.07*k,.07)
T=T0['11_semaine'];vent(T,T0['12_rappel'],.010);tb,te=TT.NOMBRES
add(pop(),tb,.32);add(thud(110,.2),tb+.08,.2);add(pop(),te,.32);add(pop()*.7,te-.02,.16)
for k in range(9):add(metal(rng.uniform(2400,3600),.18),tb-.5+.09*k,.022)
T=T0['12_rappel'];st=DEBUT[11]+.55;vent(T,T0['13_soir'],.010)
for k in range(int((st-T)/.21)):add(thud(260 if k%2 else 230,.07),T+k*.21,.12)
for k in range(int((T0['13_soir']-st-1.4)/.30)):add(thud(190,.08),st+1.4+k*.30,.11)
add(clac(),st+.02,.18)
T,U=T0['13_soir'],T0['14_cloture'];vent(T,U,.020)   # le soir : vent et grillons, aucun effet comique
for k in range(int((U-T-.6)/.62)):
    for q in range(3):add(np.sin(2*pi*4300*X(.03))*np.hanning(len(X(.03))),T+.3+k*.62+q*.045,.010)
T=T0['14_cloture'];b=phrase(13,1);k_=phrase(14,1);vent(T,TOTAL-.3,.010)
for k in range(3):add(thud(100,.3),b+.24+.17*k,.40);add(metal(520+60*k,.45),b+.24+.17*k,.10)
add(pop(),k_+.28,.10);D=DUREE['14_cloture'];z=T+max(D-1.05,k_-T+2.15);add(clac(),z+.16,.40);add(clac(),z+.55,.50)
# --- voix
vo=np.zeros(N+SR*4);v=o.get('voix')
def poser(y,t):k=int(.012*SR);y=y.copy();y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);i=int(t*SR);vo[i:i+len(y)]+=y
if v and os.path.isdir(v):
    for i in range(len(DEBUT)):
        for k,(t,_) in enumerate(phrases(i)):y=lire(os.path.join(v,'%d_%d.wav'%(i,k)));q=np.flatnonzero(np.abs(y)>.01);poser(y[q[0]:q[-1]+1],t)
elif v:
    y=lire(v)
    for i,l in enumerate(TT.L):
        for s,e,p in l['prise']:poser(y[int(s*SR):int(e*SR)],DEBUT[i]+p)
fx,vo=fx[:N],vo[:N]
# --- musique : "The Builder", Kevin MacLeod (incompetech.com), CC BY 4.0. Elle s'arrête quand l'arme s'enraye, quand on les renvoie, et se tait le soir.
rms=lambda x:np.sqrt(np.mean(x[np.abs(x)>.02]**2)) if(np.abs(x)>.02).any() else 1
mu=np.zeros((N,2));tt=np.arange(N)/SR;sortie_=z+.55
if o.get('musique'):
    st_=lire(o['musique'],False);c=T0['14_cloture']+(b-T0['14_cloture'])+.24
    e=T0['2_champ']+.20;s0=7.58   # le morceau démarre pour de bon à 7,58 s ; sa dernière note est à 112,98 s
    i0=int(max(0,e-s0)*SR);d0=int(max(0,s0-e)*SR);n=int(st*SR)-i0;mu[i0:i0+n]=st_[d0:d0+n]
    i=int(c*SR);d=int((112.98-sortie_)*SR);y=st_[i+d:N+d];mu[i:i+len(y)]=y
    j=T0['8_enrayee']+.42;g=T0['9_camion'];env=np.interp(tt,[0,.3,T0['1_intro']-.05,T0['1_intro']+.05,e-.12,e,j,j+.05,g-.05,g,st,st+.04,c-.03,c,TOTAL-.25,TOTAL],[0,.55,.55,.35,.35,1,1,0,0,1,1,0,0,1,1,0]);mu*=(.080/rms(mu))*env[:,None]
b_=int(.02*SR);w_=int(.3*SR)
if v:p=np.convolve(vo**2,np.ones(b_)/b_,'same')**.5;act=(p>.012).astype(float)
else:act=np.zeros(N);[act.__setitem__(slice(int(s*SR),int(f_*SR)),1) for i in range(len(DEBUT)) for s,f_ in phrases(i)]
act=np.clip(np.convolve(act,np.ones(w_)/w_,'same')*1.6,0,1);voix=vo*(.17/rms(vo)) if v else vo;m2=mu*(1-.60*act)[:,None];f2=fx*.8*(1-.55*act);mix=np.tanh(((voix+f2)[:,None]+m2)/.9)*.9
db=lambda x,s,e:round(20*np.log10(np.sqrt(np.mean(x[int(s*SR):int(e*SR)]**2))+1e-9))
if v:
    for i in range(len(DEBUT)):print('## réplique %2d  voix %d dB  musique %d  bruitages %d'%(i,db(voix,DEBUT[i],FIN[i]),db(m2,DEBUT[i],FIN[i]),db(f2,DEBUT[i],FIN[i])))
print('## crête %.2f'%np.abs(mix).max())
son=os.path.splitext(os.path.abspath(o['sortie']))[0]+'.wav'
with wave.open(son,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
if 'son' in a:sys.exit()
# --- sous-titres : par réplique puis par phrase ; « affiché|dit » quand les chiffres s'écrivent autrement ; * : en jaune
ST=[[["Un jour,","l'Australie","a envoyé","son armée","*contre","*des oiseaux."],["Les oiseaux","*ont gagné."]],
 [["Allez Coucou,","direction","l'Australie","*en 1932.|en mille neuf cent trente-deux"]],
 [["Environ","*20 000 émeus|vingt mille émeus","ravagent","les champs","de blé."]],
 [["Les fermiers","demandent","*des mitrailleuses."],["Le ministre","*accepte."]],
 [["*3 soldats.|trois soldats"],["*2 mitrailleuses.|deux mitrailleuses"],["*10 000 balles.|dix mille balles"]],
 [["Ne t'inquiète pas,","Coucou."],["Ils visent","*les autres","*oiseaux."]],
 [["Premier jour."],["On tire."],["Les émeus","*se dispersent."]],
 [["Deux jours","plus tard,","embuscade."],["*1 000 émeus|mille émeus","approchent."],["La mitrailleuse","*s'enraye."]],
 [["On en monte une","sur un camion."],["Les émeus","*courent","*plus vite."]],
 [["*Accélère, Coucou."]],
 [["En une semaine :","*2 500 balles,|deux mille cinq cents balles","peut-être","*200 émeus.|deux cents émeus"],["Le ministre","rappelle l'armée."]],
 [["Puis il la renvoie."]],
 [["Un mois de plus."],["Le major annonce","presque","1 000 émeus tués.|mille émeus tués"],["Sur 20 000.|sur vingt mille"]],
 [["Plus tard,","on essaie","autre chose."],["*Des clôtures."]],
 [["Coucou."],["Tu es","*du mauvais côté."]]]
S=bpy.context.scene;r=S.render;r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,100;r.fps=TT.FPS;S.frame_start,S.frame_end=1,round(TOTAL*TT.FPS);S.view_settings.view_transform='Standard';Q=S.sequence_editor_create().strips;im=lambda t:round(t*TT.FPS)+1
for n_,t in TT.SCENES:
    f=os.path.join(EP,'Scènes',n_+'.mp4');m=Q.new_movie(n_,f,1,im(t));d=round(DUREE[n_]*TT.FPS)
    if m.frame_final_duration!=d:print('## ATTENTION',n_,m.frame_final_duration,'images au lieu de',d)
Q.new_sound('Son',son,2,1)
if 'soustitres' not in o.get('sans',''):
    F=bpy.data.fonts.load(os.path.join(os.environ.get('WINDIR','C:/Windows'),'Fonts','seguibl.ttf'));J=[]
    for i,l in enumerate(ST):
        P=phrases(i);assert len(P)==len(l),(i,len(P),len(l))
        W=mots(i);w=0   # calés sur les mots de la prise ; sans eux, au prorata des lettres
        for(s,e),c in zip(P,l):
            n=[len(re.sub(r'\W','',x.split('|')[-1])) for x in c];u=0
            for x,k in zip(c,n):J.append([W[w] if W else s+(e-s)*u/sum(n),e,x.split('|')[0]]);u+=k;w+=sum(bool(re.search(r'\w',q)) for q in x.split('|')[-1].split())
        assert not W or w==len(W),(i,w,len(W))
    for k,(s,e,x) in enumerate(J):
        fin=min(J[k+1][0] if k+1<len(J) else TOTAL,e+.45);i,j=im(s),max(im(s)+3,im(fin));q=Q.new_effect('Texte %02d'%k,'TEXT',3+k%2,i,length=j-i);q.text=x.lstrip('*').replace(' ','\u00a0') if len(x)<14 else x.lstrip('*');q.font=F;q.font_size=100;q.location=(.5,.245);q.anchor_x,q.anchor_y,q.alignment_x='CENTER','CENTER','CENTER';q.wrap_width=.90;q.color=(1,.74,.05,1) if x[0]=='*' else (1,1,1,1);q.use_outline=True;q.outline_width=.24;q.outline_color=(.07,.035,.02,1);q.use_shadow=False;q.blend_type='ALPHA_OVER'
        for t,z_ in((i,.82),(i+2,1.05),(i+4,1)):
            if t<j:q.transform.scale_x=q.transform.scale_y=z_;q.transform.offset_y=(z_-1)*(.5-q.location[1])*1920;[q.transform.keyframe_insert(c,frame=t) for c in('scale_x','scale_y','offset_y')]   # grandit sur place, pas vers le centre de l'image
s=r.image_settings;s.media_type='VIDEO';s.file_format='FFMPEG';g=r.ffmpeg;g.format='MPEG4';g.codec='H264';g.constant_rate_factor='HIGH';g.ffmpeg_preset='GOOD';g.gopsize=12;g.audio_codec='AAC';g.audio_bitrate=192;g.audio_mixrate=SR;g.audio_channels='STEREO';r.filepath=os.path.abspath(o['sortie']);r.use_file_extension=False
if 'test' in o:
    s.media_type='IMAGE';s.file_format='PNG';r.resolution_percentage=int(o.get('pct',34));base=o.get('images',os.path.dirname(r.filepath))
    for t in o['test'].split(','):S.frame_set(im(float(t)));r.filepath=os.path.join(base,'m_%05.2f.png'%float(t));bpy.ops.render.render(write_still=True)
else:bpy.ops.render.render(animation=True);os.remove(son);print('## vidéo',round(TOTAL,2),'s',round(os.path.getsize(r.filepath)/1e6,1),'Mo')
