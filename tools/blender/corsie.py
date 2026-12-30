"""Pezzi delle scene nascoste fra le corsie: la piramide, la corsia zero ferma al Natale del 1978, il bivacco e gli ex voto.

Ogni scena e' una cosa che qualcuno ha fatto e lasciato li': oggetti che si spiegano a vicenda, non merce sparsa. Origine a terra, fronte +Z."""
from modulo import *
import merce as K
from negozio import BL,NE,GO,RO,GI,GR,CR
N={}
def pezzo(f): N[f.__name__]=f; return f
AC='acciaio'
def intero(L,A,p=(0,0,0),r=(0,0,0),k=1.):
    o=K.Q()
    for m,t in L: o.add((m if k==1 else Me(m.v*k,m.t,m.e,m.uv,m.ang)).mv(p,r),t)
    o.metti(A)
def merci(f,*a):
    K.SCOPERTO[0]=True
    try: return f(*a)
    finally: K.SCOPERTO[0]=False
@pezzo
def lattina():
    """Barattolo di pelati da un chilo, chiuso tutt'intorno: la piramide ne usa piu' di cento copie."""
    A=Pezzo(False,fit=9); intero(merci(K.lattina,'pelati',.075,.17,0,0,np.random.RandomState(1)),A); return A
@pezzo
def base_piramide():
    """Pedana promozionale quadrata di 2,2 m con gonna di cartone e cartello SOTTOCOSTO sui quattro lati."""
    A=Pezzo(fit=9,raggi=24); A(sca(2.2,.05,2.2,(0,.165,0),.004),'legno','#b99a6c',1.2,1.); A([sca(2.16,.14,.02,(0,.07,s*1.08),.003) for s in(-1,1)]+[sca(.02,.14,2.16,(s*1.08,.07,0),.003) for s in(-1,1)],'cartone','#b52a1c')
    A([st('offerta',.75,.13,(x+(0),.075,1.092)) for x in(-.55,.55)]+[st('offerta',.75,.13,(x,.075,-1.092),(0,180,0)) for x in(-.55,.55)]+[st('offerta',.75,.13,(s*1.092,.075,x),(0,90*s,0)) for x in(-.55,.55) for s in(-1,1)],'stampe'); return A
# ---------------------------------------------------------------- corsia zero
def abete(): 
    g=np.random.RandomState(78); P=[]
    for i in range(11):
        y=.42+i*.165; R=.70*(1-i/11.6); n=13-i//2
        for j in range(n): a=6.283*(j+.5*(i%2))/n+g.normal(0,.05); P.append((a,y+g.normal(0,.012),R*g.uniform(.90,1.06)))
    return P
@pezzo
def albero_natale():
    """Abete di plastica del 1978, 2,3 m: rami a scopino, palline di vetro, festoni d'argento, puntale; pacchi vuoti ai piedi."""
    A=Pezzo(fit=9,raggi=20,R=.5); g=np.random.RandomState(79); A(cil(.022,2.2,10,(0,1.1,0)),'vernice','#3b4a34',1.3); A(tor([(0,0),(.17,0),(.21,.24),(.215,.28),(0,.28)],20),'vernice',RO,1.); F=[[],[]]
    for a,y,R in abete():
        c,s=math.cos(a),math.sin(a); Q=[(R*t*c,y-.30*R*t*t+.02*math.sin(t*5),R*t*s) for t in(0,.35,.7,1.)]; A(fil(Q,[.006,.006,.005,.003],4),'vernice','#2f4029',1.5)
        for w in(-1,1):
            def foglia(u,v,w=w): t=.10+.90*u; b=np.array([R*t*c,y-.30*R*t*t,R*t*s]); l=(.125*(1-.45*t))*v; return tuple(b+np.array([-s*w*l,.30*l*(1 if v<1 else .2)-.25*l*l*8,c*w*l])+np.array([c,0,s])*l*.55)
            F[g.randint(2)].append(fog(foglia,4,2,0,80)); 
    A([m for m in F[0]]+[Me(m.v,m.t[:,[0,2,1]],None,m.uv[:,[0,2,1]] if m.uv is not None else None,80) for m in F[0]],'vernice','#3c5a36',1.5,0); A([m for m in F[1]]+[Me(m.v,m.t[:,[0,2,1]],None,m.uv[:,[0,2,1]] if m.uv is not None else None,80) for m in F[1]],'vernice','#4d6b40',1.5,0)
    B=[[],[],[]]
    for i,(a,y,R) in enumerate(abete()):
        if i%4==1: k=.036 if i%8==1 else .028; B[(i//4)%3].append(tor([(0,-k),(k*.71,-k*.71),(k,0),(k*.71,k*.71),(k*.2,k*.98),(k*.18,k*1.25),(0,k*1.25)],12,(R*.98*math.cos(a),y-.30*R-.045,R*.98*math.sin(a))))
    for L,t in zip(B,('#a81e16','#c79a34','#c9cdd0')): A(L,'vernice',t,.25,.3)
    A(fil([(( .72*(1-t))*math.cos(t*30),.50+1.72*t-.10*(1-t)+.03*math.sin(t*90),(.72*(1-t))*math.sin(t*30)) for t in np.linspace(0,.97,150)],.013,5),'vernice','#b9bec0',.45,0); A(tor([(0,0),(.03,.01),(.045,.05),(.02,.09),(.028,.12),(.008,.17),(0,.30)],12,(0,2.17,0)),'vernice','#c79a34',.25)
    for x,z,w,h,d,r,t,n in((.52,.34,.34,.20,.26,20,'#7d1a18','#d9b04a'),(-.46,.42,.26,.26,.26,-14,'#274a6a','#d8d4c4'),(.08,.62,.40,.12,.28,6,'#d8c9a0','#a81e16'),(-.62,-.20,.30,.16,.22,70,'#355c3c','#d8d4c4')): A(sca(w,h,d,(x,h/2,z),.006,(0,r,0)),'vernice',t,.9,.8); A([sca(w+.004,h+.004,.03,(x,h/2,z),.001,(0,r,0)),sca(.03,h+.004,d+.004,(x,h/2,z),.001,(0,r,0))],'vernice',n,.6,.6); A([tor([(0,0),(.030,.012),(.034,.030),(0,.02)],10,(x+q*.035,h,z),(0,0,q*-40)) for q in(-1,1)],'vernice',n,.6,.4)
    return A
def _luci(L,tipo):
    A=Pezzo(False,fit=9); A([tor([(0,0),(.010,.004),(.014,.018),(.010,.034),(0,.044)],7,p) for p in L[tipo::3]],'luce',occ=False); return A
_AL=[(R*1.0*math.cos(a+.1),y-.30*R+.004,R*1.0*math.sin(a+.1)) for i,(a,y,R) in enumerate(abete()) if i%2==0]
_CA=[(-1.2+2.4*(i+.5)/12,-.16*math.sin(math.pi*(i+.5)/12)-.075,0) for i in range(12)]
for _i,_n in enumerate('abc'):
    N['albero_luci_'+_n]=(lambda i:lambda:_luci(_AL,i))(_i); N['lucine_'+_n]=(lambda i:lambda:_luci(_CA,i))(_i)
@pezzo
def lucine_filo():
    """Catenaria di lampadine colorate, 2,4 m lungo X, attacchi a y=0: filo e portalampade; le lampadine sono pezzi a parte, uno per colore."""
    A=Pezzo(False,fit=9); A(fil([(-1.2+2.4*t,-.16*math.sin(math.pi*t),0) for t in np.linspace(0,1,17)],.005,5),'vernice','#1f3a26',1.3); A([cil(.009,.030,7,(x,y+.055,z)) for x,y,z in _CA],'vernice','#1f3a26',1.2); return A
def panettone(A,c=(0,0,0),r=0,k=1.,t='#1f3d66'):
    W,H=.21*k,.22*k; T=lambda m:m.mv(c,(0,r,0)); A(T(sca(W,H,W,(0,H/2,0),.004)),'vernice',t,.7,.9); A([T(sca(W+.003,.022*k,W+.003,(0,y*H,0),.001)) for y in(.12,.90)],'vernice','#cfa040',.45,.5); A(T(fil([(-W*.42,H,0),(-W*.30,H+.07*k,0),(W*.30,H+.07*k,0),(W*.42,H,0)],.006*k,6)),'vernice','#a81e16',.8)
    A([T(st('eterna_v',W*.62,H*.52,(0,H*.50,W/2+.002))),T(st('eterna_v',W*.62,H*.52,(0,H*.50,-W/2-.002),(0,180,0)))],'stampe')
@pezzo
def panettoni():
    """Catasta di panettoni mai venduti, scadenza gennaio 1979: 1,3 x .5."""
    A=Pezzo(fit=9,raggi=24); g=np.random.RandomState(5); A(sca(1.30,.12,.52,(0,.06,0),.006),'cartone','#8a2018'); C=('#1f3d66','#7d1a18','#1f3d66','#2f5a3c')
    for l in range(5):
        n=5-l
        for i in range(n):
            for z in(-.125,.125) if l<3 else (0,):
                if l==3 and i==1: continue
                panettone(A,((i-(n-1)/2)*.235,.12+l*.222,z+g.normal(0,.006)),g.normal(0,5),1.,C[g.randint(4)])
    return A
# ---------------------------------------------------------------- ex voto, bivacco
@pezzo
def candele():
    """Lumini rossi e candele colate su un vassoio da banco, 60 cm: fiamme accese."""
    A=Pezzo(fit=9,raggi=24); g=np.random.RandomState(8); A(sca(.60,.022,.34,(0,.011,0),.006),AC)
    for i in range(11):
        x,z=-.24+.12*(i%5)+g.normal(0,.012),(-.10,.03,.12)[i//5]+g.normal(0,.01); h=g.uniform(.05,.17)
        if i%3==0: A(tor([(0,0),(.030,0),(.034,.075),(.031,.075),(.028,.02),(0,.02)],14,(x,.022,z)),'vernice','#8a1410',.35,.3); h=.045
        else: A(tor([(0,0),(.030,.003),(.021,.014),(.0195,h-.008),(.016,h),(.006,h-.006),(0,h-.006)],12,(x,.022,z)),'vernice','#e4dcc4',.8,.5); A([fil([(x+.0195*math.cos(a),.022+h-.004,z+.0195*math.sin(a)),(x+.022*math.cos(a),.022+h*.55,z+.022*math.sin(a))],[.0035,.005],5) for a in g.uniform(0,6.28,3)],'vernice','#ece5d0',.8,.3)
        A(tor([(0,0),(.0055,.010),(.0065,.018),(.003,.034),(0,.045)],7,(x,.022+h+.004,z)),'luce',occ=False)
    return A
@pezzo
def giaciglio():
    """Letto di cartoni e bancali con coperta di divise cucite, cuscino di sacchetti, scarpe allineate, tazza."""
    A=Pezzo(fit=9,raggi=28,R=.5); g=np.random.RandomState(31); A([sca(.115,.024,.92,(-.90+i*.20,.132,0),.003,(0,g.normal(0,.5),0)) for i in range(10)]+[sca(2.0,.10,.09,(0,.06,z),.004) for z in(-.38,0,.38)],'legno','#b3976d',1.2,1.); A([sca(1.92,.012,.86,(.0,.150+i*.012,0),.002,(0,(-1.2,.8,0)[i],0)) for i in range(3)],'cartone','#c4a981')
    def cop(u,v): x=-.34+1.30*u; z=-.50+1.0*v; b=.185+.11*math.sin(math.pi*min(1,max(0,(v-.08)/.84)))**.8*(.75+.25*math.cos(u*2.2)); p=.012*math.sin(u*17+v*6)+.010*math.sin(v*23-u*9)+.008*math.sin(u*31+2); b=min(b,.185+.11) ; k=max(0,abs(v-.5)-.42)/.08; return (x+.02*math.sin(v*9),b*(1-.62*k)+p*(1-k*.6),z)
    A(fog(cop,44,34,.006,80),'tessuto','#7d231c',1.2,.7); A([fil([cop(u,v)+np.array([0,.004,0]) for v in np.linspace(.06,.94,24)],.0022,4) for u in(.33,.66)]+[fil([cop(u,.5)+np.array([0,.004,0]) for u in np.linspace(.02,.98,26)],.0022,4)],'vernice','#e4dcc8',1.)
    def cus(s): return fog(lambda u,v:(-.70+.17*(2*u-1)*(1 if s>0 else -1),.225+s*.065*(max(0,1-abs(2*u-1)**3)*max(0,1-abs(2*v-1)**3))**.5+.008*math.sin(u*14+v*9),.27*(2*v-1)*-1),18,22,0,80)
    A([cus(1),cus(-1)],'tessuto','#cfc8b4',1.1,.5)
    for i,z in enumerate((.60,.72)): A(sca(.29,.022,.095,(-.55,.011,z),.010),'vernice','#141414',1.5); A(fog(lambda u,v,z=z:(-.55-.14+.28*u,.022+(.050+.055*max(0,min(1,(.55-u)/.25)))*math.sin(math.pi*v)**.5,z-.045+.09*(1-v)),14,9,0,70),'vernice','#2b2621',1.2,.8)
    A(tor([(0,0),(.036,0),(.040,.085),(.037,.085),(.034,.008),(0,.008)],16,(-.98,.012,.62)),'vernice','#e8e2d2',.5); A(tor([(0,.060),(.036,.060)],14,(-.98,.012,.62)),'vernice','#1c0e08',.3,0); return A
@pezzo
def radiolina():
    """Radio a transistor accesa su una cassetta rovesciata: antenna estratta, scala illuminata."""
    A=Pezzo(fit=9); A([sca(.42,.035,.012,(0,.05+i*.075,s*.15),.002) for i in range(4) for s in(-1,1)]+[sca(.012,.30,.30,(s*.205,.15,0),.003) for s in(-1,1)]+[sca(.42,.012,.31,(0,.302,0),.002)],'legno','#c2a47a',1.2,1.); A(sca(.28,.17,.075,(0,.395,.02),.014,(0,8,0)),'vernice','#c9602a',.7); A(sca(.15,.12,.006,(-.045,.395,.066),.004,(0,8,0)),'vernice','#1d1a18',1.3); A([sca(.14,.003,.004,(-.045,.345+i*.012,.071),0,(0,8,0)) for i in range(9)],'vernice','#8c867a',.8,.4); A(sca(.075,.030,.004,(.082,.435,.050),.001,(0,8,0)),'luce',occ=False); A([cil(.015,.012,14,(.060+i*.045,.375,.056-i*.006),(90,8,0)) for i in range(2)],AC); A(fil([(-.12,.48,.02),(-.30,.92,-.04)],[.0035,.002],6),AC); return A
@pezzo
def barricata():
    """Sbarramento largo 1,3 m, alto 1,9, su ruote: roll di traverso, assi inchiodate, coperta, cartello scritto a mano."""
    A=Pezzo(fit=9,raggi=28,R=.5); g=np.random.RandomState(17); A([fil([(x,.14,z),(x,1.90,z)],.014,8) for x in(-.62,.62) for z in(-.24,.24)]+[fil([(-.62,y,z),(.62,y,z)],.008,6) for y in np.arange(.20,1.91,.21) for z in(-.24,)]+[fil([(x,.14,-.24),(x,1.88,-.24)],.004,5) for x in np.linspace(-.5,.5,11)],'zinco'); A(sca(1.28,.03,.52,(0,.14,0),.004),'zinco'); A([cil(.055,.03,14,(x,.056,z),(90,20,0)) for x in(-.54,.54) for z in(-.20,.20)],'vernice',NE,1.4)
    A([sca(1.40,.13,.024,(g.normal(0,.03),y,.262),.003,(0,0,r)) for y,r in((.44,4),(.80,-6),(1.14,3),(1.55,-4))],'legno','#a5865c',1.2,1.1); A([cil(.006,.006,8,(x,y,.277),(90,0,0)) for x in(-.60,.60) for y in(.40,.48,.76,.84,1.12,1.18,1.52,1.58)],AC); E.scatolone(A,.56,.40,.40,(-.30,.16,-.0),4,[('eterna_v',.30,.20,0,.2,2)],seed=1); E.scatolone(A,.50,.42,.40,(.30,.16,-.02),-5,[('fragile',.26,.13,0,.2,2)],seed=2); E.scatolone(A,.62,.44,.40,(.02,.58,0),2,[('eterna',.42,.21,0,.2,2)],seed=6); E.scatolone(A,.50,.40,.40,(-.24,1.03,0),-3,[('alto',.10,.10,0,.2,2)],seed=7); E.scatolone(A,.46,.36,.38,(.28,1.03,0),6,[],seed=8); return A
def registra(D):
    global E
    import ambiente as E
    D.update(N)
