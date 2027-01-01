"""Pezzi degli ambienti: python tools/blender/ambiente.py [nomi...]  ->  assets/ambiente.bin (tutti) ; i pezzi gia' cotti restano in assets/hi/pezzi.
Misure prese da guide e schede: rotaia per mezzene a 3,75 m e gancio a 3,3 m (FAO), casse E2 600x400x200, scaffalature portapallet 2700x1100, unita' di raffreddamento
a due ventole col vassoio di raccolta inclinato. Origine a terra al centro, fronte +Z."""
import pickle,concurrent.futures as cf
from modulo import *
D={}
def pezzo(f): D[f.__name__]=f; return f
BL='#cfcdc2'; NE='#2b2d30'; GO='#17181a'; RO='#8f1f1a'; GI='#c08f1e'; GR='#8b9094'
bul=lambda c,r=.009,h=.007,rot=(0,0,0):cil(r,h,6,c,rot,.0012)            # testa di bullone
def griglia(R,n,r,z=0.,k=3,raggi=4):                                      # protezione a cerchi concentrici, asse Z
    A=np.linspace(0,2*np.pi,20,endpoint=False); L=[fil([(q*math.cos(a),q*math.sin(a),z+.028*(1-(q/R)**2)) for a in A],r,k,True) for q in np.linspace(R*.2,R,n)]
    return L+[fil([(math.cos(a)*q,math.sin(a)*q,z+.028*(1-(q/R)**2)-r) for q in np.linspace(.0,R*1.06,6)],r*1.3,k) for a in np.arange(raggi)*2*np.pi/raggi+.4]
def ghiacciolo(c,L,r,seed=0):
    g=np.random.RandomState(seed); k=np.linspace(0,1,7); w=g.normal(0,r*.10,(7,2)).cumsum(0); return fil([(c[0]+a[0],c[1]-L*q,c[2]+a[1]) for q,a in zip(k,w)],r*np.array([1.25,.92,.74,.60,.42,.24,.03])*(1+g.uniform(-.14,.14,7)),5)
# ------------------------------------------------------------------ cella frigorifera
@pezzo
def pannello_cella():
    """Pannello coibentato largo 1,15 m con giunto a incastro, tappi delle camme e sguscia sanitaria."""
    A=Pezzo(fit=.9); H=5.2; A(sca(1.142,H-.02,.036,(0,H/2,.018),.007),'pannello','#ffffff',1.,1.,.5); A(sca(1.15,H,.004,(0,H/2,.002),0),'vernice',GO,1.7)
    for y in(.75,2.45,4.3): A([tor([(.017,0),(0,.005)],6,(s*.535,y,.036),(90,0,0)) for s in(-1,1)],'vernice','#a9aca8',1.1)
    pr=[(0,0),(.075,0),(.052,.006),(.030,.018),(.012,.040),(.004,.075),(0,.10)]; A(est(pr,1.15,(0,0,.036),(0,-90,0)),'vernice','#a8aaa4',1.1); A(sca(1.142,.42,.006,(0,.32,.039),0),'acciaio','#c9cfd2',1.2)
    A([tor([(.007,0),(0,.0045)],5,(s*.5,y,.042),(90,0,0)) for s in(-1,1) for y in(.14,.50)],'acciaio'); return A
@pezzo
def trave():
    """Trave a doppio T, 2,4 m lungo X, filo superiore a y=0."""
    A=Pezzo(False,fit=.8); h,b,t=.20,.10,.011; A(est([(-b/2,-h),(b/2,-h),(b/2,-h+t),(t/2,-h+t),(t/2,-t),(b/2,-t),(b/2,0),(-b/2,0),(-b/2,-t),(-t/2,-t),(-t/2,-h+t),(-b/2,-h+t)],2.4,(0,0,0),(0,90,0),.0025),'vernice','#59615f',1.1); return A
@pezzo
def rotaia():
    """Binario per mezzene, 2,4 m lungo X: piatto a coltello, staffe a collo d'oca e barre filettate fino al soffitto. y=0 e' il filo su cui corre la ruota."""
    A=Pezzo(False,fit=.8); A(sca(2.4,.065,.012,(0,-.0325,0),.002),'zinco')
    for x in(-.6,.6):
        A(fil([(x,-.045,.010),(x,-.045,.055),(x,-.02,.095),(x,.06,.112),(x,.16,.10),(x,.22,.05),(x,.24,0)],.0125,6,cap=False),'zinco','#c4c9c9'); A([sca(.07,.075,.010,(x,-.035,.011),0),sca(.11,.012,.11,(x,.245,0),0)],'zinco'); A([cil(.008,.008,6,(x+s*.02,-.035,.018),(90,0,0),0) for s in(-1,1)],'acciaio')
        A(fil([(x,.25,0),(x,1.45,0)],.008,4,cap=False),'zinco'); A(sca(.022,.012,.022,(x,.258,0),0),'acciaio')
    return A
@pezzo
def gancio():
    """Carrucola con gola, staffa, girella e gancio a S. y=0 e' il filo della rotaia: la mezzena si appende a -.46."""
    A=Pezzo(False); A(tor([(.004,-.013),(.036,-.013),(.036,-.0085),(.027,-.006),(.027,.006),(.036,.0085),(.036,.013),(.004,.013)],12,(0,.027,0),(90,0,0)),'acciaio'); A(cil(.007,.062,8,(0,.027,.012),(90,0,0)),'zinco')
    A(fil([(0,.027,.034),(0,.075,.038),(0,.082,.030),(0,-.02,.036),(0,-.10,.030),(0,-.145,.006),(0,-.165,0)],[.006,.006,.007,.010,.010,.009,.008],4,cap=False),'zinco'); A([cil(.015,.034,7,(0,-.180,0)),cil(.010,.02,6,(0,-.205,0))],'acciaio')
    a=np.linspace(0,np.pi*1.12,7); A(fil([(0,-.21,0),(0,-.25,0),(0,-.285,.006)]+[(0,-.372-.052*math.sin(q)-.030*(q/np.pi),.052-.052*math.cos(q)) for q in a],[.008]*4+[.0085]*3+[.007,.005,.0015],5),'acciaio'); return A
@pezzo
def evaporatore():
    """Raffreddatore a soffitto a due ventole: 2,1 m. y=0 e' il soffitto, soffia verso +Z. Le pale stanno nel pezzo `pala`."""
    A=Pezzo(False,fit=.5); W,H,Q=2.1,.62,.62; y0=-.16-H; ym=-.16-H/2
    A([sca(W,.018,Q,(0,-.16,0),.004),sca(.02,H,Q,(-W/2,ym,0),.004),sca(.02,H,Q,(W/2,ym,0),.004)],'vernice',BL,1.05); fr=.225; cx=.52
    for s in(-1,1):   # frontale con bocca svasata
        a=np.linspace(0,2*np.pi,32,endpoint=False); o=[]; 
        for q in a: m=1/max(abs(math.cos(q))/(W/4),abs(math.sin(q))/(H/2)); o.append((math.cos(q)*m,math.sin(q)*m))
        v=np.concatenate([[(x,y,Q/2) for x,y in o],[(fr*1.08*math.cos(q),fr*1.08*math.sin(q),Q/2) for q in a],[(fr*1.02*math.cos(q),fr*1.02*math.sin(q),Q/2+.030) for q in a],[(fr*math.cos(q),fr*math.sin(q),Q/2+.026) for q in a],[(fr*.97*math.cos(q),fr*.97*math.sin(q),Q/2-.09) for q in a]]); t=[]
        for i in range(4):
            for j in range(32): k=(j+1)%32; t+=[[i*32+j,i*32+k,(i+1)*32+k],[i*32+j,(i+1)*32+k,(i+1)*32+j]]
        A(Me(v,t,ang=40).mv((s*W/4,ym,0)),'vernice',BL,1.05); A([m.mv((s*W/4,ym,Q/2+.030)) for m in griglia(fr,7,.0026)],'vernice',NE,1.0); A([sca(.022,.34,.014,(s*W/4,ym,Q/2-.10),.003),sca(.34,.022,.014,(s*W/4,ym,Q/2-.10),.003),cil(.062,.12,16,(s*W/4,ym,Q/2-.16),(90,0,0))],'vernice',NE,1.1)
    A([sca(.0016,H-.05,Q-.20,(x,ym,-.08),0) for x in np.linspace(-W/2+.05,W/2-.05,40)],'zinco','#aeb6b8',occ=False,fit=9); A(sca(W-.05,H-.06,.01,(0,ym,.03),0),'vernice',GO,1.6)
    for i in range(6): y=y0+.07+i*.095; A([fil([(W/2+.012,y,-.24),(W/2+.055,y,-.23),(W/2+.055,y,-.13),(W/2+.012,y,-.12)],.008,6),fil([(W/2+.012,y+.045,-.06),(W/2+.055,y+.045,-.05),(W/2+.055,y+.045,.05),(W/2+.012,y+.045,.06)],.008,6)],'acciaio','#c07a4e')
    A(est([(-Q/2-.05,y0-.05),(0,y0-.10),(Q/2+.05,y0-.05),(Q/2+.05,y0-.01),(Q/2+.04,y0-.01),(Q/2+.04,y0-.045),(0,y0-.092),(-Q/2-.04,y0-.045),(-Q/2-.04,y0-.01),(-Q/2-.05,y0-.01)],W+.12,(0,0,0),(0,90,0),.002),'zinco','#c8cdcd'); A(fil([(-.6,y0-.09,0),(-.6,y0-.17,0),(-.6,y0-.20,-.05),(-.6,y0-.21,-.36)],.020,10),'vernice','#6d7274')
    A([fil([(x,-.15,z),(x,0,z)],.007,6) for x in(-.9,.9) for z in(-.22,.22)],'zinco'); g=np.random.RandomState(3)
    A([ghiacciolo((x,y0-.055-.03*g.rand(),g.choice([-1,1])*(Q/2+.045)*g.uniform(.5,1)),g.uniform(.08,.42),g.uniform(.010,.024),i) for i,x in enumerate(np.linspace(-W/2,W/2,20))],'ghiaccio',us=0); A(st('gelo',.16,.16,(W/2-.14,-.26,Q/2+.002)),'stampe'); return A
@pezzo
def pala():
    """Ventola a cinque pale, asse Z."""
    A=Pezzo(False,raggi=12); A(cil(.05,.05,14,(0,0,0),(90,0,0)),'zinco','#5a5f61')
    for i in range(5): A(fog(lambda u,v:V3((.045+.165*u)*math.cos(1.05*(v-.5)*(1-.25*u)+.25*u),(.045+.165*u)*math.sin(1.05*(v-.5)*(1-.25*u)+.25*u),.075*(v-.5)*(1-.45*u)),6,5,.0018).mv(r=(0,0,72*i)),'zinco','#8f9698')
    return A
@pezzo
def porta_cella():
    """Porta scorrevole coibentata 3,2 x 3,1 m vista dall'interno (+Z): telaio, lamiera antiurto, maniglione, sblocco interno, carrelli."""
    A=Pezzo(fit=.6); W,H=3.24,3.12; A(sca(W-.10,H-.10,.10,(0,H/2+.02,0),.010),'pannello','#ffffff',.9,1.,.5); pr=[(0,0),(.075,0),(.075,.012),(.060,.022),(.060,.108),(.075,.118),(.075,.130),(0,.130)]
    for y,q in((.045,0),(H-.005,180)): A(est([(x,z-.065) for x,z in pr],W,(0,y-(.025 if q==0 else -.025),0),(0,-90,0) if q==0 else (180,-90,0),.002),'acciaio','#cdd3d5')
    for s in(-1,1): A(sca(.07,H-.02,.128,(s*(W/2-.035),H/2+.02,0),.006),'acciaio','#cdd3d5')
    for z in(-1,1): A(sca(W-.16,1.05,.005,(0,.62,z*.0525),.0015),'acciaio',ruv=1.25); A([bul((x,y,z*.057),.008,.005,(90,0,0)) for x in np.linspace(-W/2+.14,W/2-.14,7) for y in(.13,1.11)],'acciaio')
    for z in(-1,1): A([fil([(W/2-.28,.95,z*.06),(W/2-.28,.95,z*.125),(W/2-.28,1.0,z*.135),(W/2-.28,1.62,z*.135),(W/2-.28,1.67,z*.125),(W/2-.28,1.67,z*.06)],.016,12)]+[cil(.034,.012,16,(W/2-.28,y,z*.058),(90,0,0)) for y in(.95,1.67)],'acciaio')
    A([cil(.05,.05,20,(W/2-.28,1.98,.075),(90,0,0)),cil(.020,.07,12,(W/2-.28,1.98,.11),(90,0,0))],'vernice','#2c7a4e',.7); A(st('uscita',.42,.21,(W/2-.62,1.98,.054)),'stampe'); A(st('uomo',.52,.26,(-.35,1.75,.054)),'stampe'); A(st('gelo',.30,.30,(-1.1,1.75,.054)),'stampe')
    for x in(-W/2+.40,W/2-.40): A([sca(.10,.30,.012,(x,H+.05,.071),.003),sca(.10,.012,.14,(x,H+.02,.01),.003)],'zinco'); A(cil(.048,.026,18,(x,H+.225,.046),(90,0,0)),'acciaio'); A([bul((x+s*.03,H-.04,.080),.009,.008,(90,0,0)) for s in(-1,1)],'acciaio')
    A(sca(W,.05,.03,(0,.012,-.03),.004),'vernice',GO,1.7); return A
@pezzo
def binario_porta():
    """Guida della porta scorrevole, 6,6 m lungo X, col carter."""
    A=Pezzo(False,fit=.9); L=6.6; A(sca(L,.075,.012,(0,0,.046),.003),'zinco'); A(est([(-.005,-.03),(.10,-.03),(.10,.10),(.02,.145),(-.005,.145),(-.005,.140),(.018,.140),(.094,.098),(.094,-.024),(-.005,-.024)],L,(0,.10,0),(0,-90,0)),'pannello','#ffffff',.9)
    A([sca(.06,.16,.05,(x,.02,.022),.004) for x in np.linspace(-L/2+.2,L/2-.2,6)],'zinco'); A([sca(.05,.10,.09,(s*(L/2-.04),0,.05),.012) for s in(-1,1)],'vernice',GO,1.7); return A
@pezzo
def tenda():
    """Tenda a strisce di PVC larga 4 m, alta 3,1: strisce sovrapposte, bombate, mosse, con barra e piastrine."""
    A=Pezzo(False,fit=9); g=np.random.RandomState(4); W=4.; n=17
    for i in range(n):
        x0=-W/2+.12+i*(W-.24)/(n-1); a,b,c=g.uniform(-.05,.05,3); z0=(i%2)*.012; w=.145
        A(fog(lambda u,v:V3(x0+w*(2*u-1)*(1-.02*v),3.05-3.03*v,z0+.020*(1-(2*u-1)**2)+v*v*(a*.9)+.018*math.sin(3.1*v+b*60)*v+c*.5*v*(2*u-1)),5,9,ang=80),'plastica',occ=False); A(sca(.25,.05,.004,(x0,3.05,.024),.001),'acciaio')
    A([sca(W,.04,.03,(0,3.10,.0),.004),sca(W,.05,.004,(0,3.05,-.006),.001)],'acciaio'); A([bul((x,3.05,.029),.007,.006,(90,0,0)) for x in np.linspace(-W/2+.08,W/2-.08,26)],'acciaio'); return A
@pezzo
def scaffale_filo():
    """Scaffale a filo cromato 1,25 x .52 x 1,9 m: montanti, quattro ripiani a traliccio, piedini."""
    A=Pezzo(fit=9,raggi=20); W,Q=1.25,.52
    A([fil([(sx*W/2,.05,sz*Q/2),(sx*W/2,1.90,sz*Q/2)],.0127,8) for sx in(-1,1) for sz in(-1,1)],'acciaio'); A([cil(.022,.05,8,(sx*W/2,.027,sz*Q/2)) for sx in(-1,1) for sz in(-1,1)],'vernice',GO,1.6); A([cil(.015,.012,8,(sx*W/2,1.905,sz*Q/2)) for sx in(-1,1) for sz in(-1,1)],'vernice',GO)
    for y in(.24,.78,1.32,1.84):
        for sz in(-1,1): z=sz*Q/2; A([fil([(-W/2,y,z),(W/2,y,z)],.0042,4,cap=False),fil([(-W/2,y-.034,z),(W/2,y-.034,z)],.0042,4,cap=False),fil([(x,y-(.034 if i%2 else 0),z) for i,x in enumerate(np.linspace(-W/2+.02,W/2-.02,21))],.0024,3,cap=False)],'acciaio')
        for sx in(-1,1): A([fil([(sx*W/2,y,-Q/2),(sx*W/2,y,Q/2)],.0042,4,cap=False),fil([(sx*W/2,y-.034,-Q/2),(sx*W/2,y-.034,Q/2)],.0042,4,cap=False)],'acciaio')
        A([fil([(-W/2,y+.003,z),(W/2,y+.003,z)],.0023,3,cap=False) for z in np.linspace(-Q/2+.03,Q/2-.03,13)]+[fil([(x,y-.002,-Q/2),(x,y-.002,Q/2)],.0032,3,cap=False) for x in(-W/4,0,W/4)],'acciaio'); A([cil(.0185,.045,8,(sx*W/2,y-.017,sz*Q/2),(0,0,0),0) for sx in(-1,1) for sz in(-1,1)],'vernice',GO)
    return A
def cassa(A,c=(0,0,0),r=0,ti='#8a2420',vuota=True,sm=1):
    """Cassa E2 per la carne: 600x400x200, nervature, quattro maniglie aperte."""
    W,Q,H,t=.60,.40,.20,.006; L=[sca(W-.05,.008,Q-.05,(0,.012,0),0)]
    for s in(-1,1):
        L+=[sca(W-.03,H-.035,t,(0,H/2+.004,s*(Q/2-.018)),0,(s*-3,0,0))]
        for a,b,h,y in((-.21,.13,H-.035,H/2),(.21,.13,H-.035,H/2),(0,.30,.045,.035),(0,.30,.030,.168)): L.append(sca(t,h,b if abs(a)>.1 else .30,(s*(W/2-.018),y+.004,a*.7),0,(0,0,s*3)))
        L+=[sca(.010,.150,.010,(x,.095,s*(Q/2-.010)),0) for x in(-.27,-.18,-.09,0,.09,.18,.27)]+[sca(W,.014,.016,(0,.075,s*(Q/2-.010)),0)]
        L+=[sca(W,.026,.018,(0,H-.013,s*(Q/2-.009)),.004*sm),sca(.018,.026,Q,(s*(W/2-.009),H-.013,0),.004*sm)]+[sca(.022,H-.03,.022,(s*(W/2-.016),H/2,z*(Q/2-.016)),.005*sm) for z in(-1,1)]
    A(un(L).mv(c,(0,r,0)),'vernice',ti,1.15,.7); A(st('eterna_v',.16,.10,V3(*c)+eu((0,r,0))@V3(0,.115,Q/2-.003),(0,r,0)),'stampe')
@pezzo
def cassa_e2(): A=Pezzo(fit=9); cassa(A); return A
@pezzo
def casse_e2():
    """Pila storta di casse."""
    A=Pezzo(fit=9); g=np.random.RandomState(6)
    for i in range(6): cassa(A,(g.uniform(-.012,.012),i*.186,g.uniform(-.012,.012)),g.uniform(-3,3),['#8a2420','#8a2420','#b8b4a4','#8a2420','#3d5f7c','#8a2420'][i],sm=i==5)
    return A
def scatolone(A,w,h,d,c=(0,0,0),r=0,ad=(),aperta=False,ti='#ffffff',seed=0):
    """Scatola di cartone: pareti un po' gonfie, falde con la fessura, nastro lucido, stampe."""
    g=np.random.RandomState(seed); L=[]; T=eu((0,r,0)); C=V3(*c); gn=.004+.006*g.rand(); m=lambda x:x.mv(C,(0,r,0))
    for s in(-1,1):
        L+=[fog(lambda u,v:V3(w*(u-.5)*s,h*v,s*(d/2+gn*math.sin(math.pi*u)*math.sin(math.pi*v))),4,4),fog(lambda u,v:V3(s*(w/2+gn*math.sin(math.pi*u)*math.sin(math.pi*v)),h*v,-d*(u-.5)*s),4,4)]
        if not aperta: L.append(fog(lambda u,v:V3(w*(u-.5),h+gn*.5*(1-v)-.0025*(1 if v>.9 else 0),s*d/2*(1-v)+s*.0012) if s>0 else V3(w*(.5-u),h+gn*.5*(1-v)-.0025*(1 if v>.9 else 0),s*d/2*(1-v)+s*.0012),4,4))
        else: L.append(fog(lambda u,v:V3(s*w*(u-.5),h+d*.46*v*math.sin(.9+.2*s),s*(d/2+d*.46*v*math.cos(.9+.2*s))),4,3,.004)); L.append(fog(lambda u,v:V3(s*(w/2+d*.40*v*math.cos(.35)),h-d*.40*v*math.sin(.35),-s*d*(u-.5)),4,3,.004))
    if aperta: L+=[fog(lambda u,v:V3(-w*(u-.5)*s,h*v,s*(d/2-.004)),2,2) for s in(-1,1)]+[fog(lambda u,v:V3(s*(w/2-.004),h*v,d*(u-.5)*s),2,2) for s in(-1,1)]+[sca(w-.01,.004,d-.01,(0,.02,0),0)]
    A(m(un(L)),'cartone',ti)
    if not aperta: A(m(un([sca(w+.004,.0012,.052,(0,h+gn*.5+.0010,0),0)]+[sca(.0012,.075,.052,(s*(w/2+.0018),h-.036,0),0) for s in(-1,1)])),'vernice','#a98e5c',.35,0)
    for n,a,b,x,y,f in ad: q=[(0,0,d/2+gn+.0018),(w/2+gn+.0018,0,0),(0,0,-d/2-gn-.0018),(-w/2-gn-.0018,0,0)][f]; R_=eu((0,90*f,0)); A(m(st(n,a,b,V3(*q)+R_@V3(x,y,0),(0,90*f,0))),'stampe')
@pezzo
def scatola_a(): A=Pezzo(fit=.4); scatolone(A,.58,.40,.40,ad=[('eterna_v',.30,.20,-.10,.20,0),('codice',.12,.12,.20,.10,0),('fragile',.26,.13,0,.22,1),('alto',.10,.10,.18,.30,2)],seed=1); return A
@pezzo
def scatola_b(): A=Pezzo(fit=.4); scatolone(A,.44,.30,.34,ad=[('biscotti',.22,.20,-.04,.15,0),('alto',.09,.09,.15,.22,0),('codice',.11,.11,0,.12,1)],ti='#e8d9c4',seed=2); return A
@pezzo
def scatola_c(): A=Pezzo(fit=.4); scatolone(A,.78,.52,.50,ad=[('eterna',.42,.21,0,.30,0),('fragile',.28,.14,.18,.10,0),('codice',.14,.14,-.10,.18,3),('fragile',.28,.14,0,.30,1)],ti='#d6c8b2',seed=3); return A
@pezzo
def scatola_gelo(): A=Pezzo(fit=.4); scatolone(A,.50,.28,.38,ad=[('surgelati',.40,.20,0,.14,0),('surgelati',.32,.16,0,.14,1),('surgelati',.40,.20,0,.14,2),('surgelati',.32,.16,0,.14,3)],ti='#f4f6f4',seed=4); return A
@pezzo
def scatola_aperta(): A=Pezzo(fit=.4); scatolone(A,.56,.34,.40,ad=[('eterna_v',.28,.18,0,.17,0)],aperta=True,seed=5); return A
@pezzo
def pallet():
    """Bancale EPAL 1200x800x144: tavole con crepe, blocchetti pressati, chiodi, marchio."""
    A=Pezzo(fit=.45); g=np.random.RandomState(8); j=lambda s:g.uniform(-s,s); T=lambda:['#ffffff','#e9dcc6','#d8c8ae','#f4ead8'][g.randint(4)]
    for z,w in((-.35,.145),(-.185,.10),(0,.145),(.185,.10),(.35,.145)): A(sca(1.2,.022,w,(j(.004),.133+j(.0015),z),.003,(j(.3),j(.5),0)),'legno',T())
    for x in(-.5275,0,.5275): A(sca(.145,.022,.80,(x,.111,j(.003)),.003),'legno',T()); A(sca(.10 if x else .145,.022,.80,(x,.011,j(.003)),.003),'legno',T()); A([sca(.145,.078,.10 if z else .145,(x+j(.003),.061,z),.004,(0,j(2),0)) for z in(-.35,0,.35)],'legno','#c9b08a')
    A([tor([(.0048,0),(0,.0012)],5,(x+a,.1442,z+b)) for x in(-.5275,0,.5275) for z in(-.35,0,.35) for a in(-.04,.04) for b in(-.03,.03)],'zinco'); return A
def carico(A,strati,mis,seed,ad,ti='#ffffff'):
    g=np.random.RandomState(seed); w,h,d=mis; nx,nz=round(1.18/w),round(.80/d)
    for l in range(strati):
        for i in range(nx):
            for k in range(nz):
                if l==strati-1 and g.rand()<.18: continue
                f=[] if 0<i<nx-1 and 0<k<nz-1 else [(n,a,b,x,y,q) for n,a,b,x,y in ad for q in((0,) if k==nz-1 else (2,) if k==0 else ())]+([(ad[0][0],ad[0][1]*.8,ad[0][2]*.8,0,ad[0][4],1 if i else 3)] if i in(0,nx-1) else [])
                scatolone(A,w-.008,h-.004,d-.008,((i-(nx-1)/2)*w+g.uniform(-.006,.006),.146+l*h,(k-(nz-1)/2)*d+g.uniform(-.006,.006)),g.uniform(-1.6,1.6),f,ti=ti,seed=seed*50+l*9+i*3+k)
@pezzo
def bancale_scatole():
    A=pallet(); A.fit=.6; carico(A,3,(.59,.36,.40),3,[('eterna_v',.28,.18,-.08,.18),('codice',.11,.11,.18,.10)]); return A
@pezzo
def bancale_gelo():
    """Surgelati su bancale, fasciati nella pellicola: pieghe tirate, lembo che pende."""
    A=pallet(); A.fit=.6; carico(A,4,(.59,.30,.40),5,[('surgelati',.44,.22,0,.15)],'#eef1ef'); g=np.random.RandomState(2); f=g.uniform(0,6,8); H=1.24
    def p(u,v): a=2*math.pi*u; k=lambda q:math.copysign(abs(q)**.22,q); y=.10+H*v; w=.012*math.sin(a*9+v*17+f[0])*math.sin(v*31+a*2+f[1])+.007*math.sin(a*23+v*44+f[2]); return V3((.605+w)*k(math.cos(a)),y+.02*math.sin(a*3+f[3]),(.415+w)*k(math.sin(a)))
    A(fog(p,72,16,ang=75),'plastica','#000000',occ=False); A(fog(lambda u,v:V3(.38+.22*u+.03*math.sin(v*5),.62-.42*v+.05*math.sin(u*4),.432+.09*v*math.sin(u*3+1)),7,8,ang=80),'plastica','#000000',occ=False); return A
@pezzo
def lampada_cella():
    """Plafoniera stagna con gabbia e diffusore prismatico, 1,3 m lungo X. y=0 filo superiore. La luce e' nel materiale `luce`."""
    A=Pezzo(False,fit=9); A(est([(-.085,-.055),(.085,-.055),(.095,-.03),(.080,0),(-.080,0),(-.095,-.03)],1.30,(0,0,0),(0,90,0),.006),'vernice','#a6a9a4'); A(est([(-.072,-.055),(-.060,-.088),(-.030,-.108),(.030,-.108),(.060,-.088),(.072,-.055)],1.24,(0,0,0),(0,90,0)),'luce',occ=False)
    A([fil([(x,-.045,-.100),(x,-.10,-.088),(x,-.128,-.035),(x,-.128,.035),(x,-.10,.088),(x,-.045,.100)],.0032,5) for x in np.linspace(-.6,.6,9)]+[fil([(-.62,y,z),(.62,y,z)],.0032,5) for y,z in((-.128,-.035),(-.128,.035),(-.095,.09),(-.095,-.09))],'zinco'); A([sca(.04,.03,.21,(s*.40,-.030,0),.004) for s in(-1,1)],'acciaio'); A(fil([(.62,-.02,0),(.70,-.02,0),(.74,.02,0),(.74,.35,0)],.011,8),'vernice','#75797a'); return A
@pezzo
def lampada_spenta(): A=lampada_cella(); A.P=[(m,'vernice' if k=='luce' else k,'#6f7674' if k=='luce' else t,*r) for m,k,t,*r in A.P]; return A
@pezzo
def quadro_cella():
    """Quadro della cella: centralina con display, interruttore, pulsante a fungo dell'uomo in cella, canalina."""
    A=Pezzo(False); A(sca(.42,.56,.14,(0,1.55,.07),.012),'vernice',BL,1.); A(sca(.37,.51,.012,(0,1.55,.146),.005),'vernice','#b9b7ac'); A(sca(.25,.115,.006,(0,1.70,.153),.003),'vernice',GO,.5); A(st('temperatura',.22,.10,(0,1.70,.1575)),'led'); A([cil(.013,.008,12,(x,1.60,.155),(90,0,0)) for x in(-.09,-.03,.03,.09)],'vernice',NE)
    A(cil(.045,.016,24,(0,1.44,.158),(90,0,0)),'vernice',GI); A([cil(.020,.03,14,(0,1.44,.175),(90,0,0)),tor([(0,.030),(.020,.029),(.032,.020),(.034,.008),(.028,0),(0,0)][::-1],20,(0,1.44,.185),(90,0,0))],'vernice','#b01f18',.5); A(st('uomo',.30,.15,(0,1.345,.153)),'stampe')
    A([sca(.05,.02,.02,(-.21,y,.13),.003) for y in(1.40,1.70)]+[cil(.012,.01,8,(.18,y,.155),(90,0,0)) for y in(1.36,1.74)],'acciaio'); A([fil([(x,1.83,.05),(x,2.1,.05),(x,5.15,.05)],.013,8) for x in(-.1,-.05,.1)],'vernice','#7d8283'); A([sca(.24,.02,.03,(0,y,.05),.003) for y in(2.4,3.4,4.4)],'zinco'); return A
@pezzo
def ascia():
    """Ascia d'emergenza dietro il suo vetro rotto."""
    A=Pezzo(False); W,H=.40,.95; y=1.55
    A([sca(W,.03,.12,(0,y+s*H/2,.06),.004) for s in(-1,1)]+[sca(.03,H,.12,(s*W/2,y,.06),.004) for s in(-1,1)]+[sca(W,H,.01,(0,y,.005),.001)],'vernice',RO); A(fil([(.0,y-.36,.05),(.01,y-.20,.05),(0,y,.05),(-.005,y+.18,.05),(0,y+.34,.05)],[.018,.015,.014,.015,.016],10),'legno','#d6b98c')
    A(est([(-.13,-.055),(-.05,-.028),(.03,-.026),(.075,-.034),(.075,.034),(.03,.026),(-.05,.028),(-.13,.075)],.034,(0,y+.28,.05),(0,0,0),.003),'vernice',RO); A(est([(-.155,-.062),(-.13,-.055),(-.13,.075),(-.155,.085),(-.162,.01)],.010,(0,y+.28,.05),(0,0,0),.002),'acciaio'); A([sca(.06,.02,.05,(0,q,.03),.004) for q in(y-.18,y+.18)],'acciaio')
    g=np.random.RandomState(5); A([est([(0,0),(g.uniform(.05,.12),g.uniform(-.02,.03)),(g.uniform(.0,.05),g.uniform(.07,.18))],.003,(-W/2+.02 if i%2 else W/2-.14,y+q,.105)) for i,q in enumerate((-.44,-.40,.26,.30))],'plastica','#000000',occ=False); A(st('ascia',.24,.24,(0,y+H/2+.16,.004)),'stampe'); return A
@pezzo
def segaossa():
    """Segaossa a nastro da macelleria, 1,9 m: colonna, due volani in carter, lama, piano, guida, spintore, macchie."""
    A=Pezzo(fit=.5); A([sca(.56,.62,.46,(0,.42,-.02),.018),sca(.30,.86,.26,(-.19,1.20,-.08),.016)],'acciaio','#c6cbcc',1.1); A([sca(.62,.44,.24,(0,1.70,0),.05),sca(.60,.40,.05,(0,1.70,.135),.03)],'vernice','#c8c7bd'); A(sca(.52,.50,.03,(0,.42,.215),.012),'vernice','#c8c7bd')
    A([cil(.028,.05,16,(.22,1.70,.17),(90,0,0)),fil([(.22,1.70,.19),(.22,1.76,.20),(.22,1.80,.23)],.010,8)],'vernice',GO); A(sca(.78,.022,.66,(.10,.90,.06),.004),'acciaio'); A(sca(.78,.05,.02,(.10,.92,-.26),.004),'acciaio'); A(sca(.012,.62,.016,(.19,1.19,.0),0),'acciaio','#e8ecec',.7); A([sca(.05,.16,.05,(.19,1.42,.0),.008),sca(.012,.30,.10,(.205,1.30,-.03),.003)],'zinco')
    A([sca(.02,.14,.40,(.36,.985,.08),.004),sca(.12,.02,.06,(.36,.925,.26),.004)],'acciaio'); A([sca(.18,.10,.02,(.02,.97,.24),.006),fil([(.02,1.0,.25),(.02,1.06,.28),(.02,1.10,.33)],.014,10)],'vernice',GO); A([cil(.026,.012,16,(-.16,1.10+i*.075,.052),(90,0,0)) for i in(0,1)],'vernice','#2f7a48',.6); A(cil(.030,.018,16,(-.16,1.28,.055),(90,0,0)),'vernice','#b01f18',.6)
    A([cil(.03,.10,12,(x,.05,z)) for x in(-.23,.23) for z in(-.20,.16)],'vernice',GO,1.6); A(sca(.36,.14,.30,(.02,.20,.26),.010),'acciaio'); A(st('mani',.18,.18,(-.10,.52,.232)),'stampe'); A(st('teschio',.16,.16,(-.14,1.72,.1615)),'stampe')
    g=np.random.RandomState(11); A([tor([(0,.0022),(r*.7,.0020),(r,.0004)],10,(.10+g.uniform(-.28,.30),.911,.06+g.uniform(-.22,.26))) for r in g.uniform(.012,.06,14)],'vernice','#3a0806',.35,0,0); return A
@pezzo
def tavolo_inox():
    """Banco inox 1,8 m con alzatina, ripiano, ceppo e coltelli."""
    A=Pezzo(fit=.5); W,Q=1.8,.70; A([sca(W,.04,Q,(0,.88,0),.006),sca(W,.10,.02,(0,.95,-Q/2+.01),.004),sca(W-.10,.025,Q-.10,(0,.22,0),.004)],'acciaio'); A([fil([(sx*(W/2-.05),.03,sz*(Q/2-.05)),(sx*(W/2-.05),.86,sz*(Q/2-.05))],.02,4) for sx in(-1,1) for sz in(-1,1)],'acciaio'); A([cil(.026,.04,10,(sx*(W/2-.05),.02,sz*(Q/2-.05))) for sx in(-1,1) for sz in(-1,1)],'vernice',GO)
    A(sca(.52,.09,.42,(-.45,.945,.02),.012),'legno','#d9bd92',fit=.3); A([est([(0,0),(.20,.004),(.235,.035),(.0,.045)],.002,(-.55,.992,.02),(-90,25,0)),est([(0,0),(.16,.002),(.19,.018),(0,.028)],.002,(-.1,.905,.12),(-90,-40,0))],'acciaio'); A([sca(.12,.024,.018,(-.60,.997,-.02),.006,(0,25,0)),sca(.11,.022,.018,(-.15,.912,.09),.006,(0,-40,0))],'vernice',GO)
    A([tor([(.10,0),(.135,.07),(.140,.075),(.128,.072),(.096,.004)],20,(.45,.90,-.05))],'acciaio'); A([fil([(.25,.24,-.1),(.25,.42,-.1)],.12,18)],'vernice','#b8b4a4'); return A
@pezzo
def tubi_cella():
    """Due tubi coibentati e uno di scarico, 2,4 m lungo X, con collari e brina."""
    A=Pezzo(False,fit=9); A([fil([(-1.2,0,0),(1.2,0,0)],.055,12)],'vernice',GO,1.7); A([fil([(-1.2,.02,.15),(1.2,.02,.15)],.038,10)],'neve',us=0); A(fil([(-1.2,-.02,-.12),(1.2,-.02,-.12)],.018,8),'acciaio','#c07a4e'); A([fil([(x,0,0),(x+.03,0,0)],.0585,12) for x in(-.8,-.2,.4,.95)],'acciaio'); A([sca(.04,.02,.42,(x,-.066,.01),.003) for x in(-.6,.6)]+[fil([(x,-.06,z),(x,.40,z)],.006,6) for x in(-.6,.6) for z in(-.18,.20)],'zinco')
    g=np.random.RandomState(9); A([ghiacciolo((x,-.02,.15),g.uniform(.05,.24),g.uniform(.008,.016),i+40) for i,x in enumerate(np.linspace(-1.1,1.1,9))],'ghiaccio',us=0); return A
def massa(seed,R,H,k=.16,pr=None,n=56,liscio=0.):
    """Colata di ghiaccio: strati colati uno sull'altro, lobi verticali, cima tonda."""
    g=np.random.RandomState(seed); f=g.uniform(0,6.3,12); pr=pr or [(1.0,0),(.985,.010),(.95,.026),(.88,.050),(.77,.085),(.66,.135),(.575,.20),(.515,.28),(.475,.37),(.445,.46),(.41,.55),(.385,.64),(.35,.73),(.31,.81),(.255,.88),(.185,.94),(.10,.98),(0,1.)]; v=[]
    for r,y in pr:
        for j in range(n):
            a=2*np.pi*j/n; b=1 if y<.03 else 0; col=(1-liscio)*min(1,y*6)*(1-y*.55); q=1+k*(math.sin(a*2+f[0])*.5+math.sin(a*3+f[1])*.4+math.sin(a*5+f[2])*.25)*(.35+.65*r)+col*(.085*abs(math.sin(a*5.5+f[3]+math.sin(y*5+f[4])*.5))-.04+.045*math.sin(y*30+f[5]+math.sin(a*2)*1.2)+.03*math.sin(a*13+f[6]+y*6))
            v.append((R*r*q*math.cos(a)+R*.10*y*math.sin(f[7]+y*3)*(1-liscio),H*y*(1+.06*math.sin(a*2+f[8])*r),R*r*q*math.sin(a)+R*.10*y*math.cos(f[9]+y*3)*(1-liscio)))
    t=[]
    for i in range(len(pr)-1):
        for j in range(n): l=(j+1)%n; t+=[[i*n+j,(i+1)*n+l,i*n+l],[i*n+j,(i+1)*n+j,(i+1)*n+l]]
    v=np.array(v); t=np.array(t); ok=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)>1e-9; return Me(v,t[ok],ang=80)
DUNA=[(1.0,0),(.97,.03),(.90,.12),(.79,.27),(.65,.46),(.50,.65),(.34,.82),(.18,.94),(0,1.)]
PIATTA=[(1.0,0),(.99,.55),(.965,.85),(.92,1.),(.75,1.02),(.4,1.0),(0,1.)]
@pezzo
def colata():
    """Cascata gelata contro il muro, 2,6 x 4,2 m: l'acqua della bacinella guasta, colata a canne e allargata in basso. Il muro e' a z=0, sporge verso +Z."""
    A=Pezzo(fit=9); g=np.random.RandomState(31); f=g.uniform(0,6.3,12)
    def p(u,v):                                   # v=0 in alto
        w=.42+.30*v+.62*v**3; x=(2*u-1); b=(1-abs(x)**2.6)**.62; xx=x*w*(1+.10*math.sin(v*9+f[0]+x*2)); y=4.2*(1-v)**1.0
        c=abs(math.sin(xx*11+f[1]+.7*math.sin(v*6+f[2])))**.55*.10+abs(math.sin(xx*23+f[3]+.5*math.sin(v*9)))*.035; d=(.10+.10*v+.62*ss(.72,1.,v)**1.5+.13*math.exp(-((v-.38)/.07)**2)+.17*math.exp(-((v-.63)/.08)**2))
        return V3(xx,y+.05*math.sin(xx*8+f[4])*(v>.03)*(v<.97),b*(d+c*(.5+v))+.02*math.sin(v*40+f[5]+xx*5)*b)
    A(fog(lambda u,v:p(1-u,v),46,44,ang=80),'ghiaccio','#f2fafc',us=0,ruv=.6,sp=.25); L=[]
    for v,n in((.40,9),(.65,12)):
        for i in range(n): u=.08+.84*(i+g.uniform(-.3,.3))/(n-1); q=p(min(.97,max(.03,u)),v); L.append(ghiacciolo((q[0],q[1]+.03,q[2]-.02),g.uniform(.12,.50),g.uniform(.014,.034),i+200))
    A(L,'ghiaccio',us=0); A(massa(6,1.45,.09,.22,DUNA,48,1).mv((0,0,.35)),'ghiaccio','#e2eef2',us=0,ruv=.7); return A
@pezzo
def mucchio():
    """Neve ammucchiata contro il muro: 1,6 m, alta 35 cm."""
    A=Pezzo(fit=9); A([massa(11,.80,.35,.20,DUNA,44,1),massa(12,.48,.22,.22,DUNA,32,1).mv((.55,0,.18)),massa(13,.36,.15,.2,DUNA,28,1).mv((-.62,0,.22))],'neve',us=0); return A
@pezzo
def lastra():
    """Ghiaccio nero a terra, trasparente, bordo sciolto: 2,6 m."""
    A=Pezzo(fit=9); A([massa(7,1.3,.016,.42,PIATTA,72,1),massa(8,.42,.013,.4,PIATTA,40,1).mv((1.55,0,.75)),massa(9,.30,.012,.4,PIATTA,36,1).mv((-1.5,0,-.7))],'velo',occ=False); return A
@pezzo
def ghiaccioli():
    """Frangia di ghiaccioli, 1,2 m lungo X, da appendere."""
    A=Pezzo(False,fit=9); g=np.random.RandomState(21); A([ghiacciolo((x+g.uniform(-.03,.03),0,g.uniform(-.03,.03)),g.uniform(.10,.62)*(1-.5*abs(x)/.6),g.uniform(.012,.030),i+80) for i,x in enumerate(np.linspace(-.6,.6,15))],'ghiaccio',us=0); return A
@pezzo
def tombino():
    A=Pezzo(fit=9); A([sca(.60,.012,.60,(0,.006,0),.003)],'acciaio'); A([sca(.50,.010,.012,(0,.014,z),.002) for z in np.linspace(-.24,.24,13)],'zinco','#8f9698'); A(sca(.52,.002,.52,(0,.0125,0),0),'vernice',GO); return A
@pezzo
def paracolpi():
    """Paracolpi a parete, 2,4 m lungo X: profilo in gomma su staffe, a 85 cm e a terra."""
    A=Pezzo(fit=.8); A(est([(0,-.10),(.045,-.10),(.075,-.07),(.080,0),(.075,.07),(.045,.10),(0,.10)],2.4,(0,.85,.02),(0,-90,0),.004),'vernice','#37393b',1.5); A([sca(.06,.16,.02,(x,.85,.010),.002) for x in(-1,0,1)],'zinco'); A(est([(0,0),(.09,0),(.09,.03),(.03,.16),(0,.18)],2.4,(0,0,0),(0,-90,0),.006),'cemento','#d8d6cc'); return A
@pezzo
def bilancia():
    """Bascula a terra col visore su colonna."""
    A=Pezzo(fit=.5); A(sca(.80,.05,.80,(0,.085,0),.006),'acciaio'); A(sca(.76,.04,.76,(0,.045,0),.004),'vernice',NE); A([cil(.03,.03,10,(x,.015,z)) for x in(-.34,.34) for z in(-.34,.34)],'vernice',GO); A(fil([(0,.08,-.44),(0,1.12,-.44)],.022,12),'acciaio'); A(sca(.12,.02,.14,(0,.07,-.42),.004),'zinco'); A(sca(.30,.18,.07,(0,1.20,-.42),.014,(-18,0,0)),'vernice','#c8c7bd'); A(st('temperatura',.20,.09,(0,1.215,-.379),(-18,0,0)),'led'); return A
@pezzo
def carrello_ganci():
    """Giostra: carrello con barre e ganci vuoti."""
    A=Pezzo(fit=9); L=[fil([(sx*.45,.12,sz*.30),(sx*.45,1.85,sz*.30)],.02,4) for sx in(-1,1) for sz in(-1,1)]+[fil([(-.45,y,sz*.30),(.45,y,sz*.30)],.018,4) for y in(.14,1.83) for sz in(-1,1)]+[fil([(sx*.45,y,-.30),(sx*.45,y,.30)],.018,4) for y in(.14,1.83) for sx in(-1,1)]; A(L,'acciaio'); A([fil([(-.45,1.70,z),(.45,1.70,z)],.012,8) for z in(-.15,.15)],'acciaio'); A([cil(.05,.03,16,(sx*.42,.05,sz*.27),(0,0,90)) for sx in(-1,1) for sz in(-1,1)],'vernice',GO,1.5)
    g=np.random.RandomState(4); a=np.linspace(-.4,np.pi*1.1,8)
    for i in range(9): x=-.38+i*.095; z=.15*(1 if i%2 else -1); A(fil([(x,1.70+.026*math.cos(q),z+.026*math.sin(q)) for q in np.linspace(-2.2,1.6,7)][::-1]+[(x,1.62,z+.02)]+[(x,1.50-.030*math.sin(q),z-.010+.030*math.cos(q)) for q in a],.0045,6).mv((0,0,0)),'acciaio')
    return A
@pezzo
def lampada_rossa():
    """Lampada d'emergenza a parete col vetro rosso e la gabbia. Origine sul muro, sporge verso +Z."""
    A=Pezzo(False,fit=9); A(cil(.075,.03,18,(0,0,.015),(90,0,0)),'vernice','#4a4f50'); A(tor([(.058,0),(.060,.05),(.050,.095),(.028,.118),(0,.124)],16,(0,0,.03),(90,0,0)),'rossa',occ=False)
    A([fil([(math.cos(a)*.068,math.sin(a)*.068,.03),(math.cos(a)*.070,math.sin(a)*.070,.09),(math.cos(a)*.048,math.sin(a)*.048,.145),(0,0,.162)],.0035,5) for a in np.arange(6)*np.pi/3]+[fil([(math.cos(a)*.071,math.sin(a)*.071,.085) for a in np.linspace(0,2*np.pi,16,endpoint=False)],.0035,5,True)],'zinco'); A(fil([(0,.07,.012),(0,.5,.012),(0,1.6,.012)],.010,6),'vernice','#75797a'); return A
@pezzo
def blocco():
    """Blocco di ghiaccio trasparente attorno a un carrello della spesa: 1,2 x 1,25 x 1,5 m."""
    A=Pezzo(fit=9); g=np.random.RandomState(12); f=g.uniform(0,6.3,9); n=36; v=[]; pr=[(1.08,0),(1.02,.10),(.97,.35),(.95,.62),(.92,.86),(.84,1.02),(.62,1.12),(.34,1.18),(0,1.20)]
    for r,y in pr:
        for j in range(n): a=2*np.pi*j/n; k=lambda q:math.copysign(abs(q)**.62,q); q=1+.05*math.sin(a*3+f[0]+y*2)+.035*math.sin(a*7+f[1]-y*4)+.02*math.sin(a*13+f[2]+y*9); v.append((.56*r*q*k(math.cos(a)),y+.04*math.sin(a*2+f[3])*(y>.3)+.02*math.sin(a*5+f[4])*(y>.3),.74*r*q*k(math.sin(a))))
    t=[]
    for i in range(len(pr)-1):
        for j in range(n): l=(j+1)%n; t+=[[i*n+j,(i+1)*n+l,i*n+l],[i*n+j,(i+1)*n+j,(i+1)*n+l]]
    v=np.array(v); t=np.array(t); ok=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)>1e-9; A(Me(v,t[ok],ang=80),'gelida',occ=False); return A
# ------------------------------------------------------------------ altri reparti
import merce,negozio,vendita,deposito,uffici,arene,corsie
sys.modules.setdefault('ambiente',sys.modules[__name__])   # raccolta.py usa scatolone()
import raccolta,timbra,spogliatoi,luoghi
for _m in(merce,negozio,vendita,deposito,uffici,arene,corsie,raccolta,timbra,spogliatoi,luoghi): _m.registra(D)
# ------------------------------------------------------------------ uso
def fai(n):
    import time,traceback; t=time.time()
    try: p=D[n]().cuoci(); return n,p,time.time()-t
    except Exception: return n,None,traceback.format_exc()[-700:]
if __name__=='__main__':
    R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); C=f'{R}/assets/hi/pezzi'; os.makedirs(C,exist_ok=True); L=[n for n in D if any(__import__('fnmatch').fnmatch(n,a) for a in sys.argv[1:])] or list(D); tot={}
    with cf.ProcessPoolExecutor(4) as ex:
        for f in cf.as_completed([ex.submit(fai,n) for n in L]): 
            n,p,t=f.result()
            if p is None: print('ERRORE',n,t,flush=True); continue
            pickle.dump(p,open(f'{C}/{n}.pkl','wb')); (len(L)<60 or n[:2]!='f_') and print(f"{n}: {sum(len(q[5]) for q in p.values())} triangoli, {sum(len(q[0]) for q in p.values())} vertici, {t:.1f} s",flush=True)
    T={n:pickle.load(open(f'{C}/{n}.pkl','rb')) for n in D if os.path.exists(f'{C}/{n}.pkl')}; scrivi(T,f'{R}/assets/ambiente.bin'); print(len(T),'pezzi',os.path.getsize(f'{R}/assets/ambiente.bin')//1024,'KB')
    import subprocess; subprocess.run(['node','tools/gradini.mjs'],cwd=R,check=True)   # versioni leggere: da lontano e per le ombre
