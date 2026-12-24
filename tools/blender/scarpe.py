"""Scarpa antinfortunistica modellata a pannelli: puntale, mascherina, allacciatura, collarino imbottito, suola a tasselli."""
from kit import *
mixc=lambda a,b,k: a+(b-a)*np.clip(np.asarray(k,float),0,1)[:,None]
from scipy.spatial import cKDTree
S_=1.12
def _k(q,e): return np.sign(q)*np.abs(q)**(2/e)
Z=np.array([-.106,-.099,-.085,-.060,-.030,.0,.030,.060,.090,.120,.146,.168,.184,.195,.201])         # tallone -> punta
W=np.array([.010,.0275,.0365,.0405,.0405,.0410,.0430,.0470,.0508,.0520,.0500,.0440,.0345,.0215,.008])  # mezza larghezza alla base
H=np.array([.090,.108,.116,.119,.119,.119,.1125,.100,.0860,.0755,.0705,.0660,.0590,.0500,.0420])     # quota della cresta
TW=np.array([.40,.55,.62,.62,.60,.57,.56,.57,.62,.70,.78,.80,.80,.78,.75])                             # quanto e' larga in alto rispetto alla base
CX=np.array([.0,.0,.0,.0,.0,.0005,.002,.004,.0055,.006,.005,.002,-.002,-.005,-.007])                  # il piede piega verso l'interno in punta
from scipy.interpolate import PchipInterpolator as PI
fW,fH,fT,fC=PI(Z,W),PI(Z,H),PI(Z,TW),PI(Z,CX); C0=.090
def tomaia(nz_=290,na=208):
    z=np.r_[Z[0],np.sort(Z[0]+(Z[-1]-Z[0])*(.5-.5*np.cos(np.linspace(0,np.pi,nz_)))),Z[-1]][1:-1]; t=np.linspace(-np.pi*.5,np.pi*1.5,na,endpoint=False); R=[]
    for q in z:
        w,h,k,c=float(fW(q)),float(fH(q)),float(fT(q)),float(fC(q)); y=.016+(h-.016)*np.clip(.5+.5*_k(np.sin(t),2.5),0,1); v=(y-.016)/(h-.016); x=_k(np.cos(t),2.5)*w*(1-(1-k)*ss(.10,1.,v)); R.append(np.stack([C0+c+x,y,np.full(na,q)],1))
    return loft(R,(1,1))
def suola(nz_=260,na=128,carro=1.):
    """Bordo che sporge, battistrada a tasselli, arco e tacco."""
    z=(.5-.5*np.cos(np.linspace(0,np.pi,nz_)))*(Z[-1]-Z[0]+.006)+Z[0]-.003; R=[]
    for q in z:
        w=float(fW(np.clip(q/1.01,Z[0],Z[-1])))+.0036; c=float(fC(np.clip(q,Z[0],Z[-1]))); top=.0275+.0045*ss(.12,.19,q); bot=.0065*ss(-.045,-.032,q)*ss(.028,.008,q)+.0125*ss(.160,.204,q)**1.6+.0035*ss(-.088,-.108,q); a=np.linspace(0,2*np.pi,na,endpoint=False); R.append(np.stack([C0+c+w*_k(np.cos(a),7),(top+bot)/2+(top-bot)/2*_k(np.sin(a),7),np.full(na,q)],1))
    o=loft(R); P=pts(o); X=P[:,0]-C0-fC(np.clip(P[:,2],Z[0],Z[-1])); w=fW(np.clip(P[:,2],Z[0],Z[-1]))+.0036; r=np.abs(X)/np.maximum(w,.004); y=P[:,1]; z=P[:,2]; N=nrm(o)
    arco=ss(-.040,-.030,z)*ss(.026,.010,z); lat=ss(.80,.93,r)+ss(.190,.197,z)+ss(-.098,-.104,z); lat=np.minimum(lat,1)
    tac=(np.sin((z+.18*X*np.sign(X))*2*np.pi/.0152)>-.15)*1.; d=-.0034*carro*(1-tac)*lat*ss(.0165,.0135,y)*(1-arco)          # tacche sul fianco
    d-=.0011*lat*np.exp(-((y-.0195)/.0009)**2); d+=.0007*lat*ss(.0215,.0225,y)*(np.sin(z*2*np.pi/.0042)>0)*ss(.0262,.0252,y)   # filetto e zigrinatura sotto la cucitura
    setpts(o,P+N*d[:,None]); return o
def _dist(P,L):
    """Distanza con segno da una polilinea disegnata sul fianco (z,y)."""
    q=np.stack([P[:,2],P[:,1]],1); L=np.array(L,float); D=np.full(len(P),9.); T=np.zeros(len(P)); s0=0.
    for a,b in zip(L[:-1],L[1:]):
        d=b-a; l=np.linalg.norm(d); t=np.clip(((q-a)@d)/l**2,0,1); r=q-a-t[:,None]*d; e=np.linalg.norm(r,axis=1); k=e<np.abs(D); sg=np.sign(d[0]*r[:,1]-d[1]*r[:,0]+1e-12); D[k]=(e*sg)[k]; T[k]=(s0+t*l)[k]; s0+=l
    return D,T
def curva(P_,n=40):
    P_=np.array(P_,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]; T=np.linspace(0,t[-1],n); return np.stack([PI(t,P_[:,i])(T) for i in range(2)],1)
PUNT=curva([(.104,.012),(.110,.035),(.117,.058),(.122,.085)])                   # bordo del puntale sul fianco
QUART=curva([(.052,.012),(.058,.032),(.060,.050),(.052,.068),(.044,.082),(.040,.120)])   # quartiere sopra la mascherina
TALL=curva([(-.050,.012),(-.054,.040),(-.066,.062),(-.090,.074),(-.115,.078)])  # rinforzo del tallone
COLL=curva([(-.120,.093),(-.060,.096),(-.020,.098),(.006,.104),(.016,.125)])    # attacco del collarino
def rilievo(P,punta=1.,imb=1.):
    x=P[:,0]-C0-fC(np.clip(P[:,2],Z[0],Z[-1])); y,z=P[:,1],P[:,2]; ax=np.abs(x); D=np.zeros(len(P)); cuc=np.zeros(len(P)); buio=np.zeros(len(P))
    # puntale piu' bombato
    dp,tp=_dist(P,PUNT); dp=-dp
    D+=punta*.0021*ss(-.0004,.0012,dp)
    for o_ in(.0030,.0056): cuc=np.maximum(cuc,punta*np.exp(-((dp-o_)/.00055)**2)*(np.sin(tp*2*np.pi/.0034)>-.35))
    buio+=punta*.55*np.exp(-((dp+.0006)/.0009)**2)
    dq,tq=_dist(P,QUART); al=ss(.0,.0012,dq)*(z<.075); D+=.0019*al
    for o_ in(.0028,.0052): cuc=np.maximum(cuc,np.exp(-((dq-o_)/.00055)**2)*(np.sin(tq*2*np.pi/.0034)>-.35))
    buio+=.55*np.exp(-((dq+.0006)/.0009)**2)
    dt,tt=_dist(P,TALL); D+=.0018*ss(.0,.0012,-dt)*(z<-.03) if (-dt[z<-.09]).mean()>0 else .0018*ss(.0,.0012,dt)*(z<-.03); td=np.abs(dt); cuc=np.maximum(cuc,np.exp(-((td-.0028)/.00055)**2)*(np.sin(tt*2*np.pi/.0034)>-.35)*(z<-.045)*(y<.078)); buio+=.5*np.exp(-(td/.0009)**2)*(z<-.045)
    # collarino imbottito a spicchi
    dc,tc=_dist(P,COLL); cl=ss(-.001,.0025,dc)*(z<.018); D+=imb*cl*(.0048*np.sin(np.pi*np.clip((y-.095)/.026,0,1))**.6-.0022*np.exp(-((np.mod(tc,.021)-.0105)/.0011)**2)); buio+=.4*np.exp(-(dc/.001)**2)*(z<.018)
    # fessura fra le alette, linguetta incassata
    fe=ss(.0118,.0098,ax)*ss(.071,.066,z)*ss(-.004,.002,z)*(y>.06); D-=.0036*fe; buio+=.50*ss(.0126,.0112,ax)*ss(.0088,.0104,ax)*ss(.071,.066,z)*(z>.0)*(y>.06); cuc=np.maximum(cuc,np.exp(-((ax-.0152)/.00055)**2)*(np.sin(z*2*np.pi/.0034)>-.35)*ss(.071,.068,z)*(z>.0)*(y>.06))
    # grinze dove la scarpa piega
    g=np.exp(-((z-.093)/.0115)**2)*ss(.040,.062,y); D-=.0011*g*np.maximum(0,np.sin((z+.0030*nz(P,60))*2*np.pi/.0062))**2; buio+=.22*g*np.maximum(0,np.sin((z+.0030*nz(P,60))*2*np.pi/.0062))**4
    D+=.00030*nz(P,900)*1.+.0007*nz(P,48); D+=.0004*cuc; return D,np.clip(cuc,0,1),np.clip(buio,0,1)
def lacci(o,passi=5):
    """Occhielli di metallo, stringhe incrociate e fiocco, appoggiati sulla tomaia."""
    from mathutils.bvhtree import BVHTree
    bv=BVHTree.FromPolygons(pts(o).tolist(),[list(f.vertices) for f in o.data.polygons]); A=[]; M=[]
    def su(x,z,h): q=bv.ray_cast(Vector((C0+float(fC(z))+x,.3,z)),Vector((0,-1,0))); return np.array(q[0])+np.array(q[1])*h,np.array(q[1])
    zz=np.linspace(.062,.008,passi)
    for z in zz:
        for s in(1,-1): c,n=su(s*.0172,z,.0002); t=np.linspace(0,2*np.pi,17); u=np.cross(n,(0,0,1.)); u/=np.linalg.norm(u); v=np.cross(n,u); M.append(tube([c+.0031*(np.cos(a)*u+np.sin(a)*v) for a in t],.00105,n=8,cap=(0,0)))
    def filo(L,r=.0021): A.append(tube(np.array(L),r,n=9,flat=.62,smooth=34))
    for i,z in enumerate(zz):
        if i==0: filo([su(-.0172,z,-.0006)[0],su(-.010,z,.0022)[0],su(0,z,.0030)[0],su(.010,z,.0022)[0],su(.0172,z,-.0006)[0]]); continue
        for s,h in((1,.0022),(-1,.0040)): z0=zz[i-1]; filo([su(-s*.0172,z0+.0005,-.0006)[0],su(-s*.012,z0*.8+z*.2,.0024)[0],su(0,(z0+z)/2,h+.0012)[0],su(s*.012,z0*.2+z*.8,.0030)[0],su(s*.0172,z,.0002)[0]])
    c,n=su(0,.0045,.0052); p=lambda x,y,z:c+np.array([x,y,z]); filo([p(-.0165,-.001,.0),p(0,.0016,.0005),p(.0165,-.001,.0)]); A.append(ell(c,(.0046,.0032,.0040),lev=3))
    for s in(1,-1):
        filo([p(0,0,0),p(s*.012,.004,.006),p(s*.026,-.004,.013),p(s*.030,-.011,.010),p(s*.018,-.006,.003),p(0,0,0)],.0019); L=[p(0,0,.001)]
        for x,z in((.008,.016),(.018,.026),(.026,.033)): q,_=su(s*x,c[2]+z,.0024); L.append(q)
        filo(L,.0018)
    return A,M
def antinfortunistica(col='#17181a',suo='#101112',filo_='#34363a',stile='lavoro',lacci_='#1b1c1e',usura=1.,k=1.):
    """stile 'lavoro': puntale, collarino, carrarmato. 'derby': la scarpa buona di trent'anni fa, suola liscia."""
    lav=stile=='lavoro'
    o=tomaia(); P=pts(o); D,cu,bu=rilievo(P,lav*1.,1. if lav else .25); setpts(o,P+nrm(o)*D[:,None]); A,M=lacci(o); T=cKDTree(pts(o)); base=lin(col); fl=lin(filo_)
    def cT(Q,N):
        i=T.query(np.stack([np.abs(Q[:,0]),Q[:,1],Q[:,2]],1))[1]; C=np.tile(base,(len(Q),1))*(1+.16*nz(Q,24)+.10*nz(Q,400))[:,None]; C=mixc(C,C*.30,bu[i]); C=mixc(C,np.tile(fl,(len(Q),1)),cu[i]*.85); pol=ss(.045,.020,Q[:,1])*(.45+.55*ss(-.1,.4,nz(Q,40))); C=mixc(C,np.tile(lin('#5a5046'),(len(Q),1)),pol*.22); us=ss(.172,.192,Q[:,2])*ss(-.05,.45,nz(Q,130))+.5*g_punta(Q); return mixc(C,C*1.9+.012,np.clip(us,0,1)*.35*usura)
    def g_punta(Q): return ss(.0,.5,nz(Q,75,4.))*ss(.13,.16,Q[:,2])*ss(.052,.066,Q[:,1])*.6
    def gT(P_,N): return np.clip(.50+.16*nz(P_,60)+.18*ss(.05,.02,P_[:,1]),.36,.85)
    so=suola(carro=1. if lav else .12); c2=lin(suo)
    def cS(Q,N): return np.tile(c2,(len(Q),1))*(1+.25*nz(Q,70))[:,None]+(lin('#4a443c')*.35)[None]*(ss(.018,.004,Q[:,1])*ss(-.2,.4,nz(Q,45)))[:,None]
    la=join(A); me=join(M)
    # maglia leggera: stessi volumi, senza le cuciture
    lo=tomaia(40,36); Pl=pts(lo); setpts(lo,Pl+nrm(lo)*(D[cKDTree(P).query(Pl)[1]])[:,None]); ls=suola(48,40,1. if lav else .12)
    for q in(o,la,me,lo):                         # il collo della scarpa resta sotto l'orlo dei pantaloni: alto quanto un polacchino basso
        Q=pts(q); Q[:,1]-=(.30 if lav else .42)*ss(.110,.065,Q[:,2])*np.maximum(0,Q[:,1]-.055); setpts(q,Q)
    for q in(o,so,la,me,lo,ls):
        if k!=1.: Q=pts(q); setpts(q,np.stack([C0+(Q[:,0]-C0)*k,Q[:,1],Q[:,2]*k],1))
    return [Piece(mirx(o),900,cT,.55,gloss=gT,lo=mirx(lo),bump=None),Piece(mirx(so),620,cS,.86,lo=mirx(ls),bump=None),Piece(mirx(la),900,lambda Q,N:np.tile(lin(lacci_),(len(Q),1))*(1+.5*np.sin(Q[:,0]*5200+Q[:,2]*5200))[:,None],.92,bump=None),Piece(mirx(me),260,lambda Q,N:np.tile(lin('#6d7074'),(len(Q),1)),.34,metal=.9,bump=None)]

def calzini(h,col='#23252a',y1=.27,off=.0035,tris=300,k=1.):
    """Calzino a coste sulla caviglia vera: fra scarpa e orlo non si vede mai il vuoto."""
    P0=h.PA[:h.nb]; k_=k; k=(P0[:,1]<y1)&(P0[:,1]>.072)&((P0[:,2]<.012)|(P0[:,1]>.105)); fs=[f for f in(h.F[i] for i in h.g['body']) if all(k[j] for j in f)]; u=np.unique(np.concatenate([np.array(f) for f in fs])); m={j:i for i,j in enumerate(u)}; o=obj(P0[u],[[m[j] for j in f] for f in fs]); lo=copy(o); sub(o,2); sub(lo,1); W=h.W[u].astype(float); T=cKDTree(P0[u]); b=lin(col)
    from sarto import corpo
    bv=corpo(h)['bv']
    for q,c_ in((o,.0006),(lo,0.)):
        P=pts(q); N=np.array([bv.find_nearest(Vector(x))[1] for x in P.tolist()]); cx=np.sign(P[:,0])*.115; a=np.arctan2(P[:,0]-cx,P[:,2]+.045); setpts(q,P+N*(off+c_*np.sin(a*58)-.0040*ss(.118,.092,P[:,1]))[:,None])
        Q=pts(q); sg=np.sign(Q[:,0]); z=np.clip(Q[:,2]/k_,Z[0]+.008,.02); w=np.maximum(fW(z)*fT(z)-.0065,.004)*k_; c=C0+fC(z)*k_; X=c+np.clip(np.abs(Q[:,0])-c,-w,w); g=ss(.128,.106,Q[:,1]); Q[:,0]=sg*(np.abs(Q[:,0])*(1-g)+X*g); Q[:,2]=Q[:,2]*(1-g)+np.maximum(Q[:,2],(Z[0]+.008)*k_)*g; setpts(q,Q)      # dentro il collo della scarpa la caviglia si stringe
        if (nrm(q)*N).sum(1).mean()<0: q.data.flip_normals()
    mod(lo,'TRIANGULATE'); bakemods(lo); p=Piece(o,tris,lambda P,N:np.tile(b,(len(P),1))*(1+.12*np.sin(np.arctan2(P[:,0]-np.sign(P[:,0])*.115,P[:,2]+.045)*58)+.10*nz(P,300))[:,None],.95,w=lambda Q:W[T.query(Q)[1]],lo=lo,bump=(420,.3)); p.fab=4; p.space='A'; p.dens=.6; return p
