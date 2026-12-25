"""Casse e reparto freschi. Misure da schede dei produttori: banco cassa Wanzl/Meinex (nastro 440 mm a quota 910, vano scanner 410x300),
banco salumi a vetro curvo 2960x900x1262, murali Carrier alti 2040. Origine a terra al centro, fronte +Z, salvo dove scritto."""
from modulo import *
import merce as K
from negozio import BL,NE,GO,RO,GI,GR,CR,bul,mensola,prezzi
N={}
def pezzo(f): N[f.__name__]=f; return f
AC='acciaio'
def gommino(c,r=.02,h=.03): return cil(r,h,10,c)
# ---------------------------------------------------------------- casse
@pezzo
def cassa_banco():
    """Banco cassa lungo 3,9 m lungo Z: il cliente cammina a +X, la cassiera siede a -X; la merce scorre da +Z a -Z."""
    A=Pezzo(fit=.6,raggi=34,R=.7); y=.91
    A(sca(.70,.72,1.95,(.0,.48,.95),.008),'vernice',BL,1.,1.5); A(sca(.62,.12,1.90,(0,.06,.95),.004),'vernice',NE,1.3); A(sca(.42,.72,.95,(.14,.48,-.50),.008),'vernice',BL,1.,1.4); A(sca(.36,.12,.93,(.14,.06,-.50),.004),'vernice',NE,1.3)
    A(sca(.86,.72,.98,(.0,.48,-1.45),.008),'vernice',BL,1.,1.5); A(sca(.80,.12,.94,(.0,.06,-1.45),.004),'vernice',NE,1.3); A([sca(.012,.10,1.95,(.356,.70,.95),.003),sca(.012,.10,.95,(.356,.70,-.50),.003),sca(.012,.10,.98,(.436,.70,-1.45),.003)],'vernice',RO,.8)
    A([est([(.35,.80),(.375,.80),(.385,.83),(.385,.93),(.372,.945),(.30,.945),(.29,.93),(.35,.90)],1.97,(0,0,.95),(0,0,0),.003),est([(.35,.80),(.375,.80),(.385,.83),(.385,.93),(.372,.945),(.30,.945),(.29,.93),(.35,.90)][::-1],1.97,(0,0,0),(0,0,0),.003).mv((0,0,.95),(0,0,0),(-1,1,1))],AC,'#dfe3e3')      # sponde del nastro
    pr=[(z,y+.004) for z in np.linspace(.03,1.87,9)]; P=[(1.90+.03*math.sin(a),y-.026+.03*math.cos(a)) for a in np.linspace(0,np.pi,6)]+[(-.0+.03*math.sin(a),y-.026+.03*math.cos(a)) for a in np.linspace(np.pi,2*np.pi,6)]
    A(est([(q[0],q[1]) for q in P][::-1],.575,(0,0,0),(0,-90,0)).mv((0,0,0),(0,0,0)),'vernice','#202224',1.6); A([sca(.572,.0012,.006,(0,y+.0045,z),0) for z in np.linspace(.2,1.75,4)],'vernice','#0f1011',1.8)
    A(sca(.60,.028,.50,(.05,y-.004,-.28),.004),AC,'#d6dada'); A(sca(.40,.006,.30,(.05,y+.011,-.26),.002),'vernice','#101214',.15,0,0); A(st('scanner',.20,.15,(.05,y+.0145,-.26),(-90,90,0)),'stampe'); A([sca(.012,.004,.34,(.05+s*.20,y+.011,-.26),.001) for s in(-1,1)],'vernice',GO)
    A(fog(lambda u,v:(-.40+.82*u,y-.01-.10*v-.02*math.sin(math.pi*u),-.56-1.32*v),7,9,.012),AC,'#cfd4d4'); A([sca(.02,.16,1.40,(-.41,y-.03,-1.24),.004,(4.3,0,0)),sca(.02,.16,1.40,(.43,y-.03,-1.24),.004,(4.3,0,0)),sca(.86,.17,.02,(0,y-.09,-1.93),.004)],AC,'#dfe3e3'); A(sca(.014,.10,.95,(.03,y+.0,-1.18),.004,(4.3,16,0)),'vernice',RO,.8)
    A(sca(.05,.05,2.9,(.46,.30,.30),.012),'vernice',NE,1.4); A([sca(.06,.05,.05,(.42,.30,z),.004) for z in(-.9,.3,1.5)],'zinco')
    # postazione: cassetto, tastiera, schermo, stampante, terminale carte
    A(sca(.42,.12,.44,(-.40,.80,-.36),.006),'vernice',NE); A(sca(.40,.10,.012,(-.40,.80,-.134),.003),'vernice','#3b3e42'); A(cil(.010,.006,10,(-.28,.80,-.126),(90,0,0)),AC); A(sca(.44,.022,.46,(-.40,.872,-.36),.004),'vernice',CR); A(sca(.34,.026,.18,(-.42,.898,-.30),.006,(0,-90,4)),'vernice','#33363a'); A(st('tasti',.32,.16,(-.4205,.913,-.30),(-90,-90,0)),'stampe')
    A([fil([(-.26,.88,-.62),(-.26,1.38,-.62)],.017,10),cil(.05,.014,14,(-.26,.89,-.62))],'zinco'); A(sca(.36,.28,.035,(-.27,1.42,-.60),.010,(-8,-62,0)),'vernice',GO,1.2); A(st('schermo',.32,.23,(-.27-.0185*math.sin(math.radians(62)),1.422,-.60+.0185*math.cos(math.radians(62))),(-8,-62,0)),'led'); A(sca(.22,.09,.035,(-.24,1.68,-.61),.006,(0,118,0)),'vernice',GO)
    A(sca(.15,.13,.19,(-.12,.975,-.64),.014),'vernice','#d6d3c8'); A(sca(.10,.004,.02,(-.12,1.041,-.60),.001),'vernice',GO); A(fog(lambda u,v:(-.16+.08*u,1.04+.12*v-.05*v*v,-.60+.02*v+.05*v*v),2,6,.0004),'vernice','#f2f0e6')
    A([fil([(.30,.93,-.56),(.30,1.06,-.56),(.33,1.13,-.54)],.013,8),cil(.04,.012,12,(.30,.93,-.56))],GR and 'vernice',GO); A(sca(.085,.17,.03,(.35,1.17,-.53),.010,(-38,70,0)),'vernice','#2e3338'); A(st('pulsanti',.062,.11,(.3615,1.178,-.5255),(-38,70,0)),'stampe'); A(fil([(.33,1.10,-.55),(.29,1.0,-.60),(.20,.93,-.62)],.004,4),'vernice',GO)
    A(sca(.008,.62,1.0,(.40,1.28,-.30),.002),'plastica','#000000'); A([sca(.02,.66,.02,(.40,1.26,z),.003) for z in(-.80,.20)],AC)
    g=np.random.RandomState(4); A([est([(-.018,0),(.018,0),(0,.034)],.36,(.0+g.normal(0,.02),y+.006,z),(0,90+a,0),.002) for z,a in((.55,4),(1.15,-7))],'vernice',RO,.7); A(st('cassa',.0001,.0001,(0,-1,0)),'stampe') if 0 else None
    A([fil([(-.10+.02*k,.60,-1.965),(-.10+.02*k,.52,-2.02),(-.02+.02*k,.50,-2.02)],.003,4) for k in range(3)],'zinco'); A(fog(lambda u,v:(-.16+.30*u,.55-.34*v,-1.975-.02*math.sin(u*9+v*3)-.03*v),8,6,.002),'vernice','#dfe3da',.7); return A
@pezzo
def cassa_sedia():
    """Seggiola girevole della cassiera, imbottitura spaccata."""
    A=Pezzo(fit=9,raggi=26); a=np.arange(5)*2*np.pi/5
    A([fil([(0,.12,0),(.14*math.cos(q),.105,.14*math.sin(q)),(.27*math.cos(q),.065,.27*math.sin(q))],[.022,.018,.013],6) for q in a],'vernice',GO); A([cil(.026,.022,12,(.27*math.cos(q),.027,.27*math.sin(q)),(0,0,90)).mv((0,0,0)) for q in a],'vernice','#2a2a2c',1.4); A([cil(.028,.22,12,(0,.23,0)),cil(.016,.20,12,(0,.42,0))],AC); a=np.linspace(0,2*np.pi,22,endpoint=False); A(fil([(.19*math.cos(q),.24,.19*math.sin(q)) for q in a],.011,6,True),AC); A([fil([(0,.23,0),(.19*math.cos(q),.24,.19*math.sin(q))],.008,5) for q in(0,2.09,4.19)],AC)
    A(tor([(0,.515),(.19,.515),(.215,.53),(.225,.555),(.215,.585),(.17,.60),(0,.592)],20),'vernice','#34506a',1.5); A(sca(.05,.34,.012,(0,.70,-.215),.004,(-8,0,0)),'zinco'); A(fog(lambda u,v:((u-.5)*.36*(1-.12*v*v),.74+.24*v,-.225-.045*math.cos((u-.5)*2.6)+.02*(1-abs(2*v-1))),9,7,.035,80),'vernice','#34506a',1.5); return A
@pezzo
def cassa_palo():
    """Palo col cassonetto numerato: il numero lo mette il gioco (55x55 a y=2,45)."""
    A=Pezzo(fit=.8); A([cil(.10,.014,18,(0,.007,0)),fil([(0,.01,0),(0,2.16,0)],.024,12)],AC); A(sca(.62,.62,.14,(0,2.45,0),.016),'vernice',BL); A([sca(.63,.63,.012,(0,2.45,s*.072),.004) for s in(-1,1)],'zinco'); A(sca(.36,.12,.018,(0,1.85,.03),.004),'vernice',GO); return A
@pezzo
def chicche():
    """Espositore d'impulso davanti alla cassa: tre ripiani di dolciumi, 62x35x105."""
    A=Pezzo(fit=.6,raggi=30,R=.4); A([sca(.02,1.05,.34,(s*.31,.525,0),.004) for s in(-1,1)]+[sca(.62,1.0,.012,(0,.52,-.16),.002),sca(.62,.10,.32,(0,.05,0),.004)],'vernice',RO,.9); o=K.Q(); g=np.random.RandomState(9)
    for k,(y,n,f) in enumerate(((.18,'caramelle','busta'),(.46,'dado','conf'),(.74,'gocciole','busta'))):
        A(sca(.60,.012,.30,(0,y,0),.002,(12,0,0)),'vernice',CR); A(sca(.60,.045,.008,(0,y-.01,.152),.002),'vernice',CR)
        for i in range(6 if f=='conf' else 5):
            for q in range(2):
                for m,t in K.FORME[f](n,.095 if f=='conf' else .11,.10 if f=='conf' else .16,.05,0 if q==0 else 1,g): o.add(m.mv((-.25+i*(.10 if f=='conf' else .122),y+.012+q*.012,.09-q*.075),(-8,g.normal(0,4),0)),t)
    o.metti(A); A(st('offerta',.50,.16,(0,1.13,-.14),(-6,0,0)),'stampe'); A(sca(.62,.20,.010,(0,1.13,-.148),.002,(-6,0,0)),'vernice',RO); return A
@pezzo
def varco():
    """Antitaccheggio: pannello a pavimento 40x150."""
    A=Pezzo(fit=.6); A(est([(-.20,0),(.20,0),(.20,1.40),(.13,1.50),(-.13,1.50),(-.20,1.40)],.035,(0,0,0),(0,90,0),.010),'vernice',BL,.8,1.4); A(sca(.05,.10,.44,(0,.05,0),.008),'vernice',NE,1.3); A([sca(.004,.9,.012,(s*.019,.75,z),.001) for s in(-1,1) for z in(-.10,0,.10)],'vernice','#8b9094'); A(cil(.018,.008,12,(.02,1.42,0),(0,0,90)),'rossa'); return A
@pezzo
def ringhiera():
    """Ringhiera cromata da corsia cassa, 1,8 m lungo Z, con due montanti e corrimano consumato."""
    A=Pezzo(fit=.9); A([fil([(0,0,z),(0,.90,z)],.021,12) for z in(-.8,.8)]+[fil([(0,.60,-.9),(0,.60,.9)],.014,10),fil([(0,.60,-.9),(0,.75,-.98),(0,.90,-.9),(0,.90,.9),(0,.75,.98),(0,.60,.9)],.021,12)],AC); A([cil(.06,.012,16,(0,.006,z)) for z in(-.8,.8)],'zinco'); return A
@pezzo
def cancelletto():
    """Cancelletto a spinta con cartello di divieto: 90 cm."""
    A=Pezzo(fit=.9); A([fil([(-.45,0,0),(-.45,1.0,0)],.035,14),cil(.08,.014,18,(-.45,.007,0)),fil([(-.42,.90,0),(.30,.90,0),(.38,.85,0),(.40,.76,0),(.38,.42,0),(.30,.36,0),(-.42,.36,0)],.016,10),fil([(-.42,.63,0),(.40,.63,0)],.012,8)],AC); A(cil(.16,.012,24,(-.02,.63,.02),(90,0,0)),'vernice',RO); A(sca(.22,.05,.004,(-.02,.63,.029),.001),'vernice','#f0eee6'); return A
@pezzo
def saracinesca():
    """Serranda avvolgibile, modulo largo 1,2 m, alto 3,2: stecche bombate, ultima con paracolpo e maniglia."""
    A=Pezzo(False,fit=9,raggi=18,R=.15); g=np.random.RandomState(5); L=[]
    for i in range(33):
        y=.10+i*.094; b=.010*g.random()*(i<12); pr=[(-.006,0),(.0,.010),(.016+b,.030),(.018+b,.060),(.006,.084),(-.006,.092)]; a=np.array([[x,y+q,z] for x in(-.6,.6) for z,q in pr]); k=len(pr); t=[]
        for j in range(k-1): t+=[[j,k+j,k+j+1],[j,k+j+1,j+1]]
        L.append(Me(a,t,ang=50)); q=a.copy(); q[:,2]=-q[:,2]-.004; L.append(Me(q,[[c[0],c[2],c[1]] for c in t],ang=50))
    A(L,'zinco','#9aa2a2'); A(sca(1.2,.10,.05,(0,.05,0),.008),'vernice',NE,1.3); A(sca(1.2,.02,.055,(0,.012,0),.006),'vernice',GO,1.6); A([fil([(s*.12,.05,.026),(s*.12,.05,.07),(0,.05,.07)],.008,6) for s in(-1,1)],AC); return A
@pezzo
def cassonetto_serranda():
    """Cassonetto e architrave della serranda, modulo 1,2 m: y=0 filo inferiore."""
    A=Pezzo(False,fit=.8); A(est([(-.22,0),(.22,0),(.24,.05),(.24,.40),(.16,.46),(-.22,.46)],1.2,(0,0,0),(0,-90,0),.006),'vernice','#7a817f',1.,1.5); A([sca(.02,.47,.47,(x,.23,0),.003) for x in(-.59,)],'zinco'); return A
@pezzo
def palline():
    """Tre distributori di palline a gettone su palo."""
    A=Pezzo(fit=9,raggi=26); A([cil(.20,.03,20,(0,.015,0)),cil(.03,.72,12,(0,.38,0))],'vernice',NE); A(sca(.78,.03,.10,(0,.74,0),.006),'zinco'); g=np.random.RandomState(3)
    for i,(x,c) in enumerate(((-.26,RO),(0,'#d8a520'),(.26,'#2c5a8a'))):
        A(sca(.20,.24,.20,(x,.875,0),.014),'vernice',c,.7,1.5); A(sca(.06,.05,.03,(x,.80,.105),.006),'zinco'); A([cil(.030,.018,16,(x,.90,.108),(90,0,0)),sca(.05,.012,.012,(x,.90,.122),.003,(0,0,20*i))],AC); A(tor([(.085,0),(.095,.03),(.098,.09),(.095,.18),(.085,.21)],16,(x,.995,0)),'plastica','#000000'); A(tor([(0,.26),(.05,.255),(.095,.235),(.100,.21),(.092,.205)][::-1],16,(x,.995,0)),'vernice',c,.7)
        P=[]
        for _ in range(26): q=g.uniform(0,6.28); r=.066*math.sqrt(g.rand()); P.append(tor([(.018,0),(.012,.013),(0,.018)],5,(x+r*math.cos(q),1.02+g.uniform(0,.07),r*math.sin(q))))
        for k,t in enumerate(('#d8342a','#f0c52c','#3a8ad0','#5ab04a')): A(P[k::4],'vernice',t,.5,0)
    return A
@pezzo
def cavallino():
    """Giostrina a gettoni: un cavallino di vetroresina scrostato sulla pedana. E' l'unico che sorride."""
    A=Pezzo(fit=9,raggi=30); A(sca(.60,.20,1.10,(0,.10,0),.03),'vernice',RO,.9,1.6); A(sca(.56,.02,1.06,(0,.21,0),.008),'mandorlata' if 0 else 'zinco'); A(sca(.18,.62,.16,(0,.51,-.45),.012),'vernice','#d8a520',.8,1.5); A(sca(.06,.10,.01,(0,.66,-.365),.002),'zinco'); A(sca(.004,.03,.006,(0,.67,-.358),0),'vernice',GO); A([cil(.06,.14,14,(0,.28,.05)),cil(.04,.10,12,(0,.38,.05))],'zinco')
    def corpo(P,R_,n=12,**k): return fil(P,R_,n,ang=80) if 0 else fil(P,R_,n)
    c='#e9e2cf'; A(fil([(0,.66,-.26),(0,.68,-.20),(0,.68,0),(0,.68,.18),(0,.70,.27)],[.06,.125,.115,.13,.08],14),'vernice',c,.6,1.5); A(fil([(0,.72,.20),(0,.86,.29),(0,1.00,.34),(0,1.06,.36)],[.11,.085,.068,.05],12),'vernice',c,.6,1.5); A(fil([(0,1.08,.32),(0,1.06,.40),(0,.99,.50),(0,.95,.56)],[.055,.066,.046,.036],12),'vernice',c,.6,1.5); A([tor([(.018,0),(.012,.04),(0,.07)],6,(s*.035,1.12,.33),(-12,0,-s*10)) for s in(-1,1)],'vernice',c); A([cil(.011,.006,10,(s*.056,1.055,.42),(0,0,90)) for s in(-1,1)],'vernice',GO,.3); A([cil(.020,.004,10,(s*.054,1.055,.42),(0,0,90)) for s in(-1,1)],'vernice','#f6f4ee',.4)
    for s in(-1,1):
        A(fil([(s*.07,.66,.20),(s*.08,.52,.30),(s*.08,.42,.34),(s*.08,.36,.26)],[.045,.036,.028,.026],8),'vernice',c,.6,1.5); A(fil([(s*.07,.64,-.20),(s*.08,.50,-.26),(s*.08,.42,-.34),(s*.08,.33,-.38)],[.055,.040,.028,.026],8),'vernice',c,.6,1.5); A([cil(.030,.05,10,(s*.08,.35,.25)),cil(.030,.05,10,(s*.08,.32,-.38))],'vernice',GO)
    A([fil([(0,1.10-.035*i,.30-.025*i),(.0,1.13-.036*i,.24-.03*i),(.02*(-1)**i,1.06-.036*i,.19-.03*i)],[.02,.022,.008],6) for i in range(9)],'vernice','#8a4a1e',.9); A(fil([(0,.74,-.26),(0,.76,-.34),(0,.66,-.40),(0,.52,-.41)],[.02,.034,.034,.008],8),'vernice','#8a4a1e'); A(fog(lambda u,v:((.128+.012*math.sin(v*3.14))*math.sin((u-.5)*2.6),.68+(.128+.012*math.sin(v*3.14))*math.cos((u-.5)*2.6)+.025*abs(2*v-1)**2,-.11+.22*v),11,7,.010,80),'vernice','#7a1a16',.8); A([fil([(s*.05,.98,.50),(s*.075,.95,.36),(s*.06,.93,.24),(0,.93,.20)],.007,5) for s in(-1,1)],'vernice','#7a1a16'); A(fil([(-.16,.93,.31),(.16,.93,.31)],.014,8),AC); return A
# ---------------------------------------------------------------- freschi
RIPM=(.44,.86,1.20,1.52); PRM=(.80,.62,.57,.52)                          # murale: quote e profondita' dei ripiani, usate da src/reparti.js
def murale(l):
    """Murale refrigerato, modulo 1,25 m: vasca, griglia di ripresa, ripiani inclinati, cielino con nido d'ape. Schiena a z=0."""
    A=Pezzo(True,fit=9 if l else .7,raggi=22 if l else 32,R=.6,fila=(0,1.25)); w=1.25; H=2.04; D=.90
    if l: A([Me([(-w/2,.40,.10),(w/2,.40,.10),(w/2,H,.10),(-w/2,H,.10)],[[0,1,2],[0,2,3]]),Me([(-w/2,0,D),(w/2,0,D),(w/2,.52,D),(-w/2,.52,D)],[[0,1,2],[0,2,3]]),Me([(-w/2,1.86,.62),(w/2,1.86,.62),(w/2,H,.66),(-w/2,H,.66)],[[0,1,2],[0,2,3]])],'vernice',BL)
    else:
        A(sca(w-.004,1.64,.02,(0,1.22,.09),.002),'vernice','#dfe2dd'); A([sca(.10,.006,.004,(x,y,.102),0) for x in np.arange(-.5,.51,.125) for y in np.arange(.55,1.8,.16)],'vernice',GO,occ=False)
        A(est([(.0,.12),(D-.06,.12),(D-.02,.20),(D,.30),(D,.50),(D-.03,.535),(D-.09,.535),(D-.10,.50),(D-.12,.42),(.12,.42),(.10,H-.16),(.56,H-.16),(.60,H-.20),(.64,H-.19),(.66,H-.04),(.62,H),(0,H)],w-.004,(0,0,0),(0,-90,0),.004),'vernice',BL,.9,1.4)
        A(sca(w,.12,.04,(0,.06,D-.14),.003),'vernice',NE,1.3); A(est([(0,0),(.035,.010),(.045,.045),(.035,.08),(0,.09)],w,(0,.20,D-.012),(0,-90,0)),'vernice',NE,1.4); A([sca(.016,.010,.10,(x,.515,D-.13),0) for x in np.arange(-.58,.59,.045)],'vernice',NE); A([sca(.012,.012,.05,(x,H-.172,.60),0) for x in np.arange(-.6,.61,.05)],'vernice',GO)
        A(cil(.012,w-.12,8,(0,H-.175,.50),(0,0,90),0),'luce'); A([sca(.028,1.40,.022,(s*(w/2-.014),1.14,.112),.002) for s in(-1,1)],AC)
    for i,(y,p) in enumerate(zip(RIPM,PRM)):
        if l: A([Me([(-w/2,y,p),(w/2,y,p),(w/2,y,.10),(-w/2,y,.10)],[[0,1,2],[0,2,3]]),Me([(-w/2,y-.04,p),(w/2,y-.04,p),(w/2,y,p),(-w/2,y,p)],[[0,1,2],[0,2,3]])],'vernice','#e4e6e0')
        else:
            if i: mensola(A,y,p,0,w-.01); A([fog(lambda u,v,s=s,y=y,p=p:(s*(w/2-.02),y-.012-(.09*(1-u)+.02*u)*v,.11+(p-.13)*u),2,2,.004) for s in(-1,1)],'vernice',CR)
            else: A(sca(w-.02,.012,p-.10,(0,y-.006,.10+(p-.10)/2),.002),'zinco')
            prezzi(A,y,p,40+i,w-.01)
    return A
for l in(0,1): N['murale'+'_l'*l]=(lambda l=l:murale(l))
@pezzo
def murale_spalla():
    """Spalla sagomata del murale, spessa 4 cm, col vetro."""
    A=Pezzo(fit=.5); A(est([(0,0),(.86,0),(.90,.08),(.93,.30),(.93,.55),(.70,.66),(.64,1.86),(.68,1.90),(.68,2.06),(0,2.06)],.04,(0,0,0),(0,-90,0),.010),'vernice',RO,.8,1.4); return A
@pezzo
def isola_gelo():
    """Vasca surgelati a isola, modulo 2,0 m lungo Z, larga 1,65: vetri scorrevoli, brina, prodotti alla rinfusa."""
    A=Pezzo(fila=(2,2.0),fit=.7,raggi=34,R=.7); L=2.0; W=1.65; w=W/2
    pr=[(-w+.10,.10),(w-.10,.10),(w-.04,.16),(w,.34),(w,.505),(w,.635),(w,.80),(w-.035,.86),(w-.12,.86),(w-.14,.82),(w-.16,.34),(-w+.16,.34),(-w+.14,.82),(-w+.12,.86),(-w+.035,.86),(-w,.80),(-w,.735),(-w,.605),(-w,.34),(-w+.04,.16)]; A(est(pr,L-.006,(0,0,0),(0,0,0),.008),'vernice',BL,.85,1.4)
    A(sca(W-.24,.10,L,(0,.05,0),.003),'vernice',NE,1.3); A([est([(0,0),(.030,.012),(.040,.05),(.030,.088),(0,.10)],L,(w-.004,.52,0)),est([(0,0),(.030,.012),(.040,.05),(.030,.088),(0,.10)],L,(-w+.004,.62,0),(0,0,180))],'vernice',RO,1.); A(sca(.05,.60,L-.01,(0,.60,0),.006),'vernice',BL); A(sca(.14,.05,L,(0,.93,0),.008),AC); A([sca(.035,.030,L,(s*(w-.075),.872,0),.005) for s in(-1,1)],AC)
    A([sca(.62,.24,.008,(s*.38,.70,-L/2+.03+(L-.06)/4*b),.002) for s in(-1,1) for b in(1,2,3)],'zinco')
    A([fog(lambda u,v,s=s:(s*(.05+.62*u),.50+.03*math.sin(u*9+v*13)+.03*math.sin(v*21),-L/2+.02+(L-.04)*v),8,14,ang=80) if s>0 else fog(lambda u,v:(-.67+.62*u,.50+.03*math.sin(u*9+v*13)+.03*math.sin(v*21),-L/2+.02+(L-.04)*v),8,14,ang=80) for s in(-1,1)],'neve',occ=False)
    P=A.P[-1]; A.P[-1]=(P[0] if P[0].norm()[:,1].sum()>0 else Me(P[0].v,P[0].t[:,[0,2,1]],None,P[0].uv[:,[0,2,1]],80),*P[1:])
    A([fog(lambda u,v,s=s,z=z,h=h:(s*(.07+.66*u),.955-.075*u**2.2+h,z+(.5*L-.02)*v),7,2) for s in(-1,1) for z,h in((-L/2+.01,0),(.01,.012))],'plastica','#000000'); A([sca(.012,.016,L/2-.03,(s*.725,.888,z),.003) for s in(-1,1) for z in(-L/4,L/4)],AC); A([sca(.60,.016,.016,(s*.40,.945,z),.003,(0,0,-s*4)) for s in(-1,1) for z in(-L/2+.012,-.002,L/2-.012)],AC); return A
def _merce_vasca(l):
    """Surgelati alla rinfusa dentro la vasca; da lontano (l) solo lo strato in cima."""
    A=Pezzo(False,fit=9 if l else .7,raggi=22,R=.4); L=2.0; g=np.random.RandomState(14); o=K.Q(); T=['pizza','soffici','minestrone_g','bastoncini','spinaci','gelato','patate','lasagne_g']
    for s in(-1,1):
        cz=-L/2+.03
        for b in range(4):
            n=T[(b*2+(s>0)+b//2)%8]; dz=(L-.06)/4
            for i in range(4):
                for k in range(3):
                    if g.rand()<.12: continue
                    y=.60+.045*k+g.uniform(0,.03); x=s*(.14+.145*i+g.normal(0,.01)); f='busta' if n in('minestrone_g','patate','spinaci') else 'conf'; r=(-82+g.normal(0,7),(0 if s>0 else 180)+g.normal(0,12),0); q=g.normal(0,.03)
                    if l and k<2: continue
                    for m,t in (K.busta(n,.22,.22,.06,1 if l or k<2 else 0,g) if f=='busta' else K.conf(n,.21,.21,.040,1 if l or k<2 else 0,g)): o.add(m.mv((0,-.11,0)).mv((x,y,cz+dz*(b+.5)+q),r),t)
    o.metti(A); return A
@pezzo
def isola_merce(): return _merce_vasca(0)
@pezzo
def isola_merce_l(): return _merce_vasca(1)
@pezzo
def isola_testa():
    """Chiusura dell'isola: spalla rossa con griglia motore. Guarda +Z."""
    A=Pezzo(fit=.6); w=.825; A(est([(-w+.06,0),(w-.06,0),(w,.10),(w,.82),(w-.05,.90),(.12,.98),(-.12,.98),(-w+.05,.90),(-w,.82),(-w,.10)],.05,(0,0,.025),(0,0,0),.012),'vernice',RO,.85,1.4); A([sca(.62,.012,.010,(0,.20+i*.035,.053),.002) for i in range(8)],'vernice',NE); A(st('surgelati',.80,.36,(0,.68,.0515)),'stampe'); return A
def salume(L,r,n=9,seed=0,k=1.):                                                   # salame legato: cilindro rugoso con le strozzature dello spago, lungo Y verso il basso
    g=np.random.RandomState(seed); v=np.linspace(0,1,n*2+1); pr=[(max(.004,r*(1-abs(2*q-1)**7)**.5*(.94 if i%2 else 1.03)*(1+g.normal(0,.02))),-L*q) for i,q in enumerate(v)]; return tor(pr[::-1],12)
def crudo():                                                                       # prosciutto appeso per lo stinco: lathe schiacciato e piegato
    pr=[(.004,0),(.026,-.02),(.024,-.08),(.030,-.16),(.055,-.24),(.095,-.33),(.125,-.43),(.135,-.53),(.120,-.62),(.080,-.69),(.03,-.725),(.002,-.73)]; m=tor(pr[::-1],16); v=m.v.copy(); k=np.clip((-v[:,1]-.2)/.5,0,1); v[:,2]*=.72; v[:,0]+=.05*k*k; v[:,2]+=.02*np.sin(v[:,1]*9); m.v=v; m.ang=80; return m
CAR={'crudo':'#b5794a','sal':'#8a4038','mor':'#e0a09a','coppa':'#7a2f28','form':'#d9b56a','cacio':'#e0c27a','bianca':'#efe6d0'}
@pezzo
def salumi_appesi():
    """Barra da 1,5 m con prosciutti, salami e caciocavalli. y=0 la barra."""
    A=Pezzo(False,fit=9,raggi=28,R=.4); g=np.random.RandomState(11); A(fil([(-.75,0,0),(.75,0,0)],.013,10),AC); A([fil([(x,0,0),(x,.55,0)],.006,5) for x in(-.7,.7)],AC); x=-.62; i=0
    for tipo in('crudo','sal','sal','cacio','crudo','coppa','sal','crudo','sal'):
        A(fil([(x,.016,0),(x+.004,-.03,.012),(x,-.10,0)],.0022,4),'vernice','#d9cfb0'); r=(g.normal(0,4),g.uniform(0,360),g.normal(0,3))
        if tipo=='crudo': A(crudo().mv((x,-.09,0),r),'vernice',CAR['crudo'],.8,.2); A(cil(.028,.05,10,(x,-.09,0)),'vernice','#3a2a1e'); x+=.21
        elif tipo=='cacio': A([tor([(0,-.30),(.05,-.28),(.07,-.22),(.062,-.13),(.03,-.09),(.022,-.075),(.034,-.05),(.03,-.02),(0,-.005)],14,(x+q,-.09,0),r) for q in(-.05,.06)],'vernice',CAR['cacio'],.7,.1); x+=.19
        else: A(salume(g.uniform(.34,.52),.038 if tipo=='sal' else .060,8,i).mv((x,-.10,0),r),'vernice',CAR['sal' if tipo=='sal' else 'coppa'],1.1,.1); A([fil([(x-.0,-.10,.0),(x+.036,-.22,.02),(x-.02,-.36,.034)],.0018,3)],'vernice','#e9e0c8'); x+=.125
        i+=1
    return A
@pezzo
def banco_salumi():
    """Banco a vetro curvo, modulo 1,5 m, profondo 95, alto 126: vetrina coi salumi verso +Z, lavoro in acciaio dietro."""
    A=Pezzo(fila=(0,1.5),fit=.6,raggi=34,R=.6); L=1.5; g=np.random.RandomState(23)
    A(est([(-.44,.10),(.34,.10),(.40,.16),(.40,.345),(.40,.475),(.40,.62),(.46,.70),(.47,.76),(.45,.80),(.40,.80),(-.10,.88),(-.44,.88)],L-.004,(0,0,0),(0,-90,0),.006),'vernice',BL,.9,1.4); A(sca(L,.10,.70,(0,.05,-.05),.004),'vernice',NE,1.3); A(est([(0,0),(.03,.01),(.04,.05),(.03,.09),(0,.10)],L,(0,.36,.398),(0,-90,0)),'vernice',RO); A(sca(L-.004,.03,.34,(0,.895,-.28),.005),AC); A(sca(L-.03,.012,.50,(0,.845,.16),.002,(9,0,0)),AC,'#e2e6e6')
    A([sca(.02,.40,.02,(s*(L/2-.02),1.06,-.13),.003) for s in(-1,1)]+[sca(L,.024,.30,(0,1.262,-.02),.005)],AC); A(cil(.010,L-.12,8,(0,1.235,.06),(0,0,90),0),'luce'); a=np.linspace(0,1,9); A(fog(lambda u,v:(-L/2+.004+(L-.008)*u,1.25-.44*v**1.05,.10+.36*math.sin(v*1.75)**.9),2,10),'plastica','#000000'); A(sca(L-.02,.006,.20,(0,1.08,.12),.001),'plastica','#000000')
    def dz(z): return .853-(z-.16)*math.tan(math.radians(9))
    def fetta(c0,r,L_,taglio,x,z,ry): A(cil(r,L_,18,(x,dz(z)+r,z),(0,ry,90),.004),'vernice',c0,1.,.1); A(cil(r*.93,.003,18,(x+L_/2*math.cos(math.radians(ry)),dz(z)+r,z-L_/2*math.sin(math.radians(ry))),(0,ry,90),0),'vernice',taglio,.7,0,0)
    fetta('#c98a7e',.095,.26,CAR['mor'],-.55,.10,20); fetta(CAR['coppa'],.055,.24,'#a8483e',-.26,.05,-12); fetta(CAR['sal'],.034,.30,'#a03a34',-.22,.20,6); fetta('#d8a898',.075,.22,'#e8b8a8',.62,.08,-25)
    A([tor([(0,0),(.150,0),(.158,.02),(.158,.09),(.150,.11),(0,.11)],22,(.12,dz(.10),.10),(0,40,0),270)],'vernice',CAR['form'],.9,.1); A([sca(.15,.108,.003,(.12+.075*math.cos(q),dz(.10)+.055,.10-.075*math.sin(q)),0,(0,math.degrees(q),0)) for q in(math.radians(40),math.radians(-50))],'vernice','#efdca0',.8,0,0)
    A([tor([(0,0),(.055,0),(.075,.03),(.07,.075),(.04,.10),(0,.105)],14,(x,dz(z),z)) for x,z in((.36,.22),(.38,.06))],'vernice',CAR['bianca'],.6,0); A([sca(.12,.030,.09,(-.02+.0*i,dz(.27)+.018+.030*i,.27),.006,(0,8*i,0)) for i in range(3)],'vernice','#f0e2b0',.6,0)
    for x in(-.40,-.08,.27,.50): A([fil([(x+q,dz(.15)+.002,-.04+.052*j),(x+q+g.normal(0,.012),dz(.15)+.045+g.uniform(0,.02),-.04+.052*j+g.normal(0,.01))],[.014,.004],3) for j in range(8) for q in(0,)],'vernice','#3f6a2c',1.,0)
    for i,x in enumerate((-.55,-.24,.12,.37,.62)): A(sca(.075,.045,.002,(x,dz(.31)+.045,.315),0,(-16,0,0)),'vernice','#f3e23c'); u=i/8; A(st('prezzi2',.066,.032,(x,dz(.31)+.045,.3165),(-16,0,0),(u,u+.125)),'stampe'); A(fil([(x,dz(.31)+.002,.312),(x,dz(.31)+.03,.312)],.0015,3),AC)
    return A
@pezzo
def affettatrice():
    """Affettatrice a volano rossa: lama cromata, piatto, volano a fiori. Origine sotto i piedini."""
    A=Pezzo(fit=9,raggi=30,R=.4); A(sca(.42,.10,.30,(0,.07,0),.03),'vernice',RO,.6,1.3); A([gommino((x,.01,z)) for x in(-.17,.17) for z in(-.11,.11)],'vernice',GO); A(sca(.16,.26,.12,(.12,.24,-.05),.03),'vernice',RO,.6,1.3); A(cil(.155,.006,36,(-.02,.27,.02),(90,0,0),.0025),AC,'#eef2f2',.25); A(cil(.06,.02,20,(-.02,.27,.03),(90,0,0)),AC); A(tor([(.150,-.014),(.166,-.014),(.166,.014),(.150,.014)],22,(-.02,.27,.012),(90,0,0),230),'vernice',RO,.6); A([sca(.26,.012,.20,(-.12,.17,.14),.004),sca(.012,.13,.20,(.004,.235,.14),.004),sca(.28,.018,.03,(-.12,.150,.14),.004)],AC); A(cil(.05,.18,14,(-.10,.228,.14),(90,0,0)),'vernice',CAR['mor'])
    a=np.linspace(0,2*np.pi,24,endpoint=False); A(fil([(.235,.25+.13*math.sin(q),-.05+.13*math.cos(q)) for q in a],.012,6,True),'vernice',RO,.6); A([fil([(.235,.25,-.05),(.235,.25+.12*math.sin(q),-.05+.12*math.cos(q))],[.012,.006],5) for q in np.arange(6)*np.pi/3],'vernice','#d8b050',.6); A(cil(.014,.08,10,(.28,.36,.0),(0,0,90)),'legno'); return A
@pezzo
def bilancia_banco():
    A=Pezzo(fit=9); A(sca(.34,.07,.32,(0,.045,0),.012),'vernice',BL); A(sca(.32,.012,.24,(0,.088,.02),.004),AC); A(fil([(0,.08,-.13),(0,.50,-.13)],.018,10),'zinco'); A(sca(.30,.16,.06,(0,.56,-.13),.012),'vernice',BL); A([st('temperatura',.24,.10,(0,.56,-.099)),st('temperatura',.24,.10,(0,.56,-.161),(0,180,0))],'led'); return A
@pezzo
def ceppo():
    """Ceppo da macellaio incavato, con mannaia e coltelli."""
    A=Pezzo(fit=.3,raggi=36,R=.5); A(fog(lambda u,v:((u-.5)*.60,.86-.035*math.exp(-((u-.45)**2+(v-.5)**2)*14),(v-.5)*.50),13,11,ang=80),'legno','#c9a884',1.3,.3); P=A.P[-1]; A.P[-1]=(Me(P[0].v,P[0].t[:,[0,2,1]],None,P[0].uv[:,[0,2,1]],80),*P[1:]); A(est([(-.30,-.25),(.30,-.25),(.30,.25),(-.30,.25)],.30,(0,.70,0),(-90,0,0),.02,False),'legno','#b08a62',1.1); A([sca(.09,.56,.09,(x,.28,z),.010) for x in(-.22,.22) for z in(-.17,.17)],'legno','#8a6a4a',1.2); A([sca(.61,.02,.004,(0,y,s*.252),.001) for y in(.60,.80) for s in(-1,1)]+[sca(.004,.02,.51,(s*.302,y,0),.001) for y in(.60,.80) for s in(-1,1)],'zinco')
    A(est([(0,0),(.17,0),(.175,.06),(.17,.095),(.0,.095)],.004,(-.02,.848,.02),(0,30,6),.002),AC,'#e2e6e6',.5,1.5); A(fil([(-.02,.93,.02),(-.10,.95,.065),(-.13,.952,.08)],[.013,.015,.013],8),'legno','#5a3a24'); return A
@pezzo
def elimina_code():
    """Distributore di numeretti su palo, con rotolino strappato."""
    A=Pezzo(fit=.6); A([cil(.16,.016,22,(0,.008,0)),fil([(0,.01,0),(0,1.18,0)],.02,12)],AC); A(tor([(0,0),(.09,0),(.105,.02),(.105,.10),(.09,.12),(0,.12)],22,(0,1.30,-.05),(90,0,0)),'vernice',RO,.6,1.4); A(sca(.05,.04,.05,(0,1.19,.02),.008),'vernice',RO,.6); A(fog(lambda u,v:((u-.5)*.035,1.175-.10*v,.05+.03*math.sin(v*2.4)),2,6,.0005),'vernice','#f2ecd8'); A(sca(.30,.20,.02,(0,1.56,-.05),.006),'vernice',GO); A(st('attenti',.28,.04,(0,1.52,-.0395)),'stampe'); A(st('temperatura',.24,.10,(0,1.59,-.0395)),'led'); return A
def cassetta(A,c,r=0,tipo=0,seed=0):
    g=np.random.RandomState(seed); W,D,H=.58,.38,.13; T=lambda m:m.mv(c,(0,r,0)); A([T(sca(W,.030,.008,(0,.025+i*.042,s*D/2),.0015)) for i in range(3) for s in(-1,1)]+[T(sca(.010,H+.01,D,(s*W/2,H/2,0),.002)) for s in(-1,1)]+[T(sca(W,.006,D,(0,.006,0),0))],'legno','#d8bc92'); A([T(sca(.03,H+.05,.03,(a*(W/2-.02),H/2+.02,b*(D/2-.02)),.002)) for a in(-1,1) for b in(-1,1)],'legno','#c4a67c')
    r0,cc,sc=((.036,('#d8741c','#c96a18','#8a5a2a','#d88a2c'),1.),(.037,('#8a1f1c','#a83a24','#6a2a1a','#b89a3a'),.94),(.030,('#6a7a34','#8a8a3a','#5a4a24','#7a8a3c'),1.45),(.040,('#a8783e','#8f6432','#b58a50','#7a5228'),1.25))[tipo]; Q_=[[] for _ in cc]; y=.05
    for i in range(int(W/(2.05*r0))):
        for k in range(int(D/(2.05*r0))):
            x,z=-W/2+r0*1.2+i*2.05*r0,-D/2+r0*1.2+k*2.05*r0
            if x>W/2-r0 or z>D/2-r0 or g.rand()<.06: continue
            m=tor([(r0,0),(r0*.80,r0*.60),(0,r0*(.96 if tipo!=1 else .84))],7); Q_[g.randint(len(cc))].append(T(m.mv((x+g.normal(0,.003),H-.012+g.uniform(-.018,.018),z),(g.normal(0,14),g.uniform(0,360),g.normal(0,14)),(sc if tipo in(2,3) else 1,1,1/sc if tipo in(2,3) else 1))))
    for L,t in zip(Q_,cc):
        if L: A(L,'vernice',t,.9,0,1.4)
    A(T(sca(W-.02,.10,D-.02,(0,.055,0),0)),'vernice','#2a1c12',1.4)
@pezzo
def ortofrutta():
    """Banco inclinato della frutta, 1,8 m: sei cassette, segnaprezzi, erba finta spelacchiata, tendina a righe."""
    A=Pezzo(fit=.8,raggi=30,R=.45); 
    for i in range(3):
        for k in range(2): cassetta(A,(0,0,0),0,(i+k*2)%4,i*2+k); P=A.P; n=5 if 0 else None
    # le cassette appena fatte sono all'origine: vanno portate al loro posto a gruppi
    G=[];cur=[]
    for q in A.P:
        cur.append(q)
        if q[1]=='vernice' and q[2]=='#2a1c12': G.append(cur); cur=[]
    A.P=[]
    for j,L in enumerate(G):
        i,k=j//2,j%2
        for m,*r in L: A.P.append((m.mv((-.60+i*.60,.62+k*.17,.22-k*.40),(24,0,0)),*r))
    A(est([(-.42,.0),(.44,.0),(.46,.55),(.44,.58),(-.40,.96),(-.42,.94)],1.80,(0,0,0),(0,-90,0),.006),'legno','#8a6a48',1.1); A([sca(1.82,.05,.03,(0,.60,.462),.006)],'legno','#a88258'); A([sca(.03,1.25,.03,(s*.86,1.55,-.40),.004) for s in(-1,1)]+[sca(1.76,.03,.03,(0,2.16,-.40),.004)],'vernice','#2f5a44')
    for b in range(9): A(fog(lambda u,v,b=b:(-.90+.20*(b+u),2.18-.20*v-.30*v*v+.012*math.sin((u+b)*3.14)*v,-.40+.62*v),3,6,.004,80),'vernice',('#2f5a44','#d9d4c2')[b%2],1.3)
    for i in range(3): A(sca(.15,.10,.003,(-.60+i*.60,.86+.0,.40),0,(-20,0,0)),'vernice','#2a2d2a'); A(st('prezzi2',.13,.05,(-.60+i*.60,.863,.4025),(-20,0,0),(i/8,(i+1)/8)),'stampe'); A(fil([(-.60+i*.60,.62,.42),(-.60+i*.60,.82,.41)],.003,4),AC)
    return A
@pezzo
def cassetta_vuota():
    A=Pezzo(fit=9,raggi=26,R=.4); cassetta(A,(0,0,0),12,0,3); A.P=[q for q in A.P if q[1]=='legno']; g=np.random.RandomState(2); A([tor([(.036,0),(.031,.019),(.016,.032),(0,.034)],7,(x,.036+(0 if abs(x)>.3 else .01),z)) for x,z in((.1,.05),(-.15,-.08),(.42,.2))]+[tor([(0,-.036),(.016,-.032),(.031,-.019),(.036,0)],7,(.42,.036,.2))],'vernice','#b8641c',.9,0); return A
def registra(D): D.update(N)
