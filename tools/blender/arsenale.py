"""Arsenale: armi e scudi presi dal negozio, in misure vere. Impugnatura nell'origine, asta lungo +Z, -Y lontano dal polso (filo delle lame, canna delle pistole).
Gli scudi guardano +Z e hanno la stessa maniglia del cartello di Ornella, cosi' la mano e' gia' risolta. Uso: python arsenale.py nome [...] [--preview cartella]"""
from props import *
import props
from PIL import Image,ImageDraw,ImageFont
FO='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def maschera(w,h,fn): im=Image.new('L',(w,h),0); fn(ImageDraw.Draw(im)); return np.asarray(im)/255.
def leggi_(M,u,v): h,w=M.shape; ok=(u>=0)&(u<=1)&(v>=0)&(v<=1); return np.where(ok,M[np.clip(v*(h-1),0,h-1).astype(int),np.clip(u*(w-1),0,w-1).astype(int)],0)
def centro(g,t,y,w,c): fo=ImageFont.truetype(FO,c); g.text(((w-g.textlength(t,font=fo))/2,y),t,font=fo,fill=255)
def tn(h,k=.12,s=30): c=lin(h); return lambda P,N:np.tile(c,(len(P),1))*(1+k*nz(P,s))[:,None]
def giro(prof,n=24,asse='z',c=(0,0,0),cap=(1,1)):
    """Solido di rivoluzione: prof=[(quota,raggio),...] lungo z, y o x."""
    a=np.linspace(0,2*np.pi,n,endpoint=False); R=[]
    for q,r in prof:
        C,S=r*np.cos(a),r*np.sin(a); K=np.full(n,q); R.append(np.stack({'z':(C,S,K),'y':(S,K,C),'x':(K,C,S)}[asse],1)+V3(*c))
    return loft(R,cap)
def nastro_col(P,N):
    """Nastro da pacchi avana, a giri sovrapposti."""
    a=lin('#a9793f'); g=np.abs(np.sin(P[:,1]*150+P[:,0]*40)); return np.tile(a,(len(P),1))*(1+.22*nz(P,50)-.45*(g<.10))[:,None]
def lastra(f,nu,nv,sp=.0006):
    """Foglio fitto (la scritta e' dipinta sui vertici): f(u,v) -> punto, u e v da 0 a 1."""
    return solid(loft([np.array([f(u,v) for u in np.linspace(0,1,nu)]) for v in np.linspace(0,1,nv)],(0,0),closed=False),sp,0.,0)
def infitti(L,k):
    """Profilo (quota, raggio) con k punti fra uno e l'altro."""
    L=np.array(L,float); t=np.arange(len(L)); q=np.linspace(0,len(L)-1,(len(L)-1)*k+1); return list(zip(np.interp(q,t,L[:,0]),np.interp(q,t,L[:,1])))
def maniglia(n=20): return tube([(0,-.086,-.004),(0,-.084,-.056),(0,-.068,-.074),(0,.068,-.074),(0,.084,-.056),(0,.086,-.004)],.0125,n=12,smooth=n)

def timone():
    """Timone di transpallet: 1,2 m dall'anello di guida alle ruote sterzanti in poliuretano da 18 cm. Sul mozzo la pompa idraulica con lo stelo cromato."""
    rosso=worn('#b01d18',edge='#a7a29a',s=22,k=.55)
    asta=tube([(0,0,-.315),(0,0,.50)],.0165,n=22)
    # testa del timone: anello a D schiacciato, manopole nere ai lati, leva di comando in mezzo
    D=[(0,0,-.31),(.030,0,-.325),(.083,0,-.352),(.098,0,-.385),(.090,0,-.425),(.055,0,-.443),(0,0,-.446),(-.055,0,-.443),(-.090,0,-.425),(-.098,0,-.385),(-.083,0,-.352),(-.030,0,-.325),(0,0,-.31)]
    an=tube(D,.0125,n=14,smooth=60); ma=join([tube([(s*.0965,0,-.372),(s*.0985,0,-.388),(s*.0925,0,-.418),(s*.066,0,-.438)],.0158,n=14,smooth=14) for s in(1,-1)]); le=join([tube([(0,.004,-.335),(.0,.012,-.375),(0,.010,-.415)],[.007,.0065,.010],n=10,smooth=12),rbox((0,.010,-.418),(.017,.004,.010),.003)])
    # forcella, mozzo, pompa
    fo=join([rbox((0,0,.505),(.034,.022,.030),.007),rbox((.037,0,.585),(.006,.026,.085),.004),rbox((-.037,0,.585),(.006,.026,.085),.004),rbox((0,.030,.615),(.031,.012,.050),.006),giro([(-.050,.030),(-.046,.034),(.046,.034),(.050,.030)],24,'x',(0,0,.655))])
    pe=join([giro([(-.052,.012),(-.049,.0135),(.049,.0135),(.052,.012)],6,'x',(0,-.010,.525)),giro([(-.128,.0085),(.128,.0085)],14,'x',(0,0,.690)),*[giro([(s*.118,.015),(s*.129,.015)],6,'x',(0,0,.690)) for s in(1,-1)]])
    po=join([giro([(.022,.024),(.026,.029),(.098,.029),(.102,.025),(.112,.025),(.114,.018)],24,'y',(0,0,.640)),rbox((0,.060,.600),(.021,.026,.024),.005)]); st=giro([(.10,.0115),(.158,.0115),(.160,.016),(.168,.016),(.170,.013)],20,'y',(0,0,.640))
    mol=tube([(.0205*math.cos(t),.112+.0375*t/(2*math.pi*5),.640+.0205*math.sin(t)) for t in np.linspace(0,2*math.pi*5,90)],.0021,n=6)
    ce=join([giro([(s*(.050+a),r) for a,r in((0,.040),(.003,.060),(.006,.068),(.044,.068),(.047,.060),(.050,.040))],36,'x',(0,0,.690)) for s in(1,-1)]); go=join([giro([(s*(.051+a),r) for a,r in((0,.066),(.001,.085),(.005,.090),(.043,.090),(.047,.085),(.048,.066))],44,'x',(0,0,.690)) for s in(1,-1)])
    M=maschera(512,128,lambda g:centro(g,'2500 kg',22,512,84))
    tg=join([lastra(lambda u,v,s=s:(s*.0436,(.5-v)*.030,.585+s*(u-.5)*.110),170,44) for s in(1,-1)])
    def ct(P,N): return mixc(np.tile(lin('#d9d4c6'),(len(P),1))*(1+.12*nz(P,60))[:,None],lin('#191a1c'),leggi_(M,.5-np.sign(P[:,0])*(P[:,2]-.585)/.110,.5-P[:,1]/.030))
    return [P_(asta,220,rosso,.42,dens=1.2),P_(an,520,rosso,.42),P_(ma,340,flat('#17181a'),.78,bump=(900,.25)),P_(le,160,flat('#22252a'),.5),P_(fo,560,rosso,.42),P_(tg,40,ct,.5,dens=2.2),P_(pe,280,steel('#8f9293'),.36,.9),P_(po,420,worn('#2b2e31',edge='#8f8f8c',s=30),.45),P_(st,130,steel('#d8dcde'),.12,.98),P_(mol,540,steel('#55585a'),.4,.9),P_(ce,420,tn('#3a3d40',.2),.5,.2),P_(go,620,lambda P,N:mixc(np.tile(lin('#c7762a'),(len(P),1))*(1+.2*nz(P,30))[:,None],lin('#2a221b'),ss(.0875,.0905,np.hypot(P[:,1],P[:,2]-.690))*.75+.3*ss(.1,.5,nz(P,26))),.62)]

J=[(0,0,.075),(0,0,.0),(0,0,-.09),(0,0,-.150)]+[(0,-.036+.036*math.cos(a),-.150-.036*math.sin(a)) for a in np.linspace(.25,np.pi,9)]+[(0,-.0725,-.135)]
def manico_ombrello(): return tube(J,[.0118,.0128,.0130,.0128]+[.0127]*9+[.0112],n=18,smooth=52)
def noce(P,N): st=V3(7,7,1.2); a=nz(P*st,14)+.4*nz(P*st,45); return mixc(np.tile(lin('#6b3a1c'),(len(P),1)),lin('#3a1c0c'),.45+.9*a)
def ombrello():
    """Ombrello da passeggio chiuso, 91 cm: manico ricurvo in legno, otto spicchi arrotolati, laccetto col bottone, puntale."""
    n=96; R=[]; Z=np.linspace(.092,.585,44)
    for z in Z:
        t=(z-.092)/.493; r=.0275*(1-t)**.75+.0085; r*=1-.16*math.exp(-((z-.215)/.020)**2); r*=.80+.20*ss(0,.05,t)+.10*math.exp(-(t/.03)**2); a=np.linspace(0,2*np.pi,n,endpoint=False); tw=a*8+z*9; f=1+(.17*(1-t)+.05)*(np.abs(np.sin(tw/2))**.7*2-1.2)                 # otto falde avvolte a spirale
        R.append(np.stack([r*f*np.cos(a),r*f*np.sin(a),np.full(n,z)],1))
    te=loft(R,(1,1)); st=giro([(.206,.0245),(.2075,.0262),(.2225,.0258),(.224,.0240)],30,'z',cap=(0,0)); bo=giro([(-.0275,.006),(-.0285,.0085),(-.0300,.0080),(-.0305,.004)],18,'y',(0,0,.215))
    pu=giro([(.575,.0105),(.590,.0100),(.600,.0075),(.660,.0055),(.664,.0072),(.678,.0068),(.681,.004)],20); gh=giro([(.060,.0135),(.063,.0148),(.078,.0148),(.081,.0125),(.096,.0070)],24); pr=join([giro([(.0905,.0235),(.0955,.0245)],24,cap=(1,1))]); pm=join([ell((.0265*math.cos(a),.0265*math.sin(a),.0935),(.0030,.0030,.0055),lev=2) for a in np.linspace(0,2*np.pi,8,endpoint=False)])
    tl=lambda P,N:np.tile(lin('#15171d'),(len(P),1))*(1+.35*nz(P*V3(1,1,.2),70))[:,None]
    return [P_(manico_ombrello(),620,noce,.28,bump=(260,.05)),P_(te,2300,tl,.62,bump=(1400,.12),dens=1.2),P_(st,120,flat('#0d0e12'),.7),P_(bo,90,steel('#c8b27a'),.28,.95),P_(pu,220,steel('#a8abad'),.3,.92),P_(gh,180,steel('#c0a25a'),.26,.95),P_(pr,70,flat('#101216'),.7),P_(pm,260,steel('#c4c7c9'),.3,.9)]
def ombrello_aperto():
    """Lo stesso ombrello aperto in parata: otto stecche, tela tesa a spicchi col bordo incavato, tiranti sotto."""
    A,H,Zc=.44,.17,.560; na,nr=64,14; R=[]
    def tela(a,r):                                  # quota e raggio: fra una stecca e l'altra la tela rientra
        u=np.abs(((a/(2*np.pi)*8)%1)-.5)*2; q=r*(1-.075*(1-u**2)*r); return np.stack([A*q*np.cos(a),A*q*np.sin(a),Zc-H*(1-np.cos(r*1.38))/(1-math.cos(1.38))-.018*(1-u**2)*r*(1-r)*2],1)
    a=np.linspace(0,2*np.pi,na,endpoint=False); o=solid(loft([tela(a,r) for r in np.linspace(.025,1,nr)],(1,0)),.0012,0.,0)
    S=[];T=[];P0=[]
    for b in np.arange(8)*2*np.pi/8:
        L=[tuple(tela(np.array([b]),r)[0]-V3(0,0,.0035)) for r in np.linspace(.04,1.0,9)]; S.append(tube(L,.0017,n=6)); T.append(bar((.011*math.cos(b),.011*math.sin(b),.375),tuple(tela(np.array([b]),.52)[0]-V3(0,0,.004)),.0016,6)); P0.append(ell(L[-1],(.0036,.0036,.0036),lev=2))
    as_=giro([(.07,.0060),(.57,.0060)],14); co=giro([(.360,.0095),(.364,.0125),(.386,.0125),(.390,.0095)],18); pu=giro([(.555,.0115),(.570,.0100),(.580,.0075),(.660,.0055),(.664,.0072),(.678,.0068),(.681,.004)],20); gh=giro([(.060,.0135),(.063,.0148),(.078,.0148),(.081,.0125),(.096,.0070)],24)
    def tl(P,N): u=np.abs(((np.arctan2(P[:,1],P[:,0])/(2*np.pi)*8)%1)-.5)*2; return np.tile(lin('#171a21'),(len(P),1))*(1+.22*nz(P,26))[:,None]*(1-.45*ss(.965,1,u))[:,None]
    return [P_(manico_ombrello(),620,noce,.28,bump=(260,.05)),P_(o,1500,tl,.60,bump=(1400,.12)),P_(join(S+T),900,steel('#9fa3a6'),.32,.9),P_(join(P0),200,steel('#c4c7c9'),.3,.9),P_(as_,90,steel('#8d9092'),.3,.92),P_(co,120,flat('#1a1b1e'),.5),P_(pu,220,steel('#a8abad'),.3,.92),P_(gh,180,steel('#c0a25a'),.26,.95)]

def merluzzo():
    """Merluzzo intero surgelato, 85 cm: tre pinne dorsali, due anali, barbiglio sotto il mento, linea laterale chiara. Si impugna dal peduncolo della coda, la testa fa da mazza."""
    K=[(-.170,.0150,.0105),(-.05,.0165,.0125),(.02,.0178,.0138),(.09,.026,.0175),(.17,.041,.0265),(.26,.058,.037),(.35,.070,.046),(.43,.073,.050),(.49,.067,.049),(.54,.056,.043),(.580,.042,.034),(.605,.028,.024),(.620,.015,.014),(.626,.005,.005)]
    from scipy.interpolate import PchipInterpolator as PI
    z,ry,rx=map(np.array,zip(*K)); FY,FX=PI(z,ry),PI(z,rx); on=lambda q:.010*np.sin((q+.1)*5)-.012*ss(.50,.62,q); n=180; a=np.linspace(0,2*np.pi,n,endpoint=False); c,s=np.cos(a),np.sin(a); R=[]
    for q in np.concatenate([np.linspace(-.170,.40,230),np.linspace(.402,.626,170)]): R.append(np.stack([FX(q)*np.sign(c)*np.abs(c)**1.08,on(q)+FY(q)*s*np.where(s<0,.94,1),np.full(n,q)],1))
    co=loft(R,(1,1)); u=lambda P:(P[:,1]-on(P[:,2]))/FY(np.clip(P[:,2],-.17,.626)); oc=V3(0,.0155,.553); bz=lambda P:.618-.055*np.clip(np.abs(P[:,0])/.030,0,1.6)**1.5; by=lambda P:-.0230-.010*np.clip((.60-P[:,2])/.05,0,1)
    bocca=lambda P:np.exp(-((P[:,1]-by(P))/.0030)**2)*ss(.552,.566,P[:,2]); lin_=lambda P:.10+.30*ss(.20,.42,P[:,2]); branchia=lambda P:np.exp(-((P[:,2]-(.462-.040*(u(P)+.1)**2))/.0032)**2)*ss(.72,.55,np.abs(u(P)))
    occhio=lambda P:np.hypot(P[:,1]-oc[1],P[:,2]-oc[2])
    def f(P): U=u(P); return -.0062*bocca(P)-.0040*branchia(P)+.0020*ss(.0165,.0130,occhio(P))*(np.abs(U)<.9)-.0012*np.exp(-((U-lin_(P))/.028)**2)*ss(.06,.12,P[:,2])*ss(.47,.44,P[:,2])+.0009*nz(P*V3(1,1,.5),60)+.0016*ss(.10,.5,nz(P,34,2.))*ss(.04,.12,P[:,2])*(occhio(P)>.018)
    displace(co,f)
    def pinna(z0,z1,h,verso,n_=11,incl=.55):        # raggi ossei e membrana, orlo intero: il gelo la tiene tesa
        G=[]
        for i,t in enumerate(np.linspace(0,1,n_*4+1)):
            q=z0+(z1-z0)*t; b=V3(0,on(q)+verso*FY(q)*.90*(.94 if verso<0 else 1),q); l=h*np.interp(t,(0,.12,.55,.85,1),(.10,.38,1,.80,.25)); G.append([b+V3(.0011*math.cos(i*math.pi/2)*(1-s_)+.0016*math.sin(i*.7)*s_,verso*l*s_,-incl*l*s_) for s_ in np.linspace(0,1,7)])
        return solid(loft([np.array(g) for g in G],(0,0),closed=False),.0017,0.,0)
    fi=[pinna(.120,.215,.036,1),pinna(.225,.330,.045,1),pinna(.340,.435,.056,1),pinna(.125,.210,.030,-1),pinna(.225,.310,.036,-1)]
    for s_ in(1,-1):                                # pettorali accostate al fianco, ventrali sotto la gola
        G=[[V3(s_*(FX(.445)*.93+.006*w+.0035*math.sin(k*9)*w),on(.44)-.012+.020*k-.012*w+.004*math.cos(k*28)*w*.3,.448-.082*w*(1-.35*k)) for w in np.linspace(0,1,7)] for k in np.linspace(-.6,1,22)]; fi.append(solid(loft([np.array(g) for g in G],(0,0),closed=False),.0017,0.,0))
        G=[[V3(s_*(.016+.010*k+.004*w),on(.46)-FY(.46)*.86-.010*w-.004*k,.470-.012*k-.052*w*(1-.4*k)) for w in np.linspace(0,1,6)] for k in np.linspace(0,1,12)]; fi.append(solid(loft([np.array(g) for g in G],(0,0),closed=False),.0017,0.,0))
    ca=[]
    for i,t in enumerate(np.linspace(-1,1,61)): l=.080*(.86+.14*abs(t)**1.3); A_=t*.62; ca.append([V3(.0010*math.cos(i*math.pi/2)*(1-w)+.0020*math.sin(i*.5)*w,.0135*t*(1-w)+math.sin(A_)*l*w,-.160-math.cos(A_)*l*w) for w in np.linspace(0,1,9)])
    cd=solid(loft([np.array(g) for g in ca],(0,0),closed=False),.0026,0.,0); oo=join([ell((k*.0375,oc[1],oc[2]),(.0052,.0122,.0122),lev=4) for k in(1,-1)]); bb=tube([(0,-.050,.585),(0,-.062,.583),(0,-.074,.576)],[.0028,.0020,.0010],n=8,smooth=8)
    gelo=lambda P,N:ss(.02,.42,nz(P,13,7.)+.40*nz(P,120)+.30*N[:,1])
    def c(P,N):
        U=u(P); C=mixc(np.tile(lin('#d9d6c6'),(len(P),1)),lin('#6d6a45'),ss(-.30,.34,U+.22*nz(P*V3(1,1,.6),24))); C=mixc(C,lin('#37361f'),ss(.45,.95,U)*.75); C=mixc(C,lin('#4a3f22'),ss(.16,.40,nz(P,52,3.))*ss(-.25,.15,U)*.75); C=mixc(C,lin('#efece0'),np.exp(-((U-lin_(P))/.040)**2)*ss(.05,.12,P[:,2])*ss(.47,.44,P[:,2])*.9)
        C=mixc(C,lin('#2a1512'),np.clip(bocca(P)*1.2+branchia(P)*.55,0,1)); return mixc(C,lin('#eef5f8'),gelo(P,N)*.55*ss(.02,.12,P[:,2])*(1-bocca(P)))
    def ce(P,N): r=occhio(P); C=mixc(np.tile(lin('#0d0f12'),(len(P),1)),lin('#c7a964'),ss(.0062,.0068,r)); C=mixc(C,lin('#5a4a28'),ss(.0088,.0100,r)); return mixc(C,lin('#dfe9ee'),.30)       # pupilla annebbiata dal gelo
    pn=lambda P,N:mixc(mixc(np.tile(lin('#7d7a55'),(len(P),1)),lin('#3f3d26'),.5+.5*nz(P,40)),lin('#e6eef1'),gelo(P,N)*.5)
    return [P_(co,1900,c,.36,bump=(300,.10),dens=1.5,gloss=lambda P,N:.24+.42*gelo(P,N)),P_(join(fi),1000,pn,.45),P_(cd,300,pn,.45),P_(oo,120,ce,.12,dens=2.),P_(bb,40,pn,.5)]

def formaggio():
    """Coltello da formaggio a due manici: lama da 40 cm alta 6, manici in legno a cavallo delle due code con tre rivetti, 67 cm in tutto."""
    L=[]
    for q in np.linspace(.082,.482,330):
        t=(q-.082)/.400; b=-.0555-.0055*math.sin(math.pi*t); sp=.0070*(1-.35*math.sin(math.pi*t)); Y=np.linspace(0,1,46); y=sp+(b-sp)*Y; x=np.interp(Y,(0,.45,.80,1),(.00095,.00105,.0008,.00006)); L.append(np.concatenate([np.stack([-x,y,0*y+q],1),np.stack([x,y,0*y+q],1)[::-1]]))
    la=loft(L,(1,1)); co=join([rbox((0,.0005,z),(.0011,.0068,.018),.0004) for z in(.074,.490)])
    def man(c,v): return sub(loft([ring(0,.0110*w,.0160*h,.0160*h,z0=0,n=18,e=2.5)[:,[0,2,1]]+V3(0,.0005,c+v*z) for z,w,h in((-.066,.75,.72),(-.0635,1.06,1.05),(-.050,1.10,1.14),(-.020,1.02,1.0),(.012,1.05,1.05),(.042,1.0,.98),(.060,1.04,1.06),(.0655,.86,.88))]),1)
    ma=join([man(0,1),man(.564,-1)]); gh=join([sub(loft([ring(0,.0112*w,.0163*w,.0163*w,z0=0,n=18,e=2.5)[:,[0,2,1]]+V3(0,.0005,z) for z,w in((a,.90),(a+.002,1.0),(a+.009,1.0),(a+.011,.88))]),1) for a in(.0650,.4880)])
    ri=join([giro([(-.0128,.0036),(-.0123,.0044),(.0123,.0044),(.0128,.0036)],14,'x',(0,.0005,z)) for z in(-.040,-.004,.034,.530,.568,.604)])
    M=maschera(1024,160,lambda g:(centro(g,'ETERNA',10,1024,70),centro(g,'BANCO FORMAGGI   INOX',94,1024,40)))
    def cl(P,N): C=np.tile(lin('#b4babd'),(len(P),1))*(1+.10*nz(P*V3(1,1,.06),260)+.06*nz(P,20))[:,None]; C=mixc(C,lin('#eef2f3'),ss(-.046,-.052,P[:,1])*.7); C=mixc(C,lin('#4b5155'),leggi_(M,(.37-P[:,2])/.17,(.002-P[:,1])/.0265)*.8*(P[:,0]>0)); return mixc(C,lin('#d9b45e'),ss(.22,.5,nz(P,34,3.)+.3*ss(-.02,-.055,P[:,1]))*.55)       # crosta di grana rimasta sul filo
    return [P_(la,520,cl,.22,.93,dens=1.5,gloss=lambda P,N:.20+.30*ss(.1,.5,nz(P,24))),P_(co,60,steel('#a7acae'),.3,.9),P_(ma,1100,wood('#6e4527'),.45,bump=(300,.10)),P_(gh,320,steel('#c9b06a'),.28,.95),P_(ri,420,steel('#d2b469'),.25,.95)]

def prezzatrice():
    """Prezzatrice a due righe: guscio in ABS giallo, bobina sotto il coperchio grigio, leva da stringere davanti all'impugnatura, etichetta che spunta dal becco."""
    gi=worn('#d9a312',edge='#f3e0a0',s=26,k=.30); gr=worn('#2c3138',edge='#8b9097',s=26,k=.30)
    # impugnatura e leva: la mano le stringe insieme
    im=sub(loft([ring(0,.0135*w,.0135*h,.0135*h,z0=0,n=18,e=2.8)[:,[0,2,1]]+V3(0,y,z) for z,w,h,y in((-.088,.85,.80,.014),(-.084,1.06,1.10,.013),(-.060,1.0,1.02,.010),(-.02,.98,.98,.007),(.02,1.0,1.02,.006),(.050,1.05,1.35,.004),(.064,1.05,1.5,.0))]),1)
    lv=sub(loft([ring(0,.0092*w,.0068*h,.0068*h,z0=0,n=14,e=2.8)[:,[0,2,1]]+V3(0,y,z) for z,w,h,y in((-.070,.7,.7,-.0165),(-.066,1.0,1.0,-.0165),(-.03,1.0,1.0,-.0160),(.01,1.0,1.0,-.0160),(.040,1.05,1.1,-.020),(.062,1.1,1.3,-.026))]),1)
    # guscio: lastra alta 5 cm che si stringe nel becco
    P0=[(.052,.060,.105),(.047,.056,.114),(.020,.053,.126),(-.030,.054,.124),(-.075,.058,.116),(-.108,.064,.104),(-.118,.068,.096)]; gu=sub(loft([np.array([(x*w,y,(b+t)/2+zz*(t-b)/2) for x,zz in((-1,-.8),(-1,.8),(-.8,1),(.8,1),(1,.8),(1,-.8),(.8,-1),(-.8,-1))]) for y,b,t in P0 for w in(.0205 if -.1<y<.05 else .0180,)]),1)
    bo=giro([(-.0200,.036),(-.0220,.041),(-.0195,.0445),(.0195,.0445),(.0220,.041),(.0200,.036)],40,'x',(0,.022,.140)); mo=join([giro([(s*.0215,.012),(s*.0250,.012),(s*.0262,.0095)],20,'x',(0,.022,.140)) for s in(1,-1)]+[rbox((s*.0222,.022+.026*math.cos(t),.140+.026*math.sin(t)),(.0009,.0080,.0022),.0006,rot=(math.degrees(t),0,0)) for s in(1,-1) for t in np.linspace(0,2*np.pi,6,endpoint=False)])
    te=join([rbox((0,-.066,.126),(.0165,.026,.0085),.003),rbox((0,-.112,.082),(.0155,.0075,.0065),.002)]); ro=join([giro([(-.0150,.0072),(.0150,.0072)],18,'x',(0,-.119,.0775)),giro([(-.019,.003),(.019,.003)],10,'x',(0,-.119,.0775))]); ma=join([giro([(s*.0205,.0085),(s*.0250,.0085),(s*.0255,.0070)],20,'x',(0,-.066,.112)) for s in(1,-1)])
    et=lastra(lambda u,v:((.5-u)*.028,-.108-.044*v,float(np.interp(v,(0,.35,.7,1),(.0722,.0700,.0655,.0580)))),70,90,.0004)
    M=maschera(512,256,lambda g:(centro(g,'ETERNA',16,512,54),centro(g,'0,99',84,512,150))); V=maschera(512,200,lambda g:(g.rectangle((6,6,505,193),outline=255,width=8),centro(g,'0,99',30,512,130)))
    ce=lambda P,N:mixc(np.tile(lin('#f0e9d6'),(len(P),1)),lin('#b3201a'),leggi_(M,.5+P[:,0]/.028,(-.114-P[:,1])/.036))
    fi=join([lastra(lambda u,v,s=s:(s*.0188,-.034-s*(u-.5)*.056,.088+(.5-v)*.024),120,52,.0012) for s in(1,-1)]); cw=lambda P,N:mixc(np.tile(lin('#efe8d4'),(len(P),1)),lin('#b3201a'),leggi_(V,.5+np.sign(P[:,0])*(P[:,1]+.034)/.056,.5-(P[:,2]-.088)/.024))
    return [P_(im,420,gi,.42,dens=1.2),P_(lv,260,gr,.45),P_(gu,620,gi,.40),P_(fi,60,cw,.35,dens=2.4),P_(bo,360,gr,.42),P_(mo,420,flat('#c9ccce'),.45),P_(te,220,gr,.45),P_(ro,160,flat('#121315'),.8),P_(ma,180,flat('#b3201a'),.4),P_(et,70,ce,.8,dens=2.4)]

def megafono():
    """Megafono a pistola, 34 cm con la tromba da 21: bocca bianca, corpo rosso con le pile, microfono dietro, grilletto, cinghia."""
    q=.098; ro_=worn('#b2201c',edge='#e0a39a',s=22,k=.30); bi=worn('#e4e0d5',edge='#ffffff',s=20,k=.25,dirt='#6a5a44')
    im=sub(loft([ring(0,.0140*w,.0170*h,.0170*h,z0=0,n=18,e=2.6)[:,[0,2,1]]+V3(0,y,z) for z,w,h,y in((-.088,.85,.80,.010),(-.084,1.06,1.05,.0095),(-.055,1.0,1.0,.007),(-.015,.97,.95,.002),(.020,1.0,1.0,.0),(.048,1.10,1.25,-.002),(.062,1.2,1.5,-.004))]),1)
    co=giro(infitti([(.112,.030),(.110,.040),(.100,.0455),(.040,.0465),(.036,.0445),(.030,.0465),(-.012,.0465),(-.055,.0465),(-.060,.041)],22),260,'y',(0,0,q)); mi=giro([(.106,.030),(.122,.034),(.134,.033),(.138,.027)],30,'y',(0,0,q)); mg=giro([(.136,.0265),(.141,.020),(.142,.004)],30,'y',(0,0,q))
    E_=[(-.055,.0415),(-.075,.0405),(-.105,.045),(-.140,.055),(-.170,.069),(-.192,.085),(-.203,.099),(-.207,.106)]; tr=giro(infitti(E_,5)+[(-.2095,.1075),(-.2110,.1055)]+[(y-.0015,r-.0035) for y,r in E_[::-1][:-1]]+[(-.058,.030),(-.058,.004)],52,'y',(0,0,q),cap=(1,1)); cb=giro([(-.062,.028),(-.095,.026),(-.122,.017),(-.132,.004)],28,'y',(0,0,q))
    gr=sub(loft([ring(0,.0060*w,.0045*w,.0045*w,z0=0,n=12)[:,[0,2,1]]+V3(0,y,z) for z,w,y in((-.002,.7,-.0245),(.004,1.0,-.0240),(.024,1.05,-.0225),(.042,1.1,-.0265))]),1); an=tube([(.047,.060,q),(.052,.060,q+.006),(.052,.050,q+.016)],.0022,n=8,smooth=8)
    ci=tube([(.0,.014,-.086),(.010,.034,-.104),(.016,.046,-.080),(.022,.056,-.020),(.036,.062,.040),(.049,.058,.090)],.0038,n=10,flat=.35,smooth=36); vo=giro([(.0455,.013),(.0500,.012),(.0515,.010)],20,'x',(0,.062,q+.004)); sp=join([rbox((0,.060,q+.0465),(.012,.022,.0025),.0015),rbox((0,.066,q+.0495),(.0060,.0080,.0025),.0012)])
    M=maschera(1024,256,lambda g:centro(g,'ETERNA',50,1024,150))
    def cc(P,N): C=ro_(P,N); a=np.arctan2(P[:,2]-q,np.abs(P[:,0])); u=.5+np.sign(P[:,0])*(P[:,1]+.012)/.076; return mixc(C,lin('#efe9dc'),leggi_(M,u,.5-(a-.10)*.0465/.026)*(np.abs(P[:,0])>.02)*(P[:,1]<.028))
    ct=lambda P,N:mixc(bi(P,N),lin('#b2201c'),ss(-.1965,-.1985,P[:,1])*(np.hypot(P[:,0],P[:,2]-q)>.092))
    return [P_(im,420,flat('#1c1e21'),.62,bump=(700,.18)),P_(co,460,cc,.38,dens=1.4),P_(mi,200,flat('#1c1e21'),.6),P_(mg,130,lambda P,N:np.tile(lin('#3b3e42'),(len(P),1))*(.45+.75*((np.sin(P[:,0]*1500)*np.sin(P[:,2]*1500))>-.2))[:,None],.5,.4),P_(tr,1200,ct,.42),P_(cb,220,ro_,.4),P_(gr,130,flat('#b9bcbe'),.4),P_(an,70,steel('#a9acae'),.3,.9),P_(ci,300,flat('#22242a'),.9),P_(vo,110,flat('#1c1e21'),.5),P_(sp,110,flat('#d8d4c8'),.4)]

def coperchio():
    """Coperchio della casseruola del banco rosticceria: inox da 42 cm con orlo di battuta e maniglia a ponte rivettata. La mano sta sulla maniglia, come sempre."""
    E_=[(.024,.2100),(.0265,.2120),(.0290,.2110),(.0285,.2070),(.0180,.2020),(.0135,.1950),(.0065,.1700),(-.0010,.1250),(-.0045,.0700),(-.0055,.0100)]; di=giro(infitti([(z+.0016,r-.0018) for z,r in E_[::-1]][:-3]+[(.0225,.2020)]+E_,9),200,'z',cap=(1,1))
    ha=tube([(0,-.086,-.006),(0,-.0855,-.052),(0,-.070,-.073),(0,.070,-.073),(0,.0855,-.052),(0,.086,-.006)],[.0095,.0105,.0122,.0122,.0105,.0095],n=14,smooth=30); pi_=join([rbox((0,s*.094,-.0050),(.018,.020,.0024),.0018) for s in(1,-1)]+[giro([(-.0098,.0022),(-.0088,.0046),(-.0060,.0050)],14,'z',(x,s*.103,.0)) for s in(1,-1) for x in(-.009,.009)])
    def cs(P,N):
        r=np.hypot(P[:,0],P[:,1]); a=np.arctan2(P[:,1],P[:,0]); C=np.tile(lin('#b9bdbe'),(len(P),1))*(1+.10*np.sin(r*2600)*.5+.10*nz(np.stack([r*60,a*2,0*r],1),1.5))[:,None]; gr=ss(.10,.48,nz(P,13)+.35*ss(.12,.20,r)+.2*nz(P,70)); C=mixc(C,lin('#6b3b14'),gr*.62*(N[:,2]>0)); C=mixc(C,lin('#24130a'),ss(.30,.60,nz(P,21,5.)+.4*ss(.17,.205,r))*.6*(N[:,2]>0)); return mixc(C,lin('#8a5a26'),ss(.28,.55,nz(P,16,9.))*.45)
    return [P_(di,1500,cs,.24,.93,dens=1.4,gloss=lambda P,N:.20+.35*ss(.1,.5,nz(P,15))),P_(ha,300,steel('#c2c6c8'),.24,.95),P_(pi_,300,steel('#aeb2b4'),.3,.95)]
def sponda():
    """Fiancata di un carrello da supermercato, 82 x 46 cm: filo zincato saldato, bordo da 1 cm, targa di plastica, maniglia fatta di nastro da pacchi."""
    X,Y0,Y1=.23,-.41,.41; f=lambda y:X-.035*(y-Y0)/(Y1-Y0)*1.0; c=.045; B=[]
    for s,(y,sy) in(((1),(Y0,1)),): pass
    P0=[(f(Y0)-c,Y0,0),(f(Y0),Y0+c,0),(f(Y1),Y1-c,0),(f(Y1)-c,Y1,0),(-f(Y1)+c,Y1,0),(-f(Y1),Y1-c,0),(-f(Y0),Y0+c,0),(-f(Y0)+c,Y0,0),(f(Y0)-c,Y0,0)]; bo=tube(P0,.0052,n=10); L=[]
    for x in np.linspace(-.86,.86,13): L.append(tube([(x*f(Y0),Y0+.004,.0045),(x*f(-.13),-.13,.0045),(x*f(.13),.13,.0045),(x*f(Y1),Y1-.004,.0045)],.0021,n=5))
    for y in(-.29,-.15,0,.15,.29): L.append(bar((-f(y),y,-.0005),(f(y),y,-.0005),.0030,6))
    ta=rbox((0,0,.0095),(.118,.074,.0040),.0035); lo_=lastra(lambda u,v:((.5-u)*.228,(.5-v)*.140,.0140),230,150,.0004); M=logo_mask()
    pr=worn('#a81d1b',edge='#dc938a',s=14,k=.40)
    def ct(P,N): k=leggi_(M,.5+P[:,0]/.128,.5-P[:,1]/.128); return mixc(worn('#a81d1b',edge='#dc938a',s=14,k=.40)(P,N),lin('#ece9e2'),k*(1-.5*ss(.2,.5,nz(P,40))))
    ga=join([tube([(s*.0,sy*.086,.004),(0,sy*.0862,-.010)],.0165,n=14) for s in(0,) for sy in(1,-1)]); zn=lambda P,N:mixc(steel('#aab0b3')(P,N),lin('#6d4326'),ss(.25,.55,nz(P,18,6.))*.7)
    return [P_(bo,420,zn,.34,.9),P_(join(L),1500,zn,.36,.9),P_(ta,160,pr,.42),P_(lo_,30,ct,.42,dens=1.6),P_(maniglia(),300,nastro_col,.42,bump=(60,.25)),P_(ga,160,nastro_col,.42)]
def vassoio():
    """Vassoio della mensa, 46 x 36 cm in melammina, bordo rialzato, tovaglietta di carta coi segni del pranzo; dietro, una maniglia di nastro."""
    rr=lambda hx,hy,z,e=7.,n=64:(lambda a:np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**(2/e)*hx,np.sign(np.sin(a))*np.abs(np.sin(a))**(2/e)*hy,np.full(n,z)],1))(np.linspace(0,2*np.pi,n,endpoint=False))
    o=loft([rr(.02,.03,0),rr(.06,.09,0),rr(.11,.15,0),rr(.150,.200,0),rr(.158,.208,.0025),rr(.168,.218,.017),rr(.178,.228,.0195),rr(.180,.230,.0180),rr(.179,.229,.0155),rr(.171,.221,.0125),rr(.161,.211,-.0020),rr(.152,.202,-.0042),rr(.02,.03,-.0042)],(1,1))
    ca=lastra(lambda u,v:((.5-u)*.272,(.5-v)*.372,.0010),220,300,.0004); displace(ca,lambda P:.0005*nz(P,22))
    M=maschera(512,700,lambda g:(g.rectangle((26,26,485,673),outline=255,width=5),centro(g,'ETERNA',70,512,64),centro(g,'MENSA DEL PERSONALE',150,512,30),centro(g,'pausa: 9 minuti',610,512,26)))
    def cc(P,N):
        C=mixc(np.tile(lin('#ddd5c0'),(len(P),1))*(1+.06*nz(P,40))[:,None],lin('#8e2a22'),leggi_(M,.5+P[:,0]/.272,.5-P[:,1]/.372)*.8); r=np.hypot(P[:,0]-.055,P[:,1]+.085); C=mixc(C,lin('#6a4120'),np.exp(-((r-.036)/.0022)**2)*.75); C=mixc(C,lin('#a8461c'),ss(.62,.72,nz(P-V3(.03,.06,0),17,2.))*.75); return mixc(C,lin('#b59a62'),ss(.35,.7,nz(P,9,8.))*.22)
    cv=lambda P,N:mixc(worn('#8a5a3c',edge='#d8bfa2',s=20,k=.35)(P,N),lin('#54341f'),.35*ss(-.2,.4,nz(P*V3(1,.15,1),60)))
    ga=join([rbox((0,s*.089,-.0055),(.022,.022,.0016),.0012) for s in(1,-1)])
    return [P_(o,900,cv,.38,dens=1.2),P_(ca,260,cc,.88,dens=1.6),P_(maniglia(),300,nastro_col,.42,bump=(60,.25)),P_(ga,60,nastro_col,.42)]
# Vestiti piegati, come li si trova da raccogliere: una pila di strati con l'orlo tondo; la faccia di sopra porta cio' che li fa riconoscere.
def pila(w,d,h,strati,gonfio=0.,gomma=0.):
    N=[]; Z=np.linspace(0,1,70)
    for t in Z:
        r=.5*(1-abs(2*((t*strati)%1)-1)**4*.0-.030*abs(2*((t*strati)%1)-1)**6); bordo=1-.06*max(0,(t-.82)/.18)**2-.03*max(0,(.10-t)/.10); N.append((t*h,r*bordo))
    R=[]
    for y,k in N:
        a=np.linspace(0,2*np.pi,240,endpoint=False); c,q=np.cos(a),np.sin(a); e=.22; R.append(np.stack([np.sign(c)*np.abs(c)**e*w*k,np.full(240,y),np.sign(q)*np.abs(q)**e*d*k],1))
    for f in np.linspace(.985,.80,8): R.append(R[69]*V3(f,1,f)+V3(0,-.004*(1-f)*5,0))
    # sopra, un foglio a maglia quadrata: righe e bottoni restano netti
    def cima(u,v): x,z=2*u-1,2*v-1; k=(1-.10*abs(z)**6*abs(x)**6); m=max(abs(x),abs(z)); return (x*w*.478*k,h-.0002+gonfio*(1-m**5)-.0060*max(0,(m-.94)/.06)**2,z*d*.478*k)
    o=join([loft(R,(1,1)),lastra(cima,230,230,.0006)]); displace(o,lambda P:.0022*nz(P,9,3.)*ss(.004,.02,P[:,1])+.0009*nz(P,38,5.)*ss(.004,.02,P[:,1])); return o
def veste_grembiule():
    """Grembiule da macellaio piegato in quattro: righe blu e bianche, laccio arrotolato sopra, macchie vecchie."""
    o=pila(.30,.25,.030,4,.003)
    def c(P,N):
        t=np.abs((P[:,0]*42)%1-.5); C=mixc(np.tile(lin('#1b2743'),(len(P),1)),lin('#dcd8cb'),ss(.135,.115,t)); m=ss(.25,.6,nz(P*V3(1,.4,1),17,4.)); C=mixc(C,C*lin('#c9705a')+lin('#3a0c06'),m*.8); return C*(1-.45*ss(.5,.95,np.abs(np.sin(P[:,1]/.030*4*np.pi)))*(P[:,1]<.027))[:,None]
    lc=[tube([(.02+(.030+.006*k)*math.cos(t),.0350+.0030*k,.02+(.030+.006*k)*math.sin(t)) for t in np.linspace(0,2*math.pi,14)],.0048,n=8,flat=.34,smooth=60) for k in range(3)]+[tube([(.055,.040,.02),(.090,.036,.045),(.118,.034,.085),(.122,.028,.122),(.124,.010,.136),(.126,.003,.150)],.0048,n=8,flat=.34,smooth=40)]
    return [P_(o,700,c,.88,bump=(700,.25),dens=2.),P_(join(lc),420,flat('#141c33'),.88)]
def veste_tuta():
    """Tuta da cella piegata: trapunto blu notte, carre' giallo fluo, banda rifrangente, cerniera."""
    o=pila(.36,.29,.095,3,.010); on=lambda P:np.sin(P[:,2]*98); displace(o,lambda P:.0060*np.sqrt(np.abs(on(P)))*ss(.080,.096,P[:,1]))
    def c(P,N):
        su=P[:,1]>.080; C=np.tile(lin('#161f38'),(len(P),1)); C=mixc(C,lin('#c9d812'),(P[:,2]<-.035)*su); C=mixc(C,lin('#0a0e1a'),ss(.16,.02,np.abs(on(P)))*su*.6); b=(np.abs(P[:,2]+.020)<.017)*(P[:,1]>.05); C=mixc(C,lin('#c4c8ca'),b); C=mixc(C,lin('#0b0d12'),(np.abs(P[:,0])<.007)*su); C=mixc(C,lin('#a9adb0'),(np.abs(P[:,0])<.0028)*su); t=(np.abs(P[:,0]+.085)<.034)*(np.abs(P[:,2]+.085)<.014)*su; C=mixc(C,lin('#dfe3e6'),t); return mixc(C,lin('#1c3f8c'),t*(np.abs(P[:,2]+.085)<.005)*(np.abs(P[:,0]+.085)<.026))
    return [P_(o,1300,c,.55,dens=2.)]
def veste_giacca():
    """Giacca da caporeparto piegata col petto in vista: revers a lancia corta, due bottoni, cartellino."""
    o=pila(.31,.34,.045,2,.006); e=lambda P:np.abs(P[:,0])-(.085-P[:,2])*.30; lw=lambda P:.062*ss(.085,-.09,P[:,2]); su=lambda P:(P[:,1]>.036)*1.; rev=lambda P:su(P)*(P[:,2]<.085)*ss(-.001,.001,e(P))*ss(.001,-.001,e(P)-lw(P)); vv=lambda P:su(P)*(P[:,2]<.085)*(e(P)<0)
    displace(o,lambda P:.0050*rev(P)-.0040*vv(P)); bt=join([giro([(0,.004),(.0015,.0105),(.0035,.0108),(.0045,.009),(.0036,.0070),(.0036,.002)],26,'y',(0,.050,z)) for z in(.100,.145)])
    def c(P,N):
        sp=np.sin((P[:,0]+P[:,2])*900*(1-2*((P[:,0]*40)%1>.5))); C=np.tile(lin('#282a31'),(len(P),1))*(1+.16*sp)[:,None]; C=mixc(C,lin('#a01a14'),vv(P)); go=P[:,2]+.112+e(P)*.35; C=mixc(C,lin('#0a0a0c'),su(P)*(e(P)>0)*(e(P)<lw(P))*(np.abs(go)<.0018)); C=mixc(C,C*.35,su(P)*(P[:,2]<.09)*(np.abs(e(P)-lw(P)-.002)<.003)); C=mixc(C,C*.3,su(P)*(P[:,2]>.085)*(np.abs(P[:,0]+.018)<.0014))
        k=su(P)*(np.abs(P[:,0]-.108)<.024)*(np.abs(P[:,2]-.018)<.016); C=mixc(C,lin('#e6e2d6'),k); C=mixc(C,lin('#a01a14'),k*(P[:,2]<.011)); return mixc(C,lin('#222222'),k*(np.abs(P[:,2]-.020)<.002)*(np.abs(P[:,0]-.108)<.017))
    return [P_(o,1100,c,.82,dens=2.),P_(bt,220,flat('#2c1c12'),.35)]
PROPS=PROPS={f.__name__:f for f in(timone,ombrello,ombrello_aperto,merluzzo,veste_grembiule,veste_tuta,veste_giacca,formaggio,prezzatrice,megafono,coperchio,sponda,vassoio)}
if __name__=='__main__': props.main(sys.argv[1:],PROPS)
