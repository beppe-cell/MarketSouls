"""Guardaroba e accessori, tagliati sulle misure del corpo di chi li indossa."""
from human import *
Y0,ZC=1.548,.01
def mixc(a,b,t): t=np.clip(np.asarray(t,float),0,1); t=t[:,None] if t.ndim else t; return a*(1-t)+b*t
def gb(P,c,r,sym=True):
    Q=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1) if sym else P; return np.exp(-(((Q-np.asarray(c,float))/np.asarray(r,float))**2).sum(1))
def flat(h): c=lin(h); return lambda P,N:np.tile(c,(len(P),1))
def fabric(h,wear=.25,s=9,pat=None,off=0.):
    """Tinta con usura larga, bordi schiariti e pattern opzionale."""
    c=lin(h)
    def f(P,N):
        a=nz(P,s,off); o=np.tile(c,(len(P),1)); o=pat(P,N,o) if pat else o
        o=o*(1+wear*a)[:,None]; return mixc(o,o*.55,wear*1.3*ss(.15,.5,nz(P,s*.45,off+5)))
    return f

# ---------------------------------------------------------------- corpo
TORSO=ARM=LEG=None
def dress(h):
    """Attiva le misure di un corpo per tutte le funzioni di sartoria."""
    global TORSO,ARM,LEG
    T=[(y,min(x,.172 if y>1.3 else x),f,b) for y,x,f,b in h.TORSO]; T=[(y,x if y<1.44 else min(x,.120 if y<1.47 else .085),f,b) for y,x,f,b in T]
    q=h.P[:h.nb]; q=q[(np.abs(q[:,1]-1.49)<.012)&(np.abs(q[:,0])<.11)]; h.nr=(np.abs(q[:,0]).max()+(q[:,2].max()-q[:,2].min())/2)/2; h.nz=(q[:,2].max()+q[:,2].min())/2; T[-1]=(1.492,h.nr+.004,h.nz+h.nr+.014,h.nr-h.nz-.006)
    TORSO=T; ARM=h.ARM; LEG=h.LEG; global CUR; CUR=h; h.nearw=None
def torso(off=0.,w=1.,belly=0.,y0=.80,y1=1.6,n=24,chest=0.,bust=0.):
    R=[]
    for y,rx,f,b in TORSO:
        if y<y0-1e-6 or y>y1: continue
        q=math.exp(-((y-1.06)/.13)**2)*belly; R.append(ring(y,rx*w+off+q*.55,f*w+off+q*1.35+chest*math.exp(-((y-1.33)/.09)**2)+bust*math.exp(-((y-1.27)/.055)**2),b*w+off+q*.1,n=n,e=2.25))
    return R
def arm(off=0.,r=1.,x1=.72,x0=.10):
    A=[(x0,x0,1.415,-.045,.078),(.175,.175,1.428,-.050,.072)]+[a for a in ARM if a[0]<x1-.012]; q=np.array(ARM); e=[float(np.interp(x1,q[:,0],q[:,i])) for i in range(5)]; A.append((x1,x1,e[2],e[3],e[4]))
    return tube([(a[1],a[2],a[3]) for a in A],[a[4]*r+off for a in A],n=16,up=(0,1,0))
def leg(off=0.,r=1.,y1=.09):
    """Gamba dei pantaloni: ellisse che non tocca mai l'altra, cosi' il cavallo resta alto."""
    q=np.array(LEG[::-1]); R=[]
    for y in [.90,.86]+[a[0] for a in LEG if a[0]>y1+.02]+[y1]:
        cx,cz,rr=[float(np.interp(y,q[:,0],q[:,i])) for i in(1,3,4)]; cx=max(cx,.088); rr=rr*r+off; g=ring(y,min(rr,cx-.0105),rr,rr,z0=cz,n=24); g[:,0]+=cx; R.append(g)
    return loft(R)
def body(h):
    """Collisore per i tessuti: il corpo vero, richiuso e semplificato."""
    m=(h.W[:h.nb,BN.index('Head')]<.5); fs=[h.F[i] for i in h.g['body'] if all(m[j] for j in h.F[i])]; o=obj(h.P[:h.nb],fs); mod(o,'REMESH',mode='VOXEL',voxel_size=.013); bakemods(o); mod(o,'SMOOTH',iterations=2); return bakemods(o)
def near(h):
    from scipy.spatial import cKDTree
    m=h.W[:h.nb,BN.index('Head')]<.3; m&=h.W[:h.nb,[BN.index('hand_l'),BN.index('hand_r')]].sum(1)<.6; t=cKDTree(h.P[:h.nb][m]); Wb=h.W[:h.nb][m]
    def f(P): d,i=t.query(P,k=24); q=np.exp(-((d-d[:,:1])/.022)**2); return (Wb[i]*(q/q.sum(1)[:,None])[:,:,None]).sum(1)
    return f

# ---------------------------------------------------------------- fisica dei tessuti
CUR=None
def relax(P,inv=False,drop=64,bend=14,W=None):
    """Porta dalla posa a T a braccia abbassate (e ritorno): le pieghe si formano dove servono in gioco."""
    h=CUR; h.nearw=h.nearw or near(h); W=h.nearw(P) if W is None else W; ix=BN.index; M=np.tile(np.eye(4),(len(BN),1,1))
    for sd,s in(('l',1),('r',-1)):
        def rot(c,ax,a): R=np.eye(4); R[:3,:3]=axrot(V3(*ax),math.radians(a)); R[:3,3]=np.array(c)-R[:3,:3]@np.array(c); return R
        U=rot((s*.192,1.441,-.065),(0,0,1),-s*drop); F=U@rot((s*.466,1.441,-.07),(0,1,0),-s*bend); M[ix('upperarm_'+sd)]=U; M[ix('lowerarm_'+sd)]=F; M[ix('hand_'+sd)]=F; M[ix('clavicle_'+sd)]=rot((s*.03,1.43,-.03),(0,0,1),-s*4)
    B_=np.einsum('nb,bij->nij',W/W.sum(1)[:,None],M); B_=np.linalg.inv(B_) if inv else B_; return np.einsum('nij,nj->ni',B_,np.concatenate([P,np.ones((len(P),1))],1))[:,:3],W
def settle(o,coll,frames=34,pin=None,grow=0.,**k):
    """Simula la stoffa sul corpo a braccia abbassate, poi la riporta in posa di bind."""
    P=pts(o); pw=pin(P) if pin else None; rb=k.pop('ribf',None); rw=rb(P) if rb else None; Q,W=relax(P); setpts(o,Q); C=[]
    for c in coll:
        c=copy(c); q=pts(c)+nrm(c)*grow; setpts(c,relax(q)[0]); C.append(c)
    drape(o,C,frames,pin=(lambda _:pw) if pin else None,rib=(lambda _:rw) if rb else None,**k); [bpy.data.objects.remove(c) for c in C]
    q=pts(o); bad=np.linalg.norm(q-Q,axis=1)>.25
    if bad.any(): print('  strappi riparati',int(bad.sum()),flush=True); q[bad]=Q[bad]
    q=relax(q,True,W=W)[0]; setpts(o,q); mod(o,'SMOOTH',iterations=2,factor=.4); bakemods(o); setpts(o,wrist(pts(o))); return o
def wrist(P,gap=.007):
    """Ogni sezione della manica torna attorno al braccio: la stoffa si appoggia, non lo attraversa."""
    q=np.array(ARM); P=P.copy()
    for sd in(1,-1):
        a=P[:,0]*sd; m=(a>.24)&(P[:,1]>1.15); xs=np.arange(.25,.76,.012); D=[]
        for x in xs:
            g=m&(np.abs(a-x)<.012); c=np.array([np.interp(min(x,.72),q[:,0],q[:,k]) for k in(2,3)]); r=float(np.interp(min(x,.72),q[:,0],q[:,4]))+gap
            if g.sum()<8: D.append((0,0)); continue
            k=P[g][:,1:]; ce=(k.max(0)+k.min(0))/2; hf=(k.max(0)-k.min(0)).min()/2; d=ce-c; n=np.linalg.norm(d)+1e-9; D.append(tuple(-d/n*max(0,n-max(.004,hf-r))))
        from scipy.ndimage import gaussian_filter1d
        D=gaussian_filter1d(np.array(D),1.5,axis=0); t=ss(.24,.32,a)*m; P[:,1]+=np.interp(a,xs,D[:,0])*t; P[:,2]+=np.interp(a,xs,D[:,1])*t
        ax=np.minimum(a,.72); cy,cz,r=[np.interp(ax,q[:,0],q[:,k]) for k in(2,3,4)]; dy,dz=P[:,1]-cy,P[:,2]-cz; n=np.hypot(dy,dz)+1e-9; f=np.where(m&(a<.73),np.maximum(1,(r+gap)/n),1); f=1+(f-1)*ss(.24,.30,a); P[:,1]=cy+dy*f; P[:,2]=cz+dz*f
    return P
def over(o,objs,y1,gap=.007,y0=0.):
    """Tiene l'orlo di o fuori dai capi sottostanti sotto la quota y1."""
    P=pts(o); m=(P[:,1]<y1)&(P[:,1]>y0)&(np.abs(P[:,0])<.34); i=np.nonzero(m)[0]; ys=np.linspace(P[i,1].min(),y1,14); an=np.linspace(-np.pi,np.pi,73); D=envelope(objs,ys,np.tile(an,(14,1))); from_=np.arctan2(P[i,0],P[i,2]+.01); r=np.hypot(P[i,0],P[i,2]+.01)
    from scipy.interpolate import RegularGridInterpolator
    d=RegularGridInterpolator((ys,an),D)(np.stack([P[i,1],from_],1))+gap; k=np.maximum(1,d/np.maximum(r,1e-6)); k=1+(k-1)*ss(y1,y1-.03,P[i,1]); P[i,0]*=k; P[i,2]=(P[i,2]+.01)*k-.01; setpts(o,P); return o
# ---------------------------------------------------------------- capelli
def lock(P,r,flat=.45,up=(0,0,1),n=8,roll=0.):
    """Ciocca: tubo affusolato e schiacciato."""
    P=np.asarray(P,float); k=len(P); t=np.linspace(0,1,k); return tube(P,r*np.maximum(.06,np.sin(np.pi*np.clip(t*.80+.2,0,1))**.75),n=n,flat=flat,up=up,smooth=max(8,k*3),roll=roll)
def strands(h,h2=None,s=(260,40,260),off=0.):
    a,b=lin(h),lin(h2 or h)*(1 if h2 else 1.7)
    return lambda P,N:mixc(np.tile(a,(len(P),1)),b,np.clip(.38+.9*nz(P,s,off)+.5*(N[:,1]-.2),0,1))
# ---------------------------------------------------------------- scarpe
def shoes(h='#a03028',sole='#e6e1d4',s=1.,kind='sneaker',lace='#efe9da'):
    def rr(z,w,yt,yb,n=18,e=2.4): a=np.linspace(0,2*np.pi,n,endpoint=False); k=lambda q:np.sign(q)*np.abs(q)**(2/e); return np.stack([.090+w*s*k(np.cos(a)),(yt+yb)/2+(yt-yb)/2*k(np.sin(a)),np.full(n,z*s)],1)
    zz=[(-.098,.020,.088,.03),(-.088,.036,.108,.012),(-.055,.039,.118,.010),(-.015,.038,.116,.010),(.025,.040,.098,.010),(.07,.046,.078,.010),(.115,.048,.066,.010),(.150,.043,.058,.012),(.172,.032,.050,.028),(.180,.014,.042,.03)]
    if kind=='dress': zz=[(a,b*(.94 if a>.1 else 1),c*(.94 if a>.05 else 1),d) for a,b,c,d in zz]+[(.196,.006,.036,.03)]
    up=sub(loft([rr(*q) for q in zz]),2); mk=[up]; nu=len(up.data.vertices)
    if kind=='sneaker':
        for i in range(4): z=.012+i*.019; y=.108-i*.0095; mk.append(tube([(.062,y-.008,z),(.09,y+.0035,z+.004),(.118,y-.008,z)],.0042,n=6,smooth=8))
        mk.append(tube([(.09,.113,.004),(.075,.122,.012),(.066,.108,.018),(.088,.112,.008),(.106,.123,.014),(.114,.107,.02)],.0035,n=6,smooth=16))
    n0=len(up.data.vertices); a=join(mk); th=.024 if kind=='sneaker' else .016; q=[(z*1.015,w*1.05+.0015,th+(.004 if z>.15 else 0),(.0 if kind=='sneaker' or z<-.03 or z>.03 else .006)+(.010 if z>.175 else 0)) for z,w,_,_ in zz if w>.012]; b=loft([rr(*k,e=5) for k in q]); b=sub(b,1)
    c=lin(h); lc=lin(lace); sl=lin(sole)
    def cu(P,N):
        C=np.tile(c,(len(P),1))*(1+.22*nz(P,22))[:,None]; X=np.abs(P[:,0])
        if kind=='sneaker': C=mixc(C,sl,ss(.136,.142,P[:,2])*.9); C[np.arange(len(P))%len(P)>=0]=C; i=np.arange(len(P)); m=len(P)//2; C[(i%m)>=n0]=lc
        return mixc(C,C*.4,ss(.05,.03,P[:,1])*.7)
    return [Piece(mirx(a),1100 if kind=='sneaker' else 700,cu,.75 if kind=='sneaker' else .28,bump=(500,.15) if kind=='sneaker' else None),Piece(mirx(b),360,fabric(sole,.35,14),.8)]

# ---------------------------------------------------------------- abiti
def crease_n(a,y,fa,fy,shear=0.,off=0.):
    """Pieghe irregolari attorno a un arto: creste strette, valli larghe, inclinate."""
    Q=np.stack([np.cos(a)*fa,(y+shear*np.cos(a+.6))*fy,np.sin(a)*fa],1); n=nz(Q,1.,off); return np.clip(1-3.2*np.abs(n),-.3,1)**3 if 0 else (np.maximum(0,1-3.0*np.abs(n))**1.6-.25)
def legfolds(P):
    a=np.arctan2(P[:,2]+.01,np.abs(P[:,0])-.089); y=P[:,1]; g=lambda c,w:np.exp(-((y-c)/w)**2); b=.55+.45*np.clip(-np.sin(a),-1,1); o=np.where(P[:,0]>0,0.,7.)
    k=np.where(P[:,0]>0,crease_n(a,y,1.1,17,.035,1.),crease_n(a,y,1.1,17,.03,8.)); l=np.where(P[:,0]>0,crease_n(a,y,1.0,26,.02,3.),crease_n(a,y,1.0,26,.025,12.)); v=crease_n(a,y,1.6,5,0.,5.)
    return .0075*k*g(.50,.085)*b+.0080*l*g(.115,.055)+.0055*crease_n(a,y,1.3,15,.05,6.)*g(.84,.06)+.0030*v+.0018*nz(P,14)
def trousers(h,coll,w=1.,off=.013,wear=.2,pat=None,y1=.062,wide=.97,frames=34,tris=1700,top=1.0,shrink=-.105,rough=.9,belly=0.):
    o=fuse([loft(torso(off,w,belly,y0=.80,y1=1.06)),mirx(leg(off*1.15,wide,y1=y1-.03))],.0092,4); cut(o,(0,y1,0),(0,-1,0)); cut(o,(0,top,0),(0,1,0))
    if frames: drape(o,[coll],frames,pin=lambda P:np.maximum(ss(top-.10,top-.02,P[:,1]),.80*ss(.13,.075,P[:,1])),shrink=shrink,bend=.3,tens=10,mass=.32)
    o=solid(o,.004,1.,1); mod(o,'SMOOTH',iterations=2,factor=.4); bakemods(o); displace(o,lambda P:.28*legfolds(P))
    def pt(P,N,C): C=pat(P,N,C) if pat else C; s=np.abs(np.abs(P[:,0])-.089-.066)<.0016; return mixc(C,C*.45,(s&(np.abs(P[:,2]+.01)<.03))*.8)
    return Piece(o,tris,fabric(h,wear,10,pt),rough,bump=(620,.22))
def neckhole(o,m=.010,ymin=1.43):
    """Scollo rotondo attorno al collo vero: le spalle restano coperte."""
    y,nx,f,b=TORSO[-1]; c=-.01+(f-b)/2; P=pts(o); k=np.hypot(P[:,0],P[:,2]-c)<nx+m; k&=P[:,1]>ymin; k|=(np.hypot(P[:,0],P[:,2]-c)<nx+.017)&(P[:,1]>1.474-.22*(P[:,2]-c))&(ymin>1.44); B_=bmesh.new(); B_.from_mesh(o.data); B_.verts.ensure_lookup_table(); bmesh.ops.delete(B_,geom=[B_.verts[i] for i in np.nonzero(k)[0]],context='VERTS'); B_.to_mesh(o.data); B_.free()
def outward(o):
    """Un guscio aperto deve guardare fuori, altrimenti il bake lo crede fodera."""
    P,N=pts(o),nrm(o); d=np.stack([P[:,0],0*P[:,0],P[:,2]+.01],1)
    if (N*d).sum(1).mean()<0: o.data.flip_normals()
    return o
def shirt(h,coll,w=1.,sleeve=.35,hem=.93,off=.013,belly=0.,r=1.,wear=.2,pat=None,frames=22,tris=2300,shrink=-.07,neck=1.462,rough=.88,arm_off=.010,bend=.35,vox=.0105,hole=(.010,1.43),sim=None,**k):
    """Maglia unica corpo+maniche, simulata sul manichino."""
    o=fuse([loft(torso(off,w,belly,y0=.86,**k)),mirx(arm(arm_off,r,x1=sleeve+.03,x0=.075))],vox,5); cut(o,(0,hem,0),(0,-1,0)); cut(o,(sleeve,1.44,0),(1,0,0)); cut(o,(-sleeve,1.44,0),(-1,0,0)); neckhole(o,*hole)
    if sim: sim(o)
    elif frames: drape(o,[coll],frames,pin=lambda P:np.maximum(ss(1.40,1.46,P[:,1])*(np.abs(P[:,0])<.17),np.maximum(ss(hem+.05,hem,P[:,1])*.85,ss(sleeve-.03,sleeve,np.abs(P[:,0])))),shrink=shrink,bend=bend,grav=.45)
    o=solid(o,.004,1.,1); mod(o,'SMOOTH',iterations=2,factor=.4); bakemods(o)
    return Piece(o,tris,fabric(h,wear,9,pat),rough,bump=(520,.22))
def collar(h,over=(),*a,**k): return _collar(over,h,*a,**k)
def _collar(over,h,r=.066,open=.35,hgt=.034,w=1.,drop=.03,y=1.487):
    """Colletto a risvolto con punte."""
    n=26; a=np.linspace(open,2*np.pi-open,n)+np.pi/2; f=np.exp(-((np.minimum(a-a[0],a[-1]-a))/.35)**2); R=[]
    for q,(dr,dy) in enumerate(((0,-.012),(.001,.010),(.002,.020),(.006,.022),(.011,.010),(.016,-.006),(.020,-.013))):
        dd=drop*f*(q>=4)*(q-3)/3; R.append(np.stack([(r*w+dr)*np.cos(a),y+dy*hgt/.034-dd-.010*np.sin(a),-.012+(r*w+dr)*np.sin(a)*1.05+dd*.42],1))
    o=loft(R,(0,0),closed=False); o=sub(o,1); o=surf(o,over,.004) if over else o; mod(o,'SMOOTH',iterations=2,factor=.4); bakemods(o); o=solid(o,.0022,0.,1); return Piece(o,420,fabric(h,.15,14),.85,w=lambda P:.5*w_body(P)+.5*w_bone('neck_01')(P),bump=(520,.2))
def surf(o,targets,off=.006):
    for t in targets: mod(o,'SHRINKWRAP',target=t,wrap_mode='OUTSIDE_SURFACE',wrap_method='PROJECT',use_project_z=False,use_negative_direction=True,use_positive_direction=True,offset=off) if 0 else mod(o,'SHRINKWRAP',target=t,wrap_mode='OUTSIDE',wrap_method='NEAREST_SURFACEPOINT',offset=off)
    return bakemods(o)
def envelope(objs,ys,A,zc=-.01,far=.7):
    """Distanza dall'asse della superficie piu' esterna, per quota e angolo."""
    from mathutils.bvhtree import BVHTree
    T=[BVHTree.FromObject(o,dep()) for o in objs]; D=np.zeros((len(ys),A.shape[1]))
    for i,y in enumerate(ys):
        for j,a in enumerate(A[i]):
            d=V3(math.sin(a),0,math.cos(a)); st=V3(0,y,zc)+d*far
            for t in T:
                h=t.ray_cast(Vector((st[0],-st[2],st[1])),Vector((-d[0],d[2],0)))[3]
                if h is not None: D[i,j]=max(D[i,j],far-h)
    return D
def apron(h,coll,over,torn=0.,w=1.,band='#4a2d18',bib=1.375,hem=.56,frames=26,pat=None,belly=0.,seed=0):
    """Grembiule: poggia sull'inviluppo di camicia e pantaloni, la gonna cade con pieghe libere."""
    from scipy.ndimage import gaussian_filter,maximum_filter
    ys=np.concatenate([np.linspace(bib,1.03,30),np.linspace(1.02,hem,44)]); n=64; hw=np.array([(.090+.085*max(0,min(1,(1.30-y)/.27))**1.2) if y>1.03 else .200+.03*(1.03-y)/.45 for y in ys]); A=np.linspace(-1,1,n)[None]*hw[:,None]/.185
    D=envelope(over,ys,A); D=gaussian_filter(maximum_filter(D,(5,7)),(2.5,3)); w0=int(np.argmin(np.abs(ys-1.03))); D+=.007; D[:]=np.maximum(D,gaussian_filter(envelope(over,ys,A),.8)+.005)
    for i in range(w0+1,len(ys)): D[i]=np.maximum(D[i],D[i-1]-.0009)          # la stoffa cade, non rientra sotto la pancia
    t=np.clip((1.03-ys)/.45,0,1)[:,None]; rs=np.random.RandomState(seed); ph=rs.rand(4)*6; D+=t**.8*(.012+.010*np.sin(A*7.5+ph[0]+t*1.2)+.006*np.sin(A*15+ph[1]-t*2)); D[w0-2:w0+3]-=.003
    Y=ys[:,None]+0*A; Z=-.01+D*np.cos(A); X=D*np.sin(A); o=loft([np.stack([X[i],Y[i],Z[i]],1) for i in range(len(ys))],(0,0),closed=False); fixn(o)
    if nrm(o)[:,2].mean()<0: o.data.flip_normals()
    if torn:
        P=pts(o); e=hem+torn*(.02+.10*np.abs(np.sin(P[:,0]*17+1.3))**2+.018*np.sin(P[:,0]*61)); b=bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.verts[i] for i in np.nonzero(P[:,1]<e)[0]],context='VERTS'); b.to_mesh(o.data); b.free()
    displace(o,lambda P:np.maximum(0,.0035*nz(P*V3(1,.6,1),13)+.0020*nz(P,30)+.0012)); o=solid(sub(o,1),.0035,1.,1); bd=lin(band)
    def pt(P,N,C):
        C=pat(P,N,C) if pat else C; q=(np.abs(P[:,1]-1.03)<.014)|(P[:,1]>bib-.013); C=mixc(C,bd,q*1.); s=(np.abs(P[:,0])<.092)&(P[:,1]<.945)&(P[:,1]>.80); ed=s&((np.abs(P[:,1]-.942)<.0022)|(np.abs(P[:,1]-.803)<.0022)|(np.abs(np.abs(P[:,0])-.0895)<.0022)|(np.abs(P[:,0])<.0016)); C=mixc(C,C*.55,ed*.9)
        if torn: C=mixc(C,lin('#3a2416'),torn*.6*ss(.05,.35,nz(P,8,4.)+.3*nz(P,40))*ss(1.35,.9,P[:,1])); C=mixc(C,lin('#4a1210'),torn*.75*ss(.20,.36,nz(P,13,9.)+.25*nz(P,45)))
        return C
    p=Piece(o,1500,fabric(h,.18+torn*.3,8,pt),.9,w=lambda P:np.where((P[:,1]>1.0)[:,None],w_body(P),w_skirt(P)),bump=(460,.28))
    p.front=lambda x,y:float(np.interp(x,X[int(np.argmin(np.abs(ys-y)))],Z[int(np.argmin(np.abs(ys-y)))])); m=n//2; e=int(np.argmin(np.abs(ys-(bib-.012)))); ex,ez=X[e,-6],Z[e,-6]
    sh=np.linspace(0,1,9); path=[(ex*(1-q)+.074*q,(bib-.010)*(1-q)+1.452*q) for q in sh]; B=envelope(over,[y for _,y in path],np.array([[math.atan2(x,.11)] for x,_ in path])); st=[(x,y,max(-.01+B[i,0]*math.cos(math.atan2(x,.11))+.007,ez*(1-sh[i])+.02*sh[i]) if i else ez) for i,(x,y) in enumerate(path)]; st=[(ex,bib-.004,ez+.002),(ex*.98,1.41,(ez+.055)/2+.012),(.076,1.455,.040),(.070,1.487,-.015),(.054,1.500,-.066),(0,1.488,-.098)]
    wa=np.linspace(A[w0,-1]-.05,np.pi,14); wd=gaussian_filter(envelope(over,[1.03],wa[None])[0],1.)+.009; bl=[(d*math.sin(a),1.03,-.01+d*math.cos(a)) for a,d in zip(wa,wd)]; zb=bl[-1][2]
    S=[mirx(tube(st,.0095,n=8,flat=.25,smooth=20)),mirx(tube(bl,.013,n=8,flat=.22,up=(0,1,0),smooth=20)),mirx(ell((.026,1.034,zb-.008),(.028,.016,.008),rot=(0,0,14))),mirx(tube([(.006,1.025,zb-.010),(.028,.97,zb-.020),(.034,.90,zb-.026)],.010,n=8,flat=.25,smooth=8))]
    S=[surf(q,over,.004) if i in(0,1) else q for i,q in enumerate(S)]
    return [p,Piece(join(S),620,fabric(band,.25,12),.9)]
def badge(x=.10,y=1.30,z=.135,name=1,rot=(-8,18,0)):
    o=rbox((x,y,z),(.030,.018,.0022),.002,rot); r,wh,bk=lin('#c4261d'),lin('#fbf8ef'),lin('#26221f')
    def c(P,N): Q=(P-V3(x,y,z))@euler(rot); C=np.tile(wh,(len(P),1)); C=mixc(C,r,Q[:,1]>.0065); return mixc(C,bk,(np.abs(Q[:,1]+.0055)<.0032)&(np.abs(Q[:,0])<.022)&(np.sin(Q[:,0]*900)>-.5))
    sub(o,3); return Piece(o,44,c,.3,bump=None,dens=1.6)
def prof(y,w=1.,off=0.,belly=0.,flare=0.,chest=0.):
    """Semiassi (x, fronte, dietro) del busto vestito all'altezza y."""
    T=np.array(TORSO); yy=np.maximum(y,.90); rx,f,b=[np.interp(yy,T[:,0],T[:,i]) for i in(1,2,3)]; q=belly*np.exp(-((y-1.06)/np.where(y>1.06,.14,.30))**2); d=np.maximum(0,1.02-y)*flare
    return rx*w+off+q*.55+d,f*w+off+q*1.35+d*.9+chest*np.exp(-((y-1.33)/.09)**2),b*w+off+q*.1+d*.9
def panel(edge,y0,y1,off,w=1.,belly=0.,n=52,rows=26,flare=0.,chest=0.):
    """Giacca/cardigan: guscio aperto davanti; edge(y) = semi-apertura in metri."""
    R=[]; k=lambda v:np.sign(v)*np.abs(v)**(2/2.25)
    for y in [1.492,1.484,1.476]+list(np.linspace(min(y1,1.468),y0,rows)):
        X,F,K=prof(y,w,off,belly,flare,chest); a0=math.asin(min(.98,max(edge(y),.002)/X)); a=np.linspace(np.pi/2+a0,np.pi/2+2*np.pi-a0,n); R.append(np.stack([X*k(np.cos(a)),np.full(n,y),-.01+np.where(np.sin(a)>0,F,K)*k(np.sin(a))],1))
    return outward(loft(R,(0,0),closed=False))
def lapel(ed,y0,y1,wd,h,**k):
    """Revers: striscia che segue il bordo della giacca, larga in alto e nulla al bottone."""
    R=[]
    for t in np.linspace(0,1,18):
        q=y1-t*(y1-y0); e=ed(q); w_=wd*np.clip((1-t)*1.5,0,1)**.7*(1-.35*ss(.82,1.,1-t)); X,F,_=prof(q,**k); x=e+np.linspace(-.003,max(w_,.004),9); R.append(np.stack([x,np.full(9,q)+np.linspace(0,.010,9)*(1-t),-.01+F*np.sqrt(np.maximum(.02,1-(x/X)**2.25))+.006+.006*np.sin(np.linspace(0,np.pi,9))*(1-t)],1))
    return mirx(solid(sub(loft(R,(0,0),closed=False),2),.005,0.,1))
def sleeves(off,r=1.,x1=.70,cuff=0.,folds=1.,x0=.115):
    o=sub(arm(off,r,x1=x1,x0=x0),2); cut(o,(x1-.002,1.44,0),(1,0,0))
    def f(P):
        x=P[:,0]; a=np.arctan2(P[:,2]+.066,P[:,1]-1.441); q=np.where(P[:,0]>0,1.,1.); c=lambda f,sh,o:crease_n(a,x,1.0,f,sh,o); g=lambda c0,w:np.exp(-((x-c0)/w)**2); return folds*(.0070*c(20,.03,2.)*g(.455,.075)*(.6+.4*np.sin(a))+.0060*c(26,.02,4.)*g(x1-.05,.05)+.0065*c(15,.05,9.)*g(.225,.06)+.0025*c(7,.02,6.)+.0016*nz(P,18))
    displace(o,lambda P:f(P)*(.3 if CUR is not None else 1)); settle(o,[SK()],30,pin=lambda P:np.maximum(ss(.215,.165,P[:,0]),.6*ss(x1-.03,x1-.01,P[:,0])),shrink=-.10,bend=.8,tens=11,mass=.4); return mirx(o)

def SK():
    """Collisore del corpo in uso (uno solo per personaggio)."""
    if getattr(CUR,'sk',None) is None: CUR.sk=body(CUR)
    return CUR.sk
def fall(o,grow=.012,y=1.40,frames=40,front=.0,shrink=-.05,bend=1.2,mass=.5,hold=None):
    """Giacche, cappotti e mantelli: appesi alle spalle, il resto cade."""
    return settle(o,[SK()],frames,grow=grow,pin=lambda P:np.maximum(ss(y-.05,y+.03,P[:,1]),hold(P) if hold else 0),shrink=shrink,bend=bend,tens=13,mass=mass)
def placket(y0,y1,off,h,wd=.022,flare=0.):
    """Abbottonatura che chiude il davanti di cappotti e cardigan."""
    R=[]
    for y in np.linspace(y1,y0,40): X,F,_=prof(y,1.,off,0,flare); x=np.linspace(-wd,wd,7); R.append(np.stack([x,np.full(7,y),-.01+F*np.sqrt(1-(np.abs(x)/X)**2.25)+.0015],1))
    return Piece(solid(sub(loft(R,(0,0),closed=False),1),.003,1.,0),160,h,.92)

# ---------------------------------------------------------------- divisa ETERNA
def tree(*objs):
    from mathutils.bvhtree import BVHTree
    return [BVHTree.FromObject(o,dep()) for o in objs]
def patch(T,c,d,w,h,off=.0012,thick=0.,n=24,round_=.12,rot=0.):
    """Toppa: griglia proiettata lungo d sulla superficie, con eventuale spessore bombato."""
    d=np.asarray(d,float); d/=np.linalg.norm(d); rt=np.cross((0,1,0),-d); rt/=np.linalg.norm(rt); up=np.cross(-d,rt); u=np.linspace(-1,1,n); R=[]
    for b in u:
        row=[]
        for a in u:
            k=max(0,abs(a)+abs(b)-(2-round_))/2; q=np.asarray(c,float)+rt*(a-np.sign(a)*k)*w+up*(b-np.sign(b)*k)*h-d*.3; best=None
            for t in T:
                g=t.ray_cast(Vector((q[0],-q[2],q[1])),Vector((d[0],-d[2],d[1])),.6)[3]
                if g is not None and(best is None or g<best): best=g
            row.append((q,.3 if best is None else best,1-max(abs(a),abs(b))**8))
        R.append(row)
    from scipy.ndimage import gaussian_filter
    D0=np.array([[x[1] for x in r_] for r_ in R]); ms=D0>=.299; md_=np.median(D0[~ms]) if (~ms).any() else .3; D0=np.where(ms,md_+.012,np.minimum(D0,md_+.030)); G_=gaussian_filter(D0,.8); rows=[np.stack([x[0]+d*(G_[i,j]-off-thick*x[2]) for j,x in enumerate(r_)]) for i,r_ in enumerate(R)]; o=loft(rows,(0,0),closed=False)
    if (nrm(o)@d).mean()>0: o.data.flip_normals()
    return o,(rt,up)
import functools
@functools.lru_cache(None)
def logo_mask():
    """Marchio ETERNA: carrello-infinito e scritta."""
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('L',(1024,1024),0); g=ImageDraw.Draw(im); t=np.linspace(0,2*np.pi,400); x=512+330*np.cos(t)/(1+np.sin(t)**2); y=430+400*np.sin(t)*np.cos(t)/(1+np.sin(t)**2)
    for a,b in zip(x,y): g.ellipse((a-36,b-36,a+36,b+36),fill=255)
    f=next((q for q in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(q)),None); fo=ImageFont.truetype(f,190) if f else ImageFont.load_default(190); w=g.textlength('ETERNA',font=fo); g.text((512-w/2,640),'ETERNA',font=fo,fill=255); return np.asarray(im)/255.
def logo(T,c,d,s,col):
    o,(rt,up)=patch(T,c,d,s,s,n=90,round_=.0,off=.0025); M=logo_mask(); c0=np.asarray(c,float)
    def f(P,N): Q=P-c0; u=np.clip((Q@rt/s*.5+.5)*1023,0,1023).astype(int); v=np.clip((.5-Q@up/s*.5)*1023,0,1023).astype(int); return mixc(col(P,N),lin('#ece9e2'),M[v,u])
    lo=patch(T,c,d,s,s,n=9,round_=.0,off=.0025)[0]; q=Piece(o,130,f,.9,lo=lo,dens=2.4,bump=(620,.2)); q.noao=True; return q
RED='#8c1a1b'
def sweatshirt(h,coll,wear=.15,pat=None,frames=0,under=(),col=RED,seam=True):
    """Felpa girocollo: polsi, orlo e collo a costine, logo piccolo su petto sinistro e schiena."""
    H_=.905; CU=.655
    def pt(P,N,C):
        am=(np.abs(P[:,0])>.24); cu=np.abs(P[:,0])>CU; he=(P[:,1]<H_+.045)&~am; a=np.where(am,np.arctan2(P[:,2]+.066,P[:,1]-1.44)*30,np.arctan2(P[:,2]+.01,P[:,0])*75); C=C*(1-.30*((np.sin(a)>.2)&(cu|he)))[:,None]
        C=mixc(C,C*.55,((np.abs(np.abs(P[:,0])-CU)<.0022)|(~am&(np.abs(P[:,1]-H_-.046)<.0022)))*.8); return pat(P,N,C) if pat else C
    p=shirt(col,coll,sleeve=.692,hem=H_,off=.020,arm_off=.017,frames=frames,tris=3000,shrink=-.09,wear=wear,pat=pt,hole=(.002,1.450),vox=.0088,sim=lambda o:settle(o,[coll],38,pin=lambda P:np.maximum(np.maximum(ss(1.425,1.455,P[:,1])*(np.abs(P[:,0])<.125),.8*ss(CU+.012,CU+.03,np.abs(P[:,0]))),.30*ss(H_+.03,H_+.01,P[:,1])*(np.abs(P[:,0])<.3)),shrink=-.115,bend=.35,tens=9,mass=.34,ribf=lambda P:np.maximum(ss(CU-.004,CU+.006,np.abs(P[:,0])),ss(H_+.055,H_+.040,P[:,1])*(np.abs(P[:,0])<.3)),rmax=.06))
    def fit(P):                                  # le costine stringono, la stoffa sopra sborsa
        x=np.abs(P[:,0]); am=ss(.17,.24,x); a=np.arctan2(P[:,2]+.066,P[:,1]-1.441); b=np.arctan2(P[:,2]+.01,P[:,0]); g=lambda v,c,w:np.exp(-((v-c)/w)**2); o_=np.where(P[:,0]>0,0.,20.)
        ca=lambda f,sh,o:np.where(P[:,0]>0,crease_n(a,x,1.0,f,sh,o),crease_n(a,x,1.0,f,sh,o+20)); y=P[:,1]
        F_=0*x+.0013*ca(30,.02,8.)*am
        return F_+.0010*nz(P,30)-.0022*(np.abs(P[:,0])>CU)+.0020*np.exp(-((np.abs(P[:,0])-CU+.028)/.018)**2)-.0022*((P[:,1]<H_+.045)&(np.abs(P[:,0])<.24))+.0020*np.exp(-((P[:,1]-H_-.072)/.020)**2)*(np.abs(P[:,0])<.24)
    over(p.hi,under,1.02,.008) if under else None; displace(p.hi,fit); p=Piece(p.hi,3000,p.color,p.rough,w=p.w,bump=p.bump)
    y,nx,f,b=TORSO[-1]; c0=-.01+(f-b)/2; R=[]
    for q in np.linspace(0,2*np.pi,9): R.append(ring(0,nx+.011+.009*np.cos(q),nx+.012+.009*np.cos(q),nx+.012+.009*np.cos(q),z0=c0,n=48)+V3(0,1,0)*(1.478+.017*np.sin(q)-.005*np.cos(q)))
    k=loft(R,(0,0)); P=pts(k); P[:,1]-=.22*(P[:,2]-c0); setpts(k,P); fixn(k); fb=fabric(col,wear,9); rib=Piece(sub(k,1),420,lambda P,N:fb(P,N)*(1-.28*(np.sin(np.arctan2(P[:,2]-c0,P[:,0])*60)>.2))[:,None],.9,bump=(620,.2))
    T=tree(p.hi); cf=fabric(col,wear,9,pat)
    p.tree=T; return [p,rib,logo(T,(.078,1.315,0),(0,0,-1),.034,cf),logo(T,(0,1.300,0),(0,0,1),.052,cf)]
def workpants(h,coll,wear=.3,**k):
    """Pantaloni da lavoro: tasconi laterali con patta, rinforzi alle ginocchia, cuciture a contrasto."""
    p=trousers(h,coll,wear=wear,wide=1.04,top=.965,off=.009,**k); T=tree(p.hi); f=fabric(h,wear,10); dk=fabric(h,wear,10,lambda P,N,C:C*.62); L=[]
    for s in(1,-1):
        d=(-s,0,-.25); c=(s*.10,.655,.0); L+=[(patch(T,c,d,.052,.075,.001,.009)[0],f),(patch(T,(s*.10,.722,.0),d,.055,.020,.010,.005)[0],dk),(patch(T,(s*float(np.interp(.505,np.array(LEG)[::-1,0],np.array(LEG)[::-1,1])),.505,.0),(0,0,-1),.040,.085,.001,.003)[0],dk)]
    out=[p]
    for g in(f,dk): o=join([q for q,z in L if z is g]); out.append(Piece(o,420,g,.9,bump=(560,.3)))
    return out
def safety(h='#17181a',acc='#202225'):
    """Scarpe antinfortunistiche: puntale bombato, collarino imbottito, suola carrarmato."""
    P=shoes(h,'#0f1011',1.12,'sneaker',lace='#0c0c0d'); u,so=P; base=u.color; n=len(u.hi.data.vertices)
    push(u.hi,(.10,.045,.130),(.06,.035,.050),(0,.010,.004),True) if 0 else None
    def cu(Q,N):
        C=base(Q,N); X=np.abs(Q[:,0]); toe=ss(.118,.124,Q[:,2]); C=mixc(C,np.tile(lin('#17181a'),(len(Q),1)),toe); sd=(np.abs(X-.101)>.036)&(Q[:,2]>-.06)&(Q[:,2]<.075)&(np.abs(Q[:,1]-.058-.25*(Q[:,2]-.01))<.0055); C=mixc(C,lin(acc),sd*1.); return mixc(C,C*.5,(np.abs(Q[:,2]-.121)<.0025)*1.)
    u.color=cu; displace(u.hi,lambda Q:.0055*np.exp(-((Q[:,2]-.165)/.045)**2)*(Q[:,1]>.03)+.004*np.exp(-((Q[:,1]-.112)/.008)**2)*(Q[:,2]<.0)); sub(so.hi,2); displace(so.hi,lambda Q:.0035*(np.sin(Q[:,2]*330)>0)*(Q[:,1]<.017)); return P

# ---------------------------------------------------------------- accessori narrativi
def painter(P,UV,img,base):
    """Colora i vertici leggendo un'immagine tramite i parametri (u,v) della striscia originale."""
    from scipy.spatial import cKDTree
    t=cKDTree(P); H,W_=img.shape[:2]
    def uvf(Q): d,i=t.query(Q,k=3); w=1/(d+1e-6)**2; w/=w.sum(1)[:,None]; return np.clip((UV[i]*w[:,:,None]).sum(1),.002,.998)
    def f(Q,N): q=uvf(Q); return img[(q[:,1]*(H-1)).astype(int),(q[:,0]*(W_-1)).astype(int)]
    f.print=(img,uvf)
    return f
def textimg(w,h,bg,items):
    """items: (testo, x, y, corpo, colore[, ancora]). Colori lineari in uscita."""
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(w,h),bg); g=ImageDraw.Draw(im)
    for q in items:
        if q[0]=='#rect': g.rectangle(q[1:5],fill=q[5]); continue
        t,x,y,s,c=q[:5]; g.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s),fill=c,anchor=q[5] if len(q)>5 else 'mm')
    return (np.asarray(im,float)/255)**2.2
def hugbase(off=0.): return outward(loft(torso(off,y0=.80,n=40),(0,0)))
def ribbon(objs,path,w,off=.004,n=70,m=5,thick=.0016,wob=0.,ends=False):
    """Nastro aderente: path(t)->(angolo, quota). Ritorna mesh, punti e parametri per la stampa."""
    t=np.linspace(0,1,n); C=np.array([path(q) for q in t]); D=envelope(objs,C[:,1],C[:,:1])[:,0]; D=np.where(D<.02,np.median(D),D); D=np.minimum(D,np.array([prof(max(q,.90))[0] for q in C[:,1]])+.055); k=np.arange(n)
    from scipy.ndimage import gaussian_filter1d
    D=gaussian_filter1d(D,1.5); T3=np.stack([D*np.sin(C[:,0]),C[:,1],-.01+D*np.cos(C[:,0])],1); tg=np.gradient(T3,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; ou=np.stack([np.sin(C[:,0]),0*k,np.cos(C[:,0])],1); sd=np.cross(ou,tg); sd/=np.linalg.norm(sd,axis=1)[:,None]; R=[];U=[]
    for i in range(n):
        row=[]
        for j,b in enumerate(np.linspace(-1,1,m)):
            q=T3[i]+sd[i]*b*w/2; a=math.atan2(q[0],q[2]+.01); d=envelope(objs,[q[1]],np.array([[a]]))[0,0]; d=max(d,.0) or D[i]; d=d if abs(d-D[i])<.03 else D[i]; row.append((math.sin(a)*(d+off),q[1],-.01+math.cos(a)*(d+off))); U.append((t[i],(b+1)/2))
        R.append(np.array(row))
    if wob: rs=np.random.RandomState(1); R=[r_+ou[i]*wob*abs(math.sin(i*.55)) for i,r_ in enumerate(R)]
    P=np.concatenate(R); o=loft(R,(0,0),closed=False); ouP=np.repeat(ou,m,0)
    if (nrm(o)*ouP).sum()<0: o.data.flip_normals()
    return solid(sub(o,1),thick,1.,0),P,np.array(U)
def w_cape(P):
    """Mantelli: seguono la schiena, mai le braccia."""
    Q=P.copy(); Q[:,0]*=.3; return w_body(Q)
def stickers(T,L,r=.011,cols=('#c8a12c','#a8231f','#d8d2c0','#2f6b4f'),seed=0,off=.0016):
    """Bollini fedelta' appiccicati ovunque. L: (x, y, segno di z)."""
    from scipy.spatial import cKDTree
    A=[];B_=[];C=[];rs=np.random.RandomState(seed)
    for x,y,sg in L:
        k=r*rs.uniform(.85,1.2); a=patch(T,(x,y,0),(0,0,-sg),k,k,off,n=13,round_=.62)[0]; b=patch(T,(x,y,0),(0,0,-sg),k,k,off,n=3,round_=.62)[0]; A.append(a); B_.append(b); C.append((pts(a).mean(0),k,lin(cols[rs.randint(len(cols))])))
    t=cKDTree([c[0] for c in C]); 
    def f(P,N): d,i=t.query(P); k=np.array([c[1] for c in C])[i]; col=np.array([c[2] for c in C])[i]; return mixc(mixc(col,lin('#efe8d6'),(np.abs(d/k-.78)<.09)*1.),lin('#efe8d6'),(d/k<.26)*1.)
    p=Piece(join(A),len(L)*8,f,.45,lo=join(B_),dens=1.5,bump=None); p.noao=True; return p
def cord(P,r=.0022,h='#2a2420',tris=120,rough=.7,metal=0.): return Piece(tube(P,r,n=6,smooth=max(12,len(P)*4)),tris,flat(h),rough,metal=metal,bump=None)
def front(T,x,y,off=.004,sg=1):
    b=None
    for t in T:
        g=t.ray_cast(Vector((x,-sg*.6,y)),Vector((0,sg,0)),.8)[0]
        if g is not None: z=-g[1]; b=z if b is None else (max(b,z) if sg>0 else min(b,z))
    return (0. if b is None else b)+sg*off
def gloves(h,col='#6b6a62',palm='#24262a',cut_=.735):
    """Guanti da lavoro: la mano vera, ingrossata, con palmo gommato e polsino."""
    p=h.part(lambda P,W:(np.abs(P[:,0])>cut_)&(P[:,1]>1.2),lev=2,lo_tris=1700,dens=1.15,rough=.85,bump=(900,.25)); p.image=None; displace(p.hi,lambda P:.0030+.0010*nz(P,60)); displace(p.lo,lambda P:.0030+0*P[:,0])
    a,b=lin(col),lin(palm); p.color=lambda P,N:mixc(mixc(np.tile(a,(len(P),1))*(1+.30*nz(P,45))[:,None],b,ss(-.05,-.35,N[:,1])),a*.4,.5*ss(.1,.4,nz(P,30,3.)))
    q=np.array(ARM); c=[float(np.interp(.72,q[:,0],q[:,k])) for k in(2,3,4)]; cf=mirx(tube([(.672,c[0],c[1]),(.722,c[0],c[1]),(.742,c[0],c[1]),(.760,c[0],c[1])],[c[2]+.004,c[2]+.010,c[2]+.009,c[2]+.013],n=20,smooth=8)); return [p,Piece(cf,260,lambda P,N:mixc(np.tile(a,(len(P),1)),lin('#8c1a1b'),(np.abs(np.abs(P[:,0])-.728)<.004)*1.)*(1-.25*(np.sin(np.abs(P[:,0])*900)>.3))[:,None],.9)]
def kneepads(T,h='#17181b'):
    x=float(np.interp(.505,np.array(LEG)[::-1,0],np.array(LEG)[::-1,1])); L=[];S=[]
    for s in(1,-1): L.append(patch(T,(s*x,.505,0),(0,0,-1),.052,.078,.002,.020,n=20,round_=.5)[0]); S+=[tube([(s*x+.088*math.cos(a),yy,-.012+.092*math.sin(a)) for a in np.linspace(0,2*np.pi,19)],.007,n=6,flat=.3,up=(0,1,0)) for yy in(.468,.545)]
    o=join(L); displace(o,lambda P:.0025*(np.abs(np.sin(P[:,1]*120))>.35)); return [Piece(o,300,fabric(h,.3,20),.55,bump=(200,.2)),Piece(join(S),420,flat('#1d1e20'),.8,bump=None)]
def lumbar(objs,y=1.02,h='#1c1d20'):
    """Fascia lombare da magazziniere, con bretelle elastiche e velcro."""
    o,P,U=ribbon(objs,lambda t:(-np.pi+.02+t*(2*np.pi-.04),y+0*t),.115,.006,n=64,m=7,thick=.005); c=lin(h)
    def f(Q,N): return mixc(np.tile(c,(len(Q),1))*(1-.35*(np.sin(np.arctan2(Q[:,0],Q[:,2]+.01)*90)>.2))[:,None],lin('#8c1a1b'),((np.abs(np.abs(Q[:,1]-y)-.047)<.004)|((np.abs(Q[:,0])<.045)&(Q[:,2]>0)&(np.abs(Q[:,1]-y)<.006)))*1.)
    return Piece(o,520,f,.85,bump=(700,.25))
