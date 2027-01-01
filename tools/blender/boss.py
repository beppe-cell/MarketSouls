"""I boss dai fogli di riferimento: volto e capelli da tre viste, capi tagliati sulla foto di fronte e di dietro, oggetti modellati a parte."""
from anziani import *
import bmesh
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
    L=testa('ornella',('middleage','caucasian','female'),'bluegreen',30,[(520,50),(538,206),(562,214),(590,238),(600,275),(626,306),(640,345),(655,352),(680,335),(700,320),(722,314),(748,345),(752,395),(765,440),(800,466),(830,470),(900,470),(900,50)],(690,170,820,290),iride='#5d6664',tmax=.013,chioma='#3b2d25',
        age=.46,weight=.02,muscle=.20,size=.95,collo=.022,eyetint=(.72,.70,.66),lash='#2a211c'); h=L.h; m=L.att; kc=V3(0,L.ey-.022,L.hz-L.hd-.022); u=kc-V3(0,L.ey+.012,L.hz); u/=np.linalg.norm(u); fl=lambda p,n:(kc-p)/np.linalg.norm(kc-p)
    ciocca(L,420,lambda P:np.where(np.linalg.norm(P-kc,axis=1)>.050,m(P)-.024,-1.),fl,lambda p:min(.060,np.linalg.norm(p-kc)*.95),'#33271f',5,width=.0070,lift=.02,seg=6,wave=(.05,2.5),coh=.08,off=(.0002,.0016)); ciocca(L,240,lambda P:np.minimum(m(P)-.001,.024-m(P)),fl,.030,'#2a1f19',8,width=.0050,lift=.02,wave=(.05,2.5),coh=.08,off=(.0002,.0012))
    ciocca(L,26,lambda P:np.where((np.abs(m(P))<.007)&(P[:,2]<L.hz+.03),.01,-1.),lambda p,n:V3(.30*np.sign(p[0]),-1,-.25),.055,'#6a5238',9,width=.0026,lift=.30,seg=6,wave=(.25,3.))
    cb=kc+V3(0,-.004,-.004); rb=V3(.034,.034,.028); k_=sub(ell(cb,tuple(rb),lev=4),1); giro_=lambda P:np.arctan2(P[:,1]-cb[1],P[:,0]); displace(k_,lambda P:.0026*np.sin(giro_(P)*2+np.hypot(P[:,0],P[:,1]-cb[1])*330)+.0008*nz(P,160))
    def cc(P,N): a=giro_(P); r=np.hypot(P[:,0],P[:,1]-cb[1]); q=np.stack([np.cos(a+r*60)*.02,np.sin(a+r*60)*.02,r*9],1); t=np.clip(.5+1.1*nz(q,26)+.5*nz(q*V3(1,1,.3),70),0,1)[:,None]; s=np.sin(a*2+r*330); return (lin('#1f1712')*(1-t)+lin('#4d3b2e')*t)*(.72+.28*ss(-1.,.2,s))[:,None]
    L.P.append(Piece(k_,420,cc,.62,w=w_head,bump=(700,.25))); rs=np.random.RandomState(6); D_=rs.normal(0,1,(170,3)); D_[:,2]=-np.abs(D_[:,2])*.9+.25; D_/=np.linalg.norm(D_,axis=1)[:,None]
    L.P.append(Cards(h,bvh_of(k_),[(cb+q*rb,q) for q in D_],lambda p,n:np.cross(V3(0,0,-1),p-cb)-.35*(p-cb)*V3(1,1,0),.046,'#33271f',width=.0060,lift=.0,seg=8,curl=.0,grav=.0,off=(.0001,.0008),seed=6,wave=(.04,3.),coh=.03,tight=9.,w=w_head)); return L
def testa_righetti():
    L=testa('righetti',('middleage','caucasian','male'),'bluegreen',50,[(536,50),(545,196),(562,186),(600,175),(640,232),(608,258),(597,285),(618,305),(622,340),(628,372),(640,382),(652,380),(662,350),(680,333),(700,316),(738,338),(742,380),(738,420),(750,450),(775,468),(800,478),(818,488),(900,488),(900,50)],(690,160,825,300),iride='#5f6664',
        age=.56,weight=-.35,muscle=-.10,collo=.020,eyetint=(.70,.68,.64),lash='#2a221d',morph={'lr:ears/ear-wing-incr':.2}); m=L.att; f=indietro(L,.7)
    ciocca(L,480,lambda P:m(P)-.005,f,.048,'#2c2521',5,width=.0075,off=(.0004,.004),lift=.12); ciocca(L,200,lambda P:m(P)-.004,f,.060,'#4a413a',15,width=.0045,off=(.002,.007),lift=.24,wave=(.3,3.6),grey=.3); ciocca(L,280,lambda P:np.where((np.abs(m(P)-.002)<.005)&(P[:,1]>L.ey+.040),.01,-1.),f,.032,'#3a322c',7,width=.0022,lift=.06,off=(.0,.0012)); return L
def testa_nando():
    L=testa('nando',('middleage','caucasian','male'),'brown',60,[(536,50),(543,205),(560,190),(600,185),(645,215),(620,255),(610,285),(625,305),(632,345),(640,375),(660,382),(672,350),(688,330),(715,318),(750,335),(752,385),(750,425),(765,447),(800,450),(822,460),(900,460),(900,50)],(690,170,835,290),iride='#54493f',
        age=.50,weight=.95,muscle=.45,size=.97,collo=.010,arms=.530,eyetint=(.72,.66,.60),lash='#1b1613',morph={'stomach/stomach-pregnant-incr':.7}); m=L.att; f=indietro(L,.8)
    ciocca(L,380,lambda P:np.minimum(m(P)-.004,L.ey+.050-P[:,1]),f,.024,'#39312b',5,width=.0060,seg=4); return L
def testa_wanda():
    L=testa('wanda',('middleage','african','female'),'brown',70,[(530,50),(545,175),(565,165),(600,185),(620,215),(650,245),(655,280),(680,305),(700,300),(715,285),(755,300),(757,330),(762,380),(765,420),(790,428),(800,415),(900,415),(900,50)],(730,110,845,270),iride='#3e2c22',tmax=.016,
        age=.60,weight=.55,muscle=.25,size=.97,collo=.018,eyetint=(.74,.68,.62),lash='#120e0c'); return L
def testa_ivo():
    L=testa('ivo',('middleage','caucasian','male'),'blue',80,[(515,50),(524,222),(545,207),(570,197),(600,190),(628,222),(612,240),(600,270),(600,290),(622,305),(630,340),(640,365),(655,365),(665,345),(682,330),(712,316),(740,335),(742,380),(745,425),(760,440),(790,455),(818,475),(900,475),(900,50)],(700,170,835,300),iride='#5b605f',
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
    # ogni mano, col suo polsino, e' un pezzo solo: segue la stoffa sotto il palmo senza allungarsi
    KP=[pts(o) for o in PG]; KT=[cKDTree(q) for q in KP]; KW=np.array([np.asarray(wf(q.mean(0)[None]),float)[0] for q in KP]); KC=[pts(o) for o in PC]; KQ=np.concatenate(KP+KC); KI=np.concatenate([np.full(len(q),j) for j,q in enumerate(KP)]+[np.full(len(q),int(np.argmin([t.query(q)[0].mean() for t in KT]))) for q in KC]); KD=cKDTree(KQ); wm=lambda P:KW[KI[KD.query(P)[1]]]
    a,b,s_=lin(col),lin('#3a3733'),lin(polso_); hi=join(PG); lo=copy(hi); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*tris*len(PG)/len(lo.data.polygons))); bakemods(lo); displace(hi,lambda P:.0004*nz(P,220))
    def cm(P,N): v=nz(P,34,2.); cr=ss(.030,.004,np.abs(v))*ss(-.05,.25,nz(P,9,5.)); return mixc(np.tile(a,(len(P),1))*(1+.22*nz(P,26)+.14*nz(P,140))[:,None],b,.70*cr+.30*ss(.12,.45,nz(P,15,8.)))
    m=Piece(hi,tris*len(PG),cm,.88,w=wm,lo=lo,bump=(900,.3)); m.dens=1.25; m.rigido=1; m.presta=.35
    def cc(P,N): return s_*(1+.30*nz(P,60)+.30*nz(P,420))[:,None]*(1-.35*ss(.0,.35,nz(P,18,3.)))[:,None]
    r=Piece(join(PC),260*len(PG),cc,.95,w=wm,bump=(420,.5)); r.rigido=1; r.fab=4; r.dens=1.1; return [segui(m,p,.006),segui(r,p,.006)]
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
def divisa_foto(L,sf,cf,pf,G,sb,cb,pb,Gb,W,M,WB,MB,hem=.90,polso=.565,gonfia=None,y0=.115,cima=440,marchio=True,tris=(1900,3200),alto=1.05):
    """Divisa del collega: calzoni e felpa con stoffa, pieghe e colore del foglio, coste, cuciture e marchio aggiunti nitidi."""
    h=L.h; T=braghe(h,sf,pf,G,y0=y0,top=.985,cima=cima,tris=tris[0],retro=(sb,pb,Gb)); SW=felpa(h,foto=vesti(sf,cf,sb,cb,W,M,WB,MB),hem=hem,polso=polso,gonfia=gonfia,under=[T.guscio],logo_on=marchio,tris=tris[1]); largo(SW,giunta(T),hem-.004,alto); L.tr,L.sw=T,SW[0]; L.o=[L.sw.hi]; return T,SW
# ---------------------------------------------------------------- cinghie, fibbie, borchie
def giunta(*p):
    """Una sola superficie da toccare con le cinghie."""
    V=[];F=[];n=0
    for q in p: o=getattr(q,'hi',q); P=pts(o); V.append(P); F+=[[j+n for j in f.vertices] for f in o.data.polygons]; n+=len(P)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),F)
def tronco(p,lim=.30):
    """Il busto del capo senza maniche: le cinghie sotto l'ascella non devono salire sul braccio."""
    o=copy(p.hi); o.hide_render=True; am=[BN.index(x+q) for q in('_l','_r') for x in('upperarm','lowerarm','hand')]; P=pts(o); k=(np.asarray(p.w(P),float)[:,am].sum(1)>np.interp(P[:,1],[1.22,1.36],[lim,.80]))&(np.abs(P[:,0])>.178); scava(o,lambda _:k); return o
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
    if np.max(larg)>.07 and W is None: w_=wf               # le fasce alte (lombari, imbracature) si piegano con la schiena, non tutte d'un pezzo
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
    g=giacchetto(h,sf,imp,W,yo,.565,mL,mR,[(0,.070),(.08,.070),(.17,.066),(.27,.061),(.40,.056),(.50,.051),(.565,.047),(.62,.046)],D=[(yo,.115),(1.05,.115),(1.2,.120),(1.35,.110)],off=.020,agio=.024,apre=apre,collo_m=.014,rilievo=.012,dietro=.5,tris=3600,bump=(620,.25),rough=.92,larghe=.5,extra=schiena(sb,imd,WB,dL,dR,.010)); g.fab=2; largo([g],giunta(T),yo-.02,1.02)
    ri=[toppa(h,g,sf,imp,[ris],s,.0050,380,spess=.0040) for s in(1,-1)]; c2=bavero(h,g,imp,1.468,alt=.022,off=.0055,W=((0,.040),(.55,.043),(.85,.052),(1,.058)),tris=420,rough=.92); pa=[toppa(h,g,sf,imp,[[(174,331),(191.5,331),(192.5,350),(188,353.5),(177,353.5),(173.5,350)]],s,.0040,90,spess=.0030,dietro=.0) for s in(1,-1)]; bv=bv_di(g.hi)
    # cravatta che finisce tritata
    nd=nodo(h,sf,cra,y1=1.479,y0=1.446); bs=bv_di(sh.hi); cr_=cravatta(h,sf,cra,bs,[(float(738-1.452/k),-4.2,4.2,.001),(164,-5.2,5.2,.003),(178,-6.6,6.6,.003),(194,-8,8,.003),(206,-9.5,9.5,.003),(214,-10.5,10.5,.002)]); w1=misto(spine_01=.35,spine_02=.65); zt=lambda x,y:(lambda q:q[0][2] if q else .10)(davanti_di(bs,x,y)); z1,z2,z3=[max(zt(x,Y(r)) for x in(-.05,0,.05))+p for r,p in((262,.052),(314,.110),(376,.165))]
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
    co=colletto(h,sf,cam,open_=.08,spacco=.22,alt=.032,giu=.040,punta=.022,r0=.004,tinta=lambda u,v,C,v0=0.:np.tile(lin('#cdc7b8'),(len(u),1))*(1+.05*nz(np.stack([u,v,0*u],1),40))[:,None]); co.w=misto(spine_03=.84,neck_01=.16); co.rigido=1; co.presta=.35
    return F+[calzini(h,'#1a1a1d'),T,sh,nd,cr_,co,polsini(h,.545,.590,.006,'#cdc7b8'),g,*ri,*pa,c2]+CA+[ST]+c+fb+BK+TA+TR+[PA]+ST2+[oc]+antinfortunistica('#1a1716','#100e0d','#38322b',stile='derby',lacci_='#12100f',usura=1.2)
def rotx_(d): a=math.radians(d); return np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
def largo(pp,bv,y0,y1,m=.009,zc=-.01):
    """Il fondo di un capo si allarga sopra cio' che copre: spinta orizzontale su una griglia (angolo, quota) uguale per modello fine e leggero, senza punte."""
    from scipy.ndimage import maximum_filter
    na,ny=144,int((y1-y0)/.006)+2; th=np.linspace(-np.pi,np.pi,na,endpoint=False); ys=np.linspace(y0,y1,ny); Rt=np.full((ny,na),np.nan); Rg=np.full((ny,na),9.)
    for i,y in enumerate(ys):
        for j,t in enumerate(th):
            d=V3(math.sin(t),0,math.cos(t)); q=bv.ray_cast(Vector((V3(0,y,zc)+d*.5).tolist()),Vector((-d).tolist()),.5)
            if q[0] is not None: Rt[i,j]=.5-q[3]
    gi=lambda P:((np.arctan2(P[:,0],P[:,2]-zc)+np.pi)/(2*np.pi)*na,(P[:,1]-y0)/(y1-y0)*(ny-1)); ok=lambda P:(P[:,1]>y0-.03)&(P[:,1]<y1)&(np.abs(P[:,0])<.30)&(np.hypot(P[:,0],P[:,2]-zc)<.42)
    P=pts(pp[0].hi); P=P[ok(P)]; a,b=gi(P); np.minimum.at(Rg,(np.clip(np.round(b).astype(int),0,ny-1),np.round(a).astype(int)%na),np.hypot(P[:,0],P[:,2]-zc)); E=np.where(np.isnan(Rt)|(Rg>8),0,np.clip(np.nan_to_num(Rt)+m-Rg,0,.08)); E=maximum_filter(E,(5,3),mode=('nearest','wrap')); E=gaussian_filter(E,(2.4,1.8),mode=('nearest','wrap'))*ss(y1,y1-.05,ys)[:,None]; E=np.concatenate([E,E[:,:1]],1); print('  bordo allargato mm',round(float(E.max())*1e3,1))
    for p in pp:
        for o in {id(x):x for x in(p.hi,p.lo)}.values(): P=pts(o); k=ok(P); a,b=gi(P[k]); e=map_coordinates(E,[np.clip(b,0,ny-1),a],order=1,mode='nearest'); d=np.stack([P[k,0],0*e,P[k,2]-zc],1); P[k]+=d/np.linalg.norm(d,axis=1)[:,None]*e[:,None]; setpts(o,P)
def tornio(c,ax,pr,n=40,cap=(1,1),su=(0,1,0)):
    """Solido di rotazione: profilo (raggio, quota) lungo l'asse ax a partire da c."""
    c,ax=V3(*c),V3(*ax); ax=ax/np.linalg.norm(ax); u=np.cross(su,ax); u=u if np.linalg.norm(u)>1e-3 else np.cross((1,0,0),ax); u/=np.linalg.norm(u); v=np.cross(ax,u); a=np.linspace(0,2*np.pi,n,endpoint=False); return outward(loft([c+ax*z+r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v) for r,z in pr],cap))
def lastra(C,sp,b=.0012,f=lambda P:P):
    """Lamiera sagomata: contorni nel piano xy (il primo pieno, gli altri fori), spessore e smusso; f porta i punti al loro posto."""
    cu=bpy.data.curves.new('lastra','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=sp/2-b; cu.bevel_depth=b; cu.bevel_resolution=1; cu.offset=-b
    for c in C: q=cu.splines.new('POLY'); q.points.add(len(c)-1); [setattr(p,'co',(float(x),float(y),0,1)) for p,(x,y) in zip(q.points,c)]; q.use_cyclic_u=True
    o=bpy.data.objects.new('lastra',cu); bpy.context.scene.collection.objects.link(o); m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V=np.array([v.co[:] for v in m.vertices]); F=[list(p.vertices) for p in m.polygons]; bpy.data.objects.remove(o); q=obj(f(V),F); mod(q,'WELD',merge_threshold=.00005); bakemods(q); return outward(q)
def fitta(o,l):
    """Suddivide i lati piu' lunghi di l senza cambiare la forma: serve ai colori disegnati (strisce, fori) su facce piane."""
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4])
    for _ in range(12):
        E=[e for e in b.edges if e.calc_length()>l]
        if not E: break
        bmesh.ops.subdivide_edges(b,edges=E,cuts=1,use_grid_fill=True); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4])
    b.to_mesh(o.data); b.free(); return o
def dipinto(o,l,tris,*a,**k):
    """Pezzo dalle facce piane con colore disegnato: modello fine suddiviso, leggero preso dalla forma semplice."""
    lo=copy(o); mod(lo,'TRIANGULATE'); bakemods(lo); n=len(lo.data.polygons); t=int(tris*FITTO)
    if n>t: mod(lo,'DECIMATE',ratio=t/n); bakemods(lo)
    return Piece(fitta(o,l),0,*a,lo=lo,**k)
def tubo_fuori(bv,P,r,n=60,giri=30):
    """Linea morbida per i tubi: passa per i punti dati ma resta fuori dai corpi, a distanza r."""
    from scipy.interpolate import PchipInterpolator as I
    from scipy.ndimage import gaussian_filter1d as g1
    P=np.array(P,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; C=I(l,P)(np.linspace(0,l[-1],n)); C=np.concatenate([C[:1],g1(C,2.2,axis=0,mode='nearest')[1:-1],C[-1:]])
    for _ in range(giri):
        for i in range(2,n-2):
            q=bv.find_nearest(Vector(C[i].tolist())); a,m=np.array(q[0]),np.array(q[1]); e=C[i]-a; m=m if m@fuori_da(a[None])[0]>0 else -m; s=np.linalg.norm(e)*np.sign(e@m)
            if s<r: C[i]+=m*(r-s)*.8
        D=g1(C,1.2,axis=0,mode='nearest'); C[1:-1]=C[1:-1]*.4+D[1:-1]*.6
    return C
# ---------------------------------------------------------------- WANDA
def dread(L,bv,n,y_fine,r=.0050,col='#969087',seme=0,passo=.0135):
    """Dreadlock come frange di mocio: ogni ciocca scivola sul cranio, si stacca dove il cranio rientra, cade a piombo e resta fuori da viso, collo e spalle."""
    m=L.att; rs=np.random.RandomState(seme); C=pts(L.cap.hi); C=C[(m(C)>.004)]; rs.shuffle(C); R=[]
    for p in C:
        if not R or ((np.array(R)-p)**2).sum(1).min()>passo**2: R.append(p)
        if len(R)>=n: break
    ct=V3(0,L.top,L.hz+.012); H=[];LO=[]; ey=L.ey
    for j,p in enumerate(R):
        strato=rs.uniform(0,1)**1.5*.010; rr=r*rs.uniform(.82,1.12); yf=y_fine+rs.uniform(-.030,.022); q=bv.find_nearest(Vector(p.tolist())); nn=np.array(q[1]); nn*=1 if nn@(p-V3(0,ey,L.hz))>0 else -1; P=[p-nn*.004,p+nn*(rr*.8)]; d=nn.copy(); p=P[-1]
        for i in range(70):
            q=bv.find_nearest(Vector(p.tolist())); a,no=np.array(q[0]),np.array(q[1]); e=p-a; di=np.linalg.norm(e); c0=V3(0,min(p[1],ey+.03),L.hz if p[1]>1.50 else -.02); no*=1 if no@(a-c0)>0 else -1; di*=1 if e@no>-1e-6 else -1; g=V3(0,-1.,0); g=g+(p-ct)*V3(1,0,1)*(9. if p[1]>L.top-.03 else 1.5)
            if p[2]>L.hz+.045 and p[1]<ey+.095: g[0]+=np.sign(p[0] or 1)*2.6*ss(.082,.050,abs(p[0])); g[2]-=.5
            if di<rr+strato+.006: g=g-no*min(g@no,0)
            d=d*.55+.45*g/(np.linalg.norm(g)+1e-9)+rs.normal(0,.035,3); d/=np.linalg.norm(d); p=p+d*.0068; q=bv.find_nearest(Vector(p.tolist())); a,no=np.array(q[0]),np.array(q[1]); no*=1 if no@(a-c0)>0 else -1; e=(p-a)@no; w=rr*.95+strato*ss(0,8,i)
            if e<w: p=p+no*(w-e)
            P.append(p)
            if p[1]<yf: break
        P=np.array(P); P=gaussian_filter(P,(1.0,0),mode='nearest'); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; f=lambda t:np.stack([np.interp(t*l[-1],l,P[:,i]) for i in range(3)],1); nh=max(8,int(l[-1]/.0055)); t=np.linspace(0,1,nh); fa=rs.uniform(0,9); rad=rr*(1+.17*np.sin(t*l[-1]*620+fa)+.12*np.sin(t*l[-1]*1430+fa*2))*ss(1.03,.90,t)**.5*(.75+.25*ss(0,.10,t)); H.append(tube(f(t),np.maximum(rad,.0008),n=8)); u=[0.]   # anelli fitti dove la ciocca gira attorno al cranio, radi dove cade dritta: con passo unico le curve diventavano spezzate
        while u[-1]<l[-1]-.016: u.append(u[-1]+.012+.020*float(ss(.05,.13,u[-1])))
        u=np.r_[np.array(u)/l[-1],1.]; LO.append(tube(f(u),np.maximum(rr*1.03*ss(1.05,.88,u)**.5,.0010),n=5))
    a=lin(col); cf=lambda P,N:np.tile(a,(len(P),1))*(1+.60*nz(P*V3(1,.5,1),330)+.45*nz(P*V3(1,.10,1),95)+.15*nz(P,30))[:,None]*(.62+.38*ss(L.ey-.16,L.ey+.06,P[:,1]))[:,None]*V3(1.,.985,.95)
    ih,ik=BN.index('Head'),BN.index('neck_01')
    def w(P): W=np.zeros((len(P),len(BN))); b=.45*ss(ey-.05,y_fine,P[:,1]); W[:,ih]=1-b; W[:,ik]=b; return W
    p=Piece(join(H),0,cf,.92,w=w,lo=join(LO),bump=None); p.space='A'; p.rigido=1; p.dens=1.1; print('  dreadlock',len(R),'triangoli',sum(len(f.vertices)-2 for f in p.lo.data.polygons)); return loosen(p,ey-.02,y_fine-.02,.012)
def corrugato(C,r,W,passo=.0062,col='#1b1c1d',lato=6,seg=.024):
    """Tubo corrugato: anelli in rilievo nel modello fine, sezione semplice in quello leggero; i pesi scorrono lungo il tubo."""
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; f=lambda t:np.stack([np.interp(t,l,C[:,i]) for i in range(3)],1); t=np.linspace(0,l[-1],int(l[-1]/(passo/6))); hi=tube(f(t),r*(1-.10*ss(-.2,.7,np.cos(t/passo*2*np.pi))),n=22); u=np.linspace(0,l[-1],max(4,int(l[-1]/seg))); lo=tube(f(u),r*.97,n=lato); tc=cKDTree(C); a=lin(col)
    def cf(P,N): d,i=tc.query(P); return np.tile(a,(len(P),1))*(.45+.75*ss(.90,.985,d/r)+.35*nz(P,60))[:,None]
    def w(P): d,i=tc.query(P,k=2); e=1/(d+1e-5)**2; e/=e.sum(1)[:,None]; return (W[i]*e[:,:,None]).sum(1)
    p=Piece(hi,0,cf,.62,w=w,lo=lo,bump=None); p.space='A'; p.rigido=1; return p
def maschera(L,Y,k):
    """Semimaschera di gomma con naso, guarnizione, valvola di espirazione e due cartucce gialle; cinghie sotto i capelli."""
    h=L.h; bv=corpo(h)['bv']; fz=lambda x,y:(lambda q:q[0][2] if q else L.hz+.06)(davanti_di(bv,x,y)); T=[(108,3.2),(113,6.5),(119,10),(127,14.5),(136,18.5),(145,21.5),(153,22),(161,19.5),(168,14),(173,7)]; ys=np.linspace(Y(108),Y(173),22); wd=np.interp(-ys,[-Y(r) for r,_ in T],[w*k for _,w in T]); zf=np.array([max(fz(x,y) for x in(0,.006,.012)) for y in ys]); nt=zf.argmax(); zf[nt:]=np.maximum(zf[nt:],np.interp(np.arange(nt,22),[nt,17,21],[zf[nt],zf[nt]-.010,zf[21]])); zf=gaussian_filter(zf,1.1)+.013; zs=gaussian_filter(np.array([min(fz(w,y),fz(-w,y)) for y,w in zip(ys,wd)]),1.2); zs=np.minimum(zs,zf-.012); a=np.linspace(0,2*np.pi,40,endpoint=False); c,sn=np.cos(a),np.sin(a); R=[]
    for y,w,z1,z0 in zip(ys,wd,zf,zs): pr=np.abs(sn)**.72; R.append(np.stack([w*np.sign(c)*np.abs(c)**.85,np.full(40,y),np.where(sn>=0,z0+(z1-z0)*pr,z0-.012*np.abs(sn))],1))
    M=outward(loft(R,(1,1))); sub(M,1); b=lambda s_:[(s_*w,y,z+.0035) for y,w,z in zip(ys,wd,zs)]; lip=tube(b(1)+[(0,ys[-1]-.004,zf[-1]-.008)]+b(-1)[::-1]+[(0,ys[0]+.004,zf[0]-.008)]+b(1)[:1],.0050,n=10,cap=(0,0)); GO=[M,lip]; iz=lambda r:float(np.interp(-Y(r),-ys,zf))
    GO.append(tornio((0,Y(160),iz(160)-.012),(0,-.22,1),[(.0205,0),(.0205,.012),(.0192,.0135),(.0192,.0165),(.0200,.018),(.0200,.021),(.0165,.0225),(.0160,.0205),(.0070,.0205),(.0065,.0225),(.001,.0225)])); GO+=[tornio((0,Y(141),iz(141)-.006),(0,.12,1),[(.0125,0),(.0125,.0075),(.0112,.0088),(.0100,.0088),(.0095,.0076),(.001,.0076)])]; GI=[];GU=[];FO=[]
    for s in(1,-1):
        ax=V3(s*.80,-.05,.60); ax/=np.linalg.norm(ax); c0=V3(s*23.5*k,Y(146),iz(146)-.034); GO.append(tornio(c0,ax,[(.0150,-.010),(.0170,.004),(.0170,.010),(.0275,.012),(.0292,.0145),(.0292,.0190),(.0282,.0200),(.0282,.0225),(.0292,.0235),(.0292,.0400),(.0280,.0418),(.0256,.0418),(.0250,.0385),(.001,.0385)],44)); GI.append(tornio(c0,ax,[(.0249,.0375),(.0249,.0392),(.0240,.0398),(.001,.0402)],44)); FO.append((c0+ax*.022,ax))
        for r0,r1 in((131,122),(152,150)): w0=float(np.interp(-Y(r0),-ys,wd)); p0=V3(s*(w0-.004),Y(r0),float(np.interp(-Y(r0),-ys,zs))+.004); g=lambda x,y,z:np.array(bv.find_nearest(Vector((x,y,z)))[0]); GU.append(nastro(bv,None,[p0,g(s*.075,(Y(r0)+Y(r1))/2,L.hz+.055),g(s*.10,Y(r1),L.hz+.01),g(s*.09,Y(r1),L.hz-.04)],.0125,.0015,.0022,lambda P,N,u,v:np.tile(lin('#1c1c1d'),(len(P),1))*(1+.25*nz(P,120))[:,None],tris=60,m=3,W=w_head,centro=lambda P:P-V3(0,L.ey-.02,L.hz)))
    go=lambda P,N:np.tile(lin('#242527'),(len(P),1))*(1+.28*nz(P,45)+.15*nz(P,170))[:,None]*(1+.55*ss(.15,.5,nz(P,34,5.)))[:,None]
    def gi(P,N):
        as_=lambda c,ax:(lambda e1:np.array([(P-c)@e1,(P-c)@np.cross(ax,e1)]))(np.cross(ax,(0,1,0))/np.linalg.norm(np.cross(ax,(0,1,0)))); q=as_(*FO[0]); q2=as_(*FO[1]); u=np.where(P[:,0]>0,q,q2); d=np.hypot(((u[0]/.0062+.5*(np.floor(u[1]/.0054)%2))%1-.5)*.0062,((u[1]/.0054)%1-.5)*.0054); return np.tile(lin('#c9a21c'),(len(P),1))*(1+.22*nz(P,70))[:,None]*(1-.62*ss(.0017,.0011,d))[:,None]*(1-.35*ss(.1,.5,nz(P,40,3.)))[:,None]
    MA=[fisso(Piece(join(GO),1500,go,.58,bump=(380,.10)),osso='Head'),fisso(dipinto(join(GI),.0013,110,gi,.55,bump=None),osso='Head')]; return MA+GU,FO,iz
def spazzole(h,su=.062,S=()):
    """Sotto ogni scarpa un piatto rosso a due dischi con le setole blu: gira sul piede come un pezzo solo."""
    P=np.concatenate([pts(q.hi) for q in S]); OUT=[]
    for sd,s in(('l',1),('r',-1)):
        A=P[(P[:,0]*s>0)]; x=lambda a,b:A[(A[:,2]>a)&(A[:,2]<b),0]; md=lambda q:(q.min()+q.max())/2; t,k0=md(x(.10,.16)),md(x(-.09,-.03)); xz=lambda z:k0+(t-k0)*(z+.06)/.19; c1,c2=V3(xz(.112)+s*.004,0,.112),V3(xz(-.040)+s*.004,0,-.040); r1,r2=.080,.068; mid=(c1*r2+c2*r1)/(r1+r2); K=[]
        for a in np.linspace(0,2*np.pi,96,endpoint=False):
            d=V3(math.cos(a),0,math.sin(a)); f=lambda q:-.016*np.log(np.exp(-(np.linalg.norm(q-c1)-r1)/.016)+np.exp(-(np.linalg.norm(q-c2)-r2)/.016)); lo,hi=0,.25
            for _ in range(24): m=(lo+hi)/2; lo,hi=(m,hi) if f(mid+d*m)<0 else (lo,m)
            K.append((mid+d*lo)[[0,2]])
        pl=lastra([K],.0225,.0035,lambda V:np.stack([V[:,0],su-.0113+V[:,2],V[:,1]],1)); TU=[]; rs=np.random.RandomState(4); NU=[]
        for c,r,o,ro in((c1,r1,c2,0),(c2,r2,c1,r1)):
            for fr in(.90,.68):
                n=int(2*np.pi*r*fr/.0150)
                for i in range(n):
                    a=2*np.pi*(i+rs.uniform(-.1,.1))/n; d=V3(math.cos(a),0,math.sin(a)); b=c+d*r*fr
                    if ro and np.linalg.norm(b-o)<ro*.92: continue
                    e=d*(.016 if fr>.8 else .006); q=lambda y,rr,ee:np.array([b+ee+V3(math.cos(z)*rr,y,math.sin(z)*rr) for z in np.linspace(0,2*np.pi,7,endpoint=False)]); TU.append(outward(loft([q(su-.021,.0042,0*e),q(su*.40,.0062,e*.45),q(.0015+rs.uniform(0,.003),.0084,e)],(0,1))))
            NU.append(tornio((c[0],.010,c[2]),(0,1,0),[(r*.60,0),(r*.60,su-.030)],20,su=(0,0,1)))
        bl=lambda P,N:np.tile(lin('#1f4b98'),(len(P),1))*((1+.9*nz(P*V3(1,.04,1),620))*(.45+.70*ss(.045,.008,P[:,1])))[:,None]*(1-.30*ss(.1,.4,nz(P,26,2.)))[:,None]; ro_=lambda P,N:np.tile(lin('#a32420'),(len(P),1))*(1+.16*nz(P,60)+.12*nz(P,220))[:,None]*(1-.40*ss(.05,.5,nz(P,24,9.)))[:,None]
        bs=join([copy(q.hi) for q in S[:1]]); bvs=bv_di(bs); bpy.data.objects.remove(bs); ce=lambda Q,cx=(t+k0)/2:Q-np.stack([np.full(len(Q),cx),np.full(len(Q),su+.02),Q[:,2]],1); CI=[]
        for z in(.078,.030):
            cx=xz(z); top=lambda x_,z=z:(lambda q:np.array(q[0]) if q[0] is not None else V3(x_,su+.05,z))(bvs.ray_cast(Vector((x_,.45,z)),Vector((0,-1,0)))); lx=.052; pp=[V3(cx-lx,su-.002,z-.012),V3(cx-lx*.92,su+.030,z-.006),top(cx-.022),top(cx),top(cx+.022),V3(cx+lx*.92,su+.030,z-.006),V3(cx+lx,su-.002,z-.012)]; C=gaussian_filter(np.array(pp),(.0,0)); a=np.linspace(0,1,17); from_=np.linspace(0,1,7)
            from scipy.interpolate import PchipInterpolator as I
            C=I(from_,C)(a); C[2:-2]+=np.array([(lambda q:(np.array(q[0])-c)*(1 if (c-np.array(q[0]))@np.array(q[1])<.004 else 0)+np.array(q[1])*(.005 if (c-np.array(q[0]))@np.array(q[1])<.004 else 0))(bvs.find_nearest(Vector(c.tolist()))) for c in C[2:-2]]); C=gaussian_filter(C,(.8,0),mode='nearest'); o=loft([np.stack([c+V3(0,0,q) for q in(-.0095,0,.0095)]) for c in C],(0,0),closed=False); N0=nrm(o); (N0*(pts(o)-V3(cx,su,z))).sum()<0 and o.data.flip_normals(); sub(o,1); solid(o,.0028,1.,0); CI.append(o)
        lo_=join([copy(q) for q in TU+NU]); OUT+=[fisso(q,osso=f'foot_{sd}') for q in(Piece(pl,420,ro_,.55,bump=(300,.12)),Piece(join(TU+NU),0,bl,.70,lo=lo_,bump=None),Piece(join(CI),180,lambda P,N:np.tile(lin('#26231e'),(len(P),1))*(1+.35*nz(P,90))[:,None],.85,bump=(420,.2)))]
    for q in OUT: q.space='T'                    # la scarpa e' in posa a T: il piede la porta in posa di bind, e il piatto con lei
    return OUT
def b_wanda():
    """WANDA delle pulizie: i capelli sono il mocio, i piedi sono spazzole, respira solo dai suoi serbatoi di candeggina."""
    L=testa_wanda(); h=L.h; k=L.ey/(738-108); CX,CB=243,1099; sf=Vista('wanda_corpo.jpg',(0,505),CX,k,738); sb=Vista('wanda_corpo.jpg',(850,1344),CB,k,738,-1); print('  scala',round(k,5)); Y=lambda r:float(sf.Y(r)); X=lambda x:(x-CX)*k; S2=lambda *P:list(P)+specchia(CX,*P); B2=lambda *P:list(P)+specchia(CB,*P)
    no=S2([(166,150),(226,150),(214,196),(186,202),(182,240),(178,304),(160,304),(162,230),(158,180)])+[[(264,210),(306,210),(306,243),(264,243)],[(160,346),(330,346),(330,382),(160,382)],[(284,336),(360,336),(360,410),(284,410)],[(120,330),(180,330),(180,410),(120,410)]]
    cf=sf.stoffa(sf.poli([(205,172),(285,172),(318,186),(352,225),(380,270),(402,314),(364,338),(338,322),(322,292),(319,262),(327,336),(322,402),(166,402),(161,336),(168,262),(164,292),(146,328),(122,338),(84,314),(106,270),(134,225),(168,186)],no=no),trama=(200,214,250,236),fine=4.,morbido=True)
    nb=B2([(1012,130),(1100,130),(1100,215),(1052,215),(1018,186)],[(1008,262),(1046,276),(1046,312),(1008,292)])+[[(1036,195),(1163,195),(1163,335),(1036,335)],[(1006,328),(1192,328),(1192,361),(1006,361)],[(1078,172),(1120,172),(1120,204),(1078,204)]]
    cb=accorda(sb.stoffa(sb.poli([(1055,163),(1143,163),(1172,185),(1208,228),(1238,285),(1254,316),(1214,338),(1186,304),(1180,262),(1180,386),(1018,386),(1018,262),(1012,304),(984,338),(944,316),(960,285),(990,228),(1026,185)],no=nb),fine=4.),cf); cb.T,cb.D=cf.T,cf.D
    pf=sf.stoffa(sf.poli([(248,412),(283,412),(296,474),(328,480),(331,660),(330,679),(273,679),(266,600),(258,500),(245,446)],[(238,412),(188,412),(184,472),(158,480),(155,660),(156,679),(213,679),(220,600),(228,500),(241,446)]),1,sig=26,trama=(276,500,322,560),fine=5.); pb=accorda(sb.stoffa(sb.poli([(1020,392),(1178,392),(1182,500),(1189,690),(1124,690),(1112,560),(1099,456),(1086,560),(1074,690),(1009,690),(1016,500)]),1,sig=26,trama=(1124,480,1172,600),fine=5.),pf)
    W=sf.tab([(400,165,321),(377,167,319),(350,164,323),(325,163,325),(300,165,322),(250,170,316)]); WB=sb.tab([(386,1018,1182),(360,1019,1180),(325,1019,1178),(300,1022,1176),(250,1026,1172)]); M=[(.0,160,205,28),(.1,143,240,28),(.2,128,272,26),(.3,115,305,23),(.36,105,328,19),(.42,97,350,17)]; MB=[(s,CB-(CX-x),y,w) for s,x,y,w in M]; po=.372
    cy=lambda z:Y(355)-10*k*np.clip(np.asarray(z)/.14,-1,1)
    def gonfia(P):
        t=P[:,1]-cy(P[:,2]); g=(-.011*np.exp(-(t/.030)**2)+.017*np.exp(-((t-.060)/.027)**2)+.007*np.exp(-((t+.046)/.017)**2)+.0035*np.exp(-((t-.052)/.03)**2)*np.sin(np.arctan2(P[:,0],P[:,2])*26+3*nz(P,14)))*(np.abs(P[:,0])<.29)
        for sd in 'lr': s,r,a=arm_coord(P,sd); b=(r<.115)*(P[:,0]*(1 if sd=='l' else -1)>0); g+=b*(.0060*np.exp(-((s-.315)/.030)**2)-.0085*ss(.338,.366,s)+.0045*ss(.24,.29,s)*np.sin(s*300+1.4*np.sin(np.radians(a)*2)))
        return g
    T,SW=divisa_foto(L,sf,cf,pf,[(482,257,324),(520,260,326),(600,266,329),(660,273,330),(680,273,330)],sb,cb,pb,[(470,1104,1180),(520,1113,1182),(600,1122,1186),(660,1128,1188),(692,1128,1188)],W,coppia(sf,M),WB,coppia(sb,MB),hem=Y(400),polso=po,gonfia=gonfia,y0=.150,cima=482,marchio=(.102,1.332,1.436,.098),alto=Y(346),tris=(2100,3400)); sw=SW[0]; F=scollo_pelle(L,L.flesh(hands=False)); tb=tronco(sw); bv=giunta(tb); Q=Punti(bv,sf,sb)
    # guanti di gomma: un pezzo solo, dal polpastrello al risvolto sopra la manica
    AR=np.array(h.ARM); ra=lambda s:np.interp(s+.192,AR[:,0],AR[:,4]); s0=.352; PM=pts(sw.hi); sb_=np.arange(.30,.40,.008); rq=[]
    for sd,q in(('l',1),('r',-1)): z=PM[PM[:,0]*q>.2]; s_,r_,_=arm_coord(z,sd); rq.append([np.percentile(r_[(np.abs(s_-x)<.006)&(r_<.12)],97) if ((np.abs(s_-x)<.006)&(r_<.12)).sum()>8 else np.nan for x in sb_])
    rq=np.nanmax(np.array(rq),0); ok_=np.isfinite(rq); rm=lambda s:np.interp(s,sb_[ok_],rq[ok_]); print('  manica raggio mm',np.round(rq*1e3,1).tolist())
    def gonfi(P): s=np.min([np.where(P[:,0]*q>0,arm_coord(P,sd)[0],9.) for sd,q in(('l',1),('r',-1))],0); return .0030+np.maximum(rm(np.maximum(s,s0))+.0035-ra(s),.004)*np.clip((.545-s)/(.545-s0),0,1)**1.25+.0025*np.exp(-((s-s0)/.010)**2)+(.0016*nz(P*V3(1,.5,1),46)+.0010*nz(P,24))*ss(.62,.50,s)
    G=h.part(lambda P,W_:(np.abs(P[:,0])>.192+s0)&(P[:,1]>1.2),lev=3,lolev=2,lo_tris=3000,dens=1.5,rough=.42,bump=(520,.10)); G.image=None; [setpts(o,pts(o)+nrm(o)*gonfi(pts(o))[:,None]) for o in(G.hi,G.lo)]; G.color=lambda P,N:np.tile(lin('#c79a1e'),(len(P),1))*(1+.16*nz(P,40)+.10*nz(P,150))[:,None]*(1-.42*ss(.0,.42,nz(P,17,4.)))[:,None]*(1-.25*ss(.2,.5,nz(P,60,8.)))[:,None]; OR=[]
    for sd,q in(('l',1),('r',-1)):
        P=pts(G.hi); P=P[P[:,0]*q>0]; s_,r_,a_=arm_coord(P,sd); k_=s_<s_.min()+.0035; ab=np.clip(((a_[k_]+180)/15).astype(int),0,23); C=np.array([P[k_][ab==z].mean(0) for z in range(24) if (ab==z).any()]); C=gaussian_filter(np.concatenate([C[-3:],C,C[:3]]),(1.,0))[3:-3]; OR.append(tube(np.concatenate([C,C[:1]]),.0030,n=8,cap=(0,0)))
    OR=Piece(join(OR),220,G.color,.42,w=lambda P:pesi_corpo(h,P),bump=None); OR.space='A'
    # imbracatura, cintura
    web=lambda c:(lambda P,N,u,v:np.tile(lin(c),(len(P),1))*(1+.10*np.sign(np.sin(u*2600))+.10*np.sign(np.sin(v*34))+.35*nz(P,40))[:,None]*(1+.5*ss(.80,1.,np.abs(v))*np.clip(.5+nz(P,60),0,1))[:,None]); ST=[nastro(bv,sw,[Q.b(CB-s*45,214),Q.b(CB-s*52,186),Q.su(s*.150,-.045),Q.su(s*.158,.0),Q.f(CX+s*68,186),Q.f(CX+s*72,212),Q.f(CX+s*75,240),Q.f(CX+s*75,270),Q.f(CX+s*73,298),Q.l(s*.19,Y(312),.0),Q.b(CB-s*76,300),Q.b(CB-s*62,304)],.040,.0035,.0032,web('#2f2e28'),tris=360) for s in(1,-1)]
    pla=lambda P,N:np.tile(lin('#17181a'),(len(P),1))*(1+.3*nz(P,90))[:,None]; FB=[]
    for q,s in zip(ST,(1,-1)): i=lungo(q,Q.f(CX+s*75,236)); c=q.C[i]+q.N_[i]*(q.alza[i]+.002); R=np.stack([q.B_[i],q.T_[i],q.N_[i]],1); O=[rbox((0,0,.0015),(.0235,.0150,.0035),.0015),rbox((0,.0085,.005),(.0225,.0030,.0030),.001),rbox((0,-.0085,.005),(.0225,.0030,.0030),.001)]; [setpts(o,pts(o)@R.T+c) for o in O]; FB.append(fisso(Piece(join(O),90,pla,.45,bump=None),W=lambda P,q=q,i=i:q.WC[[i]*len(P)],c=c))
    BE=nastro(bv,sw,[(lambda d:np.array(bv.ray_cast(Vector((V3(0,float(cy(.14*d[2])),-.01)+d*.5).tolist()),Vector((-d).tolist()))[0]))(V3(math.sin(a),0,math.cos(a))) for a in np.linspace(0,2*np.pi,20,endpoint=False)],.060,.0035,.0050,web('#1f1f1d'),chiuso=True,tris=700,giri=5,rig=.008); i=lungo(BE,Q.f(CX,366)); c=BE.C[i]+BE.N_[i]*(BE.alza[i]+.003); n=BE.N_[i]*V3(0,1,1); n/=np.linalg.norm(n); R=np.stack([(1,0,0),np.cross(n,(1,0,0)),n],1); O=[rbox((0,0,.003),(.030,.027,.0065),.003),rbox((-.040,0,.0015),(.012,.030,.0050),.002),rbox((.040,0,.0015),(.012,.030,.0050),.002),rbox((0,.012,.0095),(.020,.0045,.0020),.0012),rbox((0,-.012,.0095),(.020,.0045,.0020),.0012)]; [setpts(o,pts(o)@R.T+c) for o in O]; FB.append(fisso(Piece(join(O),200,pla,.40,bump=None),W=lambda P:BE.WC[[i]*len(P)],c=c))
    # serbatoi
    zb=min(np.array(Q.b(x,r))[2] for x in(1060,1099,1138) for r in(215,260,320)); zt=zb-.014-24*k; TK=[];CA=[];BA=[]; ov=lambda y,a,b,cx,n=40,e=.80:np.stack([cx+a*np.sign(np.cos(t_:=np.linspace(0,2*np.pi,n,endpoint=False)))*np.abs(np.cos(t_))**e,np.full(n,y),zt+b*np.sign(np.sin(t_))*np.abs(np.sin(t_))**e],1); y0,y1=Y(329),Y(212); wx,wz=27.0*k,23.5*k
    for s in(1,-1):
        cx=s*29.5*k; TK.append(outward(loft([ov(y0+dy*(1 if u<.5 else 0)+(y1-y0)*u-(dy if u>.5 else 0),wx*f,wz*f,cx) for u,dy,f in((0,0,.72),(0,.003,.86),(0,.011,.96),(0,.022,1.),(0,.10,1.),(1,.055,1.),(1,.034,.985),(1,.020,.92),(1,.009,.80),(1,.002,.62),(1,0,.45))],(1,1)))); a=np.linspace(0,2*np.pi,96,endpoint=False); rg=lambda y,r,g=0.:np.stack([cx+(r+g*np.sign(np.sin(a*24)))*np.cos(a),np.full(96,y),zt+(r+g*np.sign(np.sin(a*24)))*np.sin(a)],1); CA.append(outward(loft([rg(y1-.004,.029),rg(y1,.0295,.0008),rg(y1+.024,.0290,.0008),rg(y1+.027,.0265),rg(y1+.027,.0205),rg(y1+.040,.0200),rg(y1+.040,.012)],(1,1))))
    for r0 in(245,301):
        a=np.linspace(0,2*np.pi,72,endpoint=False); hx,hz_=29.5*k+wx+.0025,wz+.0025; e=.42; ring=lambda y,g:np.stack([(hx+g)*np.sign(np.cos(a))*np.abs(np.cos(a))**e,np.full(72,y),zt+(hz_+g)*np.sign(np.sin(a))*np.abs(np.sin(a))**e],1); b=loft([ring(Y(r0)+q,0) for q in(-.016,-.005,.005,.016)],(0,0)); outward(b); solid(b,.0035,1.,0); BA+=[b,rbox((0,Y(r0),zt-hz_-.0052),(22*k,.0185,.0040),.0015),tornio((0,Y(r0),zt-hz_-.009),(0,0,-1),[(.0065,0),(.0065,.0022),(.0050,.0032),(.001,.0032)],16)]
    BA+=[rbox((0,(y0+y1)/2-.004,zb-.008),(46*k,(y1-y0)/2-.012,.0055),.004),tube([(-.026,y1-.012,zt+.02),(-.026,y1+.014,zt+.01),(-.014,y1+.024,zt+.005),(.014,y1+.024,zt+.005),(.026,y1+.014,zt+.01),(.026,y1-.012,zt+.02)],.0055,n=10,smooth=18)]
    tk=lambda P,N:np.tile(lin('#c8c6bc'),(len(P),1))*(1+.05*nz(P,22))[:,None]*(1-.60*ss(.12,.50,nz(P*V3(1,.55,1),20,3.)+.45*nz(P,110)))[:,None]*mixc(np.ones((len(P),3)),V3(.62,.55,.40),.75*ss(y0+.10,y0,P[:,1]+.05*nz(P,30))); PZ=[fisso(q,osso='spine_03') for q in(Piece(join(TK),620,tk,.45,bump=(260,.08)),Piece(join(CA),420,pla,.55,bump=None),Piece(join(BA),700,lamiera('#33322e','#4a2a18',.35),.60,metal=.25,bump=(300,.12)))]
    MA,FO,iz=maschera(L,Y,k); HO=[]; bh=giunta(sw,*ST); Qh=Punti(bh,sf,sb); hd=w_head(V3(0,1.6,0)[None])[0]; sp=w_bone('spine_03')(V3(0,1.3,0)[None])[0]
    for (c0,ax),s in zip(FO,(1,-1)):
        sh=lambda x,z:Qh.su(s*x,z)+V3(0,.026,0); f0=c0+ax*.012+V3(0,-.018,0); pp=[f0,f0+V3(s*.004,-.028,.004),V3(s*42*k,Y(183),iz(160)+.004),V3(s*54*k,Y(195),max(iz(160)-.030,Q.f(CX+54,195)[2]+.026)),V3(s*68*k,Y(188),Q.f(CX+68,188)[2]+.030),sh(.186,.030),sh(.182,-.025),sh(.150,-.085),V3(s*38*k,Y(168),zt+.040),V3(s*31.5*k,Y(178),zt+.006),V3(s*29.5*k,Y(192),zt),V3(s*29.5*k,y1+.030,zt)]; C=tubo_fuori(bh,pp,.0215); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; u=ss(.05,.62,l/l[-1])[:,None]; HO.append(corrugato(C,.0178,hd*(1-u)+sp*u))
    # mocio: pinza e manico sulla testa
    RO=lambda P,N:np.tile(lin('#b3211d'),(len(P),1))*(1+.10*nz(P,40)+.08*nz(P,200))[:,None]*(1-.35*ss(.15,.5,nz(P,24,7.)))[:,None]; hz=L.hz+.004; g=lambda x,r:(x*k,Y(r)); cer=lambda x,r,q,n=24:[(x*k+q*math.cos(t),Y(r)+q*math.sin(t)) for t in np.linspace(0,2*np.pi,n,endpoint=False)]; Fz=lambda V:np.stack([V[:,0],V[:,1],hz+V[:,2]],1)
    PI=[lastra([[g(-39,50),g(-38,42),g(-12,26),g(12,26),g(38,42),g(39,50)],cer(-13.5,40.5,.0105),cer(13.5,40.5,.0105)],.013,.002,Fz),rbox((0,Y(47.5),hz),(39*k,.0070,.0145),.003)]+[rbox((s*38*k,Y(61),hz),(.0085,13*k,.0140),.003) for s in(1,-1)]+[rbox((s*36*k,Y(73),hz),(.013,.0045,.0125),.002) for s in(1,-1)]+[tornio((0,Y(50),hz),(0,1,0),[(.0225,0),(.0225,.030),(.0200,.034),(.0200,.062),(.0218,.064),(.0218,.098),(.0205,.101),(.0165,.101)],40,su=(0,0,1))]+[rbox((.0222*math.cos(t),Y(50)+.081,hz+.0222*math.sin(t)),(.0022,.015,.0022),.0008) for t in np.linspace(0,2*np.pi,14,endpoint=False)]; MO=[Piece(join(PI),900,RO,.42,bump=(300,.06)),Piece(tornio((0,Y(50)+.06,hz),(0,1,0),[(.0158,0),(.0158,.335),(.0165,.336),(.0165,.350),(.0140,.356),(.001,.357)],28,su=(0,0,1)),120,lambda P,N:np.tile(lin('#8f9294'),(len(P),1))*(1+.18*nz(P*V3(3,.1,3),200)+.12*nz(P,40))[:,None],.35,metal=.8,bump=None)]; [fisso(q,osso='Head') for q in MO]
    DR=[] if L.cap is None else [dread(L,giunta(L.cap,F[0],tb,SW[1]),190,Y(163),seme=5,passo=.0122)]
    # spruzzino e straccio alla cintura
    wp=misto(pelvis=.75,spine_01=.25); d=V3(-.30,0,.95); d/=np.linalg.norm(d); bl=giunta(tb,T,BE); hit=lambda y,d_:np.array(bl.ray_cast(Vector((V3(0,y,-.01)+d_*.6).tolist()),Vector((-d_).tolist()))[0]); t_=np.cross((0,1,0),d); c=V3(X(162),0,0); c=c+d*(max((np.array(q[0])-c)@d for q in(bl.ray_cast(Vector((c+t_*x+V3(0,Y(r),0)+d*.6).tolist()),Vector((-d).tolist())) for x in(-.05,-.025,0,.025,.05) for r in(350,375,400,430,460)) if q[0] is not None)+.040); loc=lambda V:c*V3(1,0,1)+np.outer(V[:,0],t_)+np.outer(V[:,1],(0,1,0))+np.outer(V[:,2],d); se=lambda y,a,b,cx=0.,cz=0.,n=36,e=.62:np.stack([cx+a*np.sign(np.cos(q_:=np.linspace(0,2*np.pi,n,endpoint=False)))*np.abs(np.cos(q_))**e,np.full(n,y),cz+b*np.sign(np.sin(q_))*np.abs(np.sin(q_))**e],1); pose=lambda o:(setpts(o,loc(pts(o))),outward(o))[1] or o
    BO=pose(loft([se(Y(r),a,b,cx) for r,a,b,cx in((462,.040,.024,0),(461,.0465,.030,0),(457,.049,.032,0),(430,.048,.032,0),(410,.044,.031,.001),(400,.037,.028,.002),(393,.027,.023,.003),(388,.0185,.0185,.003),(385,.0195,.0195,.003),(381,.0170,.0170,.003),(378,.0190,.0190,.003),(374,.0165,.0165,.003))],(1,1))); BL=[pose(loft([se(Y(r),a,a,.003,e=1.) for r,a in((375,.0195),(374,.0205),(366,.0205),(365,.0190))],(1,1)))]; hx=lambda P,r,**q:pose(tube(P,r,**q)); TE=[pose(loft([se(Y(r),a,b,cx,e=.55) for r,a,b,cx in((366,.015,.0135,.002),(360,.017,.0140,.0),(354,.033,.0145,-.008),(348,.037,.0140,-.010),(345,.033,.0110,-.008))],(1,1)))]; tv=1 if t_[0]>0 else -1
    BL+=[hx([(tv*.016,Y(357),0),(tv*.030,Y(362),0),(tv*.034,Y(370),0),(tv*.033,Y(379),0),(tv*.040,Y(387),0)],[.0075,.0070,.0060,.0055,.0040],n=10,flat=.6,up=(0,0,1),smooth=14),hx([(tv*.024,Y(350),0),(tv*.046,Y(350),0)],[.0105,.0090],n=14)]; bp=lambda P,N:np.tile(lin('#b9bab4'),(len(P),1))*(1+.06*nz(P,30))[:,None]*(1-.55*ss(.05,.45,nz(P,26,6.)+.4*nz(P,120)))[:,None]; BT=[fisso(q,W=wp) for q in(Piece(join([BO]+TE),620,bp,.40,bump=(260,.06)),Piece(join(BL),200,lambda P,N:np.tile(lin('#23408f'),(len(P),1))*(1+.15*nz(P,60))[:,None],.40,bump=None),Piece(pose(rbox((0,Y(385),-.040),(.022,.080,.0035),.002)),40,pla,.8,bump=None))]
    d2=V3(X(317),0,.095); d2/=np.linalg.norm(d2); rs=np.random.RandomState(2); R=[]; nu,nv=41,34
    for j in range(nv):
        v=j/(nv-1); row=[]
        for i_ in range(nu):
            u=i_/(nu-1)*2-1; fa=math.cos(u*9.6+.5+.9*v)*(.62+.38*math.sin(u*3.1+1.)); w=.052+.040*v; a=u*w/.20; dd=V3(d2[0]*math.cos(a)-d2[2]*math.sin(a),0,d2[2]*math.cos(a)+d2[0]*math.sin(a)); lun=.270+.075*math.cos(u*2.6-1.)-.05*abs(u)+.014*math.sin(u*9); y=Y(338)-v*lun; q=hit(y,dd) if v>.02 else hit(Y(341),dd); r=(q-V3(0,0,-.01))@dd; row.append((dd,y,r,fa))
        R.append(row)
    ra_=np.array([[x[2] for x in r] for r in R]); ra_=np.maximum(gaussian_filter(np.maximum.accumulate(ra_*1.0-np.linspace(0,.05,nv)[:,None],0)+np.linspace(0,.05,nv)[:,None],(2,2)),ra_); G2=[[V3(0,x[1],-.01)+x[0]*(ra_[j,i_]+.014+(.0055+.0155*(j/(nv-1))**.8)*(1+x[3])) for i_,x in enumerate(r)] for j,r in enumerate(R)]; o=loft([np.array(r) for r in G2],(0,0),closed=False)
    if (nrm(o)@d2).mean()<0: o.data.flip_normals()
    sub(o,1); setpts(o,pts(o)+nrm(o)*(.0016*nz(pts(o),70)+.0007*nz(pts(o),260))[:,None]); solid(o,.0035,0.,1); SC=Piece(o,760,lambda P,N:np.tile(lin('#77726a'),(len(P),1))*(1+.16*nz(P,90)+.16*nz(P,320))[:,None]*(1-.35*ss(.0,.45,nz(P,18,2.)))[:,None],.97,w=lambda P:pesi_corpo(h,P*V3(.96,1,.96)),bump=(620,.35)); SC.space='A'; SC.scosta=.010; loosen(SC,Y(350),Y(465),.030)
    # scarpe rialzate sulle spazzole: un solo pezzo col piede, morbide solo verso il polpaccio
    SU=.062; S=antinfortunistica('#4a4338','#3b352c','#5a5246',usura=1.4,k=1.02)
    for q in S:
        for o in {id(x):x for x in(q.hi,q.lo)}.values(): setpts(o,pts(o)+V3(0,SU,0))
        sposta=lambda f:(lambda P,*a:f(P-V3(0,SU,0),*a)) if callable(f) else f; q.color=sposta(q.color); q.gloss=sposta(q.gloss); q.rough=sposta(q.rough)
        def wq(P): W_=np.zeros((len(P),len(BN))); b=.85*ss(.120,.180,P[:,1]); l_=P[:,0]>0; [W_.__setitem__((slice(None),BN.index(n+z)),np.where(l_==(z=='_l'),v,0)) for z in('_l','_r') for n,v in(('foot',1-b),('calf',b))]; return W_
        q.w=wq; q.rigido=1
    return F+[T]+SW+[G,OR]+ST+FB+[BE]+PZ+HO+MA+MO+DR+BT+[SC]+S+spazzole(h,SU,S)
# ---------------------------------------------------------------- NANDO
def assi_braccio(sd):
    """Sistema dell'avambraccio in posa: gomito, direzione verso il polso, fuori, davanti."""
    a,e,w=arm_axis(sd); d=(w-e)/np.linalg.norm(w-e); f=V3(0,0,1)-d*d[2]; f/=np.linalg.norm(f); o=np.cross(d,f); o*=1 if o[0]*(1 if sd=='l' else -1)>0 else -1; return a,e,d,o,f,np.linalg.norm(e-a)
def asse(sd,s):
    a,e,d,o,f,l1=assi_braccio(sd); return a+(e-a)/l1*s if s<l1 else e+d*(s-l1)
def spago(bv,capo_,punti,r=.0024,chiuso=False,W=None,centro=fuori_da,col='#c3ab7e',affonda=.35,tris=10,passo=.014,giri=16):
    """Spago ritorto a tre capi teso sulla stoffa: stessa linea delle cinghie, ma tondo e mezzo affondato."""
    from scipy.ndimage import gaussian_filter1d as g1
    q=nastro(bv,capo_,punti,.004,0.,.001,lambda P,N,u,v:P*0+.5,chiuso=chiuso,m=3,tris=2,giri=giri,W=W,centro=centro,passo=passo,rig=.008); C=q.C+q.N_*(r*(1-affonda)+np.maximum(q.alza-.001,0)*.6)[:,None]; N,B,T=q.N_,q.B_,q.T_; n=len(C); [bpy.data.objects.remove(o) for o in(q.hi,q.lo)]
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
    E=gaussian_filter(E,(2.0,1.4)); E=np.maximum(E,gaussian_filter(np.maximum(E,D),(1.,1.)))+.0115; hw=np.array(sorted((float(sf.Y(r)),w*k) for r,w in B)); n=49; u=np.linspace(-1,1,n); R=[]
    for i,y in enumerate(ys):
        c=np.stack([E[i]*np.sin(th),np.full(len(th),y),zc+E[i]*np.cos(th)],1); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; l-=np.interp(0,th,l); w=np.interp(y,hw[:,0],hw[:,1]); X=np.maximum.accumulate(np.where(th>0,c[:,0],0)); x_=X[th>0]; l_=l[th>0]; full=x_.max()*.985; ext=l_[min(np.searchsorted(x_,min(w,full)),len(l_)-1)] if w<full else l_[np.argmax(x_)]+(w-full); a=u*ext; R.append(np.stack([np.interp(a,l,c[:,j]) for j in range(3)],1))
    o=loft(R,(0,0),closed=False)
    if nrm(o)[:,2].mean()<0: o.data.flip_normals()
    sub(o,2); o0=copy(o); orlo(o,.0022,.008)
    def fix(P,W): return gonna_w(P,W,1.04,.80,.05)      # telo corto e chiuso davanti: segue le cosce quasi per intero, cosi' la spinta di src/legs.js resta piccola
    def colfn(P,N,W):
        p=sf.px('f',P[:,0]*.985,P[:,1]); C,d=camp(cl,p); C,d=triplo(cl,p,P,N,C,d); go=np.zeros(len(P))
        for A in pieghe:
            q=np.array([[(x-sf.cx)*k,float(sf.Y(r))] for x,r in A]); m=np.full(len(P),9.)
            for a,b in zip(q[:-1],q[1:]): e=b-a; t=np.clip(((P[:,:2]-a)@e)/(e@e),0,1); m=np.minimum(m,np.linalg.norm(P[:,:2]-a-t[:,None]*e,axis=1))
            go+=(-.0042*np.exp(-(m/.0055)**2)+.0030*np.exp(-((m-.017)/.010)**2))*(P[:,2]>0)
        disp=.017*np.clip(d,-.22,.2)+.0008*nz(P,34)+go; q_=np.array([(lambda q:q[3]-.03 if q[0] is not None else 9.)(sotto_.ray_cast(Vector((a+b*.03).tolist()),Vector((-b).tolist()),.075)) for a,b in zip(P,N)]); fu=(N*V3(1,0,1)*(P-V3(0,0,zc))).sum(1)>0; disp=np.where(fu,np.maximum(disp,np.minimum(.0035-q_,.012)),disp); return C*(1+.07*nz(P*V3(1,.4,1),160))[:,None]*(1-.35*np.exp(-((P[:,1]-yb-.016)/.0012)**2)-.35*np.exp(-((P[:,1]-yt+.020)/.0012)**2))[:,None],disp
    p=capo(h,o,o0,tris,colfn,.90,(560,.18),22,fix); p.dens=1.2; p.scosta=.012; return loosen(p,.98,yb,.055)   # le cosce lo spingono fuori (src/legs.js): senza, il ginocchio lo buca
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
    Q=[Piece(join(LE),620,cu_,.55,bump=(420,.25)),Piece(join(FI+CH),260,flat('#8d7a4e'),.32,metal=.9,bump=None),Piece(join(AC+[ve]+rig+KN+MA+[PG,PB]),1500,AZ,.34,metal=.88,bump=(300,.08)),Piece(BL,520,lama,.22,metal=.95,bump=None),Piece(IM,90,flat('#121213'),.35,bump=None)]; [setattr(p,'intero',L(.08,0,0)) for p in Q]; return [fisso(p,osso='lowerarm_r') for p in Q]
def bustina(L,Y,fili=(76,92,44,60)):
    """Bustina di carta da banco: fascia che avvolge i capelli, alta davanti e bassa dietro, colmo morbido in mezzo, filo rosso a V."""
    hz=L.hz; bv=L.cap.base if L.cap is not None else corpo(L.h)['bv']; n=48; ph=np.linspace(0,2*np.pi,n,endpoint=False); r=[]
    for a in ph:
        d=V3(math.sin(a),0,math.cos(a)); m=[]
        for y in np.linspace(Y(fili[1]),Y(fili[2])-.012,7): q=bv.ray_cast(Vector((V3(0,y,hz)+d*.3).tolist()),Vector((-d).tolist())); m.append(.3-q[3] if q[0] is not None else 0)
        r.append(max(m))
    r=np.array(r); sk=L.skull(Y(80)); rs_=np.interp(ph,*zip(*sorted(zip(np.arctan2(sk[:,0],sk[:,2]-hz)%(2*np.pi),np.hypot(sk[:,0],sk[:,2]-hz)))),period=2*np.pi); r=np.maximum(r,rs_); r=np.maximum(gaussian_filter(r,1.6,mode='wrap'),r); r=gaussian_filter(r,1.,mode='wrap')+.0050; b=np.stack([r*np.sin(ph),0*r,r*np.cos(ph)],1); zf,zb=b[:,2].max(),b[:,2].min(); u=(b[:,2]-zb)/(zf-zb); y0=Y(fili[1])+(Y(fili[0])-Y(fili[1]))*ss(0,1,u); y1=Y(fili[3])+(Y(fili[2])-Y(fili[3]))*u**.8; R=[]
    for t,kx,kz in((0,1.,1.),(.02,1.008,1.008),(.35,1.,1.018),(.70,.965,1.035),(.96,.92,1.050),(1.,.900,1.046)): R.append(np.stack([b[:,0]*kx,y0+(y1-y0)*t,hz+b[:,2]*kz],1))
    for kx,kz,e in((.80,1.02,.006),(.56,.97,.0115),(.28,.92,.0150),(.06,.87,.0160)): R.append(np.stack([b[:,0]*kx,y1+e*(.35+.65*np.sin(np.pi*np.clip(u,0,1))**.6),hz+b[:,2]*kz],1))
    o=loft(R,(0,1)); outward(o); sub(o,2); setpts(o,pts(o)+nrm(o)*(.0012*nz(pts(o)*V3(1,.6,1),26)+.0006*nz(pts(o),90))[:,None]); solid(o,.0012,-1.,0); B0=np.interp
    fl=np.radians([0,10,26,42,70,110,150,170,180]); ft=[.05,.30,.74,.86,.92,.82,.62,.48,.38]
    def cf(P,N): v=np.clip((P[:,2]-hz-zb)/(zf-zb),0,1); a=Y(fili[1])+(Y(fili[0])-Y(fili[1]))*ss(0,1,v); c=Y(fili[3])+(Y(fili[2])-Y(fili[3]))*v**.8; p=np.abs(np.arctan2(P[:,0],P[:,2]-hz)); d=(P[:,1]-a)-(c-a)*np.interp(p,fl,ft); g=np.gradient(np.interp(np.linspace(0,np.pi,181),fl,ft),np.pi/180); d=d/np.sqrt(1+(np.interp(p,np.linspace(0,np.pi,181),g)*.085/.095)**2); C=np.tile(lin('#dddbd5'),(len(P),1))*(1+.05*nz(P,40)+.04*nz(P,200))[:,None]; C=mixc(C,lin('#a8221d'),ss(.0019,.0011,np.abs(d))*(np.hypot(P[:,0],P[:,2]-hz)>.055)); return mixc(C,lin('#a89a78'),.45*ss(.18,.5,nz(P,14,6.)))
    p=dipinto(o,.0022,560,cf,.82,w=w_head,bump=(500,.12)); p.orlo=lambda P:Y(fili[1])+(Y(fili[0])-Y(fili[1]))*ss(0,1,np.clip((P[:,2]-hz-zb)/(zf-zb),0,1)); return p
def retina(L,Y,giu,sopra):
    """Retina bianca sulla nuca: maglia a rombi in rilievo sopra i capelli."""
    o=copy(L.cap.hi) if L.cap is not None else None
    if o is None: return []
    o.hide_render=False; hz=L.hz; f=lambda P:np.minimum(np.minimum(hz+.018-P[:,2],P[:,1]-giu),sopra.orlo(P)+.016-P[:,1]); scava(o,lambda P:f(P)<-.004); isola(o); P=pts(o); N=nrm(o); c=P-V3(0,L.ey+.01,hz); N=np.where(((N*c).sum(1)<0)[:,None],-N,N); setpts(o,P+N*.0075); mod(o,'SMOOTH',iterations=10,factor=.5); bakemods(o); lo=copy(o); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*620/len(lo.data.polygons))); bakemods(lo); sub(o,1); q=lambda P:(np.arctan2(P[:,0],hz+.01-P[:,2])*.105,P[:,1]-.35*P[:,2]); r=lambda P:(lambda a,b:np.maximum(np.exp(-((((a+b)/.0105+.5)%1-.5)*.0105/.0011)**2),np.exp(-((((a-b)/.0105+.5)%1-.5)*.0105/.0011)**2)))(*q(P)); setpts(o,pts(o)+nrm(o)*(.0011*r(pts(o)))[:,None]); return [Piece(o,620,lambda P,N:mixc(np.tile(lin('#1c1714'),(len(P),1))*(1+.4*nz(P*V3(3,1,1),160))[:,None],lin('#cfccc4'),r(P)),.8,w=w_head,lo=lo,bump=None)]
def guanto_maglia(h):
    """Guanto antitaglio di anelli d'acciaio, mano sinistra, con cinturino e fibbia."""
    p=h.part(lambda P,W:(P[:,0]>.675)&(P[:,1]>1.2),lev=4,lolev=1,lo_tris=1500,dens=1.7,rough=.42,metal=.62,bump=None); p.image=None; q=2*np.pi/.0042; m=lambda P:.5+.5*np.sin(P[:,0]*q)*np.sin((P[:,1]+P[:,2]*.8)*q)*np.where((P[:,0]*q/np.pi%2)<1,1,1); P=pts(p.hi); setpts(p.hi,P+nrm(p.hi)*(.0026+.0011*m(P))[:,None]); setpts(p.lo,pts(p.lo)+nrm(p.lo)*.0031); p.color=lambda P,N:np.tile(lin('#7d7e80'),(len(P),1))*(.42+.85*m(P))[:,None]*(1+.2*nz(P,40))[:,None]
    a,e,d,o_,f,l1=assi_braccio('l'); T=np.array(h.ARM); s=.505; r=float(np.interp(s+.192,T[:,0],T[:,4]))+.0065; R=lambda x,k:np.array([e+d*(s+x-l1)+(o_*math.cos(t)+f*math.sin(t))*r*k for t in np.linspace(0,2*np.pi,28,endpoint=False)]); B=loft([R(-.011,1.),R(.011,1.02)],(0,0)); outward(B); sub(B,1); solid(B,.0022,1.,1); c=e+d*(s-l1)+(o_*.80+f*.60)*(r+.004); n=o_*.8+f*.6; t=np.cross(n,d); Rm=np.stack([t,d,n],1); K=rbox((0,0,0),(.0125,.0125,.0030),.0018); setpts(K,pts(K)@Rm.T+c); K2=rbox((0,0,.003),(.0050,.0085,.0018),.0010); setpts(K2,pts(K2)@Rm.T+c); return [p,fisso(Piece(join([B,K,K2]),260,lambda P,N:np.tile(lin('#9a9ca0'),(len(P),1))*(1+.25*nz(P,90))[:,None],.30,metal=.9,bump=None),osso='lowerarm_l')]
def b_nando():
    """NANDO del banco gastronomia: legato come un arrosto, con l'affettatrice al posto dell'avambraccio."""
    L=testa_nando(); h=L.h; k=L.ey/(738-98); sf=Vista('nando_corpo.jpg',(0,505),258,k,738); sb=Vista('nando_corpo.jpg',(850,1344),1088,k,738,-1); print('  scala',round(k,5)); Y=lambda r:float(sf.Y(r)); X=lambda x:(x-258)*k
    GR=[(217,207),(300,207),(318,230),(326,270),(338,310),(353,345),(359,450),(363,560),(152,560),(157,450),(163,345),(180,310),(192,270),(200,230)]; SPF=[[(170,250),(200,234),(225,230),(290,231),(320,234),(348,250)],[(168,287),(222,274),(270,271),(325,279),(350,288)],[(168,308),(258,327),(350,350)],[(168,350),(258,327),(350,308)],[(165,356),(195,380),(250,388),(310,385),(354,356)]]; gr_=lambda L_,w=3.5:[(x,y-w) for x,y in L_]+[(x,y+w) for x,y in L_[::-1]]; br=[[(126,241),(168,262)],[(120,258),(168,280)],[(119,277),(168,302)]]; bs_=specchia(258,*br)
    erbe=[[(164,146),(214,146),(228,206),(196,216),(168,200)],[(290,146),(340,146),(322,212),(296,216)],[(110,206),(146,206),(144,268),(116,268)],[(376,206),(406,206),(406,268),(376,268)]]
    cf=sf.stoffa(sf.poli([(210,160),(306,160),(345,185),(400,235),(416,330),(372,345),(352,300),(354,352),(162,352),(164,300),(146,340),(98,325),(118,235),(172,185)],no=[GR]+[gr_(q) for q in SPF+br+bs_]+erbe+[[(306,198),(342,198),(342,232),(306,232)],[(40,300),(152,310),(152,440),(40,440)],[(202,138),(237,138),(229,216),(200,216)],[(284,138),(308,138),(316,216),(290,216)]]),trama=(322,240,344,268),fine=4.,morbido=True)
    SPB=[[(998,250),(1043,225),(1132,223),(1177,250)],[(994,286),(1088,287),(1182,284)],[(998,308),(1040,322),(1140,322),(1177,308)],[(994,354),(1088,352),(1182,354)]]; cb=accorda(sb.stoffa(sb.poli([(1040,166),(1136,166),(1180,180),(1226,240),(1240,330),(1196,340),(1184,300),(1184,410),(992,410),(992,300),(980,340),(936,330),(950,240),(996,180)],no=[gr_(q) for q in SPB]+[[(1000,120),(1176,120),(1176,256),(1000,256)],[(1056,340),(1122,340),(1122,456),(1056,456)],[(1066,158),(1112,158),(1112,182),(1066,182)]]),trama=(1070,186,1106,216),fine=4.,morbido=True),cf)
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
    T,SW=divisa_foto(L,sf,cf,pf,[(560,280,348),(600,280,348),(640,281,349),(690,281,349)],sb,cb,pb,[(480,1100,1180),(580,1109,1177),(640,1110,1179),(700,1110,1179)],W,M,WB,MB,hem=Y(410),polso=po,gonfia=gonfia,cima=556,marchio=((322-258)*k,Y(214)),tris=(1700,3600)); sw=SW[0]; F=scollo_pelle(L,L.flesh())
    # grembiule
    te=sf.stoffa(sf.poli(GR,no=[gr_(q,3.) for q in SPF]+[[(228,384),(292,384),(292,462),(228,462)]]),0,trama=(262,480,340,545),fine=5.,morbido=True); tb=tronco(sw); G=grembiule(h,sf,te,sw,T,giunta(tb,T),[(209,41),(230,59),(270,67),(310,79),(345,94),(360,98),(400,99),(450,101),(500,104),(557,106)],SPF); bg=giunta(tb,G); Q=Punti(bg,sf,sb); fe='#cbbf9f'; tl=lambda P,N,u,v:np.tile(lin(fe),(len(P),1))*(1+.10*nz(P,60)+.08*nz(P,300))[:,None]*(1-.35*np.exp(-((np.abs(v)-.78)/.06)**2))[:,None]
    bn=giunta(tb,SW[1],G); Qn=Punti(bn,sf,sb); PS=[Qn.f(220,214),Qn.f(221.5,190),Qn.f(225.5,166)]; al=[Qn.l(.072,Y(152),-.030),Qn.b(1066,139)]; PS2=[Qn.f(297,214),Qn.f(296,190),Qn.f(291.5,166)]; rg=738-1.487/k; NK=nastro(bn,sw,PS+[Qn.su(-.118,.014),Qn.su(-.117,-.030),Qn.b(1126,rg-6),Qn.b(1108,rg),Qn.b(1088,rg+1),Qn.b(1068,rg),Qn.b(1050,rg-6),Qn.su(.117,-.030),Qn.su(.118,.014)]+PS2[::-1],.022,.0025,.0016,tl,tris=260,giri=5,rig=.014)
    # spago
    WG=lambda P:(lambda b:G.w(P)*b+sw.w(P)*(1-b))(ss(-.03,.05,P[:,2])[:,None])     # davanti lo spago segue il grembiule, dietro la felpa
    Lt=lambda y,s:Q.l(s*.26,y,0.); an=lambda F_,B_,yl:[Q.f(*q) for q in F_]+[Lt(yl,1)]+[Q.b(*q) for q in B_]+[Lt(yl,-1)]; SPAG=[spago(bg,sw,an(SPF[0],SPB[0],1.205),chiuso=True),spago(bg,sw,an(SPF[1],SPB[1],1.165),chiuso=True),spago(bg,sw,an([(168,308),(215,318),(258,327),(305,318),(350,308)],SPB[2],1.105),chiuso=True),spago(bg,sw,an([(168,350),(215,337),(258,328),(305,337),(350,350)],[(998,336),(1040,334),(1088,333),(1136,334),(1177,336)],1.022),chiuso=True,W=WG)]
    for sd in 'lr':
        a_,e_,d_,o_,f_,l1=assi_braccio(sd); u=(e_-a_)/l1; o2=np.cross(u,V3(0,0,1)); o2/=np.linalg.norm(o2); f2=np.cross(o2,u); b1=giunta(sw)
        for s in SG: c=a_+u*s; ce=lambda P,a_=a_,u=u:P-(a_+((P-a_)@u)[:,None]*u); SPAG.append(spago(b1,sw,[np.array(b1.find_nearest(Vector((c+(o2*math.cos(t)+f2*math.sin(t))*.075+u*.010*math.sin(t)).tolist()))[0]) for t in np.linspace(0,2*np.pi,12,endpoint=False)],chiuso=True,centro=ce,giri=8))
    CI=spago(bg,sw,an(SPF[4],[(998,355),(1040,353.5),(1088,352),(1136,353.5),(1177,355)],Y(354)),r=.0030,chiuso=True,col='#bfae88',W=WG); TI=nastro(giunta(tb),sw,[Q.f(350,357) if 0 else np.array(giunta(tb).find_nearest(Vector((.25,Y(355),.02)))[0]),Q.b(1010,355),Q.b(1050,353),Q.b(1088,352),Q.b(1126,353),Q.b(1166,355),np.array(giunta(tb).find_nearest(Vector((-.25,Y(355),.02)))[0])],.019,.0035,.0015,tl,tris=150,m=3); wp=misto(pelvis=.6,spine_01=.4)
    q,n=davanti_di(bg,X(258),Y(388)); KF=fiocco(q,n,'#bfae88',(.058,.150),0.,.0030,1,lambda P:G.w(P)); q,n=davanti_di(giunta(tb,TI),(1088-1090)*k,Y(352),-1); KB=fiocco(q,n,fe,(.058,.215),.0165,seme=2,W=wp); loosen(KF,Y(392),Y(455),.022); KF.scosta=G.scosta+.008; CI.scosta=G.scosta+.004; loosen(KB,Y(356),Y(450),.030)
    # erbe
    H=[]; ba=lambda P,N:np.tile(lin('#3f5227'),(len(P),1))*(1+.35*nz(P,40)+.25*nz(P,160))[:,None]*(1+.35*ss(.0,-.4,N[:,1]))[:,None]; ro=lambda P,N:np.tile(lin('#4d5f45'),(len(P),1))*(1+.45*nz(P,120))[:,None]
    def erba(P,n,tp,sm,su,nm):
        st,O=rametto(P,n,tp,sm,su); lo=join([copy(q) for q in O]); w=lambda Q_:sw.w(Q_); c=np.array(P[len(P)//2])[None]; H.extend([fisso(Piece(st,40,flat('#6d5a38'),.8,bump=None),W=w,c=c[0]),fisso(Piece(join(O),0,ba if tp!='aghi' else ro,.55,lo=lo,bump=None),W=w,c=c[0])])
    pd_=lambda x,r,e=.008:Qn.f(x,r)+V3(0,0,e); pb_=lambda x,r,e=.008:Qn.b(x,r)-V3(0,0,e); erba([pd_(206,212),pd_(199,190),pd_(190,170),pd_(183,152,.016)],9,'foglia',3,(0,.25,1),0); erba([pd_(300,214),pd_(309,190),pd_(321,168),pd_(332,150,.014)],54,'aghi',4,(0,.25,1),0); erba([pb_(1050,250),pb_(1042,222),pb_(1033,192),pb_(1024,164,.014)],10,'foglia',5,(0,.25,-1),0); erba([pb_(1118,250),pb_(1128,222),pb_(1139,194),pb_(1150,168,.014)],58,'aghi',6,(0,.25,-1),0)
    for sd,tp,n,sm in(('r','foglia',7,7),('l','aghi',46,8)):
        a_,e_,d_,o_,f_,l1=assi_braccio(sd); u=(e_-a_)/l1; o2=np.cross(u,V3(0,0,1)); o2*=(1 if o2[0]*(1 if sd=='l' else -1)>0 else -1)/np.linalg.norm(o2); m=o2*.72+np.cross(o2,u)*(.69 if (np.cross(o2,u)[2]>0) else -.69); b1=giunta(sw); er=[]
        for s in(.255,.205,.150,.100): c=a_+u*s; q=b1.ray_cast(Vector((c+m*.3).tolist()),Vector((-m).tolist())); er.append(np.array(q[0])+m*.008)
        erba(er,n,tp,sm,tuple(m),0)
    BU=bustina(L,Y); RE=retina(L,Y,L.ey-.055,BU)
    return F+[calzini(h,'#17171a'),T]+SW+[G,NK]+SPAG+[CI,TI,KF,KB]+H+[BU]+RE+affettatrice(h)+guanto_maglia(h)+antinfortunistica('#19181a','#0e0e0f','#2b2a2b',usura=1.2,k=1.06)
# ---------------------------------------------------------------- IVO
def raccorda(P,R,n=9):
    """Spezzata con gli angoli arrotondati: tubi e travi piegati invece che spezzati."""
    P=[V3(*p) for p in P]; R=[R]*len(P) if np.isscalar(R) else R; O=[P[0]]
    for i in range(1,len(P)-1):
        a,b,c=P[i-1],P[i],P[i+1]; u=(a-b)/np.linalg.norm(a-b); v=(c-b)/np.linalg.norm(c-b); t=min(R[i],.45*np.linalg.norm(a-b),.45*np.linalg.norm(c-b)); p,q=b+u*t,b+v*t; O+=[(1-z)**2*p+2*z*(1-z)*b+z*z*q for z in np.linspace(0,1,n)]
    return np.array(O+[P[-1]])
def trave(P,a,b,lat=(1,0,0),sm=.006,cap=(1,1)):
    """Profilato rettangolare a spigoli smussati lungo i punti P: a = mezza misura lungo lat, b = l'altra."""
    P=np.array(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; lat=V3(*lat); S=[(a-sm,b),(a-sm*.3,b-sm*.3),(a,b-sm)]; S=[(x,y) for x,y in S]+[(x,-y) for x,y in S[::-1]]+[(-x,-y) for x,y in S]+[(-x,y) for x,y in S[::-1]]; R=[]
    for p,t in zip(P,T): l=lat-t*(lat@t); l/=np.linalg.norm(l); n=np.cross(t,l); R.append(np.array([p+l*x+n*y for x,y in S]))
    return outward(loft(R,cap))
def catena(C,x,larg,passo=.0126):
    """Catena a piastre su un anello di punti C nel piano yz: piastre alternate e perni nel modello fine, un nastro semplice in quello leggero."""
    C=np.array(C,float); D=np.concatenate([C,C[:1]]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))]; n=2*int(l[-1]/passo/2); f=lambda t:np.stack([np.interp(t%l[-1],l,D[:,i]) for i in(0,1)],1); t=np.arange(n)*l[-1]/n; P=f(t); O=[]; h_=.0062
    for i in range(n):
        a,b=P[i],P[(i+1)%n]; d=b-a; L_=np.linalg.norm(d); d/=L_; m=(a+b)/2; e=np.array([-d[1],d[0]])
        for u in(np.array([-.92,-.30,.30,.92]) if i%2 else np.array([-.62,0,.62])):
            c=np.stack([m+d*(math.copysign(1,math.cos(z))*L_*.5*.98+h_*math.cos(z))*1+e*h_*.95*math.sin(z)*(1-.18*(abs(math.cos(z))<.35)) for z in np.linspace(0,2*np.pi,12,endpoint=False)+.13]); q=lambda dx,g:np.stack([np.full(12,x+u*larg/2+dx),m[0]+(c[:,0]-m[0])*g,m[1]+(c[:,1]-m[1])*g],1); O.append(outward(loft([q(-.0011,.93),q(-.0009,1.),q(.0009,1.),q(.0011,.93)],(1,1))))
        O.append(tornio((x-larg/2-.0022,a[0],a[1]),(1,0,0),[(.0026,0),(.0031,.0006),(.0031,larg+.0038),(.0026,larg+.0044)],8))
    u=np.linspace(0,l[-1],22,endpoint=False); q=f(u); g=np.gradient(np.concatenate([q[-1:],q,q[:1]]),axis=0)[1:-1]; g/=np.linalg.norm(g,axis=1)[:,None]; e=np.stack([-g[:,1],g[:,0]],1); w=larg/2+.0015; R=[np.array([(x-w,*(p-k_*h_)),(x+w,*(p-k_*h_)),(x+w,*(p+k_*h_)),(x-w,*(p+k_*h_))]) for p,k_ in zip(q,e)]; lo=outward(loft(R+R[:1],(0,0))); return join(O),lo
def cuffie(L,k):
    """Cuffie antirumore: cuscinetto nero, coppa rossa bombata, forcella e archetto sopra i capelli."""
    h=L.h; P=h.PA[:h.nb]; e=L.ey; m=(P[:,1]>e-.050)&(P[:,1]<e+.020)&(h.W[:h.nb,BN.index('Head')]>.8); i=np.argsort(-np.abs(P[m,0]))[:12]; o=P[m][i]; x0,y0,z0=float(np.abs(o[:,0]).mean()),float(o[:,1].mean()),float(o[:,2].mean())+.010; ova=lambda s,x,a,b,n=36:np.array([(s*x,y0-.004+b*np.sign(math.sin(t))*abs(math.sin(t))**.85,z0+a*np.sign(math.cos(t))*abs(math.cos(t))**.85) for t in np.linspace(0,2*np.pi,n,endpoint=False)]); CU=[];CO=[];AR=[]
    for s in(1,-1):
        CU.append(outward(loft([ova(s,x0-.013,.029,.036),ova(s,x0-.016,.034,.042),ova(s,x0-.010,.0385,.0470),ova(s,x0-.001,.0385,.0470),ova(s,x0+.004,.035,.043)],(0,1)))); CO.append(outward(loft([ova(s,x0+.001,.0365,.0455),ova(s,x0+.004,.0395,.0485),ova(s,x0+.009,.0398,.0488),ova(s,x0+.020,.0375,.0462),ova(s,x0+.029,.0315,.0395),ova(s,x0+.034,.0225,.0295),ova(s,x0+.0352,.012,.017)],(1,1))))
        f=[(s*(x0+.031),y0-.030,z0),(s*(x0+.041),y0-.022,z0),(s*(x0+.0425),y0+.010,z0),(s*(x0+.040),y0+.052,z0)]; AR+=[tube(f,.0030,n=8,smooth=16),rbox((s*(x0+.038),y0-.012,z0),(.0062,.0085,.0072),.002),rbox((s*(x0+.0405),y0+.046,z0),(.0040,.012,.0095),.0015)]
    bv=L.cap.base if L.cap is not None else corpo(h)['bv']; zt=lambda t,r=0:None; Q=[]
    for t in np.linspace(-1,1,33): a=t*1.36; d=V3(math.sin(a),math.cos(a),0); c=V3(0,L.top-.085,z0); q=bv.ray_cast(Vector((c+d*.4).tolist()),Vector((-d).tolist())); r=(.4-q[3]) if q[0] is not None else .09; Q.append((d,max(r,.075)))
    r=np.array([q[1] for q in Q]); r=np.maximum(gaussian_filter(r,2.),r)+.0085; C=np.array([V3(0,L.top-.085,z0)+d*x for (d,_),x in zip(Q,r)]); e1=[V3(s*(x0+.040),y0+.050,z0) for s in(-1,1)]; C=np.concatenate([[e1[0]],C[3:-3],[e1[1]]]); C=np.stack([np.interp(np.linspace(0,1,41),np.linspace(0,1,len(C)),gaussian_filter(C[:,j],1.3,mode='nearest')) for j in range(3)],1); C[0],C[-1]=e1; AR.append(trave(C,.0085,.0022,(0,0,1),.0012)); PA=trave(C[12:-12]-np.array([0,.0030,0]),.0125,.0032,(0,0,1),.0025)
    nr=lambda b_,g=.25:(lambda P,N:np.tile(lin(b_),(len(P),1))*(1+g*nz(P,70))[:,None]); ro=lambda P,N:np.tile(lin('#b01a1c'),(len(P),1))*(1+.10*nz(P,40))[:,None]*(1-.45*ss(.18,.5,nz(P,42,3.)))[:,None]
    return [fisso(q,osso='Head') for q in(Piece(join(CU+[PA]),420,nr('#1b1b1c'),.80,bump=(300,.12)),Piece(join(CO),420,ro,.30,bump=(220,.04)),Piece(join(AR),420,nr('#202123'),.42,metal=.5,bump=None))]
def volante(c,n,R,sterno,k):
    """Volante da muletto a tre razze, piantone e piastra sullo sterno."""
    c,n=V3(*c),V3(*n); n=n/np.linalg.norm(n); x=V3(1,0,0); y=np.cross(n,x); pt=lambda r,a,z=0.:c+x*r*math.cos(a)+y*r*math.sin(a)+n*z; ro=[tube([pt(R,a,.004) for a in np.linspace(0,2*np.pi,73)],.0118*(1+.05*np.cos(np.arange(73)*2*np.pi*36/72*1.)),n=14,cap=(0,0))]
    for a in(math.radians(12),math.radians(168),math.radians(270)): ro.append(trave([pt(.028,a,-.012),pt(.062,a,-.010),pt(.100,a,-.002),pt(R-.004,a,.003)],.0165,.0060,tuple(np.cross(n,pt(1,a)-c)),.004)); ro.append(ell(pt(R-.012,a,.003),(.017,.013,.013),lev=2))
    ro+=[tornio(c-n*.022,n,[(.030,0),(.041,.006),(.043,.014),(.040,.020),(.034,.0235),(.0335,.0215),(.026,.0225),(.0255,.0245),(.012,.0262),(.001,.0265)],44)]; d=V3(*sterno)-(c-n*.018); L_=np.linalg.norm(d); d/=L_; pi=[tornio(c-n*.018,d,[(.0195,0),(.0195,.030),(.0225,.032),(.0225,.052),(.0180,.054),(.0180,L_*.60),(.0240,L_*.62),(.0240,L_*.80),(.0290,L_*.82),(.0400,L_*.95),(.0420,L_+.004)],32)]; return ro,pi
def b_ivo():
    """IVO, il mulettista: il tettuccio di protezione gli e' cresciuto sulle spalle, il montante al posto della spina dorsale, il volante nello sterno."""
    L=testa_ivo(); h=L.h; k=L.ey/(738-165); CX,CB=240,1104; sf=Vista('ivo_corpo.jpg',(0,505),CX,k,738); sb=Vista('ivo_corpo.jpg',(850,1344),CB,k,738,-1); print('  scala',round(k,5)); Y=lambda r:float(sf.Y(r)); S2=lambda *P:list(P)+specchia(CX,*P); B2=lambda *P:list(P)+specchia(CB,*P)
    cf=sf.stoffa(sf.poli([(205,198),(275,198),(306,214),(340,240),(368,290),(398,335),(416,396),(388,404),(354,370),(326,318),(320,345),(317,425),(163,425),(161,345),(156,318),(126,370),(92,404),(64,394),(82,335),(112,290),(140,240),(174,214)],no=S2([(144,60),(174,60),(172,318),(144,318)],[(172,190),(200,190),(197,346),(174,346)])+[[(186,258),(294,258),(294,350),(186,350)],[(158,342),(322,342),(322,398),(158,398)],[(258,246),(296,246),(296,276),(258,276)]]),trama=(186,403,298,420),fine=3.,morbido=True)
    cb=accorda(sb.stoffa(sb.poli([(1070,200),(1138,200),(1170,215),(1204,250),(1232,300),(1262,350),(1278,384),(1250,398),(1216,365),(1190,320),(1182,345),(1181,412),(1027,412),(1026,345),(1018,320),(992,365),(958,398),(930,384),(946,350),(976,300),(1004,250),(1038,215)],no=B2([(1008,60),(1042,60),(1042,310),(1008,310)],[(1040,200),(1070,200),(1100,256),(1072,262)])+[[(1034,244),(1174,244),(1174,350),(1034,350)],[(1020,338),(1188,338),(1188,392),(1020,392)],[(1058,250),(1150,250),(1150,402),(1058,402)],[(1080,206),(1128,206),(1128,240),(1080,240)]]),fine=4.,morbido=True),cf); cb.T,cb.D=cf.T,cf.D
    pf=sf.stoffa(sf.poli([(246,434),(314,434),(319,480),(322,640),(321,696),(271,696),(267,640),(258,560),(251,500),(244,482)],[(237,434),(165,434),(161,480),(157,640),(158,696),(209,696),(214,640),(222,560),(230,500),(239,482)]),1,sig=26,trama=(262,486,300,545),fine=5.); pb=accorda(sb.stoffa(sb.poli([(1028,418),(1180,418),(1186,500),(1189,704),(1131,704),(1120,560),(1104,488),(1088,560),(1077,704),(1019,704),(1022,500)]),1,sig=26,trama=(1130,500,1172,560),fine=5.),pf)
    W=sf.tab([(427,163,317),(400,165,315),(370,166,314),(330,163,318),(290,165,316),(260,168,312)]); WB=sb.tab([(414,1026,1182),(370,1027,1181),(330,1026,1182),(290,1028,1180)]); M=[(.0,155,250,28),(.1,135,280,29),(.2,117,312,27),(.3,102,343,25),(.4,88,370,21),(.5,75,393,16),(.565,68,405,14),(.62,63,414,13)]; MB=[(s,CB-(CX-x),y-3,w) for s,x,y,w in M]; yc=Y(368)
    def gonfia(P): t=P[:,1]-yc; return (-.010*ss(.095,.060,np.abs(t))+.013*np.exp(-((t-.112)/.030)**2)+.009*np.exp(-((t+.104)/.024)**2)+.0030*np.exp(-((t-.100)/.03)**2)*np.sin(np.arctan2(P[:,0],P[:,2])*24+3*nz(P,14)))*(np.abs(P[:,0])<.30)
    T,SW=divisa_foto(L,sf,cf,pf,[(440,247,316),(460,250,318),(520,254,318),(600,265,325),(660,270,324),(700,271,322)],sb,cb,pb,[(490,1108,1186),(520,1119,1186),(600,1129,1188),(660,1132,1190),(706,1132,1189)],W,coppia(sf,M),WB,coppia(sb,MB),hem=Y(427),gonfia=gonfia,marchio=(.086,1.332,1.446,.090),cima=440,tris=(2200,3600),alto=yc-.015); sw=SW[0]; F=scollo_pelle(L,L.flesh(hands=False)); KP=[toppa(h,T,sf,pf,[[(163,557),(217,557),(218.5,600),(216,633),(166,633),(162,600)]],s,.0030,170,spess=.0030,dietro=.0,bump=(620,.3)) for s in(1,-1)]; tb=tronco(sw); bv=giunta(tb); Q=Punti(bv,sf,sb)
    web=lambda c:(lambda P,N,u,v:np.tile(lin(c),(len(P),1))*(1+.10*np.sign(np.sin(u*2600))+.08*np.sign(np.sin(v*40))+.30*nz(P,40))[:,None]*(1-.35*np.exp(-((np.abs(v)-.86)/.05)**2))[:,None]*(1+.45*ss(.9,1.,np.abs(v))*np.clip(.5+nz(P,60),0,1))[:,None]); ang=lambda b_,y,n=20:[np.array(b_.ray_cast(Vector((V3(math.sin(a),0,math.cos(a))*.5+V3(0,y,-.01)).tolist()),Vector((-math.sin(a),0,-math.cos(a))))[0]) for a in np.linspace(0,2*np.pi,n,endpoint=False)]; gi=lambda b_,y,a:np.array(b_.ray_cast(Vector((V3(math.sin(a),0,math.cos(a))*.5+V3(0,y,-.01)).tolist()),Vector((-math.sin(a),0,-math.cos(a))))[0])
    # bretelle incrociate dietro, fascia lombare con le chiusure a strappo
    ST=[]
    for s in(1,-1): b_=giunta(tb,*ST); ST.append(nastro(b_,sw,[Q.f(CX+s*53,352),Q.f(CX+s*52,320),Q.f(CX+s*51.5,285),Q.f(CX+s*52.5,250),Q.f(CX+s*54,222),Q.su(s*.158,.015),Q.su(s*.150,-.045),Q.b(CB-s*45,212),Q.b(CB-s*24,250),Q.b(CB,285),Q.b(CB+s*26,315),Q.b(CB+s*46,342),Q.b(CB+s*52,356)],.040,.0030,.0028,web('#232321'),tris=330,rig=.016))
    pla=lambda P,N:np.tile(lin('#17181a'),(len(P),1))*(1+.3*nz(P,90))[:,None]; FB=[]
    for q,s in zip(ST,(1,-1)): i=lungo(q,Q.f(CX+s*51.8,301)); c=q.C[i]+q.N_[i]*(q.alza[i]+.0015); R=np.stack([q.B_[i],q.T_[i],q.N_[i]],1); O=[rbox((0,0,.0015),(.0230,.0125,.0030),.0014),rbox((0,.007,.0045),(.0215,.0028,.0026),.001),rbox((0,-.007,.0045),(.0215,.0028,.0026),.001)]; [setpts(o,pts(o)@R.T+c) for o in O]; FB.append(fisso(Piece(join(O),90,pla,.45,bump=None),W=lambda P,q=q,i=i:q.WC[[i]*len(P)],c=c))
    b2=giunta(tb,*ST); BE=nastro(b2,sw,ang(b2,yc),.142,.0035,.0055,lambda P,N,u,v:web('#1b1b1b')(P,N,u,v)*(1-.4*np.exp(-((np.abs(v)-.42)/.02)**2))[:,None],chiuso=True,m=9,tris=900,giri=4,rig=.012,liscio=2.); b3=giunta(tb,BE); vel=lambda P,N,u,v:np.tile(lin('#2a2927'),(len(P),1))*(1+.22*nz(P,420)+.22*nz(P,50))[:,None]*(1-.5*np.exp(-((np.abs(v)-.88)/.04)**2))[:,None]*(1+.55*ss(.1,.5,nz(P,20,8.)))[:,None]*V3(1.,.98,.92); aa=lambda x:math.atan2((x-CX)*k,.135); VE=[nastro(b3,BE,[gi(b3,yc+dy,aa(x)) for x in np.linspace(a_,c_,6)],l_,.0025,.0035,vel,tris=t_,m=7,giri=3,rig=.008) for a_,c_,l_,dy,t_ in((196,263,[.090,.118,.118,.118,.112,.080],-.001,200),(320,284,[.112,.112,.108,.080],.004,130),(160,199,[.112,.112,.108,.080],.004,130))]
    # tettuccio di protezione: due archi laterali, traverse, sbarre, faro
    zs=lambda x:(x-670)*k+.004; sp='spine_03'; GI=[];ax=[]
    for s in(1,-1):
        P=raccorda([(s*.236,Y(306),zs(795)),(s*.222,Y(84),zs(752)),(s*.219,Y(71.5),zs(716)),(s*.219,Y(71.5),zs(588)),(s*.236,Y(306),zs(581))],[0,.035,.075,.022,0],11); t=[P[0]]
        for a_,c_ in zip(P[:-1],P[1:]): n=max(1,int(np.linalg.norm(c_-a_)/.02)); t+=[a_+(c_-a_)*z/n for z in range(1,n+1)]
        ax.append(np.array(t)); GI.append(trave(P,.0215,.0265,(1,0,0),.0045))
    yr=Y(71.5); zf,zb_=zs(724),zs(588); TR=[trave([(-.200,yr,z),(.200,yr,z)],.0185,.0185,(0,1,0),.004) for z in(zf,zb_)]+[trave([(x,yr+.004,zf-.012),(x,yr+.004,zb_+.012)],.0105,.0060,(1,0,0),.002) for x in(-.122,-.041,.041,.122)]
    qc=lambda s,z:lastra([[(s*.198,yr-.017),(s*.198,yr-.092)]+[(s*(.198-.075+.066*math.cos(t)),yr-.092+.066*math.sin(t)) for t in np.linspace(0,np.pi/2,9)]+[(s*.112,yr-.017)]],.007,.0012,lambda V:np.stack([V[:,0],V[:,1],V[:,2]+z],1)); TR+=[qc(s,z) for s in(1,-1) for z in(zf,zb_)]; hp=lambda r:np.array([.222,Y(r),float(np.interp(-Y(r),-ax[0][:12,1][::-1] if 0 else [-Y(84),-Y(306)],[zs(752),zs(795)]))]); TR.append(tube(raccorda([hp(160)+V3(0,0,-.024),hp(161)+V3(0,0,-.058),hp(205)+V3(0,0,-.066),hp(206)+V3(0,0,-.024)],[0,.018,.018,0]),.0060,n=12))
    AX=np.concatenate(ax); tl=[np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))] for a in ax]; TL=np.concatenate(tl); TG=np.concatenate([np.gradient(a,axis=0) for a in ax]); TG/=np.linalg.norm(TG,axis=1)[:,None]; tot=tl[0][-1]; ta=cKDTree(AX); ru=lamiera('#4d4a45','#6a3a1e',.75)
    def cg(P,N):
        d,i=ta.query(P); R=P-AX[i]; u=TL[i]+(R*TG[i]).sum(1); sg=np.sign(P[:,0]); dl=np.where(np.abs(N[:,0])>.6,(R*np.cross(TG[i],V3(1,0,0))).sum(1),R[:,0]*sg); st=ss(-.045,.045,.25-np.abs(((u+1.05*dl)/.074)%1-.5)); zo=ss(.150,.156,u)*ss(tot-.150,tot-.156,u)*((N[:,0]*np.sign(P[:,0])>-.35)&((np.abs(P[:,0])>.195)))*1.; us=ss(-.62,-.30,nz(P,34)+.55*nz(P,130)+.10); C=mixc(np.tile(lin('#16191d'),(len(P),1)),np.tile(lin('#c69a18'),(len(P),1)),st)*(1+.12*nz(P,50))[:,None]; A=ru(P,N); return mixc(A,C,zo*us*(d<.05))
    lx=V3(0,Y(65),zs(629)); FA=[Piece(tornio(lx+V3(0,-.004,0),(0,1,0),[(.050,0),(.0515,.002),(.0515,.020),(.0490,.024),(.0470,.024)],40,su=(0,0,1)),110,pla,.55,bump=None)]; y=lx[1]+.020; FA.append(Piece(tornio((0,y,lx[2]),(0,1,0),[(.0465,0),(.0490,.002),(.0490,.008),(.0455,.010),(.0440,.040),(.0415,.078),(.0385,.086),(.0310,.091),(.0290,.0895),(.001,.0905)],48,su=(0,0,1)),300,lambda P,N:(lambda r,t:mixc(np.tile(lin('#c8480a'),(len(P),1)),lin('#ffb62e'),np.clip(ss(.075,.012,np.hypot(P[:,1]-y-.044,np.minimum(np.abs(P[:,0]),np.abs(P[:,2]-lx[2]))*1.1)),0,1))*(1-.28*(np.abs(np.sin(t*20))>.90)*(P[:,1]<y+.078))[:,None]*(1-.35*(P[:,1]<y+.009))[:,None])(0,np.arctan2(P[:,0],P[:,2]-lx[2])),.16,bump=None)); FA.append(Piece(rbox((0,yr+.013,lx[2]),(.062,.003,.060),.001),24,ru,.6,metal=.6,bump=None))
    # montante sulla schiena: piastre, rulli, catene a piastre, cilindro
    zb=min(np.array(Q.b(x,r))[2] for x in(1062,1104,1142) for r in range(255,400,12)); zb=min(zb,min(gi(b3,Y(r),math.pi)[2] for r in(345,368,392))); zp=zb-.036; xa=37*k; y1,y0=Y(259),Y(391); MO=[]
    for s in(1,-1):
        MO.append(lastra([[(zp+.026,y1+.016),(zp+.016,y1+.027),(zp-.016,y1+.027),(zp-.027,y1+.016),(zp-.027,y1-.02),(zp-.022,y1-.05),(zp-.022,y0+.05),(zp-.027,y0+.02),(zp-.027,y0-.016),(zp-.016,y0-.027),(zp+.016,y0-.027),(zp+.030,y0-.016),(zp+.030,y0+.05),(zp+.020,y0+.09),(zp+.020,y1-.05)]],.0110,.0016,lambda V,s=s:np.stack([s*xa+V[:,2],V[:,1],V[:,0]],1)))
        for y_ in(y1,y0): MO+=[tornio((s*(xa+.004),y_,zp),(s,0,0),[(.0175,0),(.0175,.0045),(.0150,.0060),(.0110,.0060),(.0105,.0100),(.0070,.0115),(.001,.0118)],24),tornio((s*(xa-.004),y_,zp),(-s,0,0),[(.0250,0),(.0255,.002),(.0255,.006),(.0190,.008)],28)]
        MO+=[trave([(s*(xa+.002),Y(281),zp+.004),(s*.150,Y(281),zp+.006),(s*.234,Y(281),zs(583)+.002)],.0190,.0150,(0,1,0),.003),trave([(s*(xa+.004),Y(318),zp-.004),(s*.192,Y(290),(zp+zs(583))/2)],.0100,.0080,(0,1,0),.002)]
    MO+=[tornio((-xa,y_,zp),(1,0,0),[(.0150,0),(.0150,.010),(.0185,.012),(.0185,2*xa-.012),(.0150,2*xa-.010),(.0150,2*xa)],30) for y_ in(y1,y0)]+[tornio((0,y0,zp),(0,1,0),[(.0240,-.022),(.0240,.016),(.0200,.020)],26,su=(0,0,1)),tornio((0,y1,zp),(0,1,0),[(.0225,-.026),(.0225,.020),(.0190,.022)],26,su=(0,0,1)),rbox((0,(y0+y1)/2,zp+.021),(xa-.004,.030,.004),.0015)]
    CI=tornio((0,y0+.014,zp),(0,1,0),[(.0200,0),(.0275,.004),(.0275,Y(292)-y0-.030),(.0300,Y(292)-y0-.028),(.0300,Y(292)-y0-.012),(.0270,Y(292)-y0-.010),(.0200,Y(292)-y0-.008)],36,su=(0,0,1)); RD=tornio((0,Y(296),zp),(0,1,0),[(.0115,0),(.0115,y1-Y(296)-.018)],20,su=(0,0,1)); CA=[];CL=[]; rc=.0262
    for xo in(-23.5,23.5): C=[(y1+rc*math.sin(t),zp-rc*math.cos(t)) for t in np.linspace(0,np.pi,12)]+[(y0-rc*math.sin(t),zp+rc*math.cos(t)) for t in np.linspace(0,np.pi,12)]; a_,b_=catena(C,xo*k,.0195); CA.append(a_); CL.append(b_)
    lu=lambda b_:(lambda P,N:np.tile(lin(b_),(len(P),1))*(1+.25*nz(P*V3(3,.3,3),150)+.2*nz(P,30))[:,None]); CG=[fisso(q,osso=sp) for q in(dipinto(join(GI),.0030,900,cg,.62,metal=.25,bump=(300,.12)),dipinto(join(TR),.007,760,ru,.58,metal=.55,bump=(300,.15)),*FA,dipinto(join(MO),.006,1300,lamiera('#56524c','#5c3018',.65),.50,metal=.70,bump=(300,.15)),Piece(CI,260,lamiera('#6d665d','#4c3a28',.45),.38,metal=.75,bump=None),Piece(RD,60,lu('#aeb2b5'),.16,metal=.95,bump=None),Piece(join(CA),0,lambda P,N:np.tile(lin('#4a443d'),(len(P),1))*(1+.45*nz(P,90))[:,None]*(1-.45*ss(.0,.4,nz(P,40,3.)))[:,None],.42,metal=.8,lo=join(CL),bump=None))]
    # volante nello sterno
    st=Q.f(CX,320); ro,pi_=volante((0,Y(299),max(st[2]+.135,.285)),(0,.466,.885),.1300,st+V3(0,0,-.006),k); gw=lambda P,N:np.tile(lin('#1d1e20'),(len(P),1))*(1+.30*nz(P,60))[:,None]*(1+.8*ss(.12,.5,nz(P,30,6.)))[:,None]; w2=misto(spine_02=.4,spine_03=.6); VO=[fisso(Piece(join(ro),1000,gw,.48,bump=(420,.10)),W=w2),fisso(Piece(join(pi_),220,lamiera('#4b4844','#4a2a18',.5),.5,metal=.6,bump=None),W=w2)]
    return F+[calzini(h,'#17171a'),T]+KP+SW+ST+FB+[BE]+VE+CG+VO+cuffie(L,k)+gloves(h,'#4a4a4b','#2b2c2e')+antinfortunistica('#1f1e1d','#121212','#3a3834',usura=1.3,k=1.05)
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
    g=giacchetto(h,sf,imp,W,yo,.560,mL,mR,[(0,.075),(.08,.078),(.17,.078),(.27,.076),(.40,.070),(.50,.064),(.565,.058)],D=D,off=.030,agio=.034,apre=apre,collo_m=.017,rilievo=.011,dietro=.5,gonna=True,tris=4200,bump=(520,.35),rough=.95,larghe=.8,ampio=1.7,piu=.012,extra=schiena(sb,imd,W,dL,dR,.009)); loosen(g,1.0,yo,.09); sfrangia(g,yo,.005); g.fab=3
    ri=[toppa(h,g,sf,vel,[ris],s,.0075,460,spess=.0055) for s in(1,-1)]; c2=bavero(h,g,vel,1.468); [setattr(x,'fab',3) for x in ri+[c2]]
    f1=fascia(h,g,sf,imp,1.,.012,.0030,orlo_y=yo,tris=460); BT=bottoni(g,sf,[((x-252)*k,float(sf.Y(r))) for x,r in((175.5,322),(172,371),(169,420),(326,322),(330,371),(333,420))],.0135)
    # chi non se n'e' mai andato
    A=lambda x,r:((x-252)*k,float(sf.Y(r)),0.); B=lambda x,r:((1095-x)*k,float(sf.Y(r)),0.); M=[(*A(186,578),-.25,0,1,38,1,1.),(*A(319,574),.25,0,1,142,-1,1.),(*B(1042,382),.1,0,-1,40,-1,1.),(*B(1152,388),-.1,0,-1,140,1,1.),(*B(1034,474),.1,0,-1,58,-1,1.),(*B(1136,558),-.1,0,-1,112,1,1.),(.02,float(sf.Y(528)),-.02,-1,0,.10,52,1,1.),(-.02,float(sf.Y(520)),-.06,1,0,-.25,128,-1,1.)]
    MA=aggrappate(h,g,M)
    CR=corona(L,lambda r:L.ey+.010+(136.5-r)*k*.96); F=scollo_pelle(L,L.flesh()); co=colletto(h,sf,cam,open_=.07,spacco=.30,alt=.036,giu=.046,punta=.030,r0=.004,tinta=lambda u,v,C,v0=0.:np.tile(lin('#d3cab0'),(len(u),1))*(1+.05*nz(np.stack([u,v,0*u],1),40))[:,None])
    co.w=misto(spine_03=.84,neck_01=.16); co.rigido=1; co.presta=.35                         # colletto inamidato: non si piega, sta fermo sul petto
    return F+[calzini(h,'#17161a'),T,sh,tie_,ND,cl_,co,gi,BG,gc]+OR+[polsini(h,.54,.578,.006,'#cfc6ac'),g,f1,*ri,c2,BT]+MA+CR+antinfortunistica('#1b1817','#100e0d','#3a332c',stile='derby',lacci_='#12100f',usura=1.8,k=1.05)
BOSS=dict(direttore=b_direttore,ornella=b_ornella,righetti=b_righetti,nando=b_nando,wanda=b_wanda,ivo=b_ivo)
TESTE=dict(direttore=testa_direttore,ornella=testa_ornella,righetti=testa_righetti,nando=testa_nando,wanda=testa_wanda,ivo=testa_ivo)
if __name__=='__main__':                         # prova veloce delle sole teste
    pv,*N=sys.argv[1:]
    for n in N:
        reset(); L=TESTE[n](); h=L.h; print(n,'alto %.3f occhi %.3f mento %.3f testa %.3f/%.3f z %.3f'%(L.top,L.ey,h.chin,L.hw,L.hd,L.hz)); print([tuple(round(float(x),3) for x in (y,*misure(h,y))) for y in(.85,.95,1.05,1.15,1.25,1.35)]); y=L.ey-.02
        preview(L.flesh(),f'{pv}/t_{n}_',[((0,y,1.5),(0,y,0),15),((-1.5,y,.02),(0,y,0),15),((1.05,y+.05,1.05),(0,y,0),15),((.8,y+.1,-1.2),(0,y,0),15)][:int(os.environ.get('VISTE',4))],(480,550),10)
