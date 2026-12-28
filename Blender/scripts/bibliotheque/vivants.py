# Personnages et animaux articulés
from outils import *
OS={'Racine':(None,(0,0,0)),'Corps':('Racine',(0,0,.46)),'Tete':('Corps',(0,0,1.04)),'Yeux':('Tete',(0,-.18,1.25)),'Bouche':('Tete',(0,-.18,1.13))}
for k,s in(('G',1),('D',-1)):OS.update({'Sourcil'+k:('Tete',(s*.075,-.18,1.32)),'Bras'+k:('Corps',(s*.20,0,.94)),'AvantBras'+k:('Bras'+k,(s*.28,0,.76)),'Main'+k:('AvantBras'+k,(s*.29,-.04,.58)),'Jambe'+k:('Racine',(s*.10,0,.46)),'Tibia'+k:('Jambe'+k,(s*.10,0,.26))})
# --- coiffes (tête centrée en z=1.23, sommet 1.44)
def c_paille():rev([(.02,1.33),(.40,1.31),(.41,1.34),(.20,1.38),(.17,1.52),(.02,1.55)],'chaume');rev([(.19,1.38),(.21,1.38),(.20,1.43),(.18,1.43)],'bordeaux')
def c_bonnet(m='rouge'):rev([(.21,1.29),(.225,1.34),(.17,1.45),(.06,1.52),(.01,1.53)],m)
def c_chapeau(m='noirc',r='rouge',h=.18):rev([(.02,1.33),(.35,1.33),(.35,1.36),(.18,1.38),(.16,1.38+h),(.02,1.39+h)],m);rev([(.17,1.38),(.187,1.38),(.182,1.43),(.16,1.43)],r)
def c_haut():rev([(.02,1.36),(.29,1.36),(.29,1.39),(.17,1.40),(.19,1.78),(.02,1.79)],'noirc');rev([(.17,1.41),(.182,1.41),(.186,1.47),(.17,1.47)],'bordeaux')
def c_melon():rev([(.02,1.33),(.28,1.33),(.28,1.36),(.19,1.37),(.18,1.47),(.10,1.55),(.01,1.57)],'noirc')
def c_couronne(k=1):
    with at((0,0,1.36),s=k):
        rev([(.17,0),(.20,0),(.215,.10),(.185,.10)],'dore')
        for i in range(8):a=i*45;tub([(.2*cos(rad(a)),.2*sin(rad(a)),.08),(.23*cos(rad(a)),.23*sin(rad(a)),.20)],.035,'dore',.012,8);ell((.235*cos(rad(a)),.235*sin(rad(a)),.21),.025,('rouge','bleu')[i%2],seg=8)
def c_plume():
    c_chapeau('marine','dore',.16);tub([(.10,.05,1.42),(.24,.12,1.66),(.40,.16,1.64)],.045,'creme')
def c_tricorne():
    v=[(.40*cos(2*pi*j/36)*(1+.10*cos(6*pi*j/36)),.40*sin(2*pi*j/36)*(1+.10*cos(6*pi*j/36)),1.40+.09*(1-cos(6*pi*j/36+pi)*-1)) for j in range(36)]
    w=[(.17*cos(2*pi*j/36),.17*sin(2*pi*j/36),1.36) for j in range(36)];poly(w+v,grille(2,36,0),'noirc');poly([(x,y,z-.03) for x,y,z in w+v],grille(2,36,0),'dore');rev([(.19,1.33),(.18,1.45),(.10,1.52),(.01,1.53)],'noirc')
def c_heaume():
    rev([(.225,1.02),(.24,1.05),(.24,1.30),(.20,1.42),(.08,1.50),(.01,1.51)],'metal');box((0,-.235,1.25),(.30,.03,.035),'trou');[box((x,-.235,1.13),(.02,.03,.10),'trou') for x in(-.06,0,.06)];tub([(0,0,1.50),(.0,.10,1.68),(0,.28,1.66)],.05,'rouge')
def c_romain():
    rev([(.215,1.24),(.225,1.30),(.19,1.42),(.08,1.48),(.01,1.49)],'dore');box((0,0,1.55),(.05,.44,.18),'rouge',.02);[box((s*.19,-.09,1.15),(.03,.12,.17),'dore') for s in(1,-1)]
def c_viking():
    rev([(.215,1.27),(.22,1.33),(.18,1.44),(.07,1.50),(.01,1.51)],'acier');rev([(.215,1.27),(.232,1.27),(.232,1.32),(.215,1.32)],'dore');box((0,-.215,1.22),(.045,.03,.14),'dore')
def c_nemes():
    rev([(.21,1.26),(.235,1.33),(.20,1.44),(.10,1.49),(.01,1.49)],'dore')
    for s in(1,-1):
        for i in range(6):box((s*(.225+.008*i),.03,1.29-.075*i),(.07,.20,.076),('dore','bleu')[i%2],.01)
    tub([(0,-.22,1.36),(0,-.28,1.42),(0,-.25,1.49)],.025,'dore')
def c_samourai():
    rev([(.30,1.24),(.24,1.32),(.20,1.42),(.08,1.49),(.01,1.50)],'noirc')
    for s in(1,-1):tub([(s*.05,-.20,1.42),(s*.15,-.22,1.52),(s*.20,-.2,1.68)],.03,'dore',.01)
    ell((0,-.21,1.41),(.05,.03,.05),'dore')
def c_mitre():
    pri([(-.17,1.33),(.17,1.33),(.21,1.55),(0,1.80),(-.21,1.55)],.20,'creme',bev=.05);box((0,-.105,1.55),(.045,.02,.34),'dore',.005);rev([(.19,1.31),(.21,1.31),(.21,1.38),(.19,1.38)],'dore')
def c_toque():rev([(.18,1.34),(.19,1.48),(.27,1.58),(.25,1.70),(.12,1.74),(.01,1.74)],'blanc')
def c_brodie():rev([(.02,1.33),(.33,1.32),(.33,1.345),(.22,1.38),(.16,1.46),(.01,1.48)],'olive')
def c_brousse():
    c_chapeau('kaki','brun',.16);box((.27,0,1.42),(.03,.34,.20),'kaki',.01,(0,-20,0))
def c_casquette(m='bleu'):rev([(.21,1.31),(.22,1.38),(.15,1.46),(.01,1.48)],m);ell((0,-.24,1.33),(.15,.14,.02),m)
def c_casque_chantier():rev([(.24,1.31),(.25,1.33),(.225,1.36),(.20,1.46),(.10,1.53),(.01,1.54)],'jaune');ell((0,-.22,1.33),(.17,.12,.02),'jaune');box((0,0,1.52),(.06,.3,.05),'jaune')
def c_perruque():
    ell((0,.03,1.33),(.23,.21,.16),'grisc')
    for s in(1,-1):[ell((s*.21,.0,1.30-.075*i),(.055,.09,.045),'grisc',seg=12) for i in range(5)]
def coque(m,r,zb,ouv=52,h=1.24,k=1):
    v=[]
    for d in(0,.02):
        q=r-d
        for i in range(9):
            for j in range(15):a=rad(-90+ouv+(360-2*ouv)*j/14);b=pi/2*i/8;v.append((q*cos(b)*cos(a),q*.98*cos(b)*sin(a)+.01,h+q*k*sin(b)))
        v+=[(q*cos(rad(-90+ouv+(360-2*ouv)*j/14)),q*.96*sin(rad(-90+ouv+(360-2*ouv)*j/14))+.01,zb) for j in range(15)]
    f=[(i*15+j,i*15+j+1,(i+1)*15+j+1,(i+1)*15+j) for i in range(8) for j in range(14)]+[(135+j,136+j,j+1,j) for j in range(14)];bd=[135]+[i*15 for i in range(9)]+[i*15+14 for i in range(8,-1,-1)]+[149]
    poly(v,f+[tuple(x+150 for x in t) for t in f]+[(bd[i],bd[i+1],bd[i+1]+150,bd[i]+150) for i in range(len(bd)-1)],m)
def c_capuche(m='brun'):rev([(.27,.98),(.25,1.03),(.24,1.05)],m);coque(m,.25,1.0)
def c_foulard(m='creme'):
    with at((0,0,1.23),(-24,0,0)):rev([(.20,.02),(.226,.05),(.222,.12),(.17,.20),(.08,.243),(.01,.25)],m)
    ell((0,.17,1.20),(.13,.07,.14),m)
def c_laurier():
    for i in range(14):a=rad(-70+320*i/13);ell((.205*cos(a),.2*sin(a),1.35),(.045,.018,.022),'vert',(0,-25,a*57.3+90),8)
def c_aviateur():coque('brun',.232,1.10,50,1.24,.98);[(cyl((s*.075,-.17,1.40),.06,.05,'dore',(60,0,0)),cyl((s*.075,-.178,1.405),.048,.055,'verre',(60,0,0))) for s in(1,-1)]
def c_astro():
    rev([(.20,1.0),(.25,1.02),(.25,1.07),(.2,1.07)],'metal');v=[]
    for i in range(11):
        for j in range(17):a=rad(-40+260*j/16);b=-.75+(pi/2+.75)*i/10;v.append((.30*cos(b)*cos(a),.30*cos(b)*sin(a),1.26+.30*sin(b)))
    poly(v,[(i*17+j,i*17+j+1,(i+1)*17+j+1,(i+1)*17+j) for i in range(10) for j in range(16)],'blanc')
    tub([(.30*cos(-.75+(pi/2+.75)*i/12)*cos(rad(-40)),.30*cos(-.75+(pi/2+.75)*i/12)*sin(rad(-40)),1.26+.30*sin(-.75+(pi/2+.75)*i/12)) for i in range(13)]+[(-.30*cos(-.75+(pi/2+.75)*i/12)*cos(rad(-40)),.30*cos(-.75+(pi/2+.75)*i/12)*sin(rad(-40)),1.26+.30*sin(-.75+(pi/2+.75)*i/12)) for i in range(12,-1,-1)],.02,'orange')
def c_peste():
    c_chapeau('noirc','noirc',.16);rev([(.215,1.05),(.222,1.20),(.215,1.36)],'brun');tub([(0,-.18,1.18),(0,-.36,1.14),(0,-.56,1.02)],.085,'boisc',.012,12)
    for s in(1,-1):cyl((s*.085,-.20,1.27),.055,.04,'dore',(90,0,0));cyl((s*.085,-.215,1.27),.042,.04,'trou',(90,0,0))
def c_fichu_pirate():rev([(.215,1.28),(.222,1.34),(.17,1.43),(.06,1.47),(.01,1.47)],'rouge');ell((.13,.15,1.30),(.05,.05,.05),'rouge');tub([(-.20,-.09,1.27),(-.12,-.18,1.27),(0,-.212,1.265),(.12,-.18,1.255),(.20,-.08,1.25)],.011,'noir');ell((.075,-.195,1.25),(.05,.025,.045),'noir')
# --- cheveux
def h_court(m):
    with at((0,.01,1.23),(-24,0,0)):rev([(.19,.01),(.213,.03),(.212,.10),(.165,.19),(.08,.232),(.01,.24)],m)
def h_long(m):h_court(m);ell((0,.10,1.10),(.20,.12,.28),m)
def h_chignon(m):h_court(m);ell((0,.10,1.50),.10,m)
def h_carre(m):h_court(m);[ell((s*.17,.05,1.18),(.07,.14,.16),m) for s in(1,-1)]
def h_tonsure(m):tore((0,.02,1.32),.18,.05,m)
def h_couettes(m):h_court(m);[ell((s*.25,.04,1.24),(.07,.07,.13),m) for s in(1,-1)]
def h_vieux(m):[ell((s*.185,.05,1.24),(.04,.10,.08),m) for s in(1,-1)];ell((0,.15,1.23),(.16,.07,.10),m)
# --- pilosité, visage
def barbe(m,k=1):ell((0,-.10,1.09-.03*(k-1)),(.165,.12,.13*k),m)
def moustache(m):[tub([(0,-.205,1.165),(s*.06,-.205,1.16),(s*.11,-.18,1.185)],.022,m,.008,8) for s in(1,-1)]
def lunettes():
    for s in(1,-1):tore((s*.075,-.20,1.25),.05,.009,'dore',(90,0,0),16,6)
    tub([(-.025,-.205,1.25),(.025,-.205,1.25)],.008,'dore',seg=6)
def cape(m,l=.12):
    n=14;v=[(.27*(1+.35*i/6)*cos(rad(10+160*j/n)),.16*(1+.9*i/6)*sin(rad(10+160*j/n))+.05,1.0-(1.0-l)*i/6) for i in range(7) for j in range(n+1)]
    v+=[(x*1.05,y*1.08+.01,z) for x,y,z in v];q=7*(n+1);f=[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(6) for j in range(n)];poly(v,f+[tuple(k+q for k in t) for t in f],m)
def ceinture(m='brun',b='dore'):rev([(.21,.595),(.24,.595),(.24,.655),(.21,.655)],m);box((0,-.24,.625),(.08,.03,.07),b,.01)
def col(m='creme'):rev([(.12,1.0),(.25,.97),(.26,1.0),(.13,1.05)],m)
def rayon(z,robe=False):
    p=[(.05,.35),(.09,.35),(.38,.27),(.62,.23),(.86,.20),(1.02,.13)] if robe else [(.40,.21),(.44,.21),(.62,.23),(.86,.20),(1.02,.13)]
    for (a,r),(b,q) in zip(p,p[1:]):
        if z<=b:return r+(q-r)*max(0,(z-a)/(b-a))
    return p[-1][1]
def drape(m,z0,z1,a0,a1,robe=False,e=.018,k=lambda t:1):
    n=max(3,int(abs(a1-a0)/8));N=10;v=[]
    for off in(e,-.01):
        for i in range(N+1):
            z=z0+(z1-z0)*i/N;c=(a0+a1)/2;h=(a1-a0)/2*k(i/N)
            for j in range(n+1):a=rad(c-h+2*h*j/n);r=rayon(z,robe)+off;v.append((r*sin(a),-r*cos(a),z))
    q=(N+1)*(n+1);f=[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(N) for j in range(n)]
    bd=[j for j in range(n+1)]+[i*(n+1)+n for i in range(1,N+1)]+[N*(n+1)+j for j in range(n-1,-1,-1)]+[i*(n+1) for i in range(N-1,0,-1)]
    poly(v,f+[tuple(x+q for x in t) for t in f]+[(bd[i],bd[(i+1)%len(bd)],bd[(i+1)%len(bd)]+q,bd[i]+q) for i in range(len(bd))],m)
def tablier(m='creme'):
    drape(m,.82,.16,-42,42,True);ceinture(m,m);return
    v=[((.235+.03*i/5)*sin(rad(-48+96*j/8)),-(.24+.06*i/5)*cos(rad(-48+96*j/8)),.80-.55*i/5) for i in range(6) for j in range(9)];poly(v,[(i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j) for i in range(5) for j in range(8)],m)
def cravate(m='rouge'):drape(m,1.0,.66,-13,13,e=.032,k=lambda t:.55+.55*t);ell((0,-.175,.99),(.035,.03,.03),m,seg=10)
def revers(m='creme'):drape(m,1.03,.68,-42,42,e=.014,k=lambda t:max(.03,1-t))
def boutons(m='dore',n=4):[ell((0,-.225+.03*(i>2),.60+.10*i),.02,m,seg=8) for i in range(n)]
PERSOS=[]
def P(nom,haut,bas='noirc',peau='peau1',cheveux='chatain',coupe=h_court,coiffe=None,corps='chemise',manche=None,pied='noirc',extra=None,barb=None,mous=None,taille=1,main=None):
    def f():
        debut()
        with os_('Corps'):
            hp=[(.23,.62),(.20,.86),(.13,1.02),(.05,1.05)]
            rev({'chemise':[(.05,.42),(.21,.44)],'robe':[(.02,.05),(.35,.05),(.35,.09),(.27,.38)],'tunique':[(.02,.33),(.30,.33),(.26,.50)],'gros':[(.05,.40),(.25,.42),(.31,.58)]}[corps]+(hp if corps!='gros' else [(.29,.72),(.21,.90),(.13,1.03),(.05,1.05)]),haut)
            if extra:extra()
        with os_('Tete'):
            ell((0,0,1.23),(.20,.19,.21),peau,seg=24);ell((0,-.195,1.20),(.035,.032,.03),peau,seg=10);[ell((s*.20,0,1.22),(.03,.03,.045),peau,seg=10) for s in(1,-1)];cyl((0,0,.98),.075,.10,peau)
            if coupe:coupe(cheveux)
            if coiffe:coiffe()
            if barb:barbe(cheveux,barb)
            if mous:moustache(cheveux)
        with os_('Yeux'):
            if peau in('peau4','peau5'):[ell((s*.075,-.170,1.25),(.040,.018,.047),'blanc',seg=12) for s in(1,-1)]
            [ell((s*.075,-.18,1.25),(.027,.016,.037),'noir',seg=12) for s in(1,-1)];[ell((s*.075+.008,-.194,1.263),(.008,.005,.010),'blanc',seg=8) for s in(1,-1)]
        yb=-.225 if barb else -.180
        with os_('Bouche'):ell((0,yb,1.13),(.042,.012,.011),'bordeaux',seg=12)
        for k,s in(('G',1),('D',-1)):
            with os_('Sourcil'+k):tub([(s*.045,-.19,1.315),(s*.075,-.192,1.325),(s*.108,-.178,1.318)],.010,cheveux if cheveux!='blanc' else 'gris',seg=6)
            mc=peau if manche=='nu' else manche or haut
            with os_('Bras'+k):tub([(s*.20,0,.94),(s*.28,0,.76)],.062,mc,.055)
            with os_('AvantBras'+k):tub([(s*.28,0,.76),(s*.29,-.035,.62)],.055,mc,.05)
            with os_('Main'+k):ell((s*.29,-.045,.575),(.055,.06,.062),peau,seg=12)
            with os_('Jambe'+k):tub([(s*.10,0,.46),(s*.10,0,.26)],.068,bas,.062)
            with os_('Tibia'+k):tub([(s*.10,0,.26),(s*.10,0,.08)],.060,bas,.055);ell((s*.10,-.045,.05),(.068,.12,.05),pied,seg=14)
        if main:
            with os_('MainD'):main()
        o=finir(nom);r=squelette('Squelette '+nom,OS);lier(o,r);r.scale=(taille,)*3;return[r,o]
    PERSOS.append((nom,f))
H=(-.29,-.06,.575)
def lance():tub([(H[0],H[1]-.02,.05),(H[0],H[1]-.02,1.75)],.02,'bois');pri([(-.05,1.75),(0,1.98),(.05,1.75),(0,1.70)],.02,'metal',(H[0],H[1]-.02,0))
def baton():tub([(H[0],H[1]-.02,.03),(H[0],H[1]-.02,1.5)],.022,'bois')
def crosse():baton();tore((H[0]+.08,H[1]-.02,1.52),.08,.022,'dore',(90,0,0),14,8,0,250)
def sceptre():tub([(H[0],H[1]-.02,.42),(H[0],H[1]-.10,1.05)],.02,'dore');ell((H[0],H[1]-.11,1.10),.05,'rouge')
def fourche():
    tub([(H[0],H[1]-.02,.05),(H[0],H[1]-.02,1.45)],.02,'bois');tub([(H[0]-.09,H[1]-.02,1.70),(H[0]-.09,H[1]-.02,1.50),(H[0],H[1]-.02,1.44),(H[0]+.09,H[1]-.02,1.50),(H[0]+.09,H[1]-.02,1.70)],.013,'fer',seg=6);tub([(H[0],H[1]-.02,1.44),(H[0],H[1]-.02,1.72)],.013,'fer',seg=6)
def canne():tub([(H[0],H[1]-.12,.02),(H[0],H[1]-.04,.62)],.018,'brun')
def armure():
    rev([(.225,.60),(.26,.66),(.235,.86),(.15,1.02),(.12,1.04)],'metal');[ell((s*.23,0,.94),(.10,.11,.09),'metal') for s in(1,-1)]
def romaine():
    [rev([(.235-.012*i,.62+.085*i),(.258-.012*i,.63+.085*i),(.248-.012*i,.70+.085*i),(.22-.012*i,.71+.085*i)],'metal') for i in range(4)];[ell((s*.22,0,.95),(.09,.10,.07),'metal') for s in(1,-1)];ceinture()
def egypt():rev([(.12,1.03),(.26,.93),(.27,.96),(.13,1.06)],'dore');rev([(.18,.985),(.235,.955),(.24,.975),(.18,1.01)],'bleu');ceinture('dore','bleu')
def royal(m='bordeaux'):
    def f():cape(m,.06);rev([(.13,.99),(.27,.93),(.29,.99),(.14,1.07)],'blanc');[ell((.28*cos(a),.28*sin(a),.96),.018,'noir',seg=6) for a in[2*pi*i/10 for i in range(10)]];ceinture('dore','rouge')
    return f
def samou():
    for i in range(3):rev([(.23+.015*i,.62-.09*i),(.26+.02*i,.60-.09*i),(.26+.02*i,.68-.09*i),(.23,.70-.09*i)],('rouge','noirc')[i%2])
    rev([(.23,.68),(.25,.70),(.22,.92),(.17,.96)],'rouge');[box((s*.27,0,.88),(.10,.24,.18),'rouge',.02,(0,s*20,0)) for s in(1,-1)]
P('Paysan','vert','brun2','peau2','chatain',h_court,c_paille,extra=ceinture,pied='brun',main=fourche)
P('Paysanne','mur2',peau='peau1',cheveux='roux',coupe=h_long,coiffe=c_foulard,corps='robe',extra=tablier)
P('Marchand','bordeaux','marine','peau2','sombre',h_carre,lambda:c_chapeau('marine','dore',.14),corps='gros',extra=lambda:(rev([(.29,.57),(.325,.57),(.325,.63),(.29,.63)],'dore'),col()),mous=1)
P('Bourgeoise','violet',peau='peau1',cheveux='blond',coupe=h_chignon,corps='robe',extra=lambda:(col(),ceinture('dore','rouge')))
P('Danseuse','orange',peau='peau2',cheveux='sombre',coupe=h_long,corps='robe',extra=lambda:ceinture('creme','creme'),manche='creme')
P('Roi','bleu','creme','peau1','chatain',h_carre,c_couronne,extra=royal(),barb=1,main=sceptre)
P('Reine','vertf',peau='peau1',cheveux='roux',coupe=h_long,coiffe=lambda:c_couronne(.9),corps='robe',extra=royal('dore'))
P('Noble','marine','creme','peau1','chatain',h_carre,c_plume,extra=lambda:(col(),ceinture(),boutons()),mous=1)
P('Juge','noirc',peau='peau2',cheveux='gris',coupe=None,coiffe=c_perruque,corps='robe',extra=lambda:drape('blanc',1.02,.74,-18,18,True))
P('Moine','brun',peau='peau2',cheveux='chatain',coupe=h_tonsure,corps='robe',extra=lambda:(rev([(.13,1.03),(.25,.96),(.26,1.0),(.14,1.08)],'brun'),ceinture('creme','creme')))
P('Évêque','creme',peau='peau1',cheveux='gris',coupe=h_vieux,coiffe=c_mitre,corps='robe',extra=lambda:(cape('bordeaux',.10),drape('dore',.98,.12,-9,9,True)),main=crosse)
P('Encapuchonné','sombre',peau='peau2',coupe=None,coiffe=lambda:c_capuche('sombre'),corps='robe',extra=lambda:ceinture('chaume','chaume'))
P('Chevalier','acier','acier','peau2',coupe=None,coiffe=c_heaume,extra=lambda:(armure(),ceinture()),pied='metal',main=lance)
P('Mousquetaire','creme','brun','peau1','sombre',h_long,c_plume,extra=lambda:(drape('bleu',.99,.40,-58,58),drape('bleu',.99,.40,122,238),drape('jaune',.94,.52,-6,6,e=.026),drape('jaune',.84,.77,-28,28,e=.030),col()),mous=1,barb=.8)
P('Soldat XVIIe','mur1','bordeaux','peau2','chatain',h_carre,lambda:c_chapeau('sombre','bleu',.14),extra=lambda:(ceinture(),tub([(.18,-.12,.98),(0,-.25,.78),(-.2,-.15,.62)],.022,'brun')),pied='brun',main=lance)
P('Légionnaire','rouge','peau2','peau2','sombre',h_court,c_romain,corps='tunique',extra=romaine,manche='nu',pied='brun',main=lance)
P('Sénateur romain','blanc','peau2','peau2','gris',h_court,c_laurier,corps='robe',extra=lambda:tub([(.17,-.10,1.0),(.02,-.26,.80),(-.20,-.20,.55),(-.24,.10,.50)],.05,'bordeaux'))
P('Égyptien','creme','peau3','peau3','noir',h_carre,corps='tunique',extra=egypt,manche='nu',pied='chaume')
P('Pharaon','blanc','peau3','peau3','noir',None,c_nemes,corps='tunique',extra=egypt,manche='nu',pied='dore',main=sceptre)
P('Philosophe grec','creme',peau='peau2',cheveux='blanc',coupe=h_vieux,corps='robe',barb=1.4,extra=lambda:tub([(.17,-.10,1.0),(.02,-.26,.80),(-.20,-.20,.55),(-.24,.10,.50)],.05,'bleu'))
P('Viking','brun','brun2','peau1','roux',h_long,c_viking,extra=lambda:(cape('vertf',.35),ceinture()),barb=1.5,pied='brun')
P('Samouraï','marine','noirc','peau2','noir',None,c_samourai,extra=samou,mous=1)
P('Pirate','creme','noirc','peau2','noir',h_long,c_fichu_pirate,extra=lambda:(ceinture('rouge','dore'),revers('peau2')),barb=.9)
P('Capitaine','marine','creme','peau2','chatain',h_court,c_tricorne,extra=lambda:(boutons(),revers(),ceinture()),mous=1)
P('Marin','bleu','creme','peau2','chatain',h_court,lambda:c_bonnet('rouge'),extra=lambda:[rev([(.20,z),(.236-.0*z,z),(.236,z+.04),(.20,z+.04)],'blanc') for z in(.52,.61,.70)])
P('Médecin de la peste','noirc',peau='peau1',coupe=None,coiffe=c_peste,corps='robe',extra=lambda:(rev([(.13,1.02),(.26,.94),(.27,.98),(.14,1.07)],'noirc'),ceinture()),main=baton)
P('Savant','vertf','brun','peau1','blanc',h_vieux,extra=lambda:(revers(),boutons()),mous=1,main=None)
P('Révolutionnaire','creme','bleu','peau2','sombre',h_carre,lambda:c_bonnet('rouge'),extra=lambda:(ceinture('rouge','rouge'),drape('marine',1.02,.50,22,100),drape('marine',1.02,.50,-100,-22)))
P('Ouvrier','bleu','bleu','peau2','sombre',h_court,lambda:c_casquette('grisf'),manche='creme',extra=lambda:(drape('creme',1.03,.84,-180,180,e=.012),drape('bleu',1.02,.80,18,34,e=.03),drape('bleu',1.02,.80,-34,-18,e=.03),[ell((s*.10,-.215,.83),.018,'dore',seg=8) for s in(1,-1)]),mous=1)
P('Homme d\'affaires 1900','noirc','grisf','peau1','gris',h_court,c_haut,corps='gros',extra=lambda:(pri([(-.10,1.10),(.10,1.10),(0,.78)],.03,'blanc',(0,-.655,0),(-27,0,0)),ell((0,-.21,.98),(.07,.03,.035),'bordeaux')),mous=1,main=canne)
P('Journaliste','boisc','brun','peau1','chatain',h_court,lambda:c_chapeau('brun2','creme',.15),extra=lambda:(revers(),cravate('vertf')),pied='brun')
P('Soldat 1930','kaki','kaki','peau2','chatain',h_court,c_brousse,extra=lambda:(ceinture(),boutons(),tub([(.18,-.12,.98),(0,-.25,.78),(-.2,-.15,.62)],.02,'brun')),pied='brun')
P('Soldat 1915','olive','olive','peau1','chatain',h_court,c_brodie,extra=lambda:(ceinture(),boutons('bronze')),pied='brun',mous=1)
P('Aviateur','brun','kaki','peau1','sombre',None,c_aviateur,extra=lambda:(rev([(.12,.99),(.21,.97),(.22,1.03),(.12,1.07)],'creme'),ceinture()),pied='brun')
P('Employé de bureau','blanc','marine','peau2','sombre',h_court,extra=lambda:(cravate('bleu'),ceinture('noirc','metal')))
P('Cadre','grisf','grisf','peau4','noir',h_court,extra=lambda:(revers('blanc'),cravate('rouge')))
P('Femme moderne','turq','marine','peau3','sombre',h_carre,extra=lambda:revers('creme'))
P('Jeune à casquette','jaune','bleu','peau4','noir',h_court,lambda:c_casquette('rouge'),pied='blanc',manche='nu')
P('Scientifique','blanc','grisf','peau5','noir',h_chignon,corps='tunique',extra=lambda:(revers('turq'),boutons('gris',3)))
P('Cuisinier','blanc','noirc','peau1','chatain',h_court,c_toque,corps='gros',extra=lambda:[ell((s*.07,-.285+.05*i,.66+.12*i),.02,'noirc',seg=8) for s in(1,-1) for i in range(3)],mous=1)
P('Ouvrier de chantier','orange','marine','peau3','noir',h_court,c_casque_chantier,extra=lambda:[rev([(.20,z),(.24,z),(.238,z+.05),(.20,z+.05)],'lumiere') for z in(.55,.72)],pied='brun',manche='creme')
P('Astronaute','blanc','blanc','peau3','noir',h_court,c_astro,extra=lambda:(box((0,.26,.80),(.36,.18,.46),'grisc',.05),box((0,-.22,.78),(.20,.08,.12),'metal',.02),ell((.05,-.265,.79),.018,'rouge',seg=8),ceinture('orange','metal')),pied='grisf')
P('Vieil homme','brun2','grisf','peau1','blanc',h_vieux,barb=1.6,extra=ceinture,main=canne)
P('Vieille dame','marine',peau='peau2',cheveux='blanc',coupe=h_chignon,corps='robe',extra=lambda:(col(),))
P('Garçon','ciel','brun','peau1','blond',h_court,taille=.70,extra=ceinture)
P('Fille','jaune',peau='peau4',cheveux='noir',coupe=h_couettes,corps='robe',taille=.70,extra=lambda:col('blanc'))
# --- animations communes : os -> [(image, rotation°, déplacement)]
def cles(r,nom,n,d):
    a=bpy.data.actions.new(nom);a.use_fake_user=True;r.animation_data_create().action=a
    for b in r.pose.bones:b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
    for os,ks in d.items():
        b=r.pose.bones[os]
        for k in ks:
            f,ro=k[0],k[1];b.rotation_euler=[rad(x) for x in ro];b.keyframe_insert('rotation_euler',frame=f,group=os)
            if len(k)>2 and k[2]:b.location=k[2];b.keyframe_insert('location',frame=f,group=os)
            if len(k)>3:b.scale=k[3];b.keyframe_insert('scale',frame=f,group=os)
    a.use_frame_range=True;a.frame_start=1;a.frame_end=n+1;a.use_cyclic=True;return a
O0=(0,0,0)
def onde(n,am,ph=0,ax=0,pas=4,base=O0,la=0,lx=2,lb=0):
    q=[]
    for f in range(0,n+1,pas):
        a=2*pi*(f/n)+ph;ro=list(base);ro[ax]+=am*sin(a);l=[0,0,0];l[lx]=lb+la*abs(sin(a));q.append((f+1,tuple(ro),tuple(l)))
    return q
def fixe(ro,l=O0,s=(1,1,1)):return[(1,ro,l,s)]
CLIN=lambda n:[(1,O0,O0,(1,1,1)),(n//2,O0,O0,(1,1,1)),(n//2+2,O0,O0,(1,1,.1)),(n//2+4,O0,O0,(1,1,1)),(n+1,O0,O0,(1,1,1))]
def BOU(n):return[(f+1,O0,O0,(1,1,1 if (f//3)%2==0 or f>=n else (3.6,2.2,4.4)[(f//3)%3])) for f in range(0,n+1,3)]
def actions_perso(r):
    def marche(n,j,b,la,pen,co):
        d={'Corps':onde(n,3,0,2,2,(pen,0,0)),'Racine':[(f+1,O0,(0,0,la*abs(sin(2*pi*f/n)))) for f in range(0,n+1,2)],'Tete':onde(n,2,pi,2,2,(-pen,0,0)),'Yeux':CLIN(n)}
        for k,p in(('G',0),('D',pi)):
            d['Jambe'+k]=onde(n,j,p,0,2);d['Tibia'+k]=[(f+1,(-j*1.1*max(0,cos(2*pi*f/n+p)),0,0)) for f in range(0,n+1,2)];d['Bras'+k]=onde(n,b,p+pi,0,2);d['AvantBras'+k]=fixe((co,0,0))
        return d
    cles(r,'Perso_Marche',24,marche(24,30,26,.025,2,12));cles(r,'Perso_Course',14,marche(14,52,50,.08,10,75))
    cles(r,'Perso_Repos',72,{'Corps':onde(72,.8,0,0,12),'Tete':[(1,O0),(20,(0,0,0)),(28,(0,0,12)),(46,(0,0,12)),(54,(0,0,-6)),(73,O0)],'BrasG':onde(72,2,0,1,12),'BrasD':onde(72,-2,0,1,12),'Yeux':CLIN(72)})
    cles(r,'Perso_Parle',48,{'Tete':[(1,O0),(12,(-6,0,5)),(24,(4,0,-4)),(36,(-5,0,3)),(49,O0)],'Bouche':BOU(48),'BrasD':[(1,(35,0,0)),(12,(55,0,-15)),(24,(35,0,5)),(36,(60,0,-10)),(49,(35,0,0))],'AvantBrasD':fixe((60,0,0)),'BrasG':onde(48,6,0,0,8),'Yeux':CLIN(48)})
    ac={}
    for k,s in(('G',1),('D',-1)):ac['Bras'+k]=onde(16,14,0 if s>0 else 1,1,2,(0,-s*140,0));ac['AvantBras'+k]=fixe((0,-s*14,0));ac['Sourcil'+k]=fixe(O0,(0,0,.018))
    cles(r,'Perso_Acclame',16,{**ac,'Racine':[(1,O0,O0),(5,O0,(0,0,.10)),(9,O0,O0),(13,O0,(0,0,.10)),(17,O0,O0)],'Bouche':fixe(O0,O0,(1,1,4))})
    cles(r,'Perso_Salue',24,{'BrasD':fixe((0,125,0)),'AvantBrasD':onde(24,26,0,1,3,(0,25,0)),'Tete':fixe((0,5,0)),'Bouche':fixe(O0,O0,(1.2,1,2))})
    da={}
    for k,s in(('G',1),('D',-1)):da['Bras'+k]=onde(24,45,0,1,3,(0,-s*85,0));da['AvantBras'+k]=onde(24,35,pi/2,1,3,(0,-s*30,0));da['Jambe'+k]=onde(24,28,0 if s>0 else pi,0,3);da['Tibia'+k]=[(f+1,(-40*max(0,sin(2*pi*f/24+(0 if s>0 else pi))),0,0)) for f in range(0,25,3)]
    cles(r,'Perso_Danse',24,{**da,'Corps':onde(24,14,0,1,3),'Tete':onde(24,-12,0,1,3),'Racine':[(f+1,(0,0,18*sin(2*pi*f/24)),(0.05*sin(2*pi*f/24),0,.08*abs(sin(2*pi*f/24)))) for f in range(0,25,3)]})
    pa=marche(12,45,0,.07,4,0)
    for k,s in(('G',1),('D',-1)):pa['Bras'+k]=onde(12,22,0 if s>0 else 2,1,2,(0,-s*140,0));pa['AvantBras'+k]=fixe((0,s*0,0));pa['Sourcil'+k]=fixe((0,s*18,0),(0,0,.02))
    pa['Bouche']=fixe(O0,O0,(1.2,1,5));pa['Tete']=onde(12,16,0,2,2);cles(r,'Perso_Panique',12,pa)
    cles(r,'Perso_Pointe',48,{'BrasD':fixe((88,0,0)),'AvantBrasD':fixe((8,0,0)),'Tete':onde(48,3,0,0,8,(-3,0,0)),'Bouche':BOU(48)})
    cles(r,'Perso_Réfléchit',72,{'BrasD':fixe((48,0,22)),'AvantBrasD':fixe((92,0,30)),'BrasG':fixe((30,0,-30)),'AvantBrasG':fixe((55,0,-45)),'Tete':[(1,(-8,8,0)),(36,(-10,8,12)),(73,(-8,8,0))],'SourcilG':fixe(O0,(0,0,.02)),'Yeux':CLIN(72)})
    cles(r,'Perso_Triste',72,{'Corps':fixe((8,0,0)),'Tete':onde(72,4,0,2,12,(16,0,0)),'SourcilG':fixe((0,20,0),(0,0,.01)),'SourcilD':fixe((0,-20,0),(0,0,.01)),'BrasG':fixe((-6,0,0)),'BrasD':fixe((-6,0,0)),'Yeux':fixe(O0,O0,(1,1,.6))})
    cles(r,'Perso_Colère',16,{'SourcilG':fixe((0,-24,0),(0,-.004,-.018)),'SourcilD':fixe((0,24,0),(0,-.004,-.018)),'BrasG':onde(16,14,0,0,2,(60,0,0)),'BrasD':onde(16,14,pi,0,2,(60,0,0)),'AvantBrasG':fixe((70,0,0)),'AvantBrasD':fixe((70,0,0)),'Tete':onde(16,4,0,2,2,(6,0,0)),'Bouche':fixe(O0,O0,(1.1,1,3))})
    cles(r,'Perso_Assis',72,{'Racine':fixe(O0,(0,0,-.18)),'JambeG':fixe((86,0,0)),'JambeD':fixe((86,0,0)),'TibiaG':fixe((-86,0,0)),'TibiaD':fixe((-86,0,0)),'BrasG':fixe((38,0,0)),'BrasD':fixe((38,0,0)),'AvantBrasG':fixe((30,0,0)),'AvantBrasD':fixe((30,0,0)),'Tete':onde(72,5,0,2,12),'Yeux':CLIN(72)})
    cles(r,'Perso_Allongé',72,{'Racine':fixe((-90,0,0),(0,0,.24)),'BrasG':fixe((0,-40,0)),'BrasD':fixe((0,40,0)),'Yeux':fixe(O0,O0,(1,1,.12))})
# --- animaux : regard vers -Y
def OSQ(h,l):
    d={'Racine':(None,O0),'Corps':('Racine',(0,0,h)),'Tete':('Corps',(0,-l*.5,h)),'Queue':('Corps',(0,l*.5,h))}
    for n,s,y in(('AVG',1,-1),('AVD',-1,-1),('ARG',1,1),('ARD',-1,1)):d['Patte'+n]=('Racine',(s*.12,y*l*.36,h))
    return d
def yeux(x,y,z,r=.03):
    for s in(1,-1):ell((s*x,y,z),(r,r,r*1.25),'noir',seg=10);ell((s*(x+r*.45),y-r*.65,z+r*.5),r*.28,'blanc',seg=6)
def quad(h,l,w,m,lp,mp=None,sabot='noirc',tete=None,queue=None,corps=None):
    x=w*.55
    with os_('Corps'):
        ell((0,0,h),(w,l*.56,w*1.02),m)
        if corps:corps()
    for n,s,y in(('AVG',1,-1),('AVD',-1,-1),('ARG',1,1),('ARD',-1,1)):
        with os_('Patte'+n):tub([(s*x,y*l*.36,h-w*.3),(s*x,y*l*.36,.05)],lp*1.25,mp or m,lp);cyl((s*x,y*l*.36,0),lp*1.12,.08,sabot,seg=14)
    with os_('Tete'):tete()
    with os_('Queue'):queue()
ANIM=[]
def Q(nom,h,l):
    def d(f):
        def g():debut();f();o=finir(nom);r=squelette('Squelette '+nom,OSQ(h,l));lier(o,r);return[r,o]
        ANIM.append((nom,g));return f
    return d
def cheval(m,cr,s='sombre'):
    def t():
        tub([(0,-.48,1.10),(0,-.72,1.42),(0,-.80,1.62)],.19,m,.13,14);ell((0,-.98,1.60),(.115,.25,.13),m,(18,0,0));ell((0,-1.16,1.52),(.095,.10,.09),'creme',(18,0,0));[tub([(k*.07,-.78,1.72),(k*.08,-.77,1.86)],.045,m,.012,8) for k in(1,-1)];yeux(.105,-.92,1.66,.032)
        for i in range(7):ell((0,-.42-.055*i,1.36+.075*i),(.045,.10,.12),cr,(35,0,0),10)
    quad(.95,1.15,.30,m,.062,sabot=s,tete=t,queue=lambda:tub([(0,.60,1.05),(0,.80,.95),(0,.86,.55)],.05,cr,.07))
@Q('Cheval brun',.95,1.15)
def _():cheval('brun2','sombre')
@Q('Cheval blanc',.95,1.15)
def _():cheval('ivoire','gris')
@Q('Vache',.78,1.1)
def _():
    def t():ell((0,-.78,.98),(.17,.22,.18),'blanc');ell((0,-.97,.90),(.135,.10,.10),'peau1');[(tub([(k*.12,-.70,1.12),(k*.22,-.72,1.20),(k*.24,-.76,1.30)],.035,'creme',.012,8),ell((k*.23,-.68,1.04),(.11,.04,.05),'noirc',seg=10),ell((k*.05,-1.06,.92),.017,'brun',seg=6)) for k in(1,-1)];yeux(.13,-.90,1.03,.03)
    def c():
        for x,y,z,r in((.22,-.2,.92,.17),(-.24,.1,.85,.19),(.2,.35,.8,.15),(0,.1,1.06,.16)):ell((x,y,z),(r*.75,r,r*.75),'noirc')
        ell((0,.28,.50),(.12,.14,.10),'peau1')
    quad(.78,1.1,.32,'blanc',.07,tete=t,corps=c,queue=lambda:(tub([(0,.60,.90),(0,.70,.70),(0,.70,.42)],.022,'blanc'),ell((0,.70,.38),(.045,.045,.08),'noirc',seg=10)))
@Q('Cochon',.42,.8)
def _():
    def t():ell((0,-.50,.52),(.20,.20,.19),'peau1');cyl((0,-.66,.49),.085,.09,'mur2',(90,0,0));[(ell((k*.032,-.752,.49),(.014,.008,.022),'brun',seg=6),pri([(-.06,0),(.06,0),(k*.03,.13)],.03,'mur2',(k*.13,-.48,.66),bev=.008)) for k in(1,-1)];yeux(.10,-.66,.58,.026)
    quad(.42,.8,.28,'peau1',.06,sabot='brun',tete=t,queue=lambda:tub([(.03*cos(i*.9),.44+.018*i,.50+.03*sin(i*.9)) for i in range(9)],.016,'mur2',seg=6))
@Q('Mouton',.48,.75)
def _():
    def c():
        g=random.Random(1)
        for i in range(34):a=g.uniform(0,2*pi);b=g.uniform(-.5,1.4);ell((.24*cos(a)*cos(b),.38*sin(a)*cos(b),.52+.24*sin(b)),g.uniform(.09,.13),'ivoire',seg=10)
    def t():ell((0,-.50,.64),(.115,.16,.13),'noirc',(20,0,0));[ell((k*.15,-.44,.68),(.08,.03,.04),'noirc',(0,k*20,0),10) for k in(1,-1)];[ell((x,-.42,.76),.075,'ivoire',seg=10) for x in(-.07,0,.07)];[(ell((k*.07,-.61,.70),(.028,.02,.032),'blanc',seg=8),ell((k*.07,-.628,.70),(.014,.01,.018),'noir',seg=6)) for k in(1,-1)]
    quad(.48,.75,.24,'ivoire',.042,'noirc',tete=t,corps=c,queue=lambda:ell((0,.42,.55),.08,'ivoire',seg=10))
@Q('Chèvre',.55,.75)
def _():
    def t():tub([(0,-.32,.68),(0,-.48,.90)],.11,'ivoire',.09);ell((0,-.58,.94),(.09,.16,.10),'ivoire',(20,0,0));[(tub([(k*.05,-.48,1.02),(k*.09,-.38,1.18),(k*.12,-.24,1.22)],.028,'grisf',.01,8),ell((k*.15,-.50,.96),(.08,.03,.035),'boisc',seg=8)) for k in(1,-1)];tub([(0,-.66,.84),(0,-.67,.70)],.035,'boisc',.008,8);yeux(.08,-.60,.99,.022)
    quad(.55,.75,.19,'ivoire',.036,tete=t,queue=lambda:tub([(0,.40,.62),(0,.50,.74)],.04,'boisc',.02))
def chien(m,m2):
    def t():ell((0,-.42,.66),(.16,.16,.155),m);ell((0,-.57,.62),(.085,.11,.075),m2);ell((0,-.67,.65),(.035,.03,.028),'noir',seg=8);[ell((k*.155,-.40,.65),(.045,.08,.12),m2,(0,k*12,0),12) for k in(1,-1)];yeux(.07,-.555,.72,.026);rev([(.12,0),(.135,0),(.135,.04),(.12,.04)],'rouge',(0,-.36,.50),(35,0,0))
    quad(.38,.62,.155,m,.042,sabot=m2,tete=t,queue=lambda:tub([(0,.32,.44),(0,.44,.56),(0,.42,.70)],.035,m,.02))
@Q('Chien',.38,.62)
def _():chien('boisc','brun')
@Q('Chat',.28,.5)
def _():
    def t():ell((0,-.32,.46),(.14,.125,.125),'orange');[pri([(-.05,0),(.05,0),(k*.015,.11)],.03,'orange',(k*.085,-.31,.54),bev=.006) for k in(1,-1)];ell((0,-.43,.43),(.055,.035,.035),'creme');ell((0,-.465,.45),(.016,.012,.012),'brun',seg=6);yeux(.055,-.42,.48,.022)
    quad(.28,.5,.115,'orange',.030,sabot='creme',tete=t,corps=lambda:[tore((0,y,.285),.108,.018,'mur2',(90,0,0),16,6) for y in(-.08,.02,.12)],queue=lambda:tub([(0,.26,.32),(0,.38,.42),(.03,.38,.60),(.08,.34,.68)],.028,'orange',.022))
@Q('Rat',.10,.26)
def _():
    def t():ell((0,-.17,.13),(.06,.09,.058),'gris',(12,0,0));ell((0,-.26,.115),.014,'peau2',seg=6);[ell((k*.05,-.13,.19),(.036,.012,.038),'peau2',seg=8) for k in(1,-1)];yeux(.035,-.21,.15,.011)
    quad(.10,.26,.075,'gris',.014,sabot='peau2',tete=t,queue=lambda:tub([(0,.13,.08),(.03,.24,.05),(-.03,.34,.04),(.02,.42,.05)],.012,'peau2',.005,6))
@Q('Éléphant',1.25,1.6)
def _():
    def t():
        ell((0,-1.05,1.70),(.36,.36,.38),'gris');tub([(0,-1.32,1.62),(0,-1.52,1.25),(0,-1.50,.80),(0,-1.60,.52),(0,-1.74,.48)],.15,'gris',.07,14);[(ell((k*.50,-.88,1.70),(.34,.06,.40),'gris',(0,0,k*18)),tub([(k*.16,-1.30,1.42),(k*.20,-1.52,1.25),(k*.20,-1.70,1.32)],.055,'os',.015)) for k in(1,-1)];yeux(.24,-1.30,1.78,.04)
    quad(1.25,1.6,.60,'gris',.17,sabot='grisc',tete=t,queue=lambda:tub([(0,.86,1.40),(0,.96,1.0)],.035,'gris',.03))
@Q('Dromadaire',1.05,1.15)
def _():
    def t():tub([(0,-.50,1.05),(0,-.80,1.05),(0,-.92,1.40),(0,-.92,1.72)],.14,'sable2',.09,14);ell((0,-1.04,1.78),(.105,.21,.11),'sable2',(10,0,0));[ell((k*.09,-.90,1.88),(.03,.03,.05),'sable2',seg=8) for k in(1,-1)];yeux(.095,-1.02,1.84,.026)
    quad(1.05,1.15,.30,'sable2',.06,sabot='brun2',tete=t,corps=lambda:ell((0,.02,1.36),(.19,.27,.28),'sable2'),queue=lambda:tub([(0,.60,1.12),(0,.68,.72)],.022,'sable2',.03))
OSO=lambda h,x:{'Racine':(None,O0),'Corps':('Racine',(0,0,h)),'Tete':('Corps',(0,-.12*h,h*1.1)),'AileG':('Corps',(x,0,h*1.1)),'AileD':('Corps',(-x,0,h*1.1)),'PatteG':('Racine',(x*.5,0,h*.85)),'PatteD':('Racine',(-x*.5,0,h*.85))}
def B(nom,h,x):
    def d(f):
        def g():debut();f();o=finir(nom);r=squelette('Squelette '+nom,OSO(h,x));lier(o,r);return[r,o]
        ANIM.append((nom,g));return f
    return d
def pattes(x,h,r,m='orange',d=.10):
    for k,s in(('G',1),('D',-1)):
        with os_('Patte'+k):tub([(s*x,0,h),(s*x,.02,r)],r,m,seg=8);[tub([(s*x,.02,r),(s*x+q*d*.55,-d,r*.8)],r*.9,m,r*.6,6) for q in(-1,0,1)]
@B('Émeu',.95,.28)
def _():
    pattes(.13,.82,.035,'grisf',.17)
    with os_('Corps'):
        ell((0,.05,1.02),(.31,.46,.30),'brun');g=random.Random(3)
        for i in range(60):a=g.uniform(-.6,3.74);y=g.uniform(-.25,.46);q=sqrt(max(.05,1-((y-.05)/.5)**2));ell((.29*q*cos(a),y,1.02+.27*q*sin(a)),(.06,.15,.045),('brun','sombre')[i%2],(-22,0,a*57.3+90 if 0 else 0),8)
    with os_('Tete'):
        tub([(0,-.26,1.12),(0,-.42,1.38),(0,-.44,1.72)],.13,'brun',.06,12);tub([(0,-.43,1.50),(0,-.445,1.74)],.068,'ciel',.06,12);ell((0,-.47,1.82),(.095,.115,.095),'sombre');tub([(0,-.55,1.81),(0,-.70,1.77)],.045,'grisf',.015,10);[tub([(x,-.45,1.90),(x*2.2,-.41,2.0)],.012,'sombre',.006,6) for x in(-.03,0,.03)]
        for s in(1,-1):ell((s*.075,-.53,1.85),.035,'orange',seg=10);ell((s*.085,-.555,1.852),.019,'noir',seg=8)
    for k,s in(('G',1),('D',-1)):
        with os_('Aile'+k):ell((s*.30,.08,1.02),(.05,.20,.13),'sombre',(-15,0,0))
def oiseau(h,k,m,ma,bec,crete=None,mt=None,pt='orange',q=None):
    pattes(.05*k,h*.75,.012*k,pt,.06*k)
    with os_('Corps'):ell((0,.02*k,h),(.12*k,.18*k,.12*k),m);(q or(lambda:pri([(-.05*k,0),(.05*k,0),(.075*k,.18*k),(-.075*k,.18*k)],.025*k,ma,(0,.16*k,h+.02*k),(-65,0,0),.005)))()
    with os_('Tete'):
        tub([(0,-.10*k,h+.03*k),(0,-.15*k,h+.16*k)],.07*k,mt or m,.06*k);ell((0,-.16*k,h+.19*k),.075*k,mt or m);tub([(0,-.22*k,h+.185*k),(0,-.29*k,h+.17*k)],.025*k,bec,.006*k,8);yeux(.045*k,-.215*k,h+.215*k,.016*k)
        if crete:crete()
    for a,s in(('G',1),('D',-1)):
        with os_('Aile'+a):ell((s*.115*k,.04*k,h+.02*k),(.03*k,.15*k,.085*k),ma,(-12,0,0),14)
@B('Poule',.28,.12)
def _():oiseau(.28,1,'blanc','ivoire','orange',lambda:([ell((0,-.13-.035*i,.565),(.012,.028,.035),'rouge',seg=8) for i in range(3)],ell((0,-.225,.415),(.014,.014,.028),'rouge',seg=8)),q=lambda:[ell((0,.20,.34+.03*i),(.03,.05,.09),'ivoire',(-35+15*i,0,0),8) for i in range(3)])
@B('Coq',.32,.12)
def _():oiseau(.32,1.15,'roux','brun','orange',lambda:([ell((0,-.13-.045*i,.655),(.014,.036,.05),'rouge',seg=8) for i in range(3)],ell((0,-.26,.475),(.016,.016,.04),'rouge',seg=8)),mt='dore',q=lambda:[tub([(x,.18,.40),(x*1.5,.34,.60),(x*2,.44,.50)],.035,c,.012,8) for x,c in((-.05,'vertf'),(0,'marine'),(.05,'vertf'))])
@B('Mouette',.20,.10)
def _():oiseau(.20,.95,'blanc','grisc','orange')
@B('Pigeon',.17,.09)
def _():oiseau(.17,.8,'gris','grisf','noirc',mt='turq',pt='tuile')
@B('Corbeau',.20,.10)
def _():oiseau(.20,.95,'noirc','noir','grisf',pt='grisf')
@B('Canard',.16,.10)
def _():oiseau(.17,1,'gris','brun2','jaune',mt='vertf')
def actions_animal(rq,ro):
    def q(n,j,la,pas=2,phase=(0,pi,pi,0)):
        d={'Racine':[(f+1,O0,(0,0,la*abs(sin(2*pi*f/n)))) for f in range(0,n+1,pas)],'Tete':onde(n,j*.12,0,0,pas),'Queue':onde(n,12,0,2,pas)}
        for k,p in zip(('AVG','AVD','ARG','ARD'),phase):d['Patte'+k]=onde(n,j,p,0,pas)
        return d
    cles(rq,'Quadrupède_Marche',28,q(28,22,.02));g=q(14,42,.12,2,(0,.6,pi,pi+.6));g['Corps']=onde(14,6,0,0,2);cles(rq,'Quadrupède_Galop',14,g)
    cles(rq,'Quadrupède_Repos',72,{'Tete':[(1,O0),(24,(6,0,8)),(48,(-4,0,-6)),(73,O0)],'Queue':onde(72,14,0,2,6)})
    cles(rq,'Quadrupède_Broute',72,{'Tete':[(1,(48,0,0)),(12,(52,0,3)),(24,(47,0,-3)),(36,(52,0,2)),(73,(48,0,0))],'Queue':onde(72,14,0,2,6)})
    def o(n,j,la,pen=0):return{'Racine':[(f+1,O0,(0,0,la*abs(sin(2*pi*f/n)))) for f in range(0,n+1,2)],'Corps':fixe((pen,0,0)),'PatteG':onde(n,j,0,0,2),'PatteD':onde(n,j,pi,0,2),'Tete':[(f+1,(8*sin(4*pi*f/n),0,0),(0,-.02*sin(4*pi*f/n),0)) for f in range(0,n+1,2)]}
    cles(ro,'Oiseau_Marche',20,o(20,24,.01));c=o(12,48,.05,4);c['AileG']=onde(12,8,0,1,2,(0,-14,0));c['AileD']=onde(12,-8,0,1,2,(0,14,0));cles(ro,'Oiseau_Course',12,c)
    cles(ro,'Oiseau_Repos',72,{'Tete':[(1,O0),(10,(0,0,25)),(28,(0,0,25)),(33,(5,0,-25)),(55,(5,0,-25)),(60,O0),(73,O0)]})
    cles(ro,'Oiseau_Picore',36,{'Tete':[(1,O0),(8,(70,0,0)),(12,(55,0,0)),(16,(72,0,0)),(24,O0),(37,O0)],'Corps':[(1,O0),(8,(25,0,0)),(16,(25,0,0)),(24,O0),(37,O0)]})
    cles(ro,'Oiseau_Vole',12,{'AileG':onde(12,45,0,1,2,(0,-70,0)),'AileD':onde(12,-45,0,1,2,(0,70,0)),'PatteG':fixe((-70,0,0)),'PatteD':fixe((-70,0,0)),'Racine':[(f+1,O0,(0,0,.03*sin(2*pi*f/12))) for f in range(0,13,2)]})
