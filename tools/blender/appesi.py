"""Felpe da lavoro appese: due teli cuciti lungo i fianchi e le maniche, fissati al cappio dietro il collo e lasciati cadere contro il muro con la fisica del tessuto.
Il risultato della simulazione resta in assets/hi/felpa_<seme>.npz; cancellarlo per rifarla. Prova: python tools/blender/appesi.py"""
import os,sys,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modulo import Me
HI=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'assets','hi')
def _sagoma(passo,collo):
    """Contorno di mezzo capo (x>0) e poi specchiato."""
    D=[((0,-collo),(.055,-collo*.75)),((.055,-collo*.75),(.088,0)),((.088,0),(.215,-.050)),((.215,-.050),(.560,-.545)),((.560,-.545),(.480,-.602)),((.480,-.602),(.268,-.285)),((.268,-.285),(.262,-.690)),((.262,-.690),(0,-.700))]
    P=[]
    for a,b in D:
        a,b=np.array(a,float),np.array(b,float); n=max(1,int(round(np.linalg.norm(b-a)/passo)))
        for i in range(n): P.append(a+(b-a)*i/n)
    P.append(np.array(D[-1][1],float)); return np.array([*map(tuple,P),*[(-p[0],p[1]) for p in P[1:-1][::-1]]])
def _telo(passo,collo,g):
    from scipy.spatial import Delaunay
    from matplotlib.path import Path
    B=_sagoma(passo,collo); F=Path(B); x,y=np.meshgrid(np.arange(-.60,.60,passo),np.arange(-.72,.02,passo*.87)); x=x+(np.arange(len(y))%2)[:,None]*passo/2; Q=np.stack([x.ravel(),y.ravel()],1)+g.normal(0,passo*.06,(x.size,2))
    from scipy.spatial import cKDTree
    Q=Q[F.contains_points(Q)]; Q=Q[cKDTree(B).query(Q)[0]>passo*.62]; V=np.concatenate([B,Q]); T=Delaunay(V).simplices; c=V[T].mean(1); T=T[F.contains_points(c)]; e1,e2=V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]; ar=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; T=T[np.abs(ar)>1e-7]; ar=ar[np.abs(ar)>1e-7]; T[ar<0]=T[ar<0][:,[0,2,1]]; return V,T,len(B)
def _cucito(p):
    """Il punto del contorno sta su una cucitura (spalle, maniche, fianchi)?"""
    x,y=abs(p[0]),p[1]
    if x<.0879: return False
    a,b=np.array((.560,-.545)),np.array((.480,-.602)); q=np.array((x,y)); t=np.clip((q-a)@(b-a)/((b-a)@(b-a)),0,1); 
    if .02<t<.98 and np.linalg.norm(q-(a+(b-a)*t))<1e-4: return False
    return not(y<-.6899+.0 and x<.2615)
def simula(seme,passo=.017,giri=90):
    f=f'{HI}/felpa_{seme}.npz'
    if os.path.exists(f): d=np.load(f); return d['v'],d['t'],d['r']
    import bpy
    g=np.random.RandomState(seme); (Va,Ta,na),(Vd,Td,nd)=_telo(passo,.085,g),_telo(passo,.018,g)
    def z(P): return .016+.030*np.clip((.30-np.abs(P[:,0]))/.30,0,1)**.5
    v=[(x,y,.085+q) for (x,y),q in zip(Va,z(Va))]; r=[(x,y,1.) for x,y in Va]; t=[tuple(k) for k in Ta]; M={}
    K={tuple(np.round(p,5)):i for i,p in enumerate(Va[:na]) if _cucito(p)}
    for i,(p,q) in enumerate(zip(Vd,z(Vd))):
        k=K.get(tuple(np.round(p,5))) if i<nd and _cucito(p) else None
        if k is None: k=len(v); v.append((*p,.085-q)); r.append((*p,-1.))
        else: v[k]=(*p,.085)
        M[i]=k
    t+=[(M[a],M[c],M[b]) for a,b,c in Td]; v=np.array(v); r=np.array(r)
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.gravity=(0,0,-9.8); w=np.stack([v[:,0],-v[:,2],v[:,1]],1)                       # Blender: Z in alto, muro sul piano XZ
    m=bpy.data.meshes.new('f'); m.from_pydata(w.tolist(),[],[tuple(map(int,k)) for k in t]); o=bpy.data.objects.new('f',m); S.collection.objects.link(o); G=o.vertex_groups.new(name='cappio'); P=[i for i in range(len(v)) if r[i,2]<0 and abs(r[i,0])<.028 and r[i,1]>-.045]; G.add(P,1.,'REPLACE')
    b=bpy.data.meshes.new('muro'); b.from_pydata([(-2,-.004,-2),(2,-.004,-2),(2,-.004,1),(-2,-.004,1),(-2,.2,-2),(2,.2,-2),(2,.2,1),(-2,.2,1)],[],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]); u=bpy.data.objects.new('muro',b); S.collection.objects.link(u); u.modifiers.new('c','COLLISION'); u.collision.thickness_outer=.004
    c=o.modifiers.new('t','CLOTH'); s=c.settings; s.quality=8; s.mass=.32; s.tension_stiffness=s.compression_stiffness=18; s.shear_stiffness=6; s.bending_stiffness=.35; s.tension_damping=s.compression_damping=8; s.air_damping=2.5; s.vertex_group_mass='cappio'; s.pin_stiffness=1; k=c.collision_settings; k.use_self_collision=True; k.self_distance_min=.006; k.distance_min=.004; k.collision_quality=3; c.point_cache.frame_end=giri
    for f_ in range(1,giri+1): S.frame_set(f_)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); p=np.array([q.co for q in e.vertices]); v=np.stack([p[:,0],p[:,2],-p[:,1]],1); t=np.array(t); np.savez_compressed(f,v=v,t=t,r=r); return v,t,r
def _semplifica(v,t,n):
    import bpy
    m=bpy.data.meshes.new('d'); m.from_pydata(v.tolist(),[],[tuple(map(int,k)) for k in t]); o=bpy.data.objects.new('d',m); bpy.context.scene.collection.objects.link(o); q=o.modifiers.new('d','DECIMATE'); q.ratio=min(1,n/len(t)); q.use_collapse_triangulate=True; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V=np.array([p.co for p in e.vertices]); T=np.array([p.vertices[:3] for p in e.polygons]); bpy.data.objects.remove(o); return V,T
def felpa(seme,n=1500):
    """(maglia fuori, maglia dentro, logo sul petto, bordo del collo)"""
    v,t,r=simula(seme); V,T=_semplifica(v,t,n); a=Me(V,T,ang=85); N=np.zeros_like(V); q=a.norm(); [np.add.at(N,T[:,i],q) for i in range(3)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    dentro=Me(V-N*.003,T[:,[0,2,1]],ang=85); n0=np.zeros_like(v); fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); [np.add.at(n0,t[:,i],fn) for i in range(3)]; n0/=np.linalg.norm(n0,axis=1)[:,None]+1e-9
    f=t[(r[t][:,:,2]>=0).all(1)&(np.abs(r[t][:,:,0]-.105)<.08).all(1)&(np.abs(r[t][:,:,1]+.185)<.08).all(1)]; a0,e1,e2=r[f[:,0],:2],r[f[:,1],:2]-r[f[:,0],:2],r[f[:,2],:2]-r[f[:,0],:2]; D=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]
    def su(x,y):                                                                       # dal piano del petto alla stoffa caduta
        q=np.array((.105+x,-.185+y))-a0; b,c=(q[:,0]*e2[:,1]-q[:,1]*e2[:,0])/D,(e1[:,0]*q[:,1]-e1[:,1]*q[:,0])/D; k=np.argmax(np.minimum(np.minimum(b,c),1-b-c)); w=np.array((1-b[k]-c[k],b[k],c[k])); m=w@n0[f[k]]; return w@v[f[k]]+m/np.linalg.norm(m)*.0035
    P=[];F=[]
    def tratto(L,g):                                                                   # nastro largo 2g lungo la linea L
        L=np.array(L,float); d=np.gradient(L,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; q=len(P)
        for (x,y),(dx,dy) in zip(L,d): P.extend([su(x-dy*g,y+dx*g),su(x+dy*g,y-dx*g)])
        for i in range(len(L)-1): F.extend([[q+2*i,q+2*i+1,q+2*i+3],[q+2*i,q+2*i+3,q+2*i+2]])
    h=np.linspace(0,2*np.pi,45); tratto(np.stack([.022*np.cos(h)/(1+np.sin(h)**2),.006+.0265*np.sin(h)*np.cos(h)/(1+np.sin(h)**2)],1),.0024)
    E_=[((0,0),(0,1)),((0,1),(.8,1)),((0,.5),(.7,.5)),((0,0),(.8,0))]; LE=dict(E=E_,T=[((.4,0),(.4,1)),((0,1),(.8,1))],R=[((0,0),(0,1)),((0,1),(.7,1)),((.7,1),(.7,.5)),((0,.5),(.7,.5)),((.3,.5),(.8,0))],N=[((0,0),(0,1)),((0,1),(.8,0)),((.8,0),(.8,1))],A=[((0,0),(.4,1)),((.4,1),(.8,0)),((.15,.35),(.65,.35))])
    for i,l in enumerate('ETERNA'):
        for a_,b_ in LE[l]: tratto([(-.0215+.0075*i+.0068*x*.85,-.0185+.0075*y) for x,y in(a_,b_)],.0007)
    logo=Me(np.array(P),F,ang=80)
    def orlo(collo,lato):                                                              # punti del bordo del collo, da sinistra a destra
        K=[i for i in range(len(v)) if abs(r[i,0])<.0885 and (r[i,2]*lato>0 or abs(r[i,0])>.0875) and abs(r[i,1]-np.interp(abs(r[i,0]),[0,.055,.088],[-collo,-collo*.75,0]))<1e-4]; return [v[i] for i in sorted(K,key=lambda i:r[i,0])]
    return a,dentro,logo,orlo(.085,1)+orlo(.018,-1)[::-1][1:-1]
if __name__=='__main__':
    for s in map(int,sys.argv[1:] or [1]): v,t,r=simula(s); print(s,len(v),len(t),v.min(0).round(3),v.max(0).round(3))
