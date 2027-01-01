"""Oggetti da raccogliere: ognuno e' una piccola scena appoggiata a terra, leggibile da lontano per la sagoma e da vicino per i particolari.
Misure vere: nastro 50 mm x 66 m su anima da 76 mm (raggio esterno 58 mm), spilla da 58 mm ingrandita, cialda da 44 mm, cartellino 85 x 185 mm. Origine a terra al centro, fronte +Z.
Le stampe sono in src/cose.json (materiale 'cose' opaco, 'smalto' lucido)."""
from modulo import *
from negozio import BL,NE,GO,RO,GI,GR,CR
import ambiente as A_
N={}
uno=lambda m:un(m) if isinstance(m,list) else m
def pezzo(f): N[f.__name__]=f; return f
CO=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','src','cose.json')))
ROSSO='#a8281a'; CREMA='#e9d8b6'; ARANCIO='#d8702a'; VERDE='#2f5d4b'; AC='acciaio'
def uv4(k,u=(0,1),v=(0,1)): x,y,a,b=CO[k]; W,H=CO['W'],CO['H']; m=2; return [(x+m+(a-2*m)*u[0])/W,(y+m+(b-2*m)*v[0])/H,(x+m+(a-2*m)*u[1])/W,(y+m+(b-2*m)*v[1])/H]
def et(k,w,h,c=(0,0,0),r=(0,0,0),u=(0,1),v=(0,1)):
    x0,y0,x1,y1=uv4(k,u,v); q=[[x0,y1],[x1,y1],[x1,y0],[x0,y0]]; p=[V3(-w/2,-h/2,0),V3(w/2,-h/2,0),V3(w/2,h/2,0),V3(-w/2,h/2,0)]; return Me(p,[[0,1,2],[0,2,3]],None,[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]).mv(c,r)
def carta(k,w,h,arco=.01,orecchia=.0,nu=9,nv=11,sp=.0006):
    """Foglio stampato: si incurva e ha un angolo sollevato. Piano XY rivolto a +Z; il retro e' bianco."""
    x0,y0,x1,y1=uv4(k); f=lambda u,v:V3((u-.5)*w,(v-.5)*h,arco*(2*u-1)**2+orecchia*max(0,u+(1-v)-1.35)**2*6)
    a=fog(f,nu,nv,0,70,(x0,y1,x1,y0)); b=fog(f,nu,nv,0,70); b=Me(b.v-V3(0,0,sp),b.t[:,[0,2,1]],None,b.uv[:,[0,2,1]],70); return a,b
def foglio(A,k,w,h,c,r,**q): a,b=carta(k,w,h,**q); A(a.mv(c,r),'cose',occ=False); A(b.mv(c,r),'vernice',CREMA,1.6,0,.4,occ=False)
def disco(k,R,bomb,n=40,m=6):
    """Faccia bombata di una spilla: cupola con la stampa proiettata di fronte."""
    x0,y0,x1,y1=uv4(k); cx,cy,rx,ry=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2; v=[(0,0,bomb)]; u=[(cx,cy)]
    for j in range(1,m+1):
        q=j/m
        for i in range(n): a=2*math.pi*i/n; v.append((R*q*math.cos(a),R*q*math.sin(a),bomb*(1-q**2.6)**.8)); u.append((cx+rx*q*.97*math.cos(a),cy-ry*q*.97*math.sin(a)))
    t=[[0,1+i,1+(i+1)%n] for i in range(n)]
    for j in range(m-1):
        for i in range(n): a,b=1+j*n+i,1+j*n+(i+1)%n; t+=[[a,a+n,b+n],[a,b+n,b]]
    return Me(v,t,None,[[u[k] for k in f] for f in t],70)
def rotolo(A,c=(0,0,0),r=(0,0,0),R=.058,L=.050,tinta='#b07a3a'):
    """Nastro avvolto: fianchi a spire appena sfalsate, anima di cartone. Asse Y."""
    g=np.random.RandomState(4); q=np.linspace(.0415,R-.0016,9); z=[L/2-(.0009*g.rand() if 0<i<8 else .0002) for i in range(9)]
    pr=[(.0415,-z[0])]+[(a,-b) for a,b in zip(q[1:],z[1:])]+[(R,-L/2+.0016),(R,L/2-.0016)]+[(a,b) for a,b in zip(q[::-1],z[::-1])]; A(tor(pr,44,c,r),'vernice',tinta,.62,.25,.5); A(tor([(.0382,-L/2),(.0418,-L/2),(.0418,L/2),(.0382,L/2),(.0382,-L/2)],36,c,r),'cartone','#c9a878')
def lembo(A,c,r,w=.049,L=.10,tinta='#b9823e'):
    A(fog(lambda u,v:V3((u-.5)*w,.0585*math.cos(v*.5)-.045*max(0,v-.35)**2,.0585*math.sin(v*.5)+L*v+.004*math.sin(u*6.28)*v),4,14,.0004).mv(c,r),'vernice',tinta,.6,0,.3)
def scatoletta(A,w,h,d,k=None,ti='#ffffff',c=(0,0,0),r=0,seed=1): A_.scatolone(A,w,h,d,c,r,ti=ti,seed=seed); k and A(et(k,w*.72,w*.72*CO[k][3]/CO[k][2],V3(*c)+eu((0,r,0))@V3(0,h*.50,d/2+.0125),(0,r,0)),'cose')

@pezzo
def r_nastro():
    """Tendinastro sulla sua scatola: piastra, mozzo, manico a pistola, lama a denti, rullo."""
    A=Pezzo(fit=.12,raggi=48,R=.4); scatoletta(A,.34,.17,.25,'nastro',seed=3); C=V3(.0,.1765+.066,0); r=(0,-18,0); T=lambda m:uno(m).mv(C,r)
    x=Pezzo(); rotolo(x,(0,0,0),(90,0,0)); [A(T(m),*q) for m,*q in x.P]
    pl=[(-.062,-.030),(-.040,-.062),(.055,-.066),(.118,-.040),(.128,-.012),(.110,.000),(.066,-.022),(.030,.030),(-.020,.040),(-.055,.020)]
    A(T(est(pl[::-1],.0035,(0,0,-.0325),s=.006)),'vernice',ROSSO,.8); A(T(cil(.0375,.062,36,(0,0,-.002),(90,0,0),.003)),'vernice','#d9d2c2',.8); A(T([cil(.012,.070,24,(0,0,0),(90,0,0),.002),cil(.020,.004,24,(0,0,.032),(90,0,0),.001)]),AC)
    A(T([sca(.006,.056,.004,(.024*math.cos(a),.024*math.sin(a),.0300),.0015,(0,0,math.degrees(a)+90)) for a in np.arange(6)*math.pi/3]),'vernice','#b9b1a0')
    A(T(fil([(.060,-.052,-.018),(.030,-.066,-.018)],.001,4)),'vernice',NE)
    man=[(-.030,-.040),(-.052,-.052),(-.078,-.060),(-.104,-.064),(-.128,-.062)]; A(T(da_fil([(a,b,-.004) for a,b in man],[.0150,.0172,.0160,.0168,.0140],1.35)),'vernice',ROSSO,1.1); A(T([fil([(a-.004,b-.0215,-.012),(a-.004,b-.0215,.004)],.0022,6) for a,b in((-.062,-.056),(-.082,-.061),(-.102,-.064))]),'vernice',NE,1.4)
    A(T([cil(.0115,.056,24,(.104,-.026,-.002),(90,0,0),.002)]),'vernice',NE,1.5); A(T(sca(.004,.030,.056,(.126,-.020,-.002),.001,(0,0,-14))),AC)
    n=14; z=np.linspace(-.027,.025,n*2+1); A(T(Me([(.1285,-.006,q) for q in z]+[(.1325,.004+(0 if i%2 else -.006),q) for i,q in enumerate(z)],[f for i in range(2*n) for f in([i,i+1,i+2*n+2],[i,i+2*n+2,i+2*n+1])]+[f[::-1] for i in range(2*n) for f in([i,i+1,i+2*n+2],[i,i+2*n+2,i+2*n+1])])),AC,'#e8eaea')
    A(T(fog(lambda u,v:V3(-.01+.137*v,.0585-.069*v**1.3+.006*math.sin(v*3.14),(u-.5)*.049-.001),3,14,.0004)),'vernice','#b9823e',.6,0,.2)
    return A
def da_fil(P,r,k):                                                                 # manico: sezione ovale, piu' larga che spessa
    m=fil(P,r,18,up=(0,0,1)); c=m.v[:,2].mean(); v=m.v.copy(); v[:,2]=c+(v[:,2]-c)*.92; d=np.array([[p[0]] for p in v]); return Me(v,m.t,None,m.uv,46)
@pezzo
def r_nastro2():
    A=r_nastro(); A.R=.4; rotolo(A,(.235,.0255,.075)); rotolo(A,(.228,.0762,.070),(0,40,0),tinta='#c9c1ac'); rotolo(A,(-.205,.0585,.165),(0,38,90)); lembo(A,(-.205,.0585,.165),(0,128,0)) if 0 else None; return A
def sveglia(A,c,r):
    """Sveglia a due campane."""
    T=lambda m:uno(m).mv(c,r); R=.056; A(T(tor([(0,-.022),(R-.012,-.022),(R-.003,-.017),(R,-.010),(R,.012),(R+.003,.015),(R+.003,.020),(R-.002,.022),(R-.005,.019),(R-.006,.016)],48,(0,0,0),(90,0,0))),'vernice',ROSSO,.55); A(T(tor([(R-.007,.0145),(R-.002,.0145),(R-.001,.0215),(R-.006,.0225),(R-.007,.0145)],48,(0,0,0),(90,0,0))),AC,OTT)
    A(T(tondo('quadrante',R-.006,.0155)),'cose')
    for s in(-1,1):
        A(T(tor([(.0,.020),(.012,.0185),(.021,.012),(.0255,.002),(.0262,-.001),(.0250,-.001),(.022,.004)],28,(s*.034,.066,0),(0,0,-s*28))),AC,OTT); A(T(cil(.0025,.026,10,(s*.028,.054,0),(0,0,-s*28),.0004)),AC); A(T(tor([(0,-.026),(.003,-.026),(.0055,-.018),(.0045,-.004),(.0035,.004),(0,.004)],14,(s*.036,-.050,0),(0,0,s*32))),AC,OTT)
    A(T(fil([(-.034,.085,0),(-.022,.103,0),(0,.110,0),(.022,.103,0),(.034,.085,0)],.0026,8)),AC,OTT); A(T([fil([(0,.054,0),(0,.078,0)],.0014,6),cil(.0062,.010,14,(0,.081,0),(0,0,90),.002)]),AC); return A
OTT='#d8b066'
def tondo(k,R,z,n=40):
    x0,y0,x1,y1=uv4(k); a=np.linspace(0,2*np.pi,n,endpoint=False); v=[(0,0,z)]+[(R*math.cos(q),R*math.sin(q),z) for q in a]; u=[((x0+x1)/2,(y0+y1)/2)]+[((x0+x1)/2+(x1-x0)*.47*math.cos(q),(y0+y1)/2-(y1-y0)*.47*math.sin(q)) for q in a]; t=[[0,1+i,1+(i+1)%n] for i in range(n)]; return Me(v,t,None,[[u[k] for k in f] for f in t],70)
def mazzo(A,c,r,n=14,h=.030,seed=1,elastico=True):
    """Mazzo di cartellini timbrati con l'elastico: ogni cartoncino e' un po' fuori posto. In piano, scritta verso l'alto."""
    g=np.random.RandomState(seed); T=lambda m:uno(m).mv(c,r); t=h/n; w,l=.085,.185
    A(T([sca(w,t*.82,l,(g.normal(0,.0011),t*(i+.5),g.normal(0,.0016)),0,(0,g.normal(0,.7),0)) for i in range(n)]),'vernice','#d9c492',1.6,0,.5); A(T(et('cartellino',w*.985,l*.985,(0,h+.0006,0),(-90,0,0))),'cose')
    if elastico: A(T([sca(w+.005,.0018,.006,(0,h+.0016,z),.0006) for z in(.028,)]+[sca(.0018,h+.004,.006,(s*(w/2+.0022),h/2,.028),.0006) for s in(-1,1)]),'vernice','#9c3f2c',1.2)
@pezzo
def r_ore():
    """Ore non pagate: cassetta di ferro coi cartellini e la sveglia sopra."""
    A=Pezzo(fit=.12,raggi=48,R=.4); W,H,Q=.30,.115,.21; A([sca(W,H-.034,Q,(0,(H-.034)/2+.004,0),.007),sca(W+.006,.030,Q+.006,(0,H-.015+.002,0),.009)],'vernice',VERDE,.8); A([sca(W+.008,.003,Q+.008,(0,H-.031,0),.001)],'vernice',NE); A([sca(.050,.040,.005,(0,H-.034,Q/2+.004),.0018),cil(.0085,.004,20,(0,H-.040,Q/2+.008),(90,0,0),.001)],AC); A(sca(.003,.009,.001,(0,H-.041,Q/2+.0105),0),'vernice',NE)
    A([fil([(s*W/2+s*.002,.055,-.045),(s*W/2+s*.020,.050,-.040),(s*W/2+s*.022,.049,0),(s*W/2+s*.020,.050,.040),(s*W/2+s*.002,.055,.045)],.0035,8) for s in(-1,1)],AC); sveglia(A,(-.062,H+.077,-.01),(0,14,0)); mazzo(A,(.075,H+.002,.0),(0,-14,0),12,.026,3); mazzo(A,(.082,H+.0295,-.004),(0,9,0),9,.020,5)
    mazzo(A,(.02,.0835,.155),(68,6,0),10,.022,7); foglio(A,'cartellino',.085,.185,(-.13,.004,.20),(-90,0,34),arco=.006); foglio(A,'cartellino',.085,.185,(.19,.003,.19),(-90,0,-22),arco=.005); return A
@pezzo
def r_perse():
    """Quello che resta a terra quando si crolla: cartellini sparsi, la sveglia caduta."""
    A=Pezzo(fit=.12,raggi=48,R=.4); g=np.random.RandomState(8)
    for i in range(13): a=i*2.4; q=.06+.055*i**.5; foglio(A,'cartellino',.085,.185,(q*1.3*math.cos(a),.004+.0022*(13-i),q*math.sin(a)),(-90+g.uniform(-3,3),g.uniform(-3,3),g.uniform(0,360)),arco=g.uniform(.003,.008),orecchia=g.choice([0,.012]),nu=6,nv=7)
    mazzo(A,(-.09,.032,.03),(0,24,0),12,.026,3); sveglia(A,(.055,.066,.0),(-62,-24,0)); return A
@pezzo
def r_caffe():
    """Cialde 'Insonnia': scatola aperta, cialde di carta cadute, bicchierino pieno."""
    A=Pezzo(fit=.12,raggi=48,R=.35); W,H,Q=.21,.15,.15; w=.0018
    L=[sca(W,H,w,(0,H/2,s*Q/2),0) for s in(-1,1)]+[sca(w,H,Q,(s*W/2,H/2,0),0) for s in(-1,1)]+[sca(W,w,Q,(0,.001,0),0)]; L+=[fog(lambda u,v:V3((u-.5)*W,H+.10*v*math.sin(1.9-.5*v),-Q/2-.10*v*math.cos(1.9-.5*v)*-1*.6),6,6,.0016)]+[fog(lambda u,v:V3(s*(W/2+.055*v*math.cos(.5)),H-.055*v*math.sin(.5)*(.4+.6*v),(u-.5)*Q*(1-.12*v)*s),4,4,.0014) for s in(-1,1)]
    A(L,'cartone','#8f4a34',1.,.4); A(et('cialde',W-.004,H-.004,(0,H/2,Q/2+.0014)),'cose'); A([et('cialde',Q-.004,H-.004,(s*(W/2+.0014),H/2,0),(0,s*90,0)) for s in(-1,1)],'cose')
    def cialda(c,r): A(tor([(0,.0045),(.016,.0040),(.0215,.0012),(.0225,.0004),(.030,.0004),(.030,-.0004),(.0225,-.0004),(.0215,-.0012),(.016,-.0040),(0,-.0045)],20,c,r),'vernice','#e4d9c2',1.5,0,.4); A(tondo('cialda',.0215,.0048,20).mv((0,0,0),(-90,0,0)).mv(c,r),'cose')
    g=np.random.RandomState(3)
    for i in range(14): cialda((g.uniform(-.065,.065),H-.026+.006*(i%4),g.uniform(-.04,.04)),(g.uniform(-35,35),g.uniform(0,360),g.uniform(-35,35)))
    for c,r in(((.135,.006,.075),(0,0,0)),((.165,.0135,.055),(14,40,-12)),((.100,.006,.125),(0,70,0)),((-.150,.006,.03),(0,0,0)),((.035,.030,.092),(70,0,0))): cialda(c,r)
    A(tor([(.0,.002),(.019,.002),(.0205,.0),(.0215,.003),(.0290,.066),(.0300,.0675),(.0298,.069),(.0284,.0685),(.0210,.008),(0,.007)],36,(-.075,0,.128)),'vernice','#ded4c0',1.); A(tor([(0,.050),(.0258,.050)],30,(-.075,0,.128)),'vernice','#2a130a',.22,0,0); A(tor([(.0232,.0505),(.0262,.0507)],30,(-.075,0,.128)),'vernice','#a8713c',.6,0,0); return A
def cuscinetto(w,q,h,y0,seme,n=(18,14),disegno=None):
    """Strato di felpa piegata: piano morbido coi bordi che girano, angoli un po' tondi, pieghe larghe. disegno(x,z) = rilievo in piu'."""
    from mathutils import noise as no
    e=lambda t:math.copysign(1-(1-abs(t))**2.1,t)
    def f(u,v):
        a,b=e(2*u-1),e(1-2*v); x=w/2*a*(1-.055*abs(b)**9); z=q/2*b*(1-.050*abs(a)**9); g=(max(0,1-abs(a)**9)*max(0,1-abs(b)**9))**.42
        r=no.noise(Vector((x*9+seme,z*13,seme)))*.0060+no.noise(Vector((x*30+z*22+seme,z*12-x*9,seme*2)))*.0022; return V3(x,y0+(h+r+(disegno(x,z) if disegno else 0))*g,z)
    return f,fog(f,*n,0,80)
def felpa_piegata(A,c,r,W=.30,Q=.34):
    """Felpa della divisa piegata da negozio, maniche dietro: tre strati, cuciture alla raglan, triangolo di maglia sotto il collo, girocollo a coste rialzato dietro, logo piccolo sul petto."""
    T=lambda m:uno(m).mv(c,r); h=.030; zc=-Q/2+.050
    def cuciture(x,z):
        k=0; t=(abs(x)-.066)/.072; zz=zc+.010+t*.105
        if 0<t<1.1: k-=.0034*math.exp(-((z-zz)/.0042)**2); k+=.0016*math.exp(-((z-zz-.011)/.006)**2)
        d=z-(zc+.052); l=.026*(1-d/.034)
        if 0<=d<.036: k-=.0024*math.exp(-((abs(x)-l)/.0028)**2)
        return k
    s=[cuscinetto(W-.010,Q-.008,h,0,2.1),cuscinetto(W+.002,Q-.002,h,.024,5.7)]; f,m=cuscinetto(W,Q,h*1.12,.048,9.3,(58,56),cuciture)
    A(T([q[1] for q in s]+[m]),'tessuto',ROSSO,1.,0,.7,fit=.5)
    def su(x,z,o=0.):                                                                 # punto sulla stoffa di sopra
        i=lambda t:math.copysign(1-(1-min(.999,abs(t)))**(1/2.1),t); return f((i(x/(W/2))+1)/2,(1-i(z/(Q/2)))/2)+V3(0,o,0)
    P=[];R=[]
    for k in range(112):
        a=2*math.pi*k/112; x,z=.070*math.cos(a),zc+(.050 if math.sin(a)>0 else .022)*math.sin(a); P.append(su(x,z,.0050+.016*max(0,-math.sin(a))**.7)); R.append(.0098+(.0009 if k%2 else -.0009))
    A(T(fil(P,R,10,chiusi=True)),'tessuto','#97241a',1.1,0,.8,fit=.5); A(T(fog(lambda u,v:su(.066*v*math.cos(-6.2832*u),zc+(.047 if math.sin(-6.2832*u)>0 else .020)*v*math.sin(-6.2832*u),.0022+.004*v*max(0,-math.sin(-6.2832*u))),30,4,0,80)),'tessuto','#4a120d',1.3,0,1)
    A(T(fog(lambda u,v:su((u-.5)*.030,zc-.012+(.5-v)*.014,.0050),3,2,0,80)),'vernice',CREMA,1.5,0,0,occ=False)
    x0,y0,x1,y1=uv4('logo'); A(T(fog(lambda u,v:su(.074+(u-.5)*.066,.035-(v-.5)*.049,.0011),10,8,0,80,(x0,y1,x1,y0))),'cose',occ=False); return su(-.074,.035)
@pezzo
def r_felpa():
    """Divisa di un collega che non serve piu', piegata sulla sua scatola: la spilla sta appuntata sul petto (posizione stampata qui, usata in src/raccolta.js)."""
    A=Pezzo(fit=.12,raggi=48,R=.4); A_.scatolone(A,.36,.17,.28,(0,0,-.01),0,seed=6); p=felpa_piegata(A,(0,.1735,.0),(7,-5,0)); print('spilla',eu((7,-5,0))@(p+V3(0,.0046*1.5+.0015,0))+V3(0,.1735,0),flush=True); return A
def spilla(k):
    """Spilla smaltata da 58 mm: cupola lucida, bordo di metallo ribattuto, ago sul retro. Centro nell'origine, fronte +Z."""
    A=Pezzo(False,fit=9,raggi=24,R=.05); R=.029; A(disco(k,R,.0042),'smalto'); A(tor([(R-.0012,.0012),(R+.0004,.0004),(R+.0012,-.0018),(R+.0006,-.0040),(R-.0030,-.0046),(0,-.0046)][::-1],48,(0,0,0),(90,0,0)),AC,'#e6d2a0'); A([fil([(-.020,.004,-.0066),(.018,.004,-.0070),(.021,.004,-.0056)],.0006,5),cil(.0028,.007,12,(-.020,.004,-.0066),(0,0,0),.0006)],AC); return A
for _k in('tredici','pausa','bollino','carrello','mese','cardio','guanti','sciopero','pressa','ferie'): N['spilla_'+_k]=(lambda k:lambda:spilla(k))(_k)
def cartella(k):
    """Portablocco da magazzino appoggiato a una scatola: tavoletta di masonite, molla, fogli che si alzano."""
    A=Pezzo(fit=.12,raggi=48,R=.4); A_.scatolone(A,.26,.17,.18,(0,0,-.115),4,seed=9); T=lambda m:uno(m).mv((0,.155,.058),(-28,0,0)); W,H=.225,.315
    A(T(sca(W,H,.004,(0,0,0),.0015)),'legnoscuro','#b58a5a',1.1); A(T([sca(.100,.030,.0014,(0,H/2-.013,.007),.0005,(18,0,0)),sca(.100,.004,.012,(0,H/2-.001,.006),.001),cil(.0045,.092,14,(0,H/2-.010,.0095),(0,0,90),.0008)]+[cil(.0035,.002,10,(s*.040,H/2-.016,.0095),(90,0,0),.0004) for s in(-1,1)]),AC)
    for i,(q,a) in enumerate((('vuoto',1.4),('vuoto',-1.0),(k,.3))):
        x,y,w,h=CO[k]; w,h=(.192,.264) if k!='tessera' or i<2 else (.150,.094); a_,b=carta(q,w,h,.0025+.0012*i,.055 if i==2 and k!='tessera' else 0.); c=(0,-.010 if h>.2 else .02,.0050+.0014*i+(.001 if h<.2 else 0)); A(T(a_.mv(c,(0,0,a))),'cose',occ=False); A(T(b.mv(c,(0,0,a))),'vernice',CREMA,1.6,0,.4,occ=False)
    m=lambda p:T(p); A(m(cil(.0038,.135,12,(W/2+.008,.02,.004),(0,0,0),.0008)),'vernice',ROSSO,.8); A(m(tor([(0,-.012),(.0012,-.010),(.0038,0)],12,(W/2+.008,-.0475,.004))),AC,OTT); return A
for _k in('appunto','dattilo','volantino','tessera'): N['r_'+_k]=(lambda k:lambda:cartella(k))(_k)
@pezzo
def r_pane():
    """Cassetta del pane con la carta da forno: la baguette vera ci sta appoggiata sopra."""
    A=Pezzo(fit=.12,raggi=40,R=.4); W,Q,H=.56,.34,.13; L=[sca(W,.006,Q,(0,.008,0),.002)]
    for y in(.032,.070,.108): L+=[sca(W,.026,.007,(0,y,s*(Q/2-.004)),.0018) for s in(-1,1)]+[sca(.007,.026,Q,(s*(W/2-.004),y,0),.0018) for s in(-1,1)]
    L+=[sca(.030,H,.030,(sx*(W/2-.012),H/2,sz*(Q/2-.012)),.005) for sx in(-1,1) for sz in(-1,1)]+[sca(.012,H-.006,.011,(x,H/2,s*(Q/2-.003)),.002) for x in(-.14,0,.14) for s in(-1,1)]
    A(L,'vernice',ARANCIO,1.05,.6); from mathutils import noise as no
    def carta_forno(u,v):
        a,b=2*u-1,1-2*v; k=max(abs(a),abs(b)); n=no.noise(Vector((u*8,v*7,1)))*.010+no.noise(Vector((u*21,v*17,4)))*.006; bordo=k**7; return V3(a*(.243-.008*(1-k)),.020+.108*bordo+n*(1-.5*bordo),b*(.134-.006*(1-k)))
    A(fog(carta_forno,36,26,.0006),'vernice','#e2cfa6',1.7,0,.4); return A
@pezzo
def o_chiave():
    A=Pezzo(False,fit=9,raggi=24,R=.1); pr=[(-.008,0),(.008,0),(.008,.062),(.014,.064),(.014,.070),(.008,.071),(.008,.077),(.0125,.078),(.0125,.083),(.008,.085),(.004,.092),(-.004,.092),(-.008,.085)]
    A([est(pr,.0032,s=.0008),tor([(.012,-.0016),(.0225,-.0016),(.0235,0),(.0225,.0016),(.012,.0016),(.012,-.0016)],36,(0,-.018,0),(90,0,0))],AC,OTT); A(sca(.0022,.070,.0036,(-.003,.036,0),0),'vernice','#5a4420'); a=np.linspace(0,2*np.pi,30,endpoint=False); A(fil([(.020*math.cos(q),-.046+.022*math.sin(q),.006*math.cos(q)) for q in a],.0014,7,chiusi=True),AC); A(sca(.096,.052,.005,(.030,-.092,0),.0022,(0,0,-16)),'vernice',ROSSO,.8); A(et('chiave',.088,.044,(.030,-.092,.0030),(0,0,-16)),'cose'); return A
@pezzo
def o_badge():
    A=Pezzo(False,fit=9,raggi=24,R=.1); A(sca(.070,.105,.0030,(0,0,0),.0012),'vernice',CREMA); A(et('badge',.066,.099,(0,0,.0018)),'smalto'); A([sca(.016,.004,.004,(0,.0545,0),.001),fil([(0,.054,0),(0,.066,0)],.0022,8),cil(.006,.005,20,(0,.070,0),(90,0,0),.001)],AC)
    A(fog(lambda u,v:V3((v-.5)*.12*math.sin(min(1,abs(v-.5)*2)*1.5)*1.1,.072+.085*(1-(1-abs(2*v-1))**2.2),(u-.5)*.001+.004*(v-.5))+V3(0,(u-.5)*.010*(1-abs(2*v-1)),(u-.5)*.010*abs(2*v-1)),3,40,.0008),'vernice',ROSSO,1.3,0,0); return A
@pezzo
def o_nullaosta():
    A=Pezzo(False,fit=9,raggi=20,R=.1); foglio(A,'nullaosta',.19,.27,(0,0,0),(0,0,4),arco=.012,orecchia=.05); foglio(A,'vuoto',.19,.27,(.004,-.004,-.006),(0,0,-3),arco=.010); A(fil([(-.05,.150,.010),(-.05,.100,.012),(-.038,.100,.012),(-.038,.140,.012),(-.046,.140,.012),(-.046,.112,.012)],.0010,6),AC); return A
def registra(D): D.update(N)
