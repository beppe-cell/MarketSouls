"""Sartoria dalle foto. I capi nascono gia' in posa di bind (braccia basse) come guscio liscio attorno al corpo;
misure, colore e pieghe vengono dal foglio di riferimento; i pesi sono quelli della pelle sotto, levigati."""
from people import *
from posa import *
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt, binary_erosion, binary_dilation
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from mathutils.bvhtree import BVHTree
import scipy.sparse as sp
import kit
RF=os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs/')
nzd=lambda P,s,o=0.:nz(P,s,o)

# ---------------------------------------------------------------- foglio di riferimento
class Sheet:
    """Viste affiancate della stessa persona. px(v,X,Y): metri -> pixel (X verso l'esterno sinistro della persona, o profondita' nella vista di lato)."""
    def __init__(s,img,views,height=1.80):
        from PIL import Image
        s.I=np.asarray(Image.open(RF+img).convert('RGB'),float)/255; s.v={}; H=s.I.shape[0]
        for k,(a,b) in views.items():
            c=s.I[:,a:b]; bg=np.median(np.concatenate([c[:,:8],c[:,-8:]],1),axis=1,keepdims=True); m=np.abs(c-bg).max(2)>.135; m[:12]=0; ys=np.nonzero(m.sum(1)>4)[0]; y0,y1=ys[0],ys[-1]; q=height/(y1-y0); xs=np.nonzero(m[y0:y0+int(.12*(y1-y0))].any(0))[0]
            s.v[k]=dict(a=a,m=m,I=c,y1=y1,k=q,cx=(xs[0]+xs[-1])/2,sx=dict(f=1,b=-1,l=-1)[k])
    def px(s,v,X,Y): q=s.v[v]; return np.stack([q['cx']+q['sx']*X/q['k'],q['y1']-Y/q['k']],1)
    def yy(s,v): q=s.v[v]; return (q['y1']-np.arange(q['I'].shape[0]))*q['k']
def colma(I,m):
    """Riempie cio' che la maschera esclude con sfumature sempre piu' larghe del vicinato: niente strisce ne' crepe dove due bordi si incontrano."""
    w=m.astype(float); R=None
    for q in(90,45,22,11,5,2.5):
        g=gaussian_filter(w,q); F=np.stack([gaussian_filter(I[...,i]*w,q) for i in range(3)],2)/np.maximum(g,1e-6)[...,None]; t=np.clip((g-.06)/.22,0,1)[...,None]; R=F if R is None else R*(1-t)+F*t
    return R
class Cloth:
    """Una stoffa del foglio: maschera per vista, bordi tolti, buchi riempiti col vicino, pieghe separate dalla luce larga."""
    def __init__(s,sh,mask,erode=2,sig=15,holes=None,contrast=.72,ref='f',morbido=False,ombra=.95):
        s.sh=sh; s.L={}; ref_=None
        for v,q in sh.v.items():
            I=q['I']; m=mask(v,I,sh.yy(v))&q['m']; h=holes(v,I,sh.yy(v)) if holes else np.zeros_like(m); m=(binary_erosion(m,iterations=erode) if erode else m)&~h
            ix=distance_transform_edt(~m,return_distances=False,return_indices=True); F=I[ix[0],ix[1]]; F=np.where(m[...,None],F,colma(I,m) if morbido else gaussian_filter(F,(1.6,1.6,0))); l=F.mean(2); w=m.astype(float)+1e-4; b=gaussian_filter(l*w,sig)/gaussian_filter(w,sig); d=l/np.maximum(b,1e-4); md=np.median(F[m],0)
            ref_=md if ref_ is None else ref_; C=F*(ref_/md); lc=C.mean(2,keepdims=True); mean=ref_.mean(); C=C/np.maximum(lc,1e-3)*(mean*(d[...,None]**ombra)*((b/np.median(l[m]))[...,None]**(contrast-.45)))   # la luce dello studio si attenua, le pieghe restano
            s.L[v]=(np.clip(C,0,1)**2.2,np.clip(gaussian_filter(d,1.3)-1,-.35,.30))
        s.col=ref_**2.2
    def __call__(s,v,X,Y):
        p=s.sh.px(v,X,Y); C,d=s.L[v]; k=[p[:,1],p[:,0]]; return np.stack([map_coordinates(C[...,i],k,order=2,mode='nearest') for i in range(3)],1).clip(0,1),map_coordinates(d,k,order=2,mode='nearest')
def blend(S,W):
    w=sum(W); C=sum(c*(q/w)[:,None] for (c,_),q in zip(S,W)); d=sum(e*(q/w) for (_,e),q in zip(S,W)); return C,d

# ---------------------------------------------------------------- corpo in posa di bind
def corpo(h):
    """Corpo sotto i vestiti: punti, normali e pesi della pelle vera, piu' un collisore chiuso."""
    if hasattr(h,'cA'): return h.cA
    fs=[h.F[i] for i in h.g['body']]; m=h.W[:h.nb,BN.index('Head')]<.5; fs=[f for f in fs if all(m[j] for j in f)]; o=obj(h.PA[:h.nb],fs); n=nrm(o); bv=BVHTree.FromPolygons(h.PA[:h.nb].tolist(),[h.F[i] for i in h.g['body']]); bpy.data.objects.remove(o); o=obj(h.PA[:h.nb],[h.F[i] for i in h.g['body']])
    used=np.unique(np.concatenate([np.array(f) for f in fs])); hand=h.W[:h.nb,[BN.index('hand_l'),BN.index('hand_r')]].sum(1); k=used[hand[used]<.97]; tappa(o); mod(o,'REMESH',mode='VOXEL',voxel_size=.012); bakemods(o); mod(o,'SMOOTH',iterations=3); bakemods(o); o.hide_render=True
    h.cA=dict(P=h.PA[k],N=n[k],W=h.W[k].astype(float),bv=bv,o=o,all=used); return h.cA
def gola(h):
    """Base del collo: mezza larghezza, mezza profondita', centro z."""
    bv=corpo(h)['bv']; r=lambda o,d:bv.ray_cast(Vector(o),Vector(d))[0]; zf=min(r((0,y,.4),(0,0,-1)).z for y in(1.42,1.44,1.455)); zb=r((0,1.495,-.4),(0,0,1)).z; nr=np.mean([abs(r((x*.4,1.505,(zf+zb)/2),(-x,0,0)).x) for x in(1,-1)]); kit.GOLA=(nr,(zf-zb)/2,(zf+zb)/2); return kit.GOLA
def tappa(o):
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary],sides=0); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]); b.to_mesh(o.data); b.free(); fixn(o); return o
def laplace(o):
    e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); n=len(o.data.vertices); A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); return sp.diags(1/np.maximum(A.sum(1).A1,1))@A
def pelle(h,o,it=20,lam=.075,fix=None,ampio=1.):
    """Pesi del capo: pelle piu' vicina per posizione e orientamento, poi levigati sulla maglia."""
    c=corpo(h); t=cKDTree(np.concatenate([c['P'],c['N']*lam],1)); P,N=pts(o),nrm(o); d,i=t.query(np.concatenate([P,N*lam],1),k=10); q=np.exp(-((d**2-d[:,:1]**2)/.020**2)); W=(c['W'][i]*(q/q.sum(1)[:,None])[:,:,None]).sum(1)
    if fix: W=fix(P,W)
    L=laplace(o)
    for _ in range(it): W=.35*W+.65*(L@W)
    W=diffondi(o,W,ampio); W[W<.004]=0; return W/W.sum(1)[:,None]
# giunto, raggio della zona, quanto si spalma il peso (metri), scostamento del centro
PIEGHE=[(b+q,r,k,d) for q,s in(('l',1),('r',-1)) for b,r,k,d in(('upperarm_',.20,.105,(-.035*s,-.055,0)),('lowerarm_',.085,.026,(0,0,0)),('calf_',.10,.032,(0,0,0)),('thigh_',.13,.040,(0,-.03,0)))]+[('pelvis',.14,.075,'cavallo'),('spine_01',.14,.070,(0,0,0)),('spine_02',.14,.070,(0,0,0)),('spine_03',.14,.060,(0,0,0))]
def piega(P,ampio=1.):
    """Per ogni punto: quanto lontano si spalma il peso (metri) e quanto sta dentro una zona che si piega (0..1). ampio: maniche larghe da cappotto, dove il sottomanica e' piu' basso e il peso va spalmato su piu' stoffa."""
    k=np.full(len(P),.004); z=np.zeros(len(P))
    for b,r,q,d in PIEGHE:
        c=V3(0,.79,0) if isinstance(d,str) else JA[b]+V3(*d); D=P-c
        if b.startswith('spine'): D=D*V3(.55,1.3,.4)
        if b.startswith('upperarm'): r,q=r*(1+.35*(ampio-1)),q*ampio
        g=np.exp(-((D**2).sum(1)/r**2)); k=np.maximum(k,q*g); z=np.maximum(z,ss(.25,.60,g)*(0 if b.startswith('spine') else 1))
    return k,z
def diffondi(o,W,ampio=1.):
    """Calore sulla stoffa: vicino ai giunti il peso passa da un osso all'altro su molti centimetri e nessun triangolo si stira."""
    from scipy.sparse.linalg import splu
    P=pts(o); e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); n=len(P); l2=np.maximum(((P[e[:,0]]-P[e[:,1]])**2).sum(1),4e-6); k=piega(P,ampio)[0]; q=(k[e[:,0]]*k[e[:,1]])/l2
    A=sp.coo_matrix((np.r_[q,q],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsc(); g=np.asarray(A.sum(1)).ravel(); return np.maximum(0,splu((sp.eye(n)+sp.diags(g)-A).tocsc()).solve(W))
def alleggerisci(lo,tris):
    """Meno triangoli dove il pezzo e' rigido, maglia fitta dove si piega."""
    mod(lo,'TRIANGULATE'); bakemods(lo); n=len(lo.data.polygons); tris=int(tris*FITTO); print('  maglia',n,'chiesti',tris)
    if n<=tris: return lo
    g=lo.vertex_groups.new(name='giunti'); z=(.05+.85*piega(pts(lo))[1])/4
    e=np.empty(len(lo.data.edges)*2,np.int32); lo.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); le=np.empty(len(lo.data.loops),np.int32); lo.data.loops.foreach_get('edge_index',le); z[np.unique(e[np.bincount(le,minlength=len(e))==1])]=1.   # scolli, polsi e orli restano curvi: sono la sagoma del capo
    [g.add([i],float(z[i]),'REPLACE') for i in range(len(z))]; mod(lo,'DECIMATE',ratio=tris/n,vertex_group='giunti',vertex_group_factor=GIUNTI_K,invert_vertex_group=True); bakemods(lo); return lo
GIUNTI_K=.008
def fuori(h,o,gap,it=2,bv=None):
    """Nessun punto del capo sta dentro il corpo o piu' vicino di gap."""
    bv=bv or corpo(h)['bv']; L=laplace(o)
    for k in range(it):
        P=pts(o); D=np.zeros(len(P)); N_=np.zeros_like(P); g=gap(P) if callable(gap) else np.full(len(P),gap)
        for j,p in enumerate(P):
            q=bv.find_nearest(Vector(p.tolist()),.12)
            if q[0] is None: continue
            n=np.array(q[1]); s=(p-np.array(q[0]))@n; 
            if s<g[j]: D[j]=g[j]-s; N_[j]=n
        E=N_*D[:,None]
        for _ in range(3): F=L@E; E=np.where((np.linalg.norm(F,axis=1)>np.linalg.norm(E,axis=1))[:,None],F,E)
        setpts(o,P+E)
    return o
def orlo(o,t=.0052,d=.016):
    """Gira i bordi aperti verso l'interno: polsi, orli e scolli hanno spessore e nessuna fodera a vista."""
    b=bmesh.new(); b.from_mesh(o.data); b.normal_update()
    for step in(0,1):
        E=[e for e in b.edges if e.is_boundary]; V0={v for e in E for v in e.verts}; nb={v:[f.normal for f in v.link_faces] for v in V0}; inn={}
        for v in V0:
            n=sum((f for f in nb[v]),Vector())/max(1,len(nb[v])); c=Vector()
            for f in v.link_faces: c+=f.calc_center_median()-v.co
            inn[v]=(n.normalized(),c.normalized())
        vic={v:[e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in V0}
        for _ in range(4): inn={v:tuple((inn[v][i]*1.+sum((inn[u][i] for u in vic[v]),Vector())).normalized() for i in(0,1)) for v in V0}
        r=bmesh.ops.extrude_edge_only(b,edges=E); nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]; kd={tuple(np.round(v.co,7)):v for v in V0}
        for v in nv:
            u=kd[tuple(np.round(v.co,7))]; n,c=inn[u]; step0=getattr(orlo,'dir',{})
            v.co=v.co-n*t if step==0 else v.co+orlo.mem.get(tuple(np.round(v.co,6)),c)*d
        if step==0: orlo.mem={tuple(np.round((v.co),6)):inn[kd2][1] for v in nv for kd2 in [min(V0,key=lambda u:(u.co-v.co).length_squared)]} if len(V0)<900 else {}
    b.normal_update(); b.to_mesh(o.data); b.free(); o.data.update(); return o
def scava(o,k):
    """Toglie i vertici dove k(P) e' vero."""
    P=pts(o); b=bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.verts[i] for i in np.nonzero(k(P))[0]],context='VERTS'); b.to_mesh(o.data); b.free(); return o
def orlofianchi(P,W):
    """Vita dei pantaloni e orlo della felpa si muovono insieme: stesso peso fra bacino e cosce."""
    k=.45*ss(.80,.895,P[:,1])*(np.abs(P[:,0])<.30); I=BN.index
    for q in 'lr': t=W[:,I('thigh_'+q)]*k; W[:,I('thigh_'+q)]-=t; W[:,I('pelvis')]+=t
    return W
def isola(o):
    """Tiene solo il pezzo piu' grande."""
    from scipy.sparse.csgraph import connected_components
    e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); n=len(o.data.vertices); _,l=connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),directed=False); big=np.bincount(l).argmax(); return scava(o,lambda P:l!=big)
def capo(h,o,o0,tris,colfn,rough=.9,bump=(520,.16),it=20,fix=None,levels=1,lodisp=1.,ext=.012,ampio=1.):
    """Dal guscio al pezzo finito: pesi, versione densa con le pieghe della foto, versione leggera."""
    W=pelle(h,o,it,fix=fix,ampio=ampio); base=pts(o); w=vicini(base,nrm(o),W,4)
    hi=copy(o); sub(hi,levels) if levels else None; P,N=pts(hi),nrm(hi); Wh=w(P); C,disp=colfn(P,N,Wh); print('  !! nan',np.isnan(P).sum(),np.isnan(Wh).sum(),np.isnan(C).sum(),np.isnan(disp).sum()) if np.isnan(disp).any() or np.isnan(C).any() else None; setpts(hi,P+N*disp[:,None])
    L=laplace(hi); D=disp.copy()
    for _ in range(4): D=.4*D+.6*(L@D)               # la maglia segue anche le pieghe medie: la sagoma non resta liscia
    lo=copy(o0); sub(lo,min(levels,1)) if levels else None; o0.hide_render=True; PL,NL=pts(lo),nrm(lo); setpts(lo,PL+NL*(D[cKDTree(P).query(PL)[1]]*lodisp)[:,None]); alleggerisci(lo,int(tris*1.45))
    p=Piece(hi,tris,lambda P_,N_:C,rough,w=w,lo=lo,bump=bump); p.space='A'; p.ext=ext; p.shell=o; p.guscio=o0; o.hide_render=True; return p

# ---------------------------------------------------------------- divisa: cartamodello misurato sul foglio (metri, statura 1.80)
@functools.lru_cache(None)
def foglio(): return Sheet('tobia_corpo.jpg',dict(f=(0,371),l=(374,745),b=(748,1118)))
@functools.lru_cache(None)
def stoffe():
    sh=foglio(); red=lambda v,I,y:(I[...,0]-I[...,1]>.22)&(I[...,0]-I[...,2]>.18)&(I[...,1]<.45)&(y[:,None]>.86)
    def logo_(v,I,y): r=binary_dilation((I[...,0]-I[...,1]>.2)&(y[:,None]>1.2),iterations=6); w=r&(I[...,1]>.36)&(y[:,None]>1.24)&(y[:,None]<1.50)&(I[...,2]>.34); return binary_dilation(w,iterations=3)
    gray=lambda v,I,y:(I.max(2)-I.min(2)<.10)&(I.mean(2)<.48)&(y[:,None]<.885)&(y[:,None]>.118)
    return Cloth(sh,red,2,16,logo_,contrast=.56,ombra=.72),Cloth(sh,gray,2,16,contrast=.56,ombra=.72)
TW=np.array([(.80,.196),(.885,.191),(.92,.191),(.98,.201),(1.06,.200),(1.14,.192),(1.22,.195),(1.30,.200),(1.40,.196)])          # busto: mezza larghezza
TD=np.array([(.80,.262),(.885,.266),(.92,.270),(.98,.296),(1.06,.302),(1.14,.292),(1.22,.284),(1.30,.268),(1.40,.235)])          # busto: profondita'
AR=np.array([(.0,.060),(.06,.064),(.10,.068),(.15,.0705),(.20,.0695),(.32,.0650),(.42,.0610),(.48,.0545),(.512,.0520),(.527,.0395),(.565,.0365)])     # manica: raggio per distanza dalla spalla
AC=np.array([(.93,.4225,.036),(.955,.413,.043),(.98,.4005,.0515),(1.06,.3455,.069),(1.14,.3035,.0765),(1.22,.2700,.0760),(1.30,.2280,.0790),(1.36,.198,.078),(1.44,.165,.078)])  # manica in foto, di fronte: quota, centro, mezza larghezza
AS=np.array([(.90,-.004,.040),(.93,.004,.040),(.955,-.014,.047),(.98,-.026,.058),(1.04,-.052,.062),(1.10,-.069,.064),(1.16,-.073,.067),(1.30,-.082,.081),(1.42,-.080,.080)])  # di lato: quota, centro z, mezza larghezza
LF=np.array([(.10,.130,.058),(.14,.131,.060),(.20,.128,.069),(.30,.129,.0735),(.40,.128,.069),(.50,.120,.0725),(.60,.115,.090),(.70,.1075,.0985),(.80,.100,.102),(.90,.097,.098)])   # gamba di fronte: quota, centro, mezza larghezza
LS=np.array([(.10,-.062,.083),(.14,-.062,.084),(.20,-.0625,.0855),(.30,-.0655,.0795),(.40,-.056,.083),(.50,-.0345,.0925),(.60,-.0265,.0965),(.70,-.020,.103),(.80,-.028,.122),(.90,-.033,.137)])   # gamba di lato
SP=np.array([(.08,1.519),(.09,1.512),(.10,1.506),(.11,1.501),(.13,1.493),(.15,1.483),(.17,1.474),(.19,1.464),(.21,1.451),(.23,1.433),(.25,1.402),(.27,1.366),(.29,1.325)])   # linea delle spalle in foto
I1=lambda T,y,k=1:np.interp(y,T[:,0],T[:,k])
BODY0=None
def arm_axis(sd):
    a,b,c=JA['upperarm_'+sd],JA['lowerarm_'+sd],JA['hand_'+sd]; return a,b,c+(c-b)/np.linalg.norm(c-b)*.05
def arm_coord(P,sd):
    """Distanza dalla spalla lungo il braccio, raggio e angolo attorno all'asse (0 davanti, 90 fuori)."""
    a,b,c=arm_axis(sd); s_=1 if sd=='l' else -1; l1=np.linalg.norm(b-a); d1,d2=(b-a)/l1,(c-b)/np.linalg.norm(c-b); t1=(P-a)@d1; t2=(P-b)@d2; k=ss(l1-.05,l1+.05,t1)[:,None]; q1,q2=a+t1[:,None]*d1,b+t2[:,None]*d2; q=q1*(1-k)+q2*k; d=d1*(1-k)+d2*k; d/=np.linalg.norm(d,axis=1)[:,None]; s=t1*(1-k[:,0])+(l1+t2)*k[:,0]
    f=V3(0,0,1)-d*d[:,2:3]; f/=np.linalg.norm(f,axis=1)[:,None]; o=np.cross(f,d)*s_; o*=np.sign(o[:,:1]*s_); r=P-q; return s,np.linalg.norm(r,axis=1),np.degrees(np.arctan2((r*o).sum(1),(r*f).sum(1)))
g_=lambda th,q=.5:((1-q)*np.sin(np.radians(th))+q*np.clip(th/90,-1,1))*.965      # l'angolo entra in parte lineare: niente stoffa stirata sui fianchi
def fwb(th):
    """Pesi fronte, lato esterno, retro per l'angolo th."""
    r=np.radians(th); f,s,b=np.maximum(0,np.cos(r)),np.maximum(0,np.sin(r)),np.maximum(0,-np.cos(r)); return f**4+.004,s**4,b**4+.004
def torso_shell(h,y0,y1,ease=1.,n=48):
    """Busto: misure del capo in foto, mai sotto quelle del corpo piu' l'agio."""
    T=np.array(h.TORSO); T=T[T[:,0].argsort()]; R=[]
    for y in np.arange(y0,y1+1e-6,.03):
        bw,bf,bb=[np.interp(y,T[:,0],T[:,i]) for i in(1,2,3)]; zc=-.01+(bf-bb)/2; bd=bf+bb; hw=max(I1(TW,y)*(1 if ease==1. else 0)+(bw+.022)*(0 if ease==1. else 1),bw+.012); hd=max(I1(TD,y)/2*(1 if ease==1. else 0)+(bd/2+.022)*(0 if ease==1. else 1),bd/2+.012); a=np.linspace(0,2*np.pi,n,endpoint=False); k=lambda q:np.sign(q)*np.abs(q)**(2/2.25); R.append(np.stack([hw*k(np.cos(a)),np.full(n,y),zc+hd*k(np.sin(a))],1))
    return loft(R)
def al_polso(P):
    """Agio in piu' attorno al polso: la mano piega senza bucare il polsino."""
    k=np.abs(P[:,0])>.28; g=np.zeros(len(P))
    for q,m in(('l',P[:,0]>0),('r',P[:,0]<=0)): m=m&k; g[m]=ss(.47,.53,arm_coord(P[m],q)[0]) if m.any() else 0
    return g
def costine(a,n,amp): return amp*np.abs(np.sin(a*n/2))**.7-amp*.7
def cima(c,gx,zs):
    """Quota del corpo sotto un raggio dall'alto. Chi ha le spalle strette puo' mancarlo all'esterno: li' vale l'ultima quota trovata."""
    def q(x,z): h=[c['bv'].ray_cast(Vector((s*x,1.7,z)),Vector((0,-1,0)))[0] for s in(1,-1)]; h=[p.y for p in h if p is not None and p.y>1.05]; return np.mean(h) if h else np.nan
    A=np.array([[q(x,z) for z in zs] for x in gx]); 
    for j in range(A.shape[1]): v=np.isfinite(A[:,j]); A[:,j]=np.interp(gx,gx[v],A[v,j])
    return A
def scolla(h,nr,zn,y=1.503):
    """Colli corti e larghi: di quanto allargare lo scollo perche' ai lati resti alla base del collo invece di salire verso la mandibola."""
    bv=corpo(h)['bv']
    for m in np.arange(0,.046,.002):
        q=bv.ray_cast(Vector((nr+.009+m,1.62,zn-.006)),Vector((0,-1,0)))
        if q[0] is not None and q[0].y<=y: break
    print('  scollo piu largo mm',round(m*1e3),'collo',round(nr*1e3)); kit.LARGO=float(m); return kit.LARGO
def spiana(o,n=34):
    """Attorno al collo largo la stoffa passa dalla spalla alla nuca senza creste: poche levigature, solo li'."""
    P=pts(o); L=laplace(o); w=(ss(1.36,1.43,P[:,1])*ss(.165,.115,np.abs(P[:,0])))[:,None]
    for _ in range(n): P=P+.55*w*(L@P-P)
    setpts(o,P)
def nuca(h,o,giro,zn,n=90):
    """Dietro il collo la stoffa e' tesa fra girocollo e scapole: senza questo il guscio segue il trapezio e fa due punte ai lati."""
    P=pts(o); e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); cnt=np.zeros(len(e),int); le=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('edge_index',le); np.add.at(cnt,le,1); b=np.zeros(len(P)); b[e[cnt==1].ravel()]=1
    dc=cKDTree(giro(np.linspace(-np.pi,np.pi,96))[0]).query(P)[0]; d_=ss(zn+.045,zn+.005,P[:,2]); w=(np.maximum(ss(.125,.085,dc)*d_,ss(.075,.045,dc)*ss(.030,.050,np.abs(P[:,0])))*ss(1.34,1.38,P[:,1])*(1-b))[:,None]; L=laplace(o)
    for _ in range(n): P=P+.6*w*(L@P-P)
    setpts(o,P); fuori(h,o,lambda Q:np.where(Q[:,1]>1.36,.0045,-.05),2); P=pts(o)
    for _ in range(12): P=P+.5*w*(L@P-P)
    setpts(o,P)
def posa(h,o,f,giri,largo=False):
    """fuori(), ma attorno ai colli larghi la spinta fuori dal corpo e' levigata: punto per punto, sul trapezio, farebbe grinze."""
    zona=lambda P:ss(1.38,1.42,P[:,1])*ss(.200,.160,np.abs(P[:,0]))
    if not largo: return fuori(h,o,f,giri)
    fuori(h,o,lambda P:np.where(zona(P)>.5,-1.,f(P)),giri); bv=corpo(h)['bv']; L=laplace(o); m=f(np.array([[0,1.5,0.]]))[0]
    for _ in range(4):
        P,N=pts(o),nrm(o); w=zona(P); D=N.copy()
        for _ in range(10): D=L@D
        D/=np.maximum(np.linalg.norm(D,axis=1),1e-6)[:,None]; E=np.zeros(len(P))
        for i in np.nonzero(w>0)[0]:
            q=bv.ray_cast(Vector((P[i]+D[i]*.05).tolist()),Vector((-D[i]).tolist()),.10)
            if q[0] is not None: E[i]=max(0.,.05-q[3]+m)*w[i]
        for _ in range(14): E=np.maximum((L@E)*(w>0),E*.96)
        P=P+D*E[:,None]
        for _ in range(3): P=P+.35*w[:,None]*(L@P-P)
        setpts(o,P)
def orlo_libero(h,o,hem,sotto_):
    """Il fondo della felpa si allarga sopra i calzoni senza punte: spinta orizzontale, levigata, col bordo che resta alla sua quota."""
    B=[BVHTree.FromPolygons(pts(q).tolist(),[list(f.vertices) for f in q.data.polygons]) for q in sotto_]; L=laplace(o); P=pts(o); k=(P[:,1]<1.06)&(np.hypot(P[:,0],P[:,2])<.42)&(np.abs(P[:,0])<.36); y0=P[:,1].copy(); d=np.stack([P[:,0],0*y0,P[:,2]+.01],1); r=np.linalg.norm(d,axis=1); d/=r[:,None]; E=np.zeros(len(P))
    for i in np.nonzero(k)[0]:
        for b in B:
            q=b.ray_cast(Vector((d[i]*.5+V3(0,y0[i],-.01)).tolist()),Vector((-d[i]).tolist()),.5)
            if q[0] is not None: E[i]=max(E[i],.5-q[3]+.011-r[i])
    E=np.maximum(E,0); m=k.astype(float)
    for _ in range(26): E=np.maximum((L@E)*m,E*.985)
    for _ in range(14): E=(L@E)*m+E*(1-m)
    P=P+d*(E+.0015*(E>0))[:,None]; f=ss(1.06,.98,y0)*k
    for _ in range(8): Q=L@P; P=P*(1-.5*f)[:,None]+Q*(.5*f)[:,None]
    b=y0<hem+.0035; P[b,1]=hem; setpts(o,P)
def felpa(h,tint=None,logo_on=True,tris=3400,ease=1.,hem=.885,wear=0.,under=(),foto=None,polso=.565,gonfia=None):
    """Felpa girocollo della divisa. foto(P,N,C,d,q): colore e pieghe da un altro foglio; polso: dove finisce la manica; gonfia(P): sbuffi e strozzature della stoffa."""
    c=corpo(h); L=[torso_shell(h,hem-.03,1.33,ease)]; T=np.array(h.ARM)
    up=copy(c['o']); up.hide_render=False; P,N=pts(up),nrm(up); sA=np.where(P[:,0]>0,arm_coord(P,'l')[0],arm_coord(P,'r')[0]); far=ss(.13,.20,np.abs(P[:,0])); nr,nd,zn=gola(h); vic=ss(1.55,1.18,np.hypot(P[:,0]/nr,(P[:,2]-zn)/nd))*ss(1.40,1.45,P[:,1]); setpts(up,P+N*(.012-.0075*vic-.018*ss(.10,.24,sA)*far-.018*ss(1.20,1.10,P[:,1]))[:,None]); P=pts(up); rr=np.hypot(P[:,0]/nr,(P[:,2]-zn)/nd); q=(1-.55*ss(1.34,1.12,rr)*ss(1.40,1.44,P[:,1])*ss(1.62,1.60,P[:,1]-9*(P[:,1]>1.60)))[:,None]; setpts(up,V3(0,0,zn)*(1-q)*V3(0,0,1)+P*(V3(0,1,0)+q*V3(1,0,1))); L.append(up)   # le spalle sono quelle vere, allargate
    for sd in 'lr':
        a,e,w=arm_axis(sd); l1=np.linalg.norm(e-a); S=np.r_[np.arange(.07,.50,.03),.505,.512,.52,.527,.54,.565,.60]; S=S if polso==.565 else np.r_[np.arange(.07,polso-.065,.03),np.array([.505,.512,.52,.527,.54,.565,.60])+polso-.565]; br=np.interp(S,T[:,0]-.192,T[:,4]); r=np.maximum(np.interp(S,AR[:,0],AR[:,1])*(1 if ease==1. else 0)+(br+.018)*(0 if ease==1. else 1),br+.007); Q=[a+(e-a)/l1*s if s<l1 else e+(w-e)/np.linalg.norm(w-e)*(s-l1) for s in S]; Q=np.array(Q)-V3(1 if sd=='l' else -1,.45,0)*(.011*ss(.51,.40,S))[:,None]; L.append(tube(Q,r,n=28,up=(0,0,1)))
    o=fuse(L,.0075,14); cut(o,(0,hem,0),(0,-1,0))
    for sd in 'lr': a,e,w=arm_axis(sd); d=(w-e)/np.linalg.norm(w-e); l1=np.linalg.norm(e-a); f_=(e-a)/l1; q=e+d*(polso-l1) if polso>l1+.03 else a+f_*polso; cut(o,q.tolist(),(d if polso>l1+.03 else f_).tolist(),0. if polso==.565 else .15)
    gx=SP[:,0]
    for _ in range(3):                           # la linea della spalla e' quella della foto (o del corpo, per gli altri fisici)
        P=pts(o); X=np.abs(P[:,0]); top=np.array([P[(np.abs(X-x)<.007)&(P[:,1]<(1.545 if x<.125 else 9))][:,1].max() for x in gx]); tg=SP[:,1] if ease==1. else cima(c,gx,(-.035,))[:,0]+.013; by=cima(c,gx,(-.055,-.035,-.015)).max(1); tg=np.maximum(np.where(gx<.105,np.minimum(tg,by+.010),tg),by+np.where(gx<.16,.009,.005)); _==0 and print('  spalla: foto',np.round(SP[:6,1],3),'corpo',np.round(by[:6],3),'guscio',np.round(top[:6],3)); d=gaussian_filter(np.clip(top-tg,-.03,.08),.7); t_=np.interp(X,gx,top); P[:,1]-=np.interp(X,gx,d)*ss(t_-.17,t_-.02,P[:,1])*ss(1.20,1.30,P[:,1])*ss(.062,.078,X); setpts(o,P); mod(o,'SMOOTH',iterations=2,factor=.5); bakemods(o)
    nr,nd,zn=gola(h); ell_=lambda P,m:((P[:,0]/(nr+m))**2+((P[:,2]-zn+.003)/(nd+m-.003))**2); fuori(h,o,lambda P:np.where(P[:,1]>1.40,.0040,.0060)); ms=scolla(h,nr,zn) if foto else 0.; spiana(o) if ms>0 else None; orlo_libero(h,o,hem,under) if foto and under else [fuori(h,o,lambda P:np.where(P[:,1]<1.03,.010,-.05),4,BVHTree.FromPolygons(pts(q).tolist(),[list(f.vertices) for f in q.data.polygons])) for q in under]; intera=copy(o); dietro=lambda P:(P[:,0]/(nr+.0090+ms))**2+((P[:,2]-zn)/(nd+.040))**2+9*(P[:,1]<np.interp(P[:,2]-zn,[-.045,-.030,-.010],[1.506,1.496,1.40])); scava(o,lambda P:((np.where(P[:,2]<zn,dietro(P),ell_(P,.0090+ms))<1)&(P[:,1]>1.40)|(ms>0)&(((P[:,0]/(nr+.012+ms*.75))**2+((P[:,2]-zn)/(nd+.008))**2)<1)&(P[:,2]<zn)&(P[:,1]>1.455)|((ell_(P,.026+ms*.6)<1)&(P[:,2]>zn+.012)&(P[:,1]>1.520-.85*np.maximum(0,P[:,2]-zn))))|(P[:,1]>1.535)); isola(o); mod(o,'SMOOTH',iterations=3,factor=.5); bakemods(o); outward(o); posa(h,o,lambda P:np.where(P[:,1]>1.40,.0075,.0050)+.0040*al_polso(P),3,ms>0); giro,o=scollo(h,o,intera,ms>0); foto or nuca(h,o,giro,zn); o0=copy(o)
    orlo(o); red,_=stoffe(); I=BN.index; arms=[[I(x+q) for x in('upperarm','lowerarm','hand')] for q in('_l','_r')]
    def fix(P,W):                                # l'orlo resta sul bacino, il polsino sull'avambraccio
        orlofianchi(P,W)
        for q in 'lr': t=W[:,I('hand_'+q)]*.25; W[:,I('hand_'+q)]-=t; W[:,I('lowerarm_'+q)]+=t; t=W[:,I('calf_'+q)]; W[:,I('pelvis')]+=t; W[:,I('calf_'+q)]=0
        return W
    def colfn(P,N,W):
        X,Y,Z=P.T; ax=np.abs(X); al=[W[:,k].sum(1) for k in arms]; am=al[0]+al[1]; am=ss(.25,.75,am); mx=np.zeros(64); yb=np.linspace(hem,1.30,64); tk=am<.2
        hw=np.array([ax[tk&(np.abs(Y-y)<.012)].max(initial=.15) for y in yb]); HW=np.interp(Y,yb,gaussian_filter(hw,2)); zf=np.array([Z[tk&(np.abs(Y-y)<.012)].max(initial=.1) for y in yb]); zb=np.array([Z[tk&(np.abs(Y-y)<.012)].min(initial=-.1) for y in yb]); zc=np.interp(Y,yb,gaussian_filter((zf+zb)/2,2)); hz=np.interp(Y,yb,gaussian_filter((zf-zb)/2,2))
        th=np.degrees(np.arctan2(ax/HW,(Z-zc)/hz)); tf=np.where(Z>=zc,th,180-th); up=ss(1.27,1.36,Y); xt=X*(1-up)*0+np.sign(X)*(I1(TW,Y)*g_(np.minimum(tf,90))*(1-up)+np.minimum(ax,.26)*up); yt=.8855+(Y-hem)*(1.44-.8855)/(1.44-hem)
        wf=ss(-.30,.30,np.where(up>.5,N[:,2]-.15*0,np.cos(np.radians(th)))); xa=np.zeros(len(P)); ya=np.full(len(P),1.2); xs=np.zeros(len(P)); ys=np.full(len(P),1.2); wa=[np.zeros(len(P))+.01 for _ in range(3)]; S=np.zeros(len(P)); TH=np.zeros(len(P)); RR=np.zeros(len(P))
        for q,k in(('l',X>0),('r',X<=0)):
            s,r,t=arm_coord(P[k],q); yp=1.441-s/.565*(1.441-.927); u=g_(np.where(np.abs(t)>90,np.sign(t)*180-t,t)); yy=yp+u*np.interp(s,AR[:,0],AR[:,1])*.42; xa[k]=np.sign(X[k])*(I1(AC,yy)+u*I1(AC,yy,2)); ya[k]=yy; w=fwb(t)
            for a_,b_ in zip(wa,w): a_[k]=b_
            u2=np.cos(np.radians(t))*.93; xs[k]=I1(AS,yp)+u2*I1(AS,yp,2); ys[k]=yp; S[k]=s; TH[k]=t; RR[k]=r
        xf=xt*(1-am)+xa*am; yf=yt*(1-am)+ya*am; F,B_,Sd=red('f',xf,yf),red('b',xf,yf),red('l',xs,ys); w0=[wf*(1-am)+wa[0]*am,wa[1]*am,(1-wf)*(1-am)+wa[2]*am]; C,d=blend((F,Sd,B_),w0)
        if foto: C,d=foto(P,N,C,d,dict(th=th,am=am,HW=HW,X=X,Y=Y,Z=Z,S=S,TH=TH,zn=zn))
        dc=cKDTree(giro(np.linspace(-np.pi,np.pi,96))[0]).query(P)[0]; d=d*(.30+.70*ss(.020,.075,dc))*(1-.80*ss(.55,.88,N[:,1])*ss(1.38,1.44,P[:,1]))
        if not foto: al=ss(.13,.03,dc)*ss(1.36,1.42,P[:,1]); d=d*(1-.92*al); m_=C[(dc<.16)&(dc>.05)].mean(0); C=C*(1-.75*al)[:,None]+m_*(.75*al)[:,None]   # spalle e nuca: il foglio li' mostra l'ombra del bavero, non pieghe
        # vicino allo scollo la stoffa e' tesa, e sopra le spalle la foto e' vista di taglio: niente creste
        S=S-(polso-.565); cu=ss(.523,.529,S)*(am>.5); he=ss(hem+.040,hem+.036,Y)*(am<.5); disp=.028*np.clip(d,-.22,.2); disp*=(1-.8*np.maximum(cu,he))
        a=np.arctan2(X/HW,(Z-zc)/hz); rib=costine(a,150,1.)*he+costine(np.radians(TH),58,1.)*cu; disp+=.0010*rib-.0007*np.maximum(cu,he); seam=np.maximum(np.exp(-((S-.5255)/.0018)**2)*(am>.5),np.exp(-((Y-hem-.0385)/.0018)**2)*(am<.5)); arms_=np.exp(-((am-.42)/.05)**2)*(Y>1.27); disp-=.0016*seam+.0010*arms_
        disp+=.0008*nz(P,38)+.0035*(1-np.maximum(cu,he))*np.clip(nz(P*V3(1,1.6,1),11),-.5,.5); C=C*(1+.16*rib-.30*seam-.16*arms_)[:,None]*(1+.05*nz(P,120))[:,None]
        if callable(tint): C=tint(P,N,C)   # macchie e bruciature sopra il rosso, non una tinta unica
        elif tint is not None: l=C.mean(1)/red.col.mean(); C=lin(tint)[None]*l[:,None]
        if wear: C=C*(1-wear*ss(.1,.5,nz(P,7)))[:,None]
        return C,disp+(gonfia(P)*(1-np.maximum(cu,he)) if gonfia else 0)
    if not np.isfinite(pts(o)).all(): print('  ! nan guscio',np.isnan(pts(o)).any(1).sum())
    p=capo(h,o,o0,tris,colfn,.92,(520,.16),22,fix); p.dens=1.25; w1=p.w; p.w=lambda Q:busto(w1(Q),ss(.070,.018,np.linalg.norm(Q-giro(np.arctan2(Q[:,2]-zn,Q[:,0]))[0],axis=1))); p=loosenA(p,1.02,hem,.012); R=[p,collo(h,p,foto.col if foto else red.col if tint is None or callable(tint) else lin(tint),giro)]
    if logo_on:                                  # marchio ricamato: pezze sottili con texture propria, stessi pesi della felpa
        lg=(*logo_on,1.418,.122)[:4] if isinstance(logo_on,tuple) and len(logo_on)==2 else logo_on if isinstance(logo_on,tuple) else (.102,1.332,1.418,.122)
        for x0,y0,z_,fr in((lg[0],lg[1],.112,1),(0.,lg[2],lg[3],0)): R.append(stampa(p,V3(x0,y0,0),z_,fr,zn))
    return R
def stampa(p,c,s_,front,zn,img=None,col=(.80,.78,.74),dens=3.2):
    """Marchio nitido: le facce della versione leggera attorno al logo diventano un pezzo a parte, con piu' texel e la stessa superficie."""
    def split_(o,pad):
        P=pts(o); k=(np.abs(P[:,0]-c[0])<s_/2+pad)&(np.abs(P[:,1]-c[1])<s_/2+pad)&((P[:,2]>zn)==bool(front)); return k
    N=nrm(p.lo); V=pts(p.lo); t=cKDTree(V); old=getattr(p,'nfix',None) or (lambda Q:N[t.query(Q)[1]]); p.nfix=old
    f=[tuple(q.vertices) for q in p.lo.data.polygons]; k=split_(p.lo,.0); hit=[]
    ctr=V[np.array(f)].mean(1); d_=np.maximum(np.abs(ctr[:,0]-c[0]),np.abs(ctr[:,1]-c[1])); side=(ctr[:,2]>zn)==bool(front)
    from mathutils.geometry import intersect_point_tri_2d
    G_=[(c[0]+x,c[1]+y) for x in np.linspace(-s_*.36,s_*.36,17) for y in np.linspace(-s_*.32,s_*.32,17)]
    for i,q in enumerate(f):
        if side[i] and (abs(ctr[i,0]-c[0])<s_*.56 and abs(ctr[i,1]-c[1])<s_*.44 or d_[i]<s_/2+.06 and any(intersect_point_tri_2d(Vector(g),*[Vector(V[j][:2].tolist()) for j in q]) for g in G_)): hit.append(i)
    h_=set(hit); a=[q for i,q in enumerate(f) if i in h_]; b=[q for i,q in enumerate(f) if i not in h_]; u=np.unique(np.array(a)); m={j:i for i,j in enumerate(u)}; lo=obj(V[u],[[m[j] for j in q] for q in a]); lo2=obj(V,b); b_=bmesh.new(); b_.from_mesh(lo2.data); bmesh.ops.delete(b_,geom=[v for v in b_.verts if not v.link_faces],context='VERTS'); b_.to_mesh(lo2.data); b_.free(); bpy.data.objects.remove(p.lo); p.lo=lo2
    H=copy(p.hi); P=pts(H); pd=max(np.abs(V[u][:,0]-c[0]).max(),np.abs(V[u][:,1]-c[1]).max())+.012; sel=(np.abs(P[:,0]-c[0])<pd)&(np.abs(P[:,1]-c[1])<pd)&((P[:,2]>zn)==bool(front)); scava(H,lambda P:~sel); C0=p.color(None,None)[sel]; T0=cKDTree(pts(H)); sub(H,2); M=logo_mask() if img is None else img; Q=pts(H); d,i=T0.query(Q,k=4); w=1/(d+1e-4); C=(C0[i]*(w/w.sum(1)[:,None])[:,:,None]).sum(1); x=((Q[:,0]-c[0])/s_*(1 if front else -1)+.5)*1023; y=(.5-(Q[:,1]-c[1])/s_)*1023; g=map_coordinates(M,[y,x],order=1,mode='constant'); C=C*(1-g[:,None])+V3(*col)*C.mean()/C0.mean()*g[:,None]
    q=Piece(H,0,lambda P_,N_:C,.85,w=p.w,lo=lo,bump=p.bump); q.space='A'; q.dens=dens; q.ext=p.ext; q.nfix=old; q.twin=p; q.grow=0; Q=pts(H); bd=pd-np.maximum(np.abs(Q[:,0]-c[0]),np.abs(Q[:,1]-c[1])); setpts(H,Q+nrm(H)*(.0011*ss(.0,.010,bd)-.0006)[:,None]); return q
def loosenA(p,top,bot,amp): p.loose=(top,bot,amp); return p
def scollo(h,o,intera=None,largo=False):
    """Pulisce il bordo dello scollo: curva liscia e simmetrica. Rende la funzione che da' punto, normale e direzioni a ogni angolo."""
    nr,nd,zn=gola(h); e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); cnt=np.zeros(len(e),int); le=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('edge_index',le); np.add.at(cnt,le,1)
    P,N=pts(o),nrm(o); k=np.zeros(len(P),bool); k[e[cnt==1].ravel()]=True; k&=(P[:,1]>1.36)&(np.abs(P[:,0])<.16); i=np.nonzero(k)[0]; ang=lambda Q:np.arctan2(Q[:,2]-zn,Q[:,0]); t0=ang(P[i])
    Q=np.concatenate([P[i],P[i]*V3(-1,1,1)]); M=np.concatenate([N[i],N[i]*V3(-1,1,1)]); tq=ang(Q)
    B_=lambda t:np.stack([np.ones_like(t)]+[f(k*t) for k in(1,2,3) for f in(np.cos,np.sin)],1); den=np.histogram(tq,48,(-np.pi,np.pi))[0]; wq=1/np.sqrt(np.maximum(den[np.clip(((tq+np.pi)/2/np.pi*48).astype(int),0,47)],1))   # poche armoniche: un ovale pulito, senza punte ne' tacche
    def ker(V,t,sg): return B_(t)@np.linalg.lstsq(B_(tq)*wq[:,None],V*wq[:,None],rcond=None)[0]
    taglia=lambda P:(lambda pc:(np.hypot(P[:,0],P[:,2]-zn)<np.hypot(pc[:,0],pc[:,2]-zn)-.0015)&(P[:,1]>pc[:,1]-.030)&(np.abs(P[:,0])<.16)|(P[:,1]>1.535))(ker(Q,ang(P),0))
    if intera is not None:                       # il taglio di prova serve solo a trovare la curva: la stoffa vera si taglia una volta, lungo quella
        bpy.data.objects.remove(o); o=intera; scava(o,taglia); isola(o); mod(o,'SMOOTH',iterations=3,factor=.5); bakemods(o); outward(o); posa(h,o,lambda P:np.where(P[:,1]>1.40,.0075,.0050),2,largo); scava(o,taglia); isola(o)
    def giro(t):
        p=ker(Q,t,.13); n=ker(M,t,.20); n/=np.linalg.norm(n,axis=1)[:,None]; T=ker(Q,t+.02,.13)-ker(Q,t-.02,.13); b=np.cross(T,n); b/=np.linalg.norm(b,axis=1)[:,None]; g=(b*np.stack([np.cos(t),np.full(len(t),-.7),np.sin(t)],1)).sum(1); b*=np.sign(g)[:,None]; u=-.52*b+V3(0,.68,0); u/=np.linalg.norm(u,axis=1)[:,None]; return p,n,b,u
    e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); cnt=np.zeros(len(e),int); le=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('edge_index',le); np.add.at(cnt,le,1); P=pts(o); k=np.zeros(len(P),bool); k[e[cnt==1].ravel()]=True; k&=(P[:,1]>1.36)&(np.abs(P[:,0])<.16); i=np.nonzero(k)[0]; t0=ang(P[i])
    E=np.zeros_like(P); g_=giro(t0); E[i]=g_[0]+g_[3]*(.0 if intera is None else .007)-P[i]; L=laplace(o);   # con la stoffa intera il bordo entra nel girocollo: niente fessure quando il collo si piega
    near=(P[:,1]>1.32)&(np.abs(P[:,0])<.18)
    for _ in range(40): F=L@E; F[i]=E[i]; E=np.where(near[:,None],F,0)
    setpts(o,P+E)
    return giro,o
def busto(W,k):
    """Sposta sul torace la quota k dei pesi di clavicole e braccia: lo scollo non si allarga quando le spalle si muovono."""
    I=BN.index; W=W.copy()
    for b,f in(('clavicle_l',1),('clavicle_r',1),('upperarm_l',1),('upperarm_r',1),('neck_01',.45),('Head',.45)): q=W[:,I(b)]*k*f; W[:,I(b)]-=q; W[:,I('spine_03')]+=q
    return W
def collo(h,p,col,giro,hgt=.021):
    """Girocollo a costine: nasce dal bordo dello scollo, lo sormonta fuori e lo chiude dentro."""
    zn=gola(h)[2]; H=hgt; o=p.shell
    pr=[(0,-.0085,-.0040,0),(0,-.0080,.0060,0),(0,-.0040,.0078,0),(.25,0,.0084,1),(.60,0,.0076,1),(.90,0,.0052,1),(1.,0,.0018,1),(.90,0,-.0016,1),(.45,0,-.0026,1),(0,-.004,-.0040,0)]
    def cor(n,pr):
        t=np.linspace(0,2*np.pi,n,endpoint=False); q,m,b,u=giro(t); R=[q+u*(H*a_)-b*b_+m*c_ for a_,b_,c_,_ in pr]; k=loft(R,(0,0)); j=len(pr); e=bmesh.new(); e.from_mesh(k.data); e.verts.ensure_lookup_table()
        for i in range(n): e.faces.new([e.verts[(j-1)*n+i],e.verts[(j-1)*n+(i+1)%n],e.verts[(i+1)%n],e.verts[i]])
        e.to_mesh(k.data); e.free(); fixn(k); return k
    hi=sub(cor(72,pr),2); lo=cor(28,[pr[i] for i in(0,1,3,4,6,8,9)]); mod(lo,'TRIANGULATE'); bakemods(lo); an=lambda P:np.arctan2(P[:,2]-zn,P[:,0]); P,N=pts(hi),nrm(hi); setpts(hi,P+N*(.0007*costine(an(P),120,1.))[:,None])
    t=cKDTree(pts(o)); w0=p.w; q=Piece(hi,460,lambda P_,N_:np.tile(col,(len(P_),1))*(.95+.22*costine(an(P_),120,1.))[:,None],.92,w=lambda Q:busto(w0(giro(an(Q))[0]),1.),lo=lo,bump=(520,.16)); q.space='A'; q.dens=1.4; return q
interno=lambda y:float(np.interp(y,[.55,.66,.765,.795],[.0,.018,.017,.0065]))   # le due gambe restano staccate fino al cavallo
cavallo=lambda P:np.where((np.abs(P[:,0])<.045)&(P[:,1]<.80)&(P[:,1]>.55),-1.,.004)
def calzoni(h,tint=None,tris=3000,ease=1.,y0=.108,top=.925):
    """Pantaloni da lavoro coi tasconi."""
    T=np.array(h.TORSO); T=T[T[:,0].argsort()]; B0=np.array(h.LEG); B0=B0[B0[:,0].argsort()]; L=[torso_shell(h,.80,top+.03,ease),ell((0,.803,.002),(.058,.040,.070))]; P=pts(L[0]); k=.955-.10*ss(.84,.90,P[:,1]); P[:,0]*=k; P[:,2]=(P[:,2]+.01)*k-.01; setpts(L[0],P)
    for s in(1,-1):
        R=[]
        for y in np.r_[np.arange(y0-.03,.90,.03),.90]:
            cx=I1(LF,y); rx=I1(LF,y,2); rz=I1(LS,y,2); bcz=np.interp(y,B0[:,0],B0[:,3]); br=np.interp(y,B0[:,0],B0[:,4])
            if ease!=1.: rx=max(rx*.9,br+.014); rz=max(rz*.9,br+.014)
            q=[corpo(h)['bv'].ray_cast(Vector((s*x_,y,z_*.5)),Vector((0,0,-z_)))[0] for z_ in(1,-1) for x_ in(.075,.10)]; zf=max(a.z for a in q[:2] if a) if any(q[:2]) else .05; zb=min(a.z for a in q[2:] if a) if any(q[2:]) else -.1; hb=ss(.56,.72,y)
            cz=(bcz-.008*ss(.55,.2,y))*(1-hb)+(zf+zb)/2*hb; rz=rz*(1-hb)+((zf-zb)/2+.0125)*hb; a=np.linspace(0,2*np.pi,36,endpoint=False); kk=lambda q:np.sign(q)*np.abs(q)**(2/2.15); x=cx+rx*kk(np.cos(a)); x=np.maximum(x,interno(y)); R.append(np.stack([s*x,np.full(36,y),cz+rz*kk(np.sin(a))],1))
        L.append(loft(R))
    o=fuse(L,.0075,8); cut(o,(0,y0,0),(0,-1,0)); cut(o,(0,top,0),(0,1,0)); P=pts(o); k=1-.065*ss(.862,.900,P[:,1]); P[:,0]*=k; P[:,2]=(P[:,2]+.01)*k-.01; setpts(o,P); fuori(h,o,cavallo); isola(o); outward(o); o0=copy(o); orlo(o); _,gr=stoffe(); I=BN.index
    def fix(P,W):
        for q in 'lr':
            for a,b in(('foot_','calf_'),('ball_','calf_')): W[:,I(b+q)]+=W[:,I(a+q)]; W[:,I(a+q)]=0
        return orlofianchi(P,W)
    def colfn(P,N,W):
        X,Y,Z=P.T; ax=np.abs(X); cx=np.interp(Y,LF[:,0],LF[:,1]); leg=ss(.80,.69,Y); hw=np.array([ax[np.abs(Y-y)<.012].max(initial=.1) for y in np.linspace(y0,top,80)]); HW=np.interp(Y,np.linspace(y0,top,80),gaussian_filter(hw,1.5)); inn=np.array([ax[np.abs(Y-y)<.012].min(initial=.3) for y in np.linspace(y0,top,80)]); IN=np.interp(Y,np.linspace(y0,top,80),gaussian_filter(inn,1.5)); c=np.where(leg>0,(HW+IN)/2,HW/2); r=np.maximum((HW-IN)/2,.03)
        zf=np.array([(Z[np.abs(Y-y)<.012].max(initial=0),Z[np.abs(Y-y)<.012].min(initial=0)) for y in np.linspace(y0,top,80)]); zc=np.interp(Y,np.linspace(y0,top,80),gaussian_filter(zf.mean(1),1.5)); hz=np.interp(Y,np.linspace(y0,top,80),gaussian_filter((zf[:,0]-zf[:,1])/2,1.5))
        t=np.degrees(np.arctan2((ax-c)/r,(Z-zc)/hz)); u=g_(np.where(np.abs(t)>90,np.sign(t)*180-t,t)); xl=I1(LF,Y)+u*I1(LF,Y,2); xh=ax/HW*.198*.985; xf=np.sign(X)*(xl*leg+xh*(1-leg)); t2=np.degrees(np.arctan2(ax/HW,(Z-zc)/hz)); w=[a*leg+b*(1-leg) for a,b in zip(fwb(t),fwb(np.where(t2>68,t2,t2)))]; zs=I1(LS,Y)+np.cos(np.radians(np.where(leg>.5,t,t2)))*I1(LS,Y,2)*.95
        Yp=np.clip(Y,.128,.865); hand=(Y>.735)&(np.where(leg>.5,t,t2)>20); w[1]=w[1]*np.where(Y>.735,ss(.775,.735,Y),1.); C,d=blend((gr('f',xf,Yp),gr('l',zs,Yp),gr('b',xf,Yp)),w)
        # tascone: soffietto e patta, sul fianco esterno
        zl=I1(LS,.62); pz=(Z-zc)/hz; out=(np.where(leg>.5,t,t2)); bx=np.minimum(np.minimum(out-38,142-out)/8,np.minimum(Y-.535,.722-Y)/.006); fl=np.minimum(np.minimum(out-35,145-out)/8,np.minimum(Y-.664,.728-Y)/.004); pk=.0060*ss(0,1,bx)+.0045*ss(0,1,fl)
        disp=.028*np.clip(d,-.22,.2)+pk+.0009*nz(P,34); an=np.exp(-((Y-.165)/.05)**2); disp+=an*(.0030*np.sin(Y*135+2.2*np.sin(np.radians(t))+5*nz(P,8)))*(Y>y0+.02); hemm=np.exp(-((Y-y0-.022)/.0014)**2); disp-=.0008*hemm
        C=C*(1-.35*hemm)[:,None]*(1+.06*nz(P,140))[:,None]; band=(Y>.925); C=np.where(band[:,None],C*.85,C)
        if tint is not None: l=C.mean(1)/gr.col.mean(); C=lin(tint)[None]*l[:,None]
        return C,disp
    p=capo(h,o,o0,tris,colfn,.90,(620,.16),24,fix); p.dens=1.; return [p]
def divisa(h,**k): t=calzoni(h,tint=k.pop('pants',None)); return t+felpa(h,under=[t[0].guscio],**k)
