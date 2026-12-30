"""Armi e arredi. Impugnatura nell'origine, asta lungo +Z, Y in alto. Uso: python props.py nome [...] [--preview cartella]"""
from people import *
W=lambda P:W0(P)+np.eye(len(BN),dtype=np.float32)[0]
def P_(o,tris,col,rough=.6,metal=0.,bump=None,dens=1.,gloss=None,lo=None): p=Piece(o,tris,col,rough,metal,W,dens,bump,gloss=gloss,lo=lo); p.noao=False; return p
def worn(h,edge='#b9b4a8',s=30,k=.5,dirt='#2a211a'):
    """Vernice consumata: graffi chiari, sporco nelle zone basse di rumore."""
    a,b,d=lin(h),lin(edge),lin(dirt); return lambda P,N:mixc(mixc(np.tile(a,(len(P),1))*(1+.25*nz(P,s*.4))[:,None],b,k*ss(.42,.60,nz(P*V3(1,1,.35),s*3))),d,k*ss(.15,.55,nz(P,s*.7,8.)))
def wood(h,ax=2,s=16):
    a=lin(h); st=V3(9,9,9); st[ax]=.7
    return lambda P,N:np.tile(a,(len(P),1))*(1+.45*nz(P*st,s)+.25*nz(P,60))[:,None]
def steel(h='#9a9c9c'): a=lin(h); return lambda P,N:mixc(np.tile(a,(len(P),1))*(1+.18*nz(P*V3(1,6,1),40))[:,None],lin('#5a4632'),.6*ss(.25,.6,nz(P,22,3.)))
def bar(a,b,r,n=12,**k): return tube([a,b],r,n=n,**k)
def spazzolone():
    rs=np.random.RandomState(2); h=[bar((0,0,-.62),(0,0,.74),.0125,22)]; sock=[tube([(0,0,.68),(0,0,.80)],[.018,.024],n=22),rbox((0,0,.835),(.155,.022,.030),.007)]; B=[]
    for i in range(-17,18):
        for j in range(4): x=i*.0086; y=(j-1.5)*.0095; B.append(tube([(x,y,.86),(x+rs.uniform(-.008,.008)+i*.0006,y+rs.uniform(-.006,.006)+(j-1.5)*.005,.955+rs.uniform(-.012,.006))],[.0042,.0046],n=5))
    tp=[tube([(0,0,z),(0,0,z+.012)],.0142,n=22) for z in(-.10,-.085,-.07,.06,.075,.09)]
    return [P_(join(h),160,wood('#a97b48'),.6,bump=(400,.1)),P_(join(sock),520,worn('#8c1f1f'),.5),P_(join(B),2800,lambda P,N:mixc(np.tile(lin('#b7b09a'),(len(P),1)),lin('#4a3a2c'),ss(.89,.95,P[:,2])*.8+.2*nz(P,60)),.95),P_(join(tp),620,fabric('#24262a',.3,60),.8)]
def mannaia():
    b=loft([np.array([(-.0022*k,y,z) for y,z,k in((.052,.115,1),(.056,.20,1),(.055,.315,1),(-.060,.322,.1),(-.066,.215,.1),(-.062,.112,.1))][::1]+[(.0022*k,y,z) for y,z,k in((-.062,.112,.1),(-.066,.215,.1),(-.060,.322,.1),(.055,.315,1),(.056,.20,1),(.052,.115,1))])[None].repeat(1,0)[0]*V3(s,1,1) for s in(.98,1.0)],(1,1)) if 0 else rbox((0,-.004,.215),(.0026,.060,.104),.0012)
    sub(b,4); push(b,(0,-.064,.215),(.02,.020,.3),(0,0,0),False); Q=pts(b); Q[:,0]*=np.clip((Q[:,1]+.0645)/.022,.10,1); Q[:,1]+=-.006*np.cos((Q[:,2]-.215)*14); setpts(b,Q)
    def c(P,N): C=steel('#a3a7a8')(P,N); C=mixc(C,lin('#dadedc'),ss(-.040,-.052,P[:,1])*.8); return mixc(C,lin('#4a0d0a'),.9*ss(.05,.32,nz(P,20)+.6*ss(-.01,-.07,P[:,1])-.15))
    hd=sub(loft([ring(0,.0125*w,.020*w,.020*w,z0=0,n=14,e=2.6)[:,[0,2,1]]+V3(0,0,z) for z,w in((-.075,1.05),(-.068,1.15),(-.03,.95),(.02,.95),(.07,1.0),(.112,.9))]),1); rv=join([ell((0,0,z),(.0128,.0048,.0048),lev=3) for z in(-.045,.01,.065)])
    return [P_(b,700,c,.3,.85,gloss=lambda P,N:.30+.35*ss(.0,.4,nz(P,24)),dens=1.6),P_(hd,900,wood('#3a2417'),.6),P_(rv,240,steel('#c0b080'),.3,.9)]
def baguette():
    """Crosta tirata, cinque tagli a mandorla lungo l'asse: un labbro si alza e brucia (l'orecchio), dentro la mollica resta chiara."""
    t=np.linspace(-.13,.62,30); r=.036*np.sqrt(np.clip(1-((t-.245)/.385)**6,.05,1)); o=tube([(0,.012*math.sin((z+.13)*4),z) for z in t],r,n=28,flat=.82,up=(0,1,0)); sub(o,3); A=math.radians(24)
    def tagli(P):                                 # quanto dentro al taglio (0..1), quanto sul labbro (0..1)
        d=np.zeros(len(P)); e=np.zeros(len(P)); su=ss(.004,.016,P[:,1]-.012*np.sin((P[:,2]+.13)*4))
        for c in(.150,.243,.336,.429,.522):
            u=(P[:,2]-c)*math.cos(A)+P[:,0]*math.sin(A); v=-(P[:,2]-c)*math.sin(A)+P[:,0]*math.cos(A); w=.0135*np.clip(1-(u/.066)**2,0,1)**.8; d=np.maximum(d,ss(0,.0045,w-np.abs(v))*su); e=np.maximum(e,np.exp(-((v-w-.0015)/.0030)**2)*ss(0,.006,w)*su)
        return d,e
    def f(P): d,e=tagli(P); return -.0050*d+.0048*e+.0018*nz(P,42)*(1-d)+.0012*nz(P,150)+.0022*d*nz(P,95,5.)
    displace(o,f)
    def c(P,N):
        d,e=tagli(P); C=mixc(np.tile(lin('#a3622a'),(len(P),1)),lin('#6b3413'),.5+.9*nz(P,24)); C=mixc(C,lin('#c98a45'),ss(.1,.5,nz(P,9,2.))*.55); C=mixc(C,lin('#e9cd98'),d*(.82+.25*nz(P,70))); C=mixc(C,lin('#3f1b0a'),e*.75); return mixc(C,lin('#ece2cc'),ss(.16,.5,nz(P,38,5.))*.45*(1-e))
    return [P_(o,1700,c,.85,bump=(420,.35))]
def cestino():
    """Cestino rosso ETERNA, usato come scudo: fondo in avanti (+Z)."""
    L=[]; rr=lambda z,x,y:np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**.35*x,np.sign(np.sin(a))*np.abs(np.sin(a))**.35*y,np.full(28,z)],1); a=np.linspace(0,2*np.pi,28,endpoint=False); X=lambda z:.225-.04*z/.2; Y=lambda z:.155-.03*z/.2
    for z,r in((.0,.010),(.018,.006),(.075,.0045),(.130,.0045),(.185,.006)): q=rr(z,X(z),Y(z)); L.append(tube(list(q)+[q[0]],r,n=6))
    for th in np.linspace(0,2*np.pi,44,endpoint=False): f=lambda z:(np.sign(np.cos(th))*np.abs(np.cos(th))**.35*X(z),np.sign(np.sin(th))*np.abs(np.sin(th))**.35*Y(z),z); L.append(bar(f(.0),f(.185),.0038,5))
    for x in np.linspace(-.16,.16,9): L.append(bar((x,-.120,.185),(x,.120,.185),.0036,5))
    for y in np.linspace(-.10,.10,6): L.append(bar((-.18,y,.185),(.18,y,.185),.0036,5))
    pl=rbox((0,0,.190),(.045,.085,.004),.004); hd=[tube([(-.218,0,0),(-.205,0,-.060),(-.15,0,-.092),(0,0,-.100),(.15,0,-.092),(.205,0,-.060),(.218,0,0)],.0060,n=8,smooth=24)]; gr=tube([(-.062,0,-.0985),(-.03,0,-.0997),(0,0,-.100),(.03,0,-.0997),(.062,0,-.0985)],.0125,n=20,smooth=16)     # manico alzato: sotto ci passano le nocche e la manica
    M=logo_mask()                                # la scritta sta dritta quando il cestino e' alzato in parata: il pollice, +X, e' in alto
    def cp(P,N): u=np.clip((.5-P[:,1]/.09*.5)*1023,0,1023).astype(int); v=np.clip((.5-P[:,0]/.09*.5)*1023,0,1023).astype(int); return mixc(np.tile(lin('#8c1a1b'),(len(P),1)),lin('#ece9e2'),M[v,u])
    sub(pl,5); return [P_(join(L),2600,worn('#a01d1c',edge='#d98a80',s=16,k=.35),.42),P_(pl,60,cp,.45,dens=2.),P_(join(hd),200,steel('#8d8f90'),.35,.9),P_(gr,260,flat('#1b1c1e'),.7)]
def bastone():
    """Manico lungo e quasi dritto: ci sta una mano intera quando chi lo porta ci si appoggia."""
    M=[(0,.034-.034*math.cos(a),-.034*math.sin(a)) for a in np.linspace(0,np.pi/2,6)]+[(0,.060,-.0350),(0,.085,-.0350),(0,.110,-.0335),(0,.126,-.0290),(0,.137,-.0205),(0,.141,-.0100)]
    return [P_(tube([(0,.0,.73),(0,0,.42),(0,0,.12)]+M,[.0085,.010,.011]+[.0115,.0118,.0122,.0126,.0130,.0132]+[.0134,.0134,.0132,.0128,.0122,.0105],n=20,smooth=72),1300,wood('#5a3318'),.35,bump=(300,.08)),P_(tube([(0,0,.715),(0,0,.755)],[.0125,.0145],n=20),90,flat('#141414'),.9),P_(tube([(0,0,.10),(0,0,.122)],.0135,n=22),100,steel('#b99a4c'),.3,.9)]
def taglierino():
    b=sub(loft([ring(0,.0095*w,.015*w,.015*w,z0=0,n=12,e=3.2)[:,[0,2,1]]+V3(0,0,z) for z,w in((-.072,.8),(-.06,1),(.0,.94),(.06,1),(.082,.75))]),1); bl=rbox((0,-.002,.112),(.0008,.0085,.036),.0003); k=join([rbox((0,.0155,z),(.005,.003,.004),.001) for z in(.0,.010,.020)])
    return [P_(b,700,worn('#d0a21c',s=60),.45),P_(bl,24,steel('#c9cdce'),.22,.95),P_(k,120,flat('#17181a'),.7)]
def carrello():
    """Carrello della spesa; origine a terra al centro, avanza verso +Z."""
    L=[]; top=lambda z:(.255-.05*(z+.42)/.84,.92-.05*(z+.42)/.84); bot=lambda z:(.205-.035*(z+.42)/.84,.50+.07*(z+.42)/.84); z0,z1=-.42,.42
    for z in np.linspace(z0,z1,12): x,y=top(z); u,v=bot(z*.9); L+=[bar((x,y,z),(u,v,z*.9),.0028,5),bar((-x,y,z),(-u,v,z*.9),.0028,5),bar((-u,v,z*.9),(u,v,z*.9),.0028,5)]
    for t in np.linspace(0,1,6):
        f=lambda z:[(1-t)*a+t*b for a,b in zip(bot(z*.9),top(z))]; a,b=f(z0),f(z1); za,zb=z0*(.9+.1*t),z1*(.9+.1*t); r=.0060 if t==1 else .0028; L+=[bar((s*a[0],a[1],za),(s*b[0],b[1],zb),r,6) for s in(1,-1)]+[bar((-b[0],b[1],zb),(b[0],b[1],zb),r,6),bar((-a[0],a[1],za),(a[0],a[1],za),r,6)]
    for s in(-.12,-.04,.04,.12): L+=[bar((s,bot(z0*.9)[1],z0*.9),(s,bot(z1*.9)[1],z1*.9),.0028,5),bar((s,bot(z1*.9)[1],z1*.9),(s*1.1,top(z1)[1],z1),.0028,5),bar((s,bot(z0*.9)[1],z0*.9),(s*1.2,top(z0)[1],z0),.0028,5)]
    F=[mirx(tube([(.25,.92,-.42),(.235,.60,-.43),(.225,.22,-.40),(.20,.16,.38)],.0110,n=8,smooth=20)),mirx(tube([(.225,.30,-.41),(.20,.42,.10),(.18,.55,.36)],.009,n=8,smooth=12)),bar((-.225,.22,-.40),(.225,.22,-.40),.009,8),bar((-.20,.16,.38),(.20,.16,.38),.009,8)]
    wh=[];fk=[]
    for x,z in((.22,-.40),(.195,.38)): wh.append(mirx(tube([(x-.013,.055,z-.02),(x+.013,.055,z-.02)],.052,n=18,up=(0,1,0)))); fk.append(mirx(rbox((x,.115,z-.010),(.021,.045,.018),.006)))
    hd=mirx(tube([(.25,.92,-.42),(.262,.985,-.48),(.255,.995,-.50)],.011,n=8,smooth=6)); gr=bar((-.262,.995,-.50),(.262,.995,-.50),.0165,14)
    return [P_(join(L),2300,steel('#a5a9ab'),.32,.85),P_(join(F+[hd]),620,steel('#8f9395'),.35,.85),P_(join(wh),240,flat('#1a1a1b'),.85),P_(join(fk),140,steel('#6d7072'),.5,.7),P_(gr,70,worn('#a01d1c'),.45)]
def timbro():
    """Il martello-timbro del Direttore."""
    h=tube([(0,0,-.55),(0,0,.80)],[.026,.021],n=16); sub(h,1); hd=[sub(loft([ring(0,.052*w,.052*w,.052*w,z0=0,n=22) +V3(0,y,.80) for y,w in((.26,.55),(.245,1.05),(.19,1.25),(.13,.80),(.05,.72),(-.02,.95),(-.07,1.5))]),1)]; blk=rbox((0,-.115,.80),(.150,.045,.095),.010); rub=rbox((0,-.176,.80),(.140,.018,.085),.004); bn=join([tube([(0,0,z),(0,0,z+.028)],.031,n=18) for z in(-.54,-.12,.10,.66)]+[tube([(0,-.066,.80),(0,-.052,.80)],.088,n=26,up=(0,0,1))])
    return [P_(h,150,wood('#3b1d12'),.35,bump=(200,.1)),P_(join(hd),620,wood('#4a2415',1),.3),P_(blk,150,wood('#4a2415',0),.35),P_(rub,80,lambda P,N:mixc(np.tile(lin('#7a0f10'),(len(P),1)),lin('#24100e'),.5+nz(P,30)),.75),P_(bn,420,steel('#c79a34'),.25,.95)]
def cartello():
    """Cartello pavimento bagnato: lo scudo di Ornella. Faccia verso +Z."""
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('L',(512,1024),0); g=ImageDraw.Draw(im); fo=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',62); g.polygon([(256,120),(60,470),(452,470)],outline=255,width=26); g.ellipse((225,190,275,240),fill=255); g.line([(250,240),(300,330),(240,400)],fill=255,width=26); g.line([(300,330),(360,400)],fill=255,width=26); g.line([(262,265),(190,300)],fill=255,width=20)
    for i,t in enumerate(('ATTENZIONE','PAVIMENTO','BAGNATO')): w=g.textlength(t,font=fo); g.text((256-w/2,560+i*90),t,font=fo,fill=255)
    M=np.asarray(im)/255.; f=lambda y:.17+.05*(.35-y)/.70; o=loft([np.stack([np.array([-1,-.94,.94,1,1,.94,-.94,-1])*f(y),np.full(8,y),np.array([.006,.012,.012,.006,-.006,-.012,-.012,-.006])],1) for y in np.linspace(-.42,.35,5)]); sub(o,1) ; q=copy(o); sub(o,6)
    sp=Image.fromarray((np.clip(M,0,1)*255).astype(np.uint8)).resize((1024,2048),3); M=np.asarray(sp)/255.
    def c(P,N): C=worn('#d9a514',edge='#f1dfa0',s=9,k=.45)(P,N); u=np.clip((P[:,0]/.40+.5)*1023,0,1023).astype(int); v=np.clip((.35-P[:,1])/.77*2047,0,2047).astype(int); return mixc(C,lin('#17130c'),M[v,u]*(P[:,2]>0)*(1-.55*ss(.25,.50,nz(P,30)+.4*nz(P,140))))
    return [P_(o,160,c,.55,dens=1.3,lo=q),P_(tube([(0,-.086,-.004),(0,-.084,-.056),(0,-.068,-.074),(0,.068,-.074),(0,.084,-.056),(0,.086,-.004)],.0125,n=12,smooth=20),160,flat('#1a1a1a'),.8)]   # maniglia verticale al centro: il dorso della mano sta contro il cartello
def timbratrice():
    """Timbracartellini a muro su colonnina: il falo'. Fronte +Z."""
    col=rbox((0,.55,-.03),(.09,.55,.05),.012); ba=rbox((0,.02,0),(.22,.022,.18),.010); bd=rbox((0,1.27,.0),(.19,.235,.105),.022); sub(bd,2); cl=tube([(0,1.375,.098),(0,1.375,.116)],.098,n=36,up=(0,1,0)); fc=tube([(0,1.375,.112),(0,1.375,.1175)],.086,n=36,up=(0,1,0)); sub(fc,1); hs=[bar((0,1.375,.120),(.030*math.cos(.95*np.pi),1.375+.045,.120),.0038,6),bar((0,1.375,.120),(-.066,1.375-.018,.120),.0026,6),ell((0,1.375,.121),(.007,.007,.004),lev=2)]; sl=rbox((0,1.175,.103),(.070,.008,.012),.003); cd=rbox((0,1.215,.112),(.050,.075,.0015),.001,(-8,0,0)); rk=[rbox((.31,1.22+i*.066,.03),(.07,.030,.030),.005) for i in range(-3,4)]; cards=[rbox((.31,1.245+i*.066,.036),(.050,.030,.002),.001,(-10,0,0)) for i in range(-3,4)]
    def dial(P,N):
        C=np.tile(lin('#e8e2cf'),(len(P),1)); x,y=P[:,0],P[:,1]-1.375; r=np.hypot(x,y); a=(np.arctan2(y,x)/(np.pi/6)); t=np.abs(a-np.round(a))*(np.pi/6)*r; return mixc(C,lin('#191714'),((t<.0035)&(r>.066)&(r<.082))*1.)
    fc2=copy(fc); sub(fc,4); hh=lambda P,N:mixc(np.tile(lin('#e9e2cd'),(len(P),1)),lin('#8b8270'),((np.sin(P[:,1]*620)>.86)|(np.abs(P[:,0])<.0012))*.8)
    sub(cd,5); return [P_(join([col,ba]),420,worn('#3b4246'),.5,.5),P_(bd,420,worn('#5d6a63',s=14),.42,.35,bump=(300,.05)),P_(cl,150,steel('#b08d44'),.28,.9),P_(fc,110,dial,.35,lo=fc2,dens=1.5),P_(join(hs),110,flat('#120f0d'),.4),P_(sl,40,flat('#0c0c0c'),.6),P_(cd,30,hh,.8,dens=1.4),P_(join(rk),380,worn('#4a5256'),.5,.4),P_(join(cards),200,flat('#d8cfb4'),.85)]
def macchinetta():
    """Distributore di caffe'. Fronte +Z."""
    bd=rbox((0,.90,0),(.34,.90,.30),.02); sub(bd,2); p=rbox((0,1.18,.303),(.30,.50,.008),.008); sub(p,5); nk=rbox((.0,.62,.300),(.17,.13,.012),.01); sl=rbox((.23,1.05,.316),(.04,.10,.008),.004); bt=[rbox((.23,1.50-i*.052,.314),(.045,.017,.007),.004) for i in range(7)]; cup=tube([(0,.515,.33),(0,.60,.33)],[.026,.036],n=16,up=(0,0,1)); tr=rbox((0,.505,.33),(.10,.008,.04),.003)
    def pn(P,N):
        C=np.tile(lin('#3a1a10'),(len(P),1)); x,y=P[:,0]+.05,P[:,1]-1.28; C=mixc(C,lin('#8f4a1c'),ss(.9,1.6,P[:,1])*.7); q=((x/.12)**2+(y/.10)**2)<1; C=mixc(C,lin('#e8dcc2'),q*1.); q2=((x/.095)**2+((y-.055)/.028)**2)<1; C=mixc(C,lin('#2a120a'),q2*1.); st=(np.abs(x-.02*np.sin(y*40))<.008)&(y>.12)&(y<.30); return mixc(C,lin('#e8dcc2'),st*.7)
    return [P_(bd,260,worn('#6e1a18',s=7,k=.4),.4,.2),P_(p,60,pn,.3,dens=.8),P_(nk,90,flat('#0d0d0e'),.5),P_(sl,40,steel(),.3,.9),P_(join(bt),380,flat('#d9d2bd'),.4),P_(cup,120,flat('#d8d0bd'),.7),P_(tr,40,steel('#707476'),.4,.8)]
def bancale():
    L=[rbox((x,.125,0),(.048,.011,.40),.002) for x in np.linspace(-.55,.55,7)]+[rbox((0,.103,z),(.60,.011,.05),.002) for z in(-.35,0,.35)]+[rbox((x,.055,z),(.07,.037,.05),.002) for x in(-.52,0,.52) for z in(-.35,0,.35)]+[rbox((0,.010,z),(.60,.010,.05),.002) for z in(-.35,0,.35)]
    return [P_(join(L),900,wood('#96754d',0,7),.9,bump=(200,.3))]
def deambulatore():
    """Deambulatore d'alluminio con le palline da tennis; origine a terra, chi lo usa sta a -Z."""
    L=[];G=[];B=[];R=[]
    for s in(1,-1):
        L+=[tube([(s*.265,.035,-.20),(s*.250,.55,-.185),(s*.240,.90,-.17),(s*.240,.945,-.12),(s*.240,.950,.02),(s*.242,.92,.085),(s*.250,.55,.12),(s*.262,.035,.16)],.0125,n=10,smooth=40),bar((s*.2505,.50,-.186),(s*.2505,.50,.122),.010,8),bar((s*.257,.25,-.193),(s*.257,.25,.140),.009,8)]
        G.append(tube([(s*.240,.949,-.125),(s*.240,.951,.015)],.0185,n=14)); B+=[ell((s*.265,.034,-.20),(.034,.034,.034),lev=3),ell((s*.262,.034,.16),(.034,.034,.034),lev=3)]
        R+=[tube([(s*.2625,.10,-.198),(s*.2615,.13,-.197)],.0145,n=12),tube([(s*.2605,.10,.153),(s*.2595,.13,.151)],.0145,n=12)]
    L+=[bar((-.243,.905,.088),(.243,.905,.088),.011,12),bar((-.262,.69,.108),(.262,.69,.108),.0135,12)]; G+=[tube([(-.026,.905,.088),(.026,.905,.088)],.0165,n=14)]+[tube([(s*.232,.69,.108),(s*.266,.69,.108)],.0185,n=14) for s in(1,-1)]      # snodo e manicotti della traversa
    def tennis(P,N): c=np.stack([np.sign(P[:,0])*.2635,np.full(len(P),.034),np.where(P[:,2]>0,.16,-.20)],1); d=(P-c)/.034; return mixc(np.tile(lin('#8f9a3a'),(len(P),1))*(1+.3*nz(P,120))[:,None],lin('#cfcfb4'),(np.abs(d[:,1]-.55*np.sin(np.arctan2(d[:,2],d[:,0])*2))<.09)*.9)
    return [P_(join(L),1500,steel('#a7abad'),.32,.85),P_(join(G),160,flat('#3a3d40'),.8),P_(join(B),420,tennis,.95,bump=(300,.4)),P_(join(R),120,flat('#5a5d5f'),.6)]
def penna():
    """Stilografica alta come una lancia: la firma e' il colpo."""
    rg=lambda z,r:ring(0,r,r,r,z0=0,n=26)[:,[0,2,1]]*V3(1,1,0)+V3(0,0,z); bd=sub(loft([rg(z,r) for z,r in((-1.02,.010),(-1.00,.021),(-.80,.026),(-.30,.029),(.10,.028),(.40,.025),(.52,.022))],(1,1)),1); au=[loft([rg(z,r) for z,r in((a,q),(a+.003,q+.004),(a+h,q+.004),(a+h+.003,q))],(1,1)) for a,q,h in((-.62,.0275,.018),(-.58,.0278,.006),(.505,.0225,.022))]+[tube([(0,.030,-.60),(0,.040,-.58),(0,.040,-.36),(0,.032,-.33)],[.006,.007,.005,.007],n=8,smooth=12)]
    nb=[]; 
    for t in np.linspace(0,1,14): w_=.030*(math.sin(min(1,t*2.2)*1.57))*(1-t)**.72+.0012; a=np.linspace(-1,1,13); nb.append(np.stack([w_*a,.010*(1-a*a)*(1-.6*t)+.002,np.full(13,.53+.27*t)],1))
    nib=solid(sub(loft(nb,(0,0),closed=False),1),.003,0.,0); fd=tube([(0,-.004,.52),(0,-.003,.70)],[.014,.003],n=10)
    def ink(P,N): C=mixc(np.tile(lin('#b08d3e'),(len(P),1))*(1+.15*nz(P,60))[:,None],lin('#17110a'),((np.abs(P[:,0])<.0011)&(P[:,2]>.62))|(np.hypot(P[:,0],P[:,2]-.615)<.0055)); return mixc(C,lin('#5a0d0d'),ss(.60,.76,P[:,2]+.03*nz(P,40))*.95)
    return [P_(bd,520,lambda P,N:mixc(np.tile(lin('#141216'),(len(P),1)),lin('#3a1418'),ss(-.1,.3,nz(P*V3(1,1,.35),26))),.16,dens=1.2),P_(join(au),300,steel('#b99a4c'),.25,.95),P_(nib,220,ink,.22,.9),P_(fd,60,flat('#0d0c0d'),.4)]
def mezzena(garza=False):
    """Mezzena di manzo appesa per il garretto: 2,45 m verso il basso da y=0 (il gancio). Dorso a -Z, pancia a +Z, taglio e costato a -X.
    Fuori: coscia a fasci, grasso di copertura avorio, spalla e zampa davanti. Dentro: 13 costole, vertebre segate, grasso di rognone."""
    Y=np.array([.03,0,-.10,-.22,-.36,-.55,-.75,-.92,-1.08,-1.25,-1.45,-1.65,-1.85,-2.0,-2.15,-2.30,-2.42])
    T_=np.array([[-.020,.020,.022,0],[-.044,.040,.045,0],[-.046,.042,.046,0],[-.075,.060,.070,0],[-.150,.140,.155,0],[-.225,.215,.235,0],[-.262,.215,.262,.015],[-.258,.150,.225,.045],[-.245,.125,.180,.070],[-.238,.190,.172,.085],[-.235,.275,.195,.110],[-.238,.315,.215,.125],[-.256,.315,.235,.120],[-.262,.270,.225,.080],[-.240,.160,.190,.020],[-.190,.060,.135,0],[-.120,-.010,.080,0]])
    from scipy.interpolate import PchipInterpolator
    F=PchipInterpolator(Y[::-1],T_[::-1]); R=[]
    for y in np.linspace(.028,-2.42,190):
        zb,zf,w,c=F(y); m=(zb+zf)/2; h=(zf-zb)/2; a=np.linspace(0,np.pi,84); q=np.cos(a); pancia=ss(-.95,-1.35,y); sp=1-pancia*(.50*ss(-.1,1.,-q)); o=np.stack([w*np.sin(a)**.78*sp,np.full(84,y),m-h*q],1); u=np.linspace(0,1,54)[1:-1]; k=1-u*2
        i=np.stack([np.minimum(c*np.sin(np.pi*np.clip((u*1.18-.02),0,1))**.62,.0+c),np.full(52,y),m+h*k],1); R.append(np.concatenate([o,i]))
    bd=loft(R,(1,1)); zampa=tube([(.115,-1.72,.17),(.125,-1.90,.225),(.115,-2.06,.255),(.10,-2.20,.262),(.095,-2.33,.262),(.092,-2.40,.262)],[.105,.092,.066,.046,.040,.043],n=26,smooth=40); rogn=[ell((.050,-1.08,-.055),(.060,.170,.085),(8,0,0),lev=4),ell((.030,-.86,-.03),(.045,.130,.075),(-12,0,0),lev=4),ell((.055,-1.24,-.075),(.045,.085,.060),lev=3)]
    mb=[ell(c,r,e,lev=4) for c,r,e in(((.150,-.62,.075),(.100,.270,.115),(-10,0,4)),((.165,-.66,-.115),(.090,.290,.110),(8,0,4)),((.120,-.40,-.02),(.070,.190,.085),(0,0,8)),((.150,-1.88,.06),(.095,.215,.135),(14,0,0)),((.140,-1.62,-.125),(.085,.420,.085),(2,0,0)))]   # fasci: noce, controfiletto, geretto, spalla, lombata
    o=fuse([bd,zampa]+rogn+mb,.0050 if not garza else .007,6 if not garza else 14)
    ph=lambda P:(P[:,1]+.42*(P[:,2]+.2)+1.16)/-.0635                       # costole oblique
    def zone(P,N):
        den=ss(.25,-.25,N[:,0])*ss(.14,.10,P[:,0]); co=den*ss(-1.10,-1.20,P[:,1]+.42*(P[:,2]+.2))*ss(-2.02,-1.93,P[:,1]+.42*(P[:,2]+.2))*ss(-.150,-.120,P[:,2])*ss(-.012,-.042,P[:,2]-F(np.clip(P[:,1],-2.4,0))[:,1])*ss(.125,.095,P[:,0]); ve=den*ss(-.112,-.128,P[:,2]+.012*nz(P,14))*ss(-.86,-.92,P[:,1])*ss(-.262,-.222,P[:,2]); rg=den*ss(.95,.62,np.sqrt(((P[:,1]+1.06)/.215)**2+((P[:,2]+.055)/.10)**2)); return den,co,ve,rg
    rib=lambda P:np.clip(np.cos(2*np.pi*ph(P))*.5+.5,0,1)
    vt=lambda P:np.abs(((P[:,1]+.9)/-.078)%1-.5)*2                         # 0 al centro del corpo, 1 sul disco
    SE=[((-.30,.02),(-.95,-.02)),((-.42,.09),(-.88,.165)),((-.44,-.10),(-.98,-.17)),((-1.52,.10),(-2.08,.02)),((-1.60,-.05),(-2.05,-.08)),((-1.70,.23),(-1.96,.12))]
    def solco(P):
        d=np.zeros(len(P))
        for (y0,z0),(y1,z1) in SE:
            v=V3(y1-y0,z1-z0,0)[:2]; l=np.hypot(*v); q=P[:,[1,2]]-V3(y0,z0,0)[:2]; t=np.clip((q@v)/l**2,0,1); w=.05*np.sin(t*7+y0*9); e=np.hypot(q[:,0]-t*v[0],q[:,1]-t*v[1]-w*.35); d=np.maximum(d,np.exp(-(e/.011)**2)*np.sin(np.pi*np.clip(t,.04,.96))**.4)
        return d
    if not garza:
        def f(P):
            N=nrm(o); den,co,ve,rg=zone(P,N); r=rib(P); fu=1-den
            return co*(.0085*ss(.30,.72,r)-.004)*(1-rg)+ve*(.004*ss(.9,.6,vt(P))-.003*ss(.86,.95,vt(P))-.008*np.exp(-((P[:,2]+.150+.008*nz(P,9))/.009)**2)+.0025*nz(P,50))+rg*.007*nz(P,26)+fu*(-.0085*solco(P)+.0050*nz(P*V3(1,.45,1),9)+.0016*nz(P*V3(1,.30,1),46))+den*.0018*nz(P,60)
        displace(o,f)
    else: displace(o,lambda P:.0042*np.sin(P[:,1]*70+5*nz(P,5))*nz(P*V3(1,2.5,1),7)*ss(-2.4,-2.0,P[:,1])+.003*nz(P*V3(1,.4,1),18)+.004)
    def c(P,N):
        n=len(P); den,co,ve,rg=zone(P,N); fu=1-den; a,b,d=nz(P,7),nz(P*V3(1,.35,1),24),nz(P*V3(1,.22,1),75); lean=mixc(np.tile(lin('#7c2c27'),(n,1)),lin('#511715'),ss(-.1,.5,a+.5*b)); lean=mixc(lean,lin('#a8564a'),.45*ss(.18,.5,d+.3*b)); fat=mixc(np.tile(lin('#d9c49b'),(n,1)),lin('#c79f78'),ss(-.1,.5,b)); fat=mixc(fat,lin('#eadfc4'),ss(.1,.5,a)*.7)
        cop=.48+.8*ss(-.95,-1.15,P[:,1])*ss(-1.78,-1.6,P[:,1])+.55*ss(-.02,-.16,P[:,2])*ss(-.5,-.8,P[:,1])-.35*ss(-.55,-.35,P[:,1])*ss(-.16,-.30,P[:,1])-.22*ss(-1.7,-1.95,P[:,1]); m0=cop-.42+.55*a+.34*b+.26*d; velo=ss(-.45,.10,m0); m=ss(-.12,.34,m0); lean=mixc(lean,lin('#a9665a'),velo*.62); m=np.maximum(m,ss(.45,1.,solco(P))*.55); C=mixc(lean,fat,m*fu+0*m)
        inn=mixc(lean,lin('#8e3a34'),.5); inn=mixc(inn,fat,ss(-.05,.25,a*.8+b*.6-.05)*.75*ss(-.80,-.95,P[:,1])); taglio=ss(-.10,.25,.45*a+.7*b+.25*d-.02); top=ss(-.95,-.80,P[:,1]); inn=mixc(inn,mixc(lean,fat,taglio*.55),top); r=rib(P); inn=mixc(inn,mixc(np.tile(lin('#c99a86'),(n,1)),lin('#dcc6b0'),ss(0,.4,b)),co*ss(.34,.66,r)*.92); inn=mixc(inn,lin('#4d1113'),co*ss(.30,.08,r)*.75)
        v=vt(P); osso=mixc(np.tile(lin('#8c3f36'),(n,1)),lin('#b06a58'),ss(-.2,.3,nz(P,120))); osso=mixc(osso,lin('#dccbb2'),ss(.62,.80,v)); osso=mixc(osso,lin('#e9e2d2'),ss(.88,.95,v)); can=np.exp(-((P[:,2]+.150+.008*nz(P,9))/.009)**2)*ve; osso=mixc(osso,lin('#2c0b0c'),ss(.45,.9,can)*.85); osso=mixc(osso,fat,ss(-.205,-.225,P[:,2]+.02*nz(P,20))*.8); inn=mixc(inn,osso,ve*(.80+.2*ss(-.1,.2,nz(P,35)))); inn=mixc(inn,mixc(np.tile(lin('#e6d9ba'),(n,1)),lin('#cda98a'),ss(0,.45,nz(P,22))),rg); C=mixc(C,inn,den)
        C=mixc(C,lin('#d8cfb8'),ss(-.16,-.05,P[:,1])*.8); C=mixc(C,lin('#3a1110'),ss(-2.16,-2.42,P[:,1]+.10*a+.05*b)*ss(.20,.14,P[:,2])*.62); C=mixc(C,lin('#dcd0ba'),ss(-2.33,-2.39,P[:,1])*ss(.18,.22,P[:,2])*.9)
        for y,z,k in((-.78,-.02,0),(-1.42,.03,.5),(-1.86,.05,0)):                       # bolli viola
            e=np.sqrt(((P[:,1]-y)/.034)**2+((P[:,2]-z)/.050)**2); C=mixc(C,lin('#4a2a66'),fu*.62*((np.abs(e-1)<.085)|((e<.7)&(np.sin(P[:,2]*420+y)>.35)&(np.abs((P[:,1]-y)%.022-.011)<.0065)))*ss(-.35,.1,nz(P,90)+.15))
        return np.clip(C,0,1)
    def g(P,N): n=len(P); s=ss(.05,.45,nz(P*V3(1,.3,1),16)+.4*nz(P,40)); s=np.maximum(s,.85*ss(-1.7,-2.4,P[:,1])*ss(-.2,.3,nz(P,18))); k=ss(-.2,.2,np.sin(P[:,1]*900)*np.sin(P[:,2]*900)); C=mixc(np.tile(lin('#cfc8b4'),(n,1)),lin('#b3a88e'),ss(-.3,.4,nz(P*V3(1,.4,1),10))); C=mixc(C,lin('#7a2a22'),s*.62); return mixc(C,C*.72,k*.5)
    return [P_(o,3200,g if garza else c,.90 if garza else .46,bump=(700,.35) if garza else (240,.10),gloss=None if garza else (lambda P,N:np.clip(.40+.30*ss(-.2,.4,nz(P*V3(1,.4,1),20)),0,1)))]
def mezzena_garza(): return mezzena(True)
PROPS={k:v for k,v in dict(spazzolone=spazzolone,mannaia=mannaia,baguette=baguette,cestino=cestino,bastone=bastone,taglierino=taglierino,carrello=carrello,timbro=timbro,cartello=cartello,timbratrice=timbratrice,macchinetta=macchinetta,bancale=bancale,deambulatore=deambulatore,penna=penna,mezzena=mezzena,mezzena_garza=mezzena_garza).items()}
if __name__=='__main__':
    a=sys.argv[1:]; pv=None
    if '--preview' in a: i=a.index('--preview'); pv=a[i+1]; a=a[:i]+a[i+2:]
    for n in a or list(PROPS):
        reset(); P=PROPS[n](); 
        for p in P: p.kind='body'
        V=np.concatenate([pts(p.hi) for p in P]); c=(V.min(0)+V.max(0))/2; r=np.linalg.norm(V.max(0)-V.min(0)); print(n,sum(len(p.lo.data.polygons) for p in P),'tri',flush=True)
        if pv: preview(P,f'{pv}/pr_{n}_',[(tuple(c+V3(.75,.45,.9)*r*1.25),tuple(c),32)],(560,420),12)
        else: bake(n,P,1024 if n.startswith('mezzena') or n=='cartello' else 512,False,ext=.004 if r<2.4 else .01)
