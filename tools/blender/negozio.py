"""Arredi di vendita: gondole, testate, insegne, soffitto tecnico, colonne, espositori. Misure: campata 1250, altezza 2100, base 470, forature ogni 50 mm
(cataloghi Tegometall e Uline), porta-prezzi 39 mm. Origine a terra al centro, fronte +Z, salvo dove scritto."""
from modulo import *
BL='#cfcdc2'; NE='#2b2d30'; GO='#17181a'; RO='#8f1f1a'; GI='#c08f1e'; GR='#8b9094'; CR='#d9d4c2'
RIP=(.17,.58,.98,1.37,1.74)                                                        # quote dei ripiani: le usa anche src/schiere.js
bul=lambda c,r=.009,h=.007,rot=(0,0,0):cil(r,h,6,c,rot,.0012)
N={}
def pezzo(f): N[f.__name__]=f; return f
def mensola(A,y,p,lontano,w=1.245):
    """Ripiano in lamiera piegata col labbro davanti; y e' il piano d'appoggio, il bordo sta a z=p."""
    if lontano: A([Me([(-w/2,y,p),(w/2,y,p),(w/2,y,.02),(-w/2,y,.02)],[[0,1,2],[0,2,3]]),Me([(-w/2,y-.035,p),(w/2,y-.035,p),(w/2,y,p),(-w/2,y,p)],[[0,1,2],[0,2,3]])],'vernice',CR); return
    A(est([(.02,y-.012),(.02,y),(p-.004,y),(p,y-.004),(p,y-.034),(p-.012,y-.036),(p-.012,y-.031),(p-.005,y-.030),(p-.005,y-.012)],w,(0,0,0),(0,90,0)).mv((0,0,0),(0,180,0)),'vernice',CR,1.,1.)
def prezzi(A,y,p,seed,w=1.245):
    g=np.random.RandomState(seed); A(est([(p,y-.036),(p+.004,y-.037),(p+.012,y+.002),(p+.008,y+.004)],w,(0,0,0),(0,90,0)).mv((0,0,0),(0,180,0)),'vernice',RO,.8,.5); x=-w/2+.03
    while x<w/2-.08:
        l=.066
        if g.rand()<.86: A(st('prezzi',l,.032,(x+l/2,y-.0165,p+.0125),(-12,0,g.normal(0,1.2)),(g.randint(0,6)/8,g.randint(6,8)/8) if 0 else (q:=g.randint(0,8)/8,q+.125)),'stampe')
        x+=l+g.uniform(.05,.17)
def gondola(l,p=.46,w=1.25,sch=True):
    """Una faccia di gondola: schiena a z=0, ripiani verso +Z."""
    A=Pezzo(True,fit=9 if l else .7,raggi=22 if l else 32,R=.6); H=2.1
    if l: A(Me([(-w/2,0,.02),(w/2,0,.02),(w/2,H,.02),(-w/2,H,.02)],[[0,1,2],[0,2,3]]),'vernice','#b9b4a4')
    else:
        for i in range(5): A(sca(w-.045,.383,.012,(0,.27+i*.386,.014),.002),'vernice','#b9b4a4',1.1)
    mensola(A,2.115,.40,l,w-.005)
    for y,q in zip(RIP,(p,p-.04,p-.04,p-.04,p-.08)):
        mensola(A,y,q,l,w-.005)
        if not l:
            prezzi(A,y,q,int(y*100),w-.005)
            if y>.3: A([est([(.03,y-.10),(.045,y-.10),(q-.05,y-.030),(q-.02,y-.012),(.03,y-.012)],.0035,(s*(w/2-.026),0,0),(0,90,0)).mv((0,0,0),(0,0,0)) if 0 else fog(lambda u,v,s=s,y=y,q=q:(s*(w/2-.026),y-.012-(.085*(1-u)+.018*u)*v,.03+(q-.05)*u),2,2,.004) for s in(-1,1)],'vernice',CR)
    if l: A([Me([(-w/2,0,p-.03),(w/2,0,p-.03),(w/2,.135,p-.03),(-w/2,.135,p-.03)],[[0,1,2],[0,2,3]]),Me([(-w/2,H,.05),(w/2,H,.05),(w/2,H,0),(-w/2,H,0)],[[0,1,2],[0,2,3]])],'vernice',NE); return A
    A(sca(w-.006,.12,.014,(0,.070,p-.030),.003),'vernice',NE,1.2,1.4); A(sca(.012,.115,.004,(.18,.07,p-.022),.001,(0,0,8)),'vernice','#4a4d50')
    for s in(-1,1):
        A(sca(.030,H,.034,(s*w/2,H/2,.017),.004),'vernice','#a9a596',1.,1.3); A(sca(.05,.10,p-.05,(s*(w/2),.055,p/2),.006),'vernice',NE)
        A([Me([(s*w/2-.0045+d,y,.0346),(s*w/2-.0015+d,y,.0346),(s*w/2-.0015+d,y+.022,.0346),(s*w/2-.0045+d,y+.022,.0346)],[[0,1,2],[0,2,3]]) for y in np.arange(.22,2.06,.05) for d in(0,.006)],'vernice','#0c0d0e',occ=False)
    A(sca(w,.030,.040,(0,H-.012,.020),.005),'vernice','#a9a596'); return A
for l in(0,1): N['gondola'+'_l'*l]=(lambda l=l:gondola(l))
@pezzo
def fianco():
    """Spalla di chiusura della gondola: pannello sagomato largo 96 cm, con zoccolo e profilo."""
    A=Pezzo(fit=.6); A(est([(-.48,.02),(.48,.02),(.48,.30),(.44,.38),(.40,1.80),(.33,2.08),(.28,2.12),(-.28,2.12),(-.33,2.08),(-.40,1.80),(-.44,.38),(-.48,.30)],.022,(0,0,.011),(0,0,0),.004),'vernice',CR); A(sca(.98,.13,.034,(0,.065,.012),.004),'vernice',NE,1.2,1.5); A([bul((x,y,.024),.008,.005,(90,0,0)) for x in(-.25,.25) for y in(.5,1.15,1.8)],'acciaio'); return A
@pezzo
def corona():
    """Insegna sopra la testata: cassonetto con OFFERTA su due facce."""
    A=Pezzo(False,fit=.6); A(sca(1.0,.30,.06,(0,2.28,.20),.008),'vernice',RO,.8); A([fil([(x,2.08,.03),(x,2.16,.06),(x,2.26,.18)],.008,6) for x in(-.4,.4)],'zinco'); A([st('offerta',.92,.25,(0,2.28,.2315)),st('offerta',.92,.25,(0,2.28,.1685),(0,180,0))],'stampe'); return A
@pezzo
def telaio_insegna():
    """Cornice del cartello di corsia appeso, 2,6 x 1 m, centro in y=0, con tiranti fino a +1,1."""
    A=Pezzo(False,fit=.9); w,h=2.62,.99; P=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
    A([sca(w+.05,.035,.05,(0,s*h/2,0),.005) for s in(-1,1)]+[sca(.035,h+.05,.05,(s*w/2,0,0),.005) for s in(-1,1)],'zinco'); A([sca(.05,.05,.06,(x,y,0),.006) for x,y in P],'vernice',GO); A([fil([(x,h/2,0),(x*1.02,1.12,0)],.0035,4) for x in(-1.1,1.1)],'acciaio'); A([tor([(.006,-.015),(.014,-.012),(.014,.012),(.006,.015)],8,(x,h/2+.03,0)) for x in(-1.1,1.1)],'zinco'); return A
@pezzo
def plafoniera():
    """Plafoniera industriale doppio tubo, 1,55 m lungo X, luce a y=0; catenelle fino a +.34."""
    A=Pezzo(False,fit=.8,raggi=24); L=1.55; A(est([(-.045,.055),(-.085,.015),(-.105,-.022),(-.100,-.024),(-.078,.012),(-.040,.050),(.040,.050),(.078,.012),(.100,-.024),(.105,-.022),(.085,.015),(.045,.055)],L,(0,0,0),(0,90,0)),'vernice','#c4c6bd',.9); A(sca(L-.03,.05,.08,(0,.080,0),0),'vernice','#8e918b'); A([est([(-.105,-.024),(.105,-.024),(.085,.018),(.045,.058),(-.045,.058),(-.085,.018)],.006,(s*L/2,0,0),(0,90,0)) for s in(-1,1)],'vernice','#a9aba4')
    A([tor([(.0135,-L/2+.045),(.0135,L/2-.045)],8,(0,.006,z),(0,0,90)) for z in(-.045,.045)],'luce'); A([sca(.018,.045,.026,(s*(L/2-.03),.012,z),0) for s in(-1,1) for z in(-.045,.045)],'vernice',BL); A([fil([(s*.55,.10,0),(s*.55,.345,0)],.004,3,cap=False) for s in(-1,1)],'zinco'); return A
@pezzo
def plafoniera_spenta():
    A=plafoniera(); A.P=[(m,'vernice' if k=='luce' else k,'#6f7674' if k=='luce' else t,*r) for m,k,t,*r in A.P]; return A
@pezzo
def plafoniera_rotta():
    """Spenta, un tubo caduto a meta', sporco."""
    A=plafoniera(); T=[q for q in A.P if q[1]=='luce'][0]; A.P=[q for q in A.P if q[1]!='luce']; A(cil(.0135,1.40,8,(-.10,-.16,.045),(0,0,103),0),'vernice','#7c827e'); A(fil([(.62,.0,-.045),(.60,-.10,-.04),(.66,-.22,-.02),(.63,-.30,.01)],.003,4),'vernice',RO); return A
@pezzo
def trave_ret():
    """Trave reticolare, 2,4 m lungo X, filo superiore y=0, alta 45 cm."""
    A=Pezzo(False,fit=.9,raggi=20); c='#5a625f'; H=.45; A([sca(2.4,.045,.006,(0,y,s*.022),0) for y in(-.0225,-H+.0225) for s in(-1,1)]+[sca(2.4,.006,.05,(0,y,0),0) for y in(-.003,-H+.003)],'vernice',c,1.1); x=np.linspace(-1.2,1.2,7)
    A([fil([(x[i],-.02 if i%2 else -H+.02,0),(x[i+1],-H+.02 if i%2 else -.02,0)],.013,4) for i in range(6)],'vernice',c,1.1); A([sca(.10,.07,.012,(q,-.03 if i%2 else -H+.03,0),0) for i,q in enumerate(x[1:-1],1)],'vernice',c); return A
@pezzo
def condotto():
    """Condotto d'aria spiroidale, 2,4 m lungo X, diametro 50, asse a y=0, con flangia e fascetta sospesa."""
    A=Pezzo(False,fit=9,raggi=24,R=.9); r=.25; pr=[]; k=3
    for i in range(k): x=-1.2+2.4*i/k; pr+=[(r,x+.004),(r+.007,x+.015),(r,x+.026)]
    pr+=[(r,1.2)]; A(tor(pr,14,(0,0,0),(0,0,-90)),'zinco','#b4babb'); A([tor([(r,-.018),(r+.028,-.018),(r+.028,.018),(r,.018)],14,(x,0,0),(0,0,-90)) for x in(-1.19,)],'zinco','#8f9696'); a=np.linspace(-.2,np.pi+.2,14); A(fil([(.2,-(r+.008)*math.sin(q),(r+.008)*math.cos(q)) for q in a[::2]],.007,3,cap=False),'zinco'); A([fil([(.2,.02,s*(r+.01)),(.2,.62,s*(r+.01))],.005,3,cap=False) for s in(-1,1)],'acciaio'); return A
@pezzo
def bocchetta():
    """Diffusore sotto il condotto, y=0 asse del condotto: griglia sporca con alette storte."""
    A=Pezzo(False,fit=9); A(sca(.62,.14,.34,(0,-.29,0),.006),'zinco','#a4abab'); A([sca(.66,.018,.03,(0,-.365,s*.175),0) for s in(-1,1)]+[sca(.03,.018,.38,(s*.315,-.365,0),0) for s in(-1,1)],'vernice','#a7a89f'); A([sca(.60,.004,.030,(0,-.364,z),0,(28+(12 if i==4 else 0),0,0)) for i,z in enumerate(np.linspace(-.14,.14,9))],'vernice','#8f9088'); return A
@pezzo
def canalina():
    """Passerella portacavi, 2,4 m lungo X, fondo y=0, coi cavi dentro e uno che pende."""
    A=Pezzo(False,fit=9,raggi=20); g=np.random.RandomState(3); A([sca(2.4,.055,.004,(0,.027,s*.10),0) for s in(-1,1)]+[sca(.028,.004,.20,(x,.002,0),0) for x in np.linspace(-1.05,1.05,7)],'zinco'); C=[GO,'#5a5d60',RO,'#39404a',GO,'#c9c7bd']
    for i in range(5): z=-.072+i*.036; A(fil([(x,.018+g.uniform(0,.012),z+g.normal(0,.006)) for x in np.linspace(-1.2,1.2,5)],.011+.004*(i%2),3,cap=False),'vernice',C[i],1.2)
    A(fil([(-.2,.03,.09),(-.15,.05,.13),(.1,-.16,.14),(.5,-.20,.13),(.8,.04,.13),(.86,.02,.08)],.007,3,cap=False),'vernice',GO); A([fil([(x,.0,s*.12),(x,.7,s*.12)],.004,3,cap=False) for x in(-.8,.8) for s in(-1,1)]+[sca(.03,.012,.26,(x,-.008,0),0) for x in(-.8,.8)],'acciaio'); return A
@pezzo
def tubo_acqua():
    """Tubo antincendio rosso, 2,4 m lungo X, asse y=0: giunto scanalato, sprinkler, collare."""
    A=Pezzo(False,fit=9,raggi=20); A(tor([(.038,-1.2),(.038,1.2)],10,(0,0,0),(0,0,90)),'vernice',RO,.9); A([tor([(.038,-.03),(.050,-.028),(.050,.028),(.038,.03)],10,(-1.1,0,0),(0,0,90)),sca(.05,.03,.13,(-1.1,0,0),0)],'vernice','#7a1814'); A(fil([(.3,-.03,0),(.3,-.10,0)],.013,5,cap=False),'acciaio'); A([sca(.032,.004,.032,(.3,-.150,0),0),fil([(.288,-.10,0),(.284,-.125,0),(.3,-.15,0)],.003,3,cap=False),fil([(.312,-.10,0),(.316,-.125,0),(.3,-.15,0)],.003,3,cap=False)],'ottone' if 0 else 'acciaio','#c9a25a'); A(fil([(.3,-.143,0),(.3,-.113,0)],.0035,3,cap=False),'vernice','#d23a1e'); A(tor([(.042,-.012),(.042,.012)],10,(.8,0,0),(0,0,90)),'zinco'); A(fil([(.8,.04,0),(.8,.62,0)],.005,3,cap=False),'zinco'); return A
@pezzo
def colonna():
    """Pilastro in cemento 45x45, alto 5,2: paraspigoli gialli e neri, intonaco scheggiato, cavidotto, presa."""
    A=Pezzo(fit=.45,raggi=40,R=.9); A(sca(.45,5.2,.45,(0,2.6,0),.018),'cemento','#cfcabb'); 
    for sx in(-1,1):
        for sz in(-1,1):
            r=(0,{(1,1):0,(1,-1):90,(-1,-1):180,(-1,1):270}[(sx,sz)],0)
            for i in range(6): A(est([(-.075,.0),(.0,.0),(.0,-.075),(.010,-.075),(.012,.012),(-.075,.010)],.18,(0,0,0),(-90,0,0)).mv((.226,.09+i*.18,.226)).mv((0,0,0),r),'vernice',GI if i%2 else GO,1.2)
    A(sca(.47,.10,.47,(0,.05,0),.006),'vernice',NE); A([sca(.05,3.9,.03,(.10,3.2,.238),.004),sca(.09,.13,.045,(.10,1.20,.245),.008)],'vernice',BL); A(st('tensione',.09,.09,(.10,1.45,.2545)),'stampe'); return A
@pezzo
def estintore():
    """Estintore a polvere sul gancio, con cartello. Origine sul muro a terra."""
    A=Pezzo(False,fit=9); A(tor([(0,.86),(.055,.86),(.075,.875),(.078,.90),(.078,1.26),(.070,1.31),(.045,1.345),(.022,1.355),(.020,1.38)],18,(0,0,.10)),'vernice',RO,.7); A([cil(.024,.035,10,(0,1.395,.10)),sca(.02,.02,.11,(0,1.42,.12),.003),sca(.018,.012,.12,(0,1.45,.125),.003,(-14,0,0))],'vernice',GO); A(fil([(.02,1.40,.10),(.07,1.40,.11),(.10,1.32,.12),(.098,1.05,.13),(.09,.95,.14)],.009,7),'vernice',GO); A(tor([(.009,0),(.018,.07),(.017,.10)],10,(.09,.86,.14)),'vernice',GO); A([sca(.09,.03,.012,(0,1.30,.012),.002),fil([(-.06,1.30,.02),(-.085,1.29,.10),(-.05,1.28,.165),(.05,1.28,.165),(.085,1.29,.10),(.06,1.30,.02)],.004,4)],'zinco'); A(giro_e((0,1.06,.10),.0788),'stampe'); A(st('estintore',.22,.22,(0,1.82,.006)),'stampe'); return A
def giro_e(c,r):
    m=fog(lambda u,v:(r*math.sin((u-.5)*1.5),.09-.18*v,r*math.cos((u-.5)*1.5)),8,2); x,y,a,b=[q/2048 for q in ST['attenti'][:4]]; P=m.v; m.uv=np.array([[[x+a*(math.asin(P[k][0]/r)/1.5+.5),y+b*(.5-P[k][1]/.18)] for k in f] for f in m.t]); m.t=m.t[:,[0,2,1]] if (m.norm()[:,2].sum()<0) else m.t; m.uv=np.array([[[x+a*(math.asin(P[k][0]/r)/1.5+.5),y+b*(.5-P[k][1]/.18)] for k in f] for f in m.t]); return m.mv(c)
@pezzo
def telecamera():
    """Telecamera a soffitto col braccio. y=0 il soffitto, guarda +Z in basso."""
    A=Pezzo(False,fit=9); A([cil(.05,.02,14,(0,-.01,0)),fil([(0,0,0),(0,-.28,0),(0,-.33,.04)],.014,8)],'vernice',BL); A([sca(.085,.075,.24,(0,-.36,.10),.010,(18,0,0)),sca(.10,.012,.28,(0,-.317,.115),.004,(18,0,0))],'vernice',BL); A(tor([(.030,0),(.034,.02),(.026,.024),(.022,.010),(0,.008)],14,(0,-.398,.222),(108,0,0)),'vernice',GO,.4); A(cil(.005,.006,8,(.028,-.385,.222),(108,0,0)),'rossa'); A(fil([(0,-.30,-.01),(-.03,-.34,-.05),(-.01,-.35,-.02)],.004,4),'vernice',GO); return A
@pezzo
def specchio():
    """Specchio convesso antitaccheggio, diametro 60, sul muro a +Z."""
    A=Pezzo(False,fit=9); A(tor([(.31,0),(.30,.035),(.25,.075),(.17,.115),(.08,.138),(0,.145)],28,(0,0,.06),(90,0,0)),'acciaio','#e9eeee',.18,0); A(tor([(.30,.0),(.325,.0),(.332,.02),(.318,.045),(.30,.04)],28,(0,0,.055),(90,0,0)),'vernice',GO); A(fil([(0,-.02,0),(0,0,.07)],.02,8),'zinco'); return A
@pezzo
def cestini():
    """Pila di cestini rossi incastrati, 11 pezzi, manici in giu', su base con ruote."""
    A=Pezzo(fit=9,raggi=24,R=.5); g=np.random.RandomState(8); A(sca(.50,.03,.36,(0,.06,0),.006),'zinco'); A([cil(.03,.02,10,(x,.03,z),(0,0,90)) for x in(-.2,.2) for z in(-.14,.14)],'vernice',GO)
    for i in range(11):
        y=.08+i*.072; c=(g.normal(0,.004),y,g.normal(0,.004)); r=(0,g.normal(0,1.2),0); top=i in(0,10); w0,d0,w1,d1,h=.17,.11,.225,.155,.23; K=[(-1,-1),(1,-1),(1,1),(-1,1)]
        rim=[(a*w1,h,b*d1) for a,b in K]; A(fil([(a*(w1-.02*(k==1)),h,b*(d1-.02*(k==0))) for (a,b) in K for k in((0,1) if a*b>0 else (1,0))],.0085,5,True).mv(c,r),'vernice',RO,.8)
        def par(s,n,vv=2,top=top):
            L=[]
            for a in range(4):
                p,q=K[a],K[(a+1)%4]
                for u in np.linspace(.08,.92,n): e=[p[0]*(1-u)+q[0]*u,p[1]*(1-u)+q[1]*u]; L.append(fil([(e[0]*w1,h,e[1]*d1),(e[0]*w0,0 if top else h-.085,e[1]*d0)],.0045,3,cap=False))
            return L
        if top: A([m.mv(c,r) for m in par(1,9)]+[fil([(a*(w0+(w1-w0)*q),h*q,b*(d0+(d1-d0)*q)) for a,b in K],.005,3,True).mv(c,r) for q in(.0,.35,.7)]+[fil([(x,.0,-d0),(x,.0,d0)],.004,3).mv(c,r) for x in np.linspace(-.14,.14,7)],'vernice',RO,.8)
        else:
            for a in range(4):
                p,q=K[a],K[(a+1)%4]; P=[(p[0]*w1,h,p[1]*d1),(q[0]*w1,h,q[1]*d1),(q[0]*(w1-.02),h-.075,q[1]*(d1-.02)),(p[0]*(w1-.02),h-.075,p[1]*(d1-.02))]; A(Me([np.array(v) for v in P],[[0,1,2],[0,2,3]]).mv(c,r),'vernice','#7a1a16',.9)
    y=.08+10*.072; A([fil([(s*.10,y+.23,-.15),(s*.115,y+.30,-.10),(s*.115,y+.315,0),(s*.115,y+.30,.10),(s*.10,y+.23,.15)],.007,5) for s in(-1,1)],'vernice',GO); return A
@pezzo
def espositore():
    """Espositore di cartone da terra con tre vaschette e la cresta stampata: 60x40x155."""
    import merce as K
    A=Pezzo(fit=.6,raggi=30,R=.5); A([sca(.60,.30,.40,(0,.15,0),.004),sca(.60,1.05,.012,(0,.75,-.194),.002)]+[sca(.012,1.05,.39,(s*.294,.75,0),.002) for s in(-1,1)],'cartone','#c9302a'); A(sca(.60,.36,.010,(0,1.42,-.192),.002,(-4,0,0)),'cartone','#c9302a'); A(st('offerta',.54,.20,(0,1.44,-.184),(-4,0,0)),'stampe'); o=K.Q(); g=np.random.RandomState(2)
    for k,y in enumerate((.32,.66,1.0)):
        A([sca(.58,.012,.38,(0,y,0),.002),sca(.58,.09,.008,(0,y+.04,.192),.002)],'cartone','#d8453a')
        for i in range(3 if k<2 else 2):
            for m,t in K.busta(('patatine','caramelle','gocciole')[k],.18,.25,.09,0,g): o.add(m.mv((-.19+i*.19,y+.01,.06),(-10,g.normal(0,5),g.normal(0,3))),t)
    o.metti(A); return A
@pezzo
def isola():
    """Bancale promozionale 1,2x0,8: fascia di cartone e muro di lattine sbrecciato da un lato."""
    import merce as K
    import ambiente as E
    A=E.pallet(); A.fit=9; A.raggi=26; A.R=.5; o=K.Q(); g=np.random.RandomState(6); r=.052; h=.125; ny=6
    for l in range(ny):
        for i in range(11):
            for k in range(7):
                bordo=i in(0,10) or k in(0,6); alto=l==ny-1 or (l>=ny-3 and i>6)
                if not(bordo or alto) or (l>=ny-3 and i>7+(g.rand()<.4)-(l-(ny-3))) or (l==ny-1 and g.rand()<.35): continue
                x,z=-.52+i*2*r,-.31+k*2*r; f=0 if (k==6 or i==10) and l>1 else 1; ry=0 if k==6 else 180 if k==0 else 90 if i==10 else -90 if i==0 else g.uniform(0,360)
                for m,t in K.lattina('pelati',r*.98,h,0,1,g): o.add(m.mv((x,.152+l*(h+.003),z),(0,ry+g.normal(0,9),0)),t)
        A(sca(1.16,.003,.76,(-.0 if l<ny-3 else -.12,.151+l*(h+.003),0),0) if l else sca(1.17,.14,.77,(0,.215,0),.003),'cartone','#c8b08a' if l else '#c9302a')
    o.metti(A); A([st('offerta',.7,.13,(0,.215,.388)),st('offerta',.7,.13,(0,.215,-.388),(0,180,0))],'stampe'); return A
@pezzo
def quadro_elettrico():
    """Quadro elettrico a parete con sportello socchiuso, interruttori, canaline. Origine sul muro."""
    A=Pezzo(False,fit=.5); A(sca(.62,.90,.18,(0,1.45,.09),.006),'vernice','#9aa09c'); A(sca(.52,.78,.006,(0,1.45,.183),.002),'vernice','#6d7370'); A([sca(.018,.075,.05,(-.20+i*.037,1.62-j*.26,.195),0) for j in range(3) for i in range(11)],'vernice',NE); A([sca(.010,.028,.018,(-.20+i*.037,1.625-j*.26+(.008 if (i*7+j)%5 else -.012),.226),0) for j in range(3) for i in range(11)],'vernice',BL); A(sca(.60,.88,.014,(0,0,0),.004).mv((.30,0,.007)).mv((-.30,1.45,.20),(0,-72,0)),'vernice','#8d938f'); A([cil(.022,1.0,10,(x,2.4,.05),(0,0,0),0) for x in(-.18,-.1,.12)],'vernice','#7c8280'); A([sca(.09,.02,.05,(x,2.3,.03),.003) for x in(-.18,-.1,.12)],'zinco'); A(st('tensione',.18,.18,(0,.90,.004)),'stampe'); return A
@pezzo
def altoparlante():
    A=Pezzo(False,fit=9); A(sca(.22,.32,.16,(0,0,.12),.018,(14,0,0)),'vernice',BL); A(sca(.17,.27,.01,(0,-.018,.205),.008,(14,0,0)),'vernice',GO,1.4); A([sca(.166,.004,.006,(0,-.13+i*.022,.183+(.0055*i)*0+.027-i*0,),.001) for i in range(0)] or sca(.05,.05,.06,(0,0,.03),.005),'zinco'); return A
@pezzo
def battiscopa():
    """Paraurti basso da corsia, 2,4 m lungo X: tubo cromato su staffe e zoccolo di gomma. Muro a z=0."""
    A=Pezzo(fit=.9,raggi=26); A(est([(0,0),(.018,0),(.018,.10),(.010,.115),(0,.118)],2.4,(0,0,0),(0,-90,0)),'vernice',NE,1.4); A(tor([(.024,-1.2),(.024,1.2)],10,(0,.34,.085),(0,0,90)),'acciaio'); A([sca(.05,.09,.012,(x,.34,.006),0) for x in(-.8,0,.8)]+[fil([(x,.34,.01),(x,.34,.075)],.013,6,cap=False) for x in(-.8,0,.8)],'zinco'); return A
@pezzo
def cartacce():
    """Volantini calpestati e scontrini, 1,6 m: fogli mossi appoggiati a terra."""
    A=Pezzo(fit=9,R=.2); g=np.random.RandomState(21)
    for i in range(13):
        n=['locandina1','locandina2','foglio','foglio2','locandina3','prezzi2'][i%6]; w=(.21,.21,.21,.21,.21,.10)[i%6]; h=.29 if i%6<5 else .05; f=g.uniform(0,6,3); a=g.uniform(0,360); k=g.uniform(.004,.022); x,y,p,q=[v/2048 for v in ST[n][:4]]; nu=5
        m=fog(lambda u,v:((u-.5)*w,.004+k*abs(math.sin(u*3+f[0]))*abs(math.sin(v*4+f[1]))+k*max(0,u+v-1.4)*3,(v-.5)*h),nu,nu,ang=80); uv=[(x+p*u,y+q*v) for v in np.linspace(0,1,nu) for u in np.linspace(0,1,nu)]; m.uv=np.array([[uv[j] for j in t] for t in m.t]); m=m if m.norm()[:,1].sum()>0 else Me(m.v,m.t[:,[0,2,1]],None,m.uv[:,[0,2,1]],80); A(m.mv((g.normal(0,.42),i*.0006,g.normal(0,.42)),(0,a,0)),'stampe','#d8d2c4',occ=False)
    return A
@pezzo
def rovesciati():
    """Merce caduta in corsia: lattine rotolate, una passata rotta nella sua pozza, scatole schiacciate."""
    import merce as K
    A=Pezzo(fit=9,raggi=26,R=.3); o=K.Q(); g=np.random.RandomState(17)
    for fo,n,w,h,d,x,z in(('lattina','pelati',.038,.112,0,-.5,.2),('lattina','ceci',.038,.112,0,-.2,-.45),('lattina','fagioli',.038,.112,0,.35,.5),('lattina','mais',.036,.078,0,.7,-.1),('lattina','tonno',.043,.05,0,-.75,-.3),('bott','olio',.038,.305,0,.15,-.7),('conf','riso',.12,.17,.065,-.1,.55),('conf','crackers',.155,.225,.075,.55,-.5),('busta','penne',.165,.25,.075,-.6,.65),('busta','fusilli',.165,.25,.08,.2,.0)):
        tondo=fo in('lattina','bott'); a=g.uniform(0,360)
        for m,t in K.FORME[fo](n,w,h,d,0,g): o.add((m if n in('tonno','ceci') else m.mv((0,0,0),(-90,0,0)).mv((0,w if tondo else d/2,0))).mv((x,0,z),(0,a,0)),t)
    o.metti(A); f=g.uniform(0,6,5); n=30; P=[(-.35,.004,-.12)]+[(-.35+(.24+.07*math.sin(a*3+f[0])+.05*math.sin(a*5+f[1]))*math.cos(a),.002,-.12+(.20+.06*math.sin(a*2+f[2])+.03*math.sin(a*7+f[3]))*math.sin(a)) for a in np.linspace(0,2*np.pi,n,endpoint=False)]; A(Me(P,[[0,1+(i+1)%n,1+i] for i in range(n)],ang=80),'vernice','#6a120c',.35,0,0,occ=False); A([Me(np.array([[0,0,0],[.05,0,.01],[.02,.0,.05],[.02,.03,.02]])*g.uniform(.5,1.2),[[0,1,3],[1,2,3],[2,0,3]],ang=20).mv((-.35+g.normal(0,.1),.004,-.12+g.normal(0,.08)),(0,g.uniform(0,360),0)) for _ in range(9)],'vernice','#3a4a30',.3); return A
def registra(D): D.update(N)
