"""Magazzino e corridoio di servizio. Misure da schede dei produttori: transpallet forche 1150x540 timone 1200, pressa verticale 1700x1075x2499,
muletto elettrico a tre ruote 1797 al tallone delle forche, largo 1060, alto 1980; portapallet campata 2700, profondo 1100. Origine a terra, fronte +Z."""
from modulo import *
from negozio import BL,NE,GO,RO,GI,GR,CR
N={}
def pezzo(f): N[f.__name__]=f; return f
AC='acciaio'; BLU='#27507e'; ARA='#c4561a'
def piani(L,w,h,ry=0,rx=0):                                                        # rettangoli piatti: fori, fessure, cartellini. L = centri
    v=[];t=[]; R_=[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)]
    for c in L: m=Me(R_,[[0,1,2],[0,2,3]]).mv(c,(rx,ry,0)); k=len(v); v+=list(m.v); t+=[[k,k+1,k+2],[k,k+2,k+3]]
    return Me(np.array(v),t)
# ---------------------------------------------------------------- portapallet
HR=4.5; TR=(1.50,3.05)                                                             # altezza dei montanti e quota dei correnti: le stesse in src/reparti.js
@pezzo
def rack_spalla():
    """Spalla del portapallet: due montanti forati, tralicci, piastre a terra, paracolpi giallo davanti."""
    A=Pezzo(fit=.7,raggi=30,R=.6)
    for s in(-1,1):
        z=s*.51; pr=[(-.045,-.035),(.045,-.035),(.045,-.028),(.028,-.018),(.028,.030),(.045,.035),(-.045,.035),(-.028,.030),(-.028,-.018),(-.045,-.028)]
        A(sca(.090,HR,.070,(0,HR/2,z),.006),'vernice',BLU,1.,1.4); A(piani([(x,y,z+s*.0358) for x in(-.025,.025) for y in np.arange(.15,HR-.1,.10)],.012,.030,0 if s>0 else 180),'vernice','#0a0c0f',1.6,occ=False); A(sca(.15,.010,.13,(0,.005,z),.002),'zinco'); A([cil(.012,.020,6,(q*.055,.018,z+s*.045)) for q in(-1,1)],'zinco')
    A([sca(.030,.030,1.0,(0,y,0),.003) for y in(.25,HR-.25)]+[fil([(0,.25+i*.80,-.48*(-1)**i),(0,1.05+i*.80,.48*(-1)**i)],.016,4) for i in range(5)],'vernice',BLU,1.,1.3)
    A(est([(-.085,-.02),(-.075,.075),(.075,.075),(.085,-.02),(.072,-.02),(.064,.064),(-.064,.064),(-.072,-.02)],.42,(0,.21,.56),(-90,0,0),.003).mv((0,0,0)),'vernice',GI,1.1,1.7); A([sca(.154,.05,.004,(0,.12+i*.14,.637),.001,(0,0,28)) for i in range(2)],'vernice',GO,1.2); return A
@pezzo
def rack_campata():
    """Due livelli di correnti arancioni con attacchi, coppiglie e piani in rete; luce 2,7 m."""
    A=Pezzo(False,fit=.8,raggi=26,R=.5); L=2.70
    for y in TR:
        for s in(-1,1): A(est([(-.025,-.12),(.025,-.12),(.025,-.012),(.008,0),(-.025,0)],L-.09,(0,y,s*.51),(0,90 if s<0 else -90,0),.004),'vernice',ARA,.9,1.6); A([sca(.012,.20,.075,(q*(L/2-.047),y-.06,s*.51),.003) for q in(-1,1)],'vernice',ARA,.9,1.6); A([cil(.007,.03,5,(q*(L/2-.06),y-.10,s*.555),(90,0,0)) for q in(-1,1)],'zinco')
        A([sca(.030,.030,1.0,(x,y-.012,0),.002) for x in np.linspace(-1.2,1.2,5)],'zinco'); A([sca(.005,.005,1.02,(x,y+.006,0),0) for x in np.arange(-1.27,1.28,.127)]+[sca(L-.12,.005,.005,(0,y+.010,z),0) for z in np.arange(-.5,.51,.125)],'zinco',occ=False)
    A(st('portata',.42,.20,(0,TR[0]-.066,.5365)),'stampe'); A([sca(.13,.07,.002,(x,TR[0]-.066,.5365),0) for x in(-.95,.95)],'vernice','#f2ecd0'); A(st('codice',.11,.055,(-.95,TR[0]-.066,.5385)),'stampe'); return A
def base(A,l,sm=.002):                                                                     # pallet di servizio: leggero, lungo 1,2 su Z e largo .8 su X
    if l: A([sca(.80,.022,1.20,(0,.133,0),0),sca(.80,.11,1.18,(0,.06,0),0)],'legno','#8f7350'); return
    A([sca(.80,.022,.12,(0,.133,-.54+i*.18),sm,(0,(-1)**i*.5,0)) for i in range(7)]+[sca(.12,.022,1.20,(x,.111,0),0) for x in(-.34,0,.34)]+[sca(.10,.078,.14,(x,.061,z),0) for x in(-.34,0,.34) for z in(-.5,0,.5)]+[sca(.10,.022,1.20,(x,.011,0),0) for x in(-.34,0,.34)],'legno','#b8966a',1.1,.4)
def carico(k,l):
    """Bancale carico, .8 su X e 1,2 su Z. a cartoni, b sacchi, c fusti, d vuoto e scatole sfuse, e cartoni fasciati alti."""
    A=Pezzo(False,fit=9 if l else 1.2,raggi=18 if l else 24,R=.5); g=np.random.RandomState(ord(k)); base(A,l); C=['#ffffff','#e6d2b4','#d2b48c','#f2e4cc']
    if k in'ae':
        for y in range(4 if k=='e' else 3):
            for x in(-.2,.2):
                for z in(-.4,0,.4):
                    if y==(3 if k=='e' else 2) and g.rand()<.35: continue
                    c=(x+g.normal(0,.006),.144+.135+y*.272,z+g.normal(0,.008)); r=(0,g.normal(0,1.6),0); t=C[g.randint(4)]; f=g.rand(); m=sca(.385,.265,.385,c,0 if l else .008,r); A(m,'cartone',t,1.,.5)
                    if not l and f<.6: s=1 if x>0 else -1; A(st(('eterna','fragile','codice')[g.randint(3)],.20,.10,(c[0]+s*.1945,c[1]-.02,c[2]),(0,90*s,0)),'stampe')
                    if not l and abs(z)>.3 and f<.7: s=1 if z>0 else -1; A(st(('eterna','fragile')[g.randint(2)],.22,.11,(c[0],c[1]-.02,c[2]+s*.1945),(0,0 if s>0 else 180,0)),'stampe')
        if k=='e' and not l: A([sca(.815,.016,1.215,(0,.144+q,0),.002) for q in(.35,.80)],'vernice','#1d1f22',.7)
    if k=='b':
        for y in range(5):
            for i in range(3):
                z=-.40+i*.40; c=(g.normal(0,.012),.144+.055+y*.095,z+g.normal(0,.012)); r=g.normal(0,2.4)
                if l: A(sca(.74,.095,.39,c,0,(0,r,0)),'vernice','#cfc3a4'); continue
                n,m_=8,6; q=lambda u,v,s_:(-.385+.77*u,s_*.056*(max(0,1-abs(2*u-1)**5)*max(0,1-abs(2*v-1)**5))**.5*(1+.10*math.sin(u*9+v*7+i+y)),-.20+.40*v)
                A([fog(lambda u,v:q(u,1-v,1),n,m_,ang=80).mv(c,(0,r,0)),fog(lambda u,v:q(u,v,-1),n,m_,ang=80).mv(c,(0,r,0))],'vernice',('#e0d4b6','#d6c8a6')[y%2],1.5,0)
        if not l: A([st('eterna',.34,.17,(.02,.144+.115+.38,-.4+i*.4),(-90,90,0)) for i in range(3)],'stampe')
    if k=='c':
        for x in(-.2,.2):
            for z in(-.3,.3): A(tor([(0,.0),(.185,0),(.195,.02),(.195,.26),(.202,.275),(.195,.29),(.195,.56),(.202,.575),(.195,.59),(.195,.84),(.185,.86),(.175,.845),(0,.845)] if not l else [(0,0),(.195,0),(.195,.86),(0,.86)],8 if l else 18,(x,.146,z)),'vernice',('#2a5c92','#2f6a4c')[int(x>0 and z>0)],.9,1.3)
        if not l: A([cil(.028,.02,10,(x+.1,.998,z)) for x in(-.2,.2) for z in(-.3,.3)],'vernice',GO); A(st('teschio',.16,.16,(.398,.62,.3),(0,90,0)),'stampe')
    if k=='d':
        for x,z,s,t in((-.17,-.3,1.,0),(.18,-.34,.85,1),(-.14,.22,1.1,2),(-.16,-.28,.8,3)): A(sca(.36*s,.27*s,.40*s,(x,.144+.135*s+(.27 if t==3 else 0),z),0 if l else .008,(0,t*17-9,0)),'cartone',C[t],1.,.5)
    return A
for k_ in'abcde':
    for l_ in(0,1): N[f'carico_{k_}'+'_l'*l_]=(lambda k=k_,l=l_:carico(k,l))
@pezzo
def pallet_pila():
    """Otto pallet vuoti, impilati storti."""
    A=Pezzo(fit=1.4,raggi=26,R=.6); g=np.random.RandomState(8)
    for i in range(8):
        B=Pezzo(); base(B,0,0)
        for m,*r in B.P: A.P.append((m.mv((g.normal(0,.018),i*.146,g.normal(0,.02)),(0,g.normal(0,2.2),0)),*r))
    return A
# ---------------------------------------------------------------- mezzi
def ruota(r,w,c,rot=(0,0,90),t='#1b1c1e',n=16): return cil(r,w,n,c,rot,.006)
@pezzo
def transpallet():
    """Transpallet manuale: forche verso +Z, timone verso -Z."""
    A=Pezzo(fit=.5,raggi=32,R=.5); y=.11
    for s in(-1,1): A(est([(-.08,-.045),(-.074,-.045),(-.072,-.004),(.072,-.004),(.074,-.045),(.08,-.045),(.08,.004),(.07,.008),(-.07,.008),(-.08,.004)],1.08,(s*.19,y,.60),(0,0,0)),'vernice',RO,.8,1.7); A(est([(0,-.045),(.10,-.012),(.10,.0),(0,.008)],.156,(s*.19,y,1.14),(0,-90,0),.003),'vernice',RO,.8,1.7); A([ruota(.040,.07,(s*.19,.040,z)) for z in(.96,1.05)],'vernice','#c8b48a',.8); A(sca(.02,.03,.30,(s*.19,.06,.92),.004),'zinco')
    A(est([(-.27,.07),(.27,.07),(.27,.16),(.12,.34),(.10,.46),(-.10,.46),(-.12,.34),(-.27,.16)],.05,(0,0,.06),(0,0,0),.010),'vernice',RO,.8,1.6); A(sca(.50,.10,.14,(0,.13,.02),.012),'vernice',RO,.8,1.5); A([cil(.045,.22,14,(0,.30,-.05)),cil(.028,.20,12,(0,.47,-.05))],AC); A(cil(.075,.09,16,(0,.20,-.05)),'vernice',NE); A([ruota(.10,.05,(s*.075,.10,-.05)) for s in(-1,1)],'vernice','#26282a',1.3); A(cil(.018,.22,8,(0,.10,-.05),(0,0,90)),'zinco')
    A(fil([(0,.42,-.09),(0,.62,-.19),(0,1.06,-.32)],.022,10),'vernice',RO,.8,1.4); a=[(-.05,1.06,-.32),(-.13,1.10,-.332),(-.155,1.17,-.352),(-.13,1.23,-.37),(0,1.245,-.374),(.13,1.23,-.37),(.155,1.17,-.352),(.13,1.10,-.332),(.05,1.06,-.32)]; A(fil(a,.015,8),'vernice',NE,1.4); A(sca(.13,.05,.05,(0,1.075,-.325),.012,(-16,0,0)),'vernice',NE,1.2); A(fil([(.03,1.09,-.34),(.05,1.15,-.37),(.045,1.18,-.375)],.006,5),AC); A(st('portata',.20,.09,(0,.40,.0865)),'stampe'); return A
@pezzo
def muletto():
    """Carrello elevatore elettrico a tre ruote, forche verso +Z: contrappeso, tettuccio, sedile spaccato, montante con catene."""
    A=Pezzo(fit=.45,raggi=38,R=.7); G='#c99a1c'
    prof=[(-1.02,.16),(-.96,.12),(.55,.12),(.60,.18),(.60,.42),(.36,.46),(.34,.44),(-.18,.44),(-.22,.50),(-.24,.92),(-.30,.98),(-.86,.98),(-.98,.90),(-1.06,.62),(-1.07,.30)]; A(est(prof,.98,(0,0,0),(0,-90,0),.030),'vernice',G,.8,1.6)
    A(est([(-1.09,.30),(-1.03,.18),(-.66,.18),(-.66,.88),(-.94,.88),(-1.06,.66)],1.02,(0,0,0),(0,-90,0),.04),'vernice','#33363a',1.2,1.3); A([sca(.50,.02,.010,(0,.44+i*.06,-1.075+.012*i),.003) for i in range(5)],'vernice',GO); A(sca(.94,.012,.52,(0,.452,.09),.003),'mandorlata' if 0 else 'vernice','#202224',1.6)
    for s in(-1,1): A([cil(.23,.17,24,(s*.44,.23,.38),(0,0,90),.02)],'vernice','#1b1c1e',1.5); A([cil(.13,.012,16,(s*.531,.23,.38),(0,0,90)),cil(.05,.03,12,(s*.535,.23,.38),(0,0,90))],'vernice','#b9b4a2'); A(est([(.05,.30),(.60,.30),(.60,.50),(.52,.56),(.14,.56),(.05,.46)],.03,(s*.51,0,0),(0,-90,0),.008),'vernice',G,.8,1.7); A(ruota(.18,.14,(s*.09,.18,-.72)),'vernice','#1b1c1e',1.5)
    A([fil([(s*.44,.50,.52),(s*.44,1.0,.46),(s*.41,1.88,.30)],.024,8) for s in(-1,1)]+[fil([(s*.42,.94,-.80),(s*.41,1.40,-.82),(s*.41,1.88,-.66)],.024,8) for s in(-1,1)],'vernice','#26282b',1.,1.6); A([sca(.88,.045,.05,(0,1.90,z),.008) for z in(.30,-.66)]+[sca(.05,.045,1.0,(s*.415,1.90,-.18),.008) for s in(-1,1)]+[sca(.78,.016,.045,(0,1.905,z),.004) for z in np.linspace(-.52,.16,6)],'vernice','#26282b',1.,1.5)
    A(sca(.46,.10,.44,(0,1.03,-.44),.035),'vernice','#1d1e20',1.5); A(sca(.44,.46,.10,(0,1.28,-.68),.035,(-10,0,0)),'vernice','#1d1e20',1.5); A([fog(lambda u,v:(.02+.17*u,1.083+.006*math.sin(u*14),-.40+.035*(v-.5)*(1-abs(2*u-1))),6,2,.001)],'vernice','#c9a94e',1.5)
    A(sca(.40,.50,.12,(0,.72,.46),.02,(-10,0,0)),'vernice','#33363a',1.2); A(fil([(0,.94,.40),(0,1.04,.30)],.024,8),'vernice',NE); a=np.linspace(0,2*np.pi,20,endpoint=False); W_=Me; A([fil([(.15*math.cos(q),0,.15*math.sin(q)) for q in a],.013,6,True).mv((0,1.06,.28),(-34,0,0))]+[fil([(0,0,0),(.15*math.cos(q),0,.15*math.sin(q))],.009,5).mv((0,1.05,.283),(-34,0,0)) for q in(1.57,3.7,5.7)],'vernice',NE,1.3); A([fil([(.17+i*.045,.94,.42),(.175+i*.045,1.06,.37)],.007,5) for i in range(3)],'zinco'); A([tor([(0,-.014),(.013,0),(0,.014)],8,(.175+i*.045,1.065,.368)) for i in range(3)],'vernice',RO)
    for s in(-1,1): A([sca(.07,1.86,.09,(s*.29,1.05,.70),.008)],'vernice','#2a2c2f',.9,1.6); A([sca(.05,1.80,.06,(s*.225,1.10,.72),.006)],'zinco'); A(cil(.028,1.70,10,(s*.16,1.0,.69)),AC); A(sca(.035,1.55,.012,(s*.10,1.02,.735),.002),'vernice','#1a1a1a',1.2)
    A([sca(.66,.06,.08,(0,y,.70),.008) for y in(.14,1.95)],'vernice','#2a2c2f',.9,1.5); A([sca(.94,.09,.035,(0,y,.80),.006) for y in(.24,.56)],'vernice','#2a2c2f',1.,1.5); A([sca(.03,.72,.03,(x,.86,.80),.005) for x in np.linspace(-.44,.44,6)]+[sca(.94,.035,.03,(0,1.22,.80),.005)],'vernice','#2a2c2f',1.,1.4)
    for s in(-1,1): A(est([(-.005,.62),(-.03,.60),(-.03,.045),(0,.03),(.98,.032),(1.0,.038),(.98,.050),(.04,.075),(.012,.10),(.008,.62)][::-1],.10,(s*.24,0,.835),(0,-90,0),.003),'vernice','#24262a',.8,1.9)
    A([cil(.05,.03,14,(s*.36,1.76,.36),(90,0,0)) for s in(-1,1)],'vernice',GO); A([cil(.040,.006,14,(s*.36,1.76,.378),(90,0,0)) for s in(-1,1)],'vernice','#e8e6d8',.3); A(tor([(0,0),(.045,0),(.045,.06),(.03,.09),(0,.095)],12,(-.30,1.925,-.60)),'vernice','#d8741c',.4); A([st('portata',.30,.14,(.4925,.72,-.55),(0,90,0)),st('portata',.30,.14,(-.4925,.72,-.55),(0,-90,0)),st('eterna',.40,.20,(0,.68,-1.079),(-6,180,0))],'stampe'); return A
@pezzo
def roll():
    """Roll container 800x720x1700: base, tre sponde in filo, cinghia, ruote girevoli."""
    A=Pezzo(fit=9,raggi=22,R=.5); w,d,H=.80,.72,1.68; A(sca(w,.05,d,(0,.17,0),.008),'zinco'); A([cil(.055,.032,12,(x,.055,z),(90,25*i,0)) for i,(x,z) in enumerate(((-.33,-.29),(.33,-.29),(-.33,.29),(.33,.29)))],'vernice','#5a5d60',1.3); A([sca(.07,.05,.06,(x,.125,z),.006) for x in(-.33,.33) for z in(-.29,.29)],'zinco')
    A([fil([(-w/2,.19,-d/2),(-w/2,H,-d/2),(w/2,H,-d/2),(w/2,.19,-d/2)],.013,6)]+[fil([(s*w/2,.19,-d/2+.02),(s*w/2,H,-d/2+.02),(s*w/2,H,d/2),(s*w/2,.19,d/2)],.013,6) for s in(-1,1)],'zinco'); A([sca(.006,H-.24,.006,(x,.94,-d/2),0) for x in np.arange(-.32,.33,.08)]+[sca(w,.006,.006,(0,y,-d/2),0) for y in(.5,.9,1.3)]+[sca(.006,H-.24,.006,(s*w/2,.94,z),0) for s in(-1,1) for z in np.arange(-.26,.29,.09)]+[sca(.006,.006,d,(s*w/2,y,0),0) for s in(-1,1) for y in(.5,.9,1.3)],'zinco',occ=False)
    A(fog(lambda u,v:(-w/2+w*u,1.02-.05*math.sin(math.pi*u)+.045*v,d/2+.012+.012*math.sin(u*6)),8,2,.002),'vernice',RO,1.3); g=np.random.RandomState(6); y=.195
    for i in range(4): h=g.uniform(.24,.36); A(sca(g.uniform(.5,.7),h,g.uniform(.45,.6),(g.normal(0,.02),y+h/2,g.normal(0,.02)),.008,(0,g.normal(0,4),0)),'cartone',('#ffffff','#e6d2b4','#d2b48c')[i%3],1.,.5); y+=h+.002
    A(st('eterna',.36,.18,(0,.34,.32)),'stampe'); return A
@pezzo
def pressa():
    """Pressa per cartone 1,70 x 1,07 x 2,50: camera aperta con la balla a meta', piatto, cilindro, quadro. Dalla balla spunta una manica rossa."""
    A=Pezzo(fit=.45,raggi=38,R=.8); V_='#3f6a52'; A([sca(.14,2.10,1.02,(s*.78,1.05,0),.012) for s in(-1,1)]+[sca(1.42,2.06,.10,(0,1.05,-.46),.010),sca(1.70,.16,1.05,(0,.08,0),.012),sca(1.70,.22,.95,(0,2.10,0),.014)],'vernice',V_,1.,1.5); A([sca(.05,2.0,.05,(s*.86,1.05,.30),.006) for s in(-1,1)],'vernice',V_,1.,1.4)
    A(sca(1.42,.78,.07,(0,.56,.47),.012),'vernice',V_,1.,1.7); A([sca(1.42,.05,.05,(0,y,.52),.006) for y in(.24,.56,.88)]+[sca(.05,.74,.05,(x,.56,.52),.006) for x in(-.5,0,.5)],'vernice',V_,1.,1.7); A([cil(.026,.16,10,(-.72,y,.52)) for y in(.34,.78)],'zinco'); A(fil([(.60,.72,.52),(.72,.72,.58),(.80,.60,.60)],.018,8),'vernice',RO)
    A(sca(1.38,.10,.84,(0,1.62,0),.012),'vernice','#7b8380',1.,1.6); A([cil(.075,.44,16,(0,1.86,0)),cil(.10,.30,18,(0,2.35,0))],AC); A(cil(.13,.10,18,(0,2.22,0)),'vernice',NE); A([sca(.06,.40,.06,(s*.5,1.84,0),.006) for s in(-1,1)],'zinco'); A(sca(.60,.26,.50,(-.45,2.33,-.10),.02),'vernice','#55605a',1.1); A([sca(.42,.012,.004,(-.45,2.27+i*.03,.152),.001) for i in range(5)],'vernice',GO)
    g=np.random.RandomState(12); y=.17
    for i in range(24): h=g.uniform(.030,.052); A(sca(1.36+g.normal(0,.02),h,.82+g.normal(0,.03),(g.normal(0,.01),y+h/2,g.normal(-.0,.012)),.004,(g.normal(0,.5),0,g.normal(0,.6))),'cartone',('#ffffff','#e6d2b4','#d2b48c','#c2a47c')[i%4],1.,.8); y+=h*.92
    for i in range(7): A(fog(lambda u,v,i=i,q=g.uniform(-.55,.5),a=g.uniform(.18,.34):(q+a*u,y+.02+.10*v*(1+.4*math.sin(u*5+i)),-.32+.10*i+.10*v),4,3,.005),'cartone','#e0caa4',1.,.6)
    A(fil([(-.30,y+.03,.30),(-.27,y+.055,.43),(-.24,y+.02,.535),(-.23,y-.09,.60),(-.225,y-.20,.605)],[.060,.058,.052,.046,.040],12),'vernice','#8c1c18',1.7,0); A(fil([(-.225,y-.195,.605),(-.224,y-.235,.604)],.043,12),'vernice','#6e1411',1.7,0)
    A(sca(.30,.44,.10,(.70,1.42,.55),.012),'vernice','#b9b6aa'); A(cil(.032,.03,14,(.70,1.53,.61),(90,0,0)),'vernice',RO); A(cil(.022,.02,12,(.63,1.36,.605),(90,0,0)),'vernice','#2f7a4a'); A(cil(.022,.02,12,(.77,1.36,.605),(90,0,0)),'vernice',GO); A(sca(.012,.012,.006,(.70,1.44,.603),.002),'rossa'); A([st('mani',.24,.24,(-.45,1.95+.0,.4815)) if 0 else st('mani',.20,.20,(-.62,2.10,.4785)),st('tensione',.18,.18,(-.36,2.10,.4785)),st('teschio',.18,.18,(.62,2.10,.4785))],'stampe'); A(st('attenti',1.1,.13,(0,.50,.506)),'stampe'); return A
@pezzo
def balla():
    """Balla di cartone pressato con reggette, 1,2 x .8 x .75."""
    A=Pezzo(fit=9,raggi=26,R=.5); g=np.random.RandomState(31); y=.0
    for i in range(18): h=g.uniform(.034,.052); A(sca(1.18+g.normal(0,.025),h,.78+g.normal(0,.03),(g.normal(0,.012),y+h/2,g.normal(0,.012)),.005,(0,g.normal(0,1.),g.normal(0,.7))),'cartone',('#ffffff','#e6d2b4','#cdae84','#bb9c74')[g.randint(4)],1.,.8); y+=h*.95
    A([fil([(x,-.0,-.41),(x,y+.004,-.41),(x,y+.004,.41),(x,-.0,.41)],.005,4) for x in(-.42,-.14,.14,.42)],'vernice',NE,.6); return A
@pezzo
def scala_ruote():
    """Scala a palchetto con ruote: sei gradini, corrimano, pianerottolo a 1,5 m. Sale verso -Z."""
    A=Pezzo(fit=.8,raggi=26,R=.5); n=6
    for i in range(n): y=.25*(i+1); z=.75-.20*i; A(sca(.58,.030,.20 if i<n-1 else .55,(0,y,z-(.17 if i==n-1 else 0)),.004),'zinco'); A([sca(.56,.004,.012,(0,y+.017,z+.06-.03*k),0) for k in range(4)],'vernice',GO,1.6)
    for s in(-1,1): A([fil([(s*.31,.04,.90),(s*.31,1.50,-.27)],.020,8),fil([(s*.31,.06,-.55),(s*.31,2.45,-.55)],.020,8),fil([(s*.31,.95,.88),(s*.31,2.40,-.22),(s*.31,2.45,-.32),(s*.31,2.45,-.55)],.018,8),fil([(s*.31,.95,.88),(s*.31,.05,.88)],.018,8),fil([(s*.31,.10,.86),(s*.31,.10,-.55)],.018,8),fil([(s*.31,1.95,-.0),(s*.31,1.95,-.55)],.014,6)],'vernice',GI,1.,1.7); A([cil(.06,.03,12,(s*.34,.06,z),(0,0,90)) for z in(.86,-.55)],'vernice','#26282a',1.3)
    A([fil([(-.31,y,-.55),(.31,y,-.55)],.016,8) for y in(.10,1.0,1.95,2.45)],'vernice',GI,1.,1.6); A(st('portata',.24,.10,(0,1.505,.0),(-90,0,0)),'stampe') if 0 else None; return A
@pezzo
def portone():
    """Portone sezionale della baia di carico, 3,4 x 3,3 m, sul muro: pannelli, oblo', guarnizioni, respingenti, semaforo. y=0 terra, schiena a z=0."""
    A=Pezzo(fit=.5,raggi=36,R=.8); w=3.2
    for i in range(5): y=.31+i*.61; A(sca(w,.60,.05,(0,y,.045),.012),'vernice','#a7aca8',1.,1.5); A([sca(w-.02,.012,.012,(0,y+q,.072),.003) for q in(-.18,-.06,.06,.18)],'vernice','#8f9591')
    for x in(-1.05,0,1.05): A(sca(.54,.30,.03,(x,1.84,.068),.012),'vernice',GO); A(sca(.46,.22,.012,(x,1.84,.084),.004),'vernice','#0c1216',.10,0,0)
    A([sca(.16,3.26,.12,(s*1.68,1.63,.06),.010) for s in(-1,1)]+[sca(3.52,.20,.14,(0,3.20,.07),.010)],'vernice','#4b5250',1.,1.5); A([sca(.10,3.0,.10,(s*1.55,1.5,.11),.02) for s in(-1,1)],'vernice',NE,1.5); A([sca(.24,.52,.16,(s*1.95,.42,.08),.03) for s in(-1,1)],'vernice','#18191a',1.6)
    for s in(-1,1): A([sca(.05,.13,.004,(s*1.68,.18+i*.26,.121),.001,(0,0,35)) for i in range(5)],'vernice',GI,1.2)
    A([sca(.30,.05,.05,(0,.16,.095),.012)],AC); A(sca(.18,.42,.12,(2.15,1.90,.06),.012),'vernice',GO); A(cil(.055,.03,16,(2.15,2.01,.13),(90,0,0)),'rossa'); A(cil(.055,.03,16,(2.15,1.80,.13),(90,0,0)),'vernice','#16351f',.4); A(st('attenti',1.6,.20,(0,2.45,.0725)),'stampe'); return A
@pezzo
def bacheca_turni():
    """Bacheca di sughero coi turni, vetrinetta scheggiata, luce sopra: 1,5 x 1,0. Origine al centro, schiena a z=0."""
    A=Pezzo(False,fit=9,raggi=26,R=.4); A(sca(1.5,1.0,.02,(0,0,.012),.002),'cartone','#c79a64',1.2,0); A([sca(1.56,.05,.05,(0,s*.5,.025),.006) for s in(-1,1)]+[sca(.05,1.04,.05,(s*.76,0,.025),.006) for s in(-1,1)],AC); g=np.random.RandomState(5)
    for n,x,y,w,h in(('turni',-.34,.18,.62,.31),('turni',-.36,-.20,.62,.31),('foglio',.14,.24,.22,.30),('foglio2',.40,.20,.22,.30),('orari',.30,-.12,.46,.22),('locandina1',.62,.16,.20,.30),('foglio',.16,-.36,.20,.24),('foglio2',.60,-.34,.20,.22)): r=g.normal(0,2.4); A(fog(lambda u,v,x=x,y=y,w=w,h=h:(x+(u-.5)*w,y+(v-.5)*h,.0245+.010*(1-v)**3*(.5+u)),2,4,ang=80),'vernice','#eee8d6',1.3,0) if 0 else None; A(st(n,w,h,(x,y,.026+.001*len(n)),(0,0,r)),'stampe'); A(tor([(0,0),(.008,0),(.006,.010),(0,.012)],6,(x,y+h/2-.02,.030),(90,0,0)),'vernice',RO,.5)
    return A
# ---------------------------------------------------------------- corridoio
@pezzo
def armadietti():
    """Tre armadietti a due ante, 90x50x180: feritoie, lucchetti, targhette, un'anta socchiusa con dentro una felpa."""
    A=Pezzo(fit=.45,raggi=34,R=.6); T_='#6f7f86'; A([sca(.90,.02,.48,(0,y,0),.003) for y in(.10,.95,1.79)]+[sca(.90,1.70,.015,(0,.95,-.235),.002)]+[sca(.018,1.70,.48,(x,.95,0),.003) for x in(-.441,-.15,.15,.441)],'vernice',T_,1.,1.4); A([sca(.03,.10,.03,(x,.05,z),.003) for x in(-.42,.42) for z in(-.2,.2)],'vernice',GO)
    g=np.random.RandomState(2)
    for i in range(3):
        for j in range(2):
            x,y=-.298+i*.298,.52+j*.85; ap=(i,j)==(1,1); B=[sca(.282,.80,.018,(0,0,0),.004)]; C_=[sca(.16,.006,.004,(0,q,.0095),.001) for q in(.30,.32,.34,-.30,-.32,-.34)]; D_=[sca(.03,.05,.012,(.105,-.02,.012),.004)]; L=[fil([(.105-.008,-.05,.022),(.105-.008,-.030,.022),(.105+.008,-.030,.022),(.105+.008,-.05,.022)],.0025,4),sca(.030,.030,.014,(.105,-.064,.022),.004)]
            f=(lambda m:m.mv((.141,0,0)).mv((x-.141,y,.236),(0,-38,0))) if ap else (lambda m,q=g.normal(0,.5):m.mv((x,y,.236),(0,q,0)))
            A([f(m) for m in B],'vernice',T_,1.,1.7); A([f(m) for m in C_],'vernice','#14181a',1.3,occ=False); A([f(m) for m in D_],'zinco'); 
            if not ap and g.rand()<.8: A([f(m) for m in L],AC if g.rand()<.5 else 'zinco')
            A(f(sca(.06,.03,.002,(-.08,.22,.010),0)),'vernice','#e6dfc8')
    A(fog(lambda u,v:((u-.5)*(.17+.05*v)+.0,1.66-.55*v,.02+.05*math.sin(u*11+1)*(.3+v)*.5-.03*abs(u-.5)),14,8,.004,80),'vernice','#8c1c18',1.7,0); A(st('uomo',.11,.055,(.298,1.62,.2465)),'stampe'); return A
@pezzo
def panca():
    """Panca da spogliatoio, 1,5 m, listelli consumati e gambe in tubo."""
    A=Pezzo(fit=.7); A([sca(1.5,.028,.085,(0,.44,z),.006,(0,0,g_)) for z,g_ in((-.10,.2),(0,0),(.10,-.3))],'legno','#b48c5c',1.,1.); A([fil([(x,.42,-.13),(x,.05,-.15),(x,.015,-.15)],.014,8) for x in(-.6,.6)]+[fil([(x,.42,.13),(x,.05,.15),(x,.015,.15)],.014,8) for x in(-.6,.6)]+[fil([(x,.42,-.14),(x,.42,.14)],.014,8) for x in(-.6,.6)]+[fil([(-.6,.14,0),(.6,.14,0)],.012,8),fil([(-.6,.14,-.14),(-.6,.14,.14)],.012,8),fil([(.6,.14,-.14),(.6,.14,.14)],.012,8)],'vernice','#3c4245',1.,1.5); return A
@pezzo
def tubi_muro():
    """Fascio di tubi a parete, 2,4 m lungo X: mandata coibentata, due tubi d'acciaio, guaina, staffe e flange. Schiena a z=0, y=0 il centro del fascio."""
    A=Pezzo(False,fit=9,raggi=24,R=.5); w=1.2; A(fil([(-w,.18,.17),(w,.18,.17)],.095,12,cap=False),'vernice','#9aa09c',1.3,.6); A([cil(.0975,.03,12,(x,.18,.17),(0,0,90)) for x in(-.9,.1)],'zinco'); A(fil([(-w,-.05,.12),(w,-.05,.12)],.040,8,cap=False),'vernice','#7a2a20',1.,1.); A(fil([(-w,-.19,.10),(w,-.19,.10)],.030,8,cap=False),'vernice','#4d6a72',1.,1.); A([cil(.072,.018,10,(.5+q,-.05,.12),(0,0,90)) for q in(-.012,.012)],'vernice','#7a2a20'); A([cil(.008,.05,5,(.5,-.05+.056*math.cos(a),.12+.056*math.sin(a)),(0,0,90)) for a in np.arange(4)*np.pi/2+.4],'zinco')
    for x in(-.7,.7): A([sca(.04,.62,.02,(x,-.0,.012),0)]+[sca(.04,.012,.24,(x,y,.12),0) for y in(.075,-.098,-.228)],'zinco')
    A(fil([(-w,-.27,.03),(-.4,-.275,.03),(.3,-.262,.03),(w,-.27,.03)],.012,6,cap=False),'vernice',GO,1.4); return A
@pezzo
def valvole():
    """Colonna con volantino, manometro e rubinetto, da terra a 4,2 m. Schiena a z=0."""
    A=Pezzo(fit=.7,raggi=30,R=.5); r='#7a2a20'; A(fil([(0,0,.16),(0,4.2,.16)],.055,12),'vernice',r,1.,1.1); A([cil(.10,.022,14,(0,y+q,.16)) for y in(1.05,1.52,3.0) for q in(-.013,.013)],'vernice',r); A(tor([(.06,0),(.10,.06),(.11,.14),(.10,.22),(.06,.28)],14,(0,1.14,.16)),'vernice','#5a2018',1.,1.2); A(cil(.030,.18,10,(0,1.28,.30),(90,0,0)),AC); a=np.linspace(0,2*np.pi,20,endpoint=False); A(fil([(.13*math.cos(q),1.28+.13*math.sin(q),.40) for q in a],.013,6,True),'vernice',RO,1.,1.6); A([fil([(0,1.28,.40),(.13*math.cos(q),1.28+.13*math.sin(q),.40)],.009,5) for q in np.arange(5)*2*np.pi/5],'vernice',RO,1.,1.4)
    A(fil([(0,1.85,.16),(0,1.85,.26),(0,1.92,.28)],.010,6),'vernice','#b8944e'); A(cil(.060,.035,20,(0,1.98,.28),(90,0,0)),'vernice',GO); A(cil(.053,.004,20,(0,1.98,.299),(90,0,0)),'vernice','#eae6d4',.3); A([sca(.004,.040,.002,(.012,1.992,.3025),0,(0,0,-38))],'vernice',RO); A(piani([(.042*math.cos(q),1.98+.042*math.sin(q),.3022) for q in np.linspace(-.6,3.7,10)],.004,.004),'vernice',GO); A([sca(.18,.03,.10,(0,y,.05),.004) for y in(.4,2.4,3.8)],'zinco'); A(fil([(0,.55,.16),(.16,.55,.16),(.16,.55,.24),(.16,.47,.26)],.016,8),'vernice','#b8944e',.8); A(sca(.07,.012,.02,(.16,.59,.22),.004),'vernice',RO); return A
@pezzo
def quadro_grande():
    """Armadio elettrico a due ante, 1,2 x .35 x 2,1 con zoccolo, spie, sezionatore, canalina e cavi che salgono."""
    A=Pezzo(fit=.45,raggi=34,R=.6); T_='#a9aba0'; A(sca(1.2,2.0,.32,(0,1.10,.17),.008),'vernice',T_,1.,1.3); A(sca(1.16,.10,.28,(0,.05,.17),.004),'vernice',NE); A([sca(.575,1.90,.02,(s*.295,1.10,.338),.006) for s in(-1,1)],'vernice',T_,1.,1.6); A([sca(.03,.14,.022,(s*.045,1.10,.355),.006) for s in(-1,1)],'vernice',GO); A([sca(.30,.010,.004,(s*.30,.35+i*.03,.349),.001) for s in(-1,1) for i in range(6)],'vernice','#17191a',1.3,occ=False)
    A([cil(.014,.018,10,(-.46+.07*i,1.82,.354),(90,0,0)) for i in range(5)],'vernice','#26282b'); A([cil(.010,.008,10,(-.46+.07*i,1.82,.364),(90,0,0)) for i in(0,3)],'rossa'); A([cil(.010,.008,10,(-.46+.07*i,1.82,.364),(90,0,0)) for i in(1,2,4)],'vernice','#2d6b3c',.3); A(sca(.18,.10,.012,(.32,1.80,.352),.004),'vernice',GO); A(st('temperatura',.16,.07,(.32,1.80,.3595)),'led'); A(sca(.09,.09,.02,(-.12,1.60,.352),.004),'vernice',GI); A(sca(.022,.075,.03,(-.12,1.60,.372),.006,(0,0,20)),'vernice',RO); A([st('tensione',.24,.24,(-.32,1.42,.3495)),st('teschio',.18,.18,(.32,1.44,.3495))],'stampe')
    g=np.random.RandomState(4); A([fil([(-.4+.1*i,2.08,.17),(-.4+.1*i+g.normal(0,.02),2.9,.14+g.normal(0,.01)),(-.4+.1*i,3.8,.10),(-.4+.1*i,5.2,.10)],.012+.004*(i%2),6) for i in range(9)],'vernice','#1d1f22',1.4); A([sca(1.0,.03,.03,(0,y,.06),.003) for y in(2.7,3.6,4.5)],'zinco'); return A
@pezzo
def porta_rei():
    """Porta tagliafuoco chiusa, 1,2 x 2,15 con maniglione, oblo' retinato, cerniere e strisciate di carrello. Schiena a z=0."""
    A=Pezzo(fit=.45,raggi=32,R=.6); T_='#7f8b86'; A([sca(.09,2.2,.12,(s*.645,1.1,.06),.006) for s in(-1,1)]+[sca(1.38,.09,.12,(0,2.20,.06),.006)],'vernice','#4b5250',1.,1.6); A(sca(1.19,2.14,.055,(0,1.08,.045),.004),'vernice',T_,1.,1.6); A(sca(1.12,.32,.004,(0,.20,.0745),.001),AC); A(sca(.36,.36,.02,(.0,1.66,.076),.006),'vernice','#4b5250'); A(sca(.29,.29,.006,(0,1.66,.085),.001),'vernice','#0d1417',.12,0,0); A([sca(.0015,.29,.001,(x,1.66,.0885),0) for x in np.arange(-.12,.13,.03)]+[sca(.29,.0015,.001,(0,1.66+x,.0885),0) for x in np.arange(-.12,.13,.03)],'zinco',occ=False)
    A([sca(.07,.12,.08,(s*.46,1.02,.11),.012) for s in(-1,1)],'vernice',NE); A(fil([(-.46,1.02,.155),(.46,1.02,.155)],.018,10),'vernice',RO,.8,1.5); A([cil(.016,.13,10,(-.60,y,.09)) for y in(.35,1.85)],'zinco'); A([st('uscita',.36,.18,(0,2.0,.0745)),st('uomo',.30,.15,(0,1.34,.0745))],'stampe'); return A
bul=lambda c,r=.009,h=.007,rot=(0,0,0):cil(r,h,6,c,rot,.0012)
def _anta(s):
    """Battente tagliafuoco 1,81 x 2,93, spesso 62 mm: cardini nell'origine, si estende verso s*X. +Z lato a spingere col maniglione, -Z leva e chiudiporta."""
    A=Pezzo(fit=.6,raggi=30,R=.5); R_='#8a2620'; X=lambda x:s*x; A(sca(1.81,2.93,.062,(X(.905),1.485,0),.005),'vernice',R_,1.,1.7)
    for z in(-1,1):
        q=(0,0 if z>0 else 180,0); f=z*.031
        A([telaio(w,h,[(0,-.004),(.006,.010),(.030,.010),(.036,-.004)],(0,0,0)).mv((0,0,0),q).mv((X(cx),cy,f)) for w,h,cx,cy in((1.52,.52,.905,.72),(.98,1.42,.64,1.98))],'vernice',R_,1.,1.6)
        A(sca(1.72,.34,.003,(X(.905),.20,f+z*.0015),.001),AC,'#c9cdcc',1.2,1.); A([bul((X(x),y,f+z*.003),.006,.004,(z*90,0,0)) for x in(.08,.50,.905,1.31,1.73) for y in(.055,.345)],AC,occ=False)
        A(telaio(.32,.92,[(0,-.004),(.004,.020),(.034,.020),(.042,-.004)],(0,0,0)).mv((0,0,0),q).mv((X(1.46),1.88,f)),'vernice','#3d4341',.9,1.4); A(sca(.32,.92,.004,(X(1.46),1.88,f+z*.001),0),'vernice','#0d1417',.12,0,0)
        A([sca(.0016,.92,.001,(X(1.46+x),1.88,f+z*.0035),0) for x in np.arange(-.135,.14,.045)]+[sca(.32,.0016,.001,(X(1.46),1.88+y,f+z*.0035),0) for y in np.arange(-.42,.43,.07)],'zinco',occ=False)
    A(sca(1.80,.035,.012,(X(.905),.024,.036),.002),'vernice',GO,1.5); A([cil(.015,.17,10,(0,y,-.026)) for y in(.32,1.50,2.66)],'zinco')
    A([sca(.075,.17,.075,(X(x),1.0,.068),.012) for x in(.20,1.62)],'vernice',NE,.9); A(fil([(X(.20),1.0,.135),(X(1.62),1.0,.135)],.019,12),AC); A([sca(.055,.05,.07,(X(x),1.0,.118),.010) for x in(.20,1.62)],'vernice',NE,.9); A(sca(.09,.09,.05,(X(1.62),1.0,.10),.012),'vernice',RO,.8)
    A(sca(.048,.25,.009,(X(1.72),1.02,-.035),.003),AC); A(fil([(X(1.72),1.06,-.036),(X(1.72),1.06,-.078),(X(1.70),1.06,-.088),(X(1.585),1.055,-.088)],.010,8),AC); A(cil(.011,.012,10,(X(1.72),.955,-.040),(90,0,0)),AC)
    A(sca(.27,.062,.048,(X(.34),2.80,-.055),.008),'vernice','#8d928e',.9); A([cil(.012,.03,10,(X(.40),2.80-.045,-.055)),*[sca(.30,.007,.020,(X(.40+.13),2.75,-.062),.002,(0,s*6,0))]],'zinco')
    A(st('uscita',.40,.20,(X(.64),1.62,.0325)),'stampe'); return A
@pezzo
def anta_sx(): return _anta(1)
@pezzo
def anta_dx(): return _anta(-1)
@pezzo
def telaio_tf():
    """Telaio in lamiera per la porta a due battenti nel vano da 4 m, alto 3,2, con soglia e guarnizione."""
    A=Pezzo(fit=.5,raggi=30,R=.5); c='#4b5250'; A([sca(.165,3.2,.17,(s*1.9175,1.6,0),.008) for s in(-1,1)]+[sca(3.68,.24,.17,(0,3.08,0),.008)],'vernice',c,1.,1.6); A([sca(.022,2.96,.03,(s*1.826,1.48,.050),.002) for s in(-1,1)]+[sca(3.66,.022,.03,(0,2.965,.050),.002)],'vernice',GO,1.4)
    A(sca(3.67,.006,.17,(0,.003,0),.001),AC,'#b9bdbb',1.2,1.); A([bul((s*1.9175,y,.085),.007,.005,(90,0,0)) for s in(-1,1) for y in(.4,1.2,2.0,2.8)],'zinco'); return A
@pezzo
def lettore():
    """Lettore di cartellini: scatola, feritoia, spia rossa, tubo che sale. Schiena a z=0, centro nell'origine."""
    A=Pezzo(False,fit=9,raggi=26,R=.3); A(sca(.13,.20,.045,(0,0,.0225),.008),'vernice','#2f3335',.9,1.4); A(sca(.095,.012,.010,(0,-.045,.046),.002),'vernice','#0c0d0e'); A(sca(.10,.055,.004,(0,.045,.046),.001),'vernice','#8a2620'); A(cil(.007,.008,10,(.042,.082,.047),(90,0,0)),'rossa'); A(fil([(0,.10,.018),(0,2.7,.018)],.011,8,cap=False),'zinco'); A([sca(.05,.02,.026,(0,y,.013),.003) for y in(.6,1.5,2.3)],'zinco'); return A
@pezzo
def carrello_pulizie():
    """Carrello delle pulizie: secchi, strizzatore, sacco giallo, mocio, flaconi."""
    A=Pezzo(fit=9,raggi=26,R=.5); A([fil([(x,.10,z),(x,.92,z)],.013,8) for x in(-.45,.12) for z in(-.22,.22)]+[fil([(-.45,y,-.22),(.12,y,-.22),(.12,y,.22),(-.45,y,.22)],.011,6,True) for y in(.16,.55,.92)],AC); A([sca(.56,.02,.42,(-.165,y,0),.004) for y in(.17,.56)],'vernice','#4a6a88',1.1); A([cil(.045,.025,12,(x,.045,z),(90,0,0)) for x in(-.42,.52) for z in(-.2,.2)],'vernice','#2a2c2e',1.3); A(sca(.42,.02,.42,(.32,.10,0),.004),'vernice','#4a6a88')
    A([tor([(0,0),(.12,0),(.145,.24),(.155,.25),(.148,.252),(.136,.24),(.115,.02),(0,.02)],18,(.32,.112,z)) for z in(-.0,)],'vernice','#b23a22',.8); A(tor([(0,.17),(.138,.17)],18,(.32,.112,0)),'vernice','#2c2a24',.1,0,0); A(sca(.16,.16,.16,(.32,.40,-.02),.02),'vernice','#d2a21e',.9); A(fil([(.40,.44,-.10),(.46,.66,-.14)],.010,6),'zinco')
    A(fil([(.30,.20,.05),(.24,.95,.12),(.20,1.42,.16)],.012,8),'vernice','#d8d4c4'); g=np.random.RandomState(3); A([fil([(.30,.34,.05),(.30+.05*math.cos(a),.28,.05+.05*math.sin(a)),(.30+.08*math.cos(a+.3),.16,.05+.08*math.sin(a+.3))],[.010,.011,.008],4) for a in np.linspace(0,6.1,16)],'vernice','#a8a294',1.6,0)
    A(fog(lambda u,v:(-.165+(.24+.03*math.sin(v*5))*math.copysign(abs(math.cos(u*6.283))**.6,math.cos(u*6.283)),.90-.66*v+.012*math.sin(u*31),(.185+.03*math.sin(v*4+u*12))*math.copysign(abs(math.sin(u*6.283))**.6,math.sin(u*6.283))),26,7,.003,80),'vernice','#c9a21e',.7,0); return A
@pezzo
def felpe():
    """Attaccapanni a muro con due felpe da lavoro e un gilet, appesi per il cappio: 1,3 m. Schiena a z=0, y=0 la barra."""
    A=Pezzo(False,fit=9,raggi=30,R=.4); A(sca(1.3,.10,.022,(0,0,.012),.004),'legno','#9a7850',1.,1.); A([fil([(x,.01,.02),(x,.0,.07),(x,.03,.085)],.007,6) for x in np.linspace(-.55,.55,6)],AC)
    def felpa(x,c,k):
        q=lambda u,v:(x+(.045+.16*min(1,v*2.2)**.7+.02*v)*math.sin((u-.5)*6.283),-.02-.70*v-.03*abs(math.sin((u-.5)*6.283))*(1-v),.075+(.035+.045*min(1,v*2))*math.cos((u-.5)*6.283)*(1 if math.cos((u-.5)*6.283)>0 else .55)+.012*math.sin(u*25+k)*(.3+v)+.006*math.sin(v*17+u*9)); A(fog(q,30,14,0,85),'vernice',c,1.7,0,.6); P=A.P[-1]; A.P[-1]=(Me(P[0].v,np.vstack([P[0].t,P[0].t[:,[0,2,1]]]) if 0 else P[0].t,None,P[0].uv,85),*P[1:])
        for s in(-1,1): A(fil([(x+s*.13,-.10,.08),(x+s*.20,-.26,.09),(x+s*.205,-.46,.10),(x+s*.19,-.63,.095)],[.055,.058,.050,.036],12),'vernice',c,1.7,0,.6)
        A(fil([(x-.05,-.045,.075),(x,-.03,.115),(x+.05,-.045,.075)],.014,6),'vernice','#6e1411' if c!='#c8781c' else '#a8a294',1.7,0)
    felpa(-.33,'#8c1c18',0); felpa(.33,'#841a17',2.1); A(st('eterna_v',.05,.05,(-.27,-.20,.170)),'stampe') if 0 else None; return A
def registra(D): D.update(N)
