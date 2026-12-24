"""Umani realistici: base mesh, morph e pelli MakeHuman (CC0), portati sullo scheletro delle animazioni.

Variabili d'ambiente: MH_DATA = cartella makehuman/data del repo MakeHuman,
MH_ASSETS = pacchetto makehuman_system_assets_cc0 estratto.
"""
from kit import *
import json, functools
from posa import AP, JA, JT, toA, toT
D=os.environ.get('MH_DATA','/home/user/makehumancommunity/makehuman/makehuman/data')
A=os.environ.get('MH_ASSETS','/tmp/claude-0/s/846333777859/scratchpad/mh/sys')
def readobj(f):
    v,t,F,T,g,cur=[],[],[],[],{},None
    for l in open(f):
        p=l.split()
        if not p: continue
        if p[0]=='v': v.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': t.append([float(x) for x in p[1:3]])
        elif p[0]=='g': cur=p[1]
        elif p[0]=='f': q=[x.split('/') for x in p[1:]]; g.setdefault(cur,[]).append(len(F)); F.append([int(x[0])-1 for x in q]); T.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in q])
    return np.array(v),np.array(t) if t else np.zeros((1,2)),F,T,g
@functools.lru_cache(None)
def base(): return readobj(D+'/3dobjs/base.obj')
@functools.lru_cache(None)
def target(n):
    I,V=[],[]
    for l in open(f'{D}/targets/{n}.target'):
        if l[0]=='#': continue
        p=l.split()
        if len(p)==4: I.append(int(p[0])); V.append([float(x) for x in p[1:]])
    return np.array(I,int),np.array(V).reshape(-1,3)
@functools.lru_cache(None)
def rig():
    d=json.load(open(D+'/rigs/default.mhskel')); w=json.load(open(D+'/rigs/default_weights.mhw'))['weights']; return d,w
MAPB=dict(root='pelvis',spine05='pelvis',spine04='spine_01',spine03='spine_02',spine02='spine_03',spine01='spine_03',neck01='neck_01',neck02='neck_01',neck03='neck_01')
def mapb(b):
    s=b.split('.'); q='_l' if s[-1]=='L' else '_r'; n=s[0]
    if n in MAPB: return MAPB[n]
    for a,c in(('breast','spine_03'),('pelvis','pelvis'),('clavicle','clavicle'),('shoulder','upperarm'),('upperarm','upperarm'),('lowerarm','lowerarm'),('wrist','hand'),('metacarpal','hand'),('finger','hand'),('upperleg','thigh'),('lowerleg','calf'),('foot','foot'),('toe','ball')):
        if n.startswith(a): return c if c in('spine_03','pelvis') else c+q
    return 'Head'
def rot_between(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c+1e-9)
def axrot(ax,t):
    ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
class Human:
    def __init__(s,sex='male',age=0.,weight=0.,muscle=0.,height=0.,race='caucasian',skin=None,morph={},grip=1.,photo=None,size=1.,collo=.012):
        V,s.uv,s.F,s.T,s.g=base(); V=V.copy(); s.sex=sex
        def add(n,k):
            if abs(k)>1e-4: i,d=target(n); V[i]+=d*k
        for ag,ka in(('young',1-age),('old',age)):
            add(f'macrodetails/{race}-{sex}-{ag}',ka)
            for mu,km in(('averagemuscle',1-abs(muscle)),('maxmuscle' if muscle>0 else 'minmuscle',abs(muscle))):
                for we,kw in(('averageweight',1-abs(weight)),('maxweight' if weight>0 else 'minweight',abs(weight))):
                    add(f'macrodetails/universal-{sex}-{ag}-{mu}-{we}',ka*km*kw)
                    if height: add(f'macrodetails/height/{sex}-{ag}-{mu}-{we}-{"maxheight" if height>0 else "minheight"}',ka*km*kw*abs(height))
        for n,k in morph.items():
            # 'lr:' applica il morph a entrambi i lati
            if n.startswith('lr:'): d,f=n[3:].rsplit('/',1); add(f'{d}/l-{f}',k); add(f'{d}/r-{f}',k)
            elif n.startswith('ex:'):
                f=n[3:]
                for q in ([f.replace('*',z) for z in('left','right')] if '*' in f else [f]): add(f'expression/units/{race}/{q}',k)
            else: add(n,k)
        s.V0=V*.1; s.VJ=s.V0; s.skinf=skin; s.info=None
        if photo: import face; s.V0,s.info=face.warp(s.V0,photo,size)
        s.collo=collo; s.pose(grip)
    # -------------------------------------------------- posa a T sul rig di gioco
    def pose(s,grip):
        V=s.V0; d,w=rig(); J=lambda n:s.VJ[d['joints'][n]].mean(0); hd=lambda b:J(d['bones'][b]['head']); tl=lambda b:J(d['bones'][b]['tail'])
        W=np.zeros((len(V),len(BN)),np.float32); fing={}
        for b,l in w.items():
            a=np.array(l); 
            if not len(a): continue
            i=a[:,0].astype(int); np.add.at(W,(i,BN.index(mapb(b))),a[:,1])
            if b.startswith('finger'): x=np.zeros(len(V)); x[i]=a[:,1]; fing[b]=x
        # le guance e la bocca vanno tutte sulla testa; i vertici di aiuto senza pesi ereditano dal corpo
        nb=max(max(s.F[i]) for i in s.g['body'])+1; bad=W.sum(1)<1e-3
        if bad.any():
            from scipy.spatial import cKDTree
            ok=np.nonzero(~bad[:nb])[0]; W[bad]=W[ok[cKDTree(V[ok]).query(V[bad])[1]]]
        W/=W.sum(1)[:,None]; s.nb=nb
        B0={n:i for i,n in enumerate(BN)}; tgt=lambda n:RIGP[n]
        sh,hp=hd('upperarm01.L'),hd('upperleg01.L'); s.k=k=(tgt('upperarm_l')[1]-tgt('thigh_l')[1])/(sh[1]-hp[1])
        tors=(W[:nb,[B0[x] for x in('pelvis','spine_01','spine_02','spine_03')]].sum(1)>.6); TV=V[:nb][tors]
        TV=s.VJ[:nb][tors]
        def mid(y): q=TV[np.abs(TV[:,1]-y)<.02]; return (q[:,2].min()+q[:,2].max())/2
        M=np.zeros((len(BN),3,4)); T=np.eye(3)
        def aff(b,hs,ht,L): M[B0[b],:,:3]=L; M[B0[b],:,3]=ht-L@hs
        # busto: solo scala verticale a tratti e centratura in profondita'
        ys=[hp[1],hd('spine03')[1],hd('spine02')[1],hd('spine01')[1],hd('neck01')[1],hd('head')[1]]; f=lambda y:np.interp(y,[hp[1],sh[1]],[.932,1.441]); yt=[f(y) for y in ys[:4]]+[1.482,1.565+s.collo]; names=['pelvis','spine_01','spine_02','spine_03','neck_01']
        for i,n in enumerate(names):
            sy=(yt[i+1]-yt[i])/(ys[i+1]-ys[i]); z0=mid(ys[i]) if i<4 else hd('neck01')[2]; z1=mid(min(ys[i+1],ys[3])) if i<3 else (hd('neck01')[2] if i==3 else hd('head')[2]); za,zb=[-.010,-.010,-.010,-.012,-.022,-.008][i:i+2]; L=np.diag([k,sy,k]); L[2,1]=((zb-za)-(z1-z0)*k)/(ys[i+1]-ys[i]); aff(n,V3(0,ys[i],z0),V3(0,yt[i],za),L)
        aff('Head',hd('head'),V3(0,1.565+s.collo,-.008),np.eye(3)*k*1.04)
        for sd,S in(('l','L'),('r','R')):
            x=1 if S=='L' else -1; H=lambda n:hd(f'{n}.{S}')
            def seg(b,hs,ts,ht,tt,tw=0.):
                a,c=ts-hs,tt-ht; R=rot_between(a,c); u=c/np.linalg.norm(c); r=np.linalg.norm(c)/np.linalg.norm(a); R=axrot(u,tw)@R; aff(b,hs,ht,(np.eye(3)*k+(r-k)*np.outer(u,u))@R); return R
            su,el,wr=H('upperarm01'),H('lowerarm01'),H('wrist'); tu,te,th=tgt('upperarm_'+sd),tgt('lowerarm_'+sd),tgt('hand_'+sd)
            cl=H('clavicle'); clt=M[B0['spine_03'],:,:3]@cl+M[B0['spine_03'],:,3]; seg('clavicle_'+sd,cl,su,clt,tu)
            idx,pk,md=H('finger2-1'),H('finger5-1'),H('finger3-1'); dh=md-wr; tm=V3(x*.1,0,0); R=rot_between(dh,tm); ac=R@(idx-pk); tw=math.atan2(-ac[1],ac[2])*(-1 if 0 else 1); ux=V3(1,0,0); best=min((tw,-tw),key=lambda q:-(axrot(ux,q)@ac)[2]); full=best*x
            seg('upperarm_'+sd,su,el,tu,te,full*.15); seg('lowerarm_'+sd,el,wr,te,th,full*.6); a=axrot(ux,best)@R; aff('hand_'+sd,wr,th,a*k)
            hpj,kn,an=H('upperleg01'),H('lowerleg01'),H('foot'); seg('thigh_'+sd,hpj,kn,tgt('thigh_'+sd),tgt('calf_'+sd)); seg('calf_'+sd,kn,an,tgt('calf_'+sd),tgt('foot_'+sd)); aff('foot_'+sd,an,tgt('foot_'+sd),np.eye(3)*k); aff('ball_'+sd,an,tgt('foot_'+sd),np.eye(3)*k)
        s.M,s.W=M,W; s.P=s.lbs(V,W); H4=np.concatenate([M,np.tile([[[0,0,0,1.]]],(len(M),1,1))],1); s.PA=np.einsum('nb,bij,nj->ni',W,(AP@H4)[:,:3],np.concatenate([V,np.ones((len(V),1))],1)); s.nofist=s.P.copy()
        # pugno: dita chiuse attorno a un manico lungo Z
        if grip:
            pj=lambda b,e:(M[B0['hand_'+('l' if b.endswith('L') else 'r')]]@np.append((hd if e==0 else tl)(b),1))
            gr=grip if isinstance(grip,tuple) else (grip,grip)     # (destra, sinistra)
            for S,x,grip in(('L',1,gr[1]),('R',-1,gr[0])):
                for n in range(2,6):
                    c=(0,0,-1.); acc=[]
                    for q,deg in((1,(62,66,68,70)[n-2]),(2,88),(3,48)): acc.append((f'finger{n}-{q}.{S}',math.radians(deg)*grip,V3(0,0,-x)))
                    s.curl(acc,fing,pj)
                s.curl([(f'finger1-1.{S}',math.radians(34)*grip,V3(0,.15*x,x)),(f'finger1-2.{S}',math.radians(38)*grip,V3(0,.55*x,x)),(f'finger1-3.{S}',math.radians(52)*grip,V3(0,.9*x,.6*x))],fing,pj)
        fm=np.linalg.norm(s.P-s.nofist,axis=1)>1e-6          # le dita seguono la mano: stessa chiusura in posa di bind
        for sd,x in(('l',1),('r',-1)): k=fm&(s.P[:,0]*x>0); s.PA[k]=(np.concatenate([s.P[k],np.ones((k.sum(),1))],1)@AP[B0['hand_'+sd]].T)[:,:3]
        # il deltoide della base e' alto e piatto: spalle che scendono, come nella foto
        P0=s.PA; x=np.abs(P0[:,0]); g=lambda a,b,q:(lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1)); s.PA=P0.copy(); s.PA[:,1]-=np.interp(x,[.075,.09,.10,.11,.13,.15,.17,.19,.21,.23,.25,.27,.31],[0,.005,.011,.018,.023,.032,.036,.033,.031,.030,.028,.018,0])*g(1.27,1.44,P0[:,1])
        s.measure()
    def curl(s,chain,fing,pj):
        T=np.eye(4); Ts=[]
        for b,t,ax in chain: h=(T@np.append(pj(b,0),1))[:3]; R=np.eye(4); R[:3,:3]=axrot(T[:3,:3]@ax,t); R[:3,3]=h-R[:3,:3]@h; T=R@T; Ts.append((fing[b],T.copy()))
        ws=np.minimum(sum(w for w,_ in Ts),1.); out=s.P*(1-ws)[:,None]; tot=sum(w for w,_ in Ts)+1e-9
        for w,T in Ts: out+=((s.P@T[:3,:3].T+T[:3,3])*(w/tot*ws)[:,None])
        s.P=out
    def lbs(s,V,W): return np.einsum('nb,bij,nj->ni',W,s.M,np.concatenate([V,np.ones((len(V),1))],1))
    # -------------------------------------------------- misure per sartoria e accessori
    def measure(s):
        P,W=s.P[:s.nb],s.W[:s.nb]; ix=BN.index; arm=W[:,[ix(x+q) for q in('_l','_r') for x in('upperarm','lowerarm','hand')]].sum(1)>.45; hdm=W[:,ix('Head')]>.5; T=[]; body=~arm&~hdm
        for y in(.80,.86,.92,.98,1.04,1.10,1.16,1.22,1.28,1.34,1.40,1.45,1.49):
            q=P[body&(np.abs(P[:,1]-y)<.022)]; q=q[np.abs(q[:,0])<(.30 if y<1.36 else .16)]; T.append((y,np.abs(q[:,0]).max(),q[:,2].max()+.01,-.01-q[:,2].min()))
        s.TORSO=T; H=P[hdm]; s.top=H[:,1].max(); s.hw=np.percentile(np.abs(H[(H[:,1]>s.top-.09)][:,0]),99.5); s.back=H[:,2].min(); e=s.P[[i for f in s.g['joint-l-eye'] for i in s.F[f]]].mean(0); s.eye=e
        fr=H[(np.abs(H[:,0])<.012)]; s.nose=fr[fr[:,2].argmax()]; s.chin=fr[(fr[:,1]<s.nose[1]-.045)&(fr[:,2]>.03)][:,1].min(); s.hz=(H[H[:,1]>e[1]+.03][:,2].min()+H[H[:,1]>e[1]+.03][:,2].max())/2; s.hd=(H[H[:,1]>e[1]+.03][:,2].max()-H[H[:,1]>e[1]+.03][:,2].min())/2
        def sec(bone,ax,st,lo):
            r=[]; m=W[:,ix(bone[0])]+W[:,ix(bone[1])]>.5
            for a in st: q=next(k for k in(P[m&(np.abs(P[:,ax]-a)<e)] for e in(.022,.035,.06)) if len(k)>5); c=q.mean(0); o=[i for i in range(3) if i!=ax]; r.append((a,*[(q[:,i].min()+q[:,i].max())/2 for i in range(3)],max((q[:,i].max()-q[:,i].min())/2 for i in o)))
            return r
        s.ARM=sec(('upperarm_l','lowerarm_l'),0,(.22,.27,.33,.40,.466,.53,.60,.67,.72),0); s.LEG=sec(('thigh_l','calf_l'),1,(.80,.72,.64,.56,.50,.42,.34,.26,.18,.13),0)
    # -------------------------------------------------- estrazione di mesh
    def part(s,keep,lev=1,lo_tris=2000,name='pelle',**k):
        """Porzione di corpo con la UV e la pelle originali. keep(P,W)->maschera di vertici."""
        m=np.zeros(len(s.P),bool); m[:s.nb]=keep(s.P[:s.nb],s.W[:s.nb]); fs=[i for i in s.g['body'] if all(m[j] for j in s.F[i])]
        p=s.piece(s.PA,s.W,s.uv,[s.F[i] for i in fs],[s.T[i] for i in fs],lev,lo_tris,s.skinf,**k); p.space='A'; return p
    def piece(s,P,W,uv,F,T,lev,tris,img,**k):
        used=np.unique(np.concatenate([np.array(f) for f in F])); mp=-np.ones(len(P),int); mp[used]=np.arange(len(used)); o=obj(P[used],[[mp[j] for j in f] for f in F]); o.data.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate([uv[t] for t in T]).astype(np.float32).ravel())
        from scipy.spatial import cKDTree
        tr=cKDTree(P[used]); Wu=W[used]
        def w(Q): d,i=tr.query(Q,k=4); q=1/(d+1e-4)**2; return (Wu[i]*(q/q.sum(1)[:,None])[:,:,None]).sum(1)
        lo=copy(o); 
        if lev: sub(o,lev)
        mod(lo,'TRIANGULATE'); bakemods(lo); n=len(lo.data.polygons)
        if n>tris: mod(lo,'DECIMATE',ratio=tris/n,use_symmetry=False); bakemods(lo)
        k.setdefault('color',lambda P,N:np.ones((len(P),3))); k.setdefault('w',w); p=Piece(o,tris,lo=lo,**k); p.image=img; return p
    def proxy(s,f):
        """Adatta un accessorio .mhclo (occhi, denti, capelli) al volto modellato."""
        L=open(f).read().splitlines(); dr=os.path.dirname(f); sc=np.ones(3); R=[]; on=False; V=s.V0*10
        for l in L:
            p=l.split()
            if not p or l[0]=='#': continue
            if p[0]=='obj_file': of=p[1]
            elif p[0] in('x_scale','y_scale','z_scale'): a='xyz'.index(p[0][0]); sc[a]=abs(V[int(p[1]),a]-V[int(p[2]),a])/float(p[3])
            elif p[0]=='verts': on=True
            elif on:
                if p[0].lstrip('-').isdigit(): R.append([float(x) for x in p] if len(p)>=6 else [float(p[0])]*3+[1,0,0,0,0,0])
                elif R: on=False
        R=np.array(R); I=R[:,:3].astype(int); w=R[:,3:6]; off=R[:,6:9]*sc if R.shape[1]>=9 else 0
        v=(V[I]*w[:,:,None]).sum(1)+off; Wp=(s.W[I]*w[:,:,None]).sum(1); Wp=np.clip(Wp,0,None); Wp/=Wp.sum(1)[:,None]; _,uv,F,T,_=readobj(os.path.join(dr,of)); return s.lbs(v*.1,Wp),Wp,uv,F,T
RIGP=None
def _rig():
    global RIGP
    import struct
    from glb import skeleton
    n,ibm=skeleton(); RIGP={b:np.linalg.inv(ibm[i].reshape(4,4).T.astype(float))[:3,3] for i,b in enumerate(BN)}
_rig()
SKIN=lambda a,c,s:next(f'{A}/skins/{a}_{c}_{s}/{x}' for x in os.listdir(f'{A}/skins/{a}_{c}_{s}') if x.endswith('.png'))
