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
    V_,C,ym,R,sc,xm=cam; return V,dict(e=e,size=size,cam=cam)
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
def photoskin(h,npz,img,base,out,size=2048,scalp=None,patch=None,grana=0.):
    """Pelle: le foto proiettate sul volto, la pelle base intonata dove le foto non arrivano."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter,binary_erosion
    I=np.asarray(Image.open(img).convert('RGB'),float)/255; d=np.load(npz,allow_pickle=True); V=h.V0; nb=h.nb; F=[];T=[]
    W=h.W[:,BN.index('Head')]+h.W[:,BN.index('neck_01')]
    for i in h.g['body']:
        f,t=h.F[i],h.T[i]
        if max(W[j] for j in f)>.02: F+=[(f[0],f[k],f[k+1]) for k in range(1,len(f)-1)]; T+=[(t[0],t[k],t[k+1]) for k in range(1,len(t)-1)]
    F,T=np.array(F),np.array(T); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],fn) for k in range(3)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    sat=I.max(2)-I.min(2); from scipy.ndimage import binary_dilation; bad=((sat<.075)&(I.mean(2)>.62))|binary_dilation((I[...,0]-I[...,1]>.40)&(I[...,1]<.33)&(I[...,0]>.45),iterations=5); good=binary_erosion(~bad,iterations=5).astype(float); good=gaussian_filter(good,2.5)*binary_erosion(~bad,iterations=3); 
    if grana:                                    # foto piccola: vale solo dentro l'ovale del volto
        from PIL import ImageDraw
        p=d['p_f'][OVAL]; c=p.mean(0); q=Image.new('L',(I.shape[1],I.shape[0])); ImageDraw.Draw(q).polygon([tuple(x) for x in c+(p-c)*np.array([.97,.955])],fill=255); good=gaussian_filter((np.asarray(q)>0).astype(float),2.2); good=np.clip(good*2-1,0,1)
    J=np.concatenate([I,good[...,None]],2)
    M_=V*V3(-1,1,1); NM=N*V3(-1,1,1); C=h.info['cam'][1]; R=h.info['cam'][3]; mk=marks(V); PX=[]; WT=[]; vk=[str(k) for k in d['viste']]
    for mir in(0,1):
        A_,B_n=(M_,NM) if mir else (V,N); px=pixels(h.info,A_); pm=pixels(h.info,mk)
        for k,name in enumerate(vk):
            if mir and abs(float(d['y_'+name]))<10: PX.append(None); WT.append(None); continue
            w=d['w_'+name]; m=(w>.5)&(np.arange(len(w))<468); r=d['p_'+name][m]-pm[k][m]; m2=np.linalg.norm(r,axis=1)<14; q=px[k]+RBFInterpolator(pm[k][m][m2]+np.random.RandomState(0).normal(0,.01,(m2.sum(),2)),r[m2],kernel='thin_plate_spline',smoothing=400.,degree=1)(np.clip(px[k],pm[k][m][m2].min(0),pm[k][m][m2].max(0)))
            Rv=Ro.from_euler('yxz',C[k][1:4]).as_matrix(); nz_=((B_n@R)@Rv.T)[:,2]; side=1. if not float(d['y_'+name]) else np.clip(ss(-.012,.012,A_[:,0]),0,1)
            PX.append(q); WT.append(np.clip(nz_,0,1)**(3 if not float(d['y_'+name]) else 4)*side*(1. if not float(d['y_'+name]) else .55 if name=='q' else .8))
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
    if grana:                                    # i pori, le rughe e le macchie sotto la risoluzione della foto vengono dalla pelle base
        m=(wa>.02).astype(float); sg=size*.0030*grana; bl=lambda A:np.stack([gaussian_filter(A[...,k]*m,sg)/np.maximum(gaussian_filter(m,sg),1e-3) for k in range(3)],2); r=np.clip(B0/np.maximum(bl(B0),.02),.55,1.5); ed=skin&(wa<.75); gain=np.median(P_[ed],0)/np.median(B0[ed],0) if ed.sum()>500 else gain; O=np.clip(B0*gain,0,1); t=np.clip(wa/.55,0,1)**1.3; t=t*t*(3-2*t); wide=np.stack([gaussian_filter(P_[...,k]*m,sg*1.7)/np.maximum(gaussian_filter(m,sg*1.7),1e-3) for k in range(3)],2); P_=np.clip(P_+.75*(P_-wide),.02,1)*(1+(r-1)*.9)   # le rughe della foto, rese piu' incise
        q_=lambda A:np.clip((A.mean(2,keepdims=True)+(A-A.mean(2,keepdims=True))*1.20)*.95,0,1); O,P_=q_(O),q_(P_)
    # il passaggio tra foto e pelle base si fa sulle basse frequenze
    if scalp is not None:                       # sommita' e nuca: capelli presi da un ritaglio della foto, seguendo la testa
        x0,y0,x1,y1=patch; HP=I[y0:y1,x0:x1]; sv=scalp(h.P); hx=h.P
        for f,t_ in zip(F,T):
            if sv[f].max()<-.004: continue
            r=raster(uv[t_],size)
            if r is None: continue
            y,x,bc=r; q=bc@hx[f]; k=bc@sv[f]; a=np.arctan2(q[:,0],q[:,1]-(h.eye[1]+.02)); u=np.abs(((q[:,2]+.12)/.24*1.0)%2-1); v=np.abs((a/1.9+.03*np.sin(q[:,2]*40))%2-1); c=sample(HP,np.stack([(1-u)*(x1-x0-1),v*(y1-y0-1)],1)); g=ss(-.002,.010,k)[:,None]; O[y,x]=O[y,x]*(1-g)+c*g
    O=O*(1-t[...,None])+P_*t[...,None]; Image.fromarray((O*255+.5).astype(np.uint8)).save(out); print('  pelle da foto: copertura %.2f guadagno'%(t[cov].mean()),np.round(gain,2),flush=True); return out

def mean_hair(img,box):
    from PIL import Image
    I=np.asarray(Image.open(img).convert('RGB').crop(box),float)/255; return I.reshape(-1,3).mean(0)
