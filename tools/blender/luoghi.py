"""Luoghi piccoli e reparti rivestiti: parcheggio, tetto, fossa del compattatore, mensa; vetrate e fototessera alle casse, sportelli e muri di pratiche al Personale.
Misure: posto auto 2,5 x 5 m, utilitaria anni Ottanta 3,6 x 1,5 x 1,4, lampione a doppio braccio, scala marinara con gabbia da 70 cm e pioli ogni 28 cm,
parapetto 1,1 m, cassonetto da 1100 litri 1,37 x 1,07 x 1,45, tavolo da mensa con sedute a sbalzo. Origine a terra al centro, fronte +Z; i pezzi da muro hanno la schiena a z=0."""
from modulo import *
N={}
def pezzo(f): N[f.__name__]=f; return f
NE='#2b2d30'; GO='#17181a'; RO='#8f1f1a'; CR='#cfcdc2'; GR='#8b9094'; AC='acciaio'
bul=lambda c,r=.008,h=.006,rot=(0,0,0):cil(r,h,6,c,rot,.001)
def asta(a,b,w=.05,d=None):
    """Profilato quadro fra due punti."""
    a,b=V3(*a),V3(*b); return fil([a,b],w*.7071,4)
# ------------------------------------------------------------------ parcheggio
def _ruota(A,x,y,z,s):
    A(tor([(.150,-.075),(.235,-.078),(.268,-.060),(.276,-.030),(.276,.030),(.268,.060),(.235,.078),(.150,.075)],28,(x,y,z),(0,0,90)),'vernice',GO,1.7,.4); A(tor([(0,.030),(.055,.034),(.075,.020),(.130,.012),(.150,.040),(.172,.060),(.172,-.06),(0,-.06)],22,(x,y,z),(0,0,-90*s)),'vernice','#9a9d9b',.9,1.5)
    A([cil(.011,.016,6,(x+s*.030,y+.045*math.cos(a),z+.045*math.sin(a)),(0,0,90)) for a in np.arange(4)*math.pi/2+.4],'zinco',occ=False)
@pezzo
def auto():
    """Utilitaria squadrata, ferma da anni: gomma a terra dietro, polvere sui vetri. Muso verso +Z."""
    A=Pezzo(fit=.34,raggi=34,R=.7); T='#8f8a78'; R=.325; zf,zr=1.17,-1.05; arco=lambda c:[(c+R*math.cos(a),.275+R*math.sin(a)) for a in np.linspace(math.radians(-14),math.radians(194),11)]
    pr=[(-1.74,.30),*arco(zr)[::-1],*arco(zf)[::-1],(1.72,.30),(1.77,.44),(1.755,.70),(1.68,.80),(.78,.895),(-1.66,.915),(-1.755,.84),(-1.78,.46)]
    lato=lambda m,k=.045:Me(np.stack([m.v[:,0]*(1-k*np.clip((.56-m.v[:,1])/.30,0,1)**2-k*.6*np.clip((m.v[:,1]-.66)/.25,0,1)),m.v[:,1],m.v[:,2]],1),m.t,m.e,m.uv,m.ang)
    A(lato(est([(-z,y) for z,y in pr][::-1],1.50,(0,0,0),(0,90,0),.022)),'vernice',T,.55,1.4,1.5); A(sca(1.30,.20,3.1,(0,.36,0),.02),'vernice','#0c0d0e',1.6,0)
    cab=[(.80,.88),(.24,1.375),(.12,1.405),(-1.28,1.395),(-1.40,1.36),(-1.69,.90)]; ras=lambda m:Me(np.stack([m.v[:,0]*(1-.17*np.clip((m.v[:,1]-.90)/.5,0,1)),m.v[:,1],m.v[:,2]],1),m.t,m.e,m.uv,m.ang); A(ras(est([(-z,y) for z,y in cab][::-1],1.42,(0,0,0),(0,90,0),.020)),'vernice',T,.55,1.3,1.6)
    V_='#11181b'
    def vetro(P,sx=None):                                                   # lastra appena fuori dalla lamiera, con guarnizione
        P=np.array(P,float); n=len(P); c=P.mean(0); g=c+(P-c)*1.07; q=np.cross(P[1]-P[0],P[2]-P[0]); q/=np.linalg.norm(q); o=q*(1 if q@(c-V3(0,1.1,-.45))>0 else -1); F=[[0,i,i+1] for i in range(1,n-1)]; F=F if q@o>0 else [f[::-1] for f in F]; A(Me(g+o*.004,F),'vernice',GO,1.5,0); A(Me(P+o*.007,F),'vernice',V_,.16,0,2.2)
    X=lambda y:.71*(1-.17*(y-.90)/.5)+.002
    for s in(-1,1):
        vetro([(s*X(.955),.955,.66),(s*X(1.335),1.335,.21),(s*X(1.335),1.335,-.36),(s*X(.955),.955,-.36)]); vetro([(s*X(.955),.955,-.46),(s*X(1.335),1.335,-.46),(s*X(1.335),1.335,-1.22),(s*X(.955),.955,-1.40)])
        A([sca(.006,.52,.008,(s*.746,.63,z),0) for z in(.78,-.41)]+[sca(.006,.008,1.2,(s*.744,.375,.18),0)],'vernice','#0d0e0e',1.5,0,occ=False); A([sca(.022,.05,2.92,(s*.752,.60,.02),.006)],'vernice','#1a1b1c',1.5,.3); A([sca(.022,.026,.13,(s*.752,.79,-.28),.006)],'vernice',GO,1.2,.3); A([sca(.05,.085,.13,(s*.80,.985,.60),.02),fil([(s*.72,.95,.60),(s*.79,.97,.60)],.010,6)],'vernice',GO,1.3,.4)
        for z,g in((zf,0),(zr,.030 if s>0 else 0)): _ruota(A,s*.665,.275-g,z,s)
        A(sca(.20,.12,.03,(s*.56,.655,1.765),.012),'vernice','#c9cfcf',.2,0); A(sca(.06,.12,.03,(s*.69,.655,1.762),.010),'vernice','#b8641c',.35,0); A([sca(.15,.20,.025,(s*.62,.70,-1.772),.008)],'vernice','#6d1512',.3,0); A(sca(.15,.05,.027,(s*.62,.58,-1.773),.006),'vernice','#a8a49a',.4,0)
    k=lambda y:(.80-.56*(y-.88)/.495); w=.60; vetro([(-w*.985,.95,k(.95)),(w*.985,.95,k(.95)),(w*.90,1.33,k(1.33)),(-w*.90,1.33,k(1.33))]); b=lambda y:-1.69+.29*(y-.90)/.46; vetro([(-.58,.98,b(.98)),(.58,.98,b(.98)),(.53,1.31,b(1.31)),(-.53,1.31,b(1.31))])
    for z,h in((1.80,.43),(-1.81,.43)): A(sca(1.54,.145,.10,(0,h,z),.030),'vernice','#232425',1.6,.8)
    A(sca(.84,.13,.02,(0,.655,1.768),.006),'vernice','#101112',1.3,0); A([sca(.84,.010,.012,(0,.61+i*.022,1.780),.003) for i in range(5)],'vernice','#2c2e2f',1.2,.4); A([sca(.34,.085,.008,(0,.44,z),.002) for z in(1.855,-1.865)],'vernice','#c9c6b6',.8,.6); A([fil([(x,.905,.79),(x+.33,.975,.735)],.006,4) for x in(-.36,.08)],'vernice',GO,1.4,0); A(fil([(.45,1.39,.10),(.47,1.83,-.10)],.0035,4),AC,occ=False)
    A(sca(1.30,.008,.008,(0,.865,.90),0),'vernice','#0d0e0e',1.5,0,occ=False); A(fil([(-.52,.28,-1.70),(-.52,.27,-1.90)],.022,8),'zinco'); return A
@pezzo
def lampione():
    """Lampione da parcheggio a doppio braccio, plinto urtato, sportellino aperto."""
    A=Pezzo(fit=.5,raggi=28,R=.5); A(cil(.24,.42,20,(0,.21,0),s=.03),'cemento','#c9c4b6',1.,1.8); A(cil(.235,.16,20,(0,.36,0),s=.01),'vernice','#b98a1c',1.2,1.8); A([tor([(.085,.42),(.080,.9),(.062,3.0),(.045,4.72),(0,4.74)],14)],'vernice','#6d7471',1.1,1.3); A([bul((.13*math.cos(a),.432,.13*math.sin(a)),.014,.03) for a in np.arange(4)*math.pi/2+.78]+[cil(.155,.014,16,(0,.425,0))],'zinco')
    A(sca(.09,.26,.012,(0,1.02,.082),.003,(0,24,0)),'vernice','#59605d',1.1,1.5)
    for s in(-1,1): A(fil([(0,4.60,0),(s*.25,4.78,0),(s*.70,4.84,0),(s*.95,4.84,0)],.028,8),'vernice','#6d7471',1.1); A([sca(.62,.10,.24,(s*1.16,4.85,0),.035)],'vernice','#8a908d',1.,1.); A(sca(.46,.016,.17,(s*1.17,4.795,0),.004),'luce','#ffb25e' if s<0 else '#3a2c1a')
    return A
@pezzo
def tettoia_carrelli():
    """Ricovero dei carrelli: archi in tubo, lastre curve ingiallite, guide a terra, cartello della moneta. Lunga 4,8 su Z, larga 2,2."""
    A=Pezzo(fit=.5,raggi=28,R=.6); arc=lambda z:[(-1.08,0,z),(-1.08,1.75,z)]+[(-1.08*math.cos(a),1.75+.42*math.sin(a),z) for a in np.linspace(.25,math.pi-.25,7)]+[(1.08,1.75,z),(1.08,0,z)]
    A([fil(arc(z),.024,8) for z in(-2.35,-.8,.8,2.35)],'zinco'); A([fil([(s*1.08,y,-2.35),(s*1.08,y,2.35)],.016,6) for s in(-1,1) for y in(.45,1.0,1.75)]+[fil([(-1.08*math.cos(a),1.77+.42*math.sin(a),-2.35),(-1.08*math.cos(a),1.77+.42*math.sin(a),2.35)],.014,6) for a in(.9,1.57,2.24)],'zinco')
    A(fog(lambda u,v:(-1.10*math.cos(.2+u*(math.pi-.4)),1.79+.43*math.sin(.2+u*(math.pi-.4)),-2.45+4.9*v),12,6,.006,80),'vernice','#a89f7c',.5,0,2.); A([sca(.05,.06,4.7,(x,.03,0),.01) for x in(-.95,-.05,.05,.95)],'zinco'); A([cil(.07,.012,12,(s*1.08,.006,z)) for s in(-1,1) for z in(-2.35,-.8,.8,2.35)],'zinco'); return A
def _carrello(A,z,y=0.,rx=0.,occ=True):
    L=[]; W,D,H=.56,.80,.42; f=lambda x,v,w:(x*(1-.10*w),.56+v*H+.02*w,(w-.5)*D)
    for v in(0,.33,.66,1.): L+=[fil([f(-W/2,v,0),f(-W/2,v,1),f(W/2,v,1),f(W/2,v,0)],.0042 if v<1 else .008,4)]
    L+=[fil([f(s*W/2,0,w),f(s*W/2,1,w)],.0028,3) for s in(-1,1) for w in np.linspace(.04,.98,11)]+[fil([f(x,0,1),f(x,1,1)],.0028,3) for x in np.linspace(-W/2,W/2,8)]+[fil([f(x,0,0),f(x,0,1)],.0028,3) for x in np.linspace(-W/2,W/2,7)]
    T=[fil([(s*.27,1.02,-.44),(s*.27,.55,-.34),(s*.255,.20,-.33),(s*.20,.17,.44)],.013,6) for s in(-1,1)]+[fil([(-.20,.17,.44),(.20,.17,.44)],.012,6),fil([(-.255,.20,-.33),(.255,.20,-.33)],.012,6)]; M=lambda m:m.mv((0,y,z),(rx,0,0))
    A([M(m) for m in L+T],'zinco',occ=occ); A(M(fil([(-.28,1.02,-.44),(.28,1.02,-.44)],.019,8)),'vernice',RO,1.,1.3); A([M(cil(.055,.030,12,(s*.24,.06,w),(0,0,90))) for s in(-1,1) for w in(-.32,.42)],'vernice',GO,1.5,.3,occ=occ); A([M(sca(.03,.10,.05,(s*.24,.14,w),.006)) for s in(-1,1) for w in(-.32,.42)],'zinco',occ=occ)
@pezzo
def carrelli_fila():
    """Otto carrelli infilati uno nell'altro, con la catenella."""
    A=Pezzo(fit=.8,raggi=18,R=.5)
    for i in range(8): _carrello(A,-.75+i*.22,0,0,False)
    return A
@pezzo
def carrello_ribaltato():
    A=Pezzo(fit=.5,raggi=22,R=.5); B=Pezzo(); _carrello(B,0); A.P=[(m.mv((0,.27,0),(0,20,90)),*q) for m,*q in B.P]; return A
@pezzo
def cordolo():
    """Aiuola spartitraffico lunga 2,4: cordoli, terra, siepe secca rasata male."""
    A=Pezzo(fit=.5,raggi=26,R=.5,fila=(0,2.4)); g=np.random.RandomState(3); A([sca(.795,.16,.12,(-.8+i*.8,.08,s*.52),.018) for i in range(3) for s in(-1,1)],'cemento','#cfcabd',1.,1.8); A(fog(lambda u,v:((u-.5)*2.4,.12+.05*math.sin(u*9)*math.sin(v*6)+.02*math.sin(u*31+v*17),(v-.5)*.94),22,8),'vernice','#3a2f22',1.7,0)
    for i in range(5): x=-1.0+i*.5; A([fil([(x,.10,0),(x+.05*a,.45,.06*b),(x+.22*a,.80,.22*b)],[.020,.014,.006],5) for a,b in((-1,.4),(1,-.5),(.2,1),(-.3,-1))],'legnoscuro','#8a7358',1.4)
    P=[];T=[]
    for i in range(520):
        c=V3(g.uniform(-1.2,1.2),0,g.uniform(-.36,.36)); c[1]=g.uniform(.42,.92)+.05*math.sin(c[0]*4); r=g.uniform(.045,.085); a,b=g.normal(size=3),g.normal(size=3); a/=np.linalg.norm(a); b=np.cross(a,b); b/=np.linalg.norm(b)+1e-9; n=len(P); P+=[c-a*r,c+b*r*.45,c+a*r,c-b*r*.45]; T+=[[n,n+1,n+2],[n,n+2,n+3],[n,n+2,n+1],[n,n+3,n+2]]
    m=Me(np.array(P),T,ang=10); A(m,'vernice','#4d4a2a',1.5,0,.6,occ=False); return A
@pezzo
def fermata():
    """Fermata del notturno: pensilina col tetto piano, vetro crepato, panca, palina con l'orario."""
    A=Pezzo(fit=.45,raggi=30,R=.7); Z='#39514a'; W,D,H=3.0,1.25,2.35
    A([sca(.07,H,.07,(s*(W/2-.05),H/2,z),.008) for s in(-1,1) for z in(.05,D-.10)]+[sca(.05,H,.05,(x,H/2,.05),.006) for x in(-.5,.5)]+[sca(W,.05,.05,(0,y,.05),.006) for y in(.30,H-.10)],'vernice',Z,1.,1.6); A([sca(W+.25,.10,D+.30,(0,H+.05,D/2),.02)],'vernice','#2f433d',1.,1.5,1.4); A(sca(W-.5,.02,.16,(0,H-.012,D/2),.004),'luce','#dfeaff')
    for x in(-1.0,0,1.0): A(sca(.92,1.90,.006,(x,1.28,.05),0),'velo')
    A(sca(.006,1.9,D-.25,(-(W/2-.05),1.28,D/2-.02),0),'velo'); A([sca(2.3,.028,.085,(0,.46,.26+i*.10),.008) for i in range(4)],'legno','#a8845c',1.1,1.6); A([fil([(x,0,.42),(x,.43,.42),(x,.44,.22),(x,.44,.60)],.018,6) for x in(-.9,0,.9)],'zinco')
    A([cil(.030,2.7,12,(W/2+.55,1.35,D-.1))],'zinco'); A(cil(.26,.03,28,(W/2+.55,2.62,D-.06),(90,0,0)),'vernice','#1f4a7a',.9,1.2); A(st('orari',.34,.17,(W/2+.55,2.62,D-.04)),'stampe'); A(sca(.40,.56,.03,(W/2+.55,1.50,D-.06),.008),'vernice','#c9c7bb',1.,1.3); A(st('turni',.34,.24,(W/2+.55,1.62,D-.043)),'stampe'); A(st('orari',.32,.16,(W/2+.55,1.38,D-.043)),'stampe')
    A(tor([(0,.04),(.13,.04),(.155,.55),(.165,.57),(.145,.57),(.125,.08),(0,.08)],16,(-1.15,0,.95)),'vernice','#3f4643',1.2,1.6); return A
@pezzo
def dissuasore():
    """Paletto parapedonale con fascia rifrangente, storto quanto basta."""
    A=Pezzo(fit=.4,raggi=24,R=.4); A([cil(.052,.90,16,(0,.45,0),(2,0,3),.02)],'vernice','#b98a1c',1.1,1.8); A([cil(.054,.09,16,(0,.68,0),(2,0,3),.002)],'vernice',GO,1.); A(cil(.10,.012,16,(0,.006,0)),'zinco'); return A
# ------------------------------------------------------------------ vetrate delle casse
@pezzo
def vetrina():
    """Vetrata larga 2,4 e alta 3,2: montanti in alluminio bronzato, zoccolo, traverso, vetro che riflette; sta a cavallo del muro."""
    A=Pezzo(fit=.7,raggi=24,R=.5,fila=(0,2.4)); T='#4a3c2e'; A([sca(.07,3.2,.11,(s*1.165,1.6,0),.008) for s in(-1,1)]+[sca(.05,3.05,.09,(0,1.62,0),.006)]+[sca(2.4,y1,.12,(0,y,0),.008) for y,y1 in((.16,.32),(3.15,.10))]+[sca(2.3,.05,.09,(0,2.42,0),.006)],'vernice',T,.7,1.4); A([sca(1.115,2.06,.008,(s*.58,1.37,0),0) for s in(-1,1)]+[sca(1.115,.66,.008,(s*.58,2.77,0),0) for s in(-1,1)],'velo'); A([fil([(s*.11,1.02,.05),(s*.11,1.02,.085),(s*.11,1.34,.085),(s*.11,1.34,.05)],.010,8) for s in(-1,1)],AC); return A
@pezzo
def fototessera():
    """Cabina per fototessere: la tendina arancione, lo sgabello a vite, quattro facce uguali in vetrina. Fronte +Z, 1,6 x 0,8 x 1,95."""
    A=Pezzo(fit=.38,raggi=34,R=.6); T='#b8562a'; W,H,D=1.60,1.95,.80; A([sca(.72,H,D,(-.44,H/2,0),.03)],'vernice',T,.7,1.5); A([sca(.84,.06,D,(.38,.03,0),.01),sca(.84,.10,D,(.38,H-.05,0),.02),sca(.05,H,D,(W/2-.025,H/2,0),.012),sca(.84,H-.1,.03,(.38,H/2,-D/2+.015),.006)],'vernice',T,.7,1.5)
    A([sca(.66,.34,.02,(-.44,1.66,D/2+.006),.008)],'vernice','#efe3c4',.6,.8); A(sca(.52,.56,.012,(-.44,1.10,D/2+.004),.004),'vernice','#1b1512',.3,0); A([st('uomo',.11,.055,(-.60+i*.11,1.10+y,D/2+.012)) for i in range(4) for y in(-.16,-.05,.06,.17)],'stampe'); A(sca(.16,.20,.05,(-.62,.62,D/2+.02),.01),AC); A(sca(.10,.05,.02,(-.62,.60,D/2+.05),.004),'vernice','#0d0d0d',1.,0); A(sca(.60,.10,.015,(-.44,1.90,D/2+.004),.004),'luce','#ffd9a0')
    A(fil([(-.06,1.84,D/2-.04),(.78,1.84,D/2-.04)],.010,8),AC); A(fog(lambda u,v:(.36+.40*u,1.82-1.02*v,D/2-.04+.030*math.sin(u*34+v*1.2)*(.6+.5*v)),36,10,.003,80),'tessuto','#6b2418',1.3,.4); A(cil(.03,.46,10,(.38,.25,0)),AC); A(tor([(0,.46),(.15,.46),(.165,.48),(.16,.51),(0,.515)],20,(.38,0,0)),'vernice','#2a1d18',.8,1.2); A(sca(.02,.34,.30,(-.07,1.28,0),.006),'vernice','#0c0f10',.15,0); return A
@pezzo
def banco_info():
    """Banco informazioni a elle con la fascia a doghe, il campanello e lo sportellino dei resi. Largo 3, fronte +Z."""
    A=Pezzo(fit=.45,raggi=32,R=.6); L=3.0; A(sca(L,1.02,.62,(0,.51,0),.02),'legnoscuro','#a07a58',1.,1.4); A([sca(.055,.86,.02,(-L/2+.06+i*.098,.53,.318),.006) for i in range(31)],'legnoscuro','#7a5638',.9,1.4); A(sca(L+.08,.045,.74,(0,1.045,.02),.012),'vernice','#d8cdb0',.5,1.6); A(sca(L+.02,.08,.66,(0,.04,.0),.006),AC,'#a8a498')
    A(tor([(.045,0),(.045,.008),(.030,.014),(.040,.018),(.030,.040),(.012,.050),(.006,.054),(0,.062)],18,(.55,1.068,.18)),AC,'#c9a24e'); A([sca(.30,.24,.02,(-.75,1.19,.02),.004,(-14,0,0))],'vernice','#e9dfc2',.9,.8); A(st('eterna_v',.24,.16,(-.75,1.20,.036),(-14,0,0)),'stampe'); A([sca(.22,.006,.30,(.05+.02*i,1.071+.006*i,-.02),.001,(0,7*i,0)) for i in range(4)],'vernice','#ddd5bd',1.2,.3); A(st('turni',.20,.14,(.11,1.0985,-.02),(-90,21,0)),'stampe')
    A(sca(.34,.06,.24,(1.15,1.098,-.05),.02),'vernice','#8d1a17',.7); A(fil([(1.05,1.15,-.05),(1.05,1.19,-.05),(1.25,1.19,-.05),(1.25,1.15,-.05)],.018,8),'vernice','#7a1512',.6); return A
@pezzo
def pendone():
    """Stendardo di stoffa appeso al soffitto: tubo, funi, drappo con l'orlo che tira. y=0 in cima, largo 1,2 e alto 2,2."""
    A=Pezzo(False,fit=.4,raggi=22,R=.4); A([fil([(-.66,-.35,0),(.66,-.35,0)],.014,8),fil([(-.60,-2.50,.02),(.60,-2.50,.02)],.012,6)],AC); A([fil([(s*.5,0,0),(s*.5,-.35,0)],.004,4) for s in(-1,1)],AC); A(fog(lambda u,v:((u-.5)*1.2*(1-.03*math.sin(math.pi*v)),-.35-2.15*v,.018*math.sin(u*11+v*2)*(.35+v)*(1-v*.3)+.02*v),26,16,.004,80),'tessuto',RO,1.3,.5,1.2); return A
# ------------------------------------------------------------------ ufficio del Personale
@pezzo
def sportello():
    """Sportello da ufficio pubblico largo 2,4: zoccolo in legno, vetro coi fori per parlare, tendina abbassata, lampada verde, vaschetta dei moduli. Schiena a z=0, sporge 0,55."""
    A=Pezzo(fit=.42,raggi=34,R=.6,fila=(0,2.4)); L=2.4; A(sca(L,1.04,.50,(0,.52,.25),.008),'legnoscuro','#9a7350',1.,1.4); A([bugna(1.02,.72,(s*.58,.56,.500)) for s in(-1,1)],'legnoscuro','#8a6444',.9,1.3); A(sca(L,.05,.64,(0,1.065,.32),.012),'vernice','#b9ab8c',.5,1.6); A(sca(L,.09,.52,(0,.045,.262),.006),'vernice','#2a211a',1.2,1.4)
    A([sca(.07,1.55,.07,(s*(L/2-.035),1.86,.36),.008) for s in(-1,1)]+[sca(.06,1.55,.06,(0,1.86,.36),.008),sca(L,.24,.12,(0,2.70,.36),.012)],'legnoscuro','#8a6444',.9,1.3); A(sca(L,1.9,.03,(0,1.95,.02),.004),'vernice','#3c3b34',1.2)
    for s in(-1,1):
        x=s*.585; A(sca(1.05,1.18,.008,(x,2.0,.36),0),'velo'); A([sca(.40,.05,.10,(x,1.115,.40),.01),sca(.34,.012,.20,(x,1.098,.40),.004)],AC); A([cil(.008,.012,8,(x+.07*math.cos(a),1.72+.07*math.sin(a),.366),(90,0,0)) for a in np.arange(8)*math.pi/4],'vernice','#0c0d0d',1.,0,occ=False)
        k=.86 if s<0 else .46; A(fog(lambda u,v,x=x,k=k:(x+(u-.5)*1.0,2.58-k*v,.30+.006*math.sin(v*58)),3,26,.002,50),'vernice','#a7a189',1.1,.5); A(fil([(x-.5,2.58-k,.30),(x+.5,2.58-k,.30)],.009,6),AC)
    A([cil(.06,.014,18,(.25,1.10,.18)),fil([(.25,1.10,.18),(.25,1.38,.18),(.25,1.42,.24)],.007,6)],AC,'#b8944e'); A(tor([(.030,.045),(.075,.018),(.090,-.012),(.084,-.016)],18,(.25,1.43,.25),(20,0,0),cop=True),'vernice','#1f5a3c',.4,.6); A(cil(.05,.01,14,(.25,1.418,.256),(20,0,0)),'luce','#d8ffb0'); return A
@pezzo
def muro_pratiche():
    """Pila di pratiche che arriva al soffitto, larga 1,2: pacchi legati con lo spago, cartelline che scivolano, un cartellino ogni tanto. Schiena a z=0."""
    A=Pezzo(fit=.5,raggi=28,R=.5,fila=(0,1.2)); g=np.random.RandomState(11); TT=['#c2a878','#a98d60','#7f8c86','#b8b09a','#8f5a48','#cabf9f']
    for c in range(4):
        y=0.; x=-.45+c*.30
        while y<3.15+.35*math.sin(c*2.1):
            h=g.uniform(.10,.26); dx,dz,ry=g.uniform(-.018,.018),g.uniform(-.03,.05)+.03*math.sin(y*2.2+c),g.uniform(-5,5); n=max(2,int(h/.052)); t=TT[g.randint(6)]
            A([sca(.272+g.uniform(-.014,.010),h/n*.86,.36+g.uniform(-.02,.02),(x+dx+g.uniform(-.006,.006),y+(i+.5)*h/n,.22+dz+g.uniform(-.008,.010)),.003,(0,ry+g.uniform(-1.5,1.5),0)) for i in range(n)],'cartone',t,1.1,1.2); A([sca(.282,h+.004,.006,(x+dx,y+h/2,.22+dz+.190),0,(0,ry,0))] if g.rand()<.0 else [fil([(x+dx-.05,y+.002,.42+dz),(x+dx-.05,y+h,.42+dz)],.0035,4)],'vernice','#8a7348',1.2,0,occ=False)
            if g.rand()<.35: A(st('foglio',.085,.06,(x+dx+.04,y+h/2,.424+dz),(0,ry,0)),'stampe')
            y+=h+.003
    return A
@pezzo
def colonnina():
    """Colonnina della coda con il cordone di velluto: 1,5 m fino alla successiva lungo X."""
    A=Pezzo(fit=.4,raggi=26,R=.4); A(tor([(0,0),(.165,0),(.165,.018),(.08,.04),(.024,.06),(.021,.90),(.035,.91),(.035,.93),(.026,.94),(.038,.97),(.030,1.0),(0,1.01)],20),AC,'#b8944e',.8); A(fil([(1.5*t,.88-.34*(1-(2*t-1)**2),0) for t in np.linspace(.02,.98,13)],.018,8),'tessuto','#6d1a17',1.2,.6); return A
# ------------------------------------------------------------------ mensa
@pezzo
def tavolo_mensa():
    """Tavolo da quattro con sedute a sbalzo fissate alla struttura: lungo 1,2 su X. Piano in laminato bordato, vassoi lasciati li'."""
    A=Pezzo(fit=.36,raggi=34,R=.6); A(sca(1.20,.028,.78,(0,.745,0),.010),'vernice','#c9b98a',.5,1.5); A(telaio(1.196,.776,[(0,-.014),(.006,-.014),(.008,0),(.006,.014),(0,.014)]).mv((0,.745,0),(-90,0,0)),'vernice','#6d2a1c',.8,1.5)
    A([sca(.06,.06,.70,(x,.70,0),.008) for x in(-.32,.32)]+[sca(.06,.72,.06,(x,.36,0),.008) for x in(-.32,.32)]+[sca(.70,.05,.05,(0,.12,0),.006)]+[sca(.06,.04,.60,(x,.02,0),.008) for x in(-.32,.32)],'vernice','#4d5450',1.,1.6)
    for x in(-.32,.32):
        for s in(-1,1):
            A(fil([(x,.14,s*.03),(x,.20,s*.45),(x,.42,s*.66),(x,.43,s*.74)],.022,8),'vernice','#4d5450',1.,1.5); f=lambda u,v,s=s,x=x:(x+(u-.5)*.38,(.455+.030*(2*u-1)**2+.012*math.cos(v*6)) if v<.5 else .455+.030*(2*u-1)**2+.012+(v-.5)*.64,s*(.52+v*.72) if v<.5 else s*(.88+(v-.5)*.16)); A(fog(f,9,13,.010,70),'vernice','#a8481f',.6,1.2)
    def vass(x,z,r,k):
        m=lambda q:q.mv((x,.760,z),(0,r,0)); A([m(q) for q in [sca(.42,.008,.30,(0,.006,0),.003),*[sca(.42,.014,.010,(0,.012,s*.147),.003) for s in(-1,1)],*[sca(.010,.014,.30,(s*.207,.012,0),.003) for s in(-1,1)]]],'vernice','#7d8c86',.8,1.5); A(m(tor([(0,.004),(.060,.004),(.105,.022),(.108,.024),(.060,.010),(0,.009)],22,(-.06,.010,.0))),'vernice','#dcd8cb',.35,.8)
        if k: A(m(Me(*(lambda q:(q.v*V3(1,.5,1),q.t))(tor([(0,0),(.055,.0),(.045,.03),(.02,.05),(0,.055)],12)))).mv((0,.014,0)),'vernice','#8a5a2a',.9,0)
        A(m(tor([(0,.0),(.026,0),(.032,.085),(.030,.085),(.024,.006),(0,.006)],14,(.13,.010,-.07))),'vernice','#c9cfcb',.25,.3); A([m(sca(.016,.003,.17,(.10+i*.028,.013,.05),.001,(0,4*i,0))) for i in range(2)],AC)
    vass(-.33,.17,4,1); vass(.30,-.19,183,0); return A
@pezzo
def banco_mensa():
    """Linea di distribuzione lunga 3,6: vasche vuote, parafiato curvo, guida per i vassoi, scaldavivande spento. Fronte +Z."""
    A=Pezzo(fit=.45,raggi=32,R=.6); L=3.6; A(sca(L,.80,.72,(0,.46,0),.012),AC,'#c2c6c4',1.1,1.5); A([sca(L/4-.03,.60,.012,((i-1.5)*L/4,.46,.364),.004) for i in range(4)],AC,'#d0d3d1',1.,1.4); A(sca(L-.1,.06,.62,(0,.03,0),.004),'vernice',NE,1.4); A(telaio(L-.5,.50,[(-.0,-.02),(.0,.020),(.20,.020),(.20,-.02)]).mv((0,.865,0),(-90,0,0)),AC,'#cdd1cf',.9,1.5)
    for i in range(5):
        x=-1.24+i*.62; A(sca(.58,.006,.48,(x,.745,0),.002),AC,'#a9aca8',1.3); A([sca(.58,.13,.006,(x,.81,s*.245),.002) for s in(-1,1)]+[sca(.006,.13,.49,(x+s*.29,.81,0),.002) for s in(-1,1)],AC,'#b9bcb9',1.2)
    A(fog(lambda u,v:((u-.5)*(L-.5),.757+.014*math.sin(u*23)*math.sin(v*7),(v-.5)*.46),26,6),'vernice','#8d7a3c',.7,0); A([fil([(x,.88,-.10),(x,1.34,-.10),(x,1.38,.0),(x,1.34,.10)],.012,8) for x in(-1.55,0,1.55)],AC); A(fog(lambda u,v:((u-.5)*3.2,1.40-.26*v*v,-.06+.34*v),2,7,.005,70),'velo'); A(sca(3.2,.05,.20,(0,1.42,-.02),.01),AC,'#c2c6c4')
    A([fil([(-L/2,.84,.44+i*.085),(L/2,.84,.44+i*.085)],.012,8) for i in range(3)]+[fil([(x,.72,.36),(x,.82,.42),(x,.825,.63)],.010,6) for x in(-1.5,-.5,.5,1.5)],AC); A([cil(.10,.006,20,(1.50,.895+.007*i,-.16)) for i in range(9)],'vernice','#dedace',.4,.5); A(fil([(-1.24,.80,.05),(-1.30,.96,.10),(-1.36,1.10,.16)],.007,6),AC); return A
@pezzo
def dispensa_mensa():
    """Mobile basso della mensa: lavello, microonde, moka, scolapiatti, pensili. Largo 2,4, schiena a z=0."""
    A=Pezzo(fit=.40,raggi=34,R=.6); L=2.4; T='#a8b09a'; A(sca(L,.82,.56,(0,.45,.28),.006),'vernice',T,.9,1.4); A([sca(.575,.70,.016,((i-1.5)*.6,.47,.566),.004) for i in range(4)],'vernice','#b6bda8',.8,1.5); A([sca(.09,.014,.024,((i-1.5)*.6+.2*(1 if i%2 else -1),.76,.585),.004) for i in range(4)],AC); A(sca(L+.02,.035,.61,(0,.88,.305),.008),AC,'#cfd2d0',.9,1.5)
    A(sca(L,.58,.30,(0,1.80,.15),.006),'vernice',T,.9,1.4); A([sca(.575,.55,.016,((i-1.5)*.6,1.80,.307),.004) for i in(0,1,3)],'vernice','#b6bda8',.8,1.5); A(sca(.575,.55,.016,(.02+.58*.5*math.cos(1.2)+.01,1.80,.31+.27*math.sin(1.2)),.004,(0,-68,0)),'vernice','#b6bda8',.8,1.5)
    A(sca(.44,.012,.36,(-.75,.893,.30),.003),AC,'#8b8f8d',1.2); A(fil([(-.75,.90,.10),(-.75,1.14,.10),(-.75,1.18,.16),(-.75,1.14,.25)],.012,8),AC); A(sca(.50,.29,.34,(.20,1.045,.24),.012),'vernice','#d5d0bf',.7,1.3); A(sca(.33,.21,.008,(.13,1.05,.413),.006),'vernice','#101517',.2,0); A(sca(.10,.24,.006,(.38,1.045,.413),.002),'vernice','#2a2c2c',.8,0); A(st('orari',.07,.035,(.38,1.13,.418)),'stampe')
    A(tor([(.045,0),(.050,.01),(.036,.085),(.034,.092),(.046,.165),(.030,.178),(.006,.185),(.010,.20),(0,.205)],8,(.80,.898,.30)),AC,'#b9bcbc',.9); A(fil([(.845,1.05,.30),(.885,1.05,.30),(.885,.97,.30)],.008,6),'vernice',GO,1.); A([tor([(0,0),(.030,0),(.038,.075),(.035,.075),(.027,.006),(0,.006)],14,(x,.898,z)) for x,z in((1.0,.20),(1.06,.34),(.98,.42))],'vernice','#b8c4c0',.3,.4); return A
# ------------------------------------------------------------------ fossa del compattatore
@pezzo
def scala_marinara():
    """Scala a pioli alla parete con gabbia di protezione, alta 4,9. Schiena a z=0."""
    A=Pezzo(fit=.7,raggi=24,R=.5); H=4.9; A([sca(.05,H,.012,(s*.22,H/2,.17),.003) for s in(-1,1)],'vernice','#b98a1c',1.2,1.9); A([cil(.013,.44,8,(0,y,.17),(0,0,90)) for y in np.arange(.28,H,.28)],'zinco'); A([fil([(s*.22,y,0),(s*.22,y,.17)],.011,6) for s in(-1,1) for y in(.4,2.0,3.6,4.75)],'zinco')
    an=[(.35*math.sin(a),.35-.37*math.cos(a)+.17) for a in np.linspace(.68,2*math.pi-.68,15)]; A([fil([(x,y,z) for x,z in an],.010,5) for y in np.arange(2.3,H,.62)],'vernice','#b98a1c',1.2,1.7); A([sca(.030,2.65,.005,(an[i][0],3.55,an[i][1]),.001,(0,math.degrees(math.atan2(an[i][0],an[i][1]-.52)),0)) for i in(1,4,7,10,13)],'vernice','#b98a1c',1.2,1.7); return A
@pezzo
def botola():
    """Botola aperta nel pavimento: telaio, coperchio bugnato ribaltato, corrimano, i primi pioli che scendono nel nero."""
    A=Pezzo(False,fit=.4,raggi=30,R=.5); A(sca(.86,.004,.86,(0,.005,0),0),'vernice','#050606',1.9,0,0); A(telaio(.84,.84,[(0,-.0),(.0,.03),(.07,.03),(.085,0)]).mv((0,.0,0),(-90,0,0)),'vernice','#b98a1c',1.2,1.9); A([sca(.84,.012,.84,(0,.45,-.50),.003,(78,0,0))],'zinco','#aab0ae',1.1,1.5); A([sca(.06,.004,.018,(-.34+.085*i,.45+(j-4)*.088*math.sin(math.radians(78)),-.492-(j-4)*.088*math.cos(math.radians(78))),0,(78,0,45 if (i+j)%2 else -45)) for i in range(9) for j in range(9)],'zinco','#c5cac8',.9,0,occ=False)
    A([fil([(s*.50,.02,.44),(s*.50,.98,.44),(s*.50,1.05,.36),(s*.50,1.05,-.34),(s*.50,.98,-.42),(s*.50,.02,-.42)],.020,8) for s in(-1,1)]+[fil([(s*.50,.55,.44),(s*.50,.55,-.42)],.014,6) for s in(-1,1)],'vernice','#b98a1c',1.2,1.8); A([cil(.012,.44,8,(0,.012,z),(0,0,90)) for z in(-.30,-.38)],'zinco'); return A
@pezzo
def pressa_camera():
    """Camera del compattatore, 4 x 3 m su x e z, alta 3,2: pareti di lamiera nervata, guide, martinetti, bocca aperta verso +Z."""
    A=Pezzo(fit=.55,raggi=30,R=.8); T='#4f6a5c'; W,H,D=4.0,3.0,3.0
    for s in(-1,1): A(sca(.14,H,D,(s*(W/2+.07),H/2,0),.012),'vernice',T,1.1,1.8,1.6); A([sca(.10,H-.1,.14,(s*(W/2+.19),H/2,z),.010) for z in np.linspace(-D/2+.1,D/2-.1,5)],'vernice','#435a4e',1.1,1.9,1.5); A(sca(.05,.16,D-.1,(s*(W/2-.02),.55,0),.01),'zinco','#b8bcb8',1.,1.8); A([sca(.24,H+.1,.20,(s*(W/2+.12),H/2+.05,D/2-.02),.015)],'vernice','#b98a1c',1.1,2.); A([sca(.012,.30,.205,(s*(W/2-.004),.35+i*.62,D/2-.02),.002,(22,0,0)) for i in range(5)],'vernice',GO,1.2,.6,occ=False)
    A(sca(W+.3,H,.14,(0,H/2,-D/2-.07),.012),'vernice','#435a4e',1.1,1.8,1.6); A(sca(W+.5,.34,.26,(0,H+.20,D/2-.02),.02),'vernice','#b98a1c',1.1,2.); A([sca(.26,.345,.006,(x,H+.20,D/2+.112),0,(0,0,-28)) for x in np.arange(-1.9,2.0,.55)],'vernice',GO,1.2,.5,occ=False); A(sca(W,.03,D,(0,.015,0),.004),'zinco','#8f938f',1.2,1.6,2.); return A
@pezzo
def pressa_piatto():
    """Piatto mobile del compattatore: 3,9 x 2,3, faccia a denti verso +Z, due steli lucidi dietro."""
    A=Pezzo(False,fit=.5,raggi=28,R=.5); A(sca(3.88,2.30,.18,(0,1.20,0),.02),'vernice','#6d7471',1.,2.,1.8); A([est([(-.05,0),(.05,0),(0,.085)],3.7,(0,.30+i*.30,.09),(0,90,0)).mv((0,0,0)) for i in range(0)] or [sca(3.70,.10,.07,(0,.28+i*.30,.115),.02) for i in range(7)],'zinco','#a9aca8',1.,2.,1.8); A([cil(.085,2.6,20,(s*1.15,1.2,-1.38),(90,0,0)) for s in(-1,1)],AC,'#dfe3e3',.35,.2); A([cil(.16,.10,20,(s*1.15,1.2,-.13),(90,0,0)) for s in(-1,1)],'vernice','#b98a1c',1.1,1.8); return A
def _sacco(g,c,r,t=.72):
    """Sacco nero annodato: gonfio, con pieghe verticali che salgono al nodo."""
    nu,nv=18,10; f=g.uniform(0,6,4); k=int(g.randint(7,11))
    def p(u,v):
        a=2*math.pi*u; h=v; q=math.sin(math.pi*min(1,h*1.02)**.72)**.62 if h<.90 else .16+.10*(h-.90)*10; q*=1+.10*math.sin(k*a+f[0]+2*h)*h+.06*math.sin(3*a+f[1]); y=(h**1.1)*t*(1+.06*math.sin(2*a+f[2])); return (c[0]+r*q*math.cos(a),c[1]+y*r*1.9,c[2]+r*q*math.sin(a))
    return fog(p,nu+1,nv,0,70)
@pezzo
def cumulo():
    """Mucchio di sacchi, cartoni sfondati e cassette: largo 2,4, alto 1,2. Contro un muro: schiena a z=-0,8."""
    A=Pezzo(fit=.45,raggi=32,R=.55); g=np.random.RandomState(4); L=[(-.85,0,-.35,.34),(-.25,0,-.45,.40),(.45,0,-.38,.37),(.98,0,-.25,.30),(-.55,0,.22,.32),(.12,0,.25,.36),(.75,0,.28,.30),(-.50,.42,-.42,.36),(.15,.50,-.40,.38),(.72,.42,-.30,.31),(-.12,.90,-.42,.30)]
    for i,(x,y,z,r) in enumerate(L): A(_sacco(g,(x,y,z),r),'vernice',['#17191b','#1d1f22','#22282a','#2c3a34'][i%4],.42,.15,1.2)
    for x,y,z,r,w,h,d in((-1.05,.20,.28,(18,30,62),.5,.34,.02),(.40,.55,.12,(-52,12,8),.55,.02,.42),(1.05,.12,.42,(8,-20,14),.42,.24,.3)): A(sca(w,h,d,(x,y,z),.006,r),'cartone','#b89a70',1.1,1.3,1.4)
    A(fog(lambda u,v:((u-.5)*2.7,.03+.10*math.exp(-((v-.4)*3)**2)*(1+.5*math.sin(u*25)*math.sin(v*14)),-.8+1.75*v),30,14),'vernice','#2a251d',1.5,0,1.6); m=[cil(.033,.115,12,(x,y,z),r,.003) for x,y,z,r in((-.15,.12,.72,(80,20,0)),(.55,.10,.78,(70,80,30)),(-.72,.10,.70,(88,-40,10)))]; A(m,'zinco','#b9a890',1.2,1.); return A
@pezzo
def cassonetto():
    """Cassonetto da 1100 litri col coperchio curvo alzato a meta', quattro ruote, pedale."""
    A=Pezzo(fit=.45,raggi=32,R=.6); T='#3b5a48'; W,D=1.37,1.07; vs=un([sca(W*.92,.05,D*.84,(0,.22,0),.02)]); A(vs,'vernice','#2f4a3b',1.2,1.5)
    def lato(a,b): return fog(lambda u,v:(a[0]+(b[0]-a[0])*u+(a[0]*0) ,0,0),2,2)
    p=lambda s,q,y:(s*W/2*(.90+.10*(y-.2)/.95),y,q*D/2*(.84+.16*(y-.2)/.95)); K=[(-1,1),(1,1),(1,-1),(-1,-1)]
    for i in range(4):
        a,b=K[i],K[(i+1)%4]; A(fog(lambda u,v,a=a,b=b:tuple(V3(*p(*a,.2+.95*v))*(1-u)+V3(*p(*b,.2+.95*v))*u),9,5,-.03,60),'vernice',T,1.1,1.5,1.5); q=V3(*p(*a,.68)); A(fil([p(*a,.22),p(*a,1.14)],.035,6),'vernice',T,1.1,1.8)
    A(telaio(W,D,[(0,-.03),(.05,-.03),(.06,0),(.05,.03),(0,.03)]).mv((0,1.16,0),(-90,0,0)),'vernice','#2f4a3b',1.,1.8); A(fog(lambda u,v:((u-.5)*(W+.06),1.20+.62*math.sin(v*1.35)+.02,-.52+.40*v+.0*u),9,9,.02,70),'vernice','#35523f',1.1,1.3); A([cil(.10,.045,16,(s*.52,.10,z),(0,0,90)) for s in(-1,1) for z in(-.36,.36)],'vernice',GO,1.5,.5); A([sca(.06,.10,.10,(s*.52,.19,z),.01) for s in(-1,1) for z in(-.36,.36)]+[fil([(-W/2-.03,1.0,z),(-W/2-.10,1.0,z),(W/2+.10,1.0,z),(W/2+.03,1.0,z)][:2],.018,6) for z in(-.3,.3)],'zinco')
    g=np.random.RandomState(9); [A(_sacco(g,(x,.66,z),r),'vernice',t,.42,.1,1.) for x,z,r,t in((-.28,-.05,.34,'#1a1c1e'),(.30,.08,.36,'#23302a'))]; return A
# ------------------------------------------------------------------ tetto
@pezzo
def parapetto():
    """Parapetto pieno lungo 2,4 e alto 1,05: risvolto di guaina, copertina in lamiera coi giunti. Schiena a z=0."""
    A=Pezzo(fit=.6,raggi=24,R=.5,fila=(0,2.4)); A(sca(2.4,1.0,.20,(0,.5,.10),.004),'cemento','#b9b4a6',1.1,1.3,1.5); A(est([(.20,0),(.34,0),(.22,.12),(.212,.30),(.20,.30)],2.4,(0,0,0),(0,-90,0)).mv(k=(1,1,1)),'vernice','#2c2e2f',1.7,.4,1.5); A(sca(2.39,.035,.30,(0,1.03,.10),.006),'zinco','#b9bebc',1.,1.7); A(sca(.07,.040,.31,(1.16,1.032,.10),.006),'zinco','#a9aeac',1.,1.7); return A
@pezzo
def uta():
    """Unita' di trattamento aria da tetto: pannelli, portelli, due ventole, serranda, canale che scende. 3 x 1,6 x 1,7."""
    A=Pezzo(fit=.5,raggi=32,R=.7); T='#9aa39f'; A(sca(3.0,1.45,1.6,(0,.92,0),.02),'vernice',T,1.,1.6,1.5); A([sca(3.1,.10,.10,(0,.08,z),.01) for z in(-.6,.6)]+[sca(.10,.16,1.5,(x,.10,0),.01) for x in(-1.3,0,1.3)],'zinco'); A([sca(.94,1.22,.02,(x,.92,.805),.008) for x in(-.98,0,.98)],'vernice','#a6afab',.9,1.7,1.4); A([sca(.03,.14,.04,(x+.38,.92,.835),.008) for x in(-.98,0,.98)],'vernice',GO,1.); A([bul((x+a*.43,.92+b*.57,.818),.009,.008,(90,0,0)) for x in(-.98,0,.98) for a in(-1,1) for b in(-1,1)],'zinco',occ=False)
    for x in(-.7,.7): A(tor([(.47,0),(.50,0),(.48,.20),(.46,.20),(.45,.02)],28,(x,1.645,0)),'vernice','#7d8683',1.,1.7); A(cil(.45,.01,24,(x,1.66,0)),'vernice','#0d1011',1.5,0,occ=False); A([sca(.40,.008,.13,(x+.22*math.cos(a),1.74,.22*math.sin(a)),.002,(16,-math.degrees(a),0)) for a in np.arange(5)*2*math.pi/5],'vernice','#4d5553',1.); A(cil(.07,.10,14,(x,1.74,0)),'vernice','#3a4240',1.); A([fil([(x+r*math.cos(a),1.855,r*math.sin(a)) for a in np.linspace(0,2*np.pi,22,endpoint=False)],.005,4,True) for r in(.12,.22,.32,.42)]+[fil([(x-.47*math.cos(a),1.855,-.47*math.sin(a)),(x+.47*math.cos(a),1.855,.47*math.sin(a))],.006,4) for a in(0,1.05,2.09)],'zinco')
    A([sca(.02,.055,1.2,(1.515,.45+i*.10,0),.004,(0,0,35)) for i in range(10)],'vernice','#7d8683',1.,1.5); A([sca(.70,.60,.60,(-1.85,.95,0),.012),sca(.60,.95,.60,(-1.95,.47,0),.012)],'zinco','#b9bebc',1.,1.5); A(sca(.04,.72,.72,(-1.53,.95,0),.006),'zinco'); return A
@pezzo
def lucernario():
    """Lucernario a cupola, 1,6 x 1,6: sotto c'e' il negozio acceso."""
    A=Pezzo(fit=.45,raggi=28,R=.5); A([sca(1.72,.34,.08,(0,.17,s*.82),.008) for s in(-1,1)]+[sca(.08,.34,1.72,(s*.82,.17,0),.008) for s in(-1,1)],'vernice','#3a3d3d',1.5,.8,1.5); A(telaio(1.56,1.56,[(0,0),(0,.05),(.12,.05),(.14,-.04)]).mv((0,.35,0),(-90,0,0)),'zinco','#b9bebc',1.,1.6); A(sca(1.5,.02,1.5,(0,.20,0),0),'luce','#8a6a3a'); A(fog(lambda u,v:((u-.5)*1.6,.38+.30*(math.sin(math.pi*u)*math.sin(math.pi*v))**.5,(v-.5)*1.6),15,15,0,80),'velo'); return A
SCH={'E':[[(.9,1.9),(.12,1.9),(.12,.1),(.9,.1)],[(.12,1.0),(.78,1.0)]],'T':[[(0,1.9),(1.1,1.9)],[(.55,1.9),(.55,.1)]],'R':[[(.12,.1),(.12,1.9),(.62,1.9),(.84,1.80),(.95,1.60),(.95,1.36),(.84,1.14),(.62,1.03),(.12,1.03)],[(.55,1.03),(.98,.1)]],'N':[[(.12,.1),(.12,1.9),(.98,.1),(.98,1.9)]],'A':[[(0,.1),(.53,1.9),(1.06,.1)],[(.20,.72),(.86,.72)]]}
def _lettera(c,acceso=True):
    """Lettera scatolata alta 2 m coi tubi al neon davanti; origine in basso al centro, fronte +Z."""
    A=Pezzo(False,fit=.45,raggi=26,R=.5); w=.28; xm=.53
    for P in SCH[c]:
        P=[V3(x-xm,y,0) for x,y in P]
        u=[(b-a)/np.linalg.norm(b-a) for a,b in zip(P[:-1],P[1:])]; gi=lambda i:.5*math.tan(min(math.pi/4,math.acos(max(-1,min(1,u[i-1]@u[i])))/2)) if 0<i<len(u) else .48   # quanto si allunga il tratto per chiudere lo spigolo
        for i,(a,b) in enumerate(zip(P[:-1],P[1:])):
            e0,e1=gi(i)*w,gi(i+1)*w; l=np.linalg.norm(b-a)+e0+e1; c=(a+b)/2+u[i]*(e1-e0)/2; g=math.degrees(math.atan2(u[i][1],u[i][0])); A(sca(l,w,.24,tuple(c),.012,(0,0,g)),'vernice','#7d1a14',.8,1.9,1.6); A(sca(l-w*.16,w*.80,.02,tuple(c+V3(0,0,.113)),.004,(0,0,g)),'vernice','#d5c8a8',.6,1.2,1.4)
        for o in(-.055,.055):
            n=[]; 
            for i in range(len(P)): t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]); t/=np.linalg.norm(t); n.append(V3(-t[1],t[0],0))
            A(fil([p+q*o+V3(0,0,.155) for p,q in zip(P,n)],.015,6),'rossa' if acceso else 'vernice','#ffffff' if acceso else '#8d7a70',.4,0)
    A([sca(.05,.05,.30,(x,y,-.26),.006) for x in(-.3,.3) for y in(.25,1.75)],'zinco'); return A
for _c in 'ETRNA': N['neon_'+_c.lower()]=(lambda c=_c:_lettera(c))
N['neon_spenta']=lambda:_lettera('N',False)
@pezzo
def traliccio():
    """Struttura dell'insegna: campata da 2,2 m alta 3,4, correnti, diagonali, zavorre di cemento, canalina dei cavi. Le lettere stanno davanti, a z=0,45."""
    A=Pezzo(fit=.7,raggi=24,R=.5,fila=(0,2.2)); T='#5d6562'
    for z in(0,-1.1): A([asta((s*1.1,0,z),(s*1.1,3.4 if z==0 else .3,z),.07) for s in(-1,1)],'vernice',T,1.2,1.8)
    A([asta((-1.1,y,0),(1.1,y,0),.06) for y in(.55,1.25,2.75,3.38)]+[asta((-1.1,.55,0),(1.1,1.25,0),.04),asta((1.1,.55,0),(-1.1,1.25,0),.04)]+[asta((s*1.1,2.9,0),(s*1.1,.2,-1.1),.05) for s in(-1,1)]+[asta((s*1.1,.10,0),(s*1.1,.10,-1.1),.05) for s in(-1,1)],'vernice',T,1.2,1.8); A([sca(.50,.22,.50,(s*1.1,.11,z),.02) for s in(-1,1) for z in(0,-1.1)],'cemento','#b5b0a4',1.,1.8); A(sca(2.2,.08,.10,(0,1.36,-.07),.006),'zinco'); A([fil([(x,1.34,-.05),(x+.1,1.15,.02),(x+.05,1.45,.16)],.010,5) for x in(-.6,.5)],'vernice',GO,1.4,0); return A
@pezzo
def sdraio():
    """Sdraio di tela a righe con tre sigarette spente accanto, in un barattolo. Fronte +Z."""
    A=Pezzo(fit=.35,raggi=32,R=.5); A([fil([(s*.28,.02,.55),(s*.28,.95,-.48)],.016,6) for s in(-1,1)]+[fil([(s*.25,.02,-.42),(s*.25,.48,.40)],.016,6) for s in(-1,1)]+[fil([(-.28,.95,-.48),(.28,.95,-.48)],.016,8),fil([(-.25,.48,.40),(.25,.48,.40)],.016,8),fil([(-.28,.05,.52),(.28,.05,.52)],.014,6),fil([(-.25,.05,-.39),(.25,.05,-.39)],.014,6)],'legno','#b89468',1.1,1.8)
    f=lambda a,b:lambda u,v:(a+(b-a)*u,.95+(.48-.95)*v-.30*math.sin(math.pi*v)**1.2*(1-.06*math.cos((a+(b-a)*u)*5)),-.48+.88*v); n=7
    for i in range(n): A(fog(f(-.235+.47*i/n,-.235+.47*(i+1)/n),3,18,.003,70),'tessuto','#2f5a6a' if i%2 else '#d8ceb2',1.2,.4,.8)
    A(tor([(0,0),(.05,0),(.05,.11),(.046,.11),(.046,.03),(0,.03)],16,(.48,0,.1)),'zinco','#c9b08a',1.,1.4); A([fil([(.48+.02*a,.05,.1),(.48+.045*a,.135,.1+.03*a)],.0045,6) for a in(-1,.3,1)],'vernice','#d9c7a8',1.2,0); return A
@pezzo
def ombrellone():
    """Ombrellone da spiaggia stinto, mezzo chiuso dal vento, piantato in un secchio di cemento."""
    A=Pezzo(fit=.4,raggi=30,R=.6); A(tor([(0,0),(.17,0),(.20,.28),(.18,.28),(.17,.24),(0,.24)],18),'vernice','#3a6a8a',.9,1.5); A(cil(.018,2.25,10,(0,1.2,0),(0,0,-3)),AC); g=8
    for i in range(g):
        a0,a1=2*math.pi*i/g,2*math.pi*(i+1)/g; A(fog(lambda u,v,a0=a0,a1=a1:(.055+.98*v*math.cos(a0+(a1-a0)*u)*(1-.05*math.sin(math.pi*u)),2.28-.42*v**1.5-.05*math.sin(math.pi*u)*v,.98*v*math.sin(a0+(a1-a0)*u)*(1-.05*math.sin(math.pi*u))),6,8,.004,70),'tessuto',['#a8382a','#d9cfb4'][i%2],1.2,.5,1.); A(fil([(.055+.98*v*math.cos(a0),2.262-.42*v**1.5,.98*v*math.sin(a0)) for v in np.linspace(.03,1.02,7)],.005,4),AC)
    return A
@pezzo
def comignolo():
    """Torrino d'aspirazione eolico su basamento."""
    A=Pezzo(fit=.45,raggi=28,R=.5); A(sca(.60,.32,.60,(0,.16,0),.01),'vernice','#33363a',1.5,.8,1.5); A(tor([(.19,.32),(.19,.72),(.22,.74)],20),'zinco'); A([fog(lambda u,v,a=a:((.19+.13*math.sin(math.pi*v))*math.cos(a+u*.34),.74+.36*v,(.19+.13*math.sin(math.pi*v))*math.sin(a+u*.34)),3,8,.002,60) for a in np.arange(16)*2*math.pi/16],'zinco','#c5cac8',.9,1.); A(tor([(.19,1.10),(.12,1.15),(0,1.16)],20),'zinco'); return A
def registra(D): D.update(N)
