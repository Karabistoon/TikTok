# Minutage de l'épisode 2 : lit minutage.json et en déduit le début de chaque réplique et de chaque scène, en secondes.
# Quand la voix change, seul minutage.json change ; les scènes se reconstruisent autour.
import json,os,re
RACINE=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));EP=os.path.join(RACINE,'Épisodes','02 - La guerre des émeus');FPS=24
M=json.load(open(os.path.join(EP,'minutage.json'),encoding='utf-8'));L=M['lignes']
cal=lambda t:round(t*FPS)/FPS   # les coupes tombent sur une image entière
INTRO=cal(.2+L[0]['duree']+L[0]['silence'])   # l'introduction commune dure 3 s ; sa réplique la déborde un peu des deux côtés
t=[.2,INTRO-M['avance_intro']]
t.append(max(INTRO+3.3,t[1]+L[1]['duree']+L[1]['silence']))
for l in L[2:-1]:t.append(t[-1]+l['duree']+l['silence'])
DEBUT=t;FIN=[a+l['duree'] for a,l in zip(t,L)];TOTAL=cal(FIN[-1]+L[-1]['silence'])
def phrases(i):   # (début, fin) de chaque phrase d'une réplique : mesuré si « phrases » existe, sinon au prorata des lettres et des pauses
    l=L[i]
    if 'phrases' in l:return[(DEBUT[i]+a,DEBUT[i]+b) for a,b in l['phrases']]
    p=re.findall(r'[^.!?]+[.!?]+',l['texte']);n=[len(re.sub(r'\W','',x)) for x in p];u=l['duree']/(sum(n)+7*(len(n)-1));R=[];t=DEBUT[i]
    for x in n:R.append((t,t+x*u));t+=(x+7)*u
    return R
def phrase(i,k):return phrases(i)[k][0]
def mots(i):return[DEBUT[i]+a for a in L[i].get("mots",[])]   # début de chaque mot, une fois la prise calée (caler_voix.py)
NOMBRES=[mots(10)[k] for k in(3,9)] if mots(10) else [a+(b-a)*k for a,b in phrases(10)[:1] for k in(.24,.76)]   # « 2500 » et « 200 ? » s'affichent quand la voix les dit
A=.12   # une scène commence un peu avant sa réplique
SCENES=[('0_accroche',0),('1_intro',INTRO),('2_champ',INTRO+3)]+[(n,cal(x-A)) for n,x in(('3_ministre',DEBUT[3]),('4_soldats',DEBUT[4]),('5_autres_oiseaux',DEBUT[5]),('6_premier_jour',DEBUT[6]),('7_embuscade',DEBUT[7]),('8_enrayee',phrase(7,2)),('9_camion',DEBUT[8]),('10_accelere',DEBUT[9]),('11_semaine',DEBUT[10]),('12_rappel',phrase(10,1)),('13_soir',DEBUT[12]),('14_cloture',DEBUT[13]))]
T0={n:a for n,a in SCENES};DUREE={n:(SCENES[i+1][1] if i+1<len(SCENES) else TOTAL)-a for i,(n,a) in enumerate(SCENES)}
if __name__=='__main__':
    for n,a in SCENES:print('%6.2f  %5.2f s  %s'%(a,DUREE[n],n))
    print('TOTAL %.2f s'%TOTAL)
