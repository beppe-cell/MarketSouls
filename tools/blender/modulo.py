"""Attrezzi per i pezzi degli ambienti: superfici dure, smussi, normali pesate, occlusione e usura cotte nei vertici.

Metodo: niente texture uniche per pezzo. Ogni pezzo usa le superfici fotografate di assets/sup (UV in metri, vena del legno lungo l'asse
maggiore) e porta nei vertici quattro numeri: occlusione, usura dello spigolo, sporco delle conche, ruvidita'. Lo shader fa il resto.
Le facce grandi comandano le normali degli smussi (face weighted normals): lo spigolo prende la luce senza bisogno di altra geometria."""
import sys,os,json,math,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy  # registra mathutils
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
V3=lambda *a:np.array(a,float); RS=np.random.RandomState(7)
def ss(a,b,x): t=min(1.,max(0.,(x-a)/(b-a))); return t*t*(3-2*t)
def eu(d):
    x,y,z=np.radians(d); cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
class Me:
    """Maglia di triangoli: v vertici, t triangoli, e=1 dove il triangolo e' uno smusso, uv per angolo in metri, ang angolo oltre cui lo spigolo resta vivo."""
    def __init__(s,v,t,e=None,uv=None,ang=52,grana=None):
        s.v=np.asarray(v,float); s.t=np.asarray(t,int).reshape(-1,3); s.e=np.zeros(len(s.t)) if e is None else np.asarray(e,float); s.ang=ang; s.uv=s.proietta(grana) if uv is None else np.asarray(uv,float)
    def norm(s): a,b,c=[s.v[s.t[:,i]] for i in range(3)]; return np.cross(b-a,c-a)
    def proietta(s,g=None):
        P=s.v; d=np.ptp(P,0); g=int(np.argmax(d)) if g is None else g; n=np.abs(s.norm()); ax=np.argmax(n+np.array([1e-9,0,0]),1); uv=np.zeros((len(s.t),3,2)); o=RS.rand(2)*3
        for a in range(3):
            m=ax==a; q=[i for i in range(3) if i!=a]; u=g if g in q else q[0]; w=[i for i in q if i!=u][0]; uv[m,:,0]=P[s.t[m]][...,u]+o[0]; uv[m,:,1]=P[s.t[m]][...,w]+o[1]
        return uv
    def mv(s,c=(0,0,0),r=(0,0,0),k=1.):
        k=np.broadcast_to(np.asarray(k,float),(3,)); v=(s.v*k)@eu(r).T+np.asarray(c,float); t=s.t[:,[0,2,1]] if np.prod(k)<0 else s.t; uv=s.uv[:,[0,2,1]] if np.prod(k)<0 else s.uv; return Me(v,t,s.e,uv,s.ang)
def un(L):
    """Unisce piu' maglie."""
    L=[m for m in L if m is not None]; o=0; v=[];t=[]
    for m in L: v.append(m.v); t.append(m.t+o); o+=len(m.v)
    return Me(np.concatenate(v),np.concatenate(t),np.concatenate([m.e for m in L]),np.concatenate([m.uv for m in L]),max(m.ang for m in L))
def orienta(v,t):
    """Facce verso l'esterno di un solido chiuso e stellato attorno al centro."""
    a,b,c=[v[t[:,i]] for i in range(3)]; n=np.cross(b-a,c-a); m=((a+b+c)/3-v.mean(0)); f=(n*m).sum(1)<0; t[f]=t[f][:,[0,2,1]]; return t
def sca(w,h,d,c=(0,0,0),s=None,r=(0,0,0),g=None):
    """Scatola smussata: misure intere, centro c."""
    H=V3(w,h,d)/2; s=min(.010,min(w,h,d)*.18) if s is None else s; id={}; v=[]; t=[]; e=[]
    def p(x,ax): k=(tuple(x),ax); return id.setdefault(k,(v.append([x[i]*(H[i]-(0 if i==ax else s)) for i in range(3)]),len(v)-1)[1]) if k not in id else id[k]
    for ax in range(3):
        i,j=(ax+1)%3,(ax+2)%3
        for q in(-1,1):
            def P(a,b): x=[0,0,0]; x[ax]=q; x[i]=a; x[j]=b; return p(x,ax)
            A=[P(-1,-1),P(1,-1),P(1,1),P(-1,1)]; t+=[[A[0],A[1],A[2]],[A[0],A[2],A[3]]]; e+=[0,0]
        for q in(-1,1):
            for k in(-1,1):
                def P(a,f): x=[0,0,0]; x[ax]=a; x[i]=q; x[j]=k; return p(x,f)
                A=[P(-1,i),P(1,i),P(1,j),P(-1,j)]; t+=[[A[0],A[1],A[2]],[A[0],A[2],A[3]]]; e+=[1,1]
    for x in(-1,1):
        for y in(-1,1):
            for z in(-1,1): t.append([p([x,y,z],0),p([x,y,z],1),p([x,y,z],2)]); e.append(1)
    v=np.array(v); t=orienta(v,np.array(t)); m=Me(v,t,e,grana=g); return m.mv(c,r)
def fil(P,r=.004,n=6,chiusi=False,cap=True,up=(0,1,0)):
    """Tubo o filo lungo una polilinea."""
    P=np.asarray(P,float); m=len(P); r=np.broadcast_to(np.asarray(r,float),(m,)); T=np.roll(P,-1,0)-np.roll(P,1,0) if chiusi else np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12; u=np.asarray(up,float); u=u-T[0]*(u@T[0])
    if np.linalg.norm(u)<1e-3: u=V3(1,0,0)-T[0]*T[0][0]
    if np.linalg.norm(u)<1e-3: u=V3(0,0,1)-T[0]*T[0][2]
    a=np.linspace(0,2*np.pi,n,endpoint=False)+(np.pi/n if n==4 else 0); v=[]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    for i in range(m): u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u); w=np.cross(T[i],u); v.append(P[i]+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    v=np.concatenate(v); t=[]; uv=[]; R=2*np.pi*r.mean()
    for i in range(m if chiusi else m-1):
        k=(i+1)%m
        for j in range(n):
            l=(j+1)%n; A,B_,C,D=i*n+j,i*n+l,k*n+l,k*n+j; y0,y1=L[i],L[i+1] if i+1<m else L[i]+np.linalg.norm(P[0]-P[-1]); x0,x1=j/n*R,(j+1)/n*R; t+=[[A,B_,C],[A,C,D]]; uv+=[[[y0,x0],[y0,x1],[y1,x1]],[[y0,x0],[y1,x1],[y1,x0]]]
    if cap and not chiusi:
        for i,q in((0,1),(m-1,0)):
            for j in range(1,n-1): f=[i*n,i*n+j,i*n+j+1]; f=f[::-1] if q else f; t.append(f); uv.append([[0,0],[r[i],0],[0,r[i]]])
    o=RS.rand(2); return Me(v,t,None,np.array(uv)+o,ang=max(52,360/n+4))
def tor(pr,n=24,c=(0,0,0),r=(0,0,0),arco=360.,cop=True):
    """Tornio attorno a Y: profilo [(raggio, y)] dal basso in alto; uno spigolo del profilo resta vivo se e' netto."""
    pr=np.asarray(pr,float); ch=arco>=360; a=np.radians(np.linspace(0,arco,n,endpoint=not ch)); v=np.concatenate([np.stack([q*np.cos(a),np.full(n,y),q*np.sin(a)],1) for q,y in pr]); t=[]; uv=[]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; R=pr[:,0].max()*math.radians(arco)
    for i in range(len(pr)-1):
        for j in range(n if ch else n-1):
            l=(j+1)%n; A,B_,C,D=i*n+j,i*n+l,(i+1)*n+l,(i+1)*n+j; x0,x1=j/n*R,(j+1)/n*R; t+=[[A,C,B_],[A,D,C]]; uv+=[[[x0,L[i]],[x1,L[i+1]],[x1,L[i]]],[[x0,L[i]],[x0,L[i+1]],[x1,L[i+1]]]]
    v=np.asarray(v); t=np.array(t); uv=np.array(uv)
    ok=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)>1e-10; return Me(v,t[ok],None,uv[ok]+RS.rand(2),ang=max(40,360/n+4)).mv(c,r)
def cil(r,h,n=20,c=(0,0,0),rot=(0,0,0),s=None):
    """Cilindro pieno smussato lungo Y, centro c."""
    s=min(.004,r*.2,h*.2) if s is None else s; return tor([(0,-h/2),(r-s,-h/2),(r,-h/2+s),(r,h/2-s),(r-s,h/2),(0,h/2)],n,c,rot)
def est(pr,L,c=(0,0,0),r=(0,0,0),s=0.,cap=True):
    """Estrude un profilo chiuso [(x,y)] antiorario lungo Z, lunghezza L, centrato. s smussa gli spigoli del profilo."""
    pr=[V3(*p) for p in pr]
    if s:
        q=[]
        for i,p in enumerate(pr): a,b=pr[i-1]-p,pr[(i+1)%len(pr)]-p; la,lb=np.linalg.norm(a),np.linalg.norm(b); k=min(s,la*.4,lb*.4); q+=[(p+a/la*k,1),(p+b/lb*k,0)]
    else: q=[(p,0) for p in pr]
    n=len(q); v=np.array([[*p,z] for z in(-L/2,L/2) for p,_ in q]); t=[];e=[];uv=[]; per=np.r_[0,np.cumsum([np.linalg.norm(q[(i+1)%n][0]-q[i][0]) for i in range(n)])]
    for i in range(n): j=(i+1)%n; t+=[[i,j,j+n],[i,j+n,i+n]]; e+=[q[i][1] if s else 0]*2; uv+=[[[0,per[i]],[0,per[i+1]],[L,per[i+1]]],[[0,per[i]],[L,per[i+1]],[L,per[i]]]]
    if cap:
        for f in tessellate_polygon([[Vector((*p,0)) for p,_ in q]]):
            f=list(f); a,b,c_=[q[i][0] for i in f]; f=f if (b[0]-a[0])*(c_[1]-a[1])-(b[1]-a[1])*(c_[0]-a[0])>0 else f[::-1]; t.append([i+n for i in f]); t.append(f[::-1]); e+=[0,0]; uv+=[[list(q[i][0]) for i in f],[list(q[i][0]) for i in f[::-1]]]
    m=Me(v,t,e,np.array(uv)+RS.rand(2)); return m.mv(c,r)
def fog(fn,nu,nv,sp=0.,ang=60,uvm=None):
    """Foglio: fn(u,v)->punto, u e v in 0..1; sp lo rende doppio con quello spessore."""
    U,W=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv)); P=np.array([fn(a,b) for a,b in zip(U.ravel(),W.ravel())],float); t=[]
    for j in range(nv-1):
        for i in range(nu-1): a=j*nu+i; t+=[[a,a+1,a+nu+1],[a,a+nu+1,a+nu]]
    uv=None if uvm is None else np.array([[[uvm[0]+(uvm[2]-uvm[0])*U.ravel()[k],uvm[1]+(uvm[3]-uvm[1])*W.ravel()[k]] for k in f] for f in t]); m=Me(P,t,None,uv,ang)
    if sp: n=np.zeros_like(P); q=m.norm(); [np.add.at(n,m.t[:,i],q) for i in range(3)]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; m=un([m,Me(P-n*sp,m.t[:,[0,2,1]],None,m.uv[:,[0,2,1]],ang)])
    return m
ST=json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'..','src','stampe.json')))
def telaio(w,h,pr,c=(0,0,0)):
    """Cornice a quarantacinque gradi attorno a un vano w x h: pr = profilo [(quanto in fuori dal vano, quanto sporge)]."""
    v=[];t=[];n=len(pr)
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)): v+=[(sx*(w/2+a),sy*(h/2+a),b) for a,b in pr]
    for k in range(4):
        for i in range(n-1): a,b=k*n+i,((k+1)%4)*n+i; t+=[[a,b+1,b],[a,a+1,b+1]]
    m=Me(np.array(v,float),t); d=m.norm()[:,2].sum(); m=m if d>0 else Me(m.v,m.t[:,[0,2,1]]); return m.mv(c)
def bugna(w,h,c,p=.022,b=.07):                                                     # pannello con bugna rilevata: battente, scarpa, campo piano
    v=[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)]+[(x*(w/2-b),y*(h/2-b),p) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; t=[[4,5,6],[4,6,7]]
    for k in range(4): j=(k+1)%4; t+=[[k,j,4+j],[k,4+j,4+k]]
    return Me(np.array(v,float),t,ang=8).mv(c)
def st(nome,w,h,c,r=(0,0,0),u=(0,1)):
    """Adesivo: rettangolo piatto rivolto a +Z con la figura `nome` di src/stampe.json."""
    x,y,a,b=[q/2048 for q in ST[nome][:4]]; x0,x1=x+a*u[0],x+a*u[1]; v=V3(-1,-1,0)*V3(w/2,h/2,1),V3(1,-1,0)*V3(w/2,h/2,1),V3(1,1,0)*V3(w/2,h/2,1),V3(-1,1,0)*V3(w/2,h/2,1); q=[[x0,y+b],[x1,y+b],[x1,y],[x0,y]]; return Me(v,[[0,1,2],[0,2,3]],None,[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]).mv(c,r)
def da(o,ang=60,uvk=None):
    """Da oggetto Blender (kit.py) a maglia."""
    from kit import mod,bakemods,pts
    mod(o,'TRIANGULATE'); bakemods(o); f=np.empty(len(o.data.polygons)*3,np.int32); o.data.polygons.foreach_get('vertices',f); return Me(pts(o),f.reshape(-1,3),None,uvk,ang)

def spezza(m,L):
    """Divide i triangoli grandi: servono vertici dove l'occlusione cambia."""
    for _ in range(12):
        v,t=m.v,m.t; E=np.linalg.norm(v[t]-v[np.roll(t,-1,1)],axis=2); A=np.linalg.norm(m.norm(),axis=1); mx=E.max(1); big=(mx>L)&(A/np.maximum(mx,1e-9)>.07)
        if not big.any(): return m
        S={}; key=lambda a,b:(a,b) if a<b else (b,a)
        for i in np.nonzero(big)[0]: k=int(E[i].argmax()); S.setdefault(key(t[i,k],t[i,(k+1)%3]),None)
        nv=list(v)
        for k in S: S[k]=len(nv); nv.append((v[k[0]]+v[k[1]])/2)
        T=[];e=[];U=[]
        for i,f in enumerate(t):
            q=[(f,m.uv[i])]
            while q:
                f_,u=q.pop(); d=[(np.linalg.norm(nv[f_[k]]-nv[f_[(k+1)%3]]),k) for k in range(3) if key(int(f_[k]),int(f_[(k+1)%3])) in S]
                if not d: T.append(f_); e.append(m.e[i]); U.append(u); continue
                k=max(d)[1]; a,b,c=f_[k],f_[(k+1)%3],f_[(k+2)%3]; ua,ub,uc=u[k],u[(k+1)%3],u[(k+2)%3]; h=S[key(int(a),int(b))]; uh=(ua+ub)/2; q+=[(np.array([a,h,c]),np.array([ua,uh,uc])),(np.array([h,b,c]),np.array([uh,ub,uc]))]
        m=Me(np.array(nv),np.array(T),e,np.array(U),m.ang)
    return m
def srgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
TRASP=('plastica','stampe','cose','quadro','smalto','led','luce','rossa','gelida','velo')
class Pezzo:   # fila=(asse,passo): il pezzo si ripete accostato, l'occlusione conta anche i vicini
    def __init__(s,terra=True,fit=.55,raggi=36,R=.7,fila=None): s.fila=fila; s.P=[]; s.terra=terra; s.fit=fit; s.raggi=raggi; s.R=R
    def __call__(s,m,mat,tinta='#ffffff',ruv=1.,us=1.,sp=1.,occ=True,fit=None):
        m=un(m) if isinstance(m,list) else m; s.P.append((m,mat,tinta,ruv,us,sp,occ,fit)); return s
    def cuoci(s):
        """Normali pesate, occlusione, usura, sporco; restituisce {materiale: (p,n,uv,aux,col,idx)}."""
        Q=[]; VV=[];FF=[];o=0
        for m,mat,ti,ruv,us,sp,occ,fit in s.P:
            m=spezza(m,fit or s.fit) if mat not in('stampe','led','rossa','luce','prodotti','ombra','cose','quadro','smalto') else m; Q.append(m)
            if occ and mat not in TRASP: VV.append(m.v); FF.append(m.t+o); o+=len(m.v)
        V=np.concatenate(VV or [np.zeros((3,3))]); F=np.concatenate(FF or [np.array([[0,1,2]])])
        if s.fila: k=len(V); d=np.zeros(3); d[s.fila[0]]=s.fila[1]; V=np.concatenate([V,V+d,V-d]); F=np.concatenate([F,F+k,F+2*k])
        if s.terra: k=len(V); a,b=V.min(0)-3,V.max(0)+3; V=np.concatenate([V,[[a[0],-.002,a[2]],[b[0],-.002,a[2]],[b[0],-.002,b[2]],[a[0],-.002,b[2]]]]); F=np.concatenate([F,[[k,k+2,k+1],[k,k+3,k+2]]])
        T=BVHTree.FromPolygons([Vector(p) for p in V],F.tolist()); out={}
        g=np.random.RandomState(1); u,w=(np.arange(s.raggi)+.5)/s.raggi,(np.arange(s.raggi)*.618034)%1; D0=np.stack([np.sqrt(u)*np.cos(2*np.pi*w),np.sqrt(u)*np.sin(2*np.pi*w),np.sqrt(1-u)],1)
        for m,(_,mat,ti,ruv,us,sp,occ,fit) in zip(Q,s.P):
            if mat=='ombra': continue                                 # solo per fare ombra: non finisce nel gioco
            fn=m.norm(); A=np.linalg.norm(fn,axis=1); un_=fn/np.maximum(A,1e-14)[:,None]; inc=[[] for _ in m.v]
            for i,f in enumerate(m.t): [inc[k].append(i) for k in f]
            ca=math.cos(math.radians(m.ang)); N=np.zeros((len(m.t),3,3))
            for i,f in enumerate(m.t):
                for c,k in enumerate(f): L=np.array(inc[k]); L=L[un_[L]@un_[i]>ca]; N[i,c]=fn[L].sum(0) if len(L) else fn[i]
            N/=np.linalg.norm(N,axis=2)[...,None]+1e-14; C=dict(); ix=np.zeros((len(m.t),3),int); rows=[]
            for i,f in enumerate(m.t):
                if A[i]<1e-12: ix[i]=-1; continue
                for c,k in enumerate(f):
                    q=(k,*np.round(N[i,c]*40).astype(int),*np.round(m.uv[i,c]*2e4).astype(int),int(m.e[i]))
                    if q not in C: C[q]=len(rows); rows.append((k,N[i,c],m.uv[i,c],m.e[i]))
                    ix[i,c]=C[q]
            ix=ix[ix[:,0]>=0]; ao=np.ones(len(rows)); di=np.zeros(len(rows)); cache={}
            if mat not in TRASP:
                for i,(k,n,_,_) in enumerate(rows):
                    q=(k,*np.round(n*8).astype(int))
                    if q not in cache:
                        a=V3(1,0,0) if abs(n[0])<.8 else V3(0,1,0); x=np.cross(n,a); x/=np.linalg.norm(x); y=np.cross(n,x); p=Vector(m.v[k]+n*.0015); h=0.;d=0.
                        for r in D0@np.stack([x,y,n]):
                            z=T.ray_cast(p,Vector(r),s.R)[3]
                            if z is not None: h+=(1-z/s.R)**.8; d+=z<.07
                        cache[q]=(1-h/s.raggi,d/s.raggi)
                    ao[i],di[i]=cache[q]
            aux=np.stack([np.clip(ao**1.15,.05,1),np.array([r[3] for r in rows])*us,np.clip(di*1.7*sp,0,1),np.full(len(rows),min(1.,.5*ruv))],1); col=np.tile(srgb(ti),(len(rows),1)); L=out.setdefault(mat,[[],[],[],[],[],[],0])
            L[0].append(m.v[[r[0] for r in rows]]); L[1].append(np.array([r[1] for r in rows])); L[2].append(np.array([r[2] for r in rows])); L[3].append(aux); L[4].append(col); L[5].append(ix+L[6]); L[6]+=len(rows)
        return {k:[np.concatenate(x) for x in v[:6]] for k,v in out.items()}
def lineare(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def scrivi(D,path):
    """Un file solo: indice JSON e blocchi di numeri compatti (16 bit per posizioni e UV)."""
    J={};B=bytearray()
    def raw(a):
        while len(B)%4: B.append(0)
        o=len(B); B.extend(a.tobytes()); return o
    for n,p in D.items():
        J[n]=[]
        for m,(v,nn,uv,aux,col,ix) in p.items():
            o=v.min(0); s=np.maximum(np.ptp(v,0),1e-6); us=max(1e-3,float(np.abs(uv).max())); big=len(v)>65535
            J[n].append(dict(m=m,v=len(v),t=len(ix),o=np.round(o,5).tolist(),s=np.round(s,5).tolist(),us=round(us,5),big=int(big),p=raw(np.round((v-o)/s*65535).astype(np.uint16)),n=raw(np.round(nn*127).astype(np.int8)),u=raw(np.round(uv/us*32767).astype(np.int16)),a=raw(np.round(np.clip(aux,0,1)*255).astype(np.uint8)),k=raw(np.round(np.sqrt(lineare(col))*255).astype(np.uint8)),i=raw(ix.astype(np.uint32 if big else np.uint16))))
    j=json.dumps(J,separators=(',',':')).encode(); open(path,'wb').write(struct.pack('<I',len(j))+j+b'\0'*(-len(j)%4)+bytes(B))
