"""I boss dai fogli di riferimento: volto e capelli da tre viste, capi tagliati sulla foto di fronte e di dietro, oggetti modellati a parte."""
from anziani import *
from scipy.ndimage import binary_closing
CC=lambda n:os.path.join(os.environ.get('CLOTH_CACHE','/tmp'),n)
# ---------------------------------------------------------------- volto
def testa_px(h,P):
    """Punti della testa in posa -> pixel di ogni vista del foglio del volto."""
    M=h.M[BN.index('Head')]; return face.pixels(h.info,np.linalg.solve(M[:,:3],(np.asarray(P,float)-M[:,3]).T).T)
def attaccatura(h,poly,dim=(1344,756)):
    """Distanza in metri dall'attaccatura disegnata sul profilo (>0 nei capelli), uguale sui due lati."""
    from PIL import Image,ImageDraw
    im=Image.new('L',dim); ImageDraw.Draw(im).polygon(poly,fill=255); m=np.asarray(im)>0; d=gaussian_filter(distance_transform_edt(m)-distance_transform_edt(~m),2.); vi=[str(k) for k in np.load(h.fnpz,allow_pickle=True)['viste']].index('p'); a=testa_px(h,V3(0,1.60,0)[None])[vi]; b=testa_px(h,V3(0,1.70,0)[None])[vi]; k=.10/np.linalg.norm(a-b)
    def f(P):
        P=np.asarray(P,float); q=testa_px(h,P)[vi]; q2=testa_px(h,P*V3(-1,1,1))[vi]; q=(q+q2)/2; return map_coordinates(d,[q[:,1],q[:,0]],order=1,mode='nearest')*k+.0012*np.sin(P[:,0]*190+P[:,2]*110)
    return f
def massa(L,m,t,img,tris=1900,dens=2.3,rilievo=.0014):
    """Massa dei capelli tagliata pulita sull'attaccatura e assottigliata a zero sul bordo: niente scalino, la pelle della foto continua sotto."""
    h=L.h; mb=m(h.P[:h.nb]); W=h.W[:h.nb,BN.index('Head')]+.6*h.W[:h.nb,BN.index('neck_01')]>.4; M=lambda P:m(tT(P))
    from scipy.spatial import cKDTree
    tT=lambda P:P                                # la testa e' uguale nelle due pose, salvo un'isometria dell'osso: vedi sotto
    A,B_=h.PA[:h.nb],h.P[:h.nb]; k=h.W[:h.nb,BN.index('Head')]>.9; X=np.linalg.lstsq(np.c_[A[k],np.ones(k.sum())],B_[k],rcond=None)[0]; tT=lambda P:np.c_[P,np.ones(len(P))]@X
    p=h.part(lambda P,_:(mb>-.020)&W&(np.abs(P[:,0])<L.hw+.006),lev=3,lo_tris=tris,dens=dens,rough=.80,bump=None,color=lambda P,N:np.repeat((.70+.30*ss(.0,.030,M(P)))[:,None],3,1)); apri(p.hi,lambda P:M(P)-.0015,.0035); isola(p.hi); P=pts(p.hi); N=nrm(p.hi); c=P-V3(0,L.ey+.01,L.hz); N=np.where(((N*c).sum(1)<0)[:,None],-N,N)
    d,i=cKDTree(A).query(P,k=5); w=1/(d+2e-3)**2; tt=(t[i]*w).sum(1)/w.sum(1); g=M(P); tt=tt*ss(-.001,.026,g)**.8; b_=copy(p.hi); setpts(b_,P+N*(tt*.85)[:,None]); mod(b_,'SMOOTH',iterations=6,factor=.5); bakemods(b_); p.base=bvh_of(b_); bpy.data.objects.remove(b_)
    r=np.array([mnoise.noise(Vector((q*V3(70,26,26)).tolist())) for q in P]); setpts(p.hi,P+N*(tt+rilievo*r*np.clip(tt/.010,0,1)+.0005)[:,None]); mod(p.hi,'SMOOTH',iterations=2,factor=.4); bakemods(p.hi)
    lo=copy(p.hi); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*tris/len(lo.data.polygons))); bakemods(lo); p.lo=lo; p.image=img; return p
@functools.lru_cache(None)
def tinta_occhio(c):
    """Colore medio dell'iride nella tessitura: la tinta voluta si ottiene per rapporto."""
    from PIL import Image
    f=lambda c:np.asarray(Image.open(EYE(c)).convert('RGB'),float)/255; m=np.abs(f('brown')-f('bluegreen')).max(2)>.06; return (f(c)[m]**2.2).mean(0)   # l'iride e' dove le due tinte differiscono
def testa(nome,skin,eye,seed,poly,patch,iride='#6b6a62',tmax=.034,scuro=1.,chioma=None,**k):
    """Testa di un boss: forma, pelle e massa dei capelli tutte dalla foto (senza fascetta, vedi fascetta.py)."""
    npz=RF+nome+'_volto.npz'; img=RF+nome+'_capelli.jpg'; d=dict(size=.98,collo=.020,grip=(1.,.55),moles=0); d.update(k); L=Look(skin,eye,seed=seed,photo=npz,sex=skin[2],race=skin[1],**d); eyes_at(L); h=L.h; h.fnpz=npz; m=attaccatura(h,poly); L.att=m; L.z0=h.eye[2]-.065
    if os.environ.get('SENZA_TESTA'): L.photo(); L.cap=None; return L     # prove veloci dei soli vestiti
    h.skinf=face.photoskin(h,npz,img,h.skinf,CC(f'pelle_{nome}.png'),scalp=lambda P:m(P)-.018,patch=patch,grigi=True); L.photo(); *k_,et=L._skin; r=lambda P:ss(.0070,.0056,np.hypot(np.abs(P[:,0])-L.e[0],P[:,1]-L.e[1]))[:,None]; ti=np.clip(lin(iride)/tinta_occhio(eye),.12,3.); L._skin=(*k_,lambda P,N:et(P,N)*(1-r(P))+ti*r(P))
    im=CC(f'capelli_{nome}.png'); t=np.minimum(face.capelli(h,npz,img,0,m,im,patch),tmax)
    from PIL import Image
    q=np.asarray(Image.open(im),float)/255; l=q.mean(2,keepdims=True); ros=ss(.05,.13,q[...,0]-q[...,2])[...,None]; q=q*(1-ros)+ros*np.minimum(l,.20+.35*l)*V3(1.04,.99,.95); q=q if chioma is None else np.array([int(chioma[a:a+2],16)/255 for a in(1,3,5)])*(.45+.55*np.clip(l/np.maximum(gaussian_filter(l,(40,40,0)),.05),0,2.4)**1.6); Image.fromarray(np.clip(q*scuro*255,0,255).astype(np.uint8)).save(im)   # pelle finita nel ritaglio dei capelli: torna capello, piu' scura e senza rosa
    L.cap=massa(L,m,t,im); L.P.append(L.cap); L.z0=h.eye[2]-.065; return L
def indietro(L,giu=.5):
    """Verso dei capelli tirati indietro: cima verso la nuca, lati e nuca che scendono."""
    c=V3(0,L.ey+.035,L.hz)
    def f(p,n): s_=ss(L.top-.040,L.top-.100,p[1]); b=ss(L.hz-.01,L.hz-.07,p[2]); return V3(.10*np.sign(p[0])*(1-s_),-.10-giu*s_-1.6*b*s_-.5*b,-1.*(1-.75*b*s_))
    return f
def ciocca(L,n,m,flow,ln,col,seed,**k):
    if L.cap is None: return
    d=dict(width=.0065,lift=.06,seg=5,curl=.0,grav=.08,off=(.0002,.0022),wave=(.14,3.4),coh=.28,tight=4.); d.update(k); L.P.append(Cards(L.h,L.cap.base,roots(L,n,m,seed,edge=d.pop('edge',.15)),flow,ln if callable(ln) else (lambda p:ln),col,seed=seed,**d))
def testa_direttore():
    L=testa('direttore',('middleage','caucasian','male'),'brown',40,[(536,50),(542,192),(566,190),(600,184),(622,222),(612,262),(600,282),(618,302),(618,345),(640,372),(652,352),(672,338),(700,316),(742,335),(748,400),(762,440),(800,455),(830,470),(900,470),(900,50)],(700,150,835,300),iride='#5a4a3c',
        age=.58,weight=1.,muscle=.20,collo=.012,eyetint=(.70,.64,.58),lash='#1b1613',morph={'stomach/stomach-pregnant-incr':1.3,'torso/torso-scale-horiz-incr':1.,'torso/torso-scale-depth-incr':1.,'hip/hip-scale-horiz-incr':1.}); m=L.att; f=indietro(L); lati=lambda P:ss(L.ey+.070,L.ey+.020,P[:,1])*ss(L.hz-.09,L.hz-.03,P[:,2]); lt=lambda p:float(lati(p[None])[0]); su=lambda P:m(P)-.004-.020*lati(P)
    ciocca(L,560,su,f,.046,'#191513',5,width=.0080); ciocca(L,170,su,f,.060,'#2a2420',15,width=.0050,off=(.001,.004),lift=.14); ciocca(L,300,lambda P:np.where((np.abs(m(P)-.002)<.005)&(P[:,1]>L.ey+.045),.01,-1.),f,.030,'#2c2622',7,width=.0022,lift=.04,off=(.0,.0010))
    ciocca(L,300,lambda P:np.minimum(m(P)-.001,lati(P)*.03-.008),lambda p,n:V3(.05*np.sign(p[0]),-.8,-.7),.016,'#8d877e',6,width=.0042,seg=3,off=(.0001,.0012),grey=.4); L.P.append(moustache(L,('#3a322c','#8a8178'),130,.026,.0015)); return L
def testa_ornella():
    L=testa('ornella',('middleage','caucasian','female'),'bluegreen',30,[(520,50),(538,206),(562,214),(590,238),(600,275),(626,306),(640,345),(655,352),(680,335),(700,320),(722,314),(748,345),(752,395),(765,440),(800,466),(830,470),(900,470),(900,50)],(690,170,820,290),iride='#7a8686',tmax=.013,chioma='#3b2d25',
        age=.46,weight=.02,muscle=.20,size=.95,collo=.022,eyetint=(.72,.70,.66),lash='#2a211c'); h=L.h; m=L.att; kc=V3(0,L.ey-.022,L.hz-L.hd-.022); u=kc-V3(0,L.ey+.012,L.hz); u/=np.linalg.norm(u); fl=lambda p,n:(kc-p)/np.linalg.norm(kc-p)
    ciocca(L,420,lambda P:np.where(np.linalg.norm(P-kc,axis=1)>.050,m(P)-.024,-1.),fl,lambda p:min(.060,np.linalg.norm(p-kc)*.95),'#33271f',5,width=.0070,lift=.02,seg=6,wave=(.05,2.5),coh=.08,off=(.0002,.0016)); ciocca(L,240,lambda P:np.minimum(m(P)-.001,.024-m(P)),fl,.030,'#2a1f19',8,width=.0050,lift=.02,wave=(.05,2.5),coh=.08,off=(.0002,.0012))
    ciocca(L,26,lambda P:np.where((np.abs(m(P))<.007)&(P[:,2]<L.hz+.03),.01,-1.),lambda p,n:V3(.30*np.sign(p[0]),-1,-.25),.055,'#6a5238',9,width=.0026,lift=.30,seg=6,wave=(.25,3.))
    cb=kc+V3(0,-.004,-.004); rb=V3(.034,.034,.028); k_=sub(ell(cb,tuple(rb),lev=4),1); giro_=lambda P:np.arctan2(P[:,1]-cb[1],P[:,0]); displace(k_,lambda P:.0026*np.sin(giro_(P)*2+np.hypot(P[:,0],P[:,1]-cb[1])*330)+.0008*nz(P,160))
    def cc(P,N): a=giro_(P); r=np.hypot(P[:,0],P[:,1]-cb[1]); q=np.stack([np.cos(a+r*60)*.02,np.sin(a+r*60)*.02,r*9],1); t=np.clip(.5+1.1*nz(q,26)+.5*nz(q*V3(1,1,.3),70),0,1)[:,None]; s=np.sin(a*2+r*330); return (lin('#1f1712')*(1-t)+lin('#4d3b2e')*t)*(.72+.28*ss(-1.,.2,s))[:,None]
    L.P.append(Piece(k_,420,cc,.62,w=w_head,bump=(700,.25))); rs=np.random.RandomState(6); D_=rs.normal(0,1,(170,3)); D_[:,2]=-np.abs(D_[:,2])*.9+.25; D_/=np.linalg.norm(D_,axis=1)[:,None]
    L.P.append(Cards(h,bvh_of(k_),[(cb+q*rb,q) for q in D_],lambda p,n:np.cross(V3(0,0,-1),p-cb)-.35*(p-cb)*V3(1,1,0),.046,'#33271f',width=.0060,lift=.0,seg=8,curl=.0,grav=.0,off=(.0001,.0008),seed=6,wave=(.04,3.),coh=.03,tight=9.,w=w_head)); return L
def testa_righetti():
    L=testa('righetti',('middleage','caucasian','male'),'bluegreen',50,[(536,50),(545,196),(562,186),(600,175),(640,232),(608,258),(597,285),(618,305),(622,340),(628,372),(640,382),(652,380),(662,350),(680,333),(700,316),(738,338),(742,380),(738,420),(750,450),(775,468),(800,478),(818,488),(900,488),(900,50)],(690,160,825,300),iride='#7f8a86',
        age=.56,weight=-.35,muscle=-.10,collo=.020,eyetint=(.70,.68,.64),lash='#2a221d',morph={'lr:ears/ear-wing-incr':.2}); m=L.att; f=indietro(L,.7)
    ciocca(L,480,lambda P:m(P)-.005,f,.048,'#2c2521',5,width=.0075,off=(.0004,.004),lift=.12); ciocca(L,200,lambda P:m(P)-.004,f,.060,'#4a413a',15,width=.0045,off=(.002,.007),lift=.24,wave=(.3,3.6),grey=.3); ciocca(L,280,lambda P:np.where((np.abs(m(P)-.002)<.005)&(P[:,1]>L.ey+.040),.01,-1.),f,.032,'#3a322c',7,width=.0022,lift=.06,off=(.0,.0012)); return L
def testa_nando():
    L=testa('nando',('middleage','caucasian','male'),'brown',60,[(536,50),(543,205),(560,190),(600,185),(645,215),(620,255),(610,285),(625,305),(632,345),(640,375),(660,382),(672,350),(688,330),(715,318),(750,335),(752,385),(750,425),(765,447),(800,450),(822,460),(900,460),(900,50)],(690,170,835,290),iride='#5c4c3e',
        age=.50,weight=.95,muscle=.45,size=.97,collo=.010,arms=.530,eyetint=(.72,.66,.60),lash='#1b1613',morph={'stomach/stomach-pregnant-incr':.7}); m=L.att; f=indietro(L,.8)
    ciocca(L,380,lambda P:np.minimum(m(P)-.004,L.ey+.050-P[:,1]),f,.024,'#1f1a17',5,width=.0060,seg=4); return L
def testa_wanda():
    L=testa('wanda',('middleage','african','female'),'brown',70,[(530,50),(545,175),(565,165),(600,185),(620,215),(650,245),(655,280),(680,305),(700,300),(715,285),(755,300),(757,330),(762,380),(765,420),(790,428),(800,415),(900,415),(900,50)],(730,110,845,270),iride='#3e2c22',tmax=.016,
        age=.60,weight=.55,muscle=.25,size=.97,collo=.018,eyetint=(.74,.68,.62),lash='#120e0c'); return L
def testa_ivo():
    L=testa('ivo',('middleage','caucasian','male'),'blue',80,[(515,50),(524,222),(545,207),(570,197),(600,190),(628,222),(612,240),(600,270),(600,290),(622,305),(630,340),(640,365),(655,365),(665,345),(682,330),(712,316),(740,335),(742,380),(745,425),(760,440),(790,455),(818,475),(900,475),(900,50)],(700,170,835,300),iride='#74828a',
        age=.47,weight=.60,muscle=.75,size=.97,collo=.010,eyetint=(.74,.70,.66),lash='#1b1613'); m=L.att
    def f(p,n): d=p-V3(.008,L.top-.010,L.z0-.045); s_=ss(L.top-.040,L.top-.095,p[1]); g=V3(d[0]*1.1,-.02,d[2]); g/=np.linalg.norm(g)+1e-9; return g*(1-s_)+V3(.04*np.sign(p[0]),-1.,-.35)*s_
    ciocca(L,560,lambda P:m(P)-.004,f,.020,'#231c18',5,width=.0060,seg=4,lift=.22,off=(.0005,.003)); ciocca(L,220,lambda P:np.minimum(m(P)-.004,P[:,1]-L.ey-.07),f,.026,'#2f2722',15,width=.0042,seg=4,lift=.45,off=(.001,.004)); return L
# ---------------------------------------------------------------- foglio a figura intera
@functools.lru_cache(None)
def foglio_(n):
    from PIL import Image
    return np.asarray(Image.open(RF+n).convert('RGB'),float)/255
class Vista(Scatto):
    """Una vista del foglio: verso=1 di fronte (la sinistra della persona sta a destra nell'immagine), -1 di schiena."""
    def __init__(s,img,box,cx,k,suola,verso=1,soglia=.10):
        I=foglio_(img); a,b=box; c=I[:,a:b]; bg=np.median(np.concatenate([I[:,4:20],I[:,1325:1340]],1),axis=1,keepdims=True); s.v=dict(f=dict(I=c,m=np.abs(c-bg).max(2)>soglia)); s.a=a; s.cx=cx; s.k=k; s.verso=verso; s.q=np.array([(y,suola-y/k) for y in np.arange(0,2.4,.1)])
    def px(s,v,X,Y): return np.stack([s.cx-s.a+s.verso*np.asarray(X)/s.k,s.py(Y)],1)
    def mezzo(s,*T): return np.array(sorted((float(s.Y(r)),w*s.k) for r,w in T))      # (riga, mezza larghezza in pixel) -> metri
def specchia(cx,*P): return [[(2*cx-x,y) for x,y in p] for p in P]
def schiena(sb,cb,W,ML,MR,rilievo=.022,lato=0):
    """Per giacchetto(extra=...): dietro, colore e pieghe vengono dalla vista di schiena, busto e maniche."""
    W=np.array(W)
    def f(P,N,C,disp,q):
        X,Y,Z,am=q['X'],q['Y'],q['Z'],q['am']; ax=np.abs(X); tb=180-q['th']; Nb=N*V3(1,1,-1); up=ss(1.27,1.36,Y); kf=ss(48,84,tb); u=np.minimum(ax/q['HW'],1)*(1-kf)+g_(np.clip(tb,0,90))*kf; xt=(np.sign(X) if not lato else lato)*(u*I1(W,Y)*(1-up)+np.minimum(ax,.24)*up)*.97; p=sb.px('f',xt,Y); A,d=camp(cb,p); A,d=triplo(cb,p,P,Nb,A,d); bk=ss(86,95,q['th'])*(1-am)
        for sd,k,sg,M in(('l',X>0,-1,ML),('r',X<=0,1,MR)):
            s,r,t=arm_coord(P[k],sd); v=g_(np.where(np.abs(t)>90,np.sign(t)*180-t,t))*.93; a_,b_=camp(cb,manica(sb,M,s,v,sg)); w=am[k]; A[k]=A[k]*(1-w)[:,None]+a_*w[:,None]; sb_=np.clip((s/.01).astype(int),0,69); n_=np.bincount(sb_,minlength=70); me=np.bincount(sb_,b_,minlength=70)/np.maximum(n_,1); d[k]=d[k]*(1-w)+.7*(b_-np.interp(s,np.arange(70)*.01+.005,me))*w; bk[k]+=ss(84,97,np.abs(t))*w
        n0=rilievo*np.clip(d,-.22,.2)+.0007*nz(P,38); m0=cb.col.mean(); ec=ss(.10,.26,(A[:,0]-A[:,1])/(A.mean(1)+1e-3)-(cb.col[0]-cb.col[1])/m0); A=A*(1-ec)[:,None]+cb.col*np.minimum(A.mean(1)/m0,1.15)[:,None]*ec[:,None]; bk=np.clip(bk,0,1); return C*(1-bk)[:,None]+A*bk[:,None],disp*(1-bk)+n0*bk
    return f
def accorda(c,rif):
    """Porta la stoffa di una vista allo stesso tono dell'altra."""
    g=np.clip(rif.col/np.maximum(c.col,1e-4),.5,2.); C,d=c.L['f']; c.L['f']=(np.clip(C*g,0,1),d); c.B=c.B*g; c.col=c.col*g; return c
def bv_di(o): return BVHTree.FromPolygons(pts(o).tolist(),[list(f.vertices) for f in o.data.polygons])
def davanti_di(bv,x,y,sg=1):
    """Punto e normale del capo visti di fronte (sg=1) o di schiena."""
    q=bv.ray_cast(Vector((x,y,sg*.9)),Vector((0,0,-sg)))
    if q[0] is None: return None
    n=np.array(q[1]); return np.array(q[0]),n*(1 if n[2]*sg>0 else -1)
def segui(p,q,extra=0.):
    """Un pezzo cucito sopra un altro: stesso ondeggiare, stessa distanza dalle gambe."""
    p.space='A'; p.loose=getattr(q,'loose',None); p.scosta=getattr(q,'scosta',0)+extra if getattr(q,'scosta',0) else 0; return p
def fisso(p,bv=None,W=None,c=None,osso=None):
    """Pezzo rigido: un peso solo per tutti i punti."""
    w=(w_bone(osso) if isinstance(osso,str) else W); a=w(np.asarray(c,float)[None])[0] if c is not None else w(V3(0,1.2,0)[None])[0]; p.w=lambda Q,a=a:np.tile(a,(len(Q),1)); p.rigido=1; p.space='A'; return p
def misto(**k):
    """Peso fisso fra piu' ossa."""
    a=np.zeros(len(BN)); [a.__setitem__(BN.index(b),v) for b,v in k.items()]; a/=a.sum(); return lambda Q:np.tile(a,(len(Q),1))
def toppa(h,p,sc,cl,polys,lato,off=.006,tris=500,rilievo=.006,rough=.9,bump=(520,.3),h_=.004,dietro=-.045,spess=.0045,ombra=.35,passa=0.):
    """Risvolto, patta o colletto: un pezzo vero ritagliato sul capo p lungo i contorni della foto (disegnati dal lato sinistro dell'immagine), sollevato di off."""
    from PIL import Image,ImageDraw
    H,W_=sc.v['f']['I'].shape[:2]; z=4; im=Image.new('L',(W_*z,H*z)); g=ImageDraw.Draw(im); [g.polygon([((x-sc.a)*z,y*z) for x,y in q],fill=255) for q in polys]; m=np.asarray(im)>0; d=gaussian_filter((distance_transform_edt(m)-distance_transform_edt(~m)).astype(np.float32),2.)*sc.k/z
    def f(P): q=sc.px('f',-np.abs(P[:,0]),P[:,1])*z; v=map_coordinates(d,[q[:,1],q[:,0]],order=1,mode='nearest'); return np.where((P[:,0]*lato>0)&(P[:,2]>dietro),v,-.05)
    o=copy(p.guscio); o.hide_render=False; t0=cKDTree(pts(o)); n0=nrm(o); vs=lambda o:o.data.flip_normals() if (nrm(o)*n0[t0.query(pts(o))[1]]).sum(1).mean()<0 else None; scava(o,lambda P:f(P)<-.018); sub(o,1); isola(o); vs(o); apri(o,f,h_); isola(o); vs(o); P,N=pts(o),nrm(o); mod(o,'SMOOTH',iterations=2,factor=.4); bakemods(o); P=pts(o); setpts(o,P+nrm(o)*(off+passa*ss(.010,.0,f(P)))[:,None] if passa else P+nrm(o)*off); o0=copy(o); orlo(o,spess,.006); lo=copy(o0); orlo(lo,spess,.006); o0.hide_render=True; P,N=pts(o),nrm(o); q_=sc.px('f',P[:,0]*.985,P[:,1]); C,dd=camp(cl,q_); setpts(o,P+N*(rilievo*np.clip(dd,-.2,.2)*ss(.0,.008,f(P)))[:,None]); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*tris/len(lo.data.polygons))); bakemods(lo); w0=p.w
    def cf(P,N): C,_=camp(cl,sc.px('f',P[:,0]*.985,P[:,1])); C,_=triplo(cl,sc.px('f',P[:,0]*.985,P[:,1]),P,N,C,_); r=np.exp(-((f(P)-.0050)/.0011)**2); u_=ss(.0032,.0002,f(P))*(.6+.6*nz(P,40)); return mixc(C*(1-ombra*r)[:,None]*(1+.06*nz(P,150))[:,None],C*2.6+lin('#4a3d2c')*.5,np.clip(u_,0,1)*.6)     # cucitura e filo consumato sul bordo
    r=Piece(o,tris,cf,rough,w=w0,lo=lo,bump=bump); r.dens=1.5; r.ext=.006; r.guscio=o0; return segui(r,p,.004)
def bavero(h,p,cl,y0,alt=.030,off=.008,W=((0,.062),(.55,.066),(.85,.078),(1,.094)),tris=620,rough=.95,bump=(520,.3)):
    """Bavero del cappotto: segue il bordo vero dello scollo da una tacca all'altra, si alza dietro la nuca e si ribalta sulle spalle."""
    o=p.guscio; e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); le=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('edge_index',le); c=np.bincount(le,minlength=len(e)); P=pts(o); b=np.zeros(len(P),bool); b[e[c==1].ravel()]=True; b&=(P[:,1]>y0-.03)&(np.abs(P[:,0])<.17); Q=P[b]; Q=np.concatenate([Q,Q*V3(-1,1,1)]); nr,nd,zn=gola(h); th=np.degrees(np.arctan2(Q[:,0],zn-Q[:,2])); tm=min(np.abs(th[Q[:,1]>y0]).max(),172.); n=72; g=np.linspace(-1,1,n); w=np.exp(-((g[:,None]*tm-th[None])/5.)**2); E=(w@Q)/w.sum(1)[:,None]; bv=bv_di(o); T=np.gradient(E,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    def su(q): r=[bv.find_nearest(Vector(x.tolist())) for x in q]; S=np.array([x[0] for x in r]); N=np.array([x[1] for x in r]); N=np.where((N[:,1]+.3*((q-V3(0,1.4,zn))*N).sum(1)<0)[:,None],-N,N); return S,gaussian_filter(N,(1.5,0))
    N=su(E)[1]; d=np.cross(T,N); d*=np.sign((d*(E-V3(0,1.45,zn))).sum(1).mean()); d/=np.linalg.norm(d,axis=1)[:,None]; a=np.abs(g); A=(alt*(1-ss(.50,1.,a))+.003)[:,None]; w=np.interp(a,*np.array(W).T)[:,None]; up=V3(0,1,0)-d*.10; R=[E-d*.004-up*.006,E-d*.0035+up*A*.5,E-d*.001+up*A,E+d*.007+up*(A*1.02+.002)]
    for q in(.22,.45,.72,1.): S,M=su(E+d*w*q); R.append(S+M*(off+(A*(1-q)**2.2)*.95))
    R=[gaussian_filter(r,(1.2,0)) for r in R]; o=loft(R,(0,0),closed=False); (nrm(o)*np.repeat(np.array(R[-2]-V3(0,1.40,zn))[None],8,0).reshape(-1,3)).sum()<0 and o.data.flip_normals(); sub(o,2); o0=copy(o); solid(o,.0045,-1.,1); lo=copy(o0); solid(lo,.0045,-1.,0); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*tris/len(lo.data.polygons))); bakemods(lo); o0.hide_render=True; f=telo(cl); q=Piece(o,tris,lambda P,N:f(P[:,0]+.4*P[:,2],P[:,1]-.5*P[:,2],None)*(1+.06*nz(P,150))[:,None],rough,w=p.w,lo=lo,bump=bump); q.guscio=o0; q.dens=1.4; return segui(q,p,.006)
def bottoni(p,sc,L_,r=.0115,col='#1a1613',tris=60,sg=1):
    """Bottoni a quattro fori cuciti sul capo, ognuno col peso della stoffa sotto."""
    bv=bv_di(p.hi); O=[];C=[]
    for x,y in L_:
        q=davanti_di(bv,x,y,sg)
        if q is None: continue
        c,n=q; u=np.cross(n,(0,1,0)); u/=np.linalg.norm(u); v=np.cross(n,u); a=np.linspace(0,2*np.pi,24,endpoint=False); rg=lambda t,e:np.stack([c+n*e+(math.cos(b)*u+math.sin(b)*v)*t for b in a]); O.append(outward(loft([rg(r*k,e) for k,e in((.95,-.001),(1.,.0014),(.97,.0030),(.86,.0034),(.74,.0024),(.35,.0022),(.08,.0022))],(0,1)))); C.append((c,u,v))
    A=np.array([c for c,_,_ in C]); t=cKDTree(A); wf=p.w; Wc=np.asarray(wf(A),float); b=lin(col)
    def cf(P,N): i=t.query(P)[1]; D=P-A[i]; U=np.array([u for _,u,_ in C])[i]; V=np.array([v for *_,v in C])[i]; x,y=(D*U).sum(1),(D*V).sum(1); fo=ss(.0013,.0009,np.hypot(np.abs(x)-r*.20,np.abs(y)-r*.20)); return b*(1+.5*nz(P,400))[:,None]*(1-.85*fo)[:,None]+.02*ss(.8,1.,np.hypot(x,y)/r)[:,None]
    q=Piece(join(O),len(O)*tris,cf,.38,w=lambda Q:Wc[t.query(Q)[1]],bump=None); q.rigido=1; return segui(q,p,.004)
def sfrangia(p,y0,amp=.006,alto=.030,seed=0):
    """Orlo consumato: sale e scende di qualche millimetro, uguale sulle due versioni della maglia."""
    for o in(p.hi,p.lo,p.guscio): P=pts(o); a=np.arctan2(P[:,0],P[:,2]+.01); q=np.stack([np.cos(a),np.sin(a),0*a+seed],1); P[:,1]+=ss(y0+alto,y0,P[:,1])*amp*(1.2*nz(q,7.)+1.0*nz(q,23.)+.6*nz(q,60.)); setpts(o,P)
    return p
def polsini(h,s0,s1,agio,col,tris=160,cl=None):
    """Polsino della camicia che esce dalla manica."""
    O=[]
    for sd in 'lr':
        a,e,w=arm_axis(sd); l1=np.linalg.norm(e-a); d=(w-e)/np.linalg.norm(w-e); T=np.array(h.ARM); R=[]
        for s in np.r_[np.linspace(s0,s1,5)]: q=e+d*(s-l1); r=np.interp(s+.192,T[:,0],T[:,4])+agio; R.append((q,r))
        O.append(tube([tuple(q) for q,_ in R]+[tuple(R[-1][0]-d*.012)],[r for _,r in R]+[R[-1][1]-.003],n=32,cap=(0,0)))
    o=join(O); [fuori(h,o,.0035,2)]; q=Piece(o,tris,fabric(col,.12,22),.85,w=lambda P:pesi_corpo(h,P),bump=(620,.2)); q.space='A'; return q
def pesi_corpo(h,P):
    c=corpo(h); return c['W'][cKDTree(c['P']).query(P)[1]].astype(float)
def cravatta(h,sc,cl,bv,T,tris=260,rough=.5,fuori_=.006,z0=None):
    """Nodo e pala: larghezza per riga dalla foto, appoggiata su cio' che copre."""
    R=[];n=11; T=np.array(sorted((float(sc.Y(r)),a*sc.k,b*sc.k,s) for r,a,b,s in T))[::-1]
    for y in np.linspace(T[0,0],T[-1,0],40):
        a,b,s=[np.interp(-y,-T[:,0],T[:,i]) for i in(1,2,3)]; x=np.linspace(a,b,n); z=np.array([max([r[0][2]+e for r,e in((davanti_di(bv,q,y),0.),(davanti_di(corpo(h)['bv'],q,y),.006)) if r is not None and r[0][2]>-.03] or [-9.]) for q in x]); z=np.maximum(z,z.max()-.010) if z.max()>-1 else z*0+R[-1][:,2].mean()-fuori_ if R else z*0+.05; u=np.linspace(-1,1,n); R.append(np.stack([x,np.full(n,y),z+fuori_+s*(1-u**2)],1))
    Z=gaussian_filter(np.array(R)[:,:,2],(1.5,.6)); R=np.array(R); R[:,:,2]=Z; o=loft(list(R),(0,0),closed=False)
    if nrm(o)[:,2].mean()<0: o.data.flip_normals()
    sub(o,1); solid(o,.004,-1.,1); q=Piece(o,tris,lambda P,N:camp(cl,sc.px('f',P[:,0],P[:,1]))[0],rough,w=lambda P:pesi_corpo(h,P*V3(.3,1,1)+V3(0,0,-.03)),bump=(700,.12)); q.space='A'; q.dens=1.8; return q
def nodo(h,sc,cl,y1=1.481,y0=1.443,a=.0165,b=.0105,dz=0.,tris=200,rough=.5):
    """Nodo della cravatta: trapezio stretto in basso, chiuso fra le punte del colletto e appoggiato al listino."""
    nr,nd,zn=gola(h); R=[]; t=np.linspace(0,2*np.pi,24,endpoint=False)
    for u in np.linspace(0,1,11):
        y=y1+(y0-y1)*u; w=(a+(b-a)*u)*(1-.22*np.exp(-(u/.10)**2)-.10*np.exp(-((1-u)/.10)**2)); d=.0095+.0015*np.sin(np.pi*u); z=zn+nd+.0075+.0100*u**1.3+dz; c,s_=np.cos(t),np.sin(t); sg=np.sign(c)*np.abs(c)**.8; R.append(np.stack([w*sg,y+.0035*(np.abs(sg)-.5)*(1-u)-.002*s_,z+d*s_-.0022*np.exp(-(c/.28)**2)*(s_>0)*ss(.45,1.,u)],1))
    o=loft(R,(1,1)); outward(o); sub(o,1); q=Piece(o,tris,lambda P,N:camp(cl,sc.px('f',P[:,0]*.9,P[:,1]))[0]*(1+.10*np.clip(N[:,1],-1,1))[:,None],rough,w=lambda P:pesi_corpo(h,P*V3(.3,1,1)+V3(0,0,-.03)),bump=(700,.12)); q.space='A'; q.dens=1.8; return q
# ---------------------------------------------------------------- mani aggrappate
def aggrappate(h,p,L_,col='#8d8a84',polso_='#7d1414',tris=520,seme=0,curva=.75):
    """Mani di gesso strette sul capo p: (x, y, lato davanti/dietro/fianco, angolo delle dita, specchio, scala). La mano si stende sulla stoffa e ne segue la curva: il palmo tocca, le dita affondano appena, il polsino strappato resta sollevato."""
    nb=h.nb; I=BN.index; k=(h.W[:nb,I('hand_l')]>.35)&(h.P[:nb,0]>.70); O=h.nofist[:nb]*(1-curva)+h.P[:nb]*curva; fs=[h.F[i] for i in h.g['body'] if all(k[j] for j in h.F[i])]; u=np.unique(np.concatenate([np.array(f) for f in fs])); m={j:i for i,j in enumerate(u)}; H0=O[u]; fs=[[m[j] for j in f] for f in fs]; c0=V3(np.percentile(H0[:,0],38),0,np.median(H0[:,2])); base=np.percentile(H0[:,1],2.); bv=bv_di(p.hi); PG=[];PC=[]; rs=np.random.RandomState(seme); wf=p.w
    from mani import Mani
    for i,(x,y,z,dx,dy,dz,ang,sp_,sc_) in enumerate(L_):
        n0=V3(dx,dy,dz); n0/=np.linalg.norm(n0); r=bv.ray_cast(Vector((V3(x,y,z)+n0*.6).tolist()),Vector((-n0).tolist()))
        if r[0] is None: print('  mano',i,'fuori dal capo'); continue
        c=np.array(r[0]); a_=math.radians(ang); up=V3(0,1,0)-n0*n0[1]; up/=np.linalg.norm(up); ri=np.cross(up,n0); e1=ri*math.cos(a_)+up*math.sin(a_); e2=np.cross(n0,e1)*(1 if sp_>0 else -1)
        xp=np.percentile(H0[:,0],3)
        def mappa(Q,lisc=.022,liv=None):         # coordinate della mano -> sulla stoffa; oltre il polso (liv) il braccio si stacca dal capo
            q=(Q-V3(c0[0],base,c0[2]))*sc_; U,V,H=q[:,0],-q[:,2],q[:,1]; out=np.zeros_like(q)
            for j in range(len(q)):
                o=c+e1*U[j]+e2*V[j]; g=bv.ray_cast(Vector((o+n0*.35).tolist()),Vector((-n0).tolist()),.6); S,M=(np.array(g[0]),np.array(g[1])) if g[0] is not None else (o,n0); out[j,:]=(S-c)@n0,0,0; out[j,1:]=(0,0)
            hh=out[:,0].copy(); t=cKDTree(np.stack([U,V],1)); d,ix=t.query(np.stack([U,V],1),k=min(24,len(q))); w=np.exp(-(d/lisc)**2); hh=(hh[ix]*w).sum(1)/w.sum(1); hh=np.clip(np.maximum(hh,out[:,0]-.0015),-.034,.06)
            if liv is not None: v_=np.maximum(0,xp+.010-Q[:,0]); a__=ss(0,.02,v_); hh=np.maximum(hh*(1-a__)+(liv+.30*v_)*a__,out[:,0]+.001)
            mappa.h=hh; return c+np.outer(U,e1)+np.outer(V,e2)+np.outer(hh+H,n0)
        o=obj(mappa(H0),fs); liv=float(np.median(mappa.h[H0[:,0]<xp+.02])); flip=((nrm(o)*n0).sum(1)*(H0[:,1]-np.median(H0[:,1]))).sum()<0
        if flip: o.data.flip_normals()
        sub(o,2); PG.append(o)
        xs=np.percentile(H0[:,0],3); yc=(H0[H0[:,0]<xs+.012][:,1].min()+H0[H0[:,0]<xs+.012][:,1].max())/2; zc=H0[H0[:,0]<xs+.012][:,2].mean(); rr=max(np.ptp(H0[H0[:,0]<xs+.012][:,2])/2,.026); aa=np.linspace(0,2*np.pi,64,endpoint=False); R=[]; ph=rs.rand(3)*6
        for t,(dx_,g_r) in enumerate(((.016,.001),(.014,.0050),(.004,.0066),(-.012,.0068),(-.030,.0072),(-.048,.0085),(-.066,.0100),(-.080,.0110))):
            jag=(.006*np.sin(aa*3+ph[0])+.005*np.sin(aa*8.+ph[1])+.004*np.sin(aa*19+ph[2])) if t==7 else 0*aa; co=.0011*np.cos(aa*26)*(1 if 0<t<7 else 0); ra=rr+g_r+co; R.append(np.stack([xs+dx_-jag,np.maximum(yc+ra*.86*np.sin(aa),base+.0008),zc+ra*np.cos(aa)],1))
        q=np.concatenate(R); s_=mappa(q,liv=liv); R=np.split(s_,len(R)); g=loft(R,(0,0)); outward(g); solid(g,.0030,-1.,0); PC.append(g); g0=V3(0,-1,0); ax_=R[-1].mean(0)-R[-3].mean(0); ax_/=np.linalg.norm(ax_)
        for z_ in rs.choice(64,13,replace=False): l_=rs.uniform(.008,.022); p0=R[-1][z_]; PC.append(tube([p0-ax_*.004,p0+ax_*l_*.6,p0+ax_*l_*.8+g0*l_*.45],[.0010,.0008,.0005],n=5,smooth=6))
    a,b,s_=lin(col),lin('#3a3733'),lin(polso_); hi=join(PG); lo=copy(hi); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*tris*len(PG)/len(lo.data.polygons))); bakemods(lo); displace(hi,lambda P:.0004*nz(P,220))
    def cm(P,N): v=nz(P,34,2.); cr=ss(.030,.004,np.abs(v))*ss(-.05,.25,nz(P,9,5.)); return mixc(np.tile(a,(len(P),1))*(1+.22*nz(P,26)+.14*nz(P,140))[:,None],b,.70*cr+.30*ss(.12,.45,nz(P,15,8.)))
    m=Piece(hi,tris*len(PG),cm,.88,w=wf,lo=lo,bump=(900,.3)); m.dens=1.25
    def cc(P,N): return s_*(1+.30*nz(P,60)+.30*nz(P,420))[:,None]*(1-.35*ss(.0,.35,nz(P,18,3.)))[:,None]
    r=Piece(join(PC),260*len(PG),cc,.95,w=wf,bump=(420,.5)); r.fab=4; r.dens=1.1; return [segui(m,p,.006),segui(r,p,.006)]
# ---------------------------------------------------------------- 1. il Direttore
def quadrante(h_=7,m_=55,n=1024):
    """Quadrante d'avorio ingiallito con numeri romani radiali, fermo alle 19:55."""
    from PIL import Image,ImageDraw,ImageFont
    z=2; N=n*z; im=Image.new('RGB',(N,N),'#d8caa2'); g=ImageDraw.Draw(im); c=N/2; ink='#1d1510'; F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',int(N*.105))
    for r,w in((.478,3),(.452,2)): g.ellipse((c-r*N,c-r*N,c+r*N,c+r*N),outline=ink,width=w*z)
    for i in range(60): a=i/60*2*math.pi; r0,w=(.452,2) if i%5 else (.440,7); g.line((c+r0*N*math.sin(a),c-r0*N*math.cos(a),c+.478*N*math.sin(a),c-.478*N*math.cos(a)),fill=ink,width=w*z)
    for i,t in enumerate(('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')):
        a=i*30; q=Image.new('L',(int(N*.30),int(N*.15))); ImageDraw.Draw(q).text((q.width/2,q.height/2),t,font=F,fill=255,anchor='mm'); q=q.resize((int(q.width*.62),q.height)); q=q.rotate(-a,expand=True,resample=3); x,y=c+.360*N*math.sin(math.radians(a)),c-.360*N*math.cos(math.radians(a)); im.paste(ink,(int(x-q.width/2),int(y-q.height/2)),q)
    g.text((c,c+.150*N),'ETERNA',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',int(N*.034)),fill='#4a2a20',anchor='mm')
    I=(np.asarray(im.resize((n,n),1),float)/255)**2.2; y,x=np.mgrid[:n,:n]/n-.5; rs=np.random.RandomState(2); mac=gaussian_filter(rs.rand(n,n),n/40); mac=(mac-mac.mean())/mac.std(); fo=gaussian_filter((rs.rand(n,n)>.99985).astype(float),2.2); fo=fo/fo.max(); r=np.hypot(x,y); I=I*(1-.13*np.clip(mac,0,2)[...,None]*V3(.6,1.,1.6))*(1-.45*ss(.36,.50,r)[...,None]*V3(.7,1.,1.4)); return np.clip(I*(1-fo[...,None]*V3(.35,.55,.75)),0,1)
def ottone(P,N,b='#8a6f35'): v=ss(.05,.40,nz(P,38)+.4*nz(P,140)); return mixc(np.tile(lin(b),(len(P),1))*(1+.16*nz(P*V3(1,1,4),60))[:,None],lin('#3a2814'),.62*v)
def orologio(h,bv,cy,r,w,ore=7,minuti=55):
    """L'orologio al posto del ventre: cassa d'ottone a gradini tornita, quadrante, lancette a pera, viti sul bordo."""
    zf=max(q[0][2] for x in(-.05,0,.05) for y in(-.06,0,.06) if (q:=davanti_di(bv,x,cy+y)) is not None); z=zf+.004; a=np.linspace(0,2*np.pi,96,endpoint=False); an=lambda q,d:np.stack([q*np.cos(a),cy+q*np.sin(a),np.full(96,z+d)],1); P=[]
    pr=[(r*.965,-.075),(r*.985,-.010),(r*1.0,-.004),(r*1.0,.004),(r*.985,.0085),(r*.955,.0100),(r*.945,.0125),(r*.925,.0185),(r*.900,.0205),(r*.880,.0185),(r*.868,.0140),(r*.858,.0130),(r*.850,.0085),(r*.835,.0060)]
    c=outward(loft([an(q,d) for q,d in pr],(0,0))); vi=[ell((r*.978*math.cos(t),cy+r*.978*math.sin(t),z+.0085),(.0042,.0042,.0030),lev=2) for t in np.radians([45,135,225,315,0,180])]; vi.append(tube([(0,cy+r*.98,z+.006),(0,cy+r*1.055,z+.004)],[.0062,.0040],n=12)); lo=join([outward(loft([an(q,d)[::3] for q,d in pr[::2]+[pr[-1]]],(0,0)))]); P.append(Piece(join([c]+vi),900,ottone,.34,metal=.85,w=w,lo=lo,bump=None)); P[-1].dens=1.5
    im=quadrante(); rr=np.linspace(0,1,5)[1:]*r*.842; o=loft([np.stack([q*np.cos(a),cy+q*np.sin(a),np.full(96,z+.0065)],1) for q in rr],(1,0)); o.data.flip_normals() if nrm(o)[:,2].mean()<0 else None; f=lambda Q,N:np.ones((len(Q),3)); f.print=(im,lambda Q:np.stack([.5+Q[:,0]/(2*r*.842)*.985,.5-(Q[:,1]-cy)/(2*r*.842)*.985],1)); lo=loft([np.stack([r*.842*np.cos(a[::3]),cy+r*.842*np.sin(a[::3]),np.full(32,z+.0065)],1)]*1+[np.stack([r*.42*np.cos(a[::3]),cy+r*.42*np.sin(a[::3]),np.full(32,z+.0065)],1)],(0,1)); lo.data.flip_normals() if nrm(lo)[:,2].mean()<0 else None; P.append(Piece(o,120,f,.42,w=w,lo=lo,bump=None)); P[-1].dens=2.6
    H=[]
    for t,l,s_ in((math.radians((ore+minuti/60)*30),r*.50,1.25),(math.radians(minuti*6),r*.76,1.)):
        d=V3(math.sin(t),math.cos(t),0); u=V3(math.cos(t),-math.sin(t),0); T=[(-.12,.0016),(0,.0022),(.50,.0016),(.60,.0052),(.70,.0062),(.78,.0044),(.84,.0014),(1.,.0007)]; q=[V3(0,cy,z+.0098)+d*l*k for k,_ in T]; H.append(outward(loft([np.array([p-u*b*s_,p+V3(0,0,.0012),p+u*b*s_,p-V3(0,0,.0010)]) for p,(_,b) in zip(q,T)],(1,1))))
    H.append(ell((0,cy,z+.0105),(.0060,.0060,.0030),lev=2)); P.append(Piece(join(H),150,flat('#17110d'),.42,metal=.4,w=w,bump=None)); [setattr(p,'rigido',1) or setattr(p,'space','A') for p in P]; return P,z
def ferro(b='#7d7570',k=.75): return lambda P,N:mixc(mixc(np.tile(lin(b),(len(P),1))*(1+.25*nz(P,60)+.20*nz(P*V3(1,.2,1),160))[:,None],lin('#5a2e18'),k*ss(.0,.30,nz(P,17)+.45*nz(P,70))),lin('#241a15'),.55*ss(.18,.42,nz(P,30,7.)))
def corona(L,Y,X=.00277):
    """Cerchio di ferro coi chiodi e palchi di corna fatti di tubi saldati; ai rami pendono i cartellini dei licenziati. Y(riga)->quota, X metri per pixel."""
    hz=L.hz; y0,y1=Y(119),Y(104); O=[]; b0=L.skull(y0,.0105); cen=V3(0,0,hz); giro=lambda y,o:np.stack([b0[:,0]*(1+o/.10),np.full(len(b0),y),hz+(b0[:,2]-hz)*(1+o/.11)],1); rg=[giro(y0,-.001),giro(y0+.0005,.0032),giro(y0+.0060,.0036),giro(y0+.0075,.0012),giro(y1-.0075,.0022),giro(y1-.0060,.0046),giro(y1-.0005,.0044),giro(y1,.0004),giro(y1-.001,-.0030),giro(y0+.001,-.0034)]
    b=loft(rg+[rg[0]],(0,0)); outward(b); sub(b,2); m=giro((y0+y1)/2,.0016); ch=[ell(q,(.0046,.0046,.0046),lev=2) for q in m[::4]]; T=lambda dx,r,dz,s:V3(s*dx*X,Y(r),hz+dz*X); pu=[]
    q=giro(y1-.004,.002); q=q[np.argmax(q[:,2])]; pu.append(outward(loft([np.array([q+V3(-w,d,-.0022),q+V3(0,d,.0026),q+V3(w,d,-.0022),q+V3(0,d,-.0040)]) for w,d in((.0125,-.002),(.0095,.006),(.0042,.016),(.0008,.029))],(1,1))))
    BE=[]; giu=[]
    for s in(1,-1):
        v=1. if s>0 else 1.04
        BE.append(([T(33,106,2,s),T(46,99,-2,s),T(62,92,-6,s),T(80*v,84,-13,s),T(93*v,66,-24,s),T(92*v,44,-36,s),T(81*v,22,-46,s)],[.0155,.0148,.0140,.0128,.0112,.0088,.0034]))
        BE.append(([T(90*v,72,-20,s),T(82,55,-12,s),T(67,34,-4,s)],[.0098,.0085,.0032])); BE.append(([T(66,91,-7,s),T(58,74,4,s),T(47,47,14,s)],[.0110,.0092,.0034])); BE.append(([T(78,85,-12,s),T(72,76,-22,s),T(66,68,-32,s)],[.0092,.0078,.0032])); BE.append(([T(48,98,-2,s),T(41,90,12,s),T(35,79,24,s)],[.0098,.0084,.0034]))
        BE.append(([T(22,104,30,s),T(23,86,38,s),T(22,62,42,s)],[.0090,.0074,.0028])); BE.append(([T(56,95,-4,s),T(53,103,8,s),T(49,107,18,s)],[.0082,.0066,.0028])); BE.append(([T(24,104,-30,s),T(25,84,-44,s),T(23,56,-52,s)],[.0098,.0082,.0030])); BE.append(([T(9,103,-37,s),T(10,90,-47,s),T(10,78,-52,s)],[.0080,.0066,.0028]))
        for dx,r,dz,l in((77,86,-11,.050),(58,94,-5,.072)): giu.append((T(dx,r,dz,s),l,s))
    BE=[(p,[max(x,.0058) for x in r]) for p,r in BE]; hi=[tube(p,r,n=18,smooth=30) for p,r in BE]; sal=[tube([p[0]-(p[1]-p[0])*.05,p[0]+(p[1]-p[0])*.16],[r[0]*1.22,r[0]*1.10],n=14) for p,r in BE]; hi=fuse(hi+sal,.0026,3); displace(hi,lambda P:.0007*nz(P,120)+.0005*nz(P,40)); lo=join([tube(p,np.array(r)*1.02,n=7,smooth=9 if len(p)>4 else 5) for p,r in BE]); W=w_head
    P=[Piece(join([b]+ch+pu),1500,ferro('#6d645c',.85),.52,metal=.75,w=W,bump=(260,.25)),Piece(hi,1500,ferro(),.46,metal=.80,w=W,lo=lo,bump=(260,.25))]; P[0].dens=1.3
    # cartellini: plastica graffiata, molletta, cordino nero
    from PIL import Image,ImageDraw,ImageFont
    n=['0412','0388','0231','0109']; im=Image.new('RGB',(1040,480),'#c9c4b4'); g=ImageDraw.Draw(im); F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
    for i,t in enumerate(n): x=i*260; g.rectangle((x+8,8,x+252,472),fill='#d3cdbb',outline='#8d8674',width=4); g.rectangle((x+20,50,x+240,86),fill='#7d1c18'); g.rectangle((x+70,110,x+190,260),fill='#8d8878'); g.ellipse((x+103,128,x+157,192),fill='#4a453d'); g.pieslice((x+82,196,x+178,320),180,360,fill='#4a453d'); g.rectangle((x+70,260,x+190,330),fill='#d3cdbb'); g.text((x+130,300),t,font=F(46),fill='#2a2620',anchor='mm'); g.text((x+130,372),'CESSATO',font=F(36),fill='#7d1c18',anchor='mm'); [g.rectangle((x+50,410+k*18,x+210,416+k*18),fill='#8d8674') for k in(0,1)]
    im=(np.asarray(im,float)/255)**2.2; K=[];CO=[];CE=[]
    for i,(p,l,s) in enumerate(giu): a=(-14,20,10,-22)[i]; c=p-V3(0,l+.040,0); K.append(rbox(c,(.0195,.0385,.0012),.0008,(0,a,0),2)); CE.append((c,a)); CO+=[tube([p+V3(q*.004,.010,0),p-V3(-q*.002,l*.5,0),c+V3(0,.0385,0)],.0012,n=5,smooth=6) for q in(1,-1)]+[tube([p+V3(.0128*math.cos(b),.0128*math.sin(b),0) for b in np.linspace(0,2*np.pi,13)],.0013,n=5),rbox(c+V3(0,.040,0),(.0055,.0050,.0024),.001)]
    A=np.array([c for c,_ in CE]); t=cKDTree(A*V3(4,1,4))
    def uv(Q): i=t.query(Q*V3(4,1,4))[1]; D=Q-A[i]; an_=np.radians(np.array([a for _,a in CE]))[i]; x=D[:,0]*np.cos(an_)-D[:,2]*np.sin(an_); f=np.where(D[:,0]*np.sin(an_)+D[:,2]*np.cos(an_)<0,-1,1); return np.stack([(i+.5+np.clip(x*f/.0390,-.5,.5)*.98)/4,.5-np.clip(D[:,1]/.077,-.5,.5)*.98],1)
    f=lambda Q,N:np.ones((len(Q),3)); f.print=(im,uv); ca=Piece(join(K),200,f,.35,w=W,bump=None); ca.dens=2.2; P+=[ca,Piece(join(CO),200,flat('#141214'),.8,w=W,bump=None)]; [setattr(p,'rigido',1) for p in P]; return P
# ---------------------------------------------------------------- divisa dei colleghi, tagliata dalle due viste
def vesti(sf,cf,sb,cb,W,M,WB,MB):
    """Per felpa(foto=...): davanti dalla vista di fronte, dietro da quella di schiena. M e MB = (manica sinistra, manica destra) in pixel."""
    W,WB=np.array(W),np.array(WB); col=ss
    def vista(sc,cl,W,M,t,P,N,q):
        X,Y,am=q['X'],q['Y'],q['am']; ax=np.abs(X); up=ss(1.27,1.36,Y); kf=ss(48,84,t); u=np.minimum(ax/q['HW'],1)*(1-kf)+g_(np.clip(t,0,90))*kf; p=sc.px('f',np.sign(X)*(u*I1(W,Y)*(1-up)+np.minimum(ax,.24)*up)*.97,Y); A,d=camp(cl,p); A,d=triplo(cl,p,P,N,A,d)
        for sd,k,T in(('l',X>0,M[0]),('r',X<=0,M[1])):
            s,r,g=arm_coord(P[k],sd); v=g_(np.where(np.abs(g)>90,np.sign(g)*180-g,g))*.93; sg=1 if T[-1][1]>T[0][1] else -1; pm=manica(sc,T,s,v,sg); a_,b_=camp(cl,pm); w=am[k]
            if cl.T is not None: t1,d1=ripeti(cl,s,np.radians(g)*.055); e=ss(.72,.93,np.abs(v)); a_=a_*(1-e)[:,None]+np.stack([map_coordinates(cl.B[...,i],[pm[:,1],pm[:,0]],order=1,mode='nearest') for i in range(3)],1)*t1*e[:,None]; b_=b_*(1-e)+d1*e
            A[k]=A[k]*(1-w)[:,None]+a_*w[:,None]; j=np.clip((s/.01).astype(int),0,69); n_=np.bincount(j,minlength=70); me=np.bincount(j,b_,minlength=70)/np.maximum(n_,1); d[k]=d[k]*(1-w)+.7*(b_-np.interp(s,np.arange(70)*.01+.005,me))*w
        m0=cl.col.mean(); ec=ss(.16,.40,np.abs((A[:,0]-A[:,1])/(A.mean(1)+1e-3)-(cl.col[0]-cl.col[1])/m0)); return A*(1-ec)[:,None]+cl.col*np.clip(A.mean(1)/m0,.5,1.2)[:,None]*ec[:,None],d
    def f(P,N,C,d,q):
        am=q['am']; A,a=vista(sf,cf,W,M,q['th'],P,N,q); B,b=vista(sb,cb,WB,MB,180-q['th'],P,N*V3(1,1,-1),q); bk=np.clip(ss(84,98,q['th'])*(1-am)+ss(82,99,np.abs(q['TH']))*am,0,1); return A*(1-bk)[:,None]+B*bk[:,None],a*(1-bk)+b*bk
    f.col=cf.col; return f
def coppia(sc,M):
    """Tabella della manica a sinistra nell'immagine -> (sinistra, destra) della persona, l'altra specchiata."""
    q=[(s,2*sc.cx-x,y,w) for s,x,y,w in M]; return (q,list(M)) if sc.verso>0 else (list(M),q)
def divisa_foto(L,sf,cf,pf,G,sb,cb,pb,Gb,W,M,WB,MB,hem=.90,polso=.565,gonfia=None,y0=.115,cima=440,marchio=True,tris=(1900,3200)):
    """Divisa del collega: calzoni e felpa con stoffa, pieghe e colore del foglio, coste, cuciture e marchio aggiunti nitidi."""
    h=L.h; T=braghe(h,sf,pf,G,y0=y0,top=.985,cima=cima,tris=tris[0],retro=(sb,pb,Gb)); SW=felpa(h,foto=vesti(sf,cf,sb,cb,W,M,WB,MB),hem=hem,polso=polso,gonfia=gonfia,under=[T.guscio],logo_on=marchio,tris=tris[1]); L.tr,L.sw=T,SW[0]; L.o=[L.sw.hi]; return T,SW
# ---------------------------------------------------------------- cinghie, fibbie, borchie
def giunta(*p):
    """Una sola superficie da toccare con le cinghie."""
    V=[];F=[];n=0
    for q in p: o=getattr(q,'hi',q); P=pts(o); V.append(P); F+=[[j+n for j in f.vertices] for f in o.data.polygons]; n+=len(P)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),F)
def tronco(p,lim=.30):
    """Il busto del capo senza maniche: le cinghie sotto l'ascella non devono salire sul braccio."""
    o=copy(p.hi); o.hide_render=True; am=[BN.index(x+q) for q in('_l','_r') for x in('upperarm','lowerarm','hand')]; P=pts(o); k=np.asarray(p.w(P),float)[:,am].sum(1)>np.where(P[:,1]>1.36,.80,lim); scava(o,lambda _:k); return o
def fuori_da(P): return P-np.stack([P[:,0]*.45,np.minimum(P[:,1],1.36),np.full(len(P),-.02)],1)
class Punti:
    """Dai pixel delle due viste a punti sulla superficie."""
    def __init__(s,bv,sf,sb): s.bv,s.sf,s.sb=bv,sf,sb
    def _(s,x,y,sg):
        q=davanti_di(s.bv,x,y,sg)
        if q is None: q=s.bv.find_nearest(Vector((x,y,sg*.08))); return np.array(q[0])
        return q[0]
    def f(s,x,r): return s._((x-s.sf.cx)*s.sf.k,float(s.sf.Y(r)),1)
    def b(s,x,r): return s._((s.sb.cx-x)*s.sb.k,float(s.sb.Y(r)),-1)
    def su(s,x,z):
        q=s.bv.ray_cast(Vector((x,2.2,z)),Vector((0,-1,0))); return np.array(q[0] if q[0] is not None else s.bv.find_nearest(Vector((x,1.45,z)))[0])
    def l(s,x,y,z): return np.array(s.bv.find_nearest(Vector((x,y,z)))[0])
def nastro(bv,capo_,punti,larg,off=.003,spess=.003,tinta=None,img=None,rough=.7,tris=300,chiuso=False,m=5,rig=.010,coda=0.,liscio=1.2,giri=24,passo=.012,bump=(420,.25),W=None,onda=0.,piega=0.,metal=0.,centro=fuori_da):
    """Cinghia o fascia tesa sopra i capi: la linea si accorcia restando appoggiata, i bordi scavalcano le pieghe, ogni traversa segue la stoffa tutta intera (niente torsioni)."""
    from scipy.ndimage import gaussian_filter1d as g1
    P=np.array(punti,float); P=np.concatenate([P,P[:1]]) if chiuso else P; md='wrap' if chiuso else 'nearest'
    def passi(P,n): l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,l[-1],n); return np.stack([np.interp(u,l,P[:,i]) for i in range(3)],1),l[-1]
    n=max(6,int(passi(P,9)[1]/passo)); C,Lu=passi(P,n+1 if chiuso else n); C=C[:-1] if chiuso else C; N=np.zeros_like(C)+V3(0,0,0); vicino=lambda Q:[np.array(x) for x in zip(*[(np.array(r[0]),np.array(r[1])) for r in map(lambda q:bv.find_nearest(Vector(q.tolist())),Q)])]
    S_,N=vicino(C); r_=centro(C); N=np.where(((N*r_).sum(1)<0)[:,None],-N,N); N=g1(N,2.,axis=0,mode=md); N/=np.linalg.norm(N,axis=1)[:,None]
    for it in range(giri):
        D=g1(C,1.6,axis=0,mode=md); D=D if chiuso else np.concatenate([C[:1],D[1:-1],C[-1:]]); S_,M=vicino(D+N*.006); r_=centro(S_); r_/=np.linalg.norm(r_,axis=1)[:,None]; M=np.where((((M*N).sum(1)+.8*(M*r_).sum(1))<0)[:,None],-M,M); N=g1(M,2.,axis=0,mode=md); N/=np.linalg.norm(N,axis=1)[:,None]; C=S_
    D=g1(C,2.2,axis=0,mode=md); C=D if chiuso else np.concatenate([C[:1],D[1:-1],C[-1:]]); N=g1(N,1.5,axis=0,mode=md)
    T=np.roll(C,-1,0)-np.roll(C,1,0) if chiuso else np.gradient(C,axis=0); T=g1(T,1.,axis=0,mode=md); T/=np.linalg.norm(T,axis=1)[:,None]; N-=T*(N*T).sum(1)[:,None]; N/=np.linalg.norm(N,axis=1)[:,None]; B=np.cross(N,T); b=np.linspace(-1,1,m); H=np.zeros((len(C),m)); w=np.broadcast_to(larg,(len(C),)) if np.isscalar(larg) else np.interp(np.linspace(0,1,len(C)),np.linspace(0,1,len(larg)),larg)
    for i in range(len(C)):
        for j in range(m): X=C[i]+B[i]*b[j]*w[i]/2; r=bv.ray_cast(Vector((X+N[i]*.05).tolist()),Vector((-N[i]).tolist()),.09); H[i,j]=np.clip(.05-r[3],-rig,rig*1.6) if r[0] is not None else -rig*.5
    G=gaussian_filter(H,(liscio,.7),mode=(md,'nearest')); G=np.maximum(G,gaussian_filter(np.maximum(G,H-.0015),(.7,.5),mode=(md,'nearest'))); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; Lu=l[-1]+(np.linalg.norm(C[0]-C[-1]) if chiuso else 0); R=[];U=[]
    for i in range(len(C)): R.append(C[i]+B[i]*(b*w[i]/2)[:,None]+N[i]*(G[i]+off)[:,None]); U.append(np.stack([np.full(m,l[i]),b],1))
    R=np.array(R); U=np.array(U)
    if coda:                                    # taglio a coda di rondine
        for j in range(m): q=l*(1-(1-abs(b[j]))*coda/Lu); R[:,j]=np.stack([np.interp(q,l,R[:,j,i]) for i in range(3)],1); U[:,j,0]=q
    if piega: R=R+N[:,None]*(piega*np.clip(nz(R.reshape(-1,3)*V3(1,1,1),30).reshape(len(C),m),-.6,.8))[...,None]
    RR,UU=(np.concatenate([R,R[:1]]),np.concatenate([U,U[:1]+[Lu,0]])) if chiuso else (R,U); o=loft(list(RR),(0,0),closed=False); n0=np.repeat(np.concatenate([N,N[:1]]) if chiuso else N,m,0)
    if (nrm(o)*n0).sum()<0: o.data.flip_normals()
    sub(o,2); Q=[];V=[]
    for a in np.linspace(0,1,3)[:-1]: q=RR[:-1]*(1-a)+RR[1:]*a; v=UU[:-1]*(1-a)+UU[1:]*a; Q+=[q,(q[:,1:]+q[:,:-1])/2]; V+=[v,(v[:,1:]+v[:,:-1])/2]
    Q=np.concatenate([q.reshape(-1,3) for q in Q]+[RR[-1]]); V=np.concatenate([v.reshape(-1,2) for v in V]+[UU[-1]]); tq=cKDTree(Q)
    def uv(P): d,i=tq.query(P,k=4); e=1/(d+1e-5)**2; e/=e.sum(1)[:,None]; return (V[i]*e[:,:,None]).sum(1)
    if chiuso: mod(o,'WELD',merge_threshold=.0002); bakemods(o)
    solid(o,spess,1.,0); wf=W or capo_.w; WC=np.asarray(wf(C),float); WC=g1(WC,1.5,axis=0,mode=md); WC/=WC.sum(1)[:,None]; tc=cKDTree(C)
    def w_(P): d,i=tc.query(P,k=2); e=1/(d+1e-5)**2; e/=e.sum(1)[:,None]; return (WC[i]*e[:,:,None]).sum(1)
    if img is not None:
        Hh,Ww=img.shape[:2]
        def uvf(P): q=uv(P); return np.clip(np.stack([q[:,0]/Lu,.5-q[:,1]*.5],1),.002,.998)
        def cf(P,N): q=uvf(P); return img[(q[:,1]*(Hh-1)).astype(int),(q[:,0]*(Ww-1)).astype(int)]
        cf.print=(img,uvf)
    else: cf=lambda P,N:(lambda q:tinta(P,N,q[:,0],q[:,1]))(uv(P))
    p=Piece(o,tris,cf,rough,metal=metal,w=w_,bump=bump); p.dens=1.4; p.C,p.N_,p.B_,p.T_,p.l,p.Lu,p.WC=C,N,B,T,l,Lu,WC; p.uv=uv; p.alza=G.max(1)+off+spess; p.space='A'; return segui(p,capo_,.004) if capo_ is not None else p
def cuoio(col='#4a3626',filo='#8c6f4c'):
    a,f=lin(col),lin(filo)
    def c(P,N,u,v): e=np.abs(v); t=(1+.55*nz(P,55)+.30*nz(P,240))[:,None]; C=np.tile(a,(len(P),1))*t; C=mixc(C,a*2.3,ss(.80,1.,e)*np.clip(.5+1.3*nz(P,34),0,1)*.7); C=C*(1-.45*np.exp(-((e-.72)/.05)**2))[:,None]; return mixc(C,f,(np.abs(e-.72)<.045)*((u*190)%1<.62)*.8)
    return c
def lungo(p,q):
    """Indice della traversa piu' vicina al punto q."""
    return int(np.argmin(((p.C-np.asarray(q))**2).sum(1)))
def fibbia(p,q,w,l,r=.0022,col='#8d8a82',metal=.95,rough=.32,ardiglione=True):
    """Fibbia rettangolare sulla cinghia p nel punto q, rigida."""
    i=lungo(p,q); c=p.C[i]+p.N_[i]*(p.alza[i]+r*.6); T,B,N=p.T_[i],p.B_[i],p.N_[i]; a=np.linspace(0,2*np.pi,25); e=lambda x:np.sign(x)*np.abs(x)**.35; R=[tube([c+T*(l/2*e(math.cos(t)))+B*(w/2*e(math.sin(t))) for t in a],r,n=8,cap=(0,0))]
    if ardiglione: R+=[tube([c+B*(w/2),c-B*(w/2)],r*.85,n=8),tube([c+N*.001,c+T*l*.30+N*.0022,c+T*l*.55+N*.0004],r*.7,n=6)]
    f=Piece(join(R),150,lambda P,N_:np.tile(lin(col),(len(P),1))*(1+.5*nz(P,160))[:,None],rough,metal=metal,bump=None); f=fisso(f,W=lambda Q:p.WC[[i]*len(Q)],c=c); return segui(f,p)
def borchie(p,Q,r=.0062,col='#8a6f35',metal=.9,rough=.30,tris=40):
    """Rivetti sulla cinghia p."""
    I=[lungo(p,q) for q in Q]; X=np.array([p.C[i]+p.B_[i]*np.clip((np.asarray(q)-p.C[i])@p.B_[i],-.6*r-.004,.6*r+.004)+p.N_[i]*p.alza[i] for i,q in zip(I,Q)]); O=[]
    for x,i in zip(X,I): u,v,n=p.T_[i],p.B_[i],p.N_[i]; O.append(outward(loft([np.stack([x+n*e*r+(math.cos(a)*u+math.sin(a)*v)*k*r for a in np.linspace(0,2*np.pi,16,endpoint=False)]) for k,e in((1.,-.1),(1.,.10),(.86,.38),(.5,.56))],(0,1))))
    t=cKDTree(X); f=Piece(join(O),tris*len(O),lambda P,N:np.tile(lin(col),(len(P),1))*(1+.4*nz(P,200))[:,None],rough,metal=metal,w=lambda P:p.WC[np.array(I)[t.query(P)[1]]],bump=None); f.rigido=1; return segui(f,p)
def stampa_(w,h,bg,fn):
    """Immagine disegnata con PIL, colori lineari in uscita."""
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(w,h),bg); fn(im,ImageDraw.Draw(im)); return (np.asarray(im,float)/255)**2.2
def font(s,q='liberation/LiberationSans-Bold'):
    from PIL import ImageFont
    return ImageFont.truetype(f'/usr/share/fonts/truetype/{q}.ttf',s)
def scritta(im,t,box,col,q='liberation/LiberationSans-Bold'):
    """Testo stretto o allargato fino a riempire il riquadro."""
    from PIL import Image,ImageDraw
    f=font(200,q); b=f.getbbox(t); m=Image.new('L',(b[2]-b[0],b[3]-b[1]),0); ImageDraw.Draw(m).text((-b[0],-b[1]),t,font=f,fill=255); x0,y0,x1,y1=box; m=m.resize((x1-x0,y1-y0),Image.LANCZOS); im.paste(Image.new('RGB',m.size,col),(x0,y0),m)
def ritaglio(img,box,w,h,nitido=1.):
    """Un pezzo della foto ingrandito, per cornici ed etichette."""
    from PIL import Image,ImageFilter
    I=Image.fromarray((foglio_(img)*255).astype(np.uint8)).crop(box).resize((w,h),Image.BICUBIC); return I.filter(ImageFilter.UnsharpMask(max(2,w//(box[2]-box[0])),int(130*nitido),0))
def mano_(h,c,d,n,lato,k=1.,curva=.35):
    """Mano rigida (gesso, legno): polso in c, dita verso d, dorso verso n."""
    nb=h.nb; I=BN.index; s=(h.W[:nb,I('hand_l')]>.35)&(h.P[:nb,0]>.70); O=h.nofist[:nb]*(1-curva)+h.P[:nb]*curva; fs=[h.F[i] for i in h.g['body'] if all(s[j] for j in h.F[i])]; u=np.unique(np.concatenate([np.array(f) for f in fs])); m={j:i for i,j in enumerate(u)}; H=O[u]; x0=H[:,0].min(); a=H[H[:,0]<x0+.012].mean(0); H=(H-a)*k; d=np.asarray(d,float); d/=np.linalg.norm(d); n=np.asarray(n,float); n=n-d*(n@d); n/=np.linalg.norm(n); z=np.cross(d,n)*(1 if lato>0 else -1); o=obj(np.asarray(c)+H[:,:1]*d+H[:,1:2]*n+H[:,2:3]*z,[[m[j] for j in f] for f in fs])
    if lato<0: o.data.flip_normals()
    return o
# ---------------------------------------------------------------- ORNELLA
def spille(h,p,sf,righe,passo=.0345,r=.0176,seme=3):
    """Cotta di spille smaltate: dischi veri appoggiati a tegola, ognuno rigido col peso della stoffa sotto."""
    bv=bv_di(p.hi); rs=np.random.RandomState(seme); O=[];Lo=[];C=[];D=[]; wf=p.w; am=[BN.index(x+q) for q in('_l','_r') for x in('upperarm','lowerarm')]
    for i,y in enumerate(righe):
        th=np.linspace(0,2*np.pi,241); R=[]
        for t in th: d=V3(math.sin(t),0,math.cos(t)); q=bv.ray_cast(Vector((0,y,-.005)),Vector(d.tolist())); R.append((V3(*q[0]),V3(*q[1])*(1 if V3(*q[1])@d>0 else -1)) if q[0] is not None else (V3(0,0,0),d))
        X=np.array([a for a,_ in R]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; n=int(l[-1]/passo)
        for j in range(n):
            u=(j+(i%2)*.5)/n*l[-1]; c=np.array([np.interp(u,l,X[:,q]) for q in range(3)]); N=R[int(np.argmin(np.abs(l-u)))][1]; g=abs(math.degrees(math.atan2(c[0],c[2]+.005)))
            if wf(c[None])[0][am].sum()>.10 or (y>1.18 and 62<g<112) or (y>1.245 and .030<c[0]<.175 and c[2]>0): continue
            N=N*V3(1,.4,1); N/=np.linalg.norm(N); t=np.cross((0,1,0),N); t/=np.linalg.norm(t); v=np.cross(N,t); q=rs.normal(0,.05); t,v=t*math.cos(q)+v*math.sin(q),v*math.cos(q)-t*math.sin(q); N=N+v*(.17+rs.normal(0,.03))+t*rs.normal(0,.03); N/=np.linalg.norm(N); v=np.cross(N,t); v/=np.linalg.norm(v); c=c+N*(.0062+rs.uniform(0,.0008)); k=r*rs.uniform(.97,1.05)
            def disco(n_,prof_): return outward(loft([np.stack([c+N*e+(math.cos(a)*t+1.10*math.sin(a)*v)*k*s for a in np.linspace(0,2*np.pi,n_,endpoint=False)]) for s,e in prof_],(1,1)))
            O.append(disco(28,((.96,-.0010),(1.,-.0002),(1.,.0006),(.95,.0014),(.90,.0012),(.87,.0008),(.60,.0013),(.3,.0016)))); Lo.append(obj(np.array([c+N*.0001+(math.cos(a)*t+1.10*math.sin(a)*v)*k*1.02 for a in np.linspace(0,2*np.pi,8,endpoint=False)]+[c+N*.0024]),[[i_,(i_+1)%8,8] for i_ in range(8)])); C.append(c); D.append((t,v,k))
    idx=np.concatenate([np.full(len(pts(o)),i) for i,o in enumerate(O)]+[np.full(len(pts(o)),i) for i,o in enumerate(Lo)]); tr=cKDTree(np.concatenate([pts(o) for o in O]+[pts(o) for o in Lo])); chi=lambda P:idx[tr.query(P)[1]]; A=np.array(C); WC=np.asarray(wf(A),float); n=len(A); U=np.array([d[0] for d in D]); V=np.array([d[1] for d in D]); kk=np.array([d[2] for d in D]); cel=rs.randint(0,24,n)
    def fs(im,g):
        T_=['SORRIDI','GRAZIE','DEL MESE','N. 1','ETERNA','PUNTUALE','+10%','OTTIMO','SEMPRE','PRONTI','5 ANNI','BRAVA']; K_=['#a78f5a','#98948a','#b3aea2','#8f5c3b','#74805a','#5f7788','#bd9f58','#83503a','#a9a296','#82774c','#9c8450','#8b8b86']; F1,F2=font(23),font(12)
        for q in range(24):
            x,y=(q%6)*128+64,(q//6)*128+64; c=np.array([int(K_[(q*5)%12][a:a+2],16) for a in(1,3,5)]); f=lambda m:tuple(int(v) for v in np.clip(c*m,0,255)); g.rectangle((x-64,y-64,x+63,y+63),fill=f(.42)); g.ellipse((x-60,y-60,x+60,y+60),fill=f(1.12)); g.ellipse((x-54,y-54,x+54,y+54),fill=f(.42)); g.ellipse((x-51,y-51,x+51,y+51),fill=f(.96)); r_=np.random.RandomState(q)
            for _ in range(60): a,b=r_.normal(0,24,2); e=r_.randint(2,9); g.ellipse((x+a-e,y+b-e,x+a+e,y+b+e*.6),fill=f(r_.uniform(.86,1.08)))
            for _ in range(14): a=r_.uniform(0,6.28); e=r_.uniform(4,11); g.ellipse((x+52*math.cos(a)-e,y+52*math.sin(a)-e,x+52*math.cos(a)+e,y+52*math.sin(a)+e),fill=tuple(int(v) for v in(74,48,30)) if r_.rand()<.5 else f(.62))
            t=T_[q%12]; g.text((x,y+4),t,font=F1 if len(t)<7 else font(int(150/len(t))),fill=f(.24),anchor='mm'); g.text((x,y+26),'ORNELLA',font=F2,fill=f(.34),anchor='mm'); g.text((x,y-21),'* * *' if q%3 else 'ETERNA',font=F2,fill=f(.34),anchor='mm')
    img=stampa_(768,512,'#000000',fs)
    def uvf(P): i=chi(P); q=P-A[i]; x,y=(q*U[i]).sum(1)/kk[i],(q*V[i]).sum(1)/kk[i]/1.10; return np.stack([(cel[i]%6*128+64+np.clip(x,-1.04,1.04)*59)/768,(cel[i]//6*128+64-np.clip(y,-1.04,1.04)*59)/512],1)
    def cf(P,N): q=uvf(P); return img[(q[:,1]*511).astype(int),(q[:,0]*767).astype(int)]
    cf.print=(img,uvf)
    lo=join(Lo); p2=Piece(join(O),0,cf,.36,metal=.72,w=lambda P:WC[chi(P)],lo=lo,bump=None); p2.rigido=1; p2.dens=1.3; print('  spille',n,'facce leggere',len(lo.data.polygons)); return segui(p2,p,.004)
def aureola(c,img,R=(.1385,.194),aghi=48,seme=5):
    """Cornice dorata tonda dietro la testa: modanatura, giro di perline, raggi sottili e nove ritratti sempre uguali."""
    c=V3(*c); a=np.linspace(0,2*np.pi,97)[:-1]; g=lambda pr,n:outward(join([obj(np.concatenate([np.stack([c+V3(r*math.sin(t),r*math.cos(t),z) for t in a[::96//n]]) for r,z in pr]),[[i*n+j,i*n+(j+1)%n,((i+1)%len(pr))*n+(j+1)%n,((i+1)%len(pr))*n+j] for i in range(len(pr)) for j in range(n)])])); r0,r1=R; w=r1-r0; P_=[(r0,-.016),(r0,.006),(r0+w*.08,.013),(r0+w*.16,.010),(r0+w*.22,.012),(r0+w*.34,.022),(r0+w*.55,.029),(r0+w*.74,.026),(r0+w*.82,.018),(r0+w*.88,.019),(r0+w*.97,.013),(r1,.002),(r1-.004,-.014),(r0+w*.80,-.022),(r0+w*.5,-.027),(r0+w*.2,-.021)]
    hi=sub(g(P_,96),1); per=[ell(c+V3((r0+w*.19)*math.sin(t),(r0+w*.19)*math.cos(t),s*.013),(.0032,.0032,.0030),lev=1) for t in np.linspace(0,2*np.pi,91)[:-1] for s in(1,)]; ros=[ell(c+V3((r1-.008)*math.sin(t)+.010*math.sin(b),(r1-.008)*math.cos(t)+.010*math.cos(b),-.010),(.0065,.0065,.0055),lev=2) for t in np.arange(8)*np.pi/4+.39 for b in np.arange(5)*2*np.pi/5]; or_=lambda P,N:(lambda t:mixc(np.tile(lin('#9a7432'),(len(P),1))*(1+.35*nz(P,60)+.2*nz(P,220))[:,None],lin('#3a2614'),np.clip(ss(.12,.5,nz(P,24))*.55+ss(.2,.55,nz(P,95))*.35,0,1)))(0); q1=Piece(join([hi]+per+ros),0,or_,.34,metal=.88,lo=join([g(P_[::1],48)]+[ell(c+V3((r1-.006)*math.sin(t),(r1-.006)*math.cos(t),-.010),(.017,.017,.008),lev=1) for t in np.arange(8)*np.pi/4+.39]),bump=(300,.15))
    rs=np.random.RandomState(seme); RA=[]
    for i in range(aghi): t=2*np.pi*i/aghi; k=4 if i%12==0 else 1.8 if i%2 else 2.9; l=.030+.0125*k+rs.uniform(-.006,.006); d=V3(math.sin(t+rs.normal(0,.02)),math.cos(t),rs.normal(-.02,.03)); RA.append(tube([c+V3(math.sin(t),math.cos(t),0)*(r1-.006)+V3(0,0,-.004),c+V3(math.sin(t),math.cos(t),0)*(r1+.004)+d*l*.5,c+V3(math.sin(t),math.cos(t),0)*(r1+.004)+d*l],[.0036,.0027,.0009],n=6))
    q2=Piece(join(RA),aghi*18,or_,.32,metal=.9,bump=None); FR=[];Q=[];UV=[]; fo=[]
    for x,y in((242,61),(210,69),(275,69),(186,93),(300,93),(178,127),(310,127),(187,161),(300,161)):
        p=c+V3((x-242)*.00277,(125-y)*.00277,.034); rz=-(x-242)*.10*0; W_,H_=.0275,.0360; FR+=[rbox(p+V3(sx*(W_-.004),0,0),(.0045,H_,.0060),.0018) for sx in(1,-1)]+[rbox(p+V3(0,sy*(H_-.004),0),(W_,.0045,.0060),.0018) for sy in(1,-1)]+[rbox(p-V3(0,0,.004),(W_-.003,H_-.003,.0018),.0005)]; v=p+V3(0,0,.0012); e=np.array([[-1,-1],[1,-1],[1,1],[-1,1]],float); fo.append(obj(v+np.c_[e*[W_-.0070,H_-.0070],np.zeros(4)],[[0,1,2,3]])); sub_=sub(copy(fo[-1]),4) if 0 else None; u=np.linspace(-1,1,9); G=np.stack(np.meshgrid(u,u),-1).reshape(-1,2); Q.append(v+np.c_[G*[W_-.0070,H_-.0070],np.zeros(len(G))]); UV.append(np.c_[(G[:,0]+1)/2,(1-G[:,1])/2])
    q3=Piece(join(FR),9*56,lambda P,N:or_(P,N)*.75,.42,metal=.8,bump=None); f=painter(np.concatenate(Q),np.concatenate(UV),img,None); uvf=f.print[1]; f0=join(fo); q4=Piece(f0,0,f,.32,lo=copy(f0),bump=None); q4.dens=3.
    return [q1,q2,q3,q4]
def legno(P,N):
    v=nz(P*V3(1,1,1),18); cr=ss(.965,.995,1-np.abs(nz(P,26,4.)))*ss(.0,.2,nz(P,7,9.)); C=np.tile(lin('#c6b48f'),(len(P),1))*(1+.22*v+.16*nz(P*V3(1,3,3),60))[:,None]; return mixc(mixc(C,lin('#7d6240'),ss(.0,.45,nz(P,13,2.))*.6),lin('#3b2a1a'),cr*.9)
def braccia_legno(h,A,dita):
    """Braccia da manichino: segmenti torniti, sfere agli snodi, mani vere di legno."""
    O=[];S=[];H=[]
    for sx in(1,-1):
        for (a,g,p,r0,r1),(d,n) in zip(A,dita):
            a,g,p=[V3(*q)*V3(sx,1,1) for q in(a,g,p)]; d,n=V3(*d)*V3(sx,1,1),V3(*n)*V3(sx,1,1); u=np.array([0,.03,.10,.35,.70,.90,.97,1.]); O+=[tube([a+(g-a)*(.09+.83*t) for t in u],np.array([.70,.93,1.,1.05,.92,.84,.76,.55])*r0,n=24,smooth=26),tube([g+(p-g)*(.10+.84*t) for t in u],np.array([.58,.80,.90,1.,.82,.68,.62,.45])*r1*1.08,n=24,smooth=26)]; S+=[ell(a,(r0*.98,)*3,lev=3),ell(g,(r0*.86,)*3,lev=3),ell(p,(r1*.62,)*3,lev=3)]; H.append(mano_(h,p+d/np.linalg.norm(d)*.006,d,n,sx,.94,.30))
    return [Piece(join(O),760,legno,.46,bump=(260,.12)),Piece(join(S),520,lambda P,N:legno(P,N)*.82,.42,bump=(260,.1)),Piece(join([sub(o,1) for o in H]),1500,legno,.5,bump=(260,.12))]
def b_ornella():
    """ORNELLA, Dipendente del Mese: il sorriso e' una foto legata con l'elastico, l'aureola e' fatta dei suoi ritratti, la corazza delle sue spille."""
    L=testa_ornella(); h=L.h; k=L.ey/(738-137); sf=Vista('ornella_corpo.jpg',(0,505),242,k,738); sb=Vista('ornella_corpo.jpg',(850,1344),1103,k,738,-1); print('  scala',round(k,5))
    no=[[(168,250),(316,250),(322,396),(164,396)],[(176,196),(210,186),(255,258),(296,318),(340,440),(300,440)],[(276,188),(302,188),(312,290),(300,290)],[(214,196),(284,196),(298,228),(304,262),(262,262)],[(210,180),(276,180),(268,200),(243,208),(218,200)]]
    cf=sf.stoffa(sf.poli([(205,196),(240,210),(278,196),(320,218),(340,268),(384,352),(370,376),(340,340),(314,292),(320,408),(164,408),(172,292),(140,342),(112,376),(94,352),(140,268),(166,218)],no=no),trama=(318,268,340,318),fine=4.)
    nb=[[(1022,258),(1184,258),(1186,390),(1020,390)],[(1050,170),(1082,170),(1082,280),(1050,280)],[(1124,170),(1156,170),(1156,280),(1124,280)],[(1060,230),(1140,230),(1140,250),(1060,250)],[(1132,196),(1166,196),(1120,280),(1040,400),(1010,440),(1015,370)],[(1086,204),(1120,204),(1120,226),(1086,226)],[(960,196),(1062,196),(1062,320),(960,320)],[(1146,196),(1246,196),(1246,320),(1146,320)],[(1010,40),(1200,40),(1200,196),(1010,196)]]
    cb=accorda(sb.stoffa(sb.poli([(1070,198),(1136,198),(1170,215),(1206,300),(1236,362),(1206,372),(1176,300),(1176,404),(1028,404),(1030,300),(1000,372),(970,362),(1000,300),(1036,215)],no=nb),trama=(1080,250,1126,258) if 0 else None),cf); cb.T,cb.D=cf.T,cf.D
    pf=sf.stoffa(sf.poli([(170,410),(300,410),(316,450),(313,520),(312,696),(262,696),(256,540),(244,460),(232,540),(224,696),(172,696),(171,520),(168,450)],no=[[(294,400),(345,400),(345,446),(296,446)]]),1,sig=26,trama=(266,560,302,640),fine=5.); pb=accorda(sb.stoffa(sb.poli([(1034,410),(1170,410),(1174,450),(1171,520),(1171,704),(1124,704),(1116,540),(1102,462),(1090,540),(1082,704),(1034,704),(1034,520),(1030,450)],no=[[(1000,400),(1046,400),(1032,450),(1000,450)]]),1,sig=26,trama=(1126,560,1164,640),fine=5.),pf)
    W=sf.tab([(405,169,315),(370,171,313),(340,174,312),(300,177,310),(285,179,308)]); M=[(.0,172,222,27),(.05,165,235,28),(.157,150,262,28),(.28,131,300,26),(.40,108,338,22),(.50,92,362,18),(.565,84,378,15),(.62,80,386,14)]; WB=sb.tab([(402,1031,1174),(340,1032,1173),(300,1034,1171)]); MB=[(s,1103-(242-x),y-2,w) for s,x,y,w in M]
    T,SW=divisa_foto(L,sf,cf,pf,[(460,248,317),(520,256,312),(600,261,311),(680,262,311)],sb,cb,pb,[(460,1106,1174),(520,1116,1171),(600,1121,1172),(680,1123,1171)],W,coppia(sf,M),WB,coppia(sb,MB),hem=.90,cima=452); sw=SW[0]
    SP_=spille(h,sw,sf,[float(sf.Y(r)) for r in np.arange(264,392,10.6)][::-1]); tb=tronco(sw); bv=giunta(tb); Q=Punti(bv,sf,sb); cu=cuoio()
    # imbracatura di cuoio: porta le braccia da manichino
    c1=nastro(bv,sw,[Q.f(284,198),Q.f(292,214),Q.f(299,232),Q.f(306,262),Q.l(.195,1.215,.02),Q.b(1040,296),Q.b(1058,272),Q.b(1067,250),Q.b(1067,225),Q.b(1068,204),Q.su(.112,-.045)],.036,.004,.0032,cu,chiuso=True,tris=420); c2=nastro(bv,sw,[Q.su(-.112,-.03),Q.b(1138,204),Q.b(1138,225),Q.b(1139,250),Q.b(1148,272),Q.b(1166,296),Q.l(-.195,1.215,.02)],.036,.004,.0032,cu,tris=260); b2=giunta(tb,c1,c2); c3=nastro(b2,sw,[Q.b(1062,240.5),Q.b(1084,240.5),Q.b(1103,240.5),Q.b(1122,240.5),Q.b(1144,240.5)],.031,.0035,.003,cu,tris=110,giri=6)
    BO=borchie(c1,[Q.b(x,r) for x,r in((1068,220),(1070,239),(1069,258),(1066,268))]); BO2=borchie(c2,[Q.b(x,r) for x,r in((1138,220),(1138,239),(1138,260),(1142,268))]); FI=fibbia(c1,Q.f(297,226),.047,.034)
    # fascia
    bv=giunta(tb,SP_,c1,c2,c3); Q=Punti(bv,sf,sb); pf_=[(193,200),(209,228),(227,259),(250,291),(270,320),(289,352),(305,381)]; pb_=[(1032,374),(1052,350),(1075,325),(1100,291),(1122,258),(1136,230),(1146,208)]; giro=[Q.f(*q) for q in pf_]+[Q.l(.205,.985,.0)]+[Q.b(*q) for q in pb_]+[Q.su(-.118,-.03)]; avorio,oro_='#d8cfb8','#a07c34'
    def dis(l,inizio=None,fine_=None):
        w=int(l*1500); H=150
        def f(im,g):
            rs=np.random.RandomState(4)
            for _ in range(500): x,y=rs.randint(0,w),rs.randint(0,H); q=rs.randint(-7,5); e=rs.randint(8,60); g.ellipse((x,y,x+e,y+e*.35),fill=tuple(int(c+q) for c in (216,207,184)))
            for y in(0,H-9): g.rectangle((0,y,w,y+9),fill=oro_)
            for y in(11,H-13): g.line((0,y,w,y),fill='#b9a67c',width=1)
            if inizio is not None: scritta(im,'DIPENDENTE DEL MESE',(int(inizio*1500),40,int(fine_*1500),112),(107,24,22))
        return stampa_(w,H,avorio,f)
    lung=lambda P:np.linalg.norm(np.diff(np.array(P),axis=0),axis=1).sum(); l0=lung(giro+[giro[0]]); lt=lung(giro[:7]); fa=nastro(bv,sw,giro,.094,.0055,.0016,img=dis(l0,.055*l0/1.5,(lt+.0)/1.0*.99),rough=.42,tris=760,chiuso=True,m=7,rig=.016,liscio=2.4,bump=(620,.10),piega=.0012)
    bt=giunta(sw,T,SP_,fa); Q=Punti(bt,sf,sb); cd1=nastro(bt,sw,[Q.f(303,378),Q.f(314,398),Q.f(324,420),Q.f(334,446)],.088,.006,.0016,img=dis(.24),rough=.42,tris=120,m=7,coda=.034,giri=8,bump=(620,.10),piega=.0022,rig=.016,W=T.w); cd2=nastro(bt,sw,[Q.l(.205,.985,-.02),Q.l(.215,.93,-.035),Q.l(.215,.87,-.05),Q.l(.215,.81,-.06)],.080,.007,.0016,img=dis(.22),rough=.42,tris=120,m=7,coda=.034,giri=8,bump=(620,.10),piega=.0022,rig=.016,W=T.w); [loosen(q,.93,.78,.05) for q in(cd1,cd2)]
    # aureola, sorriso, braccia
    ye=float(sf.Y(125)); AU=aureola((0,ye,L.hz-.125 if hasattr(L,'hz') else -.14),(np.asarray(ritaglio('ornella_corpo.jpg',(235,52,250,71),180,228),float)/255)**2.2); zb=lambda x,y:(lambda q:q[0][2] if q else -.13)(davanti_di(bv,x,y,-1)); y1,y2=float(sf.Y(232)),float(sf.Y(258)); a1,a2=(.100,y1,zb(.10,y1)-.040),(.106,y2,zb(.106,y2)-.040)
    MA=braccia_legno(h,[(a1,(.325,y1+.040,-.250),(.435,y1+.150,-.225),.034,.029),(a2,(.330,y2-.060,-.245),(.480,y2-.010,-.190),.034,.029)],[((.50,.86,.12),(.05,-.10,-1)),((.94,.02,.34),(.10,-.75,-.65))]); [fisso(q,osso='spine_03') for q in AU+MA]
    ym=float(sf.Y(166)); hd=bv_di(L.flesh()[0].hi) if 0 else None; zs=max(surfz(L,x,ym+dy) for x in(-.02,0,.02) for dy in(-.03,0,.02,.034)); Rg=.17; n=17; bw,bh=.065,.0445; u=np.linspace(-1,1,n); X,Y=np.meshgrid(u,u); Z=zs+.0045-Rg*(1-np.cos(X*bw/Rg)); G=np.stack([Rg*np.sin(X*bw/Rg),ym+Y*bh,Z],-1); car=loft(list(G),(0,0),closed=False); car.data.flip_normals() if nrm(car)[:,2].mean()<0 else None; solid(car,.0011,1.,0)
    def fs(im,g): im.paste(ritaglio('ornella_corpo.jpg',(221,152,264,180),744,484,.8),(20,20))
    img=stampa_(784,524,'#e9e6df',fs); pn=1+.05*np.sin(np.mgrid[:524,:784][0]*1.6)*np.sin(np.mgrid[:524,:784][1]*1.6); img=img*pn[...,None]; CA=fisso(Piece(car,260,painter(G.reshape(-1,3),np.c_[(X.ravel()+1)/2,(1-Y.ravel())/2],img,None),.30,bump=None),osso='Head'); CA.dens=3.; EL=[]
    for sx in(1,-1):
        for sy in(1,-1): q=[(sx*.063,ym+sy*.026,zs-.006)]; [q.append((sx*x_,ym+sy*.026+(L.ey-.030+sy*.012-ym-sy*.026)*t,z_)) for t,x_,z_ in((.55,.0735,.052),(.85,.0790,.026),(1.,.0815,.004))]; EL.append(tube(q,.0011,n=6,smooth=16))
    EL=fisso(Piece(join(EL),160,flat('#cfc8b8'),.8,bump=None),osso='Head'); F=scollo_pelle(L,L.flesh())
    return F+[calzini(h,'#17171a'),T]+SW+[SP_,c1,c2,c3,FI,BO,BO2,fa,cd1,cd2]+AU+MA+[CA,EL]+gloves(h,'#17181a','#0d0e0f')+antinfortunistica('#151417','#0c0c0d','#2a2a2c',usura=.6)
# ---------------------------------------------------------------- RIGHETTI
def lamiera(col,ruggine='#5a331f',k=.6,R=None,sporco=.35):
    """Lamiera verniciata: sugli spigoli (dove la normale gira) la vernice salta e affiora la ruggine."""
    a,r=lin(col),lin(ruggine); R_=np.eye(3) if R is None else R
    def f(P,N): e=1-ss(.93,.995,np.abs(N@R_).max(1)); v=nz(P,34)+.6*nz(P,110); C=np.tile(a,(len(P),1))*(1+.16*nz(P,22)+.10*nz(P,150))[:,None]; C=C*(1-sporco*ss(.0,.5,nz(P,9,3.)))[:,None]; g=np.clip(ss(.30,.62,v)*k+e*ss(-.25,.25,v+.05)*.95,0,1); C=mixc(C,r*(1+.5*nz(P,70))[:,None],g); return mixc(C,a*2.2,np.clip(e*ss(.1,-.2,v),0,1)*.45)
    return f
def cassetto(c,w,h_,prof_,carte,seme,targa=True,manico=.30):
    """Cassetto da schedario: frontale con bordo, sponde, guide, maniglia a barra, porta etichetta e cartelle vecchie."""
    c=V3(*c); rs=np.random.RandomState(seme); t=.006; O=[rbox(c+V3(0,0,-t),(w/2,h_/2,t),.0035),rbox(c+V3(0,-h_/2+.010,-prof_/2-.008),(w/2-.010,.0035,prof_/2),.001)]+[rbox(c+V3(s*(w/2-.011),-.008,-prof_/2-.008),(.0035,h_/2-.012,prof_/2),.001) for s in(1,-1)]; M=[rbox(c+V3(s*(w/2-.0045),-h_*.14,-prof_/2-.006),(.0030,.0085,prof_/2-.004),.001) for s in(1,-1)]
    y=c[1]-h_*(.5-manico)-(.0 if targa else .004); l=w*.19; M+=[tube([(c[0]-l,y,c[2]+.018),(c[0]+l,y,c[2]+.018)],.0042,n=10)]+[tube([(c[0]+s*l*.88,y,c[2]-.002),(c[0]+s*l*.88,y,c[2]+.019)],[.0062,.0036],n=10) for s in(1,-1)]; pz=[Piece(join(O),190,lamiera('#5d6a4c'),.52,metal=.12,bump=(300,.12))]; TG=[]
    if targa: yt=c[1]+h_*.19; a,b=.0265,.0165; M+=[rbox((c[0]+s*a,yt,c[2]+.0015),(.0030,b+.003,.0026),.0010) for s in(1,-1)]+[rbox((c[0],yt+s*b,c[2]+.0015),(a,.0030,.0026),.0010) for s in(1,-1)]; TG.append(rbox((c[0],yt,c[2]+.0006),(a-.002,b-.002,.0010),.0004))
    pz.append(Piece(join(M),260,lamiera('#7a7468','#4b2f20',.35),.34,metal=.85,bump=None)); F=[]; n=int(prof_/.0105); K=[]
    for q in range(max(n,3)):
        z=c[2]-.016-q*(prof_-.028)/max(n-1,1); u=np.linspace(-1,1,15); top=c[1]+h_/2+carte*(rs.uniform(.45,1.) if q else .55)+.0025*np.cumsum(rs.normal(0,.55,15)); tb=rs.uniform(-.7,.5); top=top+.009*ss(.02,.0,np.abs(u-tb)-.16)*(q%2); W_=w/2-.019; b_=c[1]-h_/2+.016; dz=rs.uniform(-.004,.004); V=np.concatenate([np.stack([c[0]+u*W_,0*u+b_,0*u+z],1),np.stack([c[0]+u*W_,0*u+(b_+c[1]+h_/2)/2,0*u+z+dz*.5],1),np.stack([c[0]+u*W_*rs.uniform(.97,1.),top,0*u+z+dz],1)]); F.append(solid(obj(V,[[r*15+j,r*15+j+1,(r+1)*15+j+1,(r+1)*15+j] for r in range(2) for j in range(14)]),.0016,0.,0)); K.append(z)
    K=np.array(K); tn=rs.uniform(.70,1.12,(len(K),1)); pz.append(Piece(join(F),44*len(K),lambda P,N:(lambda i:np.tile(lin('#cbb283'),(len(P),1))*tn[i]*(1+.18*nz(P,60)+.12*nz(P*V3(1,6,1),90))[:,None]*(1-.45*ss(c[1]+h_/2+.006,c[1]+h_/2-.02,P[:,1]))[:,None])(np.argmin(np.abs(P[:,2:3]-K[None]),1)),.88,bump=None)); TG and pz.append(Piece(join(TG),12,lambda P,N:np.tile(lin('#cbb795'),(len(P),1))*(1-.5*((np.abs((P[:,1]-c[1]-h_*.19)*1000%6-3)<.7)&(np.abs(P[:,0]-c[0])<.017)))[:,None],.8,bump=None)); return pz
def faldone(c,ang,lung,spes,prof_,col,z0,seme,chiuso=False,incl=0.):
    """Un faldone aperto a raggiera: piatti di cartone, dorso, blocco di fogli mosso. Restituisce copertina e carta."""
    rs=np.random.RandomState(seme); a=math.radians(ang); d=V3(math.sin(a),math.cos(a),0); t=V3(math.cos(a),-math.sin(a),0); n=V3(0,0,-1); q0=V3(*c); X=lambda r,u,v:q0+d*r+t*u+n*(z0+v)+n*incl*r; O=[]
    def lastra(r0,r1,u0,u1,v0,v1,e=.0012):
        o=rbox(((r0+r1)/2,(u0+u1)/2,(v0+v1)/2),((r1-r0)/2,(u1-u0)/2,(v1-v0)/2),e,seg=2); P=pts(o); setpts(o,np.array([X(*p) for p in P])); outward(o); return o
    s=spes/2; g=.0016; O=[lastra(0,lung,-s,-s+2*g,0,prof_),lastra(rs.uniform(0,.006),lung-rs.uniform(0,.006),s-2*g,s,0,prof_),lastra(0,lung,-s,s,prof_-2*g,prof_) if seme%3 else lastra(0,lung,-s,s,0,2*g)]
    r=np.linspace(.004,lung-.006,9); m=max(4,int(spes/.0045)); u=np.linspace(-s+2.4*g,s-2.4*g,m*2); R=[]
    for vv,k in((.006,0),(prof_-.006,1)): pass
    P_=lastra(.004,lung-.004,-s+2.2*g,s-2.2*g,.006,prof_-.006,.0006); mod(P_,'SUBSURF',levels=0) if 0 else None; b=sub(P_,0) if 0 else P_
    bpy.context.view_layer.objects.active=b; e=bmesh.new(); e.from_mesh(b.data); bmesh.ops.subdivide_edges(e,edges=e.edges[:],cuts=9,use_grid_fill=True); e.to_mesh(b.data); e.free(); Q=pts(b); uu=(Q-q0)@t; rr=(Q-q0)@d; w=np.round(uu/.0042); k=np.sin(w*12.9898+seme)*43758.5; k=k-np.floor(k); end=ss(lung-.022,lung-.004,rr); setpts(b,Q+d*((k-.45)*.013*end)[:,None]+n*((k-.5)*.0045)[:,None]); return join(O),b,(t,q0,lin(col))
def striscia(P,w,giro=0.,n=9,punta=.6,su=(0,0,1)):
    """Listarella piatta a due facce lungo i punti P: normali nette, si torce di `giro` radianti."""
    from scipy.interpolate import PchipInterpolator as I
    P=np.array(P,float); u=np.linspace(0,1,len(P)); t=np.linspace(0,1,n); C=I(u,P)(t); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; V=[]
    for i in range(n): a=np.cross(T[i],su); a/=np.linalg.norm(a)+1e-9; b=np.cross(a,T[i]); q=giro*t[i]; d=(a*math.cos(q)+b*math.sin(q))*w/2*(1-(1-punta)*t[i]**6); m=np.cross(d,T[i]); m*=.0003/np.linalg.norm(m); V+=[C[i]-d+m,C[i]+d+m,C[i]-d-m,C[i]+d-m]
    return obj(np.array(V),[[i*4,i*4+1,i*4+5,i*4+4] for i in range(n-1)]+[[i*4+3,i*4+2,i*4+6,i*4+7] for i in range(n-1)])
def b_righetti():
    """RIGHETTI, responsabile: parla solo a strisce di carta, al posto del ventre ha uno schedario, sulla schiena un ventaglio di pratiche."""
    L=testa_righetti(); h=L.h; k=L.ey/(738-88); CX=255.5; sf=Vista('righetti_corpo.jpg',(0,505),CX,k,738); sb=Vista('righetti_corpo.jpg',(850,1344),1090,k,738,-1); print('  scala',round(k,5)); S2=lambda *P:list(P)+specchia(CX,*P); X=lambda x:(x-CX)*k; Y=lambda r:float(sf.Y(r))
    O=sf.mezzo((436,74),(428,66),(420,60),(400,51),(380,44),(360,41),(330,38),(280,36),(230,33),(200,32),(180,31),(160,28)); apre=lambda P:np.abs(P[:,0])-I1(O,P[:,1])
    ris=[(213,171),(197.5,176.5),(199,190),(201,205),(204,228),(207.6,248),(213,268),(217,280),(219.5,291),(221.5,285),(222.5,255),(223.5,220),(225,190),(226.5,160)]; col=[(226,150),(214,141),(205.5,152),(200,166),(213,170.5),(225,160)]
    cin=[(207,140),(196,160),(184,184),(178,205),(178,240),(182,262),(190,262),(190,215),(197,190),(208,160),(214,146)]; vano=[(CX-w,r) for r,w in((140,30),(180,31),(230,33),(280,36),(330,38),(360,41),(380,44),(400,51),(420,62),(436,74))]+[(CX+w,r) for r,w in((436,74),(420,62),(400,51),(380,44),(360,41),(330,38),(280,36),(230,33),(180,31),(140,30))]
    imp=sf.stoffa(sf.poli([(20,140),(490,140),(490,440),(20,440)],no=S2(ris,col,cin,[(174,331),(192,331),(192,354),(174,354)])+[vano,[(304,205),(332,205),(332,280),(304,280)],[(20,384),(112,384),(112,440),(20,440)],[(398,384),(490,384),(490,440),(398,440)]]),trama=(184,288,206,328),fine=4.)
    imd=accorda(sb.stoffa(sb.poli([(866,140),(1330,140),(1330,436),(866,436)],no=[[(1030,155),(1148,155),(1148,310),(1030,310)],[(1008,255),(1040,255),(1040,300),(1008,300)],[(1138,255),(1172,255),(1172,300),(1138,300)],[(880,40),(1055,40),(1062,175),(1040,215),(1036,240),(1000,258),(880,262)],[(1300,40),(1125,40),(1118,175),(1140,215),(1144,240),(1180,258),(1300,262)],[(866,384),(950,384),(950,440),(866,440)],[(1230,384),(1330,384),(1330,440),(1230,440)]]),trama=(1050,330,1130,400),fine=4.),imp)
    cam=sf.stoffa(sf.poli([(224,176),(248,176),(246,200),(240,215),(226,190)],[(286,176),(268,176),(270,205),(280,212)]),0); cra=sf.stoffa(sf.poli([(251,184),(263,184),(266,205),(268,222),(246,222),(249,205)]),0); pan=sf.stoffa(sf.poli([(186,438),(325,438),(327,520),(329,696),(280,696),(274,540),(257,450),(240,540),(232,696),(184,696),(185,520)]),1,sig=26,trama=(284,560,322,660),fine=5.); pab=accorda(sb.stoffa(sb.poli([(1016,430),(1160,430),(1160,520),(1163,706),(1113,706),(1106,540),(1090,446),(1074,540),(1067,706),(1017,706),(1020,520)]),1,sig=26,trama=(1118,560,1156,660),fine=5.),pan)
    sh=sotto(h,sf,cam,.004,.90,.004,.002,tinta=lambda u,v,C,v0=0.:np.tile(lin('#c9c3b4'),(len(u),1))*(1+.05*nz(np.stack([u,v,0*u],1),40))[:,None],tris=620); T=braghe(h,sf,pan,[(450,258,326),(520,274,326),(600,279,328),(680,280,329)],y0=.105,top=.985,cima=446,tris=1900,retro=(sb,pab,[(450,1092,1158),(520,1106,1158),(600,1111,1161),(680,1113,1163)]))
    mR=[(.0,165,200,27),(.10,152,238,27),(.20,138,268,24),(.30,122,300,22),(.40,107,330,20),(.50,92,355,18),(.565,84,368,17),(.62,80,378,16)]; mL=[(s,2*CX-x,y,w) for s,x,y,w in mR]; dR=[(s,1090+(CX-x),y,w) for s,x,y,w in mR]; dL=[(s,2180-x,y,w) for s,x,y,w in dR]; W=sf.tab([(428,176,336),(410,171,340),(380,172,339),(360,173,338),(340,173,336),(300,181,330),(260,182,331),(230,180,332)]); WB=sb.tab([(418,1006,1174),(400,1003,1172),(350,1007,1170),(270,1015,1160),(230,1015,1162)]); yo=Y(428)
    g=giacchetto(h,sf,imp,W,yo,.565,mL,mR,[(0,.070),(.08,.070),(.17,.066),(.27,.061),(.40,.056),(.50,.051),(.565,.047),(.62,.046)],D=[(yo,.115),(1.05,.115),(1.2,.120),(1.35,.110)],off=.020,agio=.024,apre=apre,collo_m=.014,rilievo=.012,dietro=.5,tris=3600,bump=(620,.25),rough=.92,larghe=.5,extra=schiena(sb,imd,WB,dL,dR,.010)); g.fab=2
    ri=[toppa(h,g,sf,imp,[ris],s,.0050,380,spess=.0040) for s in(1,-1)]; c2=bavero(h,g,imp,1.468,alt=.022,off=.0055,W=((0,.040),(.55,.043),(.85,.052),(1,.058)),tris=420,rough=.92); pa=[toppa(h,g,sf,imp,[[(174,331),(191.5,331),(192.5,350),(188,353.5),(177,353.5),(173.5,350)]],s,.0040,90,spess=.0030,dietro=.0) for s in(1,-1)]; bv=bv_di(g.hi)
    # cravatta che finisce tritata
    nd=nodo(h,sf,cra,y1=1.479,y0=1.446); bs=bv_di(sh.hi); cr_=cravatta(h,sf,cra,bs,[(176,-4.5,4.5,.001),(182,-6.5,6.5,.003),(194,-8,8,.003),(206,-9.5,9.5,.003),(214,-10.5,10.5,.002)]); w1=misto(spine_01=.35,spine_02=.65); zt=lambda x,y:(lambda q:q[0][2] if q else .10)(davanti_di(bs,x,y)); z1,z2,z3=[max(zt(x,Y(r)) for x in(-.05,0,.05))+p for r,p in((262,.052),(314,.110),(376,.165))]
    rs=np.random.RandomState(8); ST=[]
    for i in range(9): x0=(i-4)/4*.0235; x1=(i-4)/4*.040+rs.uniform(-.006,.006); y1=Y(rs.uniform(262,290)); m=[(x0,Y(211),zt(x0,Y(211))+.0085),(x0*1.15,Y(224),zt(x0,Y(224))+.013),(x0*1.1+(x1-x0)*.4,Y(240),z1-.004),(x1,Y(248),z1+.0085+.001*(i%3)),(x1+rs.uniform(-.004,.004),y1,z1+.0100+.0015*(i%3))]; ST.append(tube([(x0*.9,Y(205),zt(x0*.9,Y(205))+.0080)]+m,[.0046,.0046,.0044,.0040,.0036,.0010],n=8,flat=.28,up=(0,0,1),smooth=20))
    ST=Piece(join(ST),420,lambda P,N:camp(cra,sf.px('f',P[:,0]*.20,np.maximum(P[:,1],Y(205))))[0]*(1+.25*nz(P,90))[:,None],.55,w=w1,bump=None); ST.space='A'; loosen(ST,Y(240),Y(285),.012)
    # schedario
    CA=[]; [CA.extend([fisso(q,W=w) for q in cassetto((X(256.3),Y(r),z),(b-a)*k,hh*k,p,ca,sm,tg,mn)]) for r,z,a,b,hh,p,ca,sm,tg,mn,w in((262,z1,222.5,290,36,.12,.020,1,False,.34,w1),(314.5,z2,220,293.5,41,.17,.024,2,True,.30,misto(spine_01=.8,pelvis=.2)),(376.5,z3,215,297,47,.22,.030,3,True,.32,misto(pelvis=.8,spine_01=.2)))]
    # imbracatura, dorso, ventaglio
    tb=tronco(g); Q=Punti(giunta(tb,*ri),sf,sb); cu=cuoio('#43362a','#77664c'); c=[nastro(giunta(tb,*ri),g,[Q.f(CX+s*(CX-202),158),Q.f(CX+s*(CX-188),186),Q.f(CX+s*(CX-182),215),Q.f(CX+s*(CX-184),250),Q.l(s*.185,1.17,.0),Q.b(1090-s*66,284),Q.b(1090-s*48,278),Q.b(1090-s*40,230),Q.b(1090-s*36,175),Q.su(s*.118,-.055)],.034,.004,.0032,cu,chiuso=True,tris=400) for s in(1,-1)]; fb=[fibbia(c[j],Q.f(CX+s*(CX-187),189),.046,.034) for j,s in enumerate((1,-1))]
    zb=min(np.array(Q.b(x,r))[2] for x in(1050,1090,1130) for r in(175,235,300)); yc=Y(235); sp_='spine_03'; cu2=cuoio('#4a3226','#6b5038'); PL=rbox((0,yc,zb-.010),(49*k,72*k,.007),.004); PV=[rbox((0,yc,zb-.045),(44*k,65*k,.030),.006),rbox((0,yc,zb-.077),(38*k,58*k,.0030),.0022)]; FE=[rbox((s*X(CX+17),Y(244),zb-.084),(.0085,31*k,.0040),.002) for s in(1,-1)]+[tube([(-.050,Y(r),zb-.094),(.050,Y(r),zb-.094)],.0065,n=10) for r in(226,252)]+[ell((s*X(CX+17),Y(r),zb-.089),(.0062,.0062,.0050),lev=2) for s in(1,-1) for r in(218,235,270)]
    c0=V3(0,Y(215),zb-.050); FB=[(13,.032,.245,.30,'#8a3a34'),(26,.030,.235,.275,'#4d5b6b'),(38,.038,.245,.29,'#b8a27c'),(50,.032,.230,.26,'#93543f'),(61,.034,.240,.28,'#b8a27c'),(72,.030,.230,.27,'#6b4a33'),(83,.036,.235,.285,'#8a3a34'),(101,.050,.215,.27,'#a04a45')]; FS=[(14,.026,.265,.30,'#53606c'),(26,.034,.240,.285,'#b8a27c'),(39,.050,.250,.30,'#8c4a2c'),(53,.034,.235,.27,'#b8a27c'),(65,.032,.240,.285,'#7d3b34'),(76,.032,.230,.27,'#b8a27c'),(87,.030,.235,.275,'#6b4a33'),(103,.050,.215,.27,'#55697a')]; CO=[];CT=[];IN=[]
    for s,LL in((1,FS),(-1,FB)):
        for j,(an,th,le,pr,cc) in enumerate(LL):
            r0=.215-.03*ss(40,95,an); d=V3(s*math.sin(math.radians(an)),math.cos(math.radians(an)),0); a,b,inf=faldone(c0+d*r0,s*an,le*.93,th,pr*.80,cc,-.025+.018*(j%3),j*7+(s>0)*3+1,incl=.10); CO.append((a,inf)); CT.append(b)
            if j%2==0: bx,by={0:(16,203),2:(28,200),4:(28,214),6:(29,232)}[j]; q=V3(s*bx*k,Y(by),zb-.082); FE.append(tube([q,(q+c0+d*(r0-.03)+V3(0,0,-.05))/2,c0+d*(r0-.012)+V3(0,0,-.052),c0+d*(r0+.05)+V3(0,0,-.052)],.0044,n=8)); FE.append(ell(q+V3(0,0,-.003),(.0095,.0095,.0055),lev=2))
    tk=[(cKDTree(pts(a)),i_[2]) for a,i_ in CO]; Oc=join([a for a,_ in CO])
    def cc_(P,N): D=np.stack([t.query(P)[0] for t,_ in tk],1); i=D.argmin(1); C=np.array([c for _,c in tk])[i]*(1+.20*nz(P,26)+.15*nz(P,130))[:,None]; e=ss(.62,.25,np.abs(N).max(1)*0+np.abs(nz(P,48))); return mixc(C,lin('#b9a68a'),np.clip(ss(.18,.42,nz(P,38)+.3*nz(P,160)),0,1)*.55)
    CO=Piece(Oc,16*60,cc_,.75,bump=(420,.2)); CT=Piece(join(CT),16*26,lambda P,N:np.tile(lin('#bca988'),(len(P),1))*(.50+.85*np.clip(.5+1.4*nz(P*V3(1,1,.10),300),0,1))[:,None]*(1+.2*nz(P,30))[:,None],.92,bump=None)
    BK=[Piece(PL,60,lambda P,N:cu2(P,N,P[:,1],np.clip(np.maximum(np.abs(P[:,0])/(49*k),np.abs(P[:,1]-yc)/(72*k)),0,1)),.75,bump=(420,.25)),Piece(join(PV),150,lamiera('#5d6a4c'),.52,metal=.12,bump=(300,.12)),Piece(join(FE),900,lamiera('#857d75','#5a331f',.42),.40,metal=.75,bump=None),CO,CT]; [fisso(q,osso=sp_) for q in BK]
    # taschino con penne e cartellino
    q,n=davanti_di(bv,X(317.5),Y(231)); n=n*V3(1,.3,1); n/=np.linalg.norm(n); u=np.cross((0,1,0),n); u/=np.linalg.norm(u); v=np.cross(n,u); Rm=np.stack([u,v,n],1); W0=g.w; pl=lambda c_,h__,b=.001:(lambda o:(setpts(o,pts(o)@Rm.T+q),o)[1])(rbox(c_,h__,b)); PE=[pl(((i-1)*.0125,.034,.0065),(.0042,.034,.0042),.0030) for i in range(3)]; kp=[lin(x) for x in('#1d4a7c','#1d4a7c','#c4521c')]; pe=Piece(join(PE),120,lambda P,N:(lambda a,b:np.where((b>.040)[:,None],np.array(kp)[np.clip(np.round(a/.0125)+1,0,2).astype(int)],lin('#c9ccd0')*.8))((P-q)@u,(P-q)@v),.35,bump=None); pk=Piece(pl((0,-.004,.0050),(.0255,.034,.0030),.0015),24,lambda P,N:np.tile(lin('#8f959b'),(len(P),1))*(.75+.5*ss(.030,.024,np.abs((P-q)@v+.004)))[:,None],.12,bump=None); im=stampa_(256,470,'#e7e5df',lambda im_,g_:(g_.rectangle((0,0,256,96),fill='#7d1c1c'),g_.text((128,48),'ETERNA',font=font(44),fill='#e7e5df',anchor='mm'),g_.ellipse((78,126,178,236),fill='#8d877c'),g_.rectangle((58,236,198,290),fill='#5b564d'),g_.text((128,330),'RIGHETTI',font=font(38),fill='#26221d',anchor='mm'),g_.text((128,376),'Responsabile',font=font(28),fill='#6b655a',anchor='mm'),g_.text((128,424),'dal 1998, mai assente',font=font(18),fill='#8b8578',anchor='mm'))); ct=pl((0,-.083,.0045),(.0215,.0385,.0016),.0010); uvc=lambda P:np.stack([np.clip(((P-q)@u)/.043+.5,.01,.99),np.clip(.5-((P-q)@v+.083)/.077,.01,.99)],1); cf=lambda P,N:im[(uvc(P)[:,1]*469).astype(int),(uvc(P)[:,0]*255).astype(int)]; cf.print=(im,uvc); ca=Piece(ct,20,cf,.3,bump=None); ca.dens=2.6; cl=Piece(join([pl((0,-.040,.0070),(.0032,.008,.0022),.001)]),16,flat('#9a9a98'),.3,metal=.9,bump=None); TA=[fisso(p,W=W0,c=q) for p in(pk,pe,ca,cl)]
    # trita-documenti
    F=scollo_pelle(L,L.flesh()); ym=Y(124.5); zm=max(surfz(L,0,ym+e) for e in(-.02,0,.02,.03)); Rt=rotx_(-9.); cc=V3(0,ym,zm+.012); G=lambda c_,h__,b:(lambda o:(setpts(o,pts(o)@Rt.T+cc),o)[1])(rbox(c_,h__,b)); BX=[G((0,0,0),(36*k,18.5*k,.040),.012),G((0,-.004,.034),(34*k,14.5*k,.012),.006),G((0,.0135,.0455),(30*k,.0070,.0030),.002),G((0,-.0165,.0455),(33*k,.0085,.0045),.003)]+[G((s*36.5*k,.004,-.016),(.004,.017,.016),.003) for s in(1,-1)]; BU=[G((0,.0135,.0480),(24*k,.0016,.0020),.0006),G((0,-.0165,.0492),(28*k,.0028,.0020),.0006)]; VI=[G((s*37.5*k,y_,-.016),(.0028,.0045,.0045),.002) for s in(1,-1) for y_ in(.012,-.006)]
    TR=[Piece(join(BX),420,lamiera('#7c807c','#4a4c4a',.25,Rt,.45),.48,metal=.1,bump=(500,.12)),Piece(join(BU),24,flat('#0a0a0a'),.8,bump=None),Piece(join(VI),60,flat('#8c8a84'),.3,metal=.9,bump=None)]; PA=[]; z0=cc[2]+.050
    for i in range(52): x0=rs.uniform(-1,1)*27*k; q_=rs.uniform(.55,1.); l=(.100+.075*(1-abs(x0)/(28*k)))*q_+.030; fl=x0*rs.uniform(.1,.55)+rs.normal(0,.010); zz=rs.uniform(-.004,.006); y0_=ym-.0165; cu_=rs.uniform(-.010,.010); PA.append(striscia([(x0,y0_+.004,z0-.004),(x0+fl*.2,y0_-.018,z0+.010+zz),(x0+fl*.5+cu_*.6,y0_-l*.45,z0+.012+zz-.006*rs.rand()),(x0+fl*.8-cu_,y0_-l*.78,z0+.004+zz*2),(x0+fl,y0_-l,z0+.002+zz*3)],rs.uniform(.0050,.0068),rs.uniform(-1.5,1.5)))
    PA=join(PA); PA=Piece(PA,0,lambda P,N:np.tile(lin('#d6d4cc'),(len(P),1))*(1-.42*((np.sin(P[:,1]*2300+P[:,0]*300)>.55)&(nz(P,55)>-.05)))[:,None]*(1+.10*nz(P,40))[:,None],.9,bump=None,lo=copy(PA)); [fisso(p,osso='Head') for p in TR+[PA]]; PA.rigido=1; loosen(PA,ym-.02,ym-.18,.030)
    bh=bv_di(F[0].hi); ce=lambda P:P-V3(0,L.ey-.02,L.hz); hd=lambda s,y,z:np.array(bh.find_nearest(Vector((s*.14,y,z)))[0]); nk=lambda y:np.array(bh.find_nearest(Vector((0,y,-.25)))[0]); ST2=[]
    for y0_,ya,yn in((ym+.014,L.ey-.052,L.ey-.055),(ym-.006,ym-.012,ym-.030)): P=[V3(36*k,y0_,cc[2]-.016)]+[hd(1,y0_+(ya-y0_)*t,z) for t,z in((.35,.045),(.7,.020),(1.,-.010))]+[hd(1,ya+(yn-ya)*.6,-.060),nk(yn)]; ST2.append(nastro(bh,None,P+[p*V3(-1,1,1) for p in P[:-1]][::-1],.0135,.0035,.0014,lambda P_,N_,u_,v_:np.tile(lin('#1d1c1b'),(len(P_),1))*(1+.3*np.sin(u_*2600))[:,None],W=w_bone('Head'),tris=150,m=3,rig=.004,centro=ce,giri=10,bump=None))
    e=L.e; gz=surfz(L,e[0],e[1]+.022)+.010; oc=occhiali(L,'#8b8578',.0225,.0205,2.1,.0012); oc.metal=.9; oc.rough=.25
    return F+[calzini(h,'#1a1a1d'),T,sh,nd,cr_,colletto(h,sf,cam,open_=.08,spacco=.22,alt=.032,giu=.040,punta=.022,r0=.004,tinta=lambda u,v,C,v0=0.:np.tile(lin('#cdc7b8'),(len(u),1))*(1+.05*nz(np.stack([u,v,0*u],1),40))[:,None]),polsini(h,.545,.590,.006,'#cdc7b8'),g,*ri,*pa,c2]+CA+[ST]+c+fb+BK+TA+TR+[PA]+ST2+[oc]+antinfortunistica('#1a1716','#100e0d','#38322b',stile='derby',lacci_='#12100f',usura=1.2)
def rotx_(d): a=math.radians(d); return np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
# ---------------------------------------------------------------- NANDO
def assi_braccio(sd):
    """Sistema dell'avambraccio in posa: gomito, direzione verso il polso, fuori, davanti."""
    a,e,w=arm_axis(sd); d=(w-e)/np.linalg.norm(w-e); f=V3(0,0,1)-d*d[2]; f/=np.linalg.norm(f); o=np.cross(d,f); o*=1 if o[0]*(1 if sd=='l' else -1)>0 else -1; return a,e,d,o,f,np.linalg.norm(e-a)
def asse(sd,s):
    a,e,d,o,f,l1=assi_braccio(sd); return a+(e-a)/l1*s if s<l1 else e+d*(s-l1)
def spago(bv,capo_,punti,r=.0024,chiuso=False,W=None,centro=fuori_da,col='#c3ab7e',affonda=.35,tris=10,passo=.014,giri=16):
    """Spago ritorto a tre capi teso sulla stoffa: stessa linea delle cinghie, ma tondo e mezzo affondato."""
    from scipy.ndimage import gaussian_filter1d as g1
    q=nastro(bv,capo_,punti,.004,0.,.001,lambda P,N,u,v:P*0+.5,chiuso=chiuso,m=3,tris=2,giri=giri,W=W,centro=centro,passo=passo,rig=.004); C=q.C+q.N_*(r*(1-affonda)+np.maximum(q.alza-.001,0)*.6)[:,None]; N,B,T=q.N_,q.B_,q.T_; n=len(C); [bpy.data.objects.remove(o) for o in(q.hi,q.lo)]
    def sez(k,m,lob):
        u=np.linspace(0,n if chiuso else n-1,k,endpoint=not chiuso); md='wrap' if chiuso else 'nearest'; g=lambda A:np.stack([map_coordinates(np.concatenate([A,A[:1]]) if chiuso else A[:,j],[u],order=1) if not chiuso else np.interp(u,np.arange(n+1),np.r_[A[:,j],A[0,j]]) for j in range(3)],1) if chiuso else np.stack([np.interp(u,np.arange(n),A[:,j]) for j in range(3)],1); c,nn,b=g(C),g(N),g(B); a=np.linspace(0,2*np.pi,m,endpoint=False); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; R=[c[i]+r*((1+lob*np.abs(np.sin(1.5*(a+L_[i]*420)))-lob*.5)[:,None]*(np.cos(a)[:,None]*b[i]+np.sin(a)[:,None]*nn[i])) for i in range(k)]; R=R+[R[0]] if chiuso else R; return outward(loft(R,(0,0) if chiuso else (1,1)))
    hi=sez(n*6,12,.42); lo=sez(max(4,int(n*passo/.030)),4,0.); a_=lin(col); p=Piece(hi,0,lambda P,N_:np.tile(a_,(len(P),1))*(1+.35*nz(P,300)+.2*nz(P,40))[:,None],.9,w=q.w,lo=lo,bump=None); p.C,p.N_,p.WC=q.C,q.N_,q.WC; p.space='A'; return segui(p,capo_,.003) if capo_ is not None else p
def rametto(P,n,foglia,seme=0,su=(0,0,1)):
    """Rametto lungo i punti P: alloro (foglie a losanga piegate) o rosmarino (aghi)."""
    rs=np.random.RandomState(seme); from scipy.interpolate import PchipInterpolator as I; P=np.array(P,float); f=I(np.linspace(0,1,len(P)),P); O=[]; ST=tube(f(np.linspace(0,1,9)),np.linspace(.0021,.0009,9),n=5); L=np.linalg.norm(np.diff(f(np.linspace(0,1,20)),axis=0),axis=1).sum(); su=V3(*su)
    for i in range(n):
        t=.12+.86*(i+.5)/n; p=f(t); T=f(min(t+.03,1))-f(max(t-.03,0)); T/=np.linalg.norm(T); s=np.cross(T,su); s/=np.linalg.norm(s); u=np.cross(s,T); a=(i*2.4+rs.uniform(-.4,.4)) if foglia=='aghi' else (0 if i%2 else np.pi)+rs.uniform(-.5,.5); r=s*math.cos(a)+u*max(math.sin(a),-.15 if foglia!='aghi' else -.35); d=T*(.75 if foglia=='aghi' else .62)+r; d/=np.linalg.norm(d); l=(.021*rs.uniform(.8,1.15)*(1-.45*t)) if foglia=='aghi' else .060*rs.uniform(.8,1.1)*(1-.35*abs(t-.45)); w=.0011 if foglia=='aghi' else l*.19; m=np.cross(d,su if abs(d@su)<.9 else T); m/=np.linalg.norm(m); k=np.cross(m,d); k*=1 if k@su>0 else -1; q=np.linspace(0,1,3 if foglia=='aghi' else 7); pr=np.array([1.,1.,.25]) if foglia=='aghi' else np.array([.05,.55,.9,1.,.85,.5,.0]); V=[]
        for z,e in zip(q,pr): c=p+d*l*z+k*(l*(.10*z-.28*z*z) if foglia!='aghi' else .003*z); V+=[c-m*w*e+k*w*.28*e,c,c+m*w*e+k*w*.28*e]
        V=np.array(V); g=[[j*3+x,j*3+x+1,j*3+x+4,j*3+x+3] for j in range(len(q)-1) for x in(0,1)]; N=np.tile(k*.00035,(len(V),1)); O.append(obj(np.concatenate([V+N,V-N]),g+[[y+len(V) for y in x[::-1]] for x in g]))
    return ST,O
def grembiule(h,sf,cl,sw,T,sotto_,B,pieghe,tris=1500):
    """Grembiule da banco: un telo solo, pettorina e gonna, appoggiato alla pancia e poi a piombo; si apre dietro. B = (riga, mezza larghezza in pixel)."""
    k=sf.k; yt,yb=float(sf.Y(B[0][0])),float(sf.Y(B[-1][0])); bv=sotto_; ys=np.linspace(yt,yb,84); th=np.radians(np.linspace(-118,118,95)); zc=-.01; D=np.zeros((len(ys),len(th)))
    for i,y in enumerate(ys):
        for j,t in enumerate(th): d=V3(math.sin(t),0,math.cos(t)); q=bv.ray_cast(Vector((V3(0,y,zc)+d*.7).tolist()),Vector((-d).tolist())); D[i,j]=.7-q[3] if q[0] is not None else 0
    am=ss(.0,.10,D); D=np.where(D<.05,np.nan,D); D=np.array([np.interp(np.arange(len(th)),np.nonzero(~np.isnan(r))[0],r[~np.isnan(r)]) if (~np.isnan(r)).any() else r*0+.2 for r in D]); D=gaussian_filter(D,(1.2,1.0)); E=D.copy(); dy=ys[0]-ys[1]
    for i in range(1,len(ys)): E[i]=np.maximum(D[i],E[i-1]-dy*(.10+.9*(ys[i]>float(sf.Y(330)))))     # sotto la pancia la stoffa scende quasi a piombo
    E=gaussian_filter(E,(2.0,1.4)); E=np.maximum(E,gaussian_filter(np.maximum(E,D),(1.,1.)))+.0065; hw=np.array(sorted((float(sf.Y(r)),w*k) for r,w in B)); n=49; u=np.linspace(-1,1,n); R=[]
    for i,y in enumerate(ys):
        c=np.stack([E[i]*np.sin(th),np.full(len(th),y),zc+E[i]*np.cos(th)],1); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; l-=np.interp(0,th,l); w=np.interp(y,hw[:,0],hw[:,1]); X=np.maximum.accumulate(np.where(th>0,c[:,0],0)); x_=X[th>0]; l_=l[th>0]; full=x_.max()*.985; ext=l_[min(np.searchsorted(x_,min(w,full)),len(l_)-1)] if w<full else l_[np.argmax(x_)]+(w-full); a=u*ext; R.append(np.stack([np.interp(a,l,c[:,j]) for j in range(3)],1))
    o=loft(R,(0,0),closed=False)
    if nrm(o)[:,2].mean()<0: o.data.flip_normals()
    sub(o,2); o0=copy(o); orlo(o,.0022,.008); vf=np.array(pieghe,float)
    def fix(P,W): return gonna_w(P,W)
    def colfn(P,N,W):
        p=sf.px('f',P[:,0]*.985,P[:,1]); C,d=camp(cl,p); C,d=triplo(cl,p,P,N,C,d); go=np.zeros(len(P))
        for A in pieghe:
            q=np.array([[(x-sf.cx)*k,float(sf.Y(r))] for x,r in A]); m=np.full(len(P),9.)
            for a,b in zip(q[:-1],q[1:]): e=b-a; t=np.clip(((P[:,:2]-a)@e)/(e@e),0,1); m=np.minimum(m,np.linalg.norm(P[:,:2]-a-t[:,None]*e,axis=1))
            go+=(-.0042*np.exp(-(m/.0055)**2)+.0030*np.exp(-((m-.017)/.010)**2))*(P[:,2]>0)
        disp=.017*np.clip(d,-.22,.2)+.0008*nz(P,34)+go; return C*(1+.07*nz(P*V3(1,.4,1),160))[:,None]*(1-.35*np.exp(-((P[:,1]-yb-.016)/.0012)**2)-.35*np.exp(-((P[:,1]-yt+.020)/.0012)**2))[:,None],disp
    p=capo(h,o,o0,tris,colfn,.90,(560,.18),22,fix); p.dens=1.2; return loosen(p,.98,yb,.055)
def fiocco(c,n,col,l=(.060,.115),w=.0,r=.0024,seme=0,W=None,tris=420):
    """Fiocco: nodo, due occhielli che ricadono, due code. w>0 = fettuccia piatta larga w, altrimenti cordoncino."""
    c,n=V3(*c),V3(*n); n=n*V3(1,.2,1); n/=np.linalg.norm(n); x=np.cross((0,1,0),n); x/=np.linalg.norm(x); y=np.cross(n,x); rs=np.random.RandomState(seme); O=[ell(c+n*.006,(.0075 if w else .0055,.0065 if w else .005,.006),lev=2)]; a,b=l
    for s in(1,-1):
        L=[c+n*.006,c+x*s*a*.45+y*(.010)+n*.012,c+x*s*a*.95-y*a*.35+n*.013,c+x*s*a*.85-y*a*.95+n*.011,c+x*s*a*.45-y*a*.80+n*.008,c+x*s*.004-y*.006+n*.007]; Q=[c+n*.006,c+x*s*(a*.18)-y*b*.35+n*.007,c+x*s*(a*.26+rs.uniform(-.006,.006))-y*b*.7+n*.006,c+x*s*(a*.22)-y*b*(1+.12*s)+n*.006]
        for P in(L,Q): O.append(solid(sub(striscia_(P,w,n),1),.0012,0.,0) if w else tube(P,r,n=6,smooth=16))
    return fisso(Piece(join(O),tris,lambda P,N:np.tile(lin(col),(len(P),1))*(1+.2*nz(P,60)+.15*nz(P,260))[:,None],.88,bump=(560,.15)),W=W,c=c)
def striscia_(P,w,n,m=13):
    from scipy.interpolate import PchipInterpolator as I
    P=np.array(P,float); t=np.linspace(0,1,m); C=I(np.linspace(0,1,len(P)),P)(t); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S=np.cross(n,T); S/=np.linalg.norm(S,axis=1)[:,None]; o=loft([np.stack([c-s*w/2,c,c+s*w/2]) for c,s in zip(C,S)],(0,0),closed=False); return o
def affettatrice(h):
    """Affettatrice da banco legata all'avambraccio destro: doccia d'acciaio su bracciale di cuoio, lama col paralama, vela rigata, asta e manovella."""
    a,e,d,o_,f,l1=assi_braccio('r'); s0=.352; L=lambda x,u,v:e+d*(s0+x-l1)+o_*u+f*v; Rm=np.stack([o_,-d,f],1); Rm=Rm if np.linalg.det(Rm)>0 else np.stack([o_,-d,f],1); box=lambda c,h_,b=.002:(lambda q:(setpts(q,pts(q)@Rm.T+L(*c)),outward(q))[0] or q)(rbox((0,0,0),h_,b)); T=np.array(h.ARM); rag=lambda x:float(np.interp(s0+x+.192,T[:,0],T[:,4])); an=np.linspace(0,2*np.pi,41); ring=lambda x,r,A:np.array([L(x,r*math.cos(q),r*math.sin(q)) for q in A])
    xs=np.linspace(.002,.158,7); cu=loft([ring(x,rag(x)+.0065,an[:-1]) for x in xs],(0,0)); outward(cu); sub(cu,1); solid(cu,.0035,1.,1); ac=np.linspace(-1.75,1.75,33); do=loft([ring(x,rag(x)+.0125+.003*(q in(0,8)),ac) for q,x in enumerate(np.linspace(-.006,.166,9))],(0,0),closed=False); (nrm(do)*(pts(do)-L(.08,0,0))).sum()<0 and do.data.flip_normals(); sub(do,1); solid(do,.0022,1.,1)
    LE=[cu]; FI=[]; CH=[]
    for x in(.040,.118): r=rag(x)+.0175; B=loft([ring(x+q,r,an[:-1]) for q in(-.0095,.0095)],(0,0)); outward(B); sub(B,1); solid(B,.0026,1.,0); LE.append(B); c=L(x,-(r+.0035)*math.cos(.75),(r+.0035)*math.sin(.75)); n=c-L(x,0,0); n/=np.linalg.norm(n); t=np.cross(n,d); k=lambda v:np.sign(v)*np.abs(v)**.35; FI.append(tube([c+d*.0145*k(math.cos(q))+t*.0125*k(math.sin(q)) for q in np.linspace(0,2*np.pi,25)],.0021,n=8,cap=(0,0))); FI.append(tube([c-t*.012,c+t*.013],.0016,n=6)); LE.append(tube([c+t*.012,c+t*.030-n*.002,c+t*.043-n*.004],[.0095,.0095,.0060],n=12,flat=.24,up=tuple(n)))
    CH=[ell(L(x,(rag(x)+.0165)*math.cos(q),(rag(x)+.0165)*math.sin(q)),(.0042,.0042,.0042),lev=2) for x in(.012,.148) for q in(1.45,-1.45,.75)]
    r0=rag(.08)+.0165; AC=[do,box((.085,r0+.010,.0),(.010,.128,.0085),.002),box((.262,r0+.013,.0),(.0075,.075,.0065),.002),box((.105,r0+.024,.012),(.020,.016,.012),.004)]+[tube([L(.105,r0+.020,.020),L(.093,r0+.030,.030),L(.100,r0+.040,.030)],[.006,.006,.0045],n=10,smooth=10)]
    cb=(.004,r0+.092,.004); g=lambda pr,n=64:outward(loft([np.array([L(cb[0]+r*math.cos(q),cb[1]+r*math.sin(q),cb[2]+z) for q in np.linspace(0,2*np.pi,n,endpoint=False)]) for r,z in pr],(1,1))); BL=g([(.080,-.0030),(.0925,.0005),(.0800,.0045),(.0600,.0052),(.0592,.0046),(.0300,.0050),(.0230,.0056),(.0225,.0105),(.0190,.0125),(.0080,.0128),(.0075,.0165),(.0015,.0170)]); q_=np.linspace(np.radians(35),np.radians(325),41)+np.pi; PG=tube([L(cb[0]+.0965*math.cos(q),cb[1]+.0965*math.sin(q),cb[2]-.001) for q in q_],.0078,n=10,flat=1.); PB=g([(.0965,-.0100),(.0985,-.0065),(.0965,-.0045)],48)
    ve=box((.165,r0+.088,-.002),(.066,.100,.0050),.0045); rig=[box((.170,r0+.088+(i-4)*.0128,.0042),(.0030,.082,.0022),.0018) for i in range(9)]; KN=[tube([L(-.090,r0+.110,.006),L(-.112,r0+.112,.006)],.0065,n=10),tube([L(-.112,r0+.098,.006),L(-.112,r0+.130,.006)],[.0060,.0072],n=10)]; MA=[tube([L(.318,r0+.013,.004),L(.322,r0+.040,.010)],.0052,n=10)]; IM=tube([L(.322,r0+.034,.009),L(.323,r0+.044,.011),L(.326,r0+.070,.014),L(.328,r0+.092,.016)],[.0085,.0112,.0098,.0112],n=16,smooth=14)
    ctr=L(*cb); ax=f
    def lama(P,N): q=P-ctr; r=np.linalg.norm(q-(q@ax)[:,None]*ax,axis=1); th=np.arctan2(q@o_,q@d); s=.5+.5*np.cos(2*th+.6); return np.tile(lin('#a9acae'),(len(P),1))*((.72+.42*s**3)*(1+.10*np.sin(r*5200)+.10*nz(P,90))*(1-.4*np.exp(-((r-.0595)/.0010)**2)))[:,None]
    AZ=lambda P,N:np.tile(lin('#94979a'),(len(P),1))*(1+.16*nz(P*V3(1,.2,1),120)+.14*nz(P,30))[:,None]*(1-.35*ss(.1,.5,nz(P,16,5.)))[:,None]; cu_=lambda P,N:np.tile(lin('#4b2c1a'),(len(P),1))*(1+.45*nz(P,45)+.25*nz(P,190))[:,None]
    Q=[Piece(join(LE),620,cu_,.55,bump=(420,.25)),Piece(join(FI+CH),260,flat('#8d7a4e'),.32,metal=.9,bump=None),Piece(join(AC+[ve]+rig+KN+MA+[PG,PB]),1500,AZ,.34,metal=.88,bump=(300,.08)),Piece(BL,520,lama,.22,metal=.95,bump=None),Piece(IM,90,flat('#121213'),.35,bump=None)]; return [fisso(p,osso='lowerarm_r') for p in Q]
def bustina(L,Y,fili=(76,90,45,64)):
    """Bustina di carta da banco: fascia che gira attorno alla testa, piu' alta davanti, col filo rosso e la piega in mezzo."""
    hz=L.hz; b=L.skull(Y(80),.0085); r0=np.hypot(b[:,0],b[:,2]-hz); zf,zb=b[:,2].max(),b[:,2].min(); u=(b[:,2]-zb)/(zf-zb); yb=Y(fili[1])+(Y(fili[0])-Y(fili[1]))*u; yt=Y(fili[3])+(Y(fili[2])-Y(fili[3]))*u; R=[]
    for t,kx,kz in((0,1.,1.),(.02,1.012,1.012),(.35,1.01,1.02),(.75,.97,1.045),(.985,.93,1.06),(1.,.915,1.055)): R.append(np.stack([b[:,0]*kx,yb+(yt-yb)*t,hz+(b[:,2]-hz)*kz],1))
    R+=[np.stack([b[:,0]*.60,yb+(yt-yb)*.90,hz+(b[:,2]-hz)*1.02],1),np.stack([b[:,0]*.10,yb+(yt-yb)*.62,hz+(b[:,2]-hz)*.97],1)]; o=loft(R,(0,1)); outward(o); sub(o,2); solid(o,.0012,-1.,0); bb,tt=cKDTree(b[:,[0,2]]),None
    def cf(P,N): v=(P[:,2]-zb)/(zf-zb); y0=Y(fili[1])+(Y(fili[0])-Y(fili[1]))*v; y1=Y(fili[3])+(Y(fili[2])-Y(fili[3]))*v; t=(P[:,1]-y0)/(y1-y0); C=np.tile(lin('#dcdad3'),(len(P),1))*(1+.05*nz(P,40)+.04*nz(P,200))[:,None]; C=mixc(C,lin('#8f1d1a'),ss(.030,.018,np.abs(t-.74))*(np.hypot(P[:,0],P[:,2]-hz)>.066)); return mixc(C,lin('#a89a78'),.5*ss(.15,.5,nz(P,14,6.)))
    return Piece(o,520,cf,.82,w=w_head,bump=(500,.12))
def retina(L,Y,giu):
    """Retina bianca sulla nuca: maglia a rombi in rilievo sopra i capelli."""
    o=copy(L.cap.hi) if L.cap is not None else None
    if o is None: return []
    o.hide_render=False; hz=L.hz; f=lambda P:np.minimum(np.minimum(hz+.018-P[:,2],P[:,1]-giu),.5); scava(o,lambda P:f(P)<-.004); isola(o); P=pts(o); N=nrm(o); c=P-V3(0,L.ey+.01,hz); N=np.where(((N*c).sum(1)<0)[:,None],-N,N); setpts(o,P+N*.0075); mod(o,'SMOOTH',iterations=10,factor=.5); bakemods(o); lo=copy(o); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*620/len(lo.data.polygons))); bakemods(lo); sub(o,1); q=lambda P:(np.arctan2(P[:,0],hz+.01-P[:,2])*.105,P[:,1]-.35*P[:,2]); r=lambda P:(lambda a,b:np.maximum(np.exp(-((((a+b)/.0105+.5)%1-.5)*.0105/.0011)**2),np.exp(-((((a-b)/.0105+.5)%1-.5)*.0105/.0011)**2)))(*q(P)); setpts(o,pts(o)+nrm(o)*(.0011*r(pts(o)))[:,None]); return [Piece(o,620,lambda P,N:mixc(np.tile(lin('#1c1714'),(len(P),1))*(1+.4*nz(P*V3(3,1,1),160))[:,None],lin('#cfccc4'),r(P)),.8,w=w_head,lo=lo,bump=None)]
def guanto_maglia(h):
    """Guanto antitaglio di anelli d'acciaio, mano sinistra, con cinturino e fibbia."""
    p=h.part(lambda P,W:(P[:,0]>.675)&(P[:,1]>1.2),lev=4,lolev=1,lo_tris=1500,dens=1.7,rough=.42,metal=.62,bump=None); p.image=None; q=2*np.pi/.0042; m=lambda P:.5+.5*np.sin(P[:,0]*q)*np.sin((P[:,1]+P[:,2]*.8)*q)*np.where((P[:,0]*q/np.pi%2)<1,1,1); P=pts(p.hi); setpts(p.hi,P+nrm(p.hi)*(.0026+.0011*m(P))[:,None]); setpts(p.lo,pts(p.lo)+nrm(p.lo)*.0031); p.color=lambda P,N:np.tile(lin('#7d7e80'),(len(P),1))*(.42+.85*m(P))[:,None]*(1+.2*nz(P,40))[:,None]
    a,e,d,o_,f,l1=assi_braccio('l'); T=np.array(h.ARM); s=.505; r=float(np.interp(s+.192,T[:,0],T[:,4]))+.0065; R=lambda x,k:np.array([e+d*(s+x-l1)+(o_*math.cos(t)+f*math.sin(t))*r*k for t in np.linspace(0,2*np.pi,28,endpoint=False)]); B=loft([R(-.011,1.),R(.011,1.02)],(0,0)); outward(B); sub(B,1); solid(B,.0022,1.,1); c=e+d*(s-l1)+(o_*.80+f*.60)*(r+.004); n=o_*.8+f*.6; t=np.cross(n,d); Rm=np.stack([t,d,n],1); K=rbox((0,0,0),(.0125,.0125,.0030),.0018); setpts(K,pts(K)@Rm.T+c); K2=rbox((0,0,.003),(.0050,.0085,.0018),.0010); setpts(K2,pts(K2)@Rm.T+c); return [p,fisso(Piece(join([B,K,K2]),260,lambda P,N:np.tile(lin('#9a9ca0'),(len(P),1))*(1+.25*nz(P,90))[:,None],.30,metal=.9,bump=None),osso='lowerarm_l')]
def b_nando():
    """NANDO del banco gastronomia: legato come un arrosto, con l'affettatrice al posto dell'avambraccio."""
    L=testa_nando(); h=L.h; k=L.ey/(738-98); sf=Vista('nando_corpo.jpg',(0,505),258,k,738); sb=Vista('nando_corpo.jpg',(850,1344),1088,k,738,-1); print('  scala',round(k,5)); Y=lambda r:float(sf.Y(r)); X=lambda x:(x-258)*k
    GR=[(217,207),(300,207),(318,230),(326,270),(338,310),(353,345),(359,450),(363,560),(152,560),(157,450),(163,345),(180,310),(192,270),(200,230)]; SPF=[[(170,250),(200,234),(225,230),(290,231),(320,234),(348,250)],[(168,287),(222,274),(270,271),(325,279),(350,288)],[(168,308),(258,327),(350,350)],[(168,350),(258,327),(350,308)],[(165,356),(195,380),(250,388),(310,385),(354,356)]]; gr_=lambda L_,w=3.5:[(x,y-w) for x,y in L_]+[(x,y+w) for x,y in L_[::-1]]; br=[[(126,241),(168,262)],[(120,258),(168,280)],[(119,277),(168,302)]]; bs_=specchia(258,*br)
    erbe=[[(164,146),(214,146),(228,206),(196,216),(168,200)],[(290,146),(340,146),(322,212),(296,216)],[(110,206),(146,206),(144,268),(116,268)],[(376,206),(406,206),(406,268),(376,268)]]
    cf=sf.stoffa(sf.poli([(210,160),(306,160),(345,185),(400,235),(416,330),(372,345),(352,300),(354,352),(162,352),(164,300),(146,340),(98,325),(118,235),(172,185)],no=[GR]+[gr_(q) for q in SPF+br+bs_]+erbe+[[(306,198),(342,198),(342,232),(306,232)],[(40,300),(152,310),(152,440),(40,440)],[(214,150),(232,150),(228,212),(214,212)],[(284,150),(303,150),(303,212),(290,212)]]),trama=(322,240,344,268),fine=4.)
    SPB=[[(998,250),(1043,225),(1132,223),(1177,250)],[(994,286),(1088,287),(1182,284)],[(998,308),(1040,322),(1140,322),(1177,308)],[(994,354),(1088,352),(1182,354)]]; cb=accorda(sb.stoffa(sb.poli([(1040,150),(1136,150),(1180,180),(1226,240),(1240,330),(1196,340),(1184,300),(1184,410),(992,410),(992,300),(980,340),(936,330),(950,240),(996,180)],no=[gr_(q) for q in SPB]+[[(1005,150),(1066,150),(1066,256),(1005,256)],[(1108,150),(1172,150),(1172,256),(1108,256)],[(1056,340),(1122,340),(1122,456),(1056,456)],[(1066,158),(1112,158),(1112,182),(1066,182)]]),trama=(1070,186,1106,216),fine=4.),cf)
    pf=sf.stoffa(sf.poli([(282,560),(348,560),(349,688),(281,688)],[(168,560),(234,560),(235,688),(167,688)]),1,sig=26,trama=(290,580,340,680),fine=5.); pb=accorda(sb.stoffa(sb.poli([(996,412),(1180,412),(1182,500),(1179,698),(1112,698),(1104,560),(1088,484),(1072,560),(1064,698),(997,698),(994,500)],no=[[(1056,400),(1122,400),(1122,456),(1056,456)]]),1,sig=26,trama=(1116,580,1170,680),fine=5.),pf)
    W=sf.tab([(410,163,353),(370,163,353),(330,163,353),(300,166,351),(270,168,350)]); WB=sb.tab([(405,993,1180),(370,992,1182),(330,992,1183),(300,994,1180),(270,996,1178)]); ML=[(.0,322,180,30),(.08,345,210,28),(.16,364,240,26),(.24,378,274,25),(.30,386,303,24),(.36,391,331,22),(.44,397,362,20)]; M=(ML,[(s,516-x,y,w) for s,x,y,w in ML]); MB=([(s,1088-(x-258),y,w) for s,x,y,w in ML],[(s,1088+(x-258),y,w) for s,x,y,w in ML])
    SG=(.165,.217,.272); po=.355
    def gonfia(P):
        g=np.zeros(len(P))
        for sd in 'lr': s,r,_=arm_coord(P,sd); b=(r<.115)*ss(.09,.12,s)*(P[:,0]*(1 if sd=='l' else -1)>0); m=np.min([np.abs(s-q-.010*np.sin(_*np.pi/180)) for q in SG],0); g+=b*(-.0055*np.exp(-(m/.0060)**2)+.0045*np.exp(-((m-.020)/.011)**2)+.0050*ss(.285,.31,s)*np.sin((s-.30)*330+1.2*np.sin(np.radians(_)*2)))
        Yb=[(258+(1088-x),r) for A in SPB[:3] for x,r in A]
        for A in SPB[:3]:
            q=np.array([[(1088-x)*k,Y(r)] for x,r in A]); m=np.full(len(P),9.)
            for a,b_ in zip(q[:-1],q[1:]): e=b_-a; t=np.clip(((P[:,:2]-a)@e)/(e@e),0,1); m=np.minimum(m,np.linalg.norm(P[:,:2]-a-t[:,None]*e,axis=1))
            g+=(-.0045*np.exp(-(m/.0060)**2)+.0045*np.exp(-((m-.020)/.012)**2))*(P[:,2]<0)*(np.abs(P[:,0])<.26)
        return g
    T,SW=divisa_foto(L,sf,cf,pf,[(560,280,348),(600,280,348),(640,281,349),(690,281,349)],sb,cb,pb,[(480,1100,1180),(580,1109,1177),(640,1110,1179),(700,1110,1179)],W,M,WB,MB,hem=Y(410),polso=po,gonfia=gonfia,cima=556,tris=(1700,3600)); sw=SW[0]; F=scollo_pelle(L,L.flesh())
    # grembiule
    te=sf.stoffa(sf.poli(GR,no=[gr_(q,3.) for q in SPF]+[[(228,384),(292,384),(292,462),(228,462)]]),0,trama=(262,480,340,545),fine=5.); tb=tronco(sw); G=grembiule(h,sf,te,sw,T,giunta(tb,T),[(209,41),(230,59),(270,67),(310,79),(345,94),(360,98),(400,99),(450,101),(500,104),(557,106)],SPF); bg=giunta(tb,G); Q=Punti(bg,sf,sb); fe='#cbbf9f'; tl=lambda P,N,u,v:np.tile(lin(fe),(len(P),1))*(1+.10*nz(P,60)+.08*nz(P,300))[:,None]*(1-.35*np.exp(-((np.abs(v)-.78)/.06)**2))[:,None]
    bn=giunta(tb,SW[1],F[0],G); Qn=Punti(bn,sf,sb); PS=[Qn.f(220,214),Qn.f(221.5,190),Qn.f(225.5,166)]; al=[Qn.l(.072,Y(152),-.030),Qn.b(1066,139)]; PS2=[Qn.f(297,214),Qn.f(296,190),Qn.f(291.5,166)]; NK=nastro(bn,sw,PS+[Qn.l(-.070,Y(151),-.035),Qn.b(1110,139),Qn.b(1088,141),Qn.b(1066,139),Qn.l(.070,Y(151),-.035)]+PS2[::-1],.022,.0025,.0016,tl,tris=260,giri=8)
    # spago
    Lt=lambda y,s:Q.l(s*.26,y,0.); an=lambda F_,B_,yl:[Q.f(*q) for q in F_]+[Lt(yl,1)]+[Q.b(*q) for q in B_]+[Lt(yl,-1)]; SPAG=[spago(bg,sw,an(SPF[0],SPB[0],1.205),chiuso=True),spago(bg,sw,an(SPF[1],SPB[1],1.165),chiuso=True),spago(bg,sw,an([(168,308),(215,318),(258,327),(305,318),(350,308)],SPB[2],1.105),chiuso=True),spago(bg,sw,an([(168,350),(215,337),(258,328),(305,337),(350,350)],[(998,346),(1088,344),(1177,346)],1.015),chiuso=True)]
    for sd in 'lr':
        a_,e_,d_,o_,f_,l1=assi_braccio(sd); u=(e_-a_)/l1; o2=np.cross(u,V3(0,0,1)); o2/=np.linalg.norm(o2); f2=np.cross(o2,u); b1=giunta(sw)
        for s in SG: c=a_+u*s; ce=lambda P,a_=a_,u=u:P-(a_+((P-a_)@u)[:,None]*u); SPAG.append(spago(b1,sw,[np.array(b1.find_nearest(Vector((c+(o2*math.cos(t)+f2*math.sin(t))*.075+u*.010*math.sin(t)).tolist()))[0]) for t in np.linspace(0,2*np.pi,12,endpoint=False)],chiuso=True,centro=ce,giri=8))
    CI=spago(bg,sw,an(SPF[4],[(998,356),(1177,356)],Y(350)),r=.0030,chiuso=True,col='#bfae88'); TI=nastro(giunta(tb),sw,[Q.f(350,357) if 0 else np.array(giunta(tb).find_nearest(Vector((.25,Y(355),.02)))[0]),Q.b(1010,355),Q.b(1050,353),Q.b(1088,352),Q.b(1126,353),Q.b(1166,355),np.array(giunta(tb).find_nearest(Vector((-.25,Y(355),.02)))[0])],.019,.0035,.0015,tl,tris=150,m=3); wp=misto(pelvis=.6,spine_01=.4)
    q,n=davanti_di(bg,X(258),Y(388)); KF=fiocco(q,n,'#bfae88',(.058,.150),0.,.0030,1,wp); q,n=davanti_di(giunta(tb,TI),(1088-1090)*k,Y(352),-1); KB=fiocco(q,n,fe,(.058,.215),.0165,seme=2,W=wp); loosen(KF,Y(392),Y(455),.022); loosen(KB,Y(356),Y(450),.030)
    # erbe
    H=[]; ba=lambda P,N:np.tile(lin('#3f5227'),(len(P),1))*(1+.35*nz(P,40)+.25*nz(P,160))[:,None]*(1+.35*ss(.0,-.4,N[:,1]))[:,None]; ro=lambda P,N:np.tile(lin('#4d5f45'),(len(P),1))*(1+.45*nz(P,120))[:,None]
    def erba(P,n,tp,sm,su,nm):
        st,O=rametto(P,n,tp,sm,su); lo=join([copy(q) for q in O]); w=lambda Q_:sw.w(Q_); c=np.array(P[len(P)//2])[None]; H.extend([fisso(Piece(st,40,flat('#6d5a38'),.8,bump=None),W=w,c=c[0]),fisso(Piece(join(O),0,ba if tp!='aghi' else ro,.55,lo=lo,bump=None),W=w,c=c[0])])
    pd_=lambda x,r,e=.008:Qn.f(x,r)+V3(0,0,e); pb_=lambda x,r,e=.008:Qn.b(x,r)-V3(0,0,e); erba([pd_(206,212),pd_(199,190),pd_(190,170),pd_(183,152,.016)],9,'foglia',3,(0,.25,1),0); erba([pd_(300,214),pd_(309,190),pd_(321,168),pd_(332,150,.014)],54,'aghi',4,(0,.25,1),0); erba([pb_(1050,250),pb_(1042,222),pb_(1033,192),pb_(1024,164,.014)],10,'foglia',5,(0,.25,-1),0); erba([pb_(1118,250),pb_(1128,222),pb_(1139,194),pb_(1150,168,.014)],58,'aghi',6,(0,.25,-1),0)
    for sd,tp,n,sm in(('r','foglia',7,7),('l','aghi',46,8)):
        a_,e_,d_,o_,f_,l1=assi_braccio(sd); u=(e_-a_)/l1; o2=np.cross(u,V3(0,0,1)); o2*=(1 if o2[0]*(1 if sd=='l' else -1)>0 else -1)/np.linalg.norm(o2); m=o2*.72+np.cross(o2,u)*(.69 if (np.cross(o2,u)[2]>0) else -.69); b1=giunta(sw); er=[]
        for s in(.255,.205,.150,.100): c=a_+u*s; q=b1.ray_cast(Vector((c+m*.3).tolist()),Vector((-m).tolist())); er.append(np.array(q[0])+m*.008)
        erba(er,n,tp,sm,tuple(m),0)
    BU=bustina(L,Y); RE=retina(L,Y,L.ey-.055)
    return F+[calzini(h,'#17171a'),T]+SW+[G,NK]+SPAG+[CI,TI,KF,KB]+H+[BU]+RE+affettatrice(h)+guanto_maglia(h)+antinfortunistica('#19181a','#0e0e0f','#2b2a2b',usura=1.2,k=1.06)
def b_direttore():
    """IL DIRETTORE: cappotto sfondato dalle mani di chi ha assorbito, l'orologio fermo alle 19:55 al posto del ventre, corona di corna e cartellini."""
    L=testa_direttore(); h=L.h; k=.00277; sf=Vista('direttore_corpo.jpg',(0,505),252,k,738); sb=Vista('direttore_corpo.jpg',(850,1344),1095,k,738,-1); S2=lambda *P:list(P)+specchia(252,*P)
    O=sf.mezzo((645,49),(460,50),(400,50),(360,49),(330,48),(300,46),(280,44),(260,43),(230,43),(200,39),(190,38),(180,35),(170,31),(160,29)); apre=lambda P:np.abs(P[:,0])-I1(O,P[:,1])
    ris=[(213,198),(209,230),(208,270),(206,300),(203,333),(200,327),(196,318),(190,300),(180,270),(173,240),(170,222),(170,211),(191,214)]; col=[(223,166),(212,176),(199,184),(189,193),(177,207),(190,213),(213,198),(219,184)]
    man=[[(125,600),(150,558),(165,543),(214,543),(214,606),(186,648),(125,648)],[(118,484),(151,484),(153,550),(136,582),(118,582)],[(130,428),(146,428),(146,448),(130,448)],[(18,376),(74,390),(74,440),(18,440)]]
    imp=sf.stoffa(sf.poli([(20,165),(484,165),(484,642),(20,642)],no=S2(ris,col,*man)+[[(252-w,r) for r,w in((160,29),(170,32),(200,41),(260,45),(330,50),(400,52),(645,51))]+[(252+w,r) for r,w in((645,51),(400,52),(330,50),(260,45),(200,41),(170,32),(160,29))]]),trama=(155,430,196,530),fine=4.)
    dm=[[(976,412),(1010,342),(1074,342),(1074,422),(1022,464),(976,464)],[(1118,348),(1176,348),(1214,442),(1180,472),(1152,428),(1118,398)],[(996,574),(1026,486),(1086,486),(1086,556),(1036,602),(996,602)],[(1106,518),(1164,518),(1182,632),(1133,632),(1106,574)],[(953,502),(986,502),(986,594),(953,594)],[(1174,488),(1224,488),(1232,587),(1198,587),(1174,542)],[(862,384),(914,392),(914,442),(862,442)],[(1276,392),(1328,384),(1328,442),(1276,442)],[(1035,20),(1155,20),(1155,186),(1035,186)]]
    imd=accorda(sb.stoffa(sb.poli([(866,165),(1324,165),(1324,638),(866,638)],no=dm),trama=(1028,215,1082,335),fine=4.),imp)
    vel=sf.stoffa(sf.poli(*S2(ris,col)),1,trama=(182,222,204,268),fine=4.)
    BU=lambda *R:[(252-w,r) for r,w in R]+[(252+w,r) for r,w in R[::-1]]
    gil=sf.stoffa(sf.poli([(222,198),(230,218),(238,245),(251,266),(265,246),(273,222),(282,196),(286,280),(294,330),(292,424),(271,433),(251,412),(234,432),(212,424),(210,350),(214,300),(220,280)],no=[[(251+45*math.cos(a),352+46*math.sin(a)) for a in np.linspace(0,6.28,40)]]),1,sig=26,trama=(222,235,236,285),fine=5.)
    cam=sf.stoffa(sf.poli([(222,180),(228,192),(244,200),(240,212),(245,245),(238,243),(224,204)],[(281,180),(275,190),(258,200),(263,212),(262,245),(265,243),(279,206)]),0); cra=sf.stoffa(sf.poli([(242,201),(262,201),(258,216),(263,232),(263,246),(251,265),(240,247),(241,230),(247,216)],no=[[(240,234),(260,234),(260,241),(240,241)]]),1); pan=sf.stoffa(sf.poli([(214,430),(234,436),(251,418),(271,436),(292,430),(297,500),(298,640),(328,644),(330,692),(280,692),(262,560),(252,535),(243,560),(230,692),(176,692),(174,644),(204,640),(208,500)]),1,sig=26,trama=(218,445,240,520),fine=5.)
    # sotto: camicia, calzoni, cravatta, gilet, giacca
    V=sf.mezzo((275,-4),(266,0),(255,7),(246,13.5),(230,20),(215,25),(200,30),(185,34),(150,36)); hem=np.array(sorted(((x*k,float(sf.Y(r))) for x,r in((0,411),(19,432),(41,423),(70,427))))); J=sf.mezzo((520,46),(440,43),(400,42),(370,45),(345,45),(320,39),(300,35),(285,33),(200,31),(180,30),(150,29))
    ag=lambda P:np.minimum(np.abs(P[:,0])-I1(V,P[:,1]),P[:,1]-I1(hem,np.abs(P[:,0]))); aj=lambda P:np.abs(P[:,0])-I1(J,P[:,1])
    sh=sotto(h,sf,cam,.004,1.20,.004,.002,tinta=lambda u,v,C,v0=0.:np.tile(lin('#cfc6ac'),(len(u),1))*(1+.05*nz(np.stack([u,v,0*u],1),40))[:,None],visto=ag,tris=420); T=braghe(h,sf,pan,[(540,253,300),(560,256,318),(600,262,326),(640,271,330),(690,277,331)],y0=.115,top=.985,cima=440,tris=2200)
    gi=sotto(h,sf,gil,.013,float(sf.Y(440)),.012,.004,rilievo=.010,x1=.20,apre=ag,visto=lambda P:apre(P)-.05,bump=(700,.2),tris=900); gc=sotto(h,sf,gil,.020,float(sf.Y(505)),.014,.004,rilievo=.010,x1=.205,apre=aj,visto=lambda P:apre(P)-.05,bump=(700,.2),tris=700)
    tie_=cravatta(h,sf,cra,bv_di(sh.hi),[(212,-4.5,4.5,.001),(218,-7,7,.003),(224,-9.5,9.5,.003),(234,-12,12,.003),(248,-13,13,.0015),(268,-12,12,-.003)]); bt=bv_di(tie_.hi); q=davanti_di(bt,0,float(sf.Y(237))); ND=nodo(h,sf,cra); cl_=Piece(join([rbox(q[0]+V3(-.004,0,.0028),(.0235,.0022,.0014),.0008),ell(q[0]+V3(.010,0,.0040),(.0070,.0040,.0022),lev=2)]),60,flat('#c9a54a'),.25,metal=.95,bump=None); fisso(cl_,W=tie_.w,c=q[0])
    # orologio
    wv=misto(spine_01=.45,spine_02=.55); cy=float(sf.Y(352)); OR,z=orologio(h,bv_di(gi.hi),cy,43.5*k,wv); BG=bottoni(gi,sf,[(0,float(sf.Y(r))) for r in(276,296,401)],.0085,'#2a2622')
    # cappotto
    mR=[(.0,160,228,30),(.05,155,235,30),(.157,135,268,30),(.337,99,322,27),(.45,73,357,23),(.555,52,385,20),(.6,50,388,20)]; mL=[(s,504-x,y,w) for s,x,y,w in mR]; dR=[(s,1095+(252-x),y,w) for s,x,y,w in mR]; dL=[(s,2190-x,y,w) for s,x,y,w in dR]
    W=sf.tab([(638,130,372),(600,133,371),(560,137,367),(490,140,362),(430,143,361),(370,148,355),(310,152,350),(250,152,352),(200,150,354)]); D=[(float(sf.Y(r)),w*k/2) for r,w in((638,200),(580,200),(490,180),(430,176),(370,172),(310,166),(260,150),(215,128))]; D=np.array(sorted(D)); yo=float(sf.Y(636))
    g=giacchetto(h,sf,imp,W,yo,.560,mL,mR,[(0,.075),(.08,.078),(.17,.078),(.27,.076),(.40,.070),(.50,.064),(.565,.058)],D=D,off=.030,agio=.034,apre=apre,collo_m=.017,rilievo=.011,dietro=.5,gonna=True,tris=4200,bump=(520,.35),rough=.95,larghe=.8,piu=.012,extra=schiena(sb,imd,W,dL,dR,.009)); loosen(g,1.0,yo,.09); sfrangia(g,yo,.005); g.fab=3
    ri=[toppa(h,g,sf,vel,[ris],s,.0075,460,spess=.0055) for s in(1,-1)]; c2=bavero(h,g,vel,1.468); [setattr(x,'fab',3) for x in ri+[c2]]
    f1=fascia(h,g,sf,imp,1.,.012,.0030,orlo_y=yo,tris=460); BT=bottoni(g,sf,[((x-252)*k,float(sf.Y(r))) for x,r in((175.5,322),(172,371),(169,420),(326,322),(330,371),(333,420))],.0135)
    # chi non se n'e' mai andato
    A=lambda x,r:((x-252)*k,float(sf.Y(r)),0.); B=lambda x,r:((1095-x)*k,float(sf.Y(r)),0.); M=[(*A(186,578),-.25,0,1,38,1,1.),(*A(319,574),.25,0,1,142,-1,1.),(*B(1042,382),.1,0,-1,40,-1,1.),(*B(1152,388),-.1,0,-1,140,1,1.),(*B(1054,524),.1,0,-1,44,-1,1.),(*B(1136,558),-.1,0,-1,112,1,1.),(.02,float(sf.Y(528)),-.02,-1,0,.10,52,1,1.),(-.02,float(sf.Y(520)),-.06,1,0,-.25,128,-1,1.)]
    MA=aggrappate(h,g,M)
    CR=corona(L,lambda r:L.ey+.010+(136.5-r)*k*.96); F=scollo_pelle(L,L.flesh()); co=colletto(h,sf,cam,open_=.07,spacco=.30,alt=.036,giu=.046,punta=.030,r0=.004,tinta=lambda u,v,C,v0=0.:np.tile(lin('#d3cab0'),(len(u),1))*(1+.05*nz(np.stack([u,v,0*u],1),40))[:,None])
    return F+[calzini(h,'#17161a'),T,sh,tie_,ND,cl_,co,gi,BG,gc]+OR+[polsini(h,.54,.578,.006,'#cfc6ac'),g,f1,*ri,c2,BT]+MA+CR+antinfortunistica('#1b1817','#100e0d','#3a332c',stile='derby',lacci_='#12100f',usura=1.8,k=1.05)
BOSS=dict(direttore=b_direttore,ornella=b_ornella,righetti=b_righetti,nando=b_nando)
TESTE=dict(direttore=testa_direttore,ornella=testa_ornella,righetti=testa_righetti,nando=testa_nando,wanda=testa_wanda,ivo=testa_ivo)
if __name__=='__main__':                         # prova veloce delle sole teste
    pv,*N=sys.argv[1:]
    for n in N:
        reset(); L=TESTE[n](); h=L.h; print(n,'alto %.3f occhi %.3f mento %.3f testa %.3f/%.3f z %.3f'%(L.top,L.ey,h.chin,L.hw,L.hd,L.hz)); print([tuple(round(float(x),3) for x in (y,*misure(h,y))) for y in(.85,.95,1.05,1.15,1.25,1.35)]); y=L.ey-.02
        preview(L.flesh(),f'{pv}/t_{n}_',[((0,y,1.5),(0,y,0),15),((-1.5,y,.02),(0,y,0),15),((1.05,y+.05,1.05),(0,y,0),15),((.8,y+.1,-1.2),(0,y,0),15)][:int(os.environ.get('VISTE',4))],(480,550),10)
