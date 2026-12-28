# Planches illustrées et Catalogue.md à partir de l'index. Usage : python3 planches.py DOSSIER
import sys,json,os
from PIL import Image,ImageDraw,ImageFont
D=sys.argv[1];I=json.load(open(D+'/index.json'));an=I.pop('_animations');cats=[]
for i in I.values():
    if i['categorie'] not in cats:cats.append(i['categorie'])
os.makedirs(D+'/Planches',exist_ok=True)
F=next((ImageFont.truetype(p,15) for p in('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','C:/Windows/Fonts/arial.ttf') if os.path.exists(p)),ImageFont.load_default())
import unicodedata
md=f"# Catalogue\n\n{len(I)} objets et {len(an)} animations. Le mode d'emploi est dans [[Bibliothèque 3D]].\n"
for c in cats:
    L=[(n,i) for n,i in I.items() if i['categorie']==c];n=8;w,h=200,226;r=(len(L)+n-1)//n;s=Image.new('RGB',(w*n,h*r),'#F4F1EA');d=ImageDraw.Draw(s)
    for k,(nom,i) in enumerate(L):
        x,y=k%n*w,k//n*h;s.paste(Image.open(f"{D}/Vignettes/{i['vignette']}").convert('RGB').resize((w-6,w-6)),(x+3,y+3));t=nom
        while d.textlength(t,font=F)>w-8:t=t[:-2]+'…'
        d.text((x+w/2,y+h-14),t,font=F,fill='#2A2230',anchor='mm')
    f='planche_'+''.join(q for q in unicodedata.normalize('NFD',c.lower()) if q.isalpha())+'.jpg';s.save(f'{D}/Planches/{f}',quality=84)
    md+=f"\n## {c} ({len(L)})\n![[{f}]]\n\n"+', '.join(x for x,_ in L)+'\n'
md+="\n## Animations\n"+''.join(f"- `{a}` : {v['images']} images\n" for a,v in sorted(an.items()))
open(D+'/Catalogue.md','w').write(md)
