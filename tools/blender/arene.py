"""Pezzi delle tre arene dei mini boss: laboratorio carni, baia di carico, serra di notte. Origine a terra, fronte +Z.

Regola delle arene: al centro niente, ai bordi le sagome che dicono dove si e'. Quello che sta contro il muro e' alto e si legge da lontano.
Misure: portone di baia 3,0 x 3,4 con cuscini da 45 cm; rimorchio largo 2,55; serra a campate da 2 m con muretto da 60 cm; banco di macelleria alto 88 cm."""
from modulo import *
from negozio import BL,NE,GO,RO,GI,GR,CR
N={}
def pezzo(f): N[f.__name__]=f; return f
AC='acciaio'
# ---------------------------------------------------------------- baia
@pezzo
def dock_portale():
    """Vano di carico: telaio, cuscini neri schiacciati dai rimorchi, strisce gialle, paraurti di gomma, guide del portone, semaforo."""
    A=Pezzo(fit=.5,raggi=30,R=.7); w,h=3.0,3.4; g=np.random.RandomState(3)
    for s in(-1,1):
        A(sca(.14,h+.12,.22,(s*(w/2+.07),(h+.12)/2,.05),.010),'vernice','#6c716f',1.,1.5)
        A(fog(lambda u,v,s=s:(s*(w/2+.16+.42*u),.45+2.95*v,.02+.30*math.sin(math.pi*min(1,max(0,u)))**.45*(1-.16*math.sin(v*9+s)**2)),9,14,0,80),'vernice','#141518',1.5,1.2) if s>0 else A(fog(lambda u,v,s=s:(s*(w/2+.16+.42*(1-u)),.45+2.95*v,.02+.30*math.sin(math.pi*u)**.45*(1-.16*math.sin(v*9+s)**2)),9,14,0,80),'vernice','#141518',1.5,1.2)
        A([sca(.10,.34,.012,(s*(w/2+.37),.75+i*.62,.325),.003,(0,0,s*28)) for i in range(5)],'vernice',GI,1.1,1.8)
        A(sca(.24,.52,.16,(s*(w/2-.34),-.02+.28,.20),.02),'vernice','#101113',1.7,1.3); A([cil(.020,.02,10,(s*(w/2-.34)+x,.28+y,.285),(90,0,0)) for x in(-.07,.07) for y in(-.18,.18)],'zinco')
        A(est([(-.05,-.03),(.05,-.03),(.05,.03),(-.05,.03)],h-.1,(s*(w/2-.03),h/2,.20),(90,0,0),.004),'zinco')
        A(cil(.085,1.05,18,(s*(w/2+.75),.525,.62),s=.02),'vernice',GI,.9,1.9); A([cil(.0862,.13,18,(s*(w/2+.75),y,.62)) for y in(.38,.72)],'vernice','#17181a',1.,1.6); A(cil(.15,.016,18,(s*(w/2+.75),.008,.62)),AC)
    A(sca(w+.28,.22,.26,(0,h+.17,.05),.012),'vernice','#6c716f',1.,1.4); A([sca(.16,.225,.012,(x,h+.17,.186),.002,(0,0,24)) for x in np.arange(-1.4,1.5,.4)],'vernice',GI,1.,1.7)
    A(fog(lambda u,v:(-w/2-.5+(w+1.)*u,h+.30+.46*v,.02+.28*math.sin(math.pi*v)**.5*(1-.1*math.sin(u*13)**2)),14,8,0,80),'vernice','#141518',1.5,1.2)
    A(sca(.20,.46,.16,(w/2+.78,1.95,.09),.014),'vernice','#1d1f22',1.2); A(tor([(0,0),(.055,0),(.060,.012),(.03,.03),(0,.034)],16,(w/2+.78,2.06,.17),(90,0,0)),'rossa',occ=False); A(tor([(0,0),(.055,0),(.060,.012),(.03,.03),(0,.034)],16,(w/2+.78,1.84,.17),(90,0,0)),'vernice','#1f4a30',.4)
    A(sca(w-.10,.030,1.5,(0,.015,.95),.006),'zinco',"#8f9490",1.2,1.8); A([sca(w-.10,.006,.10,(0,.031,.28+i*1.36),.001) for i in(0,1)],'vernice',GI,1.,1.9); return A
@pezzo
def rimorchio():
    """Coda del rimorchio attraccato: due ante con aste e maniglie, cerniere, fanali accesi, targa, paraspruzzi. Sta in un vano di 3,0 x 3,4."""
    A=Pezzo(False,fit=.6,raggi=30,R=.6); W,h=2.60,2.86; y=.36
    A(sca(W+.16,.16,.20,(0,y,0),.012),'vernice','#24272a',1.,1.6); A([sca(.10,h,.20,(s*(W/2+.03),y+h/2,0),.010) for s in(-1,1)]+[sca(W+.16,.14,.20,(0,y+h+.03,0),.010)],'vernice','#3b4046',1.,1.6)
    for s in(-1,1):
        cx=s*W/4; A(sca(W/2-.02,h-.10,.05,(cx,y+.04+h/2,.05),.008),'vernice','#b9b7ab',1.1,1.5); A([sca(.030,h-.18,.014,(cx+q,y+.04+h/2,.080),.003) for q in np.arange(-.54,.55,.18)],'vernice','#a9a79b',1.1,1.5)
        for q in(.18,.44):
            x=s*q; A(cil(.017,h-.06,10,(x,y+.04+h/2,.125)),'zinco'); A([sca(.09,.055,.05,(x,y+t,.115),.005) for t in(.12,.95,1.9,2.76)],AC); A(fil([(x,y+.98,.14),(x+s*.05,y+.96,.17),(x+s*.30,y+.92,.165)],.013,8),AC)
        A([sca(.12,.09,.05,(s*(W/2-.02),y+t,.09),.006) for t in(.25,.95,1.75,2.55)],'vernice','#24272a',1.,1.7)
        A(sca(.30,.13,.04,(s*(W/2-.26),y-.02,.115),.010),'vernice','#1a1b1d'); A(sca(.12,.09,.012,(s*(W/2-.19),y-.02,.140),.004),'rossa',occ=False); A(sca(.10,.09,.012,(s*(W/2-.33),y-.02,.140),.004),'vernice','#b56a12',.4)
        A([sca(.10,.05,.012,(s*(W/2+.03),y+t,.104),.002) for t in(.5,1.5,2.5)],'vernice','#a8201a',.5)
    A(st('portata',.42,.20,(.62,y+.55,.09)),'stampe'); A(st('eterna',1.0,.50,(-.66,y+2.30,.09)),'stampe'); return A
@pezzo
def segnale_baia():
    """Colonnina con lampeggiante arancione spento e catena: chiude i lati della baia."""
    A=Pezzo(fit=9,raggi=26); A(cil(.17,.05,20,(0,.025,0),s=.012),'vernice','#1b1c1e',1.5); A(cil(.032,1.05,14,(0,.55,0)),'vernice',GI,1.,1.7); A([cil(.0335,.12,14,(0,y,0)) for y in(.45,.75)],'vernice','#17181a'); A(tor([(0,0),(.05,0),(.055,.07),(.035,.11),(0,.115)],16,(0,1.07,0)),'vernice','#d0741c',.35); return A
@pezzo
def pneumatici():
    """Cinque pneumatici da muletto impilati e uno appoggiato."""
    A=Pezzo(fit=9,raggi=30,R=.5); g=np.random.RandomState(5); pr=[(.16,.02),(.24,0),(.29,.02),(.30,.05),(.30,.15),(.29,.18),(.24,.20),(.16,.18),(.15,.10),(.16,.02)]
    for i in range(5): A(tor(pr,26,(g.normal(0,.012),i*.198,g.normal(0,.012)),(0,g.uniform(0,90),0),cop=False),'vernice','#151618',1.6,1.2)
    A(tor(pr,26,(.44,.30,.18),(90,25,0),cop=False),'vernice','#151618',1.6,1.2); return A
# ---------------------------------------------------------------- serra
FE='#5d6f64'
@pezzo
def serra_parete():
    """Campata di serra: 2,0 x 5,2 m. Muretto scrostato, montanti, traversi e finestra a vasistas mezza aperta. Il vetro e' la notte disegnata dietro."""
    A=Pezzo(fit=.6,raggi=30,R=.6); L=2.0; A(sca(L,.56,.20,(0,.28,.10),.012),'cemento','#a9aca2',1.1,1.5); A(sca(L,.05,.26,(0,.585,.12),.008),'cemento','#c2c4b8',1.,1.6)
    A([sca(.07,4.6,.10,(-L/2,2.9,.07),.006)],'vernice',FE,1.,1.8); A([sca(.034,4.55,.06,(x,2.9,.05),.004) for x in(-.33,.33)],'vernice',FE,1.,1.7); A([sca(L,.06,.09,(0,y,.06),.005) for y in(.64,2.05,3.45,5.12)],'vernice',FE,1.,1.8); A([sca(L,.028,.05,(0,y,.045),.003) for y in(1.35,2.75,4.30)],'vernice',FE,1.,1.7)
    A([cil(.010,.012,8,(-L/2+x,y,.124),(90,0,0)) for x in(-.02,.02) for y in(.75,1.95,2.15,3.35,3.55)],'zinco'); A(fil([(-L/2+.06,.70,.10),(-L/2+.06,3.4,.10)],.010,6),'zinco'); return A
@pezzo
def serra_trave():
    """Reticolare della serra lunga 4 m lungo X, a filo del soffitto: disegna le ombre della luna per terra."""
    A=Pezzo(False,fit=.8,raggi=22,R=.4,fila=(0,4.0)); L=4.0; A([sca(L,.07,.08,(0,-.04,0),.005),sca(L,.05,.06,(0,-.52,0),.004)],'vernice',FE,1.,1.7); n=8
    A([fil([(-L/2+i*L/n,-.50 if i%2 else -.06,0),(-L/2+(i+1)*L/n,-.06 if i%2 else -.50,0)],.014,6,cap=False) for i in range(n)],'vernice',FE,1.,1.6); A([sca(.12,.50,.012,(x,-.28,.036),.003) for x in(-L/2+.06,)],'zinco'); return A
def secca(A,p,h,g,r=.011,n=3,col='#5b4a33',foglie=True):
    """Pianta secca: fusto a gomiti, rami, foglie accartocciate che pendono."""
    F=[]
    def ramo(p,d,r,n):
        P=[p]
        for _ in range(4): d=d+np.array([g.normal(0,.24),g.normal(-.02 if n<3 else .05,.12),g.normal(0,.24)]); d/=np.linalg.norm(d); p=p+d*h*(.24 if n==3 else .13); P.append(p)
        A(fil([tuple(q) for q in P],[r*(1-.15*i) for i in range(5)],5),'vernice',col,1.7,0)
        if n>1: [ramo(P[k],d+np.array([g.normal(0,1.),.05,g.normal(0,1.)]),r*.55,n-1) for k in(2,3,4)]
        F.extend(P[2:])
    ramo(np.array(p,float),np.array([g.normal(0,.1),1,g.normal(0,.1)]),r,n)
    if foglie:
        for i,q in enumerate(F):
            if g.rand()<.45: continue
            a,l,w=g.uniform(0,360),g.uniform(.05,.10)*(.6+h),g.uniform(.018,.034)*(.6+h); A(fog(lambda u,v:(w*(2*u-1)*math.sin(math.pi*min(.97,v+.06)),-l*v,.012*math.cos(u*6)+.35*l*v*v),3,4,.0008,80).mv(q,(g.uniform(-25,25),a,0)),'vernice',('#6a5a2c','#4f4a26','#7a5b30','#3f4424')[i%4],1.6,0)
@pezzo
def banco_vivaio():
    """Bancone zincato da vivaio 2,0 x .8 con vaschette, terra e piantine morte in piedi."""
    A=Pezzo(fit=9,raggi=24,R=.5); g=np.random.RandomState(14); A([sca(.04,.78,.04,(x,.39,z),.004) for x in(-.94,.94) for z in(-.34,.34)]+[sca(1.96,.035,.035,(0,.24,z),.004) for z in(-.34,.34)],'zinco'); A([sca(2.,.09,.03,(0,.80,s*.385),.004) for s in(-1,1)]+[sca(.03,.09,.80,(s*.985,.80,0),.004) for s in(-1,1)]+[sca(1.96,.012,.76,(0,.775,0),0)],'zinco')
    for i in range(4):
        x=-.72+i*.48+g.normal(0,.01); A([sca(.44,.10,.015,(x,.83,s*.30),.003) for s in(-1,1)]+[sca(.015,.10,.60,(x+s*.215,.83,0),.003) for s in(-1,1)],'vernice','#1f2422',1.2,.8); A(fog(lambda u,v:(x-.21+.42*u,.862+.010*math.sin(u*21+i)*math.sin(v*17),.29-.58*v),8,9,0,80),'vernice','#2b2017',1.9,0)
        for z in(-.17,.15): secca(A,(x+g.normal(0,.05),.86,z+g.normal(0,.04)),g.uniform(.30,.62),g,.007,2,'#6b5a38')
    A([tor([(0,0),(.05,0),(.07,.12),(.074,.12),(.074,.135),(.062,.135),(.055,.02),(0,.02)],14,(x,.255+k*.03,z)) for x,z,m in((-.6,.05,3),(-.38,-.1,2),(.5,.0,4)) for k in range(m)],'vernice','#8a4a30',1.4,.8); return A
@pezzo
def albero_secco():
    """Ulivo morto in un mastello di 90 cm: la sagoma alta degli angoli, 3 m."""
    A=Pezzo(fit=9,raggi=24); A(tor([(0,0),(.34,0),(.43,.50),(.47,.52),(.47,.60),(.42,.60),(.38,.50),(0,.50)],26),'vernice','#7d4a32',1.4,1.2); A(fog(lambda u,v:(.40*math.sqrt(v)*math.cos(u*6.283),.505+.03*math.sin(u*25+v*7),-.40*math.sqrt(v)*math.sin(u*6.283)),18,4,0,80),'vernice','#2e2018',1.9,0)
    g=np.random.RandomState(33); secca(A,(0,.48,0),2.5,g,.062,3,'#6a5d49'); secca(A,(.10,.48,.04),1.9,g,.040,3,'#6a5d49'); return A
@pezzo
def lampada_vivaio():
    """Lampada per piante: riflettore a campana sospeso a due catene, y=0 al soffitto. La luce scende a 3,2 m da terra."""
    A=Pezzo(False,fit=9); A([fil([(s*.20,0,0),(s*.20,-1.55,0)],.006,5) for s in(-1,1)],'zinco'); A(est([(-.24,-.16),(-.10,0),(.10,0),(.24,-.16),(.225,-.16),(.092,-.015),(-.092,-.015),(-.225,-.16)],1.10,(0,-1.56,0),(0,90,0),.002),'vernice','#a9aca6',1.,1.2); A([cil(.028,1.0,12,(0,-1.655,z),(0,0,90)) for z in(-.09,.09)],'luce',occ=False); A([sca(.05,.10,.22,(s*.53,-1.64,0),.006) for s in(-1,1)],'vernice','#2a2d2c'); return A
@pezzo
def terriccio():
    """Sacchi di terriccio impilati, uno squarciato, con la pala piantata."""
    A=Pezzo(fit=9,raggi=28,R=.5); g=np.random.RandomState(9)
    for i,(x,y,z,r) in enumerate(((-.28,0,.02,4),(.32,0,-.02,-7),(.02,.15,.0,88),(-.22,.30,.02,8),(.30,.30,0,-3))):
        q=lambda u,v,s_:(-.29+.58*u,.075+s_*.075*(max(0,1-abs(2*u-1)**5)*max(0,1-abs(2*v-1)**5))**.5*(1+.12*math.sin(u*9+v*7+i)),-.42+.84*v)
        A([fog(lambda u,v:q(u,1-v,1),8,10,ang=80).mv((x,y,z),(0,r,0)),fog(lambda u,v:q(u,v,-1),8,10,ang=80).mv((x,y,z),(0,r,0))],'vernice',('#3d5a33','#4b6a3a','#2f4a30')[i%3],1.1,.6)
    A(fog(lambda u,v:(.62+.34*math.sqrt(v)*math.cos(u*6.283),.16*(1-v)**1.4+.012*math.sin(u*19),.30-.30*math.sqrt(v)*math.sin(u*6.283)),18,7,0,80),'vernice','#2b1f16',1.9,0); A(cil(.017,1.15,10,(.66,.72,.26),(8,0,-9)),'legno'); A(sca(.12,.025,.03,(.75,1.29,.18),.008,(8,0,-9)),'vernice',RO); return A
# ---------------------------------------------------------------- laboratorio carni
@pezzo
def banco_taglio():
    """Banco da macelleria 1,8 x .75: ceppo consumato al centro, gambe d'acciaio, coltelli, mannaia piantata, gora scura."""
    A=Pezzo(fit=.3,raggi=34,R=.6); n=9
    def cima(x,z): return .88-.045*math.exp(-((x-.1)/.42)**2-(z/.20)**2)
    A(fog(lambda u,v:(-.90+1.8*u,cima(-.9+1.8*u,.375-.75*v),.375-.75*v),26,14,0,70),'legno','#b08a62',1.1,0); A([sca(1.80,.16,.03,(0,.795,s*.362),.006) for s in(-1,1)]+[sca(.03,.16,.70,(s*.887,.795,0),.006) for s in(-1,1)],'legno','#a27c55',1.1,1.4); A([sca(1.806,.03,.008,(0,.80,s*.379),.001) for s in(-1,1)],AC)
    A([cil(.028,.72,12,(x,.36,z)) for x in(-.80,.80) for z in(-.30,.30)]+[sca(1.6,.03,.60,(0,.20,0),.004)],AC); A(fog(lambda u,v:(.10+.36*math.sqrt(v)*(1+.25*math.sin(u*19))*math.cos(u*6.283),cima(.10+.36*math.sqrt(v)*math.cos(u*6.283),-.2*math.sqrt(v)*math.sin(u*6.283))+.0025,-.20*math.sqrt(v)*(1+.3*math.sin(u*25))*math.sin(u*6.283)),28,5,0,80),'vernice','#3a0a08',.35,0)
    for i,(x,z,r) in enumerate(((-.62,.10,20),(-.50,-.08,4),(.66,.05,-30))): A(sca(.24,.004,.040,(x,.888,z),.001,(0,r,0)),AC); a=math.radians(r); A(sca(.12,.022,.028,(x-.17*math.cos(a),.892,z+.17*math.sin(a)),.006,(0,r,0)),'vernice',('#e2ddcc','#22384f','#e2ddcc')[i],1.,1.3)
    A(sca(.20,.105,.006,(.42,.95,-.12),.001,(0,15,-24)),AC); A(sca(.14,.026,.030,(.57,1.035,-.16),.007,(0,15,-24)),'legnoscuro'); return A
@pezzo
def scolo():
    """Canaletta di scolo grigliata, modulo da 1,2 m lungo X, larga 22 cm, a filo di pavimento."""
    A=Pezzo(False,fit=9,fila=(0,1.2)); A([sca(1.2,.006,.022,(0,.004,s*.10),.001) for s in(-1,1)],AC); A([sca(.012,.005,.18,(x,.004,0),0) for x in np.arange(-.585,.6,.03)],AC); A(sca(1.2,.001,.18,(0,.0012,0),0),'vernice','#0a0606',.4,occ=False); return A
@pezzo
def bidone_ossa():
    """Bidone su ruote degli scarti con femori e costole che sporgono."""
    A=Pezzo(fit=9,raggi=30,R=.5); A(tor([(0,.08),(.24,.08),(.27,.62),(.295,.64),(.295,.68),(.262,.68),(.235,.12),(0,.12)],26),AC); A([cil(.045,.03,12,(.17*math.cos(a),.045,.17*math.sin(a)),(90,40,0)) for a in(.5,2.1,3.7,5.2)],'vernice','#2a2c2e'); A(fog(lambda u,v:(.26*math.sqrt(v)*math.cos(u*6.283),.60+.05*(1-v)+.02*math.sin(u*31),-.26*math.sqrt(v)*math.sin(u*6.283)),16,4,0,80),'vernice','#54201a',.7,0); g=np.random.RandomState(4)
    for i in range(7):
        a=g.uniform(0,6.28); p=np.array([.12*math.cos(a),.62,.12*math.sin(a)]); d=np.array([.45*math.cos(a),1.,.45*math.sin(a)]); L=g.uniform(.20,.34); q=p+d/np.linalg.norm(d)*L; A(fil([tuple(p),tuple((p+q)/2+g.normal(0,.008,3)),tuple(q)],[.017,.013,.019],9),'vernice','#d8c9a8',.9,.6); A([tor([(0,-.026),(.022,-.014),(.026,0),(.022,.014),(0,.026)],10,tuple(q+np.array([s*.018,.006,0]))) for s in(-1,1)],'vernice','#d8c9a8',.9,.6)
    return A
@pezzo
def lavandino():
    """Lavello a pedale con doccetta, sapone e schizzi: lavarsi le mani e' obbligatorio."""
    A=Pezzo(False,fit=.4,raggi=30,R=.5); A([sca(.60,.05,.03,(0,.88,.485),.006),sca(.60,.05,.03,(0,.88,.015),.006)]+[sca(.03,.05,.44,(s*.285,.88,.25),.006) for s in(-1,1)]+[sca(.56,.012,.46,(0,.66,.25),.003),sca(.56,.24,.012,(0,.77,.475),.003),sca(.56,.24,.012,(0,.77,.025),.003)]+[sca(.012,.24,.44,(s*.275,.77,.25),.003) for s in(-1,1)]+[sca(.62,.46,.012,(0,1.13,.008),.003)],AC)
    A(fil([(0,.90,.05),(0,1.18,.05),(0,1.26,.10),(0,1.24,.20),(0,1.18,.22)],.014,10),AC); A(fil([(0,.66,.25),(0,.40,.25),(0,.34,.16),(0,.34,0)],.024,10),'zinco'); A(sca(.11,.20,.09,(.42,1.32,.05),.012),'vernice','#d8d6cc'); A(st('mani',.24,.24,(0,1.62,.012)),'stampe'); return A
def registra(D): D.update(N)
