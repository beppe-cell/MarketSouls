"""Volti dalle foto: punti 2D di piu' viste -> forma 3D -> deformazione della base MakeHuman -> pelle proiettata.

refs/volto_mh.npz lega i 468 punti del volto alla topologia della base; refs/<nome>_volto.npz contiene i punti letti nelle foto.
"""
from human import *
from scipy.spatial.transform import Rotation as Ro
from scipy.interpolate import RBFInterpolator
from scipy.optimize import least_squares
RF=os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs/'); MAP=np.load(RF+'volto_mh.npz')
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
MID=[10,151,9,8,168,6,197,195,5,4,1,19,94,2,164,0,17,18,200,199,175,152]
LIDS=[33,133,159,145,158,153,160,144,157,154,161,163,173,155,246,7,263,362,386,374,385,380,387,373,384,381,388,390,398,382,466,249]
EYES=LIDS+[27,28,29,30,56,190,243,112,26,22,23,24,110,25,130,247,257,258,259,260,286,414,463,341,256,252,253,254,339,255,359,467]
def earpts(V):
    """Quattro punti per orecchio (alto, basso, dietro, attacco) piu' il bordo esterno."""
    r=[]
    for sd in 'lr': i,d=target(f'ears/{sd}-ear-scale-incr'); k=np.linalg.norm(d,axis=1); i=i[k>.45*k.max()]; q=V[i]; r+=[i[q[:,1].argmax()],i[q[:,1].argmin()],i[q[:,2].argmin()],i[q[:,2].argmax()],i[np.abs(q[:,0]).argmax()]]
    return np.array(r)
def marks(V): return np.concatenate([(V[MAP['I']]*MAP['W'][:,:,None]).sum(1),V[earpts(V)]])
def project(c,X): R=Ro.from_euler('yxz',c[1:4]).as_matrix(); q=X@R.T; return c[0]*np.stack([q[:,0],-q[:,1]],1)+c[4:6]
def solve(X0,views,it=40,lam=.02,sym=.15):
    """Alterna camere (prospettiva debole) e punti 3D, con la forma di partenza come guida e simmetria morbida."""
    X=X0-X0.mean(0); X0=X.copy(); C=[]
    for v in views: s=np.nanstd(v['p'][:,1])/X[:,1].std(); C.append(np.array([s,math.radians(v['yaw']),0,0,*np.nanmean(v['p'],0)]))
    for k in range(it):
        for i,v in enumerate(views):
            m=v['w']>0; C[i]=least_squares(lambda c:np.append(((project(c,X[m])-v['p'][m])*np.sqrt(v['w'][m])[:,None]).ravel()/C[i][0],[(c[1]-math.radians(v['yaw']))*v['fix'],*(c[2:4]*(.35 if len(views)==1 else 0.))]),C[i],x_scale=[100,1,1,1,100,100],loss='soft_l1',f_scale=.004).x
        A_=np.zeros((len(X),3,3))+np.eye(3)*lam; b=X0*lam
        for c,v in zip(C,views):
            R=Ro.from_euler('yxz',c[1:4]).as_matrix()[:2]*np.array([[1],[-1]])*1.; q=(np.nan_to_num(v['p'])-c[4:6])/c[0]; A_+=v['w'][:,None,None]*(R.T@R); b=b+(q@R)*v['w'][:,None]
        X=np.linalg.solve(A_,b[:,:,None])[:,:,0]; s=np.linalg.lstsq(X0.reshape(-1,1),X.reshape(-1),rcond=None)[0][0]; X0=X0*(1 if k<3 else s**.5)
    return X,C
def fit(h_V,npz,size=1.,smooth=1e-6):
    """Restituisce la deformazione da applicare ai vertici base e le camere nello stesso spazio."""
    d=np.load(npz,allow_pickle=True); X=marks(h_V); n=len(X); V=[]
    for k in d['viste']: p=d['p_'+str(k)]; V.append(dict(p=p,w=d['w_'+str(k)],yaw=float(d['y_'+str(k)]),fix=float(d['fix_'+str(k)])))
    Y,C=solve(X,V); a=X-X.mean(0); b=Y-Y.mean(0); U,s,Vt=np.linalg.svd(b.T@a); R=(U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt).T; sc=s.sum()/(b**2).sum()*size; Z=(b@R.T)*sc+X.mean(0)   # allineato alla testa base
    pr=((X[:,None]*V3(-1,1,1)-X[None])**2).sum(2).argmin(1); M_=Z[pr]*V3(-1,1,1); M_[:,0]+=2*Z[MID,0].mean(); Z=np.stack([Z[:,0]*.6+M_[:,0]*.4,Z[:,1]*.6+M_[:,1]*.4,(Z[:,2]+M_[:,2])/2],1)   # la profondita' vista da un lato vale anche per l'altro
    return X,Z,(V,C,Y.mean(0),R,sc,X.mean(0))
def tomodel(cam,P):
    """Punti della testa deformata -> pixel di ogni vista."""
    V,C,ym,R,sc,xm=cam; Q=((P-xm)/sc)@R+ym; return [project(c,Q) for c in C]

def warp(V0,npz,size=1.,back=.85):
    """Porta la testa base sulla forma letta nelle foto; collo e spalle restano al corpo."""
    X,Z,cam=fit(V0,npz); W=base_head(V0); e=X[[33,133,362,263]].mean(0); nb=W.shape[0]
    S_=lambda P:e+(P-e)*size                       # testa piu' piccola o grande rispetto al corpo
    zr=X[468:,2].mean(); SB=lambda P:S_(np.stack([P[:,0],P[:,1],np.where(P[:,2]<zr,zr+(P[:,2]-zr)*back,P[:,2])],1))
    Vh=V0[:nb][W>.98]; k=(Vh[:,1]>X[10,1]+.022)|((Vh[:,2]<X[:468,2].min()-.045)&(Vh[:,1]>X[152,1]-.01)); an=Vh[k][::17]; ch=X[152]; nk=V0[:nb][(V0[:nb,1]<ch[1]-.055)&(V0[:nb,1]>ch[1]-.12)&(np.abs(V0[:nb,0])<.09)][::9]
    # deformazione larga su tutta la testa, poi dettaglio locale: le palpebre restano pulite
    ey=np.zeros(len(X),bool); ey[EYES]=True; m=(V0[:,1]>ch[1]-.12)&(np.abs(V0[:,0])<.13)&(V0[:,1]<9); fade=lambda P:ss(ch[1]-.115,ch[1]-.050,P[:,1])[:,None]
    def go(src,dst,sm,P):
        src,i=np.unique(np.round(src,5),axis=0,return_index=True); return P+RBFInterpolator(src,dst[i]-src,kernel='thin_plate_spline',smoothing=np.asarray(sm)[i])(P)
    g=~ey; src=np.concatenate([X[g],an,nk]); dst=np.concatenate([S_(Z)[g],SB(an),nk]); Q=V0[m]; sg=np.where(np.arange(len(src))<g.sum(),2e-4,1e-7); sg[g.sum()-10:g.sum()]=3e-3; Q1=go(src,dst,sg,Q); X1=go(src,dst,sg,X)
    lid=[k for k in LIDS]; far=np.concatenate([X1[g][::3],SB(an)[::4],nk[::3]]); s2=np.concatenate([X1[lid],far]); d2=np.concatenate([X1[lid]*.35+S_(Z)[lid]*.65,far]); d2[:len(lid),2]=X1[lid][:,2]
    Q2=go(s2,d2,np.full(len(s2),1e-4),Q1); V=V0.copy(); V[m]+=(Q2-Q)*fade(Q)
    info=dict(e=e,size=size,cam=cam); d=np.load(npz,allow_pickle=True); return (nuca(V,info,d) if 'sag_r' in d else V),info
def leggi_sagoma(img,npz,riga=(30,496),fronte=(2,446),profilo=(451,893),capelli=((30,18),(330,18),(415,3),(430,0))):
    """Contorno di nuca e collo letto dalla foto (profilo rivolto a sinistra), senza lo spessore dei capelli. Lo salva accanto ai punti."""
    from PIL import Image
    I=np.asarray(Image.open(img).convert('RGB'),float)/255; pelle=~((I.max(2)-I.min(2)<.085)&(I.mean(2)>.38)); r=np.arange(*riga)
    def bordi(y,a,b): k=np.nonzero(np.convolve(pelle[y,a:b],np.ones(5),'valid')==5)[0]; return (a+k[0],a+k[-1]+4) if len(k) else (np.nan,np.nan)
    f=np.array([bordi(y,*fronte) for y in r],float); p=np.array([bordi(y,*profilo)[1] for y in r],float)-np.interp(r,*np.array(capelli,float).T); d=dict(np.load(npz,allow_pickle=True)); d.update(sag_r=r,sag_f=f,sag_p=p); np.savez(npz,**d)
def nuca(V,info,d):
    """Nuca e collo sulla sagoma della foto: i punti del volto non arrivano fin li' e la base li ha piu' larghi e arretrati."""
    from scipy.ndimage import gaussian_filter1d
    B=base(); nb=max(max(B[2][i]) for i in B[4]['body'])+1; ea=np.zeros(len(V),bool); X=marks(V); PX=pixels(info,V); PM=pixels(info,X); kp=[str(k) for k in d['viste']].index('p')
    for sd in 'lr': i,q=target(f'ears/{sd}-ear-scale-incr'); q=np.linalg.norm(q,axis=1); ea[i[q>.02*q.max()]]=True
    ok=(np.abs(V[:nb,0])<.115)&~ea[:nb]; F=[B[2][i] for i in B[4]['body']]; E=np.array(sorted({tuple(sorted((f[a],f[(a+1)%len(f)]))) for f in F for a in range(len(f))})); E=E[ok[E].all(1)]
    def fetta(px,r):
        a,b=px[E[:,0]],px[E[:,1]]; q=(a[:,1]-r)*(b[:,1]-r)<0; a,b=a[q],b[q]
        if not len(a): return np.nan,np.nan
        x=a[:,0]+(b[:,0]-a[:,0])*(r-a[:,1])/(b[:,1]-a[:,1]); return x.min(),x.max()
    r=d['sag_r'].astype(float); mf=np.array([fetta(PX[0],y) for y in r]); mp=np.array([fetta(PX[kp],y)[1] for y in r]); g=np.arange(0,700.); em=PM[kp][468+5:468+10] if PM[kp][468:473,0].mean()<0 else PM[kp][468:473]; ch=PM[kp][152]; s=np.linalg.norm(PM[0][152]-PM[0][10])/np.linalg.norm(X[152]-X[10])
    # profilo: la nuca viene avanti, l'orecchio resta sul suo attacco; sotto il collo si torna al corpo
    k=np.isfinite(mp)&np.isfinite(d['sag_p'])&(r>ch[1]-310); D=np.interp(g,np.r_[ch[1]-385,ch[1]-350,r[k],ch[1]+62],np.r_[0,.5*(d['sag_p']-mp)[k][0],(d['sag_p']-mp)[k],0]); D=np.minimum(gaussian_filter1d(D,9),0); bm=gaussian_filter1d(np.interp(g,r[np.isfinite(mp)],mp[np.isfinite(mp)]),6)
    y=PX[kp][:,1]; xc=np.interp(y,[ch[1]-110,ch[1]-40],[ch[0]+172,ch[0]+112]); x=np.where(ea,em[:,0].mean()-12,PX[kp][:,0]); t=np.clip((x-xc)/np.maximum(np.interp(y,g,bm)-xc,20),0,1.15)**1.35; dz=np.interp(y,g,D)*t/s; O=V.copy(); m=(V[:,1]>X[152,1]-.11)&(np.abs(V[:,0])<.13); O[m,2]-=dz[m]
    # fronte: larghezza del collo, solo sotto la linea della mandibola
    w=lambda A:A[:,1]-A[:,0]; k=np.isfinite(w(mf))&np.isfinite(w(d['sag_f']))&(r>ch[1]-60)&(r<ch[1]+22); K=np.interp(g,np.r_[ch[1]-75,r[k],ch[1]+42],np.r_[1,np.minimum(1.03,(w(d['sag_f'])/w(mf))[k]),1]); K=gaussian_filter1d(K,6); q=V[:,1]-(X[152,1]-.012+.42*(X[152,2]-V[:,2])); k_=1+(np.interp(PX[0][:,1],g,K)-1)*ss(.012,-.012,q)*m; cx=X[MID,0].mean(); O[:,0]=cx+(V[:,0]-cx)*k_
    print('  nuca mm',np.round(D[::40]/s*1000).tolist(),'collo x%.2f'%K.min(),flush=True); return O
def base_head(V0):
    d,w=rig(); n=max(max(base()[2][i]) for i in base()[4]['body'])+1; W=np.zeros(n)
    for b,l in w.items():
        if mapb(b)=='Head' and len(l): a=np.array(l); i=a[:,0].astype(int); k=i<n; np.add.at(W,i[k],a[k,1])
    return W
def pixels(info,V):
    """Vertici (spazio base deformato) -> pixel di ogni vista."""
    e,s=info['e'],info['size']; return tomodel(info['cam'],e+(V-e)/s)

def raster(uv,size):
    """Per ogni triangolo in UV: indici dei texel e coordinate baricentriche."""
    p=uv*[size,-size]+[0,size]-.5; a,b,c=p; x0,y0=np.floor(p.min(0)).astype(int)-1; x1,y1=np.ceil(p.max(0)).astype(int)+2; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,size),min(y1,size)
    if x1<=x0 or y1<=y0: return None
    X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9: return None
    u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; e=.8/max(1e-6,math.sqrt(abs(d))); k=(u>=-e)&(v>=-e)&(u+v<=1+e); return Y[k],X[k],np.stack([1-u[k]-v[k],u[k],v[k]],1)
def sample(im,p):
    from scipy.ndimage import map_coordinates
    return np.stack([map_coordinates(im[...,k],[p[:,1],p[:,0]],order=1,mode='nearest') for k in range(im.shape[2])],1)
def photoskin(h,npz,img,base,out,size=2048,scalp=None,patch=None,grana=0.,grigi=False):
    """Pelle: le foto proiettate sul volto, la pelle base intonata dove le foto non arrivano."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter,binary_erosion
    I=np.asarray(Image.open(img).convert('RGB'),float)/255; d=np.load(npz,allow_pickle=True); V=h.V0; nb=h.nb; F=[];T=[]
    W=h.W[:,BN.index('Head')]+h.W[:,BN.index('neck_01')]
    for i in h.g['body']:
        f,t=h.F[i],h.T[i]
        if max(W[j] for j in f)>.02: F+=[(f[0],f[k],f[k+1]) for k in range(1,len(f)-1)]; T+=[(t[0],t[k],t[k+1]) for k in range(1,len(t)-1)]
    F,T=np.array(F),np.array(T); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],fn) for k in range(3)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    sat=I.max(2)-I.min(2); from scipy.ndimage import binary_dilation,binary_opening; mI=I.mean(2); grigio=binary_dilation(binary_opening(((sat<.10)&(mI>.52)|(sat<.065)&(mI>.38))&(I[...,0]-I[...,2]<.03),iterations=2),iterations=3)   # fondo, maglietta e fascia grigi: aree larghe, il bianco dell'occhio resta
    bad=((sat<.075)&(mI>.62) if not grigi else grigio)|binary_dilation((I[...,0]-I[...,1]>.40)&(I[...,1]<.33)&(I[...,0]>.45),iterations=5); good=binary_erosion(~bad,iterations=5).astype(float); good=gaussian_filter(good,2.5)*binary_erosion(~bad,iterations=3); 
    if grigi:                                    # occhiaie: la macchia livida sotto le palpebre, piu' marcata di come la rende la luce piatta
        yy,xx=np.mgrid[:I.shape[0],:I.shape[1]]
        for n in d['viste']:
            p=d['p_'+str(n)]
            for G_,a_,b_ in(((23,230,229,231,110),33,133),((253,450,449,451,339),263,362)):
                e_=np.linalg.norm(p[a_]-p[b_]); c=p[list(G_)].mean(0)+V3(0,1,0)[:2]*e_*.10
                if str(n)=='p' and a_==33 or e_<6: continue
                g_=np.exp(-(((xx-c[0])/(e_*.72))**2+((yy-c[1])/(e_*.36))**2))[...,None]; I=I*(1-g_*V3(.15,.19,.15))
        k_=(ss(.16,.09,sat)*ss(.55,.40,mI))[...,None]; I=I*(1-k_*(1-V3(.90,.80,.70)))     # i capelli in foto riflettono il fondo: tinta calda
        I=np.clip(I+.45*(I-np.stack([gaussian_filter(I[...,k],5.) for k in range(3)],2)),0,1)
    if grana:                                    # foto piccola: vale solo dentro l'ovale del volto
        from PIL import ImageDraw
        p=d['p_f'][OVAL]; c=p.mean(0); q=Image.new('L',(I.shape[1],I.shape[0])); ImageDraw.Draw(q).polygon([tuple(x) for x in c+(p-c)*np.array([.97,.955])],fill=255); good=gaussian_filter((np.asarray(q)>0).astype(float),2.2); good=np.clip(good*2-1,0,1)
    J=np.concatenate([I,good[...,None]],2)
    M_=V*V3(-1,1,1); NM=N*V3(-1,1,1); C=h.info['cam'][1]; R=h.info['cam'][3]; mk=marks(V); PX=[]; WT=[]; vk=[str(k) for k in d['viste']]
    for mir in(0,1):
        A_,B_n=(M_,NM) if mir else (V,N); px=pixels(h.info,A_); pm=pixels(h.info,mk)
        for k,name in enumerate(vk):
            gola=ss(.004,-.018,A_[:,1]-(mk[152,1]-.012+.42*(mk[152,2]-A_[:,2]))) if grigi and mir and abs(float(d['y_'+name]))<10 else None   # la gola usa la foto di fronte anche specchiata: luce uguale sui due lati
            if gola is None and mir and abs(float(d['y_'+name]))<10: PX.append(None); WT.append(None); continue
            w=d['w_'+name]; m=(w>.5)&(np.arange(len(w))<468); r=d['p_'+name][m]-pm[k][m]; m2=np.linalg.norm(r,axis=1)<14; q=px[k]+RBFInterpolator(pm[k][m][m2]+np.random.RandomState(0).normal(0,.01,(m2.sum(),2)),r[m2],kernel='thin_plate_spline',smoothing=400.,degree=1)(np.clip(px[k],pm[k][m][m2].min(0),pm[k][m][m2].max(0)))
            Rv=Ro.from_euler('yxz',C[k][1:4]).as_matrix(); nz_=((B_n@R)@Rv.T)[:,2]; side=1. if not float(d['y_'+name]) else np.clip(ss(-.012,.012,A_[:,0]),0,1)
            dietro=ss(-.090,-.060,A_[:,2]-mk[152,2])+ss(.030,.045,A_[:,1]-mk[152,1]) if grigi and not float(d['y_'+name]) else 1.   # di fronte, dietro la mandibola si vedono i capelli della nuca: quella pelle la da' il profilo
            PX.append(q); collo=ss(-.085,-.050,A_[:,1]-(mk[152,1]-.012+.42*(mk[152,2]-A_[:,2]))) if grigi else 1.; WT.append(np.minimum(dietro,1.)*collo*np.clip(nz_,0,1)**(3 if not float(d['y_'+name]) else 4)*side*(1. if not float(d['y_'+name]) else .55 if name=='q' else .8)*(1. if gola is None else gola))
    b=Image.open(base).convert('RGB').resize((size,size),3); B0=np.asarray(b,float)/255; acc=np.zeros((size,size,3)); wa=np.zeros((size,size)); uv=h.uv; cov=np.zeros((size,size),bool)
    for f,t in zip(F,T):
        r=raster(uv[t],size)
        if r is None: continue
        y,x,bc=r; cov[y,x]=True; ac=np.zeros((len(y),3)); w_=np.zeros(len(y))
        for q,w in zip(PX,WT):
            if q is None or w[f].max()<.01: continue
            s_=sample(J,bc@q[f]); g=np.clip(bc@w[f],0,1)*s_[:,3]; ac+=s_[:,:3]*g[:,None]; w_+=g
        k=w_>wa[y,x]; acc[y[k],x[k]]=ac[k]; wa[y[k],x[k]]=w_[k]
    if grana:                                    # capelli bianchi: niente rasatura scura disegnata sul cuoio capelluto
        yy=np.zeros((size,size)); hx=h.V0
        for f,t_ in zip(F,T):
            r=raster(uv[t_],size)
            if r is None: continue
            y,x,bc=r; q=bc@hx[f]; e_=(MAP and (V[MAP['I'][[33,133,362,263],0]]).mean(0)); yy[y,x]=np.maximum(ss(.030,.045,q[:,1]-e_[1]),ss(-.050,-.065,q[:,2]-e_[2])*ss(-.075,-.055,q[:,1]-e_[1]))
        lm=B0.mean(2); mc=cov.astype(float); g_=lambda A,q:gaussian_filter(A*mc,q)/np.maximum(gaussian_filter(mc,q),1e-3); lb=g_(lm,size*.004); ok=cov&(yy<.05); ref=np.median(B0[ok],0); w=(ss(.97,.80,lb/ref.mean())*yy)[...,None]; w=np.stack([gaussian_filter(w[...,0],size*.0015)]*3,2); q=np.random.RandomState(1); mac=gaussian_filter(q.rand(size,size),size*.0035); mac=ss(1.6,3.0,(mac-mac.mean())/mac.std())[...,None]
        B0=B0*(1-w)+w*ref*V3(.98,1.03,1.02)*np.clip((lm/np.maximum(lb,.02))[...,None],.6,1.3)**.35*(1-.20*mac*V3(.7,1,1.15))
    P_=acc/np.maximum(wa,1e-6)[...,None]; t=np.clip(wa/.05,0,1); face=(wa>.4); skin=face&(P_[...,0]>.45)&(P_[...,0]-P_[...,2]>.08); gain=np.median(P_[skin],0)/np.median(B0[skin],0); O=np.clip(B0*gain,0,1)
    if grigi:                                    # pori e rughe sotto la risoluzione della foto
        m=(wa>.02).astype(float); sg=size*.0024; r=np.clip(B0/np.maximum(np.stack([gaussian_filter(B0[...,k]*m,sg)/np.maximum(gaussian_filter(m,sg),1e-3) for k in range(3)],2),.02),.6,1.5); P_=np.clip(P_*(1+(r-1)*.6),0,1); t=ss(.02,.42,wa)
        yy=np.zeros((size,size)); jy=V[:,1]-(mk[152,1]-.012+.42*(mk[152,2]-V[:,2]))   # collo: via l'ombra dello studio verso la nuca, il chiaroscuro lo fa il motore
        for f,t_ in zip(F,T):
            z_=raster(uv[t_],size)
            if z_ is not None: y,x,bc=z_; yy[y,x]=ss(.0,-.022,bc@jy[f])
        lp=P_.mean(2); ok=((wa>.02)&(lp>.20)&(yy>.02)).astype(float); rif=np.percentile(lp[(ok>0)&(wa>.3)],62); vi=(ok>0)&(np.abs(lp-rif)<.05); so=np.maximum(gaussian_filter(ok,size*.010),1e-3)
        P_=np.clip(P_*np.stack([1+(np.clip(np.median(P_[...,k][vi])/np.maximum(gaussian_filter(P_[...,k]*ok,size*.010)/so,.05),.7,2.)**.9-1)*yy*(ok>0) for k in range(3)],2),0,1)   # canale per canale: anche la tinta torna uniforme
        if scalp is not None:                    # sotto l'attaccatura i pixel scuri sono capelli o bordo della foto: li' torna la pelle
            sv_=scalp(h.P)+.018; mm=np.zeros((size,size)); die=np.zeros((size,size)); sfu=np.zeros((size,size)); fz=ss(h.eye[2]-.040,h.eye[2]-.065,h.P[:,2]); ea=np.zeros(len(V),bool); e2=ea.copy()
            for sd in 'lr': i_,q_=target(f'ears/{sd}-ear-scale-incr'); q_=np.linalg.norm(q_,axis=1); ea[i_[q_>.40*q_.max()]]=True; i_,q_=target(f'ears/{sd}-ear-wing-incr'); q_=np.linalg.norm(q_,axis=1); e2[i_[q_>.12*q_.max()]]=True
            dv=ss(h.eye[2]-.070,h.eye[2]-.095,h.P[:,2])*~ea*(h.P[:,1]>h.chin-.075)
            for f,t_ in zip(F,T):
                z_=raster(uv[t_],size)
                if z_ is not None: y,x,bc=z_; mm[y,x]=ss(.002,-.004,bc@sv_[f]); die[y,x]=bc@dv[f]; k_=bc@sv_[f]; sfu[y,x]=(bc@fz[f])*(.18+.60*ss(.024,.0,k_))*(k_>-.004)   # nuca rasata a sfumare: la pelle traspare sempre di piu' verso l'attaccatura
            vic_=ss(.012,.003,np.min(np.linalg.norm(h.P[:len(V),None]-h.P[:len(V)][e2][None,::4],axis=2),1)); or_=np.zeros((size,size)); tem=np.zeros((size,size)); q_=h.P; tv=ss(-.044,-.028,sv_-.018)*ss(h.eye[2]-.037,h.eye[2]-.055,q_[:,2])*ss(.050,.058,np.abs(q_[:,0]))*ss(h.eye[1]-.010,h.eye[1]+.002,q_[:,1]); tv[:len(V)]*=~e2
            for f,t_ in zip(F,T):
                z_=raster(uv[t_],size)
                if z_ is not None: y,x,bc=z_; or_[y,x]=bc@vic_[f]; tem[y,x]=bc@tv[f]
            lo_=gaussian_filter(P_.mean(2)*(wa>.02),size*.0015)/np.maximum(gaussian_filter((wa>.02).astype(float),size*.0015),1e-3); P_=P_*(1-or_*(1-np.clip(rif*.97/np.maximum(lo_,.05),.62,1.)))[...,None]   # riflesso dello studio su lobo e trago: via, resta il colore
            tem=gaussian_filter(tem,size*.0012)
            lp=P_.mean(2)/rif; buio=gaussian_filter(np.maximum(yy*ss(.74,.52,lp),die*ss(.92,.72,lp))*mm*(wa>.01),size*.0025)/np.maximum(gaussian_filter(cov.astype(float),size*.0025),.05); t=t*(1-np.clip(buio*1.6,0,1))*(1-gaussian_filter(sfu,size*.0015))*(1-.80*tem)
        g=lambda A,q:gaussian_filter(A,q); sk=skin.astype(float); q=size*.022; D=g(sk,q); vic=ss(.02,.22,D)[...,None]; cv=cov.astype(float); O=O*(1-vic)+vic*np.clip(O*np.stack([g(P_[...,k]*sk,q)/np.maximum(D,1e-4)/np.maximum(g(O[...,k]*cv,q)/np.maximum(g(cv,q),1e-3),.05) for k in range(3)],2),0,1)   # la pelle base prende il tono della foto vicina
    if grana:                                    # i pori, le rughe e le macchie sotto la risoluzione della foto vengono dalla pelle base
        m=(wa>.02).astype(float); sg=size*.0030*grana; bl=lambda A:np.stack([gaussian_filter(A[...,k]*m,sg)/np.maximum(gaussian_filter(m,sg),1e-3) for k in range(3)],2); r=np.clip(B0/np.maximum(bl(B0),.02),.55,1.5); ed=skin&(wa<.75); gain=np.median(P_[ed],0)/np.median(B0[ed],0) if ed.sum()>500 else gain; O=np.clip(B0*gain,0,1); t=np.clip(wa/.55,0,1)**1.3; t=t*t*(3-2*t); wide=np.stack([gaussian_filter(P_[...,k]*m,sg*1.7)/np.maximum(gaussian_filter(m,sg*1.7),1e-3) for k in range(3)],2); P_=np.clip(P_+.75*(P_-wide),.02,1)*(1+(r-1)*.9)   # le rughe della foto, rese piu' incise
        q_=lambda A:np.clip((A.mean(2,keepdims=True)+(A-A.mean(2,keepdims=True))*1.20)*.95,0,1); O,P_=q_(O),q_(P_)
    # il passaggio tra foto e pelle base si fa sulle basse frequenze
    if scalp is not None:                       # sommita' e nuca: capelli presi da un ritaglio della foto, seguendo la testa
        O_=O.copy(); x0,y0,x1,y1=patch; HP=I[y0:y1,x0:x1]; sv=scalp(h.P); hx=h.P
        for f,t_ in zip(F,T):
            if sv[f].max()<(-.050 if grigi else -.004): continue
            r=raster(uv[t_],size)
            if r is None: continue
            y,x,bc=r; q=bc@hx[f]; k=bc@sv[f]; a=np.arctan2(q[:,0],q[:,1]-(h.eye[1]+.02)); u=np.abs(((q[:,2]+.12)/.24*1.0)%2-1); v=np.abs((a/1.9+.03*np.sin(q[:,2]*40))%2-1); c=sample(HP,np.stack([(1-u)*(x1-x0-1),v*(y1-y0-1)],1)); g=ss(-.002,.010,k)[:,None]; nz=ss(h.eye[2]-.040,h.eye[2]-.065,q[:,2])*ss(h.eye[1]+.02,h.eye[1]-.02,q[:,1]) if grigi else np.zeros(len(k)); g=g*(1-nz*(.05+.42*ss(.022,.0,k)))[:,None]; g=np.maximum(g,.86*tem[y,x][:,None]) if grigi else g; O[y,x]=O_[y,x]*(1-g)+np.minimum(c*(1+.3*nz[:,None]),1-nz[:,None]*V3(.76,.80,.83))*g
    O=O*(1-t[...,None])+P_*t[...,None]; Image.fromarray((O*255+.5).astype(np.uint8)).save(out); print('  pelle da foto: copertura %.2f guadagno'%(t[cov].mean()),np.round(gain,2),flush=True); return out

def mean_hair(img,box):
    from PIL import Image
    I=np.asarray(Image.open(img).convert('RGB').crop(box),float)/255; return I.reshape(-1,3).mean(0)

def capelli(h,npz,img,dy,mask,out,patch,size=2048,vista=0):
    """Capigliatura dalla foto coi capelli sciolti (stessa inquadratura, dy pixel piu' in basso):
    spessore dalle sagome di fronte e profilo, ciocche proiettate sulla massa gonfiata. Restituisce lo spessore per vertice."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter,binary_opening,binary_erosion,map_coordinates
    from scipy.spatial import cKDTree
    I=np.asarray(Image.open(img).convert('RGB'),float)[dy:]/255; d=np.load(npz,allow_pickle=True); vk=[str(k) for k in d['viste']]; nb=h.nb; V=h.V0[:nb]; P=h.P[:nb]; C=h.info['cam'][1]; R=h.info['cam'][3]
    F=[];T=[]; mP=mask(P)
    for i in h.g['body']:
        f,t=h.F[i],h.T[i]
        if max(h.W[j,BN.index('Head')]+.6*h.W[j,BN.index('neck_01')] for j in f)>.4 and max(mP[j] for j in f)>-.03: F+=[(f[0],f[k],f[k+1]) for k in range(1,len(f)-1)]; T+=[(t[0],t[k],t[k+1]) for k in range(1,len(t)-1)]
    F,T=np.array(F),np.array(T); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],fn) for k in range(3)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; us=np.unique(F); us=us[(np.abs(P[us,0])<h.hw+.006)]
    kk=P[us].std(0).sum()/V[us].std(0).sum(); sat=I.max(2)-I.min(2); mI=I.mean(2); testa=binary_opening(~((sat<.085)&(mI>.58)),iterations=5); pelle=((I[...,0]-I[...,2]>.15)&(mI>.30))|(I[...,0]-I[...,1]>.17); buona=gaussian_filter(binary_erosion(~((sat<.085)&(mI>.50))&~pelle,iterations=2).astype(float),1.2)
    c0=V3(0,V[MAP['I'][33,0],1]+.012,V[us,2].mean()); num=np.zeros(nb); den=np.zeros(nb); PX=pixels(h.info,V); pc=pixels(h.info,c0[None])
    for k,n in enumerate(vk):
        if n=='q': continue
        a=PX[k][us]-pc[k]; th=np.arctan2(a[:,1],a[:,0]); r=np.linalg.norm(a,axis=1); g=np.linspace(-np.pi,np.pi,145); H=np.linalg.norm(PX[k]-pc[k],axis=1); al=np.arctan2(*(PX[k]-pc[k]).T[::-1]); te=h.W[:nb,BN.index('Head')]>.5
        rs=np.array([max([0,*H[te&(np.abs((al-q+np.pi)%(2*np.pi)-np.pi)<.06)]]) for q in g]); rr=np.arange(30,300); x_=int(pc[k][0,0]//(I.shape[1]/3)); po=np.zeros_like(testa); po[:,int(x_*I.shape[1]/3)+2:int((x_+1)*I.shape[1]/3)-2]=1; po=(po&testa).astype(float)     # solo il suo riquadro, fino al primo vuoto
        ph=np.array([rr[np.append(map_coordinates(po,[pc[k][0,1]+rr*np.sin(q),pc[k][0,0]+rr*np.cos(q)],order=0)<.5,True).argmax()-1] for q in g]); de=gaussian_filter((ph-rs)/C[k][0]*kk,1.5,mode='wrap')
        Rv=Ro.from_euler('yxz',C[k][1:4]).as_matrix(); nz_=((N[us]@R)@Rv.T)[:,2]; w=(1-np.abs(nz_))**2+.02; num[us]+=w*np.interp(th,g,de); den[us]+=w; print('  sagoma',n,'spessore mm',np.round(de[(g>-2.8)&(g<-.3)][::8]*1000).tolist())
    t=np.clip(num/np.maximum(den,1e-6),.004,.034); tr=cKDTree(V[us]); _,ix=tr.query(V[us],k=14); q=t[us]
    for _ in range(4): q=q[ix].mean(1)
    t=np.zeros(nb); t[us]=q; e=ss(-.008,.030,mP); t=t*e; zo=h.eye[2]-.080; t=np.where(P[:,2]<zo,np.minimum(t,np.interp(P[:,1]-h.eye[1],[-.083,-.034,.02],[.0012,.0085,.034])),t);     # sfumatura: sulla nuca i capelli si assottigliano fino alla pelle
    Vd=V+N*(t/kk)[:,None]; M_,NM=Vd*V3(-1,1,1),N*V3(-1,1,1); J=np.concatenate([I,buona[...,None]],2); acc=np.zeros((size,size,3)); wa=np.zeros((size,size)); fill=np.zeros((size,size,3)); L_=[]
    for mir in(0,1):
        A_,B_=(M_,NM) if mir else (Vd,N); px=pixels(h.info,A_)
        for k,n in enumerate(vk):
            y_=abs(float(d['y_'+n]))
            if mir and y_<10: continue
            Rv=Ro.from_euler('yxz',C[k][1:4]).as_matrix(); L_.append((px[k],np.clip(((B_@R)@Rv.T)[:,2],0,1)**4*(1. if y_<10 else ss(-.02,.02,A_[:,0])*(.6 if n=='q' else 1.))))
    x0,y0,x1,y1=patch; HP=I[y0-dy:y1-dy,x0:x1]
    for f,t_ in zip(F,T):
        z=raster(h.uv[t_],size)
        if z is None: continue
        y,x,bc=z; ac=np.zeros((len(y),3)); w_=np.zeros(len(y)); q=bc@P[f]; a=np.arctan2(q[:,0],q[:,1]-(h.eye[1]+.02)); u=np.abs(((q[:,2]+.12)/.24)%2-1); v=np.abs((a/1.9+.03*np.sin(q[:,2]*40))%2-1); wb=ss(h.eye[2]-.085,h.eye[2]-.125,q[:,2])[:,None]; ub=np.abs((q[:,0]/.095+.04*np.sin(q[:,1]*55)+.5)%2-1); vb=np.abs(((h.top-q[:,1])/.080)%2-1); fill[y,x]=sample(HP,np.stack([(1-u)*(x1-x0-1),v*(y1-y0-1)],1))*(1-wb)+wb*sample(HP,np.stack([(.14+.62*ub)*(x1-x0-1),(.32+.66*vb)*(y1-y0-1)],1))   # dietro le ciocche scendono, senza raggiera
        for p_,w in L_:
            if w[f].max()<.004: continue
            s_=sample(J,bc@p_[f]); g=np.clip(bc@w[f],0,1)*s_[:,3]; ac+=s_[:,:3]*g[:,None]; w_+=g
        acc[y,x]=ac; wa[y,x]=w_
    t_=ss(.004,.09,wa)[...,None]; O=fill*(1-t_)+acc/np.maximum(wa,1e-6)[...,None]*t_; O=np.clip(O*V3(1.0,.93,.86),0,1); Image.fromarray((O*255+.5).astype(np.uint8)).save(out); print('  capelli da foto: copertura %.2f'%(t_[wa>0].mean()),flush=True); return t
