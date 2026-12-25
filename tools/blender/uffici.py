"""Ufficio del Personale e Direzione. Boiserie sulle proporzioni classiche dello zoccolo di colonna: lambris a 95 cm, pannelli alti 1,6 volte la larghezza,
bugne rilevate che fanno ombra. Origine a terra, fronte +Z; i pezzi da muro hanno la schiena a z=0."""
from modulo import *
from negozio import BL,NE,GO,RO,GI,GR,CR
from deposito import piani
N={}
def pezzo(f): N[f.__name__]=f; return f
AC='acciaio'; OT='#c49a4a'; MO='#b58a68'; LAM='#a89f8b'; CUO='#8f3a2a'
def telaio(w,h,pr,c=(0,0,0)):
    """Cornice a quarantacinque gradi attorno a un vano w x h: pr = profilo [(quanto in fuori dal vano, quanto sporge)]."""
    v=[];t=[];n=len(pr)
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)): v+=[(sx*(w/2+a),sy*(h/2+a),b) for a,b in pr]
    for k in range(4):
        for i in range(n-1): a,b=k*n+i,((k+1)%4)*n+i; t+=[[a,b+1,b],[a,a+1,b+1]]
    m=Me(np.array(v,float),t); d=m.norm()[:,2].sum(); m=m if d>0 else Me(m.v,m.t[:,[0,2,1]]); return m.mv(c)
def bugna(w,h,c,p=.022,b=.07):                                                     # pannello con bugna rilevata: battente, scarpa, campo piano
    v=[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)]+[(x*(w/2-b),y*(h/2-b),p) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; t=[[4,5,6],[4,6,7]]
    for k in range(4): j=(k+1)%4; t+=[[k,j,4+j],[k,4+j,4+k]]
    return Me(np.array(v,float),t,ang=8).mv(c)
def cuscino(w,d,h,g=.35,n=9): # imbottitura: rettangolo gonfio con i bordi tondi, base a y=0
    q=lambda t:math.copysign(abs(t)**.75,t); return fog(lambda u,v:(w/2*q(2*u-1),h*(max(0,(1-abs(2*u-1)**6))*max(0,(1-abs(2*v-1)**6)))**g,-d/2*q(2*v-1)),n,n,0,80)
def capitonne(w,h,nx,ny,p=.055,k=(24,20),bordo=.10):
    """Schienale trapuntato: bottoni a quinconce e pieghe in diagonale. Piano XY, gonfia verso +Z."""
    B=[((i+.5+(.5 if j%2 else 0))/nx,(j+.5)/ny) for j in range(ny) for i in range(nx-(j%2))]
    def f(u,v):
        z=p*(max(0,1-abs(2*u-1)**5)*max(0,1-abs(2*v-1)**5))**.5; a,b=u*nx,v*ny; e=min(abs(((a+b/1.)%1)-.5),abs(((a-b/1.)%1)-.5)); d=min(((u-x)*w)**2+((v-y)*h)**2 for x,y in B); z-=.030*math.exp(-d/.0009)*(z>p*.3); z-=.010*math.exp(-(min((a+b+.0)%1,1-(a+b+.0)%1)/.10)**2)+.010*math.exp(-(min((a-b)%1,1-(a-b)%1)/.10)**2) if z>p*.5 else 0
        return ((u-.5)*w,v*h,z)
    return fog(f,*k,0,80),[((x-.5)*w,y*h) for x,y in B]
# ---------------------------------------------------------------- ufficio del personale
@pezzo
def scrivania():
    """Scrivania d'ufficio 1,6 x .8 x .74: piano in laminato sbeccato, gambe in tubo, cassettiera, pannello, carte, tazza, spillatrice."""
    A=Pezzo(fit=.45,raggi=34,R=.6); A(sca(1.60,.028,.80,(0,.726,0),.005),'vernice',LAM,1.1,1.5); A(sca(1.605,.024,.805,(0,.726,0),.002),'vernice','#6e675a'); A([sca(.04,.70,.04,(s*.76,.36,z),.004) for s in(-1,1) for z in(-.35,.35)]+[sca(.03,.03,.70,(s*.76,.05,0),.004) for s in(-1,1)]+[sca(1.5,.03,.03,(0,.69,-.35),.004)],'vernice','#4c5052',1.,1.6); A(sca(1.44,.40,.016,(0,.50,-.34),.003),'vernice',LAM,1.1)
    A(sca(.40,.56,.56,(.50,.41,.02),.005),'vernice','#7d8581',1.,1.4); 
    for i,(y,h) in enumerate(((.61,.12),(.46,.15),(.255,.23))): o=.14 if i==1 else .008; A(sca(.385,h,.016,(.50,y,.30+o),.004),'vernice','#7d8581',1.,1.6); A(sca(.10,.014,.014,(.50,y+h*.22,.318+o),.004),AC); 
    A([sca(.36,.10,.14,(.50,.445,.37),0),sca(.30,.05,.10,(.50,.50,.36),.003,(0,4,0))],'vernice','#d9d2bd',1.3,0); g=np.random.RandomState(7)
    for x,z,k in((-.56,-.10,9),(-.24,.12,3),(.34,.10,14),(.60,-.16,6)):
        for i in range(k if k<8 else 6): A(sca(.21,.003 if k<8 else .012,.297,(x+g.normal(0,.008),.742+i*(.0032 if k<8 else .0122),z+g.normal(0,.008)),0,(0,g.normal(0,5),0)),'vernice',('#e9e4d4','#ddd6c0','#d8c9a0')[i%3],1.4,0,.5)
    A(st('foglio',.20,.28,(-.24,.7525,.12),(-90,0,6)),'stampe'); A(tor([(0,.003),(.034,0),(.040,.01),(.041,.095),(.037,.095),(.035,.012),(0,.010)],16,(-.02,.741,.24)),'vernice','#e6e1d2',.5,.6); A(tor([(0,.07),(.0365,.07)],14,(-.02,.741,.24)),'vernice','#24140c',.15,0,0); A(fil([(.018,.765,.24),(.042,.768,.24),(.046,.80,.24),(.018,.818,.24)],.005,6),'vernice','#e6e1d2',.5); A([sca(.035,.012,.14,(-.02,.747,-.02),.004,(0,30,0)),sca(.032,.018,.13,(-.02,.768,-.02),.006,(-8,30,0))],'vernice',GO)
    A(sca(.32,.012,.16,(.06,.747,-.22),.004,(0,-6,0)),'vernice','#2b2e33'); A(cil(.020,.10,10,(.52,.80,.22),(0,0,0)),'vernice',NE); A([fil([(.52+a,.80,.22+b),(.52+a*2.6,.90,.22+b*2.6)],.003,4) for a,b in((.008,.0),(-.008,.006),(0,-.008))],'vernice',RO); return A
@pezzo
def monitor():
    """Vecchio monitor a tubo con tastiera, mouse e filo; schermo acceso. Origine sul piano della scrivania, guarda +Z."""
    A=Pezzo(False,fit=9,raggi=28,R=.35); c='#b9b09a'; A(est([(-.20,0),(.02,0),(.06,.02),(.06,.32),(.02,.34),(-.05,.34),(-.21,.27),(-.23,.05)],.36,(0,.05,-.10),(0,-90,0),.012),'vernice',c,1.1,1.); A(tor([(.10,0),(.11,.012),(.06,.03),(.05,.06),(0,.06)],18,(0,0,-.14)),'vernice',c,1.1); A(telaio(.285,.215,[(0,-.012),(.004,.0),(.030,.004),(.036,-.004)],(0,.225,-.036)),'vernice',c,1.1); A(sca(.29,.22,.004,(0,.225,-.047),0),'vernice','#0e1412',.1); A(st('schermo',.275,.206,(0,.225,-.044)),'led'); A(cil(.006,.006,8,(.14,.075,-.036),(90,0,0)),'vernice','#58d060',.3); A([sca(.12,.004,.006,(0,.394,-.16-.03*i),.001) for i in range(3)],'vernice','#2a2620')
    A(sca(.44,.022,.15,(0,.012,.17),.006,(3,0,0)),'vernice',c,1.1); A([sca(.0215,.010,.019,(-.198+.0265*i,.027+.0012*j,.215-.024*j),.003,(3,0,0)) for i in range(16) for j in range(5) if not(j==0 and 4<i<11)]+[sca(.18,.010,.019,(-.01,.027,.215),.003,(3,0,0))],'vernice','#cfc7b2',1.1,0); A(cuscino(.058,.10,.030,n=6).mv((.31,.002,.18),(0,-8,0)),'vernice',c); A(fil([(.31,.012,.13),(.33,.006,.02),(.24,.004,-.10),(.10,.01,-.20)],.0025,4),'vernice',c); return A
def cassettiera(ap):
    A=Pezzo(fit=.5,raggi=32,R=.6); c='#6f7a74'; A([sca(.47,1.32,.61,(0,.66,-.01),.006)],'vernice',c,1.,1.6); g=np.random.RandomState(3+ap)
    for i in range(4):
        y=.19+i*.32; o=(.42 if ap and i==2 else .16 if ap and i==0 else g.uniform(0,.012)); A(sca(.445,.305,.020,(0,y,.306+o),.005),'vernice',c,1.,1.7); A(sca(.12,.018,.022,(0,y+.01,.326+o),.006),AC); A(sca(.10,.045,.004,(0,y+.075,.318+o),.001),AC); A(sca(.086,.034,.002,(0,y+.075,.3205+o),0),'vernice','#efe8d2'); A(cil(.009,.006,10,(.17,y+.11,.318+o),(90,0,0)),AC)
        if o>.1:
            A([sca(.012,.20,o,(s*.21,y-.04,.30+o/2),0) for s in(-1,1)]+[sca(.42,.01,o,(0,y-.14,.30+o/2),0)],'vernice',c)
            for k in range(int(o/.022)): A(sca(.36,.22+g.uniform(-.02,.03),.012,(g.normal(0,.008),y-.01+g.uniform(0,.03),.305+k*.021),.001,(g.normal(-4,4),0,g.normal(0,1.2))),'cartone',('#e8d49c','#d8b878','#c9d0b0','#e0a890')[g.randint(4)],1.,0)
    for i in range(5): A(sca(.30,.022,.22,(g.normal(0,.01),1.332+i*.022,g.normal(0,.01)),.002,(0,g.normal(0,8),0)),'cartone',('#e8d49c','#d8b878')[i%2],1.,0)
    return A
@pezzo
def archivio(): return cassettiera(0)
@pezzo
def archivio_aperto(): return cassettiera(1)
@pezzo
def faldoni():
    """Scaffale di faldoni 1,0 x .36 x 2,1: dorsi con etichetta e anello, un ripiano crollato."""
    A=Pezzo(fit=.6,raggi=28,R=.5); A([sca(.025,2.1,.36,(s*.4875,1.05,.18),.003) for s in(-1,1)]+[sca(.95,.02,.35,(0,y,.18),.003,(0,0,(-4 if i==3 else 0))) for i,y in enumerate((.06,.46,.86,1.27,1.68,2.08))]+[sca(.95,2.0,.008,(0,1.06,.006),0)],'vernice','#8c8676',1.1,1.4); g=np.random.RandomState(9); C=['#4c6680','#8a3a34','#5a7a66','#7c6c58','#4a4e56','#a08c50']; P={c:[] for c in C}; W=[];F=[]
    for i,y in enumerate((.07,.47,.87,1.28,1.69)):
        x=-.45
        while x<.40:
            w=.078 if g.rand()<.7 else .05
            if g.rand()<.12: x+=g.uniform(.05,.16); continue
            r=g.normal(0,1.2)+(7 if g.rand()<.10 else 0); yy=y+(-(x)*math.tan(math.radians(4)) if i==3 else 0); c=C[g.randint(6)]; P[c].append(sca(w-.004,.315,.285,(x+w/2,yy+.16,.165),.003,(0,0,-r))); W.append((x+w/2,yy+.20,.3090)); F.append((x+w/2,yy+.065,.3090)); x+=w+.002
    for c in C: A(P[c],'vernice',c,1.4,.6)
    A(piani(W,.040,.11),'vernice','#eae2ca',1.4,0,occ=False); A(piani([(x,y+.02-k*.018,z+.0008) for x,y,z in W for k in range(3)],.028,.004),'vernice','#2a2622',1.4,0,occ=False); A(piani(F,.022,.022),'vernice','#0c0c0d',occ=False); return A
def carte(h,s): 
    A=Pezzo(fit=9,raggi=22,R=.4); g=np.random.RandomState(s); y=0; x=z=a=0
    while y<h: t=g.uniform(.012,.045); x+=g.normal(0,.010); z+=g.normal(0,.010); a+=g.normal(0,5); A(sca(.225+g.normal(0,.008),t,.31,(x,y+t/2,z),.0015,(0,a,0)),*(('cartone',('#e8d49c','#d8b878','#cda070')[g.randint(3)]) if g.rand()<.45 else ('vernice',('#e6e0ce','#dcd4bc')[g.randint(2)])),1.4,0,.6); y+=t
    A(st('foglio',.21,.29,(x,y+.001,z),(-90,0,a)),'stampe'); return A
N['carte_a']=lambda:carte(.34,1); N['carte_b']=lambda:carte(.78,2); N['carte_c']=lambda:carte(1.25,5)
@pezzo
def boccione():
    """Distributore d'acqua col boccione quasi vuoto."""
    A=Pezzo(fit=.6,raggi=28); A(sca(.32,.94,.32,(0,.49,0),.025),'vernice','#d2cdbd',.9,1.1); A(sca(.30,.05,.30,(0,.025,0),.006),'vernice',NE); A(sca(.24,.16,.02,(0,.74,.155),.006),'vernice','#2c3034'); A(sca(.22,.02,.09,(0,.63,.19),.004),'vernice','#2c3034'); A(fil([(-.05,.80,.16),(-.05,.80,.20),(-.05,.775,.205)],.011,8),'vernice','#2c5a9a',.6); A(fil([(.05,.80,.16),(.05,.80,.20),(.05,.775,.205)],.011,8),'vernice',RO,.6); A(tor([(.035,.0),(.04,.06),(.125,.12),(.135,.15),(.128,.22),(.135,.29),(.128,.36),(.13,.40),(.11,.43),(0,.435)],22,(0,.95,0)),'plastica','#000000'); A(tor([(0,.0),(.12,.0),(.124,.05),(.0,.05)],18,(0,1.075,0)),'gelida' if 0 else 'plastica','#000000'); A([tor([(.036,0),(.028,.085),(.026,.085),(.033,.004),(0,.004)],10,(x,0,z),(0,0,r)) for x,z,r in((.26,.14,0),)],'vernice','#eeeae0'); return A
@pezzo
def fotocopiatrice():
    """Fotocopiatrice da corridoio col cassetto aperto e fogli usciti a valanga."""
    A=Pezzo(fit=.5,raggi=32,R=.6); c='#bdb8a8'; A(sca(.62,.66,.62,(0,.39,0),.014),'vernice',c,1.,1.3); A(sca(.60,.06,.60,(0,.03,0),.004),'vernice',NE); A([sca(.56,.13,.014,(0,.16+i*.15,.312+(.10 if i==1 else 0)),.006) for i in range(3)]+[sca(.54,.02,.12,(0,.25,.36),.003)],'vernice','#a9a496'); A([sca(.18,.02,.012,(0,.195+i*.15,.322+(.10 if i==1 else 0)),.004) for i in range(3)],'vernice',GO); A(sca(.64,.24,.60,(0,.84,-.01),.018),'vernice',c,1.,1.3); A(sca(.42,.08,.02,(-.05,.80,.292),.004),'vernice','#1c1e20'); A(sca(.60,.07,.56,(0,.995,-.02),.016,(0,0,0)),'vernice','#8f8b7e'); A(sca(.22,.02,.13,(.20,.965,.32),.006,(24,0,0)),'vernice','#33363a'); A(st('pulsanti',.12,.09,(.22,.9775,.326),(-66,0,0)),'stampe'); A(sca(.08,.03,.002,(.13,.982,.322),0,(-66,0,0)),'led' if 0 else 'vernice','#7a9a5a',.3)
    g=np.random.RandomState(17); A([sca(.21,.0022,.297,(-.05+g.normal(0,.09),.004+.0026*i,.50+g.normal(.05,.16)),0,(0,g.uniform(0,180),0)) for i in range(16)]+[sca(.21,.002,.297,(-.05+g.normal(0,.01),.768+.0022*i,.30),0,(6,g.normal(0,4),0)) for i in range(4)],'vernice','#e9e4d4',1.4,0,.4); A(st('foglio2',.2,.28,(-.02,.049,.52),(-90,0,30)),'stampe'); return A
@pezzo
def tramezzo():
    """Pannello divisorio in tessuto, 1,6 x 1,5, con foglietti appesi e piedi."""
    A=Pezzo(fit=.6); A(sca(1.52,1.32,.045,(0,.80,0),.008),'moquette2','#c8d0d2',1.3,0); A([sca(.04,1.46,.06,(s*.78,.76,0),.008) for s in(-1,1)]+[sca(1.6,.04,.06,(0,1.48,0),.008),sca(1.6,.05,.055,(0,.12,0),.006)],'vernice','#5a5f60',1.,1.3); A([sca(.05,.025,.46,(s*.78,.014,0),.008) for s in(-1,1)],'vernice','#3c4042'); A([st(n,w,h,(x,y,.0235),(0,0,r)) for n,w,h,x,y,r in(('foglio',.21,.28,-.42,1.12,3),('foglio2',.21,.28,-.12,1.08,-2),('turni',.44,.22,.38,1.14,1),('locandina3',.20,.30,.62,.80,4))],'stampe'); return A
@pezzo
def sedie_attesa():
    """Tre sedie d'attesa in plastica su barra, una rotta: 1,65 m."""
    A=Pezzo(fit=.6,raggi=28); A(sca(1.65,.05,.05,(0,.36,0),.006),'vernice','#33373a',1.,1.4); A([sca(.05,.34,.05,(x,.18,0),.006) for x in(-.55,.55)]+[sca(.05,.03,.52,(x,.016,0),.008) for x in(-.55,.55)],'vernice','#33373a',1.,1.4)
    def sedia(x,r):
        def f(u,v): # scocca: dal bordo anteriore allo schienale
            t=v*2.; z,y=(.23-.40*t,.012*math.cos(t*3)) if t<1 else (-.17-.11*(t-1)-.03*math.sin((t-1)*3.1),.012*math.cos(3)+.40*(t-1)**.9); w=.225*(1-.10*(t>1)*(t-1))*(1-.25*max(0,(t-1.75)/.25)**2); return (w*(2*u-1),.42+y+.03*(2*u-1)**2*(1 if t<1 else .3)+(.02 if t<1 else 0)*0,z+(.03*(2*u-1)**2 if t>1 else 0))
        A(fog(f,8,16,.008,80).mv((x,0,0)).mv((0,0,0),(0,0,r)),'vernice','#b4581e',.8,1.); A([sca(.04,.05,.30,(x,.392,.02),.004)],'zinco')
    sedia(-.55,0); sedia(0,0); sedia(.55,0); return A
@pezzo
def pianta_morta():
    """Ficus morto nel vaso, con le foglie a terra e il mozzicone."""
    A=Pezzo(fit=9,raggi=26); A(tor([(0,.0),(.13,0),(.17,.28),(.185,.29),(.185,.32),(.165,.32),(.155,.27),(0,.27)],22),'vernice','#8a4a30',1.4,.9); A(fog(lambda u,v:(.158*math.sqrt(v)*math.cos(u*6.283),.275+.012*math.sin(u*25+v*7),-.158*math.sqrt(v)*math.sin(u*6.283)),16,3,0,80),'vernice','#2e2018',1.8,0); g=np.random.RandomState(21); R_=[]; 
    def ramo(p,d,r,n):
        P=[p]; 
        for _ in range(4): d=d+np.array([g.normal(0,.22),g.normal(.05,.10),g.normal(0,.22)]); d/=np.linalg.norm(d); p=p+d*(.16 if n==3 else .11); P.append(p)
        A(fil([tuple(q) for q in P],[r*(1-.14*i) for i in range(5)],5),'vernice','#5a4632',1.6,0)
        if n>1: [ramo(P[k],d+np.array([g.normal(0,.9),.1,g.normal(0,.9)]),r*.55,n-1) for k in(2,3,4)]
        else: R_.extend(P[2:])
    ramo(np.array([0,.27,0.]),np.array([.05,1,.02]),.016,3); L=[]
    for i,p in enumerate(R_):
        if g.rand()<.35: L.append(fog(lambda u,v:((u-.5)*.045*math.sin(v*3.14),-.09*v,.02*math.sin(v*4)+.01*abs(u-.5)),2,3,.0006).mv(tuple(p),(g.normal(0,20),g.uniform(0,360),g.normal(0,20))))
    for i in range(22): a=g.uniform(0,6.28); r=g.uniform(.05,.42); L.append(fog(lambda u,v:((u-.5)*.045*math.sin(v*3.14),.006+.012*math.sin(v*3.14),-.045+.09*v),2,3,.0006).mv((r*math.cos(a),(.28 if r<.14 else 0),r*math.sin(a)),(0,g.uniform(0,360),0)))
    A(L,'vernice','#7a5a2c',1.5,0,.4); return A
@pezzo
def plafone():
    """Lampada a incasso 120x60 con griglia a lamelle. y=0 filo del controsoffitto."""
    A=Pezzo(False,fit=9,raggi=18,R=.2); A(telaio(1.14,.54,[(0,.03),(.0,.0),(.03,-.006),(.03,.0)]).mv((0,0,0),(-90,0,0),1).mv((0,0,0),(180,0,0)),'vernice',BL); A(sca(1.14,.01,.54,(0,.020,0),0),'luce'); A([sca(.006,.016,.54,(x,.008,0),0) for x in np.arange(-.5,.51,.10)]+[sca(1.14,.016,.006,(0,.008,z),0) for z in(-.135,0,.135)],AC,'#ffffff',1,0); return A
@pezzo
def plafone_spento():
    A=Pezzo(False,fit=9,raggi=18,R=.2); A(sca(1.14,.01,.54,(0,.020,0),0),'vernice','#6f726c',.6); A([sca(.006,.016,.54,(x,.008,0),0) for x in np.arange(-.5,.51,.10)]+[sca(1.14,.016,.006,(0,.008,z),0) for z in(-.135,0,.135)]+[sca(1.2,.008,.03,(0,0,s*.285),.001) for s in(-1,1)]+[sca(.03,.008,.6,(s*.585,0,0),.001) for s in(-1,1)],AC,'#ffffff',1,0); return A
@pezzo
def buco_soffitto():
    """Riquadro mancante: vano nero, cavi che pendono, lastra rotta di sbieco."""
    A=Pezzo(False,fit=9,raggi=20,R=.4); A(sca(.575,.002,.575,(0,.001,0),0),'vernice','#050607',1.8,0,0); g=np.random.RandomState(6); A([fil([(x,0,z),(x+g.normal(0,.05),-.25*k,z+.03),(x+g.normal(0,.08),-.48*k,z+g.normal(0,.05))],.005,5) for x,z,k in((-.1,.05,1.),(.05,.1,.6),(.12,-.1,1.3))],'vernice','#1d1f22'); A(sca(.42,.016,.58,(.10,-.10,0),.004,(0,0,-26)),'controsoffitto','#d8d2c0',1.4,.5); return A
@pezzo
def lastra_caduta():
    """Lastra di controsoffitto a terra, spezzata, con la polvere attorno."""
    A=Pezzo(fit=9,raggi=22,R=.3); A([est([(-.29,-.29),(.05,-.29),(.12,-.02),(.02,.10),(.08,.29),(-.29,.29)],.016,(0,.014,0),(-86,0,8),.002),est([(-.12,-.28),(.18,-.29),(.17,.27),(-.10,.28),(-.16,.08),(-.05,-.03)],.016,(.36,.010,.06),(-90,0,-14),.002)],'controsoffitto','#e0dac8',1.3,.5); g=np.random.RandomState(8); A([sca(*(g.uniform(.01,.05,3)*np.array([1,.4,1])),(g.normal(.1,.22),.006,g.normal(0,.22)),.001,(0,g.uniform(0,90),0)) for _ in range(20)],'controsoffitto','#e0dac8',1.3,0); return A
@pezzo
def tritacarte():
    """Tritacarte da ufficio col curriculum a meta' e la montagna di striscioline."""
    A=Pezzo(fit=9,raggi=26); A(sca(.36,.50,.28,(0,.25,0),.014),'vernice','#33373b',1.,1.1); A(sca(.39,.12,.31,(0,.56,0),.02),'vernice','#1f2224',1.); A(sca(.25,.006,.012,(0,.621,0),0),'vernice','#050505'); A(fog(lambda u,v:((u-.5)*.21,.61+.20*v,.006+.05*v*v),2,5,.0006),'vernice','#ece7d8',1.4,0); g=np.random.RandomState(12); L=[]
    for i in range(70): a=g.uniform(0,6.28); r=abs(g.normal(0,.22)); h=.10*math.exp(-(r/.2)**2); p=np.array([r*math.cos(a),h,.30+r*math.sin(a)*.8]); d=g.uniform(0,6.28); L.append(fil([tuple(p),(p[0]+.05*math.cos(d),p[1]+.03,p[2]+.05*math.sin(d)),(p[0]+.10*math.cos(d+.5),max(.003,p[1]-.02),p[2]+.10*math.sin(d+.5))],.0022,3))
    A(L,'vernice','#e9e4d4',1.5,0,.4); return A
# ---------------------------------------------------------------- direzione
LE='legnoscuro'
@pezzo
def boiserie_mod():
    """Modulo di boiserie 1,2 x 3,75 m: zoccolo, lambris con bugna, cimasa, pannello alto, lesena, fregio e cornicione dorato. Schiena a z=0."""
    A=Pezzo(fila=(0,1.2),fit=.45,raggi=30,R=.5); w=1.2; A([sca(w,.22,.05,(0,.11,.025),.004),est([(0,0),(.035,0),(.045,.02),(.020,.05),(0,.05)],w,(0,.22,.012),(0,-90,0)),sca(w,.70,.022,(0,.57,.011),.001),sca(w,2.18,.018,(0,2.10,.009),.001)],LE,MO,1.,.8); A([sca(.16,.68,.036,(s*(w/2-.04),.58,.018),.004) for s in(-1,1)]+[sca(.18,2.16,.034,(s*(w/2-.05),2.11,.017),.004) for s in(-1,1)],LE,MO,1.,.8)
    A(est([(0,0),(.030,.0),(.055,.03),(.062,.05),(.055,.06),(0,.06)],w,(0,.93,0),(0,-90,0)),LE,'#93694c',.8,1.2); A([bugna(.86,.52,(0,.60,.022)),bugna(.80,1.78,(0,2.13,.018),.024,.085)],LE,'#c69a74',.9,.8); A([telaio(.86,.52,[(-.006,.022),(.004,.040),(.018,.040),(.026,.034)],(0,.60,.0)),telaio(.80,1.78,[(-.006,.018),(.004,.038),(.020,.038),(.030,.032)],(0,2.13,.0))],LE,'#a47654',.8,1.)
    A(sca(w,.20,.024,(0,3.28,.012),.001),LE,MO); A([est([(0,0),(.030,.01),(.030,.03),(0,.03)],w,(0,3.17,.0),(0,-90,0)),est([(0,0),(.04,.0),(.05,.05),(.10,.09),(.14,.11),(.15,.15),(.15,.18),(0,.18)],w,(0,3.40,0),(0,-90,0))],LE,'#93694c',.8,1.); A([sca(.045,.05,.05,(x,3.375,.05),.004) for x in np.arange(-.56,.57,.08)],LE,'#a8784f',.9,1.); A([sca(w,.012,.006,(0,3.553,.152),.002),sca(w,.010,.006,(0,3.185,.032),.002)],AC,OT,.8); return A
@pezzo
def boiserie_mod_l():
    A=Pezzo(fila=(0,1.2),fit=9,raggi=22,R=.5); w=1.2; A([sca(w,.27,.045,(0,.135,.022),0),sca(w,.70,.022,(0,.57,.011),0),sca(w,.06,.058,(0,.96,.029),0),sca(w,2.38,.020,(0,2.19,.010),0)],LE,MO); A([bugna(.86,.52,(0,.60,.024)),bugna(.80,1.78,(0,2.13,.022),.024,.085)],LE,'#c69a74',.9,.8); A(est([(0,0),(.05,.04),(.14,.11),(.15,.18),(0,.18)],w,(0,3.40,0),(0,-90,0)),LE,'#93694c',.8); A(sca(w,.012,.006,(0,3.553,.152),0),AC,OT,.8); return A
@pezzo
def colonna_nobile():
    """Colonna scanalata in mogano con base attica e capitello a foglie dorate, alta 5,2."""
    A=Pezzo(fit=.5,raggi=34,R=.8); A(sca(.90,.26,.90,(0,.13,0),.012),LE,'#93694c',.9,1.2); A(tor([(.42,.26),(.44,.30),(.42,.35),(.36,.37),(.355,.41),(.38,.43),(.39,.46),(.38,.50),(.335,.52),(.325,.56)],36),LE,'#a8784f',.7,1.); n=72; h0,h1=.56,4.36
    def fu(u,v): a=u*6.283185; R0=.315-.045*v**1.6; f=abs(((u*18)%1)-.5)*2; r=R0-.018*(max(0,1-f**2))**.5*min(1,v*18,(1-v)*18)*(f<.86); return (r*math.cos(a),h0+(h1-h0)*v,-r*math.sin(a))
    A(fog(fu,108,7,0,40),LE,MO,.75,.8); A(tor([(.275,0),(.30,.02),(.30,.05),(.275,.07),(.27,.10),(.29,.36),(.36,.48),(.36,.50)],36,(0,4.36,0)),AC,OT,.9,.9); 
    for k in range(2):
        for i in range(8): a=i*45+k*22.5; A(fog(lambda u,v,k=k:((u-.5)*.17*(1-.55*v**3)*(1+.12*math.sin(v*12)),.30*v*(1.1-.1*k),.030+.05*v+.085*max(0,v-.6)**1.2*3-.03*(2*u-1)**2),4,7,.006,60).mv((0,4.46+.16*k,.255)).mv((0,0,0),(0,a,0)),AC,OT,.8,.8)
    A([tor([(0,-.02),(.05,-.018),(.055,0),(.05,.018),(0,.02)],14,(sx*.31,4.82,sz*.31),(90,45*sx*sz,0)) for sx in(-1,1) for sz in(-1,1)],AC,OT,.7); A([sca(.78,.07,.78,(0,4.90,0),.010),sca(.90,.26,.90,(0,5.07,0),.010)],LE,'#93694c',.9,1.1); A(sca(.92,.02,.92,(0,.27,0),.004),AC,OT,.9); return A
@pezzo
def cassettone():
    """Soffitto a cassettoni, modulo 3 x 3 m: travi con gola, riquadro rosso, rosone dorato. y=0 filo del solaio, scende di 32 cm."""
    A=Pezzo(False,fit=.6,raggi=26,R=.5); L=3.; A([sca(L,.32,.30,(0,-.16,-L/2+.0),.010),sca(.30,.32,L,(-L/2,-.161,0),.010)],LE,'#93694c',1.,.8); A(telaio(2.38,2.38,[(0,-.06),(.03,-.10),(.07,-.12),(.09,-.17),(.16,-.17)]).mv((0,0,0),(-90,0,0)).mv((0,0,0),(0,0,0)) if 0 else Me(*(lambda m:(np.c_[m.v[:,0],-m.v[:,2],m.v[:,1]],m.t))(telaio(2.38,2.38,[(0,.03),(.03,.09),(.07,.11),(.09,.16),(.165,.17)]))),LE,MO,.9,.8); A(Me([(-1.2,-.03,-1.2),(1.2,-.03,-1.2),(1.2,-.03,1.2),(-1.2,-.03,1.2)],[[0,1,2],[0,2,3]]),'vernice','#6a1d16',1.4,0)
    a=np.linspace(0,360,12,endpoint=False); A([fog(lambda u,v,r=r,l=l:((u-.5)*l*.62*math.sin(math.pi*min(1,v*.92+.08)),-.05-.05*math.sin(v*3)-.02*(2*u-1)**2*0,.05+l*v),3,5,.008,70).mv((0,-.0,0),(0,q+r,0)) for r,l,s in((0,.36,12),(15,.24,12)) for q in a[::(1 if l>.3 else 2)]],AC,OT,.9,.6); A(tor([(0,-.12),(.05,-.11),(.07,-.07),(.05,-.03)],14),AC,OT,.7); return A
@pezzo
def cassettone_l():
    A=Pezzo(False,fit=9,raggi=18,R=.5); L=3.; A([sca(L,.32,.30,(0,-.16,-L/2),0),sca(.30,.32,L,(-L/2,-.161,0),0)],LE,'#93694c'); A(Me([(-1.36,-.03,-1.36),(1.36,-.03,-1.36),(1.36,-.03,1.36),(-1.36,-.03,1.36)],[[0,1,2],[0,2,3]]),'vernice','#6a1d16',1.4,0); A(tor([(0,-.12),(.30,-.06),(.34,-.04)],8),AC,OT,.8); return A
@pezzo
def scrivania_capo():
    """Scrivania presidenziale 2,8 x 1,25: due corpi bugnati, piano con pelle, lampada, telefono, targa, contratti. Il Direttore siede a -Z."""
    A=Pezzo(fit=.4,raggi=36,R=.7); A([sca(.72,.62,1.05,(s*.96,.41,0),.006) for s in(-1,1)]+[sca(1.3,.56,.04,(0,.44,.44),.004)],LE,MO,1.,.9); A([sca(.78,.10,1.11,(s*.96,.05,0),.008) for s in(-1,1)],LE,'#805a42',1.,1.2); A([bugna(.50,.42,(s*.96,.41,.526),.018,.06) for s in(-1,1)]+[bugna(.54,.38,(x,.44,.461),.016,.05) for x in(-.31,.31)],LE,'#c69a74',.9,.8); A([telaio(.50,.42,[(-.004,.0),(.004,.016),(.016,.016),(.024,.004)],(s*.96,.41,.525)) for s in(-1,1)]+[telaio(.54,.38,[(-.004,.0),(.004,.014),(.014,.014),(.020,.002)],(x,.44,.460)) for x in(-.31,.31)],AC,OT,.9)
    A([bugna(.80,.42,(0,0,0),.018,.06).mv((s*1.321,.41,0),(0,90*s,0)) for s in(-1,1)],LE,'#c69a74',.9,.8); A([est([(-.05,-.05),(.05,-.05),(.05,.05),(-.05,.05)],.70,(s*x,.43,.50),(-90,0,0),.012) for s in(-1,1) for x in(.62,1.30)],LE,'#93694c',.9,1.1); A(sca(2.80,.05,1.25,(0,.765,0),.014),LE,'#93694c',.6,1.2); A(sca(2.72,.03,1.17,(0,.726,0),.008),LE,MO); A(sca(1.50,.004,.74,(0,.791,-.10),.001),'vernice','#2c4632',1.2,.6); A(telaio(1.50,.74,[(0,.0),(.004,.003),(.014,.003),(.018,0)]).mv((0,.790,-.10),(-90,0,0)),AC,OT,.8)
    A([tor([(0,0),(.10,0),(.105,.012),(.03,.03),(.014,.06),(.012,.30),(0,.30)],20,(-.98,.79,.10))],AC,OT,.7); A(est([(.07*math.cos(a),.075*math.sin(a)) for a in np.linspace(.12,3.02,12)]+[(.063*math.cos(a),.066*math.sin(a)) for a in np.linspace(3.02,.12,12)],.30,(-.98,1.06,.10),(0,90,0)),'vernice','#1c5a34',.3,.4); A(cil(.016,.26,8,(-.98,1.075,.10),(0,0,90),0),'luce')
    A(sca(.22,.05,.20,(.96,.815,.0),.014,(0,-14,0)),'vernice',GO,.6); A(fil([(.86,.875,-.01),(.885,.895,-.012),(.96,.90,-.03),(1.035,.895,-.05),(1.06,.875,-.055)],[.026,.018,.014,.018,.026],10),'vernice',GO,.6); A(cil(.055,.012,18,(.96,.846,.03),(12,0,0)),'vernice','#d6cfba'); a=np.linspace(0,14,46); A(fil([(1.08+.05*q/14+.010*math.cos(q*3.1),.80+.010*math.sin(q*3.1),-.02+.30*q/14-.2*(q/14)**2) for q in a],.0025,3),'vernice',GO)
    A([est([(-.04,0),(.04,0),(.012,.075),(-.012,.075)],.46,(0,.79,.50),(0,90,0),.004)],AC,OT,.6); A(sca(.40,.045,.002,(0,.822,.528),0,(-20,0,0)),'vernice','#1a1210',.6,0,0); A(st('targa',.38,.043,(0,.8225,.5296),(-20,0,0)),'stampe') if 0 else None; g=np.random.RandomState(3); A([sca(.21,.004,.297,(-.42+g.normal(0,.01),.795+.0042*i,.02+g.normal(0,.01)),0,(0,g.normal(8,3),0)) for i in range(12)]+[sca(.21,.003,.297,(.02,.795,-.08),0,(0,-3,0))],'vernice','#eee6d0',1.4,0,.3); A([st('foglio',.20,.285,(.02,.7975,-.08),(-90,0,-3)),st('foglio2',.20,.285,(-.42,.845,.02),(-90,0,8))],'stampe'); A(fil([(.15,.802,-.02),(.19,.806,.10)],[.004,.007],8),'vernice',GO,.3); A(cil(.03,.012,14,(.32,.80,-.18)),'legno'); A(cil(.018,.07,12,(.32,.83,-.18)),AC,OT); A(tor([(0,0),(.022,.006),(.022,.03),(0,.036)],12,(.32,.86,-.18)),'legno','#5a3222'); A(cil(.05,.03,18,(.60,.806,.18)),'vernice','#6e1512',.6); A(sca(.36,.06,.26,(.55,.82,-.30),.006,(0,10,0)),LE,'#a8784f'); return A
def pelle(A,m,c=(0,0,0),r=(0,0,0),t=CUO): A(m.mv(c,r),'vernice',t,.75,.8,.8)
@pezzo
def poltrona_capo():
    """Poltrona direzionale trapuntata, schienale 1,45: braccioli a ricciolo, borchie, base a razze."""
    A=Pezzo(fit=9,raggi=32,R=.5); m,B=capitonne(.70,.94,4,6,.075,(30,34)); pelle(A,m,(0,.52,-.24),(-9,0,0)); A([tor([(0,0),(.012,.0),(.009,.008),(0,.010)],8).mv((x,y,.050),(90,0,0)).mv((0,.52,-.24),(-9,0,0)) for x,y in B],AC,OT,.8); pelle(A,fog(lambda u,v:(-(u-.5)*.74,.96*v,-.02-.06*(max(0,1-abs(2*u-1)**6)*max(0,1-abs(2*v-1)**6))**.5),10,8,0,80),(0,.51,-.25),(-9,0,0)); P=[(-.36,0),(-.375,.30),(-.38,.75),(-.35,.92),(-.22,.985),(0,1.01),(.22,.985),(.35,.92),(.38,.75),(.375,.30),(.36,0)]; pelle(A,fil([(x,y,0) for x,y in P],.045,10),(0,.51,-.26),(-9,0,0))
    pelle(A,cuscino(.66,.62,.13),(0,.42,.06)); A(sca(.68,.10,.62,(0,.38,.04),.02),LE,'#805a42',.8,1.)
    for s in(-1,1): pelle(A,fil([(s*.37,.62,-.24),(s*.375,.66,-.05),(s*.375,.655,.20),(s*.37,.60,.30)],[.05,.062,.062,.045],12)); pelle(A,fog(lambda u,v:(s*(.36+.025*math.sin(v*3.14)),.38+.26*v,s*(.28-.54*u)),6,5,.05,80)); A(cil(.052,.02,18,(s*.37,.60,.325),(68,0,0)),LE,'#93694c'); A([cil(.007,.006,6,(s*.387,.40+.0*i,.27-.05*i),(0,0,90)) for i in range(10)],AC,OT)
    A(cil(.035,.22,14,(0,.24,.02)),AC,OT); a=np.arange(5)*2*np.pi/5+.3; A([fil([(0,.15,.02),(.18*math.cos(q),.13,.02+.18*math.sin(q)),(.33*math.cos(q),.07,.02+.33*math.sin(q))],[.03,.026,.018],8) for q in a],LE,'#805a42',.8); A([cil(.028,.03,12,(.33*math.cos(q),.03,.02+.33*math.sin(q)),(0,0,90)) for q in a],AC,OT); return A
@pezzo
def poltroncina():
    """Poltroncina per i convocati: volutamente troppo bassa."""
    A=Pezzo(fit=9,raggi=28); m,B=capitonne(.62,.42,4,3,.06,(22,16)); pelle(A,m,(0,.28,-.22),(-12,0,0),'#8a5a40'); pelle(A,cuscino(.60,.56,.12),(0,.22,.05),(0,0,0),'#8a5a40'); A(sca(.66,.10,.62,(0,.19,.02),.02),LE,'#805a42',.9); pelle(A,fog(lambda u,v:(-(u-.5)*.66,.46*v,-.05),4,4,.05),(0,.24,-.24),(-12,0,0),'#8a5a40')
    for s in(-1,1): pelle(A,fil([(s*.35,.42,-.28),(s*.36,.44,-.05),(s*.36,.42,.26)],[.055,.065,.05],12),(0,0,0),(0,0,0),'#8a5a40'); pelle(A,fog(lambda u,v:(s*.35,.18+.24*v,s*(.26-.52*u)),4,3,.05),(0,0,0),(0,0,0),'#8a5a40')
    A([tor([(.016,0),(.022,.05),(.028,.14)],10,(x,0,z)) for x in(-.28,.28) for z in(-.24,.28)],LE,'#805a42'); return A
@pezzo
def lampadario():
    """Lampadario in ottone a otto bracci con gocce, 1,3 m di diametro. y=0 il soffitto, scende 1,5 m."""
    A=Pezzo(False,fit=9,raggi=26,R=.4); A(tor([(0,-.06),(.05,-.055),(.10,-.02),(.11,0)],20),AC,OT,.7); A([fil([(.0+.010*(i%2),-.06-.05*i,0),(.0-.010*(i%2),-.11-.05*i,0)],.006,5) for i in range(12)],AC,OT,.8); A(tor([(0,-1.50),(.02,-1.48),(.045,-1.42),(.02,-1.37),(.06,-1.30),(.10,-1.20),(.07,-1.10),(.03,-1.04),(.028,-.94),(.055,-.88),(.03,-.80),(.02,-.68),(0,-.66)],22),AC,OT,.6)
    for i in range(8):
        a=i*45; T_=lambda m:m.mv((0,0,0),(0,a,0)); A(T_(fil([(.05,-1.16,0),(.22,-1.30,0),(.42,-1.30,0),(.56,-1.16,0),(.60,-1.05,0)],[.014,.013,.012,.011,.010],8)),AC,OT,.7); A(T_(fil([(.06,-.92,0),(.16,-.86,0),(.24,-.94,0),(.20,-1.0,0)],.007,6)),AC,OT,.7); A(T_(tor([(0,0),(.05,.012),(.056,.03),(.02,.02),(0,.02)],14,(.60,-1.05,0))),AC,OT,.7); A(T_(cil(.014,.10,10,(.60,-.98,0))),'vernice','#e8dcc0'); A(T_(tor([(0,0),(.014,.012),(.016,.03),(.007,.06),(0,.075)],8,(.60,-.93,0))),'luce' if i not in(2,5) else 'vernice','#ffffff'); A([T_(tor([(0,-.05),(.010,-.035),(.003,0),(0,.002)],5,(.60+.05*math.cos(q),-1.045,.05*math.sin(q)))) for q in(0,2.1,4.2)],'plastica','#000000')
        A(T_(fil([(.60,-1.05,0),(.36,-1.20,.0),(.10,-1.02,0)],.0035,4)),'plastica','#000000')
    return A
@pezzo
def applique():
    """Applique a due luci col paralume. Schiena a z=0, centro."""
    A=Pezzo(False,fit=9,raggi=24,R=.3); A(tor([(0,.0),(.07,.0),(.075,.012),(.05,.025),(0,.03)],18,(0,0,0),(90,0,0)),AC,OT,.7)
    for s in(-1,1): A(fil([(0,0,.03),(s*.08,-.05,.10),(s*.14,-.02,.13),(s*.14,.04,.13)],.009,7),AC,OT,.7); A(tor([(.085,.04),(.055,.18)],20,(s*.14,0,.13)),'vernice','#d9a45a',1.,0); A(tor([(.050,.18),(.080,.045)][::-1][::-1],20,(s*.14,0,.13)),'luce'); A(cil(.03,.05,8,(s*.14,.09,.13)),'luce')
    return A
@pezzo
def cornice():
    """Cornice dorata intagliata per ritratto .80 x 1,00, col lumino da quadro. Schiena a z=0, centro."""
    A=Pezzo(False,fit=.4,raggi=26,R=.3); A(telaio(.78,.98,[(-.0,.010),(.006,.026),(.022,.030),(.030,.022),(.050,.026),(.075,.052),(.095,.050),(.105,.030),(.105,0)]),AC,OT,.9,.9); A(telaio(.78,.98,[(.030,.0235),(.050,.0275)]),'vernice','#3a1512',1.); L=[]
    for sx in(-1,1):
        for sy in(-1,1): L+=[tor([(0,0),(.05,.0),(.045,.018),(.02,.028),(0,.03)],10,(sx*.465,sy*.565,.035),(90,0,0))]+[fil([(sx*.465,sy*.565,.05),(sx*(.40-.0*k),sy*(.585-.055*k),.058),(sx*(.36+.07*k),sy*(.565-.12*k),.050)],[.018,.014,.004],6) for k in(0,1)]
    A(L,AC,OT,.8); A(fil([(0,.60,.03),(0,.66,.10),(0,.64,.16)],.006,6),AC,OT); A(cil(.018,.30,10,(0,.635,.165),(0,0,90)),AC,OT,.7); A(sca(.28,.006,.014,(0,.620,.158),0),'luce'); A(sca(.22,.05,.006,(0,-.60,.054),.002),AC,OT,.6); return A
@pezzo
def libreria_capo():
    """Libreria chiusa in basso, 1,6 x .42 x 3,0: codici mai aperti, coppe, un casco del cantiere firmato."""
    A=Pezzo(fit=.55,raggi=30,R=.5); w=1.6; A([sca(.05,3.0,.40,(s*(w/2-.025),1.5,.20),.006) for s in(-1,1)]+[sca(w,.10,.42,(0,.05,.21),.006),sca(w,.04,.42,(0,.86,.21),.008),sca(w-.1,2.9,.015,(0,1.5,.008),0),sca(.04,.76,.38,(0,.48,.19),.003)]+[sca(w-.1,.03,.36,(0,y,.18),.004) for y in(1.34,1.80,2.26,2.70)],LE,MO,1.,1.); A(est([(0,0),(.40,0),(.42,.03),(.46,.08),(.47,.14),(0,.14)],w+.06,(0,2.96,0),(0,-90,0),.004),LE,'#93694c',.9); A([sca(.73,.72,.024,(s*.385,.48,.392),.005) for s in(-1,1)],LE,MO); A([bugna(.58,.56,(s*.385,.48,.404),.018,.07) for s in(-1,1)],LE,'#c69a74',.9); A([tor([(0,0),(.012,0),(.016,.012),(0,.02)],10,(s*.05,.50,.406),(90,0,0)) for s in(-1,1)],AC,OT)
    g=np.random.RandomState(14); C=['#8a332a','#46705a','#4c5478','#9a7a44','#5a5450']; P={c:[] for c in C}; O=[]
    for y,h in((.88,.40),(1.355,.36),(1.815,.36),(2.275,.34)):
        x=-.73
        while x<.70:
            if g.rand()<.10: x+=g.uniform(.10,.24); continue
            n=g.randint(3,8); t=g.uniform(.028,.052); hh=g.uniform(.24,h-.05); c=C[g.randint(5)]
            for i in range(n):
                if x+t>.74: break
                P[c].append(sca(t-.002,hh,.24,(x+t/2,y+hh/2,.17),.003)); O+=[(x+t/2,y+hh*.80,.2912),(x+t/2,y+hh*.22,.2912)]; x+=t
    for c in C: A(P[c],'vernice',c,1.,.8)
    A(piani(O,.026,.008),AC,OT,.9,0,occ=False); return A
@pezzo
def mappamondo():
    """Mappamondo-bar aperto: dentro, bottiglie. Sul globo, solo supermercati."""
    A=Pezzo(fit=9,raggi=28); r=.30; A(tor([(r*math.cos(a),r*math.sin(a)) for a in np.linspace(-1.5,-.02,9)],28,(0,.80,0)),'vernice','#8a6a3a',.7,.6); A(tor([(r*math.cos(a)*.97,r*math.sin(a)*.97) for a in np.linspace(-.02,-1.2,6)],28,(0,.80,0)),'vernice','#6e1512',1.); A(tor([(r*math.cos(a),r*math.sin(a)) for a in np.linspace(.02,1.5,9)],28).mv((0,.0,.30)).mv((0,.80,-.30),(-72,0,0)),'vernice','#8a6a3a',.7,.6); g=np.random.RandomState(8)
    for _ in range(26): a,b=g.uniform(0,6.28),g.uniform(-1.1,-.12); A(tor([(0,.002),(g.uniform(.02,.055),.0),(0,.0)],7,(r*1.002*math.cos(b)*math.cos(a),.80+r*1.002*math.sin(b),r*1.002*math.cos(b)*math.sin(a)),(0,0,0)),'vernice','#4a5a34') if 0 else None
    A(tor([(r+.012,-.012),(r+.055,-.012),(r+.055,.012),(r+.012,.012)],32,(0,.80,0)),LE,'#93694c',.8); A([fil([(s*.32,.79,z*.10),(s*.30,.40,z*.22),(s*.26,.03,z*.26)],[.018,.022,.016],8) for s in(-1,1) for z in(-1,1)],LE,'#805a42',.8); A(cil(.22,.02,22,(0,.22,0)),LE,'#93694c'); A([tor([(0,0),(.034,.0),(.036,.02),(.036,.13),(.014,.18),(.012,.24),(0,.24)],12,(x,.68,z)) for x,z in((-.09,.04),(.02,-.08),(.11,.05))],'vernice','#3a1c0c',.15); A([tor([(0,.002),(.03,0),(.034,.075),(.031,.075),(.028,.008),(0,.008)],12,(x,.72,z)) for x,z in((-.02,.12),(.12,-.09))],'plastica','#000000'); return A
@pezzo
def cassaforte():
    """Cassaforte socchiusa, piena di cartellini: le ore non pagate."""
    A=Pezzo(fit=.45,raggi=32); c='#39413f'; A([sca(.08,1.10,.62,(s*.36,.60,0),.012) for s in(-1,1)]+[sca(.80,.08,.62,(0,y,0),.012) for y in(.09,1.11)]+[sca(.72,1.0,.06,(0,.60,-.28),.004),sca(.64,.02,.50,(0,.60,0),.002)],'vernice',c,1.,1.6); A([cil(.04,.05,12,(x,.025,z)) for x in(-.32,.32) for z in(-.24,.24)],'vernice',NE); D=lambda m:m.mv((.33,0,0)).mv((-.33,.60,.33),(0,-58,0)); A(D(sca(.68,.98,.09,(0,0,0),.012)),'vernice',c,1.,1.6); A(D(telaio(.52,.80,[(0,0),(.004,.006),(.012,.006),(.016,0)],(0,0,.045))),AC,OT); a=np.linspace(0,2*np.pi,18,endpoint=False); A(D(cil(.055,.03,24,(-.10,.14,.06),(90,0,0))),AC); A(D(fil([(.12+.075*math.cos(q),.10+.075*math.sin(q),.10) for q in a],.010,6,True)),AC,OT); A([D(fil([(.12,.10,.05),(.12+.11*math.cos(q),.10+.11*math.sin(q),.10)],.009,6)) for q in(0,2.09,4.19)],AC,OT); A([D(cil(.018,.05,10,(.34,y,-.01),(0,0,90))) for y in(-.30,0,.30)],AC)
    g=np.random.RandomState(2); 
    for y0,n in((.13,20),(.61,18)):
        for k in range(4): A([sca(.085,.004,.19,(-.24+k*.16+g.normal(0,.006),y0+.004+i*(.012+.004*(k%2)),.05+g.normal(0,.012)),0,(0,g.normal(0,5),0)) for i in range(n)],'cartone','#f0dcae',1.2,0,.4)
    A([sca(.085,.002,.19,(g.normal(.0,.22),.003+.0022*i,.52+g.normal(0,.12)),0,(0,g.uniform(0,180),0)) for i in range(16)],'cartone','#f0dcae',1.2,0,.3); return A
@pezzo
def velluto():
    """Tenda di velluto, 1,3 x 3,3 m, raccolta da un cordone. Schiena a z=0, y=0 terra."""
    A=Pezzo(fit=9,raggi=30,R=.4); s_=lambda v:1-.42*math.exp(-((v-.62)/.20)**2); A(fog(lambda u,v:((.5-u)*1.3*s_(v)-.20*(1-s_(v)),3.30*(1-v)+.01,.10+.055*math.sin(u*40+math.sin(v*4)*.8)*(.55+.45*s_(v))+.02*math.sin(u*17+v*3)),64,16,0,85),'vernice','#8a2018',1.7,0,.6); A(fil([(-.66,3.36,.09),(.66,3.36,.09)],.022,10),AC,OT,.7); A([tor([(0,-.05),(.04,-.03),(.045,0),(.03,.04),(0,.05)],12,(s*.70,3.36,.09),(0,0,90)) for s in(-1,1)]+[tor([(.030,-.006),(.036,0),(.030,.006)],12,(-.58+.145*i,3.35,.09),(0,0,90)) for i in range(9)],AC,OT,.7); a=np.linspace(0,2*np.pi,16,endpoint=False); A(fil([(-.085+.39*math.cos(q),1.26+.03*math.sin(q)-.02*math.cos(q),.10+.085*math.sin(q)) for q in a],.014,6,True),'vernice','#b8893a',1.2,0); A(tor([(0,-.20),(.030,-.19),(.022,-.06),(.028,-.03),(.012,0),(0,0)],12,(.22,1.24,.19)),'vernice','#b8893a',1.4,0); return A
def registra(D): D.update(N)
