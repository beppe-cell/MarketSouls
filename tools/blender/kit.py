"""Attrezzi di modellazione per Blender headless (modulo bpy).

Si modella in coordinate gioco (Y alto, +Z fronte); la conversione in quelle di
Blender avviene solo alla creazione della mesh. Ogni pezzo ha una versione densa
(scolpita, simulata) e una leggera: Cycles cuoce colore, normali e AO sulla leggera.
"""
import sys, os, io, math
import bpy, bmesh
import numpy as np
from mathutils import Vector, noise as mnoise
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from glb import BN, ROOT, write
V3=lambda *a:np.array(a,float)
B=lambda P:np.stack([P[...,0],-P[...,2],P[...,1]],-1)      # gioco -> Blender
G=lambda P:np.stack([P[...,0],P[...,2],-P[...,1]],-1)      # Blender -> gioco
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def lin(h): h=h.lstrip('#'); return V3(*[int(h[i:i+2],16)/255 for i in(0,2,4)])**2.2
def reset():
    global GOLA,LARGO; GOLA,LARGO=None,0.
    bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- mesh di base
def obj(v,f,name='o'):
    m=bpy.data.meshes.new(name); m.from_pydata(B(np.asarray(v,float)).tolist(),[],[list(map(int,q)) for q in f]); m.validate(); m.update()
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
def dep(): return bpy.context.evaluated_depsgraph_get()
def bakemods(o):
    m=bpy.data.meshes.new_from_object(o.evaluated_get(dep())); o.modifiers.clear(); old=o.data; o.data=m; bpy.data.meshes.remove(old); return o
def mod(o,t,**k):
    m=o.modifiers.new(t,t)
    for a,b in k.items(): setattr(m,a,b)
    return m
def sub(o,n=2): mod(o,'SUBSURF',levels=n,render_levels=n); return bakemods(o)
def pts(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return G(a.reshape(-1,3).astype(float))
def setpts(o,P): o.data.vertices.foreach_set('co',B(P).astype(np.float32).ravel()); o.data.update()
def nrm(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertex_normals.foreach_get('vector',a); return G(a.reshape(-1,3).astype(float))
def loft(R,cap=(1,1),closed=True,name='loft'):
    """Pelle a quad fra anelli con lo stesso numero di punti."""
    R=[np.asarray(r,float) for r in R]; n=len(R[0]); v=list(np.concatenate(R)); f=[]; m=n if closed else n-1
    for i in range(len(R)-1):
        for j in range(m): a,b=i*n+j,i*n+(j+1)%n; f.append((a,b,b+n,a+n))
    for e,r,c in((0,R[0],cap[0]),(1,R[-1],cap[1])):
        if not c or not closed: continue
        o=(len(R)-1)*n if e else 0; k=len(v); v.append(r.mean(0))
        for j in range(n): q=(o+j,o+(j+1)%n,k); f.append(q if e else q[::-1])
    o=obj(v,f,name); fixn(o); return o
def fixn(o):
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
def ring(y,rx,zf,zb,z0=-.01,n=20,e=2.,x0=0.,a0=0.):
    """Anello orizzontale: larghezza rx, profondita' frontale zf e posteriore zb, esponente e (2=ellisse, 3=squadrato)."""
    a=np.linspace(0,2*np.pi,n,endpoint=False)+a0; c,s=np.cos(a),np.sin(a); k=lambda q:np.sign(q)*np.abs(q)**(2/e)
    return np.stack([x0+rx*k(c),np.full(n,y),z0+np.where(s>0,zf,zb)*k(s)],1)
def tube(P,r,n=10,flat=1.,up=(0,0,1),cap=(1,1),roll=0.,smooth=0):
    """Tubo lungo una polilinea, raggio variabile, sezione schiacciabile (flat) e torcibile (roll)."""
    P=np.asarray(P,float); r=np.broadcast_to(np.asarray(r,float),(len(P),)).copy()
    if smooth:
        t=np.linspace(0,1,len(P)); T=np.linspace(0,1,smooth); from scipy.interpolate import PchipInterpolator as I; P=I(t,P)(T); r=I(t,r)(T)
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; u=V3(*up); R=[]; a=np.linspace(0,2*np.pi,n,endpoint=False)
    u=u-T[0]*(u@T[0])
    if np.linalg.norm(u)<1e-3: u=V3(1,0,0)-T[0]*T[0][0]
    for i in range(len(P)):
        u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u); w=np.cross(T[i],u); q=roll*i/max(1,len(P)-1); f=flat if np.isscalar(flat) else flat[min(i,len(flat)-1)]
        R.append(P[i]+r[i]*(np.cos(a+q)[:,None]*w+np.sin(a+q)[:,None]*u*f))
    return loft(R,cap)
def ell(c,r,rot=(0,0,0),lev=3):
    bpy.ops.mesh.primitive_cube_add(size=2); o=bpy.context.object; o=sub(o,lev); P=pts(o); P/=np.linalg.norm(P,axis=1)[:,None]; setpts(o,(P*np.asarray(r,float))@euler(rot).T+np.asarray(c,float)); return o
def euler(d):
    x,y,z=np.radians(d); cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def rbox(c,h,bev=.005,rot=(0,0,0),seg=3):
    bpy.ops.mesh.primitive_cube_add(size=2); o=bpy.context.object; setpts(o,pts(o)*np.asarray(h,float)); mod(o,'BEVEL',width=bev,segments=seg,limit_method='NONE'); bakemods(o); setpts(o,pts(o)@euler(rot).T+np.asarray(c,float)); return o
def join(L):
    L=[o for o in L if o]; bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    return L[0]
def copy(o): c=o.copy(); c.data=o.data.copy(); bpy.context.scene.collection.objects.link(c); return c
def mirx(o):
    """Copia speculare unita all'originale."""
    c=copy(o); setpts(c,pts(c)*V3(-1,1,1)); c.data.flip_normals(); return join([o,c])
def fuse(L,vox=.002,smooth=8,keep=0):
    """Fonde solidi in un'unica superficie continua (voxel remesh + smussatura)."""
    o=join(L); mod(o,'REMESH',mode='VOXEL',voxel_size=vox); bakemods(o)
    if smooth: mod(o,'CORRECTIVE_SMOOTH' if keep else 'SMOOTH',iterations=smooth,factor=.5); bakemods(o)
    return o
def cut(o,co,no,raggio=0.):
    """Taglia via la parte dal lato della normale no. raggio: solo il pezzo che contiene co, non cio' che il piano incontra altrove (il polso corto non deve affettare i fianchi)."""
    b=bmesh.new(); b.from_mesh(o.data)
    if raggio:
        c=B(V3(*co)); c=Vector((float(c[0]),float(c[1]),float(c[2]))); n_=B(V3(*no)); n_=Vector((float(n_[0]),float(n_[1]),float(n_[2]))).normalized(); lato=1 if c.x>0 else -1; g=[]
        for f in b.faces:
            m=f.calc_center_median()-c; t=m.dot(n_)
            if t>-.02 and (m-n_*t).length<raggio and (f.calc_center_median().x*lato>.26): g.append(f)
        v={x for f in g for x in f.verts}; e={x for f in g for x in f.edges}; geom=list(v)+list(e)+g
    else: geom=b.verts[:]+b.edges[:]+b.faces[:]
    bmesh.ops.bisect_plane(b,geom=geom,plane_co=B(V3(*co)),plane_no=B(V3(*no)),clear_outer=True); b.to_mesh(o.data); b.free(); o.data.update(); return o
def solid(o,t=.004,offset=1.,lev=1):
    L=[bpy.data.materials.get(n) or bpy.data.materials.new(n) for n in('FUORI','FODERA')]   # la fodera si riconosce dal materiale
    o.data.materials.clear(); [o.data.materials.append(m) for m in L]; mod(o,'SOLIDIFY',thickness=t,offset=offset,use_even_offset=False,material_offset=1,material_offset_rim=0)
    if lev: mod(o,'SUBSURF',levels=lev,render_levels=lev)
    return bakemods(o)

# ---------------------------------------------------------------- pennelli
def seg_dist(P,L):
    L=np.asarray(L,float); d=np.full(len(P),9.); 
    for a,b in zip(L[:-1],L[1:]): ab=b-a; t=np.clip((P-a)@ab/(ab@ab+1e-12),0,1); d=np.minimum(d,np.linalg.norm(P-a-t[:,None]*ab,axis=1))
    return d
def crease(o,L,w,depth,sym=True):
    """Solco (depth>0) o cresta (depth<0) lungo una polilinea."""
    P=pts(o); Q=P*V3(1,1,1); 
    if sym: Q=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1)
    d=seg_dist(Q,L); setpts(o,P-nrm(o)*(depth*np.exp(-(d/w)**2))[:,None])
def push(o,c,r,d,sym=True):
    """Sposta con attenuazione gaussiana ellissoidale attorno a c di un vettore d."""
    P=pts(o); Q=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1) if sym else P; g=np.exp(-(((Q-np.asarray(c,float))/np.asarray(r,float))**2).sum(1))[:,None]*np.asarray(d,float)
    if sym: g[:,0]*=np.sign(P[:,0])
    setpts(o,P+g)
def displace(o,fn): P=pts(o); setpts(o,P+nrm(o)*np.asarray(fn(P))[:,None])
def nz(P,s,off=0.): s=np.broadcast_to(np.asarray(s,float),(3,)); return np.array([mnoise.noise(Vector(q)) for q in (P*s+off)])

# ---------------------------------------------------------------- tessuti
def drape(o,coll,frames=26,pin=None,shrink=-.05,bend=.6,tens=12.,grav=1.,dist=.004,self=False,mass=.25,rib=None,rmax=.10):
    """Simulazione cloth: shrink negativo = stoffa in eccesso, quindi pieghe."""
    import hashlib,tempfile                     # stessa stoffa sullo stesso corpo: riusa la simulazione
    H=hashlib.sha1(); [H.update(np.round(q,4).astype(np.float32).tobytes()) for q in [pts(o)]+[pts(c) for c in coll]+([pin(pts(o))] if pin else [])+([rib(pts(o))] if rib else [])]; H.update(repr((frames,shrink,bend,tens,grav,dist,self,mass)).encode()); cf=os.path.join(os.environ.get('CLOTH_CACHE',tempfile.gettempdir()),'cloth_'+H.hexdigest()+'.npy')
    if os.path.exists(cf): setpts(o,np.load(cf)); return o
    sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=frames+1; sc.gravity=(0,0,-9.81*grav); sc.frame_set(1); cm=[]
    for c in coll:
        m=c.modifiers.new('C','COLLISION'); c.collision.thickness_outer=dist; c.collision.cloth_friction=8; cm.append((c,m))
    if pin is not None:
        g=o.vertex_groups.new(name='pin'); w=np.clip(pin(pts(o)),0,1)
        for i in np.nonzero(w>.01)[0]: g.add([int(i)],float(w[i]),'REPLACE')
    if rib is not None:                          # costine elastiche: qui la stoffa si restringe
        g=o.vertex_groups.new(name='rib'); w=np.clip(rib(pts(o)),0,1)
        for i in np.nonzero(w>.01)[0]: g.add([int(i)],float(w[i]),'REPLACE')
    m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=8; s.mass=mass; s.tension_stiffness=tens; s.compression_stiffness=tens; s.shear_stiffness=tens*.5; s.bending_stiffness=bend; s.air_damping=3; s.tension_damping=8; s.compression_damping=8; s.shrink_min=shrink
    if pin is not None: s.vertex_group_mass='pin'
    if rib is not None: s.vertex_group_shrink='rib'; s.shrink_max=rmax
    m.collision_settings.collision_quality=3; m.collision_settings.distance_min=dist; m.collision_settings.use_self_collision=self; m.point_cache.frame_start=1; m.point_cache.frame_end=frames+1
    for f in range(1,frames+2): sc.frame_set(f); o.evaluated_get(dep()).data.vertices[0].co
    P0=pts(o); bakemods(o); P1=pts(o); np.save(cf,P1); mv=np.linalg.norm(P1-P0,axis=1)
    if not np.isfinite(P1).all() or mv.max()>.6: print('  ! cloth instabile',mv.max(),flush=True)
    for c,m in cm: c.modifiers.remove(m)
    o.vertex_groups.clear(); sc.frame_set(1); return o

# ---------------------------------------------------------------- pesi
def W0(P): return np.zeros((len(P),len(BN)),np.float32)
def w_bone(b):
    def f(P): W=W0(P); W[:,BN.index(b)]=1; return W
    return f
w_head=w_bone('Head')
def w_body(P):
    """Pesi anatomici in funzione della posizione in posa a T."""
    W=W0(P); x,y,z=P.T; a=np.abs(x); L=x>=0; ix=BN.index
    arm=ss(.13,.215,a)*ss(1.26,1.36,y); t=1-arm
    s=[ss(.97,1.07,y),ss(1.11,1.23,y),ss(1.25,1.37,y),ss(1.47,1.53,y),ss(1.555,1.605,y)]
    ch=['pelvis','spine_01','spine_02','spine_03','neck_01','Head']; prev=np.ones(len(P))
    for i,b in enumerate(ch): nx=s[i] if i<5 else np.zeros(len(P)); W[:,ix(b)]+=t*(prev-nx if i else 1-nx); prev=nx
    cl=ss(.05,.13,a)*(1-ss(.19,.25,a))*ss(1.36,1.43,y)*.6
    e=ss(.425,.507,a); h=ss(.712,.762,a)
    for sd,m in(('l',L),('r',~L)):
        W[:,ix('upperarm_'+sd)]+=m*arm*(1-e)*(1-cl); W[:,ix('clavicle_'+sd)]+=m*arm*(1-e)*cl; W[:,ix('lowerarm_'+sd)]+=m*arm*(e-h); W[:,ix('hand_'+sd)]+=m*arm*h
    c2=ss(.05,.13,a)*ss(1.36,1.43,y)*(1-arm)*.5; W*=(1-c2)[:,None]
    for sd,m in(('l',L),('r',~L)): W[:,ix('clavicle_'+sd)]+=m*c2
    leg=1-ss(.80,.955,y+.25*np.maximum(0,.05-a)); pl=W[:,ix('pelvis')]*leg; W[:,ix('pelvis')]-=pl; k=1-ss(.485,.58,y); f=1-ss(.085,.145,y); b=f*ss(.075,.125,z)*(y<.13)
    lr=ss(-.03,.03,x)
    for sd,m in(('l',lr),('r',1-lr)):
        for bn,v in(('thigh',1-k),('calf',k-f),('foot',f-b),('ball',b)): W[:,ix(bn+'_'+sd)]+=pl*m*v
    return W
def w_skirt(P,k=.8,y0=1.0,y1=.62):
    W=w_body(np.stack([P[:,0],np.maximum(P[:,1],1.0),P[:,2]],1)); t=(1-ss(y1,y0,P[:,1]))*k; s=ss(-.1,.1,P[:,0]); W*=(1-t)[:,None]; W[:,BN.index('thigh_l')]+=t*s; W[:,BN.index('thigh_r')]+=t*(1-s); return W

# ---------------------------------------------------------------- pezzi e bake
FITTO=float(os.environ.get('FITTO','3'))   # densita' della maglia: moltiplica i triangoli chiesti da ogni pezzo
class Piece:
    def __init__(s,o,tris,color,rough=.85,metal=0.,w=w_body,dens=1.,bump=(300,.12),lo=None,kind='body',sym=False,gloss=None):
        import sys; q=sys._getframe(1); q=q.f_back if q.f_code.co_name=='capo' else q; s.nome=q.f_code.co_name
        tris=int(tris*FITTO); s.hi,s.tris,s.color,s.rough,s.metal,s.w,s.dens,s.bump,s.kind,s.gloss=o,tris,color,rough,metal,w,dens,bump,kind,gloss
        if lo is None:
            lo=copy(o); mod(lo,'TRIANGULATE'); bakemods(lo); n=len(lo.data.polygons)
            if n>tris: mod(lo,'DECIMATE',ratio=tris/n,use_symmetry=sym); bakemods(lo)
        s.lo=lo
FAB={420:3,520:1,700:1,620:2,560:2}   # 1 jersey, 2 saia, 3 feltro o spugna, 4 maglia grossa; 20 grezzo = pelle
def loosen(p,top,bot,amp):
    """Quanto il lembo oscilla in gioco: zero a quota top, amp metri a quota bot."""
    p.loose=(top,bot,amp); return p
def clothattr(p,v,w=None,i=0):
    """x: quanto ondeggia; y: tipo di tessuto; z: ordine dello strato (5 bit alti) e quanto arretra in profondita' (3 bit bassi, 7 = 3,5 cm); w: distanza da tenere dalle gambe (0 = nessuna spinta)."""
    c=np.zeros((len(v),4),np.uint8); l=getattr(p,'loose',None)
    if l: c[:,0]=np.clip(ss(l[0],l[1],v[:,1])*l[2]/.25*255,0,255)
    if p.bump and p.rough>=.6 and not getattr(p,'image',None): c[:,1]=(getattr(p,'fab',None) or FAB.get(p.bump[0],0))*60
    elif p.kind=='body' and getattr(p,'image',None): c[:,1]=20
    c[:,2]=min(31,i)*8+(np.clip(np.round(p.prof[1][p.prof[0].query(v)[1]]/.035*7),0,7).astype(np.uint8) if hasattr(p,'prof') else 0)
    sc_=getattr(p,'scosta',0)
    if sc_ and w is not None: from glb import BN; arm=w[:,[k for k,b in enumerate(BN) if b.startswith(('upperarm','lowerarm','hand','clavicle'))]].sum(1); c[:,3]=np.where((arm<.15)&(v[:,1]<1.02),np.clip(sc_/.04*255,1,255),0)
    return c
def vicini(P,N,W,k):
    """Pesi interpolati dai punti vicini, solo quelli rivolti dalla stessa parte: manica e fianco, o le due cosce, non si mescolano."""
    from scipy.spatial import cKDTree
    t=cKDTree(P)
    def w(Q): d,i=t.query(Q,k=k+3); q=1/(d+1e-5)**2*((N[i]*N[i[:,:1]]).sum(2)>.1); q[:,k:]*=(q[:,:k]>0).sum(1)[:,None]<k; q[:,0]+=1e-12; return (W[i]*(q/q.sum(1)[:,None])[:,:,None]).sum(1)
    return w
PELLE=('part','piece','flesh','volto')
GOLA=None; LARGO=0.                                  # base del collo del personaggio in lavorazione (sarto.gola) e quanto in piu' misura ai lati (sarto.scolla)
def intorno(P,W,collo=.45):
    """Attorno al collo tutto segue il torace, non le braccia: colletti, scolli e nodi non si aprono quando una spalla si alza."""
    if GOLA is None: return W
    from glb import BN
    nr,nd,zn=GOLA; d=np.hypot(P[:,0],(P[:,2]-zn)*nr/nd)-nr-LARGO; k=ss(.085,.033,d)*ss(1.36,1.42,P[:,1])*ss(1.60,1.56,P[:,1]); I=BN.index; W=W.copy()
    for b,f in(('clavicle_l',1),('clavicle_r',1),('upperarm_l',1),('upperarm_r',1),('neck_01',collo),('Head',collo)): q=W[:,I(b)]*k*f; W[:,I(b)]-=q; W[:,I('spine_03')]+=q
    return W
def coperto(P,N,sopra,raggio=.07):
    """Quali punti hanno un altro pezzo davanti, lungo la normale."""
    from mathutils.bvhtree import BVHTree
    c=np.zeros(len(P),bool)
    for z in sopra:
        f=copy(z.lo); mod(f,'TRIANGULATE'); bakemods(f); q=np.empty(len(f.data.polygons)*3,np.int32); f.data.polygons.foreach_get('vertices',q); t=BVHTree.FromPolygons(pts(f).tolist(),q.reshape(-1,3).tolist()); bpy.data.objects.remove(f)
        for i in np.nonzero(~c)[0]: h=t.ray_cast(Vector((P[i]+N[i]*.0005).tolist()),Vector(N[i].tolist()),raggio); c[i]=h[0] is not None
    return c
def spigoli(o):
    e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); return e.reshape(-1,2)
def media(e,X,g=None):
    """Media dei vicini lungo la maglia."""
    Z=np.zeros_like(X); np.add.at(Z,e[:,0],X[e[:,1]]); np.add.at(Z,e[:,1],X[e[:,0]]); g=np.maximum(1,np.bincount(e.ravel(),minlength=len(X))); return Z/(g if X.ndim==1 else g[:,None])
def profondita(ps):
    """Quanto un punto si tira indietro in profondita' (metri), senza spostarsi: cio' che sta coperto a riposo perde sempre contro chi lo copre, anche quando nel movimento lo scavalca di un paio di centimetri. Per la gola vale anche appena sopra il colletto, sfumando prima della mandibola."""
    from scipy.spatial import cKDTree
    from glb import BN
    te=BN.index('Head')
    for k,p in enumerate(ps):
        if getattr(p,'rigido',0) and not hasattr(p,'presta'): continue
        P,N=pts(p.lo),nrm(p.lo); c=coperto(P,N,ps[k+1:],.05); e=spigoli(p.lo); a=PROF*c.astype(float)
        if p.nome in PELLE:
            W=np.asarray(p.w(P),float); W/=W.sum(1)[:,None]+1e-9; collo=(P[:,1]>1.36)&(P[:,1]<1.58)&(np.abs(P[:,0])<.12)&c
            if collo.any(): d=cKDTree(P[collo]).query(P)[0]; a=np.maximum(a,.026*ss(.034,.006,d)*ss(1.,.93,W[:,te])*(P[:,1]>1.36))
        a=np.minimum(a,.5*a+.5*media(e,a)); p.prof=(cKDTree(P),a)
PROF=.030
def strati(ps):
    """Strati a contatto, stessi pesi: chi sta sotto prende quelli di chi lo copre, cosi' si muovono insieme e non si bucano. Vale fra pezzi che gia' si muovono in modo simile: cuffie e treccine non trascinano la felpa, un laccio sul braccio non trascina il fianco."""
    from scipy.spatial import cKDTree
    from glb import BN
    te=BN.index('Head')
    C=[p for p in ps if p.nome not in PELLE and p.nome not in('braghe','calzoni','trousers')]; D=[]
    for p in C[::-1]:
        P,N=pts(p.lo),nrm(p.lo); W=np.asarray(p.w(P),float); W/=W.sum(1)[:,None]+1e-9; su=(W[:,te]<.5)&~bool(getattr(p,'rigido',0)); W=np.where(su[:,None],intorno(P,W),W)
        if D and not getattr(p,'rigido',0):       # orologi, corna, scocche: un osso solo, non si piegano con la stoffa vicina
            A,B,NA,R=[np.concatenate([q[k] for q in D]) for k in range(4)]; d,i=cKDTree(A).query(P,k=12); d=d/R[i]; n_=((NA[i]*N[:,None]).sum(2)>.1)&(B[i][:,:,te]-W[:,te][:,None]<.15)&(np.abs(B[i]-W[:,None]).sum(2)<.8); d=np.where(n_,d,9.); q=1/(d+1e-4)**2; d=np.sort(d,1); T_=(B[i]*(q/q.sum(1)[:,None])[:,:,None]).sum(1); c=ss(.080,.038,d[:,0])
            e=np.empty(len(p.lo.data.edges)*2,np.int32); p.lo.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); g=np.maximum(1,np.bincount(e.ravel(),minlength=len(P)))
            for _ in range(3): z=np.zeros(len(P)); np.add.at(z,e[:,0],c[e[:,1]]); np.add.at(z,e[:,1],c[e[:,0]]); c=.5*c+.5*z/g
            W=W*(1-c)[:,None]+T_*c[:,None]
            for _ in range(2): Z=np.zeros_like(W); np.add.at(Z,e[:,0],W[e[:,1]]); np.add.at(Z,e[:,1],W[e[:,0]]); W=.55*W+.45*Z/g[:,None]      # il passaggio fra pesi propri e presi in prestito non fa scalini
        W/=W.sum(1)[:,None]+1e-9; p.w=vicini(P,N,W,3)
        if not getattr(p,'rigido',0) or np.ptp(P,0).max()<.25 or hasattr(p,'presta'): D.append((P,W,N,np.full(len(P),.35 if p.nome in('nastro','spago') or getattr(p,'rigido',0) else 1.)))      # lacci e pezzetti valgono solo dove toccano: la stoffa fra un giro e l'altro si piega per conto suo; bombole, gabbie e montanti si staccano dalla schiena che si piega, non se la portano dietro
    if not D: return                             # la pelle del busto, dove un capo la copre, segue il capo
    A,B,NA=[np.concatenate([q[k] for q in D]) for k in range(3)]; v=B[:,te]<.5; A,B,NA=A[v],B[v],NA[v]; t=cKDTree(A)
    for p in ps:
        if p.nome not in PELLE: continue
        P,N=pts(p.lo),nrm(p.lo); W=np.asarray(p.w(P),float); W/=W.sum(1)[:,None]+1e-9; W=intorno(P,W,0.); z=(P[:,1]>1.0)&(P[:,1]<1.56)&(W[:,BN.index('Head')]<.5)&(W[:,[BN.index('hand_l'),BN.index('hand_r')]].sum(1)<.05)
        if z.sum()<8: p.w=vicini(P,N,W,3); continue
        d,i=t.query(P,k=8); n_=((NA[i]*N[:,None]).sum(2)>.1)&(np.abs(B[i]-W[:,None]).sum(2)<1.2); d=np.where(n_,d,9.); q=1/(d+1e-4)**2; T_=(B[i]*(q/q.sum(1)[:,None])[:,:,None]).sum(1); c=ss(.060,.022,d.min(1))*z*ss(1.56,1.50,P[:,1])
        W=W*(1-c)[:,None]+T_*c[:,None]
        if GOLA is not None:                     # la gola dentro il colletto segue il colletto, la mandibola la testa; il tratto in mezzo si distribuisce lungo la maglia
            H=W[:,te].copy(); q=(P[:,1]>1.36)&(P[:,1]<1.58)&(np.abs(P[:,0])<.12)&(H<.97)&coperto(P,N,[x for x in ps if x.nome not in PELLE and not getattr(x,'rigido',0)],.05)
            if q.any():
                dd,j=t.query(P[q],k=6); y=1/(dd+1e-4)**2; W[q]=(B[j]*(y/y.sum(1)[:,None])[:,:,None]).sum(1); li=~q&(H<.97)&(cKDTree(P[q]).query(P)[0]<.036)&(P[:,1]>1.40); e=spigoli(p.lo)
                for _ in range(160): W[li]=media(e,W)[li]
        W/=W.sum(1)[:,None]+1e-9; p.w=vicini(P,N,W,3)
def stringi(ps,cinghia=.007,laccio=.0035):
    """Cinghie e lacci stringono la stoffa: sotto di loro il capo rientra, e quando si stira nel movimento non li scavalca."""
    from mathutils.bvhtree import BVHTree
    from scipy.spatial import cKDTree
    for k,p in enumerate(ps):
        L=[z for z in ps[k+1:] if z.nome in('nastro','spago') and not getattr(z,'rigido',0)]
        if not L or p.nome in PELLE or p.nome in('nastro','spago','shoes') or getattr(p,'rigido',0): continue
        for o in(p.lo,p.hi):
            P,N=pts(o),nrm(o); a=np.zeros(len(P))
            for z in L:
                Q=pts(z.lo); t=cKDTree(Q); d=t.query(P,distance_upper_bound=.05)[0]; f=copy(z.lo); mod(f,'TRIANGULATE'); bakemods(f); q=np.empty(len(f.data.polygons)*3,np.int32); f.data.polygons.foreach_get('vertices',q); b=BVHTree.FromPolygons(Q.tolist(),q.reshape(-1,3).tolist()); bpy.data.objects.remove(f); m=cinghia if z.nome=='nastro' else laccio
                for i in np.nonzero(np.isfinite(d))[0]:
                    h=b.find_nearest(Vector(P[i].tolist()),.03)
                    if h[0] is None: continue
                    r=np.array(h[0])-P[i]; s=r@N[i]; l=np.linalg.norm(r-N[i]*s)          # s: quanto la cinghia sta sopra, l: quanto si e' fuori dalla sua impronta
                    if s>-.012: a[i]=max(a[i],m*float(ss(.009,.001,l)))
            if a.any(): setpts(o,P-N*a[:,None])
        if hasattr(p,'nfix'): del p.nfix
def rientra(ps,quanto=.014):
    """Cio' che un altro capo copre per bene rientra di qualche millimetro: non si vede e nel movimento non buca chi sta sopra."""
    from mathutils.bvhtree import BVHTree
    from scipy.spatial import cKDTree
    for k,p in enumerate(ps):
        if p.nome=='shoes':                      # il fondo della tomaia, chiuso dentro la suola, non serve
            v=pts(p.lo)
            if v[:,1].max()>.06: b=bmesh.new(); b.from_mesh(p.lo.data); bmesh.ops.delete(b,geom=[f for f in b.faces if all(v[q.index][1]<.021 for q in f.verts)],context='FACES'); b.to_mesh(p.lo.data); b.free()
        if p.nome in('fascia','colletto','shoes','ciabatte') or getattr(p,'rigido',0): continue
        T=[]
        for z in ps[k+1:]:
            if z.nome in('fascia','colletto') or getattr(z,'rigido',0): continue
            f=copy(z.lo); mod(f,'TRIANGULATE'); bakemods(f); q=np.empty(len(f.data.polygons)*3,np.int32); f.data.polygons.foreach_get('vertices',q); T.append(BVHTree.FromPolygons(pts(f).tolist(),q.reshape(-1,3).tolist())); bpy.data.objects.remove(f)
        P,N=pts(p.lo),nrm(p.lo); cop=np.zeros(len(P),bool)
        for t in T:
            for i in np.nonzero(~cop)[0]: h=t.ray_cast(Vector((P[i]+N[i]*.0005).tolist()),Vector(N[i].tolist()),.07); cop[i]=h[0] is not None
        if not cop.any(): continue
        pelle=p.nome in PELLE; dn=cKDTree(P[~cop]).query(P)[0] if (~cop).any() else np.ones(len(P)); a=(np.where(P[:,1]>1.25,.018,quanto)*ss(.008,.035,dn) if pelle else quanto*ss(.002,.034,dn))*cop; e=np.empty(len(p.lo.data.edges)*2,np.int32); p.lo.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); g=np.maximum(1,np.bincount(e.ravel(),minlength=len(P))); M=N.copy()
        for _ in range(4):
            z=np.zeros(len(P)); np.add.at(z,e[:,0],a[e[:,1]]); np.add.at(z,e[:,1],a[e[:,0]]); a=np.minimum(a,.4*a+.6*z/g); y=np.zeros_like(M); np.add.at(y,e[:,0],M[e[:,1]]); np.add.at(y,e[:,1],M[e[:,0]]); M=M+y; M/=np.linalg.norm(M,axis=1)[:,None]+1e-9
        t=cKDTree(P); w=p.w; H=pts(p.hi); d,i=t.query(H,k=3); q=1/(d+1e-4)**2; q/=q.sum(1)[:,None]; setpts(p.hi,H-((M*a[:,None])[i]*q[:,:,None]).sum(1)); setpts(p.lo,P-M*a[:,None])
        if hasattr(p,'nfix'): del p.nfix
        if pelle:                                # la pelle ben dentro i vestiti non serve: via
            b=bmesh.new(); b.from_mesh(p.lo.data); x=[f for f in b.faces if all(cop[q.index] and dn[q.index]>.05 for q in f.verts)]
            if 0<len(x)<len(b.faces): bmesh.ops.delete(b,geom=x,context='FACES'); b.to_mesh(p.lo.data)
            b.free()
def gambe(ps):
    """Sei misure (coscia, ginocchio, caviglia per lato) nello spazio dell'osso: le usa src/legs.js per tenere fuori gonne e falde."""
    from posa import IBM
    from glb import BN,skeleton
    N={x['name']:x for x in skeleton()[0]}; ps=[p for p in ps if p.kind=='body' and not getattr(p,'scosta',0)]; P=np.concatenate([pts(p.lo) for p in ps]); W=np.concatenate([np.asarray(p.w(pts(p.lo)),float) for p in ps]); W/=W.sum(1)[:,None]+1e-9; out=[]
    for s in 'lr':
        for b,ch,a,z,r0 in(('thigh_','calf_',.25,.5,.084),('thigh_','calf_',.82,1.02,.060),('calf_','foot_',.15,.45,.056)):
            i=BN.index(b+s); e=np.array(N[ch+s]['translation'],float); l=np.linalg.norm(e); ax=e/l; Q=P@IBM[i][:3,:3].T+IBM[i][:3,3]; t=Q@ax/l; Q=Q[(W[:,i]>.45)&(t>=a)&(t<=z)]; Q=Q-np.outer(Q@ax,ax); c=np.zeros(3); r=r0
            if len(Q)>=12: S_=np.sort(Q,0); n=len(Q); c=(S_[int(n*.06)]+S_[int(np.ceil(n*.94))-1])/2; r=np.sort(np.linalg.norm(Q-c,axis=1))[int(n*.93)]
            out.append([b+s]+[round(float(x),4) for x in (*(c+ax*l*{.25:.12,.82:.92,.15:.42}[a]),r)])
    return out
def material(p):
    m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; b=N['Principled BSDF']; a=N.new('ShaderNodeAttribute'); a.attribute_name='Col'; col=a.outputs['Color']; im=getattr(p,'image',None)
    if im:                                      # texture fotografica moltiplicata per la maschera dipinta
        t0=N.new('ShaderNodeTexImage'); t0.image=bpy.data.images.load(im,check_existing=True); u0=N.new('ShaderNodeUVMap'); u0.uv_map='UVMap'; L.new(u0.outputs[0],t0.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L.new(t0.outputs[0],mx.inputs[6]); L.new(col,mx.inputs[7]); col=mx.outputs[2]
    rr=N.new('NodeReroute'); rr.label='COL'; L.new(col,rr.inputs[0]); L.new(rr.outputs[0],b.inputs['Base Color'])
    r=N.new('ShaderNodeAttribute'); r.attribute_name='Rgh'; L.new(r.outputs['Fac'],b.inputs['Roughness']); b.inputs['Metallic'].default_value=p.metal
    if p.bump:
        c=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=p.bump[0]; n.inputs['Detail'].default_value=2; L.new(c.outputs['Object'],n.inputs['Vector']); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=p.bump[1]; u.inputs['Distance'].default_value=.002; L.new(n.outputs[0],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
        if im and not getattr(p,'flatprint',False):   # rughe e pori: la foto fa da mappa di rilievo
            u2=N.new('ShaderNodeBump'); u2.inputs['Strength'].default_value=.55; u2.inputs['Distance'].default_value=.0022; L.new(t0.outputs[0],u2.inputs['Height']); L.new(u2.outputs[0],u.inputs['Normal'])
    m.diffuse_color=(1,1,1,1); return m
def printed(p):
    """Le stampe (testi, etichette) usano un'immagine vera invece del colore per vertice."""
    q=getattr(p.color,'print',None)
    if q is None or getattr(p,'image',None): return
    from PIL import Image
    import tempfile,hashlib
    im,uvf=q; a=(np.clip(im,0,1)**(1/2.2)*255+.5).astype(np.uint8); f=os.path.join(tempfile.gettempdir(),'print_'+hashlib.sha1(a.tobytes()).hexdigest()[:12]+'.png'); Image.fromarray(a).save(f) if not os.path.exists(f) else None
    uv=uvf(pts(p.hi)); li=np.empty(len(p.hi.data.loops),np.int32); p.hi.data.loops.foreach_get('vertex_index',li); u=uv[li].copy(); u[:,1]=1-u[:,1]; l=p.hi.data.uv_layers.get('UVMap') or p.hi.data.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',u.astype(np.float32).ravel()); p.image=f; p.color=lambda P,N:np.ones((len(P),3))*(1+.12*nz(P,60))[:,None]; p.flatprint=True
def paint(p):
    printed(p)
    P,N=pts(p.hi),nrm(p.hi); c=p.color(P,N) if callable(p.color) else np.tile(lin(p.color),(len(P),1)); c=np.clip(c,0,1 if not getattr(p,'image',None) else 4); me=p.hi.data
    a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); q=np.ones((len(P),4),np.float32); q[:,:3]=c; a.data.foreach_set('color',q.ravel())
    r=p.gloss(P,N) if p.gloss else np.full(len(P),p.rough); g=me.attributes.new('Rgh','FLOAT','POINT'); g.data.foreach_set('value',np.asarray(r,np.float32)); me.materials.clear(); me.materials.append(material(p)); p.hi.data.shade_smooth()
def bind(p):
    """Dalla posa a T alla posa di bind, con gli stessi pesi usati in gioco. I pezzi gia' in bind passano intatti."""
    from posa import toA
    if getattr(p,'space','T')=='A': return
    p.space='A'
    if p.kind=='hair': p.v=toA(p.v,p.W); return
    from scipy.spatial import cKDTree
    L=pts(p.lo); wl=np.asarray(p.w(L),float); wl/=wl.sum(1)[:,None]+1e-9; A=toA(L,wl); H_=pts(p.hi); wh=np.asarray(p.w(H_),float); setpts(p.hi,toA(H_,wh)); setpts(p.lo,A); t=cKDTree(A)
    def w(Q): d,i=t.query(Q,k=3); q=1/(d+1e-5)**2; return (wl[i]*(q/q.sum(1)[:,None])[:,:,None]).sum(1)
    p.w=w
def preview(pieces,path,cams,res=(700,900),samples=24):
    """Render Cycles della versione ad alta definizione: controllo visivo rapido."""
    sc=bpy.context.scene
    [bind(p) for p in pieces if p.kind=='hair']; hs=[p.object() for p in pieces if p.kind=='hair']; pieces=[p for p in pieces if p.kind!='hair']
    for p in pieces: paint(p); bind(p); p.lo.hide_render=True
    for o in bpy.data.objects:
        if o.type=='MESH' and o not in hs and o not in [p.hi for p in pieces]: o.hide_render=True
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.18,.2,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.2
    for pos,e,c,s in(((-2,-3,3.2),170,(1,.92,.84),1.2),((2.6,2,2.6),90,(.75,.9,.95),1.2),((2.5,-3,1.2),50,(.8,.85,1),1.5)):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=c; l.size=s; q=bpy.data.objects.new('l',l); sc.collection.objects.link(q); q.location=pos; q.rotation_euler=(Vector((0,0,1.2))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=res
    for i,(pos,tgt,fov) in enumerate(cams):
        c=bpy.data.cameras.new('c'); c.angle=math.radians(fov); q=bpy.data.objects.new('c',c); sc.collection.objects.link(q); q.location=B(V3(*pos)); q.rotation_euler=(Vector(B(V3(*tgt)))-Vector(B(V3(*pos)))).to_track_quat('-Z','Y').to_euler(); sc.camera=q; sc.render.filepath=f'{path}{i}.png'; bpy.ops.render.render(write_still=True)
class Hair:
    """Ciocche a pannelli con trasparenza: niente bake, la texture originale viene ricolorata."""
    kind='hair'
    def __init__(s,h,mh,img,tint,slot='hair',gain=1.,keep=None,shift=None,tris=2600):
        from PIL import Image
        s.v,s.W,uv,F,T=h.proxy(mh); s.v=shift(s.v) if shift else s.v; v=[];U=[];w=[];f=[]; ix={}; fk=keep(s.v) if keep else np.ones(len(s.v))
        def add(k,a,u,W_):
            if k not in ix: ix[k]=len(v); v.append(a); U.append(u); w.append(W_)
            return ix[k]
        for q,t in zip(F,T):                     # taglio netto lungo keep=0
            for j in range(1,len(q)-1):
                A_=[(q[z],t[z]) for z in(0,j,j+1)]; g=[]
                for z in range(3):
                    (a,ta),(b,tb)=A_[z],A_[(z+1)%3]; fa,fb=fk[a],fk[b]
                    if fa>0: g.append(add((a,ta),s.v[a],uv[ta],s.W[a]))
                    if (fa>0)!=(fb>0): e=fa/(fa-fb); g.append(add((min(a,b),max(a,b),min(ta,tb),max(ta,tb)),s.v[a]*(1-e)+s.v[b]*e,uv[ta]*(1-e)+uv[tb]*e,s.W[a]*(1-e)+s.W[b]*e))
                f+=[[g[0],g[z],g[z+1]] for z in range(1,len(g)-1)]
        s.v,s.uv,s.W,s.F=np.array(v),np.array(U),np.array(w),np.array(f); s.slot=slot
        if len(s.F)>tris:
            import fast_simplification as fs
            from scipy.spatial import cKDTree
            nv,nf=fs.simplify(np.concatenate([s.v,s.uv*.05],1)[:,:3].astype(np.float32),s.F.astype(np.int32),target_count=tris) if 0 else (s.v,s.F); s.v,s.F=nv,nf
        im=np.asarray(Image.open(img).convert('RGBA'),np.float32)/255; l=im[...,:3].mean(-1); m=(l*im[...,3]).sum()/im[...,3].sum(); rel=np.clip(l/m,.45,1.9)[...,None]**.85; c=(lin(tint)**(1/2.2))*rel*gain; s.img=np.concatenate([np.clip(c,0,1),im[...,3:]],-1)
        n=np.zeros_like(s.v); t=s.v[s.F]; g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); [np.add.at(n,s.F[:,i],g) for i in range(3)]; c0=V3(0,h.eye[1]+.02,h.hz); o=s.v-c0; o/=np.linalg.norm(o,axis=1)[:,None]+1e-9
        n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; n*=np.where((n*o).sum(1)<0,-1,1)[:,None]; n=n*.45+o*.55; s.n=n/np.linalg.norm(n,axis=1)[:,None]
    def object(s):
        o=obj(s.v,s.F,'hair'); li=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',li); o.data.uv_layers.new(name='UVMap').data.foreach_set('uv',s.uv[li].astype(np.float32).ravel()); H,Wd=s.img.shape[:2]; im=bpy.data.images.new('h',Wd,H,alpha=True); im.pixels.foreach_set(s.img[::-1].astype(np.float32).ravel()); m=bpy.data.materials.new('h'); m.use_nodes=True; N=m.node_tree.nodes; b=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=im; m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); m.node_tree.links.new(t.outputs[1],b.inputs['Alpha']); b.inputs['Roughness'].default_value=.62; b.inputs['Specular IOR Level'].default_value=.22; o.data.materials.append(m); o.data.shade_smooth(); return o
SLOT=dict(hair=(0,0,1024,768),brow=(0,768,512,256),lash=(512,768,512,256))
def quattro(w):
    """Quattro ossa per vertice senza scalini: si toglie a tutte il peso della quinta, cosi' chi esce dalla lista ci arriva gia' a zero."""
    ix=np.argsort(-w,1,kind='stable'); q=np.take_along_axis(w,ix[:,:5],1); ww=np.maximum(q[:,:4]-q[:,4:5],0); ww/=ww.sum(1)[:,None]+1e-9; return ix[:,:4],ww
def filo(h):
    """Direzione del pelo per vertice (dalla radice alla punta), in codifica ottaedrica a due byte: serve al riflesso dei capelli."""
    F=np.asarray(h.F); a,b,c=h.v[F[:,0]],h.v[F[:,1]],h.v[F[:,2]]; ua,ub,uc=h.uv[F[:,0]],h.uv[F[:,1]],h.uv[F[:,2]]; e1,e2,d1,d2=b-a,c-a,ub-ua,uc-ua; t=(e1*d2[:,:1]-e2*d1[:,:1])*np.sign(d2[:,1]*d1[:,0]-d1[:,1]*d2[:,0]+1e-20)[:,None]; T=np.zeros_like(h.v); [np.add.at(T,F[:,i],-t) for i in range(3)]
    n=T/(np.abs(T).sum(1)[:,None]+1e-20); q=n[:,:2].copy(); k=n[:,2]<0; q[k]=((1-np.abs(n[:,1::-1]))*np.where(n[:,:2]>=0,1,-1))[k]; return np.clip((q*.5+.5)*255+.5,0,255).astype(np.uint8)
def hair_atlas(L,size=1024):
    from PIL import Image
    c=np.zeros((1024,1024,4),np.float32); out=[]
    for h in L:
        x,y,w,q=SLOT[h.slot]; u0,u1=np.clip(h.uv.min(0)-.004,0,1),np.clip(h.uv.max(0)+.004,0,1); H,Wd=h.img.shape[:2]; a=h.img[int((1-u1[1])*H):max(int((1-u0[1])*H),1),int(u0[0]*Wd):max(int(u1[0]*Wd),1)]; pr=a.copy(); pr[...,:3]*=a[...,3:]
        im=[np.asarray(Image.fromarray(pr[...,i]).resize((w-8,q-8),Image.LANCZOS)) for i in range(4)]; al=np.clip(im[3],0,1); mean=(a[...,:3]*a[...,3:]).sum((0,1))/a[...,3].sum(); rgb=np.stack([np.where(al>.02,im[i]/np.maximum(al,.02),mean[i]) for i in range(3)],-1)
        c[y:y+q,x:x+w,:3]=mean; c[y+4:y+q-4,x+4:x+w-4,:3]=rgb; c[y+4:y+q-4,x+4:x+w-4,3]=al
        t=(h.uv-u0)/(u1-u0); uv=np.stack([(x+4+t[:,0]*(w-8))/1024,(y+4+(1-t[:,1])*(q-8))/1024],1); ix,ww=quattro(h.W); lo_=np.zeros((len(h.v),4),np.uint8); lo_[:,0]=np.clip(getattr(h,'loose',np.zeros(len(h.v)))/.25*255,0,255); lo_[:,1:3]=filo(h); out.append((h.v,h.n,uv,ix,ww,h.F,lo_))
    im=Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8),'RGBA').resize((size,size),Image.LANCZOS); b=io.BytesIO(); im.save(b,'WEBP',quality=82,alpha_quality=80,method=6,exact=True); return out,b.getvalue()
def cull(P,blk,n=26,thr=.08):
    """Toglie dalla versione leggera fodere e pelle che nessuno puo' vedere."""
    from mathutils.bvhtree import BVHTree
    from posa import JA
    V=[];F=[];o=0
    for p in blk:
        mod(p.lo,'TRIANGULATE'); bakemods(p.lo); v=pts(p.lo); f=np.empty(len(p.lo.data.polygons)*3,np.int32); p.lo.data.polygons.foreach_get('vertices',f); V.append(v); F.append(f.reshape(-1,3)+o); o+=len(v)
    T=BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(F).tolist()); k=np.arange(n)+.5; ph=np.arccos(1-2*k/n); th=np.pi*(1+5**.5)*k; S=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1); a0=0
    for p,v in zip(blk,V):
        f=np.empty(len(p.lo.data.polygons)*3,np.int32); p.lo.data.polygons.foreach_get('vertices',f); f=f.reshape(-1,3)
        if p not in P: continue
        t=v[f]; c=t.mean(1); m=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); m/=np.linalg.norm(m,axis=1)[:,None]+1e-12; vis=np.zeros(len(f),bool)
        for i in range(len(f)):
            d=S+m[i]*1.05; h=0; q=Vector((c[i]+m[i]*.0025).tolist())
            for e in d:
                if T.ray_cast(q,Vector(e.tolist()))[0] is None:
                    h+=1
                    if h>thr*n: vis[i]=True; break
        for q in 'lr':                           # dentro la manica larga si guarda da sotto: il polso resta intero per 13 cm
            e,w=JA['lowerarm_'+q],JA['hand_'+q]; d=(w-e)/np.linalg.norm(w-e); r=c-w; z=r@d; vis|=(z>-.13)&(z<.03)&(np.linalg.norm(r-z[:,None]*d,axis=1)<.055)
        for _ in range(getattr(p,'grow',2)):     # margine: cio' che il movimento puo' scoprire resta
            kv=np.zeros(len(v),bool); kv[f[vis].ravel()]=True; q=np.unique(np.round(v,5),axis=0,return_inverse=True)[1].ravel(); w_=np.zeros(q.max()+1,bool); w_[q[kv]]=True; vis|=w_[q[f]].any(1)
        mt=[m.name if m else '' for m in p.lo.data.materials]
        if 'FODERA' in mt: mi=np.empty(len(f),np.int32); p.lo.data.polygons.foreach_get('material_index',mi); fod=mi==mt.index('FODERA')
        else: fod=np.zeros(len(f),bool)
        vis&=~fod; kv=np.zeros(len(v),bool); kv[f[vis].ravel()]=True; drop=~kv[f].any(1)|fod
        if drop.any() and not drop.all(): b=bmesh.new(); b.from_mesh(p.lo.data); b.faces.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.faces[i] for i in np.nonzero(drop)[0]],context='FACES'); b.to_mesh(p.lo.data); b.free()
def bake(name,pieces,size=2048,skinned=True,path=None,q=84,ext=.006,ao_samples=20):
    PROVA=os.environ.get('PROVA','0')!='0'                       # solo geometria e pesi, per compenetra.py
    if PROVA: size=512
    if os.environ.get('BOZZA'): size,ao_samples=768,6      # prova veloce
    import xatlas
    from posa import split
    from PIL import Image
    hairs=[p for p in pieces if p.kind=='hair']; pieces=[p for p in pieces if p.kind!='hair']
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.use_denoising=False; sc.render.bake.margin=0; sc.render.bake.use_selected_to_active=True; sc.render.bake.use_clear=False; sc.view_settings.view_transform='Standard'
    for p in pieces+hairs: (paint(p) if p.kind!='hair' else None); bind(p)
    strati([p for p in pieces if p.kind=='body']); EX=dict(gambe=gambe(pieces),strati=[p.nome for p in pieces]) if skinned and any(getattr(p,'scosta',0) for p in pieces) else None
    if skinned: EX=dict(EX or {},arretra=2)
    if skinned: stringi([p for p in pieces if p.kind=='body'])
    if EX and 'gambe' in EX: rientra([p for p in pieces if p.kind=='body'])
    if skinned: profondita([p for p in pieces if p.kind=='body'])
    cull([p for p in pieces if p.kind=='body'],pieces)
    at=xatlas.Atlas(); D=[]
    for p in pieces:
        mod(p.lo,'TRIANGULATE'); bakemods(p.lo); v,n=pts(p.lo),nrm(p.lo); n=p.nfix(v) if hasattr(p,'nfix') else n; f=np.empty(len(p.lo.data.polygons)*3,np.int32); p.lo.data.polygons.foreach_get('vertices',f); f=f.reshape(-1,3); D.append((v,n,f)); at.add_mesh((v*p.dens).astype(np.float32),f.astype(np.uint32),n.astype(np.float32))
    co=xatlas.ChartOptions(); co.max_cost=3.5; po=xatlas.PackOptions(); po.resolution=size; po.padding=6; po.bilinear=True; at.generate(co,po)
    if at.atlas_count>1: raise SystemExit('atlante pieno')
    ims={k:bpy.data.images.new(k,size,size,alpha=True,float_buffer=False,is_data=k!='c') for k in 'cnar'}
    for im in ims.values(): im.generated_color=(0,0,0,0)
    keep={p.hi for p in pieces}
    for o in list(bpy.data.objects):
        if o not in keep: o.hide_render=True
    G_={}; lows=[]
    for i,p in enumerate(pieces):
        vm,F,uv=at[i]; F=F.astype(int); v,n=D[i][0][vm],D[i][1][vm]; vi=getattr(p,'intero',None); w=split(v if vi is None else np.tile(vi,(len(v),1)),p.w(v),n,getattr(p,'dita',None));   # intero: pezzo rigido sull'avambraccio, tutto con la torsione di un solo punto
        lo=obj(v,F,'low'); ul=lo.data.uv_layers.new(name='uv'); li=np.empty(len(lo.data.loops),np.int32); lo.data.loops.foreach_get('vertex_index',li); u=uv[li].copy(); u[:,1]=1-u[:,1]; ul.data.foreach_set('uv',u.astype(np.float32).ravel())
        lo.data.shade_smooth(); lo.data.normals_split_custom_set_from_vertices(B(n).tolist()); m=bpy.data.materials.new('b'); m.use_nodes=True; tx=m.node_tree.nodes.new('ShaderNodeTexImage'); lo.data.materials.append(m); lo.hide_render=True; lows.append((lo,m,tx))
        ix,ww=quattro(w); G_.setdefault(p.kind,[]).append((v,n,uv,ix,ww,F,clothattr(p,v,w,i+1)))
    for i,p in enumerate(pieces if not PROVA else []):
        lo,m,tx=lows[i]; tw=[z.hi for z in pieces if getattr(z,'twin',0) is p or getattr(p,'twin',0) is z]; [setattr(z,'hide_render',True) for z in tw]; lo.hide_render=False; bpy.ops.object.select_all(action='DESELECT'); p.hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo; m.node_tree.nodes.active=tx; met=p.metal; k=dict(use_selected_to_active=True,cage_extrusion=getattr(p,'ext',ext),max_ray_distance=getattr(p,'ext',ext)*2.6,margin=0,use_clear=False)
        for key,t,sm in(('c','EMIT',4),('n','NORMAL',4),('a','AO',ao_samples),('r','ROUGHNESS',1)):
            tx.image=ims[key]; sc.cycles.samples=sm; hm=p.hi.data.materials[0].node_tree; b=hm.nodes['Principled BSDF']; out=next(x for x in hm.nodes if x.type=='OUTPUT_MATERIAL')
            if t=='EMIT':                       # colore puro anche per i metalli
                e=hm.nodes.new('ShaderNodeEmission'); a=next(x for x in hm.nodes if x.label=='COL'); hm.links.new(a.outputs[0],e.inputs[0]); hm.links.new(e.outputs[0],out.inputs[0])
            bpy.ops.object.bake(type=t,**k)
            if t=='EMIT': hm.links.new(b.outputs[0],out.inputs[0])
        lo.hide_render=True; [setattr(z,'hide_render',False) for z in tw]
    from scipy.ndimage import distance_transform_edt
    def arr(k): a=np.empty(size*size*4,np.float32); ims[k].pixels.foreach_get(a); return a.reshape(size,size,4)[::-1]
    c,n,a,r=[arr(k) for k in 'cnar']
    met=np.zeros((size,size),np.float32)
    from PIL import ImageDraw
    mi=Image.new('L',(size,size),0); dr=ImageDraw.Draw(mi)
    for i,p in enumerate(pieces):
        if p.metal:
            _,F,uv=at[i]
            for t in F: dr.polygon([tuple(q) for q in uv[t]*size],fill=int(p.metal*255),outline=int(p.metal*255))
    met=np.asarray(mi)/255.; mi=Image.new('L',(size,size),0); dr=ImageDraw.Draw(mi)
    for i,p in enumerate(pieces):
        if getattr(p,'noao',False): [dr.polygon([tuple(q) for q in at[i][2][t]*size],fill=255,outline=255) for t in at[i][1]]
        if getattr(p,'aomin',0): [dr.polygon([tuple(q) for q in at[i][2][t]*size],fill=int(p.aomin/.96*255),outline=int(p.aomin/.96*255)) for t in at[i][1]]
    a=np.maximum(a,(np.asarray(mi)/255.)[...,None]*.96)
    miss=(c[...,3]<.5)|(n[...,2]<.35)
    if miss.any() and not PROVA:                               # raggi a vuoto (cavallo, ascelle, orli): colore dal vertice denso piu' vicino, normale liscia
        from scipy.spatial import cKDTree
        from face import raster
        for i,p in enumerate(pieces):
            if getattr(p,'image',None): continue
            vm,F,uv=at[i]; F=F.astype(int); v=D[i][0][vm]; T=None
            for t in F:
                r_uv=raster(np.stack([uv[t][:,0],1-uv[t][:,1]],1),size)
                if r_uv is None: continue
                y,x,bc=r_uv; k=miss[y,x]&(bc.min(1)>-.6)
                if not k.any(): continue
                if T is None: T=cKDTree(pts(p.hi)); vc=np.empty(len(p.hi.data.vertices)*4,np.float32); p.hi.data.color_attributes['Col'].data.foreach_get('color',vc); vc=np.clip(vc.reshape(-1,4)[:,:3],0,1)**(1/2.2)
                y,x=y[k],x[k]; c[y,x,:3]=vc[T.query(bc[k]@v[t])[1]]; c[y,x,3]=1; n[y,x]=(.5,.5,1,1); a[y,x]=np.maximum(a[y,x],.7); r[y,x]=p.rough
    ok=(c[...,3]>.5)&(n[...,2]>.3); k=distance_transform_edt(~ok,return_distances=False,return_indices=True); c,n,a,r,met=[x[k[0],k[1]] for x in(c,n,a,r,met)]
    # l'AO entra in parte anche nel colore: su telefono le ombre di contatto devono leggersi
    col=c[...,:3]*(.62+.38*a[...,:1]); orm=np.stack([a[...,0],r[...,0],met],-1)
    def enc(x,s=size,qq=q): im=Image.fromarray((np.clip(x,0,1)*255+.5).astype(np.uint8)); im=im if s==size else im.resize((s,s),Image.LANCZOS); b=io.BytesIO(); im.save(b,'WEBP',quality=qq,method=6); return b.getvalue()
    hi=None
    if hairs: G_['hair'],hi=hair_atlas(hairs)
    print(name,'visibili',sum(len(g[5]) for q in G_.values() for g in q),'tri',flush=True)
    write(name,G_,([] if hi is None else [])+[enc(col),enc(n[...,:3]),enc(orm,size//2)]+([hi] if hi else []),path or (os.environ.get('USCITA') or f'{ROOT}/assets/'+('hi' if skinned else ''))+'/'+name+'.glb',skinned,EX,next((p.dita.T for p in pieces if hasattr(p,'dita')),None) if skinned else None)
