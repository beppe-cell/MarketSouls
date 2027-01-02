"""I pensionati della foto: corpi veri, capi tagliati sulla foto, strati veri sotto le aperture. Nessuna mostruosita': solo consumati."""
from clienti import *
from scarpe import antinfortunistica,calzini
from sarto import *
import face
from scipy.ndimage import grey_closing
FOTO=RF+'clienti_1.jpg'
@functools.lru_cache(None)
def foto():
    from PIL import Image
    return np.asarray(Image.open(FOTO).convert('RGB'),float)/255
class Scatto:
    """La foto come foglio a una vista: quote note (metri, pixel), ascisse in scala attorno alla mezzeria."""
    def __init__(s,box,cx,k,quote):
        a,b=box; c=foto()[:,a:b]; bg=np.median(np.concatenate([foto()[:,4:60],foto()[:,1295:1340]],1),axis=1,keepdims=True); s.v=dict(f=dict(I=c,m=np.abs(c-bg).max(2)>.10)); s.a=a; s.cx=cx; s.k=k; s.q=np.array(sorted(quote))
    def py(s,Y): return np.interp(Y,s.q[:,0],s.q[:,1])
    def Y(s,p): return np.interp(p,s.q[::-1,1],s.q[::-1,0])
    def yy(s,v): return s.Y(np.arange(s.v['f']['I'].shape[0]))
    def px(s,v,X,Y): return np.stack([s.cx-s.a+X/s.k,s.py(Y)],1)
    def poli(s,*P,no=()):
        """Maschera da poligoni in pixel della foto intera."""
        from PIL import Image,ImageDraw
        h,w=s.v['f']['I'].shape[:2]; im=Image.new('L',(w,h)); g=ImageDraw.Draw(im); [g.polygon([(x-s.a,y) for x,y in p],fill=255) for p in P]; [g.polygon([(x-s.a,y) for x,y in p],fill=0) for p in no]; return np.asarray(im)>0
    def stoffa(s,m,erode=2,sig=15,trama=None,fine=6.,**k):
        """trama=(x0,y0,x1,y1): ritaglio pulito della stoffa, ripetuto dove la foto e' coperta o vista di taglio."""
        c=Cloth(s,lambda v,I,y:m,erode,sig,**k); C,d=c.L['f']; c.k=s.k; g=lambda A,q:np.stack([gaussian_filter(A[...,i],q) for i in range(3)],2); c.B=g(C,5.); c.T=None
        if trama:
            x0,y0,x1,y1=trama; q=C[y0:y1,x0-s.a:x1-s.a]; e=d[y0:y1,x0-s.a:x1-s.a]; c.T=q/np.maximum(g(q,fine),1e-3); c.D=e-gaussian_filter(e,fine); w=gaussian_filter(binary_erosion(m&s.v['f']['m'],iterations=erode+1).astype(float),1.2)[...,None]; Y,X=np.mgrid[:C.shape[0],:C.shape[1]]; t,_=ripeti(c,X.ravel()*s.k,Y.ravel()*s.k); c.L['f']=(C*w+c.B*t.reshape(C.shape)*(1-w),d)
        return c
    def tab(s,T):
        """Tabella (riga, sinistra, destra) in pixel -> (quota, mezza larghezza) in metri."""
        return np.array(sorted((float(s.Y(r)),(b-a)/2*s.k) for r,a,b in T))
def ripeti(c,u,v):
    """Trama specchiata, in metri: (rapporto di colore, rilievo)."""
    h,w=c.D.shape; f=lambda a,n:np.abs((a/c.k)%(2*(n-1))-(n-1)); k=[f(v,h),f(u,w)]; return np.stack([map_coordinates(c.T[...,i],k,order=1) for i in range(3)],1),map_coordinates(c.D,k,order=1)
def triplo(cl,p,P,N,C,d,peso=1.):
    """Dove la superficie gira via dalla foto il colore largo resta, la trama segue la superficie."""
    if cl.T is None: return C,d
    B=np.stack([map_coordinates(cl.B[...,i],[p[:,1],p[:,0]],order=1,mode='nearest') for i in range(3)],1); a=np.abs(N); w=(1-ss(.45,.80,a[:,2]))*peso; s_=a[:,0]**3/(a[:,0]**3+a[:,1]**3+1e-6); t1,d1=ripeti(cl,P[:,2],P[:,1]); t2,d2=ripeti(cl,P[:,0],P[:,2]); t=t1*s_[:,None]+t2*(1-s_)[:,None]; e=d1*s_+d2*(1-s_); C=C*(1-w)[:,None]+B*t*w[:,None]; d=d*(1-w)+e*w; b=ss(-.05,-.45,N[:,2])*peso; t3,d3=ripeti(cl,P[:,0]+.31,P[:,1]); o=.10*nz(P*V3(1,.35,1),13)+.06*nz(P*V3(1,.6,1),31)   # la schiena: solo trama, col colore pieno e pieghe larghe
    return C*(1-b)[:,None]+np.clip(cl.col,0,1)*t3*(1+.8*o)[:,None]*b[:,None],d*(1-b)+(d3*.30+o)*b
def camp(cl,p):
    C,d=cl.L['f']; k=[p[:,1],p[:,0]]; return np.stack([map_coordinates(C[...,i],k,order=2,mode='nearest') for i in range(3)],1).clip(0,1),map_coordinates(d,k,order=2,mode='nearest')
def manica(sc,T,s,u,sg):
    """Punto della manica in foto: s lungo il braccio, u da -1 (dentro) a 1 (fuori)."""
    T=np.array(T,float); s=np.clip(s,T[0,0]+.001,T[-1,0]-.001); c=np.stack([np.interp(s,T[:,0],T[:,i]) for i in(1,2)],1); e=np.stack([np.interp(s+.02,T[:,0],T[:,i]) for i in(1,2)],1)-np.stack([np.interp(s-.02,T[:,0],T[:,i]) for i in(1,2)],1); e/=np.linalg.norm(e,axis=1)[:,None]; n=np.stack([-e[:,1],e[:,0]],1); n*=np.where(n[:,:1]*sg<0,-1,1); return c-[sc.a,0]+n*(u*np.interp(s,T[:,0],T[:,3]))[:,None]
def apri(o,f,h=.0075):
    """Taglia il guscio dove f<0 con un bordo pulito: i vertici vicini scivolano sulla linea f=0."""
    def gr(P): e=1e-4; return np.stack([(f(P+V3(*(e*(i==k) for i in range(3))))-f(P-V3(*(e*(i==k) for i in range(3)))))/(2*e) for k in range(3)],1)
    def scivola(P,N,k,lim):
        for _ in range(4): g=gr(P[k]); g-=N[k]*(g*N[k]).sum(1)[:,None]; q=(g**2).sum(1)[:,None]; st=f(P[k])[:,None]*g/np.maximum(q,.05); l=np.linalg.norm(st,axis=1)[:,None]; P[k]-=st*np.minimum(1,lim/np.maximum(l,1e-9))
        return P
    P,N=pts(o),nrm(o); k=np.abs(f(P))<h*.5; P=scivola(P,N,k,h*.7); setpts(o,P); v=f(P); scava(o,lambda P:v<-h*.12); P,N=pts(o),nrm(o)
    e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); le=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('edge_index',le); c=np.bincount(le,minlength=len(e)); b=np.zeros(len(P),bool); b[e[c==1].ravel()]=True; b&=np.abs(f(P))<h*2.5; P=scivola(P,N,b,h); be=e[(c==1)&b[e].all(1)]; A_=sp.coo_matrix((np.ones(len(be)*2),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(len(P),len(P))).tocsr(); dg=np.asarray(A_.sum(1)).ravel(); two=dg==2; L_=laplace(o)
    for _ in range(6): Q=(A_@P)/np.maximum(dg,1)[:,None]; P[two]=P[two]*.5+Q[two]*.5
    P=scivola(P,N,b,h); B0=P.copy(); near=np.abs(f(P))<.03
    for _ in range(4): Q=L_@P; P=np.where((near&~b)[:,None],P*.5+Q*.5,B0)
    setpts(o,P); return o
def bordi(o,it=12):
    """Leviga tutti i bordi liberi lungo il loro filo, poi distende la maglia vicina."""
    P=pts(o); e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); le=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('edge_index',le); be=e[np.bincount(le,minlength=len(e))==1]; A_=sp.coo_matrix((np.ones(len(be)*2),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(len(P),len(P))).tocsr(); dg=np.asarray(A_.sum(1)).ravel(); b=dg>0; L_=laplace(o); near=b.copy()
    for _ in range(3): near=(L_@near.astype(float))>0
    for _ in range(it): Q=(A_@P)/np.maximum(dg,1)[:,None]; P[b]=P[b]*.45+Q[b]*.55
    for _ in range(4): Q=L_@P; k=near&~b; P[k]=P[k]*.5+Q[k]*.5
    setpts(o,P); return o
def corpo_su(h,off,braccia=True):
    """Il busto vero gonfiato di off, senza la colonna del collo."""
    c=corpo(h); up=copy(c['o']); up.hide_render=False; P,N=pts(up),nrm(up); sA=np.where(P[:,0]>0,arm_coord(P,'l')[0],arm_coord(P,'r')[0]); far=ss(.13,.20,np.abs(P[:,0])); setpts(up,P+N*(off-(off+.006)*ss(.10,.24,sA)*far*braccia-(off+.006)*ss(1.20,1.10,P[:,1])*braccia)[:,None]); P=pts(up); nr,nd,zn=gola(h); rr=np.hypot(P[:,0]/nr,(P[:,2]-zn)/nd); q=(1-.55*ss(1.75,1.30,rr)*ss(1.40,1.44,P[:,1]))[:,None]; setpts(up,V3(0,0,zn)*(1-q)+P*(V3(0,1,0)+q*V3(1,0,1))); return up
def misure(h,y): T=np.array(h.TORSO); T=T[T[:,0].argsort()]; return [np.interp(y,T[:,0],T[:,i]) for i in(1,2,3)]
def busto(h,W,D,y0,y1=1.33,agio=.014,n=48,chiudi=0.):
    """Loft del busto: larghezze dalla foto W, profondita' dal corpo (o da D dove cade dritto)."""
    R=[]
    for y in np.arange(y0,y1+1e-6,.03): bw,bf,bb=misure(h,y); hw=max(I1(W,y),bw+agio*.7); hd=max((bf+bb)/2+agio,I1(D,y)); zc=-.01+(bf-bb)/2; r_=1-.45*ss(y1-chiudi,y1,y) if chiudi else 1.; hw*=r_; hd*=r_; a=np.linspace(0,2*np.pi,n,endpoint=False); k=lambda q:np.sign(q)*np.abs(q)**(2/2.25); R.append(np.stack([hw*k(np.cos(a)),np.full(n,y),zc+hd*k(np.sin(a))],1))
    return loft(R)
def spalle(h,o,off,giri=2):
    """La linea delle spalle segue quella del corpo piu' lo spessore del capo."""
    bv=corpo(h)['bv']; gx=SP[:,0]; ry=lambda x,z:max([r.y for q in(1,-1) for r in[bv.ray_cast(Vector((q*x,1.7,z)),Vector((0,-1,0)))[0]] if r is not None and r.y>1.22] or [0.]); by=np.array([ry(x,z) for x in gx for z in(-.055,-.035,-.015)]).reshape(-1,3).max(1); by=np.where(by<1.23,SP[:,1]-.013-.02*(gx>.2),by); by=np.minimum(by,np.interp(.112,gx,by)+.42*np.maximum(0,.112-gx)); tg=gaussian_filter(by,.7)+off
    for _ in range(giri): P=pts(o); X=np.abs(P[:,0]); top=np.array([P[np.abs(X-x)<.007][:,1].max() for x in gx]); d=gaussian_filter(np.clip(top-tg,-.03,.08),.7); t_=np.interp(X,gx,top); P[:,1]-=np.interp(X,gx,d)*ss(t_-.17,t_-.02,P[:,1])*ss(1.20,1.30,P[:,1])*ss(.05,.08,X); setpts(o,P); mod(o,'SMOOTH',iterations=2,factor=.5); bakemods(o)
def gonna_w(P,W,y0=.98,y1=.70,bacino=.40):
    """Sotto il bacino un telo solo: peso condiviso fra bacino e cosce, sfumato fra le due gambe."""
    I=BN.index; k=ss(y0,y1,P[:,1]); s=np.clip(.5+P[:,0]/.44,0,1); Q=np.zeros_like(W); Q[:,I('pelvis')]=bacino; Q[:,I('thigh_l')]=(1-bacino)*s; Q[:,I('thigh_r')]=(1-bacino)*(1-s)   # da un fianco all'altro in modo uniforme: il telo non si stira in mezzo, alle gambe pensa src/legs.js
    arm=W[:,[I(x+q) for x in('upperarm','lowerarm','hand') for q in('_l','_r')]].sum(1); k=k*ss(.5,.1,arm); return W*(1-k)[:,None]+Q*k[:,None]
def cade(o,y0=.80,y1=1.44,pend=.10,passo=.008,vox=.0075):
    """Davanti la stoffa scende dal petto quasi a piombo: niente vestito incollato sotto il seno. Va chiamata sul guscio ancora chiuso."""
    P=pts(o); gx=np.arange(-.23,.2301,passo); gy=np.arange(y0,y1,passo); f=(P[:,2]>-.01)&(np.abs(P[:,0])<.235)&(P[:,1]>y0-.02)&(P[:,1]<y1+.02); Q=P[f]; z=np.full((len(gx),len(gy)),-.2); ix=np.round((Q[:,0]-gx[0])/passo).astype(int); iy=np.round((Q[:,1]-gy[0])/passo).astype(int); ok=(ix>=0)&(ix<len(gx))&(iy>=0)&(iy<len(gy)); np.maximum.at(z,(ix[ok],iy[ok]),Q[ok,2]); z=grey_closing(z,(3,3)); H=z.copy()
    for j in range(len(gy)-2,-1,-1): H[:,j]=np.maximum(z[:,j],H[:,j+1]-pend*passo)
    H=z+gaussian_filter(np.clip(H-z,0,.09)*(z>-.1),1.2); k=(np.clip((P[:,0]-gx[0])/passo,0,len(gx)-1),np.clip((P[:,1]-gy[0])/passo,0,len(gy)-1)); h_=map_coordinates(H,k,order=1); w=ss(-.012,.030,P[:,2])*ss(.215,.150,np.abs(P[:,0]))*ss(y0,y0+.16,P[:,1])*ss(y1,y1-.05,P[:,1]); P[:,2]+=w*np.clip(h_-P[:,2],0,.09); setpts(o,P); mod(o,'REMESH',mode='VOXEL',voxel_size=vox); bakemods(o); mod(o,'SMOOTH',iterations=6,factor=.5); bakemods(o); return o
def giacchetto(h,sc,cl,W,orlo_y,polso=.565,manL=None,manR=None,rm=None,D=((0,.0),(2,.0)),off=.012,agio=.018,apre=None,collo_m=.0205,dietro=.45,lato=1,rilievo=.022,tris=3200,bump=(420,.35),rough=.92,gonna=False,extra=None,sotto=(),specchio=0.,dens=1.15,larghe=0.,lev=1,piu=0.,coste_=0.,seno=False,ampio=1.,smanica=None):
    """Capo con maniche: busto e lembi dalla foto; apre(P) e' la distanza con segno dall'apertura davanti (<0 = aperto)."""
    c=corpo(h); W=np.array(W); D=np.array(D,float); L=[busto(h,W,D,orlo_y-.03,1.375,agio,chiudi=.115),corpo_su(h,off)]; T=np.array(h.ARM); rm=np.array(rm)
    for sd in 'lr':
        a,e,w=arm_axis(sd); l1=np.linalg.norm(e-a); S=np.unique(np.r_[np.arange(.07,polso-.02,.03),np.linspace(polso-.05,polso+.035,6)]); br=np.interp(S,T[:,0]-.192,T[:,4]); r=np.maximum(I1(rm,S),br+.007); Q=np.array([a+(e-a)/l1*s if s<l1 else e+(w-e)/np.linalg.norm(w-e)*(s-l1) for s in S]); Q-=V3(1 if sd=='l' else -1,.45,0)*(.011*ss(.51,.40,S))[:,None]; L.append(tube([tuple(q) for q in Q],list(r),n=20,smooth=0))
    for x in(-1,1): a=JA['upperarm_l']; L.append(ell((x*(a[0]+.004),a[1]-.092,a[2]-.004),(.027,.030,.050)))    # tassello sotto l'ascella: niente buco fra manica e fianco
    o=fuse(L,.0075,14); o=cade(o,.80 if seno is True else seno) if seno else o; cut(o,(0,1.512,0),(0,1,0)); cut(o,(0,orlo_y,0),(0,-1,0))
    for sd in 'lr': a,e,w=arm_axis(sd); d=(w-e)/np.linalg.norm(w-e); q=e+d*(polso-np.linalg.norm(e-a)); cut(o,q.tolist(),d.tolist()) if orlo_y>.86 and polso>.4 else taglia_polso(o,q,d,sd)
    spalle(h,o,off+.002); nr,nd,zn=gola(h); gp=lambda P:np.where(P[:,1]>1.40,.0050,.0070)+piu+.0025*al_polso(P)+.007*ss(1.0,.93,P[:,1])*ss(.72,.80,P[:,1])*(np.abs(P[:,0])<.21); fuori(h,o,gp)
    def ne(P): q=collo_m+1.3*np.maximum(0,P[:,1]-1.478); return (np.sqrt((P[:,0]/(nr+q))**2+((P[:,2]-zn+.003)/(nd+q-.003))**2)-1)*(nr+q)   # sopra le spalle il taglio si allarga: niente colonna attorno al collo
    giro_=None if smanica is None else np.array(sorted(smanica))                      # (quota, mezza larghezza) del giromanica: il capo diventa un gilet
    def f(P): a=np.where(P[:,1]>1.38,ne(P),.2); a=a if giro_ is None else np.minimum(a,I1(giro_,P[:,1])-np.abs(P[:,0])); return np.minimum(a,np.where(P[:,2]>zn+.004,apre(P),.2)) if apre else a
    isola(o); mod(o,'SMOOTH',iterations=3,factor=.5); bakemods(o); outward(o); fuori(h,o,lambda P:gp(P)+.001,2); [fuori(h,o,lambda P:np.where(P[:,1]<1.04,-.006+.025*ss(1.04,.92,P[:,1]),np.where((P[:,1]<1.36)&(P[:,2]>.02),.0035,-1.) if seno else -1.),4,BVHTree.FromPolygons(pts(q.guscio).tolist(),[list(g.vertices) for g in q.guscio.data.polygons])) for q in sotto]; apri(o,f); isola(o); outward(o); giro,o=scollo(h,o) if apre is None else (None,o); o0=copy(o); orlo(o); I=BN.index; arms=[[I(x+q) for x in('upperarm','lowerarm','hand')] for q in('_l','_r')]
    def fix(P,W_):
        orlofianchi(P,W_)
        for q in 'lr':
            t=W_[:,I('hand_'+q)]*.25; W_[:,I('hand_'+q)]-=t; W_[:,I('lowerarm_'+q)]+=t
            if not gonna: t=W_[:,I('calf_'+q)]; W_[:,I('pelvis')]+=t; W_[:,I('calf_'+q)]=0
            if smanica is not None:                  # senza maniche il capo resta sul busto: il braccio alzato non si porta via il fianco
                t=(W_[:,I('upperarm_'+q)]+W_[:,I('lowerarm_'+q)]+W_[:,I('hand_'+q)])*.94; W_[:,I('upperarm_'+q)]*=.06; W_[:,I('lowerarm_'+q)]*=.06; W_[:,I('hand_'+q)]*=.06; al=ss(1.30,1.42,P[:,1]); W_[:,I('clavicle_'+q)]+=t*al*.45; W_[:,I('spine_03')]+=t*(ss(1.10,1.28,P[:,1])-al*.45); W_[:,I('spine_02')]+=t*(1-ss(1.10,1.28,P[:,1]))
        return gonna_w(P,W_) if gonna else W_
    def colfn(P,N,Wh):
        X,Y,Z=P.T; ax=np.abs(X); am=ss(.25,.75,Wh[:,arms[0]].sum(1)+Wh[:,arms[1]].sum(1)); yb=np.linspace(orlo_y,1.30,64); tk=am<.2; row=lambda y:tk&(np.abs(Y-y)<.012)
        HW=np.interp(Y,yb,gaussian_filter(np.array([ax[row(y)].max(initial=.12) for y in yb]),2)); zf=np.array([Z[row(y)].max(initial=.08) for y in yb]); zb=np.array([Z[row(y)].min(initial=-.08) for y in yb]); zc=np.interp(Y,yb,gaussian_filter((zf+zb)/2,2)); hz=np.interp(Y,yb,gaussian_filter((zf-zb)/2,2)); th=np.degrees(np.arctan2(ax/HW,(Z-zc)/hz))
        up=ss(1.27,1.36,Y); kf=ss(48,84,th); u=np.minimum(ax/HW,1)*(1-kf)+g_(np.minimum(th,90))*kf; ub=dietro+(1-dietro)*g_(np.minimum(180-th,90)); bk=ss(86,94,th); sg=np.sign(X); uu=u*(1-bk)+ub*bk; sg=np.where(th>90,lato,sg); pw=I1(W,Y); xt=sg*(uu*pw*(1-up)+np.where(th>90,np.maximum(np.minimum(ax,.24),dietro*.2),np.minimum(ax,.24))*up)*.975
        p_=sc.px('f',xt,Y); C,d=camp(cl,p_); C,d=triplo(cl,p_,P,N,C,d)
        if specchio: p_=sc.px('f',np.abs(xt)*lato,Y); C2,d2=camp(cl,p_); C2,d2=triplo(cl,p_,P,N,C2,d2); w=ss(specchio+.05,specchio-.05,Y); C=C*(1-w)[:,None]+C2*w[:,None]; d=d*(1-w)+d2*w
        for q,k,sgn,M in(('l',X>0,1,manL),('r',X<=0,-1,manR)):
            s,r,t=arm_coord(P[k],q); v=g_(np.where(np.abs(t)>90,np.sign(t)*180-t,t))*.93; a_,b_=camp(cl,manica(sc,M,s,v,1 if M is manL else -1)); w_=am[k]; C[k]=C[k]*(1-w_)[:,None]+a_*w_[:,None]; sb=np.clip((s/.01).astype(int),0,69); n_=np.bincount(sb,minlength=70); me_=np.bincount(sb,b_,minlength=70)/np.maximum(n_,1); b_=b_-np.interp(s,np.arange(70)*.01+.005,me_)      # via la parte che gira tutt'attorno: farebbe uno scalino da manica corta
            if coste_: b_=b_*(1-.85*ss(polso-.075,polso-.045,s))     # sul polsino a coste il rilievo della foto porterebbe dentro il bordo della mano
            d[k]=d[k]*(1-w_)+.7*b_*w_
        if apre: d=d*np.where((Z>zn)&(am<.5),.2+.8*ss(.022,.045,apre(P)),1.)          # sotto il nastro cucito il rilievo si spegne: altrimenti il capo buca il bordo
        disp=rilievo*np.clip(d,-.22,.2)+.0007*nz(P,38)+.003*np.clip(nz(P*V3(1,1.6,1),11),-.5,.5)*larghe; 
        if coste_:                               # coste della maglia: vere, in rilievo, verticali sul busto e lungo le maniche
            fa_=np.radians(np.where(th>90,th,th))*np.sign(X)*26; k_=np.where(X>0,arm_coord(P,'l')[2],arm_coord(P,'r')[2]); ft=np.radians(k_)*17; co=(1-am)*np.sin(fa_*2.6)+am*np.sin(ft*2); o_=ss(.012,.006,Y-orlo_y-.045)*(am<.5); co=co*(np.where(Z>zn,ss(.020,.034,apre(P)),1.)*(1-am)+am if apre else 1.); co=np.where(o_>.5,np.sin(fa_*4.4),co); disp+=coste_*co; C=C*(1+.17*co)[:,None]
        m0=cl.col.mean(); ec=ss(.10,.26,(C[:,0]-C[:,1])/(C.mean(1)+1e-3)-(cl.col[0]-cl.col[1])/m0); C=C*(1-ec)[:,None]+cl.col*np.minimum(C.mean(1)/m0,1.15)[:,None]*ec[:,None]      # il rosa della mano o della gamba entrato nel ritaglio torna stoffa
        if extra: C,disp=extra(P,N,C,disp,dict(th=th,am=am,HW=HW,X=X,Y=Y,Z=Z,zn=zn))
        return C*(1+.05*nz(P,120))[:,None],disp
    p=capo(h,o,o0,tris,colfn,rough,bump,24,fix,max(lev,2) if coste_ else lev,ampio=ampio); p.dens=dens; p.giro=giro; p.scosta=.026; return p
def taglia_polso(o,q,d,sd):
    """Accorcia la manica senza toccare il resto del capo lungo."""
    P=pts(o); s,r,_=arm_coord(P,sd); k=(P[:,0]*(1 if sd=='l' else -1)>.27)&(r<np.where(np.abs(P[:,0])>.36,.17,.10)); f=(P-q)@d; near=k&(np.abs(f)<.0046); P[near]-=f[near][:,None]*d; setpts(o,P); f=(P-q)@d; scava(o,lambda P:k&(f>1e-5)); return o
def sotto(h,sc,cl,off,y0,collo_m=.010,front_m=.0,apre=None,rilievo=.006,tris=700,bump=(520,.2),rough=.9,x1=.17,dens=1.3,tinta=None,visto=None,alto_=None):
    """Strato interno (camicia, maglione): segue il corpo, si vede solo nelle aperture."""
    o=corpo_su(h,off,False); [cut(o,(s*x1,1.3,0),(s,.0,0)) for s in(1,-1)]; cut(o,(0,y0,0),(0,-1,0)); cut(o,(0,1.512,0),(0,1,0)); visto and scava(o,lambda P:visto(P)>.050); nr,nd,zn=gola(h); m=collo_m
    f=lambda P:np.where(P[:,1]>1.36,(np.sqrt((P[:,0]/(nr+m))**2+((P[:,2]-zn-front_m/2)/(nd+m+front_m/2))**2)-1)*(nr+m),.2); f0=f; f=(lambda P:np.minimum(f0(P),np.where(P[:,2]>zn+.004,apre(P),.2))) if apre else f; scava(o,lambda P:(P[:,2]<zn-.035)|((np.abs(P[:,0])>.118)&(P[:,1]>1.32))); isola(o); sub(o,1); fuori(h,o,off*.8); outward(o); apri(o,f,.0055); isola(o); bordi(o); outward(o); o0=copy(o); orlo(o)
    def colfn(P,N,W_):
        p_=sc.px('f',P[:,0]*.97,P[:,1]); C,d=camp(cl,p_); C,d=triplo(cl,p_,P,N,C,d)
        if tinta: C=tinta(P[:,0],P[:,1]-.6*P[:,2],C,P[:,1])
        if alto_: t_=ss(alto_-.025,alto_,P[:,1])[:,None]; C=C*(1-t_)+telo(cl)(P[:,0],P[:,1]-.6*P[:,2],None)*t_; q=ss(.026,.023,f0(P))*(P[:,1]>1.36); C=C*(1-.30*q*(np.sin(np.arctan2(P[:,0],P[:,2]-zn+.02)*95)>.2))[:,None]; d=d+q*.12
        return C,rilievo*np.clip(d,-.2,.2)
    p=capo(h,o,o0,tris,colfn,rough,bump,18,None); p.dens=dens; return p
def braghe(h,sc,cl,G,y0=.100,top=.895,tris=2400,rilievo=.024,bump=(700,.25),extra=None,agio=.012,cima=0,retro=None,stacco=0.):
    """Pantaloni: G=(riga, sinistra, destra) della gamba in foto (quella a destra nell'immagine). retro=(vista, stoffa, G) di schiena."""
    G=np.array(sorted((float(sc.Y(r)),((a+b)/2-sc.cx)*sc.k,(b-a)/2*sc.k) for r,a,b in G)); B0=np.array(h.LEG); B0=B0[B0[:,0].argsort()]; L=[busto(h,np.array([(.7,.0),(1.2,.0)]),np.array([(.7,.0),(1.2,.0)]),.80,top+.03,agio),ell((0,.803,.004),(.058,.040,.066))]; P=pts(L[0]); k=.965-.08*ss(.84,.90,P[:,1]); P[:,0]*=k; P[:,2]=(P[:,2]+.01)*k-.01; setpts(L[0],P)
    for s in(1,-1):
        R=[]
        for y in np.r_[np.arange(y0-.03,.90,.03),.90]:
            cx=I1(LF,y); br=np.interp(y,B0[:,0],B0[:,4]); rx=max(I1(G,y,2)*(1.03 if y<.70 else 1),br+.010); rz=max(rx*1.06,br+.012); bcz=np.interp(y,B0[:,0],B0[:,3]); q=[corpo(h)['bv'].ray_cast(Vector((s*x_,y,z_*.5)),Vector((0,0,-z_)))[0] for z_ in(1,-1) for x_ in(.075,.10)]; zf=max([a.z for a in q[:2] if a] or [.05]); zb=min([a.z for a in q[2:] if a] or [-.1]); hb=ss(.56,.72,y)
            cz=(bcz-.008*ss(.55,.2,y))*(1-hb)+(zf+zb)/2*hb; rz=rz*(1-hb)+((zf-zb)/2+.0125)*hb; a=np.linspace(0,2*np.pi,36,endpoint=False); kk=lambda q:np.sign(q)*np.abs(q)**(2/2.15); x=cx+rx*kk(np.cos(a)); x=np.maximum(x,max(interno(y),stacco if y<.766 else 0)); R.append(np.stack([s*x,np.full(36,y),cz+rz*kk(np.sin(a))],1))
        L.append(loft(R))
    o=fuse(L,.0075,8); cut(o,(0,y0,0),(0,-1,0)); cut(o,(0,top,0),(0,1,0)); fuori(h,o,cavallo); isola(o); outward(o); o0=copy(o); orlo(o); I=BN.index
    def fix(P,W_):
        for q in 'lr':
            for a,b in(('foot_','calf_'),('ball_','calf_')): W_[:,I(b+q)]+=W_[:,I(a+q)]; W_[:,I(a+q)]=0
        return orlofianchi(P,W_)
    def colfn(P,N,W_):
        X,Y,Z=P.T; ax=np.abs(X); yb=np.linspace(y0,top,80); row=lambda y:np.abs(Y-y)<.012; leg=ss(.80,.69,Y); sm=lambda a:np.interp(Y,yb,gaussian_filter(np.array(a,float),1.5)); HW=sm([ax[row(y)].max(initial=.1) for y in yb]); IN=sm([ax[row(y)].min(initial=.3) for y in yb]); c=(HW+IN)/2; r=np.maximum((HW-IN)/2,.03); zf=[Z[row(y)].max(initial=0) for y in yb]; zb=[Z[row(y)].min(initial=0) for y in yb]; zc=(sm(zf)+sm(zb))/2; hz=(sm(zf)-sm(zb))/2
        t=np.degrees(np.arctan2((ax-c)/r,(Z-zc)/hz)); u=g_(np.where(np.abs(t)>90,np.sign(t)*180-t,t))*.96; xl=I1(G,Y)+u*I1(G,Y,2); xh=ax/HW*(I1(G,Y)+I1(G,Y,2))*.96; x=xl*leg+xh*(1-leg); Yp=np.minimum(Y,float(sc.Y(cima)) if cima else top-.09); C,d=camp(cl,sc.px('f',x,Yp))
        if retro: sb,cb,Gb=retro; Gb=np.array(sorted((float(sb.Y(r)),((a_+b_)/2-sb.cx)*sb.k,(b_-a_)/2*sb.k) for r,a_,b_ in Gb)); x2=(I1(Gb,Y)+u*I1(Gb,Y,2))*leg+ax/HW*(I1(Gb,Y)+I1(Gb,Y,2))*.96*(1-leg); C2,d2=camp(cb,sb.px('f',-x2,Yp)); bk=ss(80,100,np.where(leg>.5,np.abs(t),np.degrees(np.arctan2(ax/HW,(Z-zc)/hz)))); C=C*(1-bk)[:,None]+C2*bk[:,None]; d=d*(1-bk)+d2*bk
        if retro and cima:                       # sopra l'ultima riga pulita della foto: colore largo e trama, non la stessa riga stirata in alto
            yc=float(sc.Y(cima)); so=ss(yc-.050,yc+.005,Y); cx=np.mean([camp(cl,sc.px('f',x*(1-q)+q*.10*np.sign(x),np.full(len(x),yc-.050-.02*q)))[0] for q in(0.,.25,.5,.75)],0); cx=.45*cx+.55*cl.col; t_,e_=ripeti(cl,X-.6*Z,Y) if cl.T is not None else (np.ones((len(X),3)),0*Y); t_=1+.55*(t_-1); C=C*(1-so)[:,None]+cx*t_*(1+.10*nz(P,9)+.05*nz(P*V3(1,.3,1),40))[:,None]*so[:,None]; d=d*(1-so)+(.22*e_+.06*nz(P*V3(1,.55,1),17)+.05*nz(P*V3(1,.35,1),41))*so
        disp=rilievo*np.clip(d,-.22,.2)+.0009*nz(P,34); an=np.exp(-((Y-y0-.055)/.045)**2); disp+=an*.0030*np.sin(Y*135+2.2*np.sin(np.radians(t))+5*nz(P,8))*(Y>y0+.02); he=np.exp(-((Y-y0-.024)/.0016)**2); disp-=.0008*he; C=C*(1-.35*he)[:,None]*(1+.06*nz(P,140))[:,None]
        if extra: C,disp=extra(P,N,C,disp,t)
        return C,disp
    p=capo(h,o,o0,tris,colfn,.92,bump,24,fix); p.dens=1.; return p
def colletto(h,sc,cl,open_=.42,alt=.030,giu=.036,punta=.022,r0=.006,su=(),tris=520,col=None,xk=1.,tinta=None,spacco=0.):
    """Colletto a risvolto, colorato dalla foto. spacco: quanto si allargano le punte (radianti), per far vedere il nodo."""
    nr,nd,zn=gola(h); n=44; a=np.linspace(open_,2*np.pi-open_,n)+np.pi/2; f=np.exp(-((np.minimum(a-a[0],a[-1]-a))/.30)**2); fr=np.sin(a); base=np.where(fr>0,1.487-.040*np.maximum(fr,0)**1.3,1.487+.018*np.abs(fr)); R=[]
    for q,(dr,dy) in enumerate(((0,-.012),(.0,.35*alt),(.001,.8*alt),(.004,alt),(.0085,.86*alt),(.0125,.45*alt),(.0165,-.2*alt),(.0195,alt-giu))): dd=punta*f*max(0,q-4)/3; b_=a+spacco*f*(max(0,q-3)/4)*np.where(a-a[0]<a[-1]-a,1,-1); R.append(np.stack([(nr+r0+dr)*np.cos(b_)*(1+.10*f*max(0,q-4)/3),base+dy-dd,zn+(nd+r0+dr)*np.sin(b_)+dd*.30],1))
    o=loft(R,(0,0),closed=False); sub(o,1); [fuori(h,o,.0035,3,BVHTree.FromPolygons(pts(q).tolist(),[list(g.vertices) for g in q.data.polygons])) for q in su]; fuori(h,o,.003,1); mod(o,'SMOOTH',iterations=2,factor=.4); bakemods(o); o0=copy(o); lo=copy(o); solid(o,.0024,0.,1); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*tris/len(lo.data.polygons))); bakemods(lo); W_=pelle(h,o0,20); t=cKDTree(pts(o0)); o0.hide_render=True
    def cf(P,N):
        if tinta: q=np.arctan2(P[:,2]-zn,P[:,0]); return tinta(q*(nr+.02),np.where((P[:,0]/(nr+r0+.007))**2+((P[:,2]-zn)/(nd+r0+.007))**2>1,1,-1)*(P[:,1]-1.49),None)
        C,_=camp(cl,sc.px('f',np.clip(P[:,0]*xk,-.085,.085),P[:,1])); return C if col is None else np.tile(lin(col),(len(P),1))*(.9+.3*C.mean(1)/C.mean())[:,None]
    p=Piece(o,tris,cf,.88,w=lambda Q:W_[t.query(Q)[1]],lo=lo,bump=(520,.2)); p.space='A'; p.dens=1.6; p.ext=.004; return p
def sprone(h,sc,cl,off,r1=.075,tinta=None,tris=300,r0=.010,davanti=.20):
    """Spalla sotto il colletto: riempie il vuoto fra colletto e capo di sopra."""
    nr,nd,zn=gola(h); u=corpo_su(h,off,False); P=pts(u); r=lambda P:np.hypot(P[:,0],(P[:,2]-zn)*nr/nd)-nr
    scava(u,lambda P:(P[:,1]<1.36)|(P[:,1]>1.488)|(r(P)>r1)|(r(P)<r0)|(P[:,2]>zn+nd*davanti)); isola(u); outward(u); fuori(h,u,off*.9,2); bordi(u); lo=copy(u); sub(u,1); mod(lo,'TRIANGULATE'); bakemods(lo); W_=pelle(h,u,20); t=cKDTree(pts(u))
    def cf(P,N):
        if tinta: return tinta(P[:,0],P[:,1]-.6*(P[:,2]-zn),None)
        return np.tile(np.clip(cl.col,0,1),(len(P),1))*(1+.06*nz(P,60)+.05*nz(P,300))[:,None]
    p=Piece(u,tris,cf,.9,w=lambda Q:W_[t.query(Q)[1]],lo=lo,bump=(520,.2)); p.space='A'; p.dens=1.; return p
def quadri(base,l1,l2,passo=.0125,sb=.0016,bottoni=None):
    """Camicia a quadretti: due fili scuri che si incrociano, uno sottile a meta' passo."""
    b,c1,c2=lin(base),lin(l1),lin(l2)
    def f(u,v,C,v0=0.):
        r=lambda a,o,w:ss(w+.0004,w-.0004,np.abs((a/passo+o)%1-.5)*passo); O=np.tile(b,(len(u),1))
        for a in(u,v): O=mixc(O,c1,r(a,.0,sb)*.78); O=mixc(O,c2,r(a,.5,sb*.5)*.60)
        if bottoni is not None and C is not None: O=mixc(O,b*.45,ss(.0016,.0006,np.abs(u-.014))*.7); q=np.min([np.hypot(u,v0-y) for y in bottoni],0); O=mixc(O,b*.35,ss(.0075,.0058,q)); O=mixc(O,b*1.15,ss(.0056,.0048,q)); O=mixc(O,b*.3,ss(.0014,.0008,np.minimum(np.hypot(u-.0015,0*u)+(q>.004),q+.0004)))
        if C is not None: l=C.mean(1); O=O*np.clip(l/np.median(l),.75,1.15)[:,None]
        return O
    return f
def fiorellini(base,cols,passo=.0085,r=.0030):
    """Stampa minuta: un fiorellino per cella, posizione e tinta a caso."""
    b=lin(base); K=np.array([lin(c) for c in cols]); md_=None
    def f(u,v,C,v0=0.):
        O=np.tile(b,(len(u),1)); hsh=lambda i,j,k:np.abs(np.sin(i*127.1+j*311.7+k*74.7)*43758.5453)%1
        for a in(-1,0,1):
            for c in(-1,0,1): i=np.floor(u/passo)+a; j=np.floor(v/passo)+c; x=(i+.2+.6*hsh(i,j,1))*passo; y=(j+.2+.6*hsh(i,j,2))*passo; a_=np.arctan2(v-y,u-x)+6.283*hsh(i,j,5); rr=r*(.70+.6*hsh(i,j,3)); d_=np.hypot(u-x,v-y); foglia=(hsh(i,j,6)>.35); fg=ss(1.12,.9,d_/(rr*(1.35*np.maximum(0,np.cos(1.*a_+.6))**6+.02))); O=mixc(O,lin('#7c8468'),fg*foglia*.75); q=d_/(rr*(.52+.48*np.abs(np.cos(2.5*a_))**.7)); T_=K[(hsh(i,j,4)*len(K)).astype(int)%len(K)]; O=mixc(O,T_*(.72+.28*ss(.2,.9,q))[:,None]+.10*ss(.5,1.,q)[:,None],ss(1.08,.88,q)*.92); O=mixc(O,lin('#d8b56a'),ss(.24,.15,d_/rr)*.9)
        return O*np.clip(C.mean(1)/np.median(C.mean(1)),.7,1.15)[:,None] if C is not None else O
    return f
def telo(cl): return lambda u,v,C,v0=0.:np.clip(cl.col,0,1)[None]*ripeti(cl,u,v)[0]
def fascia(h,p,sc,cl,W,larg=.018,alto=.0050,orlo_y=0.,colore=None,coste=0.,tris=520,rough=None,rot=.0,collo=False):
    """Nastro cucito sul bordo dell'apertura: segue il filo del taglio levigato, copre l'orlo vivo."""
    g=p.guscio; P=pts(g); N=nrm(g); e=np.empty(len(g.data.edges)*2,np.int32); g.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); le=np.empty(len(g.data.loops),np.int32); g.data.loops.foreach_get('edge_index',le); b=e[np.bincount(le,minlength=len(e))==1]; nb={}
    for i,j in b: nb.setdefault(i,[]).append(j); nb.setdefault(j,[]).append(i)
    seen=set(); C=[]
    for s0 in nb:
        if s0 in seen: continue
        c=[s0]; seen.add(s0)
        while True:
            q=[j for j in nb[c[-1]] if j not in seen]
            if not q: break
            c.append(q[0]); seen.add(q[0])
        C.append(np.array(c))
    zc=gola(h)[2]; alti=[c for c in C if P[c,1].max()>1.36 and len(c)>40]; c=min(alti,key=lambda c:np.hypot(P[c,0],P[c,2]-zc).mean()) if collo else max(alti,key=len); y=P[c,1]; low=y<orlo_y+.010; ciclo=not low.any()
    if not ciclo:
        i=np.nonzero(low)[0]; d=np.diff(np.r_[i,i[0]+len(c)]); k=d.argmax(); a0=i[k]; c=np.array([c[(a0+j)%len(c)] for j in range(d[k]+1)])   # il tratto piu' lungo fra due punti dell'orlo
    Q=P[c]; M=N[c]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; n=int(l[-1]/.0045); t=np.linspace(0,l[-1],n); md='wrap' if ciclo else 'nearest'; from scipy.ndimage import gaussian_filter1d as gf; f=lambda A,s_:gf(np.stack([np.interp(t,l,A[:,i]) for i in range(3)],1),s_,axis=0,mode=md); q=f(Q,5.); m=f(M,7.); m/=np.linalg.norm(m,axis=1)[:,None]; T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; B_=np.cross(m,T); bv=BVHTree.FromPolygons(P.tolist(),[list(x.vertices) for x in g.data.polygons]); S_=np.mean([(np.array(bv.find_nearest(Vector(q[i]+B_[i]*.012))[0])-q[i])@B_[i] for i in range(0,n,7)]); B_*=np.sign(S_)
    def riga(d,z):                               # d dentro il tessuto, z sopra la superficie
        R=q+B_*d
        if d>.002:
            for i in range(n):
                r=bv.find_nearest(Vector(R[i]))
                if r[0] is not None: w=min(1,d/.012); R[i]=R[i]*(1-w)+np.array(r[0])*w
        return gf(R+m*z,1.2,axis=0,mode=md)
    k=larg; X=[(.006,-.0030),(-.0015,-.0030),(-.0032,.0004),(-.0018,alto*.85),(.003,alto*1.15)]+[(x,alto*1.1) for x in np.linspace(.003,k-.004,max(2,int(k/.007)))[1:-1]]+[(k-.0035,alto),(k-.0008,alto*.55),(k,-.0012)]; R_=[riga(*x) for x in X]
    def tess(st): idx=np.unique(np.r_[np.arange(0,n,st),n-1]); r=[r[idx] for r in R_]; r=r if st<2 else [r[i] for i in sorted(set([0,2,4,len(r)-3,len(r)-1]+list(range(6,len(r)-3,3))))]; return loft(r,(0,0),closed=ciclo)
    hi=sub(tess(1),1); lo=tess(2 if orlo_y>.6 else 3); [fixn(x) for x in(hi,lo)]
    for x in(hi,lo):
        v,w=pts(x),nrm(x); i=cKDTree(q).query(v)[1]
        if ((v-q[i]-B_[i]*k*.5)*w).sum(1).mean()<0: x.data.flip_normals()
    v=pts(hi); tq=cKDTree(q); i=tq.query(v)[1]; dd=((v-q[i])*B_[i]).sum(1); w0=p.w; zn=gola(h)[2]
    if coste: setpts(hi,v+nrm(hi)*(coste*np.sin(dd*2*np.pi/.0046))[:,None])
    def cf(P,N):                                 # dove nella foto c'e' la mano il nastro torna stoffa
        j=tq.query(P)[1]; d=((P-q[j])*B_[j]).sum(1); p_=sc.px('f',P[:,0]*W,P[:,1]); C,_=camp(cl,p_); C=C if colore is None else colore(t[j],d,C); w=np.maximum(ss(1.395,1.43,P[:,1]),ss(.008,.035,(C[:,0]-C[:,2])-(cl.col[0]-cl.col[2]))*(P[:,1]<1.)) if colore is None else 0*d; C=C*(1-w)[:,None]+(np.clip(cl.col,0,1)*(ripeti(cl,t[j],d)[0] if cl.T is not None else 1.))*w[:,None]; r=np.exp(-((d-k+.0035)/.0012)**2)
        return C*(1-.30*r-(.22*(.5-.5*np.sin(d*2*np.pi/.0046)) if coste else 0))[:,None]
    for x in(p.hi,p.lo):                         # sotto il nastro il capo rientra: niente sfarfallio
        z=pts(x); d_,j=tq.query(z); a=((z-q[j])*B_[j]).sum(1); u=ss(-.010,-.002,a)*ss(k-.001,k-.006,a)*(d_<k+.012); setpts(x,z-m[j]*(.0020*u)[:,None])
    mod(lo,'TRIANGULATE'); bakemods(lo)
    if orlo_y>.6: mod(lo,'DECIMATE',ratio=min(1,FITTO*tris/len(lo.data.polygons))); bakemods(lo)   # sui capi lunghi il nastro resta fitto: deve piegarsi col telo
    r=Piece(hi,max(tris,len(lo.data.polygons)),cf,rough or p.rough,w=w0,lo=lo,bump=p.bump); r.space='A'; r.dens=1.35; r.ext=.005; r.loose=getattr(p,'loose',None); r.scosta=getattr(p,'scosta',0)+.004 if getattr(p,'scosta',0) else 0; return r
def volto(nome,skin,seed,box=None,morph={},**k):
    """Testa dalla foto: i lineamenti deformano la base, la pelle anziana ad alta definizione prende luci e colori della foto."""
    npz=RF+nome+'_volto.npz'; d=dict(neck=1.36,brow=9,browc='#a9a498',lash='#54493f',eyetint=(.80,.78,.72),grip=(1.,.45),moles=0,muscle=-.35,size=1.); d.update(k); L=Look(skin,d.pop('eye','grey'),seed=seed,photo=npz,sex=skin[2],race=skin[1],morph={'lr:eyes/eye-bag-incr':.6,'lr:ears/ear-scale-incr':.6 if skin[2]=='male' else .25,'lr:ears/ear-wing-incr':.4 if skin[2]=='male' else .0,**morph},**d); eyes_at(L)
    L.h.skinf=face.photoskin(L.h,npz,FOTO,L.h.skinf,os.path.join(os.environ.get('CLOTH_CACHE','/tmp'),f'pelle_{nome}.png'),grana=1.); L.photo(); return L

def sottogonna(h,sc,cl,W,y0,D,off=.006,agio=.010,apre=None,collo_m=.012,tris=1800,rilievo=.010,rough=.9,x1=.185,y1=1.34,dens=1.15,solo_gonna=False,molla=(1.0,.07),tinta=None,misto=None):
    """Vestito senza maniche: busto aderente e gonna morbida, un pezzo solo."""
    L=[busto(h,W,np.array(D,float),y0-.03,.95 if solo_gonna else y1,agio,chiudi=0. if solo_gonna else .14)]; 
    if not solo_gonna: u=corpo_su(h,off+.004,False); P=pts(u); s_=[arm_coord(P,q)[0] for q in 'lr']; setpts(u,P-nrm(u)*(.03*ss(.02,.10,np.where(P[:,0]>0,*s_))*ss(.15,.20,np.abs(P[:,0])))[:,None]); L.append(u)
    o=fuse(L,.0085,10 if solo_gonna else 30); o=cade(o,.70,vox=.0085) if apre and not solo_gonna else o; cut(o,(0,y0,0),(0,-1,0)); nr,nd,zn=gola(h)
    if not solo_gonna: scava(o,lambda P:(P[:,1]>1.02)&((np.abs(P[:,0])>np.where(P[:,1]>1.32,.122,x1))|(P[:,2]<zn-.04)&(P[:,1]<(1.385 if misto else 9.)))); isola(o)
    if solo_gonna: cut(o,(0,.85,0),(0,1,0))
    f0=lambda P:np.where(P[:,1]>1.36,(np.sqrt((P[:,0]/(nr+collo_m))**2+((P[:,2]-zn)/(nd+collo_m))**2)-1)*(nr+collo_m),.2); f=lambda P:np.minimum(f0(P),np.where(P[:,2]>zn+.004,apre(P),.2)) if apre else f0(P)
    fuori(h,o,off); isola(o); outward(o)
    if not solo_gonna: apri(o,f,.0085)
    isola(o); bordi(o); outward(o); o0=copy(o); orlo(o)
    def colfn(P,N,W_):
        X,Y,Z=P.T; yb=np.linspace(y0,1.3,50); HW=np.interp(Y,yb,gaussian_filter(np.array([np.abs(X[np.abs(Y-y)<.014]).max(initial=.12) for y in yb]),2)); a=np.degrees(np.arctan2(np.abs(X)/HW,np.where(Z>-.01,1,-1)*np.sqrt(np.maximum(0,1-np.minimum(1,np.abs(X)/HW)**2)))); u=np.where(Z>-.01,np.minimum(np.abs(X)/HW,1),.25+.75*g_(np.minimum(180-a,90))); up=ss(1.22,1.32,Y); x=np.sign(X)*(u*I1(np.array(W),Y)*.96*(1-up)+np.minimum(np.abs(X),.2)*up); p_=sc.px('f',x,Y); C,d=camp(cl,p_); C,d=triplo(cl,p_,P,N,C,d); t_=ss(1.19,1.25,Y)[:,None]; C=C*(1-t_)+t_*(telo(cl)(X,Y-.5*Z,None) if cl.T is not None else C); C=tinta(np.arctan2(X,Z)*.2,Y,None) if tinta else C;
        if misto: F_=misto(np.arctan2(X,Z+.01)*.17,Y,None); B_=np.stack([map_coordinates(cl.B[...,i],[p_[:,1],p_[:,0]],order=1,mode='nearest') for i in range(3)],1); B_=B_*(1-t_)+cl.col*t_; b_=ss(.0016,.0006,np.abs(np.abs(X)-.013))*(Z>0); q=np.min([np.hypot(X,Y-y) for y in np.arange(.40,1.25,.085)],0)+1.*(Z<0); C=C*.25+.75*B_*F_/F_.mean(0); C=C*(1-.40*b_)[:,None]; C=mixc(C,C*.45,ss(.0080,.0062,q)); C=mixc(C,cl.col*1.35,ss(.0060,.0050,q))
        th=np.arctan2(X,Z+.01); disp=rilievo*np.clip(d,-.2,.2)+(.0075*np.sin(th*8+.7+Y*2.2)*ss(.92,y0,Y)+.002*nz(P,18)); return C*(1+.05*nz(P,120))[:,None],disp
    p=capo(h,o,o0,tris,colfn,rough,(620,.18),20,lambda P,W_:gonna_w(P,W_),2 if misto else 1); p.dens=dens; p.scosta=.012; loosen(p,molla[0],y0,molla[1]); return p
def calze(h,sc,cl,G,y1,off=.0045,tris=700):
    """Calze di lana scese: la gamba vera ingrossata, a grinze."""
    c=corpo(h); P0=h.PA[:h.nb]; fs=[h.F[i] for i in h.g['body']]; k=(P0[:,1]<y1+.03)&(P0[:,1]>.035); fs=[f for f in fs if all(k[j] for j in f)]; u=np.unique(np.concatenate([np.array(f) for f in fs])); m={j:i for i,j in enumerate(u)}; o=obj(P0[u],[[m[j] for j in f] for f in fs]); sub(o,2); outward(o) if 0 else None; P,N=pts(o),nrm(o); cx=np.sign(P[:,0])*np.interp(P[:,1],[.05,.4],[.128,.115]); N=np.where((((P[:,0]-cx)*N[:,0]+(P[:,2]+.045)*N[:,2])<-.02)[:,None]&(P[:,1]>.10)[:,None],-N,N); setpts(o,P+N*off); cut(o,(0,y1,0),(0,1,0)); G=np.array(sorted((float(sc.Y(r)),((a+b)/2-sc.cx)*sc.k,(b-a)/2*sc.k) for r,a,b in G)); P,N=pts(o),nrm(o); Y=P[:,1]; a=np.arctan2(P[:,0]-cx[:1]*0-np.sign(P[:,0])*np.interp(Y,[.05,.4],[.128,.115]),P[:,2]+.045); g=np.exp(-((Y-.13)/.05)**2); disp=.0030*g*np.sin(Y*230+1.3*np.sin(a*2)+4*nz(P,14))+.0009*np.sin(a*46)+.0022*ss(y1-.03,y1-.02,Y); setpts(o,P+N*disp[:,None]); t=cKDTree(P)
    def cf(Q,N_): X=Q[:,0]; u_=np.clip(np.sin(np.arctan2((np.abs(X)-np.interp(Q[:,1],[.05,.4],[.128,.115])),np.abs(Q[:,2]+.045))),-.9,.9); C,_=camp(cl,sc.px('f',I1(G,Q[:,1])+u_*I1(G,Q[:,1],2),Q[:,1])); C=np.clip(cl.col,0,1)*np.clip(C/np.maximum(cl.col,1e-3),.55,1.25); return C*(1+.10*np.sin(np.arctan2(u_,1)*90))[:,None]
    W=h.W[u]; tw=cKDTree(P0[u]); p=Piece(o,tris,cf,.95,w=lambda Q:W[tw.query(Q)[1]].astype(float),bump=(420,.35)); p.fab=4; p.space='A'; p.dens=.8; return p
def ciocche(L,col,n,ln,m,flow,seed=2,**k):
    d=dict(width=.012,lift=.12,seg=5,grav=.5,off=(.001,.006),wave=(.3,4.),coh=.5); d.update(k); L.P.append(Cards(L.h,L.bv(),roots(L,n,m,seed),flow,ln,col,seed=seed,**d))
def coppola(L,col):
    """Berretto piatto di lana, basso e largo, calato sulla fronte."""
    P=flatcap(L,col); y0=L.ey+.052
    for p in P:
        for o in(p.hi,p.lo): Q=pts(o); up=np.maximum(0,Q[:,1]-y0); f=ss(-.06,.10,Q[:,2]-L.hz); Q[:,1]=np.where(Q[:,1]>y0,y0+up*(.88-.18*f),Q[:,1]); Q[:,0]*=1+.05*ss(.005,.05,up); Q[:,2]+=.014*ss(.0,.05,up)*f; setpts(o,Q)
        p.rough=.96
    return P
def orecchi(h,soglia=.12):
    """Vertici del padiglione, dal bersaglio MakeHuman che lo apre a sventola (quello di scala muove anche il cranio)."""
    e=np.zeros(h.nb,bool)
    for q in 'lr': i,d=face.target(f'ears/{q}-ear-wing-incr'); d=np.linalg.norm(d,axis=1); i=np.asarray(i)[d>soglia*d.max()]; e[i[i<h.nb]]=True
    return e
def pettinata(L,mask,thick,kc,col,col2,tris=1300):
    """Capelli tirati verso la crocchia: le ciocche sono i meridiani dell'asse fronte-crocchia."""
    h=L.h; c=V3(0,L.ey+.012,L.hz); u=kc-c; u/=np.linalg.norm(u); e1=V3(1,0,0); e2=np.cross(u,e1); W=h.W[:h.nb,BN.index('Head')]>.4; m=mask(h.P[:h.nb]); or_=orecchi(h); p=h.part(lambda P,_:(m>-.012)&W&~or_,lev=3,lo_tris=tris,dens=1.5,rough=.58,bump=(900,.22)); P=pts(p.hi); N=nrm(p.hi); N=np.where((((P-c)*N).sum(1)<0)[:,None],-N,N)
    def onde(P): q=P-c; a=np.arctan2(q@e2,q@e1); r=np.maximum(np.linalg.norm(q-(q@u)[:,None]*u,axis=1),.03); s=(q@u); f=lambda k,z,o:np.array([mnoise.noise(Vector((math.cos(x)*k,math.sin(x)*k,y*z+o))) for x,y in zip(a,s)]); return f(7,5,1.),f(24,7,4.),f(70,9,8.)
    A1,A2,A3=onde(P); e=ss(-.006,.022,mask(P)); t=thick(P)*e; b_=copy(p.hi); setpts(b_,P+N*t[:,None]); mod(b_,'SMOOTH',iterations=10,factor=.6); bakemods(b_); p.base=bvh_of(b_); bpy.data.objects.remove(b_)
    setpts(p.hi,P+N*(t*(1+.24*A1+.16*A2)+.0012*A3*e+.0007)[:,None]); lo=copy(p.hi); mod(lo,'SMOOTH',iterations=2,factor=.5); bakemods(lo); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*tris/len(lo.data.polygons))); bakemods(lo); p.lo=lo; p.image=None; g,b=lin(col),lin(col2); k=np.clip(.40+.55*A2+.75*A3+.25*A1,0,1); C=(g*(1-k[:,None])+b*k[:,None])*(.72+.28*e)[:,None]; tr=cKDTree(pts(p.hi)); p.color=lambda Q,N:C[tr.query(Q)[1]]; L.P.append(p)
    return p,lambda q,n:u*1.
def verso(o):
    """Normali verso l'esterno rispetto al baricentro del pezzo (volume con segno)."""
    P=pts(o); c=P.mean(0); m=copy(o); mod(m,'TRIANGULATE'); bakemods(m); t=np.array([p.vertices[:] for p in m.data.polygons]); bpy.data.objects.remove(m); a,b,d=(P[t[:,i]]-c for i in range(3))
    if np.einsum('ij,ij->i',a,np.cross(b,d)).sum()<0: o.data.flip_normals()
    return o
def ciabatte(L,col,sole,alto=.062):
    """Pantofole di feltro cucite sul piede vero, suola di gomma bassa."""
    h=L.h; P0=h.P[:h.nb]; fs=[h.F[i] for i in h.g['body']]; k=(P0[:,1]<.15)&(P0[:,0]>0); fs=[f for f in fs if all(k[j] for j in f)]; u=np.unique(np.concatenate([np.array(f) for f in fs])); m={j:i for i,j in enumerate(u)}; o=obj(P0[u],[[m[j] for j in f] for f in fs]); tappa(o); verso(o); setpts(o,pts(o)+nrm(o)*.0045); mod(o,'REMESH',mode='VOXEL',voxel_size=.0045); bakemods(o); mod(o,'SMOOTH',iterations=22,factor=.55); bakemods(o); verso(o); P,N=pts(o),nrm(o); y0=P0[:,1].min(); setpts(o,P+N*(.0055+.002*ss(.09,.15,P[:,2]))[:,None])
    P=pts(o); P[:,1]=np.maximum(P[:,1],y0-.001); lab=ss(y0+.034,y0+.006,P[:,1]); cx=P0[k&(P0[:,1]<.05),0].mean(); P[:,0]+=(P[:,0]-cx)*.05*lab; setpts(o,P); taglio=lambda P:(y0+alto+.55*np.maximum(0,P[:,2]+.005)+.012*ss(-.03,-.07,P[:,2]))-P[:,1]; apri(o,taglio,.0045); isola(o); verso(o); lo=copy(o); solid(o,.004,0.,1); orl=lambda P:ss(.007,.003,np.abs(taglio(P)))
    P=pts(o); setpts(o,P+nrm(o)*(.0016*ss(.008,.004,np.abs(taglio(P)))+.0014*ss(y0+.013,y0+.010,P[:,1])*(P[:,1]>y0+.001))[:,None]); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*350/len(lo.data.polygons))); bakemods(lo); o=mirx(o); lo=mirx(lo); fs=0; k=P0[:,1]<.15; u=np.nonzero(k)[0]; a,b=lin(col),lin(sole); T=cKDTree(P0[u]); W=h.W[u].astype(float)
    p=Piece(o,700,lambda P,N:mixc(np.tile(a,(len(P),1))*(1+.30*nz(P,55)+.35*nz(P,320)-.25*orl(P)*(nz(P,90)>-.2))[:,None],b,ss(y0+.0125,y0+.0105,P[:,1])),.96,w=lambda Q:W[T.query(Q)[1]],lo=lo,bump=(420,.4)); return [p]
def retina(L):
    """Bigodini grossi sotto la retina: volume liscio, anelli che spingono, fronte scoperta."""
    h=L.h; ey,hz=L.ey,L.hz; X_=V3(1,0,0); RL=[(V3(0,ey+.122,hz+.056),X_,.023,.078),(V3(0,ey+.138,hz+.002),X_,.019,.082),(V3(0,ey+.128,hz-.050),X_,.019,.082),(V3(0,ey+.088,hz-.092),X_,.019,.080)]
    for s in(1,-1): RL+=[(V3(s*.090,ey+.094,hz+.030),V3(-s*.25,.1,1),.020,.062),(V3(s*.107,ey+.028,hz+.022),V3(-s*.18,.0,1),.020,.062),(V3(s*.080,ey+.090,hz-.050),V3(s*.30,-.1,1),.018,.058),(V3(s*.092,ey+.026,hz-.058),V3(s*.30,-.05,1),.018,.058)]
    RL=[(c,a/np.linalg.norm(a),r,l) for c,a,r,l in RL]; bv=L.bv(); G=[ell((0,ey+.036,hz-.022),(.116,.116,.126),lev=4)]+[tube([tuple(c-a*(l/2-.006)),tuple(c),tuple(c+a*(l/2-.006))],[r+(.010 if i else -.001)]*3,n=16,smooth=0) for i,(c,a,r,l) in enumerate(RL)]; o=fuse(G,.006,14)
    f=lambda P:np.where(P[:,2]>hz-.004,np.sqrt((P[:,0]/.083)**2+((P[:,1]-ey+.018)/np.where(P[:,1]>ey-.018,.100,.115))**2)-1,.9)*.09; b=lambda P:P[:,1]-(ey-.052-.018*ss(.0,-.08,P[:,2]-hz)); g=lambda P:np.minimum(f(P),b(P)); apri(o,g,.006); isola(o); outward(o); P=pts(o); w=1-ss(.0,.028,g(P)); Q=np.array([(lambda r:np.array(r[0])+np.array(r[1])*.0035)(bv.find_nearest(Vector(q))) for q in P]); setpts(o,P*(1-w)[:,None]+Q*w[:,None]); mod(o,'SMOOTH',iterations=3,factor=.5); bakemods(o); lo=copy(o); sup=bvh_of(o); PS,NS=pts(o),nrm(o); solid(o,.003,0.,2); u=V3(0,.30,-1); u/=np.linalg.norm(u); c0=V3(0,ey+.02,hz); e2=np.cross(u,X_)
    A,B,K=lin('#7d7770'),lin('#cbc6be'),lin('#4a443d')
    def cf(P,N): q=P-c0; a=np.arctan2(q@e2,q@X_); n=np.array([mnoise.noise(Vector((math.cos(x)*30,math.sin(x)*30,y*7)))+.6*mnoise.noise(Vector((math.cos(x)*80,math.sin(x)*80,y*9+5))) for x,y in zip(a,q@u)]); C=mixc(np.tile(A,(len(P),1)),B,np.clip(.42+.8*n,0,1)); s_=a*.115; t_=q@u; k=.0085; d=lambda z:np.abs((z/k)%1-.5)*k; net=np.maximum(ss(.0012,.0004,d(s_+t_)),ss(.0012,.0004,d(s_-t_))); orl=ss(.007,.004,g(P)); return mixc(mixc(C,K,net*.22),K,orl*.35)
    mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*1200/len(lo.data.polygons))); bakemods(lo); R=[Piece(o,1200,cf,.72,w=w_head,lo=lo,bump=(700,.25),dens=1.4)]; O=[]
    OL=[]
    for c,a,r,l in RL:
        e=np.cross(a,V3(0,1,.13)); e/=np.linalg.norm(e); q=np.cross(a,e); r=r+.0035; H=l/2+.004; pr=[(.0110,H-.016),(.0125,H-.002),(r-.0045,H),(r-.001,H-.0012),(r,H-.004),(r-.0018,H-.0068),(r-.0022,H-.009)]
        for n,D,mid in((64,O,np.linspace(H-.0105,-H+.0105,40)),(14,OL,[])): t=np.linspace(0,2*np.pi,n,endpoint=False); C_=np.cos(t)[:,None]*e+np.sin(t)[:,None]*q; D.append(loft([c+a*z+C_*x for x,z in pr+[(r-.0022,z) for z in mid]+[(x,-z) for x,z in pr[::-1]]],(1,1)))
    CP=np.array([c for c,*_ in RL]); AX=np.array([a for _,a,*_ in RL]); RR=np.array([r for *_,r,_ in RL])+.0035; HH=np.array([l for *_,l in RL])/2+.004; pl,bu,ha=lin('#8e979c'),lin('#1f1c1a'),lin('#8a837a')
    def cr(P,N): D=P[:,None]-CP[None]; z=(D*AX[None]).sum(2); ra=np.linalg.norm(D-z[:,:,None]*AX[None],axis=2); i=np.argmin(np.maximum(ra/RR,np.abs(z)/HH),1); j=np.arange(len(P)); z=z[j,i]; ra=ra[j,i]/RR[i]; v=D[j,i]; an=np.arctan2(v[:,1],v[:,2]+v[:,0]); g_r=np.maximum(ss(.0011,.0005,np.abs((z/.0062)%1-.5)*.0062),ss(.0011,.0005,np.abs((an*RR[i]/.0062)%1-.5)*.0062)); lat=(ra>.86)&(np.abs(z)<HH[i]-.0075); C=np.tile(pl,(len(P),1)); C=np.where(lat[:,None],mixc(np.tile(ha,(len(P),1))*(1+.5*np.sin(z*2600+3*np.sin(an*2)))[:,None],pl,g_r*.75),C); return mixc(C,bu,ss(.60,.52,ra))
    lo=join(OL); mod(lo,'TRIANGULATE'); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*2000/len(lo.data.polygons))); bakemods(lo); R.append(Piece(join(O),2000,cr,.42,w=w_head,lo=lo,bump=None,dens=1.4))
    # ciocche vere sotto la retina: tirate indietro, girate attorno ai bigodini; niente ciocche sopra gli anelli di plastica
    def giro(p):
        for i,(c,a,r,l) in enumerate(RL):
            D=p-c; z=D@a; q=D-a*z; ra=np.linalg.norm(q)
            if ra<r+.020 and abs(z)<l/2+.012: return None if i==0 or abs(z)>l/2-.012 else np.cross(a,q/ra)
        return u
    rs=np.random.RandomState(4); G_=g(PS); RO=[]
    for i in rs.choice(np.nonzero(G_>.002)[0],2100,replace=False):
        p=PS[i]; f_=giro(p)
        if f_ is None: continue
        f_=f_-NS[i]*(f_@NS[i])
        if all(giro(p+f_/max(np.linalg.norm(f_),1e-6)*k) is not None for k in(.012,.024)): RO.append((p,NS[i]))
    R.append(Cards(h,sup,RO,lambda p,n:giro(p) if giro(p) is not None else u,.042,'#b3aea6',width=.0088,lift=.0,seg=4,curl=.0,grav=.0,off=(.0004,.0016),seed=7,wave=(.05,2.5),coh=.06,tight=4.,w=w_head))
    R.append(Cards(h,sup,roots(L,620,lambda P:np.where((np.abs(g(P)+.001)<.007)&(P[:,1]>ey+.022),.01,-1.),9),lambda p,n:u,.036,'#b3aea6',width=.0042,lift=.0,seg=4,curl=.0,grav=.0,off=(.0002,.0012),seed=9,wave=(.05,2.),coh=.5,tight=3.))      # attaccatura sfumata sulla fronte
    return R
def scollo_pelle(L,P): return sottocollo(L,P,davanti=0.)
def bigodini_veri(L,hv):
    """Cilindri di plastica traforata con la ciocca avvolta, dalla fronte alla nuca."""
    # bigodini veri: cilindri di plastica traforata, file ordinate dalla fronte alla nuca, una ciocca avvolta su ciascuno
    RO=[];HA=[];CO=[];rs=np.random.RandomState(3); K=('#8d959a','#9aa0a3','#7f888e','#a3a7a6'); c0=V3(0,L.ey+.010,L.hz)
    def bigo(p,n,ax,r=.0165,l=.027):
        ax=ax/np.linalg.norm(ax); u=np.cross(ax,n); u/=np.linalg.norm(u); a=np.linspace(0,2*np.pi,25)[:-1]; rg=lambda t,q:np.stack([p+ax*t+q*(np.cos(b)*n+np.sin(b)*u) for b in a]); RO.append(outward(loft([rg(t,q) for t,q in((-l+.004,r*.78),(-l,r*.80),(-l,r*1.07),(-l+.004,r*1.07),(-l+.0045,r),(l-.0045,r),(l-.004,r*1.07),(l,r*1.07),(l,r*.80),(l-.004,r*.78))],(0,0)))); CO.append((p,lin(K[rs.randint(4)])))
        HA.append(outward(loft([rg(t,q) for t,q in((-l*.74,r*1.005),(-l*.62,r*1.16),(0,r*1.20),(l*.62,r*1.16),(l*.74,r*1.005))],(0,0))))
    for x in(-1,0,1):                            # tre file dalla fronte alla nuca
        for a in np.linspace(.42,2.75,8 if x==0 else 7):
            el=.36*abs(x); n=V3(math.sin(el)*x*1.6,math.sin(a),math.cos(a)); n/=np.linalg.norm(n); d=hv.ray_cast(Vector((c0+n*.4).tolist()),Vector((-n).tolist()))[0]; 
            if d is None: continue
            bigo(np.array(d)+n*.015,n,V3(1,-.45*x,0.) if x else V3(1,0,0))
    for s in(1,-1):
        for a,y in((1.75,.012),(2.25,-.012),(2.75,-.034),(1.95,-.044)): n=V3(s*math.sin(a),.12,math.cos(a)); n/=np.linalg.norm(n); q=c0+V3(0,y,0); d=hv.ray_cast(Vector((q+n*.4).tolist()),Vector((-n).tolist()))[0]; d is None or bigo(np.array(d)+n*.015,n,V3(0,1,.1))
    CP=np.array([c for c,_ in CO]); CC=np.array([c for _,c in CO]); rc=lambda Q,N:CC[np.argmin(((Q[:,None]-CP[None])**2).sum(2),1)]*(1-.60*((np.sin(Q[:,0]*900)*np.sin(Q[:,1]*900+Q[:,2]*700))>.45))[:,None]
    CP=np.array([c for c,_ in CO]); CC=np.array([c for _,c in CO]); rc=lambda Q,N:CC[np.argmin(((Q[:,None]-CP[None])**2).sum(2),1)]*(1-.60*((np.sin(Q[:,0]*900)*np.sin(Q[:,1]*900+Q[:,2]*700))>.45))[:,None]
    return [Piece(join(RO),1900,rc,.45,w=w_head,bump=None,dens=1.5),Piece(join(HA),900,strands('#6f6861','#a59d93',(420,60,420)),.55,w=w_head,bump=(600,.3),dens=1.3)]
def feltrate(c,s_,k=1.):
    P=shoes(c,s_,k,'dress')
    for p in P: p.rough=.97; p.gloss=None; p.bump=(420,.4)
    b=P[0].color; P[0].color=lambda Q,N:b(Q,N)*(1+.35*nz(Q,60)+.35*nz(Q,300))[:,None]; return P
largo=lambda sc,T:np.array(sorted((float(sc.Y(r)),w*sc.k) for r,w in T))
lineare=lambda s,k,*q:sorted([(y,s-y/k) for y in np.arange(0,1.8,.1)]) if not q else list(q)

# ---------------------------------------------------------------- 1. l'uomo col numeretto
def ritinta(c,hexa):
    """La stessa stoffa in un altro colore: restano luci, pieghe e trama della foto."""
    t=lin(hexa); m=c.col.mean(); C,d=c.L['f']; f=lambda A:np.clip(A.mean(2,keepdims=True)/m*t,0,1); c.L['f']=(f(C),d); c.B=f(c.B); c.T=c.T if c.T is None else np.repeat(c.T.mean(2,keepdims=True),3,2); c.col=t; return c
def volto_gino():
    """GINO, l'ultimo cliente vivo: guance ancora piene, occhi aperti, baffi curati, qualcosa da aspettare."""
    L=Look(('old','caucasian','male'),'bluegreen',9,'#a9a498',tint=(1.03,.95,.88),red=.62,bags=.7,sallow=.1,lips=(.97,.82,.80),seed=7,scalp='#8f8a80',moles=8,eyetint=(.86,.84,.80),sex='male',age=.86,weight=.22,muscle=-.35,morph={'nose/nose-volume-incr':.6,'nose/nose-scale-vert-incr':.2,'nose/nose-hump-incr':.2,'lr:ears/ear-scale-incr':.55,'lr:ears/ear-wing-incr':.3,'lr:eyes/eye-bag-incr':.6,'lr:cheek/cheek-volume-incr':.4,'neck/neck-double-incr':.25,'mouth/mouth-laugh-lines-in':.45,'ex:eye-*-closure':.10,'ex:eyebrows-*-inner-up':.36}); eyes_at(L); L.line=(0,.03,0); return L
def a_pensionato(gino=False):
    """IL QUARANTASEI: berretto, cardigan di lana, camicia a quadretti, velluto liso, bastone. Con gino=True lo stesso taglio di capi, tenuti meglio, addosso a un altro uomo."""
    L=volto_gino() if gino else volto('pensionato',('old','caucasian','male'),2,eye='brownlight',eyetint=(.74,.70,.67),age=.92,weight=.05); h=L.h
    sc=Scatto((70,350),215,.00263,[(0,718),(.10,677),(.745,455),(.838,408),(1.26,243),(1.445,172),(1.495,152),(1.55,132)])
    V=[(184,146),(188,160),(196,183),(204,210),(211,236),(215,246),(219,236),(227,210),(235,183),(243,160),(247,146)]; N_=[(216,366),(202,409),(229,410)]
    lana=sc.stoffa(sc.poli([(70,130),(345,130),(345,402),(296,398),(296,420),(140,420),(135,398),(126,374),(70,372)],no=[V,N_,[(80,100),(184,100),(184,146),(80,146)]]),trama=(152,240,206,300),fine=3.,contrast=.56)
    qua=sc.stoffa(sc.poli([(184,145),(189,150),(203,172),(217,193),(230,172),(243,147),(247,145),(243,165),(236,185),(227,210),(215,242),(204,210),(194,185),(187,165)]),1); vel=sc.stoffa(sc.poli([(137,412),(200,412),(283,412),(283,455),(287,520),(284,672),(230,678),(231,560),(219,470),(204,560),(203,672),(158,678),(143,560)]),3)
    if gino: ritinta(lana,'#6e3a34'); ritinta(vel,'#54504a')
    V_=largo(sc,((250,-3),(243,0),(236,4),(210,11.5),(183,19.),(160,24.5),(150,25.),(130,25.))); B_=largo(sc,((362,-4),(372,0),(390,6),(409,13.5),(430,20)))
    def apre(P): x=np.abs(P[:,0]); return np.minimum(np.where(P[:,1]>1.15,x-I1(V_,P[:,1]),.2),np.where(P[:,1]<.96,x-I1(B_,P[:,1]),.2))
    mL=[(.0,284,188,19),(.08,292,214,19),(.17,303,250,19.5),(.27,313,292,20),(.36,316,330,19),(.45,315,362,18.5),(.52,312,386,17.5),(.565,310,398,17)]; mR=[(.0,148,188,19),(.08,139,214,19),(.17,127,250,20),(.27,107,290,21),(.36,103,322,21),(.45,105,338,20),(.52,107,352,19),(.565,107,361,18)]
    T=braghe(h,sc,vel,[(414,216,293),(440,216,292),(470,219,290),(500,221,289),(560,225,287),(600,226,284),(640,228,282),(676,230,280)],y0=.098,cima=417)
    pl=quadri(*(('#d3d8d6','#8fa3ad','#b3bfc2') if gino else ('#d2c3ad','#5d4334','#80776b')),bottoni=[float(sc.Y(r)) for r in(176,203,231)]); Vc=largo(sc,((177,-3),(172,0),(160,8),(150,14),(140,19))); cam=sotto(h,sc,qua,.0035,1.10,.004,.004,tinta=pl,visto=apre,apre=lambda P:np.where(P[:,1]>1.36,np.abs(P[:,0])-I1(Vc,P[:,1]),.2))
    rm=[(0,.058),(.08,.060),(.17,.057),(.27,.056),(.40,.053),(.50,.049),(.53,.047),(.565,.044)]
    g=giacchetto(h,sc,lana,sc.tab([(409,134,295),(395,134,293),(380,135,293),(340,136,294),(300,137,294),(260,139,292),(220,142,288),(180,140,290)]),.838,.562,mL,mR,rm,D=[(.8,.135),(1.1,.135),(1.3,.12)],off=.013,agio=.022,apre=apre,rilievo=.030,collo_m=.0165,piu=.0015,coste_=.00055); fa=fascia(h,g,sc,lana,1.,.026,coste=.0006); g.fab=fa.fab=4
    c=colletto(h,sc,qua,r0=.009,giu=.044,tinta=pl); ciocche(L,'#b9b5ad',260,.030,lambda P:np.minimum(scalp_line(L,P,0,.02,0),L.ey+.064-P[:,1]),lambda p,n:V3(0,-1,-.55),width=.010,seg=4)
    if gino: L.P.append(moustache(L,('#a8a398','#dcd8cc')))
    F=L.flesh(); b=F[0].color; ny,ch=h.nose[1],h.chin; F[0].color=b if gino else lambda P,N:b(P,N)*(1+.42*ss(ny-.010,ny-.030,P[:,1]+.4*np.maximum(0,np.abs(P[:,0])-.03))*ss(ch-.040,ch-.004,P[:,1])*ss(-.01,.03,P[:,2])*(1-gb(P,(0,ny-.0405,.12),(.027,.009,.03)))*np.clip(nz(P,640)+.25,0,1))[:,None]
    F=scollo_pelle(L,F); y0=L.ey+.058
    for p in F:                                  # la testa sta dentro il berretto
        if hasattr(p,'hi'):
            for o in(p.hi,p.lo): Q=pts(o); k=ss(y0,y0+.03,Q[:,1]); Q[:,1]-=.020*k; setpts(o,Q)
    papillon=[]
    if gino:                                     # il farfallino della domenica: due ali e un nodo, appoggiati sotto il colletto
        z=surfz(L,0,1.440); z=max(z,h.TORSO and L.nz+L.nr)+.013; o=join([ell((s*.026,1.443,z-.001),(.026,.0145,.0065),rot=(0,s*10,s*7)) for s in(1,-1)]+[ell((0,1.443,z+.004),(.0085,.0095,.0075),lev=2)]); displace(o,lambda P:.0012*np.sin(np.abs(P[:,0])*420)*ss(.044,.012,np.abs(P[:,0])))
        papillon=[Piece(o,300,fabric('#3a1d22',.1,20,lambda P,N,C:mixc(C,lin('#b8a878'),(np.sin(P[:,0]*520)*np.sin(P[:,1]*520)>.72)*.8)),.55,w=lambda Q:np.tile(w_bone('spine_03')(Q[:1]),(len(Q),1)))]
    return F+papillon+coppola(L,'#4e4a42' if gino else '#4b453b')+[T,cam,g,fa,c,sprone(h,sc,qua,.0050,tinta=pl,r0=.017),calzini(h,'#2c2a2b',k=1.02/1.12)]+antinfortunistica('#2a2321','#12100f','#59493b',stile='derby',lacci_='#171413',usura=1.6,k=1.02/1.12)
# ---------------------------------------------------------------- 2. la signora del deambulatore
def a_pensionata():
    """LA SIGNORA DEL DEAMBULATORE: cardigan malva sformato, vestito a fiorellini, calze di lana scese, ciabatte."""
    L=volto('pensionata',('old','caucasian','female'),5,brow=7,eye='brownlight',eyetint=(.74,.70,.67),age=.92,weight=-.05,neck=1.27,legs=True,grip=(1.,1.)); h=L.h; k=.00281; sc=Scatto((392,645),521,k,lineare(707,k))
    mal=sc.stoffa(sc.poli([(482,178),(450,188),(425,220),(405,290),(400,330),(404,364),(434,364),(440,338),(444,392),(478,392),(480,300)],[(444,410),(477,410),(470,446),(444,446)],[(560,178),(590,188),(612,220),(630,280),(635,330),(628,362),(602,362),(600,330),(597,392),(566,392),(562,300)],[(567,410),(596,410),(594,440),(576,446)]),trama=(446,205,478,330),fine=4.)
    fio=sc.stoffa(sc.poli([(484,212),(497,212),(520,248),(545,213),(557,210),(561,300),(565,392),(479,392),(481,300)],[(479,410),(566,410),(574,447),(598,447),(599,457),(444,457),(470,447)],[(444,475),(597,475),(598,560),(580,576),(522,582),(470,580),(436,562),(442,500)],[(499,177),(484,210),(499,212),(511,208),(503,178)],[(545,176),(560,210),(547,212),(538,208),(543,178)]),1,sig=22,trama=(486,300,517,388))
    cal=sc.stoffa(sc.poli([(479,614),(502,612),(502,672),(480,672)],[(543,612),(563,614),(564,672),(542,672)]),2); O=largo(sc,((455,53),(400,44),(300,41),(215,40),(195,37),(180,33),(160,29))); apre=lambda P:np.abs(P[:,0])-I1(O,P[:,1]); Vd=largo(sc,((252,-3),(246,0),(225,9),(210,17),(195,23),(183,28)))
    mL=[(.0,590,205,18),(.08,597,226,18),(.17,606,252,18),(.27,615,292,18),(.40,619,328,16),(.50,616,348,15),(.565,613,361,14)]; mR=[(.0,452,205,18),(.08,445,226,18),(.17,436,252,18),(.27,421,295,19),(.40,418,328,16),(.50,419,346,15),(.565,420,361,14)]
    fl_=fiorellini('#b1a798',('#c08b78','#8b9aa8','#b38797','#bf9f68','#7d8b76','#cdbfae','#9a6f66'),.0175,.0074); sf=lambda u,v,C,v0=0.:fl_(u,v,None)
    ab=sottogonna(h,sc,fio,sc.tab([(585,437,604),(560,435,605),(520,438,602),(480,440,600),(440,446,596),(400,450,592),(330,455,587),(250,455,587)]),.345,[(.34,.165),(.6,.152),(.8,.145),(1.0,.137),(1.12,.134),(1.22,.128),(1.34,.02)],misto=fl_,apre=lambda P:np.where(P[:,1]>1.2,np.abs(P[:,0])-I1(Vd,P[:,1]),.2))
    g=giacchetto(h,sc,mal,sc.tab([(447,440,602),(400,443,599),(340,446,597),(300,444,598),(250,450,592),(190,450,592)]),.742,.560,mL,mR,[(0,.055),(.08,.057),(.17,.054),(.27,.053),(.40,.050),(.50,.047),(.565,.044)],D=[(.7,.150),(.9,.140),(1.2,.125)],sotto=(ab,),off=.013,agio=.030,apre=apre,rilievo=.026,dietro=.62,larghe=1.,gonna=True,coste_=.0009,seno=True); loosen(g,1.0,.742,.035); fa=fascia(h,g,sc,mal,1.,.026,orlo_y=.742,coste=.0007); g.fab=fa.fab=4; fv=fascia(h,ab,sc,fio,1.,.030,.0042,colore=lambda t,d,C:fl_(t,d,None),tris=520,collo=True)
    m=lambda P:scalp_line(L,P,.0,.0,-.004); gr='#aaa69f'
    kc=V3(0,L.ey+.016,L.hz-L.hd-.022); cap,fl=pettinata(L,lambda P:scalp_line(L,P,-.006,-.004,-.016),lambda P:.005+.012*ss(L.ey+.0,L.ey+.09,P[:,1])+.006*ss(.02,.06,np.abs(P[:,0]))*ss(L.ey+.09,L.ey+.05,P[:,1]),kc,'#9f9b94','#d6d3cc'); m=lambda P:scalp_line(L,P,-.006,-.004,-.016)
    L.P.append(Cards(h,cap.base,roots(L,420,lambda P:np.where(np.abs(m(P)-.004)<.012,.01,-1.),3),fl,.060,'#b4b0a9',width=.0065,lift=.0,seg=5,curl=.0,grav=.0,off=(.0002,.0014),seed=3,wave=(.05,2.),coh=.95)); ciocche(L,'#b4b0a9',12,.048,lambda P:np.where((np.abs(m(P))<.010)&(P[:,2]>L.hz-.02)&(P[:,1]<L.ey+.05),.01,-1.),lambda p,n:V3(.35*np.sign(p[0]),-1,.1),seed=8,width=.0035,lift=.35,seg=6,wave=(.22,3.))
    L.P.append(Cards(h,cap.base,roots(L,900,lambda P:np.where(np.linalg.norm(P-kc,axis=1)>.050,m(P)-.004,-1.),5,edge=.1),fl,lambda p:min(.075,np.linalg.norm(p-kc)*1.05),'#b9b5ae',width=.0085,lift=.0,seg=6,curl=.0,grav=.0,off=(.0002,.0013),seed=5,wave=(.03,2.5),coh=.05,tight=5.))   # ciocche vere su tutta la calotta
    cb=kc+V3(0,-.002,.012); rb=V3(.041,.039,.030); k_=sub(ell(cb,tuple(rb),lev=4),1); displace(k_,lambda P:.0016*np.sin(np.arctan2(P[:,1]-cb[1],P[:,0])*2+np.hypot(P[:,0],P[:,1]-cb[1])*300)); L.P.append(Piece(k_,300,strands('#8f8b84','#cfccc5',(420,60,420)),.6,w=w_head,bump=(600,.3)))
    rs=np.random.RandomState(6); D_=rs.normal(0,1,(420,3)); D_[:,2]=-np.abs(D_[:,2])*.9+.25; D_/=np.linalg.norm(D_,axis=1)[:,None]; L.P.append(Cards(h,bvh_of(k_),[(cb+q*rb,q) for q in D_],lambda p,n:np.cross(V3(.15,.1,-1),p-cb)+(p-cb)*V3(-.25,-.25,0),.052,'#b9b5ae',width=.0075,lift=.0,seg=7,curl=.0,grav=.0,off=(.0002,.0014),seed=6,wave=(.05,3.),coh=.03,tight=5.,w=w_head))   # la crocchia e' avvolta, non una pallina
    F=scollo_pelle(L,L.flesh()); return F+[ab,fv,g,fa,calze(h,sc,cal,[(610,541,566),(640,541,566),(672,540,566)],.262)]+ciabatte(L,'#5b473a','#2f2721',.066)
# ---------------------------------------------------------------- 3. l'uomo del reclamo, col cestino
def a_reclamo():
    """IL RECLAMO: impermeabile beige aperto, maglione, camicia abbottonata. Ha ancora lo scontrino."""
    L=volto('reclamo',('old','caucasian','male'),3,eye='brownlight',eyetint=(.74,.70,.67),age=.90,weight=.0,grip=(1.,1.)); h=L.h; k=.00262; sc=Scatto((696,1000),826,k,lineare(719,k)); sp_=Scatto((696,1000),828,k,[(0,719),(.105,676),(.745,478),(.86,400),(1.4,190)])
    imp=sc.stoffa(sc.poli([(800,138),(765,158),(735,185),(722,230),(706,330),(703,395),(704,412),(742,410),(745,440),(739,480),(740,523),(750,535),(791,546),(797,450),(801,400),(809,300),(813,245),(812,215),(803,185),(797,160)],[(852,138),(890,158),(915,180),(935,230),(950,330),(961,380),(962,406),(930,410),(919,396),(916,424),(903,428),(897,444),(877,472),(877,538),(860,546),(855,450),(852,400),(847,300),(842,250),(844,205),(857,165)],no=[[(764,177),(798,174),(814,190),(808,198),(764,193)],[(853,160),(893,170),(899,236),(866,240),(846,200),(843,186)]]),trama=(745,240,772,335),fine=2.)
    mag=sc.stoffa(sc.poli([(802,184),(846,184),(842,215),(840,250),(846,300),(851,396),(803,396),(811,300),(814,250)]),1,trama=(815,230,842,380)); cam=sc.stoffa(sc.poli([(799,142),(806,160),(815,178),(822,180),(812,165),(804,145)],[(850,142),(846,160),(838,178),(830,180),(841,162),(847,145)]),0); pan=sp_.stoffa(sp_.poli([(802,402),(852,402),(856,470),(861,549),(890,588),(897,600),(893,672),(842,677),(838,600),(835,520),(828,482),(820,520),(818,600),(812,674),(765,670),(758,600),(761,549),(792,549)]))
    O=largo(sc,((560,35.5),(548,35),(450,29),(400,25.5),(300,19),(240,15.5),(215,17),(195,21),(180,24),(165,28),(150,27),(135,27))); apre=lambda P:np.abs(P[:,0])-I1(O,P[:,1])
    mL=[(.0,900,190,20),(.08,908,212,20),(.17,917,250,19),(.27,929,300,18),(.40,937,350,19),(.50,944,388,18),(.565,946,406,17)]; mR=[(.0,752,190,20),(.08,745,212,20),(.17,735,250,19),(.27,726,300,19),(.40,723,350,19),(.50,723,388,19),(.565,723,406,18)]
    T=braghe(h,sp_,pan,[(478,828,895),(520,836,897),(560,840,898),(600,842,897),(640,843,896),(674,842,894)],y0=.105,cima=406); M=sotto(h,sc,mag,.010,.845,.010,.004,rilievo=.012,bump=(420,.4),x1=.18,visto=apre,alto_=1.375); M.fab=4; pl=quadri('#6f6353','#2c2622','#978873',.010)
    rv=gaussian_filter(sc.poli([(800,138),(765,162),(766,187),(797,180),(806,192),(814,214),(811,186),(798,160)],[(852,138),(890,162),(891,186),(858,178),(856,194),(843,216),(843,190),(856,160)]).astype(float),.8)
    def extra(P,N,C,disp,q): p=sc.px('f',P[:,0],P[:,1]); r=map_coordinates(rv,[p[:,1],p[:,0]],order=1)*(P[:,2]>q['zn'])*(q['am']<.5)*ss(.010,.024,apre(P)); return C,disp*(1-.8*r)+.0055*r      # il risvolto sale solo oltre il nastro, altrimenti lo seppellisce
    g=giacchetto(h,sc,imp,sc.tab([(548,739,900),(520,739,903),(470,741,905),(400,745,908),(340,746,908),(300,746,908),(250,748,906),(190,750,904)]),.462,.560,mL,mR,[(0,.062),(.08,.064),(.17,.062),(.27,.060),(.40,.058),(.50,.056),(.565,.053)],D=[(.45,.165),(.7,.155),(.9,.145),(1.2,.130)],off=.019,agio=.034,apre=apre,piu=.0085,collo_m=.014,rilievo=.030,dietro=.55,gonna=True,tris=3400,bump=(700,.16),rough=.86,larghe=1.,extra=extra,specchio=float(sc.Y(378)),lato=-1); loosen(g,1.0,.462,.10); fa=fascia(h,g,sc,imp,1.,.010,.0022,orlo_y=.462,tris=420)
    c=colletto(h,sc,cam,alt=.034,open_=.36,r0=.008,tinta=pl); ci=colletto(h,sc,imp,open_=1.05,alt=.030,giu=.062,punta=.0,r0=.015,tris=520,tinta=telo(imp))
    ciocche(L,'#cfccc6',620,.046,lambda P:np.minimum(np.minimum(scalp_line(L,P,-.02,.0,-.012),L.ey+.066-P[:,1]),L.hz+.045-P[:,2]),lambda p,n:V3(.35*np.sign(p[0]),-.45,-.9),width=.009,lift=.34,seg=5,wave=(.7,5.))
    return scollo_pelle(L,L.flesh())+[T,M,g,fa,c,ci,sprone(h,sc,imp,.0110,r0=.013,davanti=.60),calzini(h,'#33302e',k=1.04/1.12)]+antinfortunistica('#3a2f27','#15120f','#59493b',stile='derby',lacci_='#1c1712',usura=1.6,k=1.04/1.12)
# ---------------------------------------------------------------- 4. la permanente
def a_bigodini():
    """LA PERMANENTE: e' uscita un attimo in vestaglia, nel 1998, a prendere il latte."""
    L=volto('bigodini',('old','caucasian','female'),4,brow=7,eye='brownlight',eyetint=(.74,.70,.67),age=.84,weight=.10,neck=1.27,legs=True); h=L.h; k=.002736; sc=Scatto((1026,1275),1149,k,lineare(721,k))
    ves=sc.stoffa(sc.poli([(1118,170),(1080,192),(1058,235),(1043,310),(1034,400),(1035,422),(1073,422),(1076,445),(1062,560),(1066,574),(1108,584),(1236,574),(1237,560),(1222,440),(1220,424),(1263,422),(1264,400),(1250,310),(1238,235),(1218,192),(1180,170),(1175,220),(1157,290),(1130,222)],no=[[(1046,424),(1080,424),(1080,478),(1048,478)],[(1212,424),(1254,424),(1252,474),(1214,474)]]),trama=(1088,470,1150,560)); not_=sc.stoffa(sc.poli([(1136,214),(1149,240),(1163,212),(1168,214),(1158,262),(1146,248)],[(1068,582),(1100,588),(1230,580),(1228,592),(1180,600),(1070,596)]),0,trama=(1080,586,1220,593)); cal=sc.stoffa(sc.poli([(1100,636),(1130,636),(1131,682),(1102,682)],[(1168,636),(1194,636),(1193,682),(1170,682)]),2)
    V_=largo(sc,((300,-5),(287,0),(270,3.5),(250,9),(220,16.5),(195,23),(180,23.5),(160,23),(140,23))); xc=largo(sc,((300,7),(285,6.5),(250,5.),(220,3),(180,0))); apre=lambda P:np.where(P[:,1]>1.1,np.abs(P[:,0]-I1(xc,P[:,1]))-I1(V_,P[:,1]),.2); Vn=largo(sc,((248,-3),(240,0),(215,8),(195,14),(180,19),(165,25)))
    mL=[(.0,1212,205,19),(.08,1219,226,19),(.17,1228,258,19),(.27,1236,308,19),(.40,1242,358,20),(.48,1243,392,21),(.565,1243,420,21)]; mR=[(.0,1086,205,19),(.08,1079,226,19),(.17,1070,258,19),(.27,1061,308,19),(.40,1056,358,20),(.48,1055,392,21),(.565,1055,420,21)]; W=sc.tab([(588,1062,1238),(560,1060,1240),(500,1067,1232),(450,1072,1226),(400,1077,1221),(360,1080,1219),(334,1082,1217),(290,1083,1215),(240,1085,1213),(190,1086,1212)])
    yb=sc.Y(np.array([343.,327.])).astype(float); yp=float(sc.Y(401))
    def extra(P,N,C,disp,q):
        Y=q['Y']; b=ss(yb[0]-.003,yb[0]+.002,Y)*ss(yb[1]+.003,yb[1]-.002,Y)*(q['am']<.5); s=np.where(P[:,0]>0,arm_coord(P,'l')[0],arm_coord(P,'r')[0]); cu=ss(.497,.502,s)*(q['am']>.5); v=np.abs(P[:,0]-I1(xc,Y))-I1(V_,Y); sc_=ss(.062,.056,v)*ss(1.10,1.14,Y)*(P[:,2]>q['zn'])*(q['am']<.5); return C,disp+.0065*b+.0050*cu+.0022*np.maximum(0,-np.cos((P[:,0]+Y*.62)*150)*np.cos((P[:,0]-Y*.62)*150)-.1)*(1-np.maximum(b,cu))*(q['th']>88)
    fl_=fiorellini('#a89d92',('#c9b7a6','#8c6f6d','#6d7277','#b98f86','#d8cdbf')); N1=sotto(h,sc,not_,.004,1.12,.012,.0,apre=lambda P:np.where(P[:,1]>1.2,np.abs(P[:,0])-I1(Vn,P[:,1]),.2),tinta=fl_,visto=apre); N2=sottogonna(h,sc,not_,np.array([(.3,.222),(.6,.205),(.9,.19)]),.322,[(.3,.150),(.6,.140),(.9,.12)],solo_gonna=True,tris=700,molla=(.9,.09),tinta=fl_); N2.scosta=.006
    g=giacchetto(h,sc,ves,W,.366,.562,mL,mR,[(0,.060),(.08,.062),(.17,.060),(.27,.058),(.40,.058),(.48,.060),(.565,.060)],D=[(.36,.172),(.6,.160),(.9,.145),(1.02,.125),(1.2,.128)],off=.020,agio=.030,apre=apre,piu=.003,collo_m=.009,rilievo=.026,dietro=.5,gonna=True,tris=3600,bump=(420,.25),extra=extra,larghe=1.,seno=1.06); loosen(g,1.0,.366,.085); fa=fascia(h,g,sc,ves,1.,.056,.0070,tris=900)
    R=retina(L); F=scollo_pelle(L,L.flesh())
    return F+R+[N1,N2,g,fa,sprone(h,sc,not_,.0045,tinta=fl_),calze(h,sc,cal,[(632,1167,1197),(660,1168,1196),(682,1168,1195)],.235)]+ciabatte(L,'#3a3637','#1d1b1c',.058)
ANZIANI=dict(gino=lambda:a_pensionato(True),pensionato=a_pensionato,pensionata=a_pensionata,reclamo=a_reclamo,bigodini=a_bigodini)
