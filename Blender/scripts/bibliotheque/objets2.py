from objets import *
C_='Véhicules'
def roue(c,r,m='brun',e=.08,ray=8,rot=(0,0,90),moyeu='dore'):
    with at(c,rot):
        with at(rot=(90,0,0)):
            rev([(r*.84,-e/2),(r,-e/2),(r,e/2),(r*.84,e/2),(r*.84,-e/2)],m,seg=28)
            if ray:[tub([(0,0,0),(r*.88*cos(2*pi*i/ray),r*.88*sin(2*pi*i/ray),0)],e*.28,m,seg=6) for i in range(ray)]
            else:cyl((0,0,-e*.4),r*.62,e*.8,'grisc')
            cyl((0,0,-e*.7),r*.18,e*1.4,moyeu)
def pneu(x,y,r=.32,e=.2):roue((x,y,r),r,'noirc',e,0,moyeu='gris')
@O(C_,'Charrette')
def _():
    box((0,.1,.75),(1.1,1.9,.10),'bois');[box((s*.55,.1,.98),(.07,1.9,.38),'bois2') for s in(1,-1)];box((0,1.03,.98),(1.1,.07,.38),'bois2');[roue((s*.72,.25,.55),.55) for s in(1,-1)];[tub([(s*.42,-.8,.75),(s*.42,-2.2,.62)],.045,'bois2') for s in(1,-1)];g=R(1);[ell((g.uniform(-.35,.35),g.uniform(-.6,.8),1.0),(.30,.34,.24),'chaume',(0,0,g.uniform(0,90)),12) for _ in range(12)]
@O(C_,'Carrosse')
def _():
    ell((0,0,1.25),(.72,.98,.72),'bleu',seg=28);box((0,0,1.15),(1.28,1.5,.95),'bleu',.14);rev([(.70,1.85),(.66,1.95),(.2,2.08),(.05,2.2)],'dore',sy=1.3);[(fen(s*.62,y,1.42,.4,.5,'dore',s*90)) for s in(1,-1) for y in(-.42,.42)];[(box((s*.66,0,1.05),(.05,.42,.95),'marine',.02),ell((s*.70,0,1.0),(.03,.13,.13),'dore')) for s in(1,-1)]
    box((0,0,.62),(.5,2.9,.12),'dore',.03);[roue((s*.80,1.0,.58),.58,'dore',moyeu='rouge') for s in(1,-1)];[roue((s*.80,-1.1,.42),.42,'dore',moyeu='rouge') for s in(1,-1)];[tub([(-.8,y,z),(.8,y,z)],.05,'brun') for y,z in((1.0,.58),(-1.1,.42))];box((0,-1.25,1.05),(.9,.4,.12),'rouge',.05);box((0,-1.08,1.28),(.9,.1,.45),'rouge',.04);tub([(0,-1.4,.65),(0,-2.7,.75)],.05,'brun')
def coque_(L,B,H,m1,m2,x0=0,pt=.0,f=lambda u:1):
    N,Q=28,10;v=[]
    for i in range(N+1):
        u=-1+2*i/N;w=B*max(.02,(1-abs(u)**2.6))
        for j in range(Q+1):a=pi*j/Q;v.append((w*cos(a),-u*L,H-(H-pt)*sin(a)**.8+f(u)*(abs(cos(a))**1)+0))
    poly(v,[(i*(Q+1)+j,i*(Q+1)+j+1,(i+1)*(Q+1)+j+1,(i+1)*(Q+1)+j) for i in range(N) for j in range(Q)],m1)
    d=[(v[i*(Q+1)][0]*.92,v[i*(Q+1)][1]*.97,H-.18+f(-1+2*i/N)*.7) for i in range(N+1)]+[(v[i*(Q+1)+Q][0]*.92,v[i*(Q+1)+Q][1]*.97,H-.18+f(-1+2*i/N)*.7) for i in range(N,-1,-1)];poly(d,[tuple(range(len(d)))],m2)
    for q in(0,Q):tub([v[i*(Q+1)+q] for i in range(N+1)],.045*min(1.6,L),m2)
@O(C_,'Barque')
def _():
    coque_(1.35,.55,.55,'bois','bois2',f=lambda u:.14*u*u);[box((0,y,.45),(.92,.22,.05),'boisc') for y in(-.45,.35)];[tub([(s*.45,.0,.62),(s*1.35,-.1,.25)],.025,'boisc') for s in(1,-1)];[box((s*1.45,-.11,.21),(.36,.12,.03),'boisc',.01,(0,s*22,0)) for s in(1,-1)]
def mature(y,h,m,l,n=1,motif=None):
    tub([(0,y,.6),(0,y,h)],.09,'sombre',.05)
    for k in range(n):
        z1=h-.35-(h-1.4)/n*k;z0=z1-(h-1.4)/n+.25;w=l*(1-.18*(n-1-k));tub([(-w-.1,y-.08,z1),(w+.1,y-.08,z1)],.05,'sombre');v=[(w*(-1+2*i/10),y-.12-.5*sin(pi*(.08+.86*j/8))*(1-.5*(-1+2*i/10)**2),z1+(z0-z1)*j/8) for j in range(9) for i in range(11)];F=[(j*11+i,j*11+i+1,(j+1)*11+i+1,(j+1)*11+i) for j in range(8) for i in range(10)]
        if motif:poly(v,[F[j*10+i] for j in range(8) for i in range(10) if i//2%2],motif);poly(v,[F[j*10+i] for j in range(8) for i in range(10) if not i//2%2],m)
        else:poly(v,F,m)
@O(C_,'Drakkar')
def _():
    coque_(3.2,.85,.95,'bois2','bois',f=lambda u:.95*abs(u)**5);mature(0,4.2,'creme',1.6,motif='rouge')
    for s,y in((-1,-3.15),(1,3.15)):tub([(0,y,1.6),(0,y+s*.35,2.2),(0,y+s*.28,2.7)],.14,'bois2',.09)
    ell((0,-3.55,2.80),(.13,.28,.14),'dore',(12,0,0));[ell((s*.09,-3.62,2.88),.035,'noir',seg=8) for s in(1,-1)];[cyl((s*(.80-.045*abs(i-3)**1.5),-1.5+.5*i,1.0),.24,.06,('rouge','jaune','bleu')[i%3],(0,s*90,0)) for s in(1,-1) for i in range(7)]
@O(C_,'Galère antique')
def _():
    coque_(3.6,.8,.95,'bois','bois2',f=lambda u:.55*max(0,u*-1)**3+.12*u*u);mature(-.3,3.6,'creme',1.5,motif='bleu');[tub([(s*.75,-1.9+.42*i,.75),(s*1.75,-1.9+.42*i,.05)],.03,'boisc') for s in(1,-1) for i in range(10)];tub([(0,-3.4,.55),(0,-4.2,.55)],.11,'bronze',.03);[(ell((s*.42,-3.05,.85),(.07,.14,.11),'blanc'),ell((s*.47,-3.08,.85),(.04,.06,.06),'noir',seg=8)) for s in(1,-1)];tub([(0,3.4,1.4),(0,3.8,2.1),(0,3.45,2.5)],.10,'dore',.05)
@O(C_,'Voilier marchand')
def _():
    coque_(3.3,1.0,1.35,'bois2','bois',f=lambda u:.65*max(0,-u)**2.5+.25*max(0,u)**3)
    box((0,2.35,1.75),(1.4,1.3,.8),'rouge',.05);[fen(x,3.02,1.8,.3,.35,'dore',180) for x in(-.4,0,.4)];mature(-1.5,4.4,'creme',1.3,2);mature(.6,5.2,'creme',1.6,2);tub([(0,-3.1,1.55),(0,-4.5,2.3)],.07,'sombre');pri([(0,0),(.7,.14),(0,.28)],.03,'orange',(.02,.6,5.0))
@O(C_,'Paquebot')
def _():
    coque_(4.6,1.0,1.3,'noirc','rouge',f=lambda u:.25*max(0,u)**3);[box((0,.3+.1*i,1.45+.38*i),(1.7-.22*i,6.2-1.1*i,.38),'blanc',.04) for i in range(3)];[rev([(.26,2.4),(.26,3.5),(.28,3.5),(.28,3.8),(.2,3.8)],m,(0,-1.4+1.25*i,0)) for i in range(4) for m in('orange',)];[rev([(.285,3.5),(.285,3.82),(.2,3.82)],'noirc',(0,-1.4+1.25*i,0)) for i in range(4)]
    [cyl((s*(1.7-.22*i)/2,-2.2+.42*j+.1*i,1.47+.38*i),.07,.03,'vitre',(0,s*90,0)) for s in(1,-1) for i in range(2) for j in range(12)];[tub([(0,y,1.3),(0,y,4.0)],.04,'boisc') for y in(-3.4,3.6)]
@O(C_,'Locomotive à vapeur')
def _():
    box((0,.2,.62),(1.0,3.4,.18),'rouge',.03);cyl((0,-1.45,1.15),.46,2.2,'vertf',(-90,0,0));cyl((0,-1.52,1.15),.48,.14,'noirc',(-90,0,0));[tore((0,y,1.15),.465,.03,'dore',(90,0,0)) for y in(-1.0,-.3,.4)];rev([(.14,1.5),(.13,2.1),(.25,2.35),(.25,2.42),(.15,2.42)],'noirc',(0,-1.1,0));ell((0,-.25,1.62),(.18,.18,.2),'dore');box((0,1.2,1.35),(1.05,1.1,1.3),'vertf',.03);box((0,1.2,2.05),(1.3,1.4,.10),'noirc',.03);[fen(s*.52,1.2,1.6,.5,.45,'dore',s*90) for s in(1,-1)]
    [roue((s*.52,y,r),r,'rouge',.10,8) for s in(1,-1) for y,r in((-1.2,.32),(-.45,.45),(.55,.45),(1.4,.45))];[tub([(s*.60,-.45,.45),(s*.60,1.4,.45)],.035,'metal') for s in(1,-1)];pri([(-.55,0),(.55,0),(.4,.4),(-.4,.4)],.35,'noirc',(0,-1.72,.12),bev=.03);cyl((0,-1.58,1.62),.12,.14,'lumiere',(90,0,0))
@O(C_,'Wagon')
def _():
    box((0,0,.62),(1.1,3.0,.16),'noirc');box((0,0,1.35),(1.2,3.0,1.3),'bordeaux',.04);pri([(-.68,0),(.68,0),(.5,.18),(-.5,.18)],3.2,'noirc',(0,0,2.0),bev=.02);[fen(s*.6,-1.05+.7*i,1.5,.45,.55,'dore',s*90) for s in(1,-1) for i in range(4)];[roue((s*.52,y,.30),.30,'noirc',.10,6) for s in(1,-1) for y in(-1.0,1.0)]
@O(C_,'Rails')
def _():[box((0,-1.8+.45*i,.05),(1.5,.20,.10),'brun') for i in range(9)];[box((s*.52,0,.15),(.08,4,.10),'metal',.01) for s in(1,-1)]
@O(C_,'Voiture 1920')
def _():
    box((0,.1,.55),(.95,2.6,.18),'noirc');box((0,-.75,.86),(.72,1.0,.48),'noirc',.05);box((0,.55,1.05),(1.05,1.35,.85),'noirc',.06);box((0,.55,1.55),(1.15,1.5,.10),'grisf',.03);[fen(s*.52,y,1.25,.45,.38,'noirc',s*90) for s in(1,-1) for y in(.25,.88)];box((0,-.15,1.28),(.9,.05,.42),'verre',.01);box((0,-1.27,.86),(.6,.06,.46),'dore',.02);[(cyl((s*.42,-1.25,.98),.12,.14,'dore',(90,0,0)),cyl((s*.42,-1.38,.98),.09,.03,'lumiere',(90,0,0))) for s in(1,-1)];[roue((s*.58,y,.40),.40,'creme',.10,10,moyeu='noirc') for s in(1,-1) for y in(-.95,1.1)];[tore((s*.58,y,.36),.47,.045,'noirc',(0,90,0),14,8,170,350) for s in(1,-1) for y in(-.95,1.1)]
@O(C_,'Voiture moderne')
def _():
    with at(rot=(0,0,-90)):box((.575,0,1.165),(.52,1.10,.03),'verre',.01,(0,49,0));box((-.92,0,1.165),(.56,1.10,.03),'vitre',.01,(0,-42.6,0));pri([(-1.5,.32),(1.5,.32),(1.55,.62),(1.35,.85),(.75,.92),(.35,1.38),(-.65,1.38),(-1.15,.92),(-1.5,.85)],1.3,'bleu',bev=.08);pri([(.62,.94),(.30,1.30),(-.62,1.30),(-1.0,.94)],1.33,'vitre',bev=.01);pri([(-.18,.92),(-.10,.92),(-.10,1.32),(-.18,1.32)],1.35,'bleu')
    [pneu(s*.60,y) for s in(1,-1) for y in(-.95,.95)];[box((s*.45,-1.53,.68),(.28,.08,.14),'lumiere',.03) for s in(1,-1)];[box((s*.45,1.50,.70),(.28,.08,.14),'rouge',.03) for s in(1,-1)];box((0,.40,1.12),(1.05,.0,.0),'vitre',0) if 0 else None
@O(C_,'Camion militaire')
def _():
    box((0,.2,.62),(1.1,3.8,.18),'noirc');box((0,-1.45,1.0),(1.0,.9,.62),'olive',.06);box((0,-.65,1.25),(1.2,.85,1.15),'olive',.05);box((0,-1.10,1.5),(1.0,.05,.42),'vitre',.01);[box((s*.60,-.65,1.5),(.03,.5,.40),'vitre',.01) for s in(1,-1)]
    with at((0,.95,1.0)):pri([(-.68,0),(.68,0),(.68,.95),(.45,1.25),(-.45,1.25),(-.68,.95)],2.3,'kaki',bev=.05);[tub([(-.70,y,0),(-.70,y,.97),(-.46,y,1.27),(.46,y,1.27),(.70,y,.97),(.70,y,0)],.025,'olive') for y in(-.9,-.3,.3,.9)]
    [pneu(s*.58,y,.38,.24) for s in(1,-1) for y in(-1.4,.6,1.45)];[cyl((s*.38,-1.90,1.08),.10,.05,'lumiere',(90,0,0)) for s in(1,-1)]
@O(C_,'Biplan')
def _():
    with at((0,0,1.15)):
        with at(rot=(-90,0,0)):rev([(.05,-1.55),(.36,-1.35),(.40,-.5),(.30,.6),(.12,2.0),(.02,2.05)],'rouge')
        [box((0,-.75,z),(5.0,.85,.07),'creme',.03) for z in(-.22,.92)];[tub([(x,y,-.2),(x,y,.9)],.025,'brun') for x in(-1.8,-.5,.5,1.8) for y in(-1.0,-.5)];box((0,1.85,.05),(1.5,.5,.05),'creme',.02);pri([(-.0,0),(.5,0),(.4,.6),(.1,.6)],.05,'creme',(0,1.6,.08),(0,0,90));cyl((0,-1.55,0),.12,.18,'noirc',(90,0,0));[box((0,-1.66,s*.45),(.14,.04,.80),'bois',.015,(0,20,0)) for s in(1,-1)];ell((0,-.1,.34),(.22,.32,.10),'trou')
        [cyl((x,-.75,.955),.22,.012,'bleu') for x in(-1.9,1.9)];[cyl((x,-.75,.965),.12,.012,'blanc') for x in(-1.9,1.9)]
        [(tub([(s*.2,-.8,-.25),(s*.5,-.9,-.85)],.03,'noirc'),roue((s*.55,-.9,-.87),.27,'noirc',.10,0)) for s in(1,-1)]
@O(C_,'Montgolfière')
def _():
    n=16
    for i in range(n):
        a0,a1=2*pi*i/n,2*pi*(i+1)/n;p=[(.35,2.2),(.9,3.0),(1.55,4.0),(1.75,5.0),(1.45,6.0),(.8,6.65),(.02,6.85)];poly([(r*cos(a),r*sin(a),z) for r,z in p for a in(a0,(a0+a1)/2,a1)],[(3*j+k,3*j+k+1,3*j+4+k,3*j+3+k) for j in range(6) for k in(0,1)],('bleu','dore')[i%2])
    box((0,0,.45),(.85,.85,.75),'boisc',.06);box((0,0,.82),(.95,.95,.10),'brun',.04);box((0,0,.80),(.7,.7,.12),'sombre',.02);[tub([(x*.4,y*.4,.85),(x*.26,y*.26,2.25)],.015,'brun',seg=6) for x in(1,-1) for y in(1,-1)];tore((0,0,3.3),1.13,.05,'rouge')
@O(C_,'Dirigeable')
def _():
    with at((0,0,2.6),(90,0,0)):rev([(.02,-3.6),(.5,-3.2),(.95,-1.8),(1.05,0),(.95,1.8),(.6,3.1),(.02,3.7)],'grisc',seg=16)
    with at((0,0,2.6)):[box((x*.75,2.9,z*.75),(1.1 if x else .06,.8,1.1 if z else .06),'rouge',.02) for x,z in((1,0),(-1,0),(0,1),(0,-1))];box((0,-1.0,-1.15),(.5,1.5,.36),'grisf',.08);[box((s*.26,-1.45+.3*i,-1.12),(.02,.18,.14),'lumiere',.01) for s in(1,-1) for i in range(4)]
@O(C_,'Fusée')
def _():
    rev([(.40,.45),(.60,.7),(.62,2.6),(.45,3.5),(.02,4.4)],'blanc');rev([(.46,3.48),(.30,3.95),(.02,4.45)],'rouge');rev([(.30,.15),(.42,.46),(.2,.46)],'grisf')
    for k in range(3):
        with at(rot=(0,0,120*k-90)):pri([(.50,.6),(1.15,0),(1.15,.55),(.60,1.6)],.10,'rouge',bev=.02)
    tore((0,-.60,2.5),.22,.05,'dore',(90,0,0));cyl((0,-.56,2.5),.20,.07,'ciel',(90,0,0));rev([(.635,1.1),(.635,1.25),(.5,1.25),(.5,1.1)],'bleu')
@O(C_,'Vélo')
def _():
    for y in(-.52,.52):tore((0,y,.34),.32,.028,'noirc',(0,90,0));[tub([(0,y,.34),(0,y+.31*cos(a),.34+.31*sin(a))],.006,'metal',seg=4,rond=False) for a in[2*pi*i/10 for i in range(10)]]
    [tub([(0,a,b),(0,c,d)],.024,'rouge') for a,b,c,d in((.52,.34,.08,.30),(.08,.30,.20,.78),(.20,.78,.52,.34),(.08,.30,-.34,.72),(.18,.74,-.35,.74),(-.52,.34,-.33,.88))];tub([(-.26,-.40,.92),(0,-.33,.90),(.26,-.40,.92)],.02,'noirc');ell((0,.21,.84),(.08,.14,.035),'noirc');cyl((-.03,.08,.30),.08,.06,'metal',(0,90,0));[box((s*.12,.08+s*.09,.30-s*.07),(.12,.07,.02),'noirc') for s in(1,-1)]
@O(C_,'Canon')
def _():
    with at((0,0,.62),(-8,0,0)):rev([(.02,-.85),(.12,-.80),(.20,-.62),(.17,.2),(.14,.9),(.18,.98),(.18,1.08),(.10,1.08),(.09,.7)],'bronze',rot=(90,0,0));[tore((0,y,0),.185,.02,'bronze',(90,0,0)) for y in(.3,-.1)]
    [roue((s*.36,0,.45),.45,'brun',.09,8,moyeu='fer') for s in(1,-1)];[box((s*.17,.45,.40),(.10,1.5,.18),'bois2',.02,(14,0,0)) for s in(1,-1)];tub([(-.36,0,.45),(.36,0,.45)],.05,'fer')
C_='Nature'
def feuillage(L,m,s=1,g=None):
    g=g or R(1)
    for x,y,z,r in L:ell((x,y,z),(r*g.uniform(.95,1.08),r*g.uniform(.95,1.08),r*g.uniform(.86,.98)),m,(0,0,g.uniform(0,90)),18)
@O(C_,'Chêne')
def _():tub([(0,0,0),(.04,0,.8),(0,0,1.7)],.24,'brun2',.15);[tub([(0,0,1.2),(s*.5,.1,1.9)],.09,'brun2',.05) for s in(1,-1)];feuillage([(0,0,2.7,.85),(.68,.1,2.25,.6),(-.70,-.05,2.25,.62),(.1,-.55,2.2,.55),(0,.55,2.3,.6),(.35,-.2,3.15,.5)],'vert')
@O(C_,'Bouleau')
def _():
    tub([(0,0,0),(.05,0,1.6),(0,0,3.0)],.11,'blanc',.05);[box((.10*cos(a)+.02,.10*sin(a),z),(.04,.10,.035),'noirc',.01,(0,0,a*57)) for a,z in((4,.4),(5,.8),(4.4,1.2),(5.4,1.5),(3.6,1.0))];feuillage([(0,0,3.0,.5),(.3,.05,2.5,.42),(-.3,-.05,2.45,.42),(0,-.2,2.1,.36),(.05,0,3.45,.32)],'vertc')
@O(C_,'Arbre d\'automne')
def _():tub([(0,0,0),(-.05,0,.9),(0,0,1.7)],.18,'sombre',.11);feuillage([(0,0,2.5,.72),(.55,.1,2.1,.5)],'orange');feuillage([(-.55,-.05,2.15,.52),(.1,-.45,2.0,.45)],'jaune');feuillage([(.1,-.15,3.0,.42),(0,.45,2.2,.5)],'tuile')
@O(C_,'Sapin')
def _():cyl((0,0,0),.13,.6,'brun');[rev([(.05,z),(r,z+.02),(r*.96,z+.12),(.05,z+h)],'vertf',seg=14) for r,z,h in((.95,.45,1.2),(.76,1.1,1.05),(.55,1.7,.95),(.34,2.25,.85))]
@O(C_,'Sapin enneigé')
def _():
    cyl((0,0,0),.13,.6,'brun')
    for r,z,h in((.95,.45,1.2),(.76,1.1,1.05),(.55,1.7,.95),(.34,2.25,.85)):rev([(.05,z),(r,z+.02),(r*.96,z+.12),(.05,z+h)],'vertf',seg=14);rev([(r*.86,z+.26),(r*.70,z+.42),(.05,z+h+.05),(.02,z+h+.05)],'neige',seg=14)
@O(C_,'Palmier')
def _():
    P=[(.45*(i/9)**2,0,2.9*i/9) for i in range(10)];tub(P,.15,'boisc2',.09);[tore(p,.145-.006*i,.02,'brun2',(0,12*i/9,0),14,6) for i,p in enumerate(P[1:-1])]
    for k in range(9):
        a=2*pi*k/9;v=[]
        for i in range(9):t=i/8;r=1.45*t;z=2.95+.38*sin(pi*t*.9)-.75*t*t;w=.22*sin(pi*min(1,.12+t*.88));v+=[(.45+r*cos(a)-w*sin(a),r*sin(a)+w*cos(a),z-.10*(w>0)),(.45+r*cos(a),r*sin(a),z+.03),(.45+r*cos(a)+w*sin(a),r*sin(a)-w*cos(a),z-.10)]
        v+=[(x,y,z-.02) for x,y,z in v];f=[(3*i+j,3*i+j+1,3*i+4+j,3*i+3+j) for i in range(8) for j in(0,1)];poly(v,f+[tuple(q+27 for q in t) for t in f],('vert','vertf')[k%2])
    [ell((.45+.13*cos(a),.13*sin(a),2.82),.09,'brun',seg=10) for a in(0,2.1,4.2)]
@O(C_,'Eucalyptus')
def _():tub([(0,0,0),(.1,0,1.4),(-.05,0,2.4)],.17,'boisc',.10);tub([(.05,0,1.5),(.7,.1,2.6)],.08,'boisc',.05);tub([(.05,0,1.7),(-.7,0,2.7)],.08,'boisc',.05);[ell((x,y,z),(r*1.3,r,r*.5),'olive',seg=16) for x,y,z,r in((-.7,0,2.85,.5),(.75,.1,2.75,.5),(0,0,3.2,.62),(.1,-.35,2.7,.38))]
@O(C_,'Arbre mort')
def _():tub([(0,0,0),(.05,0,1.0),(-.05,0,1.9),(.1,0,2.7)],.18,'grisf',.03);[tub(p,.07,'grisf',.012) for p in([(.03,0,1.1),(.5,.1,1.7),(.6,.1,2.3)],[(0,0,1.5),(-.5,-.1,2.0),(-.9,-.1,2.1)],[(-.5,-.1,2.0),(-.6,0,2.5)],[(.5,.1,1.7),(1.0,.1,1.9)],[(0,0,2.0),(.3,-.2,2.6)])]
@O(C_,'Buisson')
def _():feuillage([(0,0,.36,.44),(.42,.05,.27,.32),(-.42,0,.28,.34),(.12,-.28,.24,.28)],'vert')
@O(C_,'Buisson fleuri')
def _():
    feuillage([(0,0,.36,.44),(.42,.05,.27,.32),(-.42,0,.28,.34),(.12,-.28,.24,.28)],'vertf');g=R(3)
    for c in((0,0,.36,.44),(.42,.05,.27,.32),(-.42,0,.28,.34),(.12,-.28,.24,.28)):[ell((c[0]+c[3]*cos(a)*cos(b),c[1]+c[3]*sin(a)*cos(b),c[2]+c[3]*sin(b)*.93),.045,g.choice(['blanc','jaune','lilas']),seg=8) for a,b in[(g.uniform(3,6.4),g.uniform(.1,1.3)) for _ in range(9)]]
@O(C_,'Haie')
def _():box((0,0,.45),(2.0,.5,.9),'vertf',.12);g=R(2);[ell((g.uniform(-.92,.92),g.choice([-.25,.25]),g.uniform(.15,.8)),(.10,.04,.09),'vert',seg=8) for _ in range(40)]
@O(C_,'Touffe d\'herbe')
def _():g=R(1);[tub([(g.uniform(-.1,.1),g.uniform(-.1,.1),0),(.12*cos(a),.12*sin(a),.18),(.26*cos(a),.26*sin(a),g.uniform(.26,.40))],.022,g.choice(['herbe','herbe2','vert']),.003,6) for a in[2*pi*i/13 for i in range(13)]]
def tulipe(m,h=.52,x=0,y=0,k=1,strie=None):
    with at((x,y,0),s=k):
        tub([(0,0,0),(.015,0,h*.6),(0,0,h)],.016,'vert',seg=8);[ell((s*.07,0,.17),(.025,.05,.19),'vert',(0,s*24,0),10) for s in(1,-1)]
        for i in range(6):a=60*i;r=.052 if i%2 else .04;ell((r*cos(rad(a)),r*sin(rad(a)),h+.09),(.035,.062,.125),(strie if strie and i%2 else m),(0,-8,a),12)
@O(C_,'Tulipe rouge')
def _():tulipe('rouge')
@O(C_,'Tulipe jaune')
def _():tulipe('jaune')
@O(C_,'Tulipe violette')
def _():tulipe('violet')
@O(C_,'Tulipe flammée')
def _():tulipe('blanc',strie='rouge')
@O(C_,'Champ de tulipes')
def _():
    box((0,0,.02),(3,3,.04),'terre',.01)
    for r_ in range(6):[tulipe(('rouge','jaune','violet','orange','blanc','rouge')[r_],.40,-1.35+.30*i,-1.25+.5*r_,.95) for i in range(10)]
@O(C_,'Bulbe de tulipe')
def _():rev(liss([(.02,0),(.10,.02),(.155,.10),(.12,.22),(.04,.31),(.01,.36)]),'brun2',seg=24);tub([(0,0,.32),(.01,0,.43)],.03,'vertc',.008);[tub([(.05*cos(a),.05*sin(a),.03),(.11*cos(a),.11*sin(a),-.0)],.008,'creme',.003,5) for a in range(7)]
@O(C_,'Marguerite')
def _():tub([(0,0,0),(.01,0,.45)],.012,'vert',seg=8);[ell((.085*cos(a),0,.50+.085*sin(a)),(.058,.012,.026),'blanc',(0,-a*57.3,0),10) for a in[2*pi*i/11 for i in range(11)]];ell((0,-.012,.50),(.045,.028,.045),'jaune')
@O(C_,'Tournesol')
def _():tub([(0,0,0),(.03,0,.8),(0,0,1.35)],.028,'vert');[ell((s*.17,0,.5+.12*s),(.17,.09,.02),'vert',(0,s*-18,0),12) for s in(1,-1)];[ell((.20*cos(a),-.03,1.40+.20*sin(a)),(.115,.015,.045),'jaune',(0,-a*57.3,0),10) for a in[2*pi*i/16 for i in range(16)]];ell((0,-.05,1.40),(.15,.05,.15),'sombre')
@O(C_,'Champignon')
def _():rev([(.07,0),(.09,.05),(.06,.22)],'creme');rev(liss([(.05,.20),(.20,.19),(.215,.23),(.15,.34),(.02,.39)]),'rouge');[ell((r*cos(a),r*sin(a),z),(.032,.032,.02),'blanc',seg=10) for a,r,z in((4.4,.178,.305),(5.5,.178,.305),(.4,.178,.305),(2.0,.178,.305),(3.3,.178,.305),(4.9,.09,.372),(1.8,.10,.368))]
@O(C_,'Cactus')
def _():tub([(0,0,.0),(0,0,1.5)],.20,'vert');[tub([(s*.18,0,z),(s*.48,0,z),(s*.48,0,z+.5)],.12,'vert') for s,z in((1,.55),(-1,.8))];[tub([(.20*cos(a),.20*sin(a),.05),(.20*cos(a),.20*sin(a),1.5)],.013,'vertf',seg=5) for a in[2*pi*i/9 for i in range(9)]];ell((0,0,1.71),(.09,.09,.05),'jaune')
@O(C_,'Blé')
def _():
    g=R(4)
    for i in range(16):x,y=g.uniform(-.4,.4),g.uniform(-.25,.25);h=g.uniform(.65,.85);d=g.uniform(-.08,.08);tub([(x,y,0),(x+d,y,h)],.009,'chaume',seg=5);[ell((x+d+s*.018,y,h+.035*j),(.017,.014,.030),'dore',seg=6) for j in range(5) for s in(1,-1)]
def caillou(r,g,m='gris',n=1):
    v=[];
    for i in range(1,6):
        for j in range(9):a=pi*i/6;b=2*pi*j/9;q=g.uniform(.82,1.12);v.append((r[0]*q*sin(a)*cos(b),r[1]*q*sin(a)*sin(b),max(-.05,r[2]*q*cos(a)+r[2]*.55)))
    v+=[(0,0,r[2]*1.55),(0,0,-.05)];poly(v,grille(5,9,0)+[(45,(j+1)%9,j) for j in range(9)]+[(46,36+j,36+(j+1)%9) for j in range(9)],m)
@O(C_,'Rocher')
def _():caillou((.6,.5,.45),R(1),'pierre3')
@O(C_,'Gros rocher')
def _():g=R(7);caillou((1.2,.9,1.1),g,'pierre3');
@O(C_,'Cailloux')
def _():
    g=R(5)
    for i in range(9):
        with at((g.uniform(-.7,.7),g.uniform(-.5,.5),0)):k=g.uniform(.08,.2);caillou((k*1.2,k,k*.8),g,g.choice(['pierre2','pierre3']))
@O(C_,'Montagne enneigée')
def _():
    g=R(3);n=26
    for (bx,by,bh,br) in((0,0,7,4.6),(4.2,.8,4.8,3.4),(-4.0,.9,5.3,3.6)):
        L=[(1,0),(.80,.22),(.58,.45),(.40,.62),(.22,.80),(.02,1)];off=[[g.uniform(.86,1.14) for _ in range(n)] for _ in L];v=[(bx+br*r*off[i][j]*cos(2*pi*j/n),by+br*r*off[i][j]*sin(2*pi*j/n)*.7,bh*z+(g.uniform(-.25,.25) if 0<i<5 else 0)) for i,(r,z) in enumerate(L) for j in range(n)];F=grille(6,n,0);poly(v,F[:3*n],'grisf');poly(v,F[3*n:]+[tuple(range(5*n,6*n))],'neige')
@O(C_,'Colline')
def _():ell((0,0,-.4),(5,3.6,2.0),'herbe',seg=40)
@O(C_,'Volcan')
def _():
    rev([(4.2,0),(3.0,1.2),(1.7,3.2),(1.0,4.8),(.7,4.8),(.5,4.4)],'sombre',seg=18);cyl((0,0,4.4),.72,.12,'feu',seg=18);[tub([(.75*cos(a),.75*sin(a),4.85),(1.35*cos(a),1.35*sin(a),3.9),(2.0*cos(a+.1),2.0*sin(a+.1),2.75+.1)],.17,'feu',.10) for a in(-1.9,-1.1,.6,2.6)];[ell((x,y,z),r,'gris',seg=16) for x,y,z,r in((0,0,5.6,.6),(.5,.1,6.3,.75),(-.2,.1,7.0,.85))]
def nuage(L,m):[ell((x,0,z),(r*1.15,r*.8,r*.85),m,seg=20) for x,z,r in L]
@O(C_,'Nuage')
def _():nuage([(0,.75,.75),(.85,.55,.55),(-.85,.5,.5),(.42,1.05,.5),(-.4,.95,.45)],'blanc')
@O(C_,'Nuage long')
def _():nuage([(0,.5,.5),(.9,.45,.42),(-.9,.45,.45),(1.7,.35,.30),(-1.75,.35,.32),(.4,.75,.4)],'blanc')
@O(C_,'Nuage d\'orage')
def _():nuage([(0,1.25,.75),(.85,1.05,.55),(-.85,1.0,.5),(.42,1.55,.5),(-.4,1.45,.45)],'grisf');pri([(.10,1.0),(-.28,.42),(-.02,.42),(-.18,0),(.34,.58),(.06,.58),(.30,1.0)],.12,'feu2',(0,-.35,-.05))
@O(C_,'Soleil')
def _():ell((0,0,1.2),(.62,.35,.62),'feu2',seg=28);[pri([(-.13,.76),(.13,.76),(0,1.12)],.14,'orange',(0,0,1.2),(0,30*i,0),.02) for i in range(12)]
@O(C_,'Croissant de lune')
def _():pri([(.8*cos(rad(a)),.8*sin(rad(a))) for a in range(50,311,10)]+[(.28+.62*cos(rad(a)),.62*sin(rad(a))) for a in range(285,74,-10)],.25,'jaune',(0,0,.85))
@O(C_,'Étoile')
def _():pri([((.6 if i%2==0 else .27)*sin(pi*i/5),.6+(.6 if i%2==0 else .27)*cos(pi*i/5)) for i in range(10)],.22,'jaune',bev=.05)
@O(C_,'Feu de camp')
def _():
    [tub([(.42*cos(a),.42*sin(a),.06),(-.10*cos(a),-.10*sin(a),.22)],.07,'brun') for a in[2*pi*i/5 for i in range(5)]]
    for x,y,h,m in((-.15,.05,.55,'feu'),(.0,.05,.85,'feu'),(.17,.05,.50,'feu'),(0,-.10,.48,'feu2')):rev(liss([(.05,0),(.17,.12),(.13,h*.5),(.01,h)]),m,(x,y,.12),seg=16)
    [ell((.58*cos(a),.58*sin(a),.06),(.13,.11,.09),'pierre3',seg=8) for a in[2*pi*i/10 for i in range(10)]]
@O(C_,'Flamme')
def _():rev(liss([(.05,0),(.26,.18),(.24,.42),(.12,.75),(.01,1.05)]),'feu',seg=20);rev(liss([(.03,0),(.15,.10),(.13,.28),(.01,.55)]),'feu2',(0,-.15,.05),seg=14)
@O(C_,'Fumée')
def _():[ell((x,0,z),r,'gris',seg=16) for x,z,r in((0,.22,.22),(.12,.55,.28),(-.10,.95,.34),(.15,1.42,.40),(-.05,1.95,.48))]
@O(C_,'Éclair')
def _():pri([(.15,1.6),(-.42,.72),(-.02,.72),(-.25,0),(.52,.95),(.10,.95),(.45,1.6)],.18,'feu2',bev=.03)
@O(C_,'Vague')
def _():
    v=[];p=[(-1.2,0),(-.9,.25),(-.5,.75),(.0,1.15),(.45,1.2),(.72,.95),(.62,.80),(.35,.85),(.15,.60),(.25,.2),(.7,0)]
    with at(rot=(0,0,0)):pri(p,1.8,'eau',bev=.04);[ell((.55+.08*(i%2),-.8+.2*i,1.02+.05*(i%3)),.13,'ecume',seg=10) for i in range(9)]
@O(C_,'Iceberg')
def _():g=R(9);caillou((1.6,1.1,1.5),g,'glace')
