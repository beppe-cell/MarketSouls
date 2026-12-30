"""Controllo delle compenetrazioni: python tools/blender/compenetra.py nome [...] [--ott]   (--ott: modelli alleggeriti)

Per ogni clip prende i punti degli strati interni coperti in posa di riposo e conta quelli che escono dallo strato che li copriva piu' di quanto arretrano in profondita' nel gioco (kit.py, profondita): sotto quella soglia non si vedono."""
import sys,os,json,struct,math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy  # rende disponibile mathutils
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/')
def leggi(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n]),b[28+n:]
def acc(j,d,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride',0); z=np.dtype(t).itemsize*k
    r=np.frombuffer(d,t,a['count']*k,o).reshape(-1,k) if not s or s==z else np.stack([np.frombuffer(d,t,k,o+s*q) for q in range(a['count'])])
    return r.astype(float)/np.iinfo(t).max if a.get('normalized') else r
def qm(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def qx(a,b): x,y,z,w=a; X,Y,Z,W=b; return np.array([w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z])
cj=lambda q:q*np.array([-1,-1,-1,1.])
class Clip:
    J,D=leggi(A+'anims.glb'); N=[n.get('name') for n in J['nodes']]
    def __init__(s,nome):
        s.nome=nome; a=next(a for a in s.J['animations'] if a['name']==nome); s.c=[(s.N[c['target']['node']],c['target']['path'],acc(s.J,s.D,a['samplers'][c['sampler']]['input'])[:,0],acc(s.J,s.D,a['samplers'][c['sampler']]['output'])) for c in a['channels']]; s.d=max(t[-1] for _,_,t,_ in s.c)
    def __call__(s,t):
        r={}
        for n,p,T,V in s.c:
            i=int(np.clip(np.searchsorted(T,t)-1,0,max(0,len(T)-2))); k=min(i+1,len(T)-1); f=np.clip((t-T[i])/max(1e-6,T[k]-T[i]),0,1); a,b=V[i].astype(float),V[k].astype(float)
            if p=='rotation': b=b if a@b>0 else -b; q=a*(1-f)+b*f; q/=np.linalg.norm(q)
            else: q=a*(1-f)+b*f
            r[n,p]=q
        r['clip','nome']=s.nome; return r
VACUI=('pensionato','pensionata','volantini','bigodini','umarell','anguria','vedova','reclamo','gattara','assaggi')
TERRA=('Knockback','Roll','Death','Lay','Kneel','Colto','Morte')
class Modello:
    spalle=True; gobba=0.; passo=0.
    def __init__(s,f):
        s.passo=float(os.path.basename(f)[:-4] in VACUI+('nando',)); s.gonna=os.path.basename(f)[:-4] in('pensionata','bigodini','vedova','gattara'); s.j,d=leggi(f); j=s.j; s.n=j['nodes']; s.par={c:i for i,n in enumerate(s.n) for c in n.get('children',[])}; s.ix={n.get('name'):i for i,n in enumerate(s.n)}; m=next(m for m in j['meshes'] for p in m['primitives'] if j['materials'][p['material']]['name']=='body'); p=next(p for p in m['primitives'] if j['materials'][p['material']]['name']=='body'); a=p['attributes']; sk=j['skins'][0]; s.J=sk['joints']; s.I=acc(j,d,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
        s.P=acc(j,d,a['POSITION']).astype(float); s.N=acc(j,d,a['NORMAL']).astype(float); s.ji=acc(j,d,a['JOINTS_0']).astype(int); s.w=acc(j,d,a['WEIGHTS_0']).astype(float); s.w/=s.w.sum(1)[:,None]; s.F=acc(j,d,p['indices']).reshape(-1,3).astype(int); c=acc(j,d,a['_CLOTH']).astype(float); c=c/255 if c.max()>1 else c; s.C=c; z=np.round(c[:,2]*255).astype(int); due=j['meshes'][0].get('extras',{}).get('arretra')==2; s.strato=z//8 if due else np.round(z/10).astype(int); s.arr=z%8*.005 if due else z*0.; s.gambe(); s.cor=acc(j,d,a['_COR'])[:,:3]*2.5 if '_COR' in a and '--lineare' not in sys.argv else None
    def mondo(s,pose=None):
        M={}; R=[]; pose=dict(pose or {})
        if pose and s.spalle:                    # spalle rilassate, come src/shoulders.js
            rq=lambda b:np.array(s.n[s.ix[b]].get('rotation',[0,0,0,1.]),float); tr=lambda b:np.array(s.n[s.ix[b]]['translation'],float); D=np.pi/180; sst=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
            i=s.ix['spine_03']; Q=np.array([0,0,0,1.])
            while True:
                Q=qx(np.array(s.n[i].get('rotation',[0,0,0,1.]),float),Q)
                if i not in s.par: break
                i=s.par[i]
            Rt=qm(Q).T; up,fw,sd=Rt@[0,1,0],Rt@[0,0,1],Rt@[1,0,0]
            for q,k in(('l',1),('r',-1)):
                kc,ku=('clavicle_'+q,'rotation'),('upperarm_'+q,'rotation'); c=pose.get(kc,rq(kc[0])); u=pose.get(ku,rq(ku[0])); d=tr('upperarm_'+q); d/=np.linalg.norm(d); f=tr('lowerarm_'+q); f/=np.linalg.norm(f); v=qm(c)@d; a=qm(c)@qm(u)@f; e=np.arcsin(np.clip(v@up,-1,1)); lift=np.arccos(np.clip(-a@up,-1,1)); g=.10+.8*sst(55*D,125*D,lift); E0=-16*D
                z0=np.arctan2(v@fw,k*(v@sd)); z1=z0+max(0,-20*D-z0)*.85*(1-sst(60*D,120*D,lift)); t=E0+(e-E0)*g if e>E0 else e
                if t!=e or z1!=z0: w=(sd*k*np.cos(z1)+fw*np.sin(z1))*np.cos(t)+up*np.sin(t); z=np.append(np.cross(v,w),1+v@w); z/=np.linalg.norm(z); c2=qx(z,c); u=qx(cj(c2),qx(c,u)); c=c2
                o=np.arctan2(k*(a@sd),-a@up)
                if -20*D<o<70*D: z=(-k*max(0,o)*.30+k*(3*D if getattr(s,'L',None) else 0))*(1-sst(35*D,70*D,o))*(1-sst(45*D,80*D,lift)); u=qx(cj(c),qx(np.append(fw*np.sin(z/2),np.cos(z/2)),qx(c,u)))
                pose[kc]=c; pose[ku]=u
        if pose and s.gobba:                     # gobba, come hunch() in src/shoulders.js
            def su(b):
                i=s.par[s.ix[b]]; Q=np.array([0,0,0,1.])
                while True:
                    Q=qx(np.array(s.n[i].get('rotation',[0,0,0,1.]),float),Q)
                    if i not in s.par: return qm(Q).T@np.array([1.,0,0])
                    i=s.par[i]
            C=dict(spine_01=.10,spine_02=.62,spine_03=.80,neck_01=.38,Head=-1.36); aa=lambda v,a:np.append(v*np.sin(a/2),np.cos(a/2)); g0=lambda b:pose.get((b,'rotation'),np.array(s.n[s.ix[b]].get('rotation',[0,0,0,1.]),float))
            for b,k in C.items(): pose[b,'rotation']=qx(aa(su(b),k*s.gobba),g0(b))
            for q in 'lr': c,u=g0('clavicle_'+q),g0('upperarm_'+q); pose['upperarm_'+q,'rotation']=qx(cj(c),qx(aa(su('clavicle_'+q),-1.52*s.gobba),qx(c,u)))
        if pose and s.passo and not any(t in str(pose.get(('clip','nome'),'')) for t in TERRA):   # passo da anziano, come src/stance.js
            X_=.58 if s.gonna and 'Loop' not in str(pose.get(('clip','nome'),'')) else .78; O_,L_,B_=min(.62,X_*.8),.82,.72; mor=lambda x,a,b:x if x<=a else a+(b-a)*(1-math.exp((a-x)/(b-a))); un=lambda v:v/np.linalg.norm(v)
            loc=lambda b,w:np.array(pose.get((b,w),s.n[s.ix[b]].get(w,[0,0,0,1.] if w=='rotation' else [0,0,0.])),float)
            def cat(b):
                i=s.ix[b]; r_=[]
                while True:
                    r_.append(s.n[i].get('name'))
                    if i not in s.par: return r_[::-1]
                    i=s.par[i]
            def dove(b):
                T_,Q=np.zeros(3),np.array([0,0,0,1.])
                for c in cat(b): T_=T_+qm(Q)@(loc(c,'translation') if c!='root' else np.zeros(3)); Q=qx(Q,loc(c,'rotation'))
                return T_,Q
            def mira(b,a,c): z=np.append(np.cross(a,c),1+a@c); z=un(z); Q=dove(cat(b)[-2])[1]; pose[b,'rotation']=qx(cj(Q),qx(z,qx(Q,loc(b,'rotation'))))
            G=[[dove(x+q)[0] for x in('thigh_','calf_','foot_')]+[dove('foot_'+q)[1],q] for q in 'lr']; y=dove('pelvis')[0]; su_=s.passo*(L_-mor(L_-y[1],0,L_-B_)-y[1] if y[1]<L_ else 0); d=(G[0][2]-G[1][2])*[1,0,1]; w=np.linalg.norm(d); k_=s.passo*(1-mor(w,O_,X_)/w)/2 if w>O_ else 0
            if su_>1e-4 or k_>1e-4:
                tp,Qp=dove(cat('pelvis')[-2]); pose['pelvis','translation']=qm(Qp).T@(y+[0,su_,0]-tp)
                for (A_,K_,F_,Qf,q),g_ in zip(G,(-1,1)):
                    F_=F_+d*k_*g_; l1,l2=np.linalg.norm(loc('calf_'+q,'translation')),np.linalg.norm(loc('foot_'+q,'translation')); u=K_-A_; A_=A_+[0,su_,0]; v=F_-A_; e=min(np.linalg.norm(v),(l1+l2)*.998); v=un(v); h=(l1*l1+e*e-l2*l2)/(2*l1*e); K_=A_+v*h*l1+un(u-v*(u@v))*math.sqrt(max(0,1-h*h))*l1
                    mira('thigh_'+q,un(u),un(K_-A_)); mira('calf_'+q,un(dove('foot_'+q)[0]-K_),un(A_+v*e-K_)); pose['foot_'+q,'rotation']=qx(cj(dove('calf_'+q)[1]),Qf)
        if pose:                                 # torsione distribuita, come src/twist.js
            for q in 'lr':
                b='lowerarm_'+q; r=np.array(s.n[s.ix[b]].get('rotation',[0,0,0,1.]),float); h=np.array(s.n[s.ix['hand_'+q]]['translation'],float); h/=np.linalg.norm(h); dq=qx(cj(r),pose.get((b,'rotation'),r)); k=dq[:3]@h; tw=np.append(h*k,dq[3]); tw=tw/np.linalg.norm(tw) if np.linalg.norm(tw)>1e-5 else np.array([0,0,0,1.]); tw=-tw if tw[3]<0 else tw; f0=qx(r,qx(dq,cj(tw))); me=tw+np.array([0,0,0,1.]); me/=np.linalg.norm(me); pose['fore0_'+q,'rotation']=f0; pose['fore1_'+q,'rotation']=qx(f0,me)
        def g(i):
            if i in M: return M[i]
            n=s.n[i]; k=n.get('name'); m=np.eye(4); t=pose.get((k,'translation'),n.get('translation',[0,0,0])) if k!='root' else [0,0,0]; m[:3,:3]=qm(pose.get((k,'rotation'),n.get('rotation',[0,0,0,1])))*np.array(pose.get((k,'scale'),n.get('scale',[1,1,1]))); m[:3,3]=t; M[i]=g(s.par[i])@m if i in s.par else m; return M[i]
        return np.array([g(i) for i in s.J]),{s.n[i].get('name'):g(i) for i in s.J}
    def gambe(s):
        e=s.j['meshes'][0].get('extras',{}); s.nomi=['']+e.get('strati',[]); s.L=[(b,np.array([x,y,z]),r) for b,x,y,z,r in e['gambe']] if 'gambe' in e else None
    def posa(s,pose,spinta=True):
        G,B=s.mondo(pose); K=G@s.I; M=np.einsum('nk,nkij->nij',s.w,K[s.ji]); P=np.einsum('nij,nj->ni',M[:,:3,:3],s.P)+M[:,:3,3]; N=np.einsum('nij,nj->ni',M[:,:3,:3],s.N)
        if s.cor is not None:                    # centri di rotazione, come src/skin.js
            Q=np.array([list(Matrix(k[:3,:3].tolist()).to_quaternion()) for k in K])[:,[1,2,3,0]]; q=Q[s.ji]; g=np.where((q*q[:,:1]).sum(2)<0,-1,1); q=(q*(g*s.w)[...,None]).sum(1); q/=np.linalg.norm(q,axis=1)[:,None]; r=lambda v:v+2*np.cross(q[:,:3],np.cross(q[:,:3],v)+q[:,3:]*v)
            P=np.einsum('nij,nj->ni',M[:,:3,:3],s.cor)+M[:,:3,3]+r(s.P-s.cor); N=r(s.N)
        N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        k=np.nonzero(s.C[:,3]>0)[0]
        if spinta and s.L and len(k):
            U=[(B[b][:3,:3]@c+B[b][:3,3],r) for b,c,r in s.L]; p=P[k].copy()
            def vicino(p):
                cs=[];Rs=[]
                for i in(0,1,3,4): (x,r0),(y,r1)=U[i],U[i+1]; ab=y-x; h=np.clip((p-x)@ab/(ab@ab),0,1); cs.append(x+ab*h[:,None]); Rs.append(r0+(r1-r0)*h)
                return cs,Rs
            D=s.P[k]*[1,0,1]+[0,0,.01]; D/=np.maximum(np.linalg.norm(D,axis=1),1e-4)[:,None]; D=np.einsum('nij,nj->ni',M[k][:,:3,:3],D) if s.cor is None else D+2*np.cross(q[k][:,:3],np.cross(q[k][:,:3],D)+q[k][:,3:]*D); D/=np.linalg.norm(D,axis=1)[:,None]   # verso di fuori del telo, senza le pieghe
            mg=.007+s.C[k,3]*.04-.003*((N[k]*D).sum(1)<0)
            for _ in range(3):
                cs,Rs=vicino(p); t=np.zeros(len(p))
                for c,R in zip(cs,Rs): v=c-p; al=(v*D).sum(1); pe=np.linalg.norm(v-D*al[:,None],axis=1); r_=R+mg; t=np.maximum(t,al+np.where(pe<r_*.7071,np.sqrt(np.maximum(0,r_*r_-pe*pe)),r_*1.4142-pe))
                p=p+D*t[:,None]
            g=p-P[k]; n=np.linalg.norm(g,axis=1); f=np.clip((1-s.P[k,1])/.1,0,1); f=f*f*(3-2*f); P[k]+=g*(np.minimum(1,.35/np.maximum(n,1e-4))*f)[:,None]
        return P,N
def albero(P,F): return BVHTree.FromPolygons(P.tolist(),F.tolist())
GOBBA=float(next((a[8:] for a in sys.argv if a.startswith('--gobba=')),.4))
CLIP=[('Stanco_Idle_Loop',(.0,.5)),('Stanco_Walk_Loop',(.1,.35,.6,.85)),('Anziano_Attesa_Loop',(.1,.6)),('Anziano_Curvo_Loop',(.2,.6)),('Anziano_Passo_Loop',(.3,.8)),('Anziano_Svelto_Loop',(.1,.35,.6,.85)),('Anziano_Zoppo_Loop',(.1,.6)),('Anziano_Bastonata',(.3,.5,.7)),('Anziano_Rovescio',(.3,.52)),('Anziano_Schiaffo',(.25,.5)),('Anziano_Presa',(.34,.52)),('Anziano_Dolore',(.07,.3)),('Morte_Anziano',(.2,.45,.95)),('Idle_Loop',(.3,)),('Zombie_Walk_Fwd_Loop',(.5,)),('Jog_Fwd_Loop',(.15,.45,.7)),('Sword_Attack',(.25,.5)),('Zombie_Scratch',(.4,)),('Hit_Chest',(.4,)),('Push_Loop',(.5,)),('Roll',(.45,)),('Critico_Spalle_Punta',(.16,.35)),('Critico_Spalle_Taglio',(.19,.58)),('Risposta_Punta',(.28,.54)),('Risposta_Taglio',(.15,.55)),('Colto_Spalle',(.07,.27,.5)),('Morte_Spalle',(.95,)),('Colto_Fronte',(.5,)),('Sbilanciato',(.12,.4))]
if os.environ.get('CLIP'): CLIP=[c for c in CLIP if c[0] in os.environ['CLIP'].split(',')]
def prova(n,ott=False,spinta=True,verbo=True):
    m=Modello((os.environ.get('MODELLI') or A+('' if ott else 'hi'))+'/'+n+'.glb'); S=m.strato; fs=S[m.F[:,0]]; L=sorted(set(S)); P0,N0=m.P,m.N; cop=np.zeros(len(P0),int); T0={}
    for a in L[:-1]:
        k=fs>a; T0[a]=m.F[k]; b=albero(P0,T0[a]); i=np.nonzero(S==a)[0]
        for v in i:
            h=b.ray_cast(Vector(P0[v]+N0[v]*.0008),Vector(N0[v]),.05)
            if h[0] is not None and np.dot(h[1],N0[v])>.2: cop[v]=1
    # punti che attraversano senza portarsi dietro un vertice: centri delle facce esterne finiti sotto uno strato interno
    E={}
    for a in L[1:]:
        fi=m.F[fs==a]; k=m.F[(fs<a)]; b=albero(P0,k); c0=P0[fi].mean(1); u=N0[fi].mean(1); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; ok=[]
        for i in range(len(fi)):
            h=b.ray_cast(Vector(c0[i]-u[i]*.0008),Vector(-u[i]),.06); g=b.ray_cast(Vector(c0[i]+u[i]*.0008),Vector(u[i]),.05); ok.append(h[0] is not None and np.dot(h[1],u[i])>.2 and g[0] is None)
        if any(ok): E[a]=(fi[np.array(ok)],k)
    out={}
    for c,tt in CLIP:
        C=Clip(c); m.gobba=GOBBA*(1. if c.startswith('Stanco') else 0.)
        for t in tt:
            P,N=m.posa(C(t*C.d),spinta); bad=[]; tot=0
            for a in T0:
                i=np.nonzero((S==a)&(cop>0))[0]
                if not len(i): continue
                b=albero(P,T0[a]); tot+=len(i)
                for v in i:
                    h=b.ray_cast(Vector(P[v]+N[v]*.0008),Vector(N[v]),.12)
                    if h[0] is not None: continue
                    h=b.ray_cast(Vector(P[v]),Vector(-N[v]),.05)
                    if h[0] is not None and np.dot(h[1],N[v])>.2 and h[3]>.0015+m.arr[v]: bad.append((v,h[3]))
            for a,(fi,k) in E.items():
                b=albero(P,k); c_=P[fi].mean(1); u=N[fi].mean(1); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; tot+=len(fi)
                for i in range(len(fi)):
                    h=b.ray_cast(Vector(c_[i]),Vector(u[i]),.035)
                    if h[0] is not None and np.dot(h[1],u[i])>.35 and h[3]>.001+m.arr[k[h[2]]].min(): bad.append((fi[i,0],h[3]))
            z=np.array([P0[v] for v,_ in bad]).reshape(-1,3); out[c,t]=len(bad)/max(1,tot); 
            if verbo and len(bad)/max(1,tot)>.004: q=np.array([S[v] for v,_ in bad]); u=np.bincount(q); s_=u.argmax(); zz=z[q==s_]; print(f'  {c}@{t}: {len(bad)}/{tot} ({100*len(bad)/max(1,tot):.1f}%) max {1000*max(x for _,x in bad):.0f} mm, {m.nomi[s_] if s_<len(m.nomi) else s_}: {u[s_]} punti vicino a',np.round(np.median(zz,0),2))
    print(n,'tri',len(m.F),'coperti',int(cop.sum()),'media %.2f%% peggiore %.2f%% (%s)'%(100*np.mean(list(out.values())),100*max(out.values()),max(out,key=out.get)),'raggi gamba',[round(r,3) for *_,r in m.L] if m.L else None,flush=True); return out
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('--')]
    for n in a: prova(n,'--ott' in sys.argv,'--senza' not in sys.argv)
