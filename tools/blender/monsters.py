"""Mostrificazione: ogni nemico e' deformato dal proprio lavoro. Si applica dopo l'abbigliamento."""
from cast import *
import cast,people
def warp(P,fn):
    """Deforma tutti i pezzi insieme; colori e pesi restano quelli calcolati sulla forma originale."""
    from scipy.spatial import cKDTree
    for p in P:
        if p.kind=='hair': p.v=fn(p.v); continue
        a,b=pts(p.hi),pts(p.lo); na=nrm(p.hi); qa,qb=fn(a),fn(b); setpts(p.hi,qa); setpts(p.lo,qb); ta,tb=cKDTree(qa),cKDTree(qb)
        def wrap(p=p,a=a,b=b,na=na,ta=ta,tb=tb,c=p.color,g=p.gloss,w=p.w):
            if hasattr(c,'print'): im,uf=c.print; g2=lambda P,N:c(a[ta.query(P)[1]],N); g2.print=(im,lambda P:uf(a[ta.query(P)[1]])); p.color=g2
            elif callable(c): p.color=lambda P,N:c(a[ta.query(P)[1]],na[ta.query(P)[1]])
            if g: p.gloss=lambda P,N:g(a[ta.query(P)[1]],na[ta.query(P)[1]])
            p.w=lambda P:w(b[tb.query(P)[1]])
        wrap()
    return P
def hump(k=1.,head=1.,drop=1.):
    def f(P):
        x,y,z=P.T; g=np.exp(-((y-1.37)/.12)**2-(x/.17)**2)*ss(.03,-.08,z); t=ss(1.41,1.56,y)*(np.abs(x)<.30); Q=P.copy(); Q[:,2]+=-.10*k*g+.065*head*t; Q[:,1]+=.035*k*g-.040*drop*t; return Q
    return f
def swell(side,k,x0=.52,c=(.80,1.43,-.05)):
    """Ingrossa avambraccio e mano di un lato."""
    q=np.array(people.ARM)
    def f(P):
        a=P[:,0]*side; t=ss(x0,x0+.16,a)[:,None]; m=(P[:,1]>1.15)[:,None]; A_=np.stack([P[:,0],np.interp(np.minimum(a,.76),q[:,0],q[:,2]),np.interp(np.minimum(a,.76),q[:,0],q[:,3])],1); h_=np.maximum(0,a-.739)[:,None]*V3(side,0,0); return np.where(m,P+(P-A_)*(k-1)*t+h_*(k-1),P)
    return f
def compose(*F):
    def f(P):
        for g in F: P=g(P)
        return P
    return f
def cursed(P,veins=.5,sock=.8,pale=.45,tone=(.80,.84,.74),ink=(.30,.26,.34),extra=None):
    """Pelle malata su tutta la carne: P e' la lista di pezzi di Look.flesh()."""
    for p in P:
        if p.kind!='body' or not getattr(p,'image',None): continue
        def wrap(p=p,b=p.color):
            def f(Q,N):
                C=b(Q,N); g=C.mean(1)[:,None]; C=C*(1-pale)+(g*V3(*tone))*pale; v=1-np.abs(nz(Q,23,3.))*9; v2=1-np.abs(nz(Q,47,8.))*10; C=mixc(C,C*V3(*ink),veins*np.clip(np.maximum(v,.7*v2),0,1)*ss(-.12,.2,nz(Q,8,2.)))
                if sock: r=np.hypot((np.abs(Q[:,0])-E_[0])/1.25,Q[:,1]-E_[1]+.002); C=mixc(C,C*V3(.13,.09,.10),sock*np.exp(-(r/.0175)**4)*(Q[:,2]>E_[2]-.035))
                return extra(Q,N,C) if extra else C
            p.color=f
        wrap()
    return P
E_=[.032,1.62,.09]
def eyes_at(L): global E_; E_=L.e
def scales(L,bv,R,r=.0115,cols=('#c8a12c','#a8231f','#d8d2c0','#2f6b4f'),seed=0,w=None):
    """Bollini cresciuti come squame: dischi inclinati lungo la pelle."""
    rs=np.random.RandomState(seed); H_=[];O=[];C=[];K=[]; al=np.linspace(0,2*np.pi,15)[:-1]
    for p,n in R:
        k=r*rs.uniform(.7,1.25); u=np.cross(n,(0,1,.13)); u/=np.linalg.norm(u)+1e-9; v=np.cross(n,u); n2=n+v*rs.uniform(-.45,-.05)+u*rs.uniform(-.2,.2); n2/=np.linalg.norm(n2); u=np.cross(n2,(0,1,.13)); u/=np.linalg.norm(u); v=np.cross(n2,u); c=p+n*(.0025+.25*k)
        rg=lambda q,d,m: [c+(u*math.cos(a)+v*math.sin(a))*k*q+n2*d for a in np.linspace(0,2*np.pi,m+1)[:-1]]
        A_=[p for q,d in((1,-.0010),(.99,.0004),(.93,.0006),(.60,.0006)) for p in rg(q,d,14)]+[c+n2*.0006]; F=[[14*j+i,14*j+(i+1)%14,14*j+14+(i+1)%14,14*j+14+i] for j in range(3) for i in range(14)]+[[42+i,42+(i+1)%14,56] for i in range(14)]; H_.append(obj(np.array(A_),F)); O.append(obj(np.array(rg(1.06,.0010,6)),[[0,1,2,3,4,5]])); C.append(c); K.append((k,lin(cols[rs.randint(len(cols))])*rs.uniform(.35,.75)*np.array((1,.94,.82))))
    from scipy.spatial import cKDTree
    t=cKDTree(C); k_=np.array([k for k,_ in K]); c_=np.array([c for _,c in K])
    def f(P,N): d,i=t.query(P); q=d/k_[i]; return mixc(mixc(c_[i],lin('#cfc4a6'),(np.abs(q-.78)<.10)*.9),lin('#cfc4a6'),(q<.25)*.9)*(1+.25*nz(P,90))[:,None]
    q=Piece(join(H_),1,f,.45,lo=join(O),dens=1.4,bump=None,w=w or w_head); q.noao=True; return q
def wires(L,r=.0032,h='#8d9290',tris=900,w=w_head,metal=.85,rough=.38,sm=10,n=5): return Piece(join([tube(q,r,n=n,smooth=sm if len(q)>2 else 0) for q in L]),tris,lambda P,N:mixc(np.tile(lin(h),(len(P),1)),lin('#5a2e16'),.75*ss(.05,.35,nz(P,22))),rough,metal=metal,w=w,bump=None)
def rust(h,k=.7): return lambda P,N:mixc(np.tile(lin(h),(len(P),1)),lin('#4a2413'),k*ss(.02,.34,nz(P,20)+.3*nz(P,70)))
def move(p,R,c,to,sc=1.,w='spine_03'):
    """Rototrasla un pezzo gia' fatto (arti in piu')."""
    for o in(p.hi,p.lo): setpts(o,((pts(o)-c)*sc)@R.T+to)
    c0=p.color; p.w=w_bone(w) if isinstance(w,str) else w; return p
def rotz(d): a=math.radians(d); return np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
def roty(d): a=math.radians(d); return np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
def rotx(d): a=math.radians(d); return np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
def limb(L,side,x0,tint,lo=420):
    p=L.h.part(lambda P,W:(P[:,0]*side>x0)&(P[:,1]>1.2),lev=2,lo_tris=lo,dens=.8,rough=.5,bump=(900,.06)); return p
# ---------------------------------------------------------------- i mostri
def m_scaffalista(v=0):
    """IL RESPONSABILE: porta ancora il carico, le lame gli sono spuntate dal braccio, il sorriso e' disegnato sul nastro."""
    P=scaffalista(v); L=LAST[0]; eyes_at(L); e=L.e; T0=tree(headmesh(L)); w3=w_bone('spine_03')
    def bar(Q,N,C):                              # codice a barre tatuato di traverso agli occhi
        k=np.floor((Q[:,0]+.2)*620); b=(np.sin(k*12.9898)*43758.5453)%1; return mixc(C,C*V3(.09,.08,.10),((b>.46)&(np.abs(Q[:,1]-e[1]-.004)<.026)&(np.abs(Q[:,0])<.066)&(Q[:,2]>.02))*.82)
    cursed(P,.35,.55,.5,extra=bar)
    # nastro sulla bocca col sorriso a pennarello
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(700,300),'#a57e45'); g=ImageDraw.Draw(im); g.arc((60,-250,640,230),18,162,'#160f0b',26); [g.line((x,150+0*x,x+rn,265-.0012*(x-350)**2),fill='#160f0b',width=9) for x,rn in((200,4),(275,-3),(350,2),(425,-4),(500,3))]; g.arc((90,-150,610,140),25,155,'#160f0b',14); im=(np.asarray(im,float)/255)**2.2
    my=L.h.nose[1]-.040; o,_=patch(T0,(0,my,0),(0,0,-1),.054,.0235,.004,.001,n=40,round_=.03); q=pts(o); U=np.stack([(q[:,0]+.054)/.108,(my+.0235-q[:,1])/.047],1); P.append(Piece(o,240,painter(q,np.clip(U,0,1),im,lambda P,N:np.ones((len(P),3))*.8),.30,w=w_head,bump=(260,.12),dens=2.4,lo=patch(T0,(0,my,0),(0,0,-1),.054,.0235,.0055,.001,n=9,round_=.03)[0]))
    # torre di scatoloni fusa alla schiena
    ims=textimg(512,512,'#8d6c43',[('ETERNA',256,120,96,'#5a1512'),('RESPONSABILITÀ',256,260,48,'#2a1d12'),('NON FERMARSI',256,400,54,'#2a1d12')]); bx=[]; D=[((0,1.17,-.285),(.200,.125,.125),(4,3,-4)),((.02,1.42,-.300),(.165,.115,.120),(-3,-6,5)),((-.035,1.655,-.290),(.185,.105,.115),(5,10,-8)),((.03,1.865,-.285),(.120,.088,.100),(-4,-14,9))]
    if v: D=[((0,1.20,-.300),(.175,.155,.140),(4,-3,3)),((-.03,1.485,-.300),(.200,.115,.130),(-3,6,-6)),((.06,1.700,-.280),(.130,.090,.105),(3,-12,8))]
    for c,h_,r_ in D: bx.append(rbox(c,h_,.008,r_,2))
    B_=join(bx); displace(B_,lambda P:.005*nz(P,11)-.004*np.maximum(0,nz(P,24)))
    def box(Q,N):
        d=np.stack([np.abs((Q-V3(*c))/V3(*h_)).max(1) for c,h_,_ in D],1); i=d.argmin(1); c=np.array([a for a,_,_ in D])[i]; h_=np.array([b for _,b,_ in D])[i]; u=(Q-c)/h_; fb=np.abs(N[:,2])>.6; a=np.where(fb,-np.sign(N[:,2])*-u[:,0],-u[:,2]*np.sign(N[:,0])); C=ims[np.clip((.5-.5*u[:,1])*511,0,511).astype(int),np.clip((.5+.5*a)*511,0,511).astype(int)]; C=np.where((np.abs(N[:,1])>.6)[:,None],lin('#8d6c43'),C); C=mixc(C,lin('#b59a5c'),(np.abs(u[:,0])<.13)*(np.abs(N[:,0])<.6)*.75); C=mixc(C,lin('#3a2413'),.6*ss(.08,.35,nz(Q,9,3.))); return C*(1+.2*nz(Q,34))[:,None]
    P.append(Piece(B_,900,box,.9,w=w3,bump=(240,.2)))
    sk=[tube([(s*.10,1.50,-.16),(s*.17,1.47-.05*k,-.10),(s*(.20-.02*k),1.32-.09*k,-.03),(s*.16,1.20-.09*k,.06)],[.020,.014,.010,.003],n=8,smooth=14) for s in(1,-1) for k in(0,1)]; P.append(Piece(join(sk),420,lambda Q,N:mixc(np.tile(lin('#6d4b3a'),(len(Q),1)),lin('#8d6c43'),ss(-.2,.3,nz(Q,26))),.7,w=w3,bump=(300,.3)))
    # lame segmentate che escono dall'avambraccio destro
    q=np.array(people.ARM); bl=[]
    for k,(x,ln,an) in enumerate(((.50,.13,30),(.555,.20,24),(.610,.26,17),(.665,.21,10),(.700,.13,4))):
        a=math.radians(an); d=V3(-math.cos(a)*.55,math.sin(a)*.4+.18,-.80); d/=np.linalg.norm(d); c=V3(-x,float(np.interp(x,q[:,0],q[:,2]))+.012,float(np.interp(x,q[:,0],q[:,3]))-.028); u=np.cross(d,(0,1,0)); u/=np.linalg.norm(u); up=np.cross(u,d); R_=[]
        for t in np.linspace(0,1,9): w_=.017*(1-.25*t); tip=ln*t; lft=.018*max(0,(t-.86)/.14); R_.append(np.array([c+d*tip+up*w_-up*lft*1.7,c+d*tip+u*.0026,c+d*tip-up*w_,c+d*tip-u*.0026]))
        bl.append(loft(R_,(1,1)))
    b_=join(bl); P.append(Piece(b_,300,lambda Q,N:mixc(np.tile(lin('#a9adab'),(len(Q),1)),lin('#5a1410'),.8*ss(.02,.25,nz(Q,24)))*(1-.45*(np.sin(Q[:,2]*330+Q[:,0]*160)>.86))[:,None],.28,metal=.75,w=lambda Q:np.tile(w_bone('lowerarm_r')(Q[:1]),(len(Q),1)),bump=None))
    return warp(P,compose(swell(1,1.45,.42),swell(-1,1.12),hump(.55,.95,.9)))
def m_cassiera():
    """LA CASSA: il cassetto le si apre nel ventre, l'occhio e' uno scanner, il sorriso lo tirano i fili della cuffia."""
    P=cassiera(); L=LAST[0]; eyes_at(L); e=L.e; ny=L.h.nose[1]; cursed(P,.4,.75,.45); T=L.sw.tree; near=L.near; bel=lambda Q:np.tile(.6*w_bone('spine_02')(Q[:1])+.4*w_bone('spine_01')(Q[:1]),(len(Q),1)); zf=front(T,0,1.08,0)
    # scanner nell'orbita destra
    c=V3(-e[0],e[1],e[2]); P.append(Piece(join([tube([c+V3(0,0,-.004),c+V3(0,0,.026)],.0190,n=20),tube([c+V3(0,0,.022),c+V3(0,0,.032)],[.0225,.0205],n=20),tube([c+V3(-.012,.004,.012),(-L.hw-.004,e[1]+.012,.055),(-L.hw-.020,L.ey-.012,L.hz)],.0045,n=6,smooth=12)]),420,rust('#1a1b1e',.25),.35,w=w_head,bump=None)); P.append(Piece(ell(c+V3(0,0,.029),(.0155,.0155,.006)),140,lambda Q,N:mixc(np.tile(lin('#ff2a14'),(len(Q),1)),lin('#ffd0a0'),(np.abs(Q[:,1]-c[1])<.0022)*1.),.15,w=w_head,bump=None,kind='eyes'))
    # fili che tirano la bocca
    fl=[]; hk=[]
    for s in(1,-1): m_=V3(s*.027,ny-.036,surfz(L,s*.027,ny-.036)); fl+=[tube([m_+V3(0,0,.002),m_+V3(s*.018,.013,-.002),V3(s*(L.hw-.004),ny+.004,.050),V3(s*(L.hw+.020),L.ey-.03,L.hz+.004)],.0012,n=5,smooth=12),tube([m_+V3(s*.004,.003,-.016),m_+V3(s*.017,.010,-.012),V3(s*(L.hw+.004),ny+.018,.045),V3(s*(L.hw+.020),L.ey-.016,L.hz+.004)],.0012,n=5,smooth=12)]; hk.append(tube([m_+V3(s*.006*math.cos(a)-s*.002,.006*math.sin(a),.0015) for a in np.linspace(-2.6,2.0,9)],.0014,n=5))
    P.append(Piece(join(fl+hk),420,flat('#b9b4a4'),.3,metal=.7,w=w_head,bump=None))
    # registratore nel ventre: cornice, cassetto, monete come denti
    w_=.118; y=1.045; fr=[rbox((0,y+.062,zf+.004),(w_+.012,.014,.040),.006),rbox((0,y-.055,zf+.004),(w_+.012,.012,.040),.006)]+[rbox((s*(w_+.004),y+.004,zf+.004),(.012,.066,.040),.006) for s in(1,-1)]; dr=[rbox((0,y-.040,zf+.085),(w_-.010,.005,.088),.002)]+[rbox((s*(w_-.012),y-.020,zf+.085),(.004,.024,.088),.002) for s in(1,-1)]+[rbox((0,y-.018,zf+.172),(w_-.008,.030,.006),.003)]+[rbox((x,y-.024,zf+.085),(.0022,.018,.084),.001) for x in(-.052,0,.052)]
    P.append(Piece(join(fr+dr),1100,rust('#33363b',.5),.42,metal=.45,w=bel,bump=(300,.08))); mw=rbox((0,y+.004,zf-.006),(w_,.055,.028),.004); P.append(Piece(mw,60,lambda Q,N:mixc(np.tile(lin('#3a0a0a'),(len(Q),1)),lin('#0a0303'),ss(-.2,.2,nz(Q,40))),.25,w=bel,bump=None))
    rs=np.random.RandomState(2); co=[]
    for up,yy,z in((1,y+.045,zf+.040),(0,y-.030,zf+.166)):
        for x in np.linspace(-.096,.096,11): r_=.0115*rs.uniform(.8,1.25); co.append(tube([(x,yy+(-.004 if up else .020)+rs.uniform(-.004,.004),z-.0018),(x+rs.uniform(-.003,.003),yy+(-.004 if up else .020),z+.0018)],r_,n=12,up=(0,1,0)))
    for _ in range(26): p0=V3(rs.uniform(-.095,.095),y-.033+rs.uniform(0,.010),zf+rs.uniform(.03,.155)); d=V3(*rs.normal(0,.3,2),0); d=V3(d[0],1,d[1]); d/=np.linalg.norm(d); co.append(tube([p0-d*.0016,p0+d*.0016],.0105,n=10,up=(0,0,1)))
    P.append(Piece(join(co),1000,rust('#a98a42',.35),.3,metal=.9,w=bel,bump=None))
    # lingua di scontrino che esce dal cassetto
    I=[]; 
    for k in range(24): I+=[('TOTALE  0,00',150,30+k*40,28,'#45414c')]
    im=textimg(300,960,'#d3cdbd',I); t=np.linspace(0,1,40); pa=np.stack([-.05+.02*np.sin(t*5),np.interp(t,[0,.12,.2,1],[y-.02,y+.02,y+.005,.50]),np.interp(t,[0,.12,.2,.5,1],[zf+.12,zf+.18,zf+.205,zf+.200,zf+.13])+.01*np.sin(t*17)],1); R_=[p_+np.stack([np.linspace(-.026,.026,4),np.zeros(4),np.zeros(4)],1) for p_ in pa]; P.append(Piece(solid(sub(loft(R_,(0,0),closed=False),1),.0013,0.,0),240,painter(np.concatenate(R_),np.array([(j/3,q) for q in t for j in range(4)]),im,None),.7,w=bel,bump=None,dens=1.3)); loosen(P[-1],1.0,.50,.14)
    # tasti sull'avambraccio sinistro
    q=np.array(people.ARM); ky=[]
    for x in np.arange(.50,.71,.024):
        for a in(-.75,-.25,.25,.75): r_=float(np.interp(x,q[:,0],q[:,4]))+.013; cc=V3(x,float(np.interp(x,q[:,0],q[:,2]))+r_*math.cos(a),float(np.interp(x,q[:,0],q[:,3]))+r_*math.sin(a)); ky.append(rbox(cc,(.0092,.006,.0085),.0025,(math.degrees(a),0,0),2))
    P.append(Piece(join(ky),900,lambda Q,N:mixc(np.tile(lin('#b9b3a2'),(len(Q),1)),lin('#7d1614'),(np.abs(Q[:,0]-.692)<.012)*1.)*(1+.3*nz(Q,60))[:,None],.5,w=lambda Q:np.tile(w_bone('lowerarm_l')(Q[:1]),(len(Q),1)),bump=None))
    return warp(P,compose(swell(1,1.30,.42),hump(.25,.7,.7)))
def m_ornella():
    """IL MESE: quattro braccia di manichino per applaudirsi da sola, la cornice come aureola, il sorriso in foto elastica."""
    P=ornella(); L=LAST[0]; eyes_at(L); cursed(P,.45,.7,.5,(.90,.90,.86)); w3=w_bone('spine_03'); T0=tree(headmesh(L)); my=L.h.nose[1]-.040
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(700,440),'#d9ad92'); g=ImageDraw.Draw(im); g.ellipse((60,60,640,400),fill='#8c1420'); g.ellipse((100,110,600,350),fill='#1a0506'); [g.rounded_rectangle((118+k*47,(118+.0010*(118+k*47-330)**2),160+k*47,232),9,fill='#e9e2cc') for k in range(10)]; [g.rounded_rectangle((140+k*47,238,180+k*47,330-.0011*(160+k*47-350)**2),9,fill='#dcd4ba') for k in range(9)]; g.polygon([(0,0),(700,0),(700,70),(350,150),(0,70)],fill='#d9ad92'); g.rectangle((0,0,699,439),outline='#e8e4d8',width=16); im=(np.asarray(im,float)/255)**2.2
    o,_=patch(T0,(0,my-.002,0),(0,0,-1),.050,.031,.0065,.002,n=44,round_=.03); q=pts(o); U=np.stack([(q[:,0]+.050)/.100,(my+.029-q[:,1])/.062],1); P.append(Piece(o,200,painter(q,np.clip(U,0,1),im,lambda P,N:np.ones((len(P),3))*.8),.12,w=w_head,bump=None,dens=2.6,lo=patch(T0,(0,my-.002,0),(0,0,-1),.050,.031,.008,.002,n=8,round_=.03)[0])); el=[tube([(s*.049,my+k*.018,surfz(L,s*.049,my+k*.018)+.007),(s*(L.hw+.004),my+.030+k*.008,.035),(s*(L.hw+.016),L.ey-.010,L.hz-.02)],.0014,n=5,smooth=10) for s in(1,-1) for k in(1,-1)]; P.append(Piece(join(el),160,flat('#141214'),.7,w=w_head,bump=None))
    # aureola: cornice dorata con chiodi e le foto dei mesi
    c=V3(0,L.ey+.055,-.135); a=np.linspace(0,2*np.pi,49); fr=[tube([c+V3(r_*math.cos(t),r_*math.sin(t),0) for t in a],k,n=8) for r_,k in((.235,.012),(.212,.0065))]+[tube([c+V3(.245*math.cos(t),.245*math.sin(t),0),c+V3((.40 if i%2 else .33)*math.cos(t),(.40 if i%2 else .33)*math.sin(t),-.01)],[.0085,.0008],n=6) for i,t in enumerate(np.linspace(-.35,np.pi+.35,17))]; P.append(Piece(join(fr),1500,rust('#a98a42',.45),.3,metal=.9,w=w_head,bump=None))
    ph=[];PP=[];UU=[]; pim=Image.new('RGB',(200,250),'#bfb497'); g=ImageDraw.Draw(pim); g.rectangle((12,12,188,238),fill='#6f7d80'); g.ellipse((60,40,140,150),fill='#c79f86'); g.pieslice((40,150,160,300),180,360,fill='#7d1614'); g.arc((78,85,122,130),15,165,'#3a0a0a',7); g.polygon([(55,95),(60,40),(100,25),(140,40),(145,95),(128,60),(72,60)],fill='#a9854a'); pim=(np.asarray(pim,float)/255)**2.2
    for i,t in enumerate(np.linspace(.05,np.pi-.05,9)): d=V3(math.cos(t),math.sin(t),0); u=V3(-d[1],d[0],0); cc=c+d*.262+V3(0,0,.016); R_=[cc+d*k*.034+np.stack([-u*q_*.026 for q_ in(-1,0,1)]) for k in(-1,0,1)]; ph.append(solid(sub(loft(R_,(0,0),closed=False),0),.003,0.,0)); PP.append(np.concatenate(R_)); UU+=[((j)/2,1-i_/2) for i_ in range(3) for j in range(3)]
    def pf(Q,N): i=np.argmin(np.stack([np.linalg.norm(Q-p.mean(0),axis=1) for p in PP]),0); t=np.linspace(.05,np.pi-.05,9)[i]; cc=np.array([p.mean(0) for p in PP])[i]; d=np.stack([np.cos(t),np.sin(t)],1); r_=(Q-cc)[:,:2]; v_=.5-(r_*d).sum(1)/.068; u_=.5+(r_[:,0]*d[:,1]-r_[:,1]*d[:,0])/.052; return pim[np.clip(v_*249,0,249).astype(int),np.clip(u_*199,0,199).astype(int)]
    ps=sub(join(ph),0); mod(ps,'SUBSURF',levels=5,render_levels=5,subdivision_type='SIMPLE'); bakemods(ps); P.append(Piece(ps,110,pf,.25,w=w_head,bump=None,dens=2.))
    # braccia di manichino
    q=np.array(people.ARM)
    for s in(1,-1):
        for sh_y,out,up,fl,yaw in((1.40,.115,50,46,-8),(1.27,.120,8,58,-22)):
            p=limb(L,s,.215,None,620); p.image=None; sd=V3(s*.215,1.436,-.060); eb=V3(s*.466,1.441,-.07)
            for o in(p.hi,p.lo):
                Q=pts(o); t=ss(.445,.490,Q[:,0]*s)[:,None]; B2=(Q-eb)@rotz(s*fl).T+eb; Q=Q*(1-t)+B2*t; Q=(Q-sd)@(roty(s*-yaw)@rotz(s*up)).T*1.04+V3(s*out,sh_y,-.150); setpts(o,Q)
            p.color=lambda Q,N:mixc(np.tile(lin('#c9bfa8'),(len(Q),1)),lin('#3a2a20'),.85*np.clip(1-np.abs(nz(Q,13,5.))*16,0,1)+.35*ss(.1,.4,nz(Q,7))); p.gloss=None; p.rough=.28; p.w=w3; P.append(p); P.append(Piece(ell(V3(s*out,sh_y,-.150),(.052,.052,.045)),160,rust('#a98a42',.4),.3,metal=.9,w=w3,bump=None))
    return warp(P,compose(swell(1,1.22),swell(-1,1.22)))
def m_direttore():
    """IL CONTRATTO: l'orologio fermo alle 19:55 e' il suo cuore, i dipendenti che ha assorbito gli si aggrappano ancora al cappotto."""
    P=direttore(); L=LAST[0]; eyes_at(L); cursed(P,.75,.95,.55,(.82,.82,.74),(.42,.10,.10)); w3=w_bone('spine_03'); T=tree(*[p.hi for p in P if p.kind=='body' and p.tris>=1000 and getattr(p,'image',None) is None])
    bel=lambda Q:np.tile(.5*w_bone('spine_02')(Q[:1])+.5*w_bone('spine_01')(Q[:1]),(len(Q),1)); cy=1.075; z=max(front(T,x,cy,0) for x in(-.05,0,.05))+.004; k=.118
    im=Image_clock(); o=sub(tube([(0,cy,z-.05),(0,cy,z)],k-.006,n=40,up=(0,1,0)),0); mod(o,'SUBSURF',levels=4,render_levels=4,subdivision_type='SIMPLE'); bakemods(o); P.append(Piece(o,120,lambda Q,N:im[np.clip((.5-(Q[:,1]-cy)/(2*k))*799,0,799).astype(int),np.clip((.5+Q[:,0]/(2*k))*799,0,799).astype(int)],.35,w=bel,bump=None,dens=2.2,kind='body')); hd=[tube([(0,cy,z+.008),(math.sin(a)*l,cy+math.cos(a)*l,z+.008)],[.0050,.0026],n=6,flat=.4,up=(0,0,1)) for a,l in((math.radians(237.5),.056),(math.radians(330),.090))]
    P.append(Piece(join(hd+[ell((0,cy,z+.009),(.010,.010,.005),lev=2)]),160,flat('#120c0a'),.4,metal=.5,w=bel,bump=None)); rg=tube([(k*math.cos(a),cy+k*math.sin(a),z) for a in np.linspace(0,2*np.pi,49)],.0135,n=10); P.append(Piece(rg,700,rust('#a98a42',.4),.28,metal=.9,w=bel,bump=None))
    rs=np.random.RandomState(5); vn=[]
    for a in np.linspace(0,2*np.pi,15)[:-1]:
        pt=[]; aa=a
        for t in np.linspace(0,1,7): r_=k+.01+t*rs.uniform(.07,.10); aa+=rs.uniform(-.14,.14); x,y=r_*math.cos(aa),cy+r_*math.sin(aa); pt.append((x,y,front(T,x,y,.001)))
        vn.append(tube(pt,np.linspace(.0085,.0015,7),n=6,smooth=14))
    P.append(Piece(join(vn),1000,lambda Q,N:mixc(np.tile(lin('#4a0d10'),(len(Q),1)),lin('#8a4a42'),ss(-.1,.4,nz(Q,40))),.3,w=bel,bump=None))
    # mani dei dipendenti assorbiti: polsino rosso, pugno stretto sul cappotto
    H_=[((.150,1.300),1,205,62),((-.165,1.235),1,-30,60),((.205,1.120),1,160,66),((-.190,1.030),1,20,64),((.170,.900),1,120,70),((-.145,.820),1,60,66),((.120,1.330),-1,-60,62),((-.130,1.200),-1,215,62),((.060,1.020),-1,100,66),((-.090,.870),-1,75,66)]; q=np.array(people.ARM); c=[float(np.interp(.70,q[:,0],q[:,j])) for j in(2,3,4)]
    for (x,y),sg,ang,tl in H_:
        zz=front(T,x,y,.0,sg); ce=V3(.700,c[0],c[1]); p=limb(L,1,.655,None,380); p.image=None; cf=Piece(tube([(.640,c[0],c[1]),(.700,c[0],c[1]),(.712,c[0],c[1])],[c[2]+.016,c[2]+.013,c[2]+.009],n=18,smooth=8),130,fabric('#8c1a1b',.4,14),.9)
        R=rotz(ang)@roty(-tl*.55*1.); R=(R if sg>0 else roty(180)@R); to=V3(x,y,zz+sg*.012); p.color=lambda Q,N:mixc(np.tile(lin('#9a9182'),(len(Q),1)),lin('#3a3038'),.7*np.clip(1-np.abs(nz(Q,30,4.))*10,0,1)+.3*ss(0,.4,nz(Q,16))); p.rough=.55
        W_=L.near if y>1.0 else near_skirt(L,.62,1.02)
        for r_ in(p,cf): move(r_,R,ce,to,1.0,(lambda Q,f=W_,t=to:np.tile(f(t[None]),(len(Q),1)))); P.append(r_)
    # palco di corna: tubi di carrello e badge dei licenziati
    an=[];bd=[]; bt=[]
    for s in(1,-1):
        A_=[V3(s*.058,L.top-.045,.018),V3(s*.110,L.top+.050,-.005),V3(s*.215,L.top+.110,-.030),V3(s*.300,L.top+.215,-.020),V3(s*.285,L.top+.330,.020)]; an.append(tube(A_,[.017,.015,.013,.011,.004],n=9,smooth=22))
        for b,d,l in((1,V3(s*.10,.95,.35),.150),(2,V3(s*.25,1,.30),.165),(2,V3(s*.9,-.05,.45),.135),(3,V3(s*.95,.35,.25),.120)): d=d/np.linalg.norm(d); an.append(tube([A_[b],A_[b]+d*l*.55+V3(0,.012,0),A_[b]+d*l+V3(0,.030,0)],[.0115,.009,.0025],n=8,smooth=8))
        for i,(b,ln) in enumerate(((1,.10),(2,.13),(2,.07),(3,.15),(3,.09))): p0=A_[b]+V3(s*(.045*(i%2)+.012*i),-.004,.012*(i%3)); bt.append(tube([p0,p0-V3(0,ln,0)],.0016,n=4)); bd.append(rbox(p0-V3(0,ln+.026,0),(.018,.026,.0014),.001,(0,rs.uniform(-40,40),rs.uniform(-8,8)),1))
    P.append(Piece(join(an),1500,rust('#9a9f9c',.8),.36,metal=.85,w=w_head,bump=None)); P.append(Piece(join(bt),160,flat('#1c1b1d'),.8,w=w_head,bump=None)); P.append(Piece(join(bd),240,lambda Q,N:mixc(np.tile(lin('#cfc8b4'),(len(Q),1)),lin('#7d1614'),(np.sin(Q[:,1]*190)>.55)*1.),.4,w=w_head,bump=None))
    return warp(P,compose(swell(-1,1.42),swell(1,1.30),hump(.8,.9,.6)))
def Image_clock():
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(800,800),'#cfc4a4'); g=ImageDraw.Draw(im); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',84)
    for i in range(60): a=i/60*2*math.pi; r_=330 if i%5 else 310; g.line((400+r_*math.sin(a),400-r_*math.cos(a),400+362*math.sin(a),400-362*math.cos(a)),fill='#1b1210',width=6 if i%5 else 14)
    for i in range(1,13): a=i/12*2*math.pi; g.text((400+252*math.sin(a),400-252*math.cos(a)),str(i),font=F,fill='#1b1210',anchor='mm')
    g.text((400,520),'ETERNA',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',46),fill='#7d1614',anchor='mm'); g.pieslice((60,60,740,740),240,270,fill=None,outline='#7d1614',width=8); return (np.asarray(im,float)/255)**2.2
LAST=[None]
_init=Look.__init__
def _spy(s,*a,**k): _init(s,*a,**k); LAST[0]=s; s.near2=s.near
Look.__init__=_spy
MON=dict(scaffalista=m_scaffalista,scaffalista2=lambda:m_scaffalista(1),cassiera=m_cassiera,ornella=m_ornella,direttore=m_direttore)
