# Cale un épisode sur la prise de voix : retrouve chaque mot, raccourcit les pauses trop longues sans accélérer la voix, et remplit minutage.json.
# Usage, depuis la racine du projet :
#   blender -b --factory-startup -P Blender/scripts/caler_voix.py -- prise="Voix/02 - … - Rudy.mp3" mots=mots.json minutage="Épisodes/02 - …/minutage.json"
#   mots : les mots datés rendus par la transcription d'ElevenLabs (words_download_url).
# Lu dans minutage.json, par réplique : « dit » (ou « texte » si la voix lit la même chose), « silence » après elle, « pause » entre ses phrases (0,38 s sans elle).
# Écrit : « duree », « phrases » [début, fin], « mots » [débuts], comptés depuis le début de la réplique, et « prise » [début, fin, place] : les morceaux de la prise à poser.
import sys,re,json,numpy as np,aud
o=dict(x.split('=',1) for x in sys.argv[sys.argv.index('--')+1:]);VIRGULE=.25;PAUSE=.38;VRAI=.15   # s : un blanc plus court que VRAI fait partie du mot
s=aud.Sound.file(o['prise']);sr=int(s.specs[0]);y=np.array(s.data()).reshape(-1,int(s.specs[1])).mean(1);M=json.load(open(o['minutage'],encoding='utf-8'))
h=int(.005*sr);f=h/sr;n=len(y)//h;e=np.convolve(np.sqrt((y[:n*h].reshape(n,h)**2).mean(1)),np.ones(3)/3,'same');c=np.concatenate(([0],(e<=np.percentile(e,95)*.035).astype(int),[0]));d=np.diff(c)
B=[(a*f,b*f) for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)) if (b-a)*f>=VRAI]
net=lambda x:re.sub(r'\W','',x).lower();W=json.load(open(o['mots'],encoding='utf-8'));W=[[w['start'],w['end'],w['text']] for w in(W['words'] if isinstance(W,dict) else W) if w.get('type','word')=='word' and net(w['text'])]
BL={}   # blanc réel après le mot j
for a,b in B:
    j=min(range(len(W)-1),key=lambda j:abs((W[j][1]+W[j+1][0])/2-(a+b)/2))
    if W[j][1]>a-.25 and W[j+1][0]<b+.25 and W[j][0]<a and W[j+1][1]>b-.15:BL[j]=(a,b);W[j][1],W[j+1][0]=a,b
    elif a>.05 and b<n*f-.05:print('## ATTENTION blanc sans place',round(a,2),round(b,2))
if B and B[0][0]<.02:W[0][0]=B[0][1]
if B and B[-1][1]>n*f-.02:W[-1][1]=B[-1][0]
k=0
for i,l in enumerate(M['lignes']):
    P=[[x for x in p.split() if net(x)] for p in re.findall(r'[^.!?]+[.!?]+',l.get('dit',l['texte']))];d0=W[k][0];ote=0.;seg=[[max(0,d0-.03),None,-.03]];l['phrases'],l['mots']=[],[]
    for q,p in enumerate(P):
        for r,x in enumerate(p):
            assert net(x)==net(W[k][2]),('la voix ne dit pas le texte',i,x,W[k][2]);l['mots'].append(round(W[k][0]-d0-ote,3))
            if r==0:l['phrases'].append([l['mots'][-1],None])
            fin=r==len(p)-1
            if fin:l['phrases'][-1][1]=round(W[k][1]-d0-ote,3)
            if not(fin and q==len(P)-1) and k in BL:
                a,b=BL[k];z=min(b-a,l.get('pause',PAUSE) if fin else VIRGULE)
                if b-a-z>.02:ote+=b-a-z;seg[-1][1]=a+.6*z;seg.append([b-.4*z,None,b-.4*z-d0-ote])
            k+=1
    seg[-1][1]=min(n*f,W[k-1][1]+min(.12,(BL[k-1][1]-BL[k-1][0])/2 if k-1 in BL else .2));l["duree"]=l['phrases'][-1][1];l['prise']=[[round(v,3) for v in g] for g in seg]
assert k==len(W),(k,len(W));M['voix']='prise de Rudy'
ligne=lambda l:'  '+json.dumps({c:l[c] for c in('texte','dit','duree','silence','pause','phrases','mots','prise') if c in l},ensure_ascii=False)
with open(o["minutage"],"w",encoding="utf-8",newline="\n") as F:F.write('{\n'+''.join(' %s: %s,\n'%(json.dumps(c),json.dumps(v,ensure_ascii=False)) for c,v in M.items() if c!='lignes')+' "lignes": [\n'+',\n'.join(map(ligne,M['lignes']))+'\n ]\n}\n')
for l in M['lignes']:print('## %5.2f s  %d morceaux  %s'%(l['duree'],len(l['prise']),l['texte'][:60]))
