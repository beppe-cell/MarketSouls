"""Ultimo passo sui modelli prima di tools/optimize.mjs: nessuna stoffa buca quella che la copre. python tools/blender/strati.py nome [...]; legge assets/hi/<nome>.glb e scrive assets/hi/strati/<nome>.glb.

La stoffa coperta rientra finche' non ha aria, anche dove a riposo aveva gia' scavalcato chi dovrebbe coprirla, e nel disegno perde sempre (_CLOTH z). I pesi non si toccano: gli strati si accordano in cottura (kit.py, strati); rifarlo qui li stirava (maglie.cjs).
Fuori dalla regola: la pelle, le maniche, i pezzi rigidi. Quello che resta coperto lontano dal bordo non si vede in nessuna posa: tolto."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from muta import *
import bpy  # rende disponibile mathutils
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
HI=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/hi/')
RESTA=((.30,.018),(9,.050))      # fino a questa quota, quanta stoffa coperta resta dal bordo in dentro: alle caviglie poca, al busto cinque centimetri
SFUMA=((.30,.030),(9,.060))      # fino a questa quota, in quanti metri oltre il bordo si torna ai pesi propri
SCAVALCA=.030                    # fin dove si cerca una stoffa scavalcata
ARIA=.005                        # metri fra i due strati
GIA=('direttore',)               # gia' accordato da mostro.py, tabella SOTTO
def per(t,y): r=np.full(len(y),t[-1][1]); r[y<t[0][0]]=t[0][1]; return r
TESSUTO=dict(umarell={9:2,14:1},volantini={16:1},anguria={9:1},gattara={6:2,7:1})   # capi rimasti senza tipo di stoffa (kit.py, FAB): niente trama, e ombra piena dove l'orlo era coperto
ALZA=dict(direttore=((16,17,18),.05,.006,(14,15))) # pezzi rigidi da alzare (strati, su, in fuori) e capi che le gambe possono sollevare fin lassu': l'orologio sulla pancia stava dove sale la coscia (src/legs.js lo solleva del resto)
CARTE=dict(umarell=(14,),volantini=(16,))  # fogli montati al rovescio: si vedeva il retro, col testo specchiato
def raddrizza(g,p,S,quali):
    """Ogni foglio che guarda verso il corpo si specchia attorno al proprio asse: stessa sagoma, dritto in fuori, testo leggibile."""
    from scipy.sparse.csgraph import connected_components
    A=p['attributes']; P,N=g.vista(A['POSITION']),g.vista(A['NORMAL']); F=np.array(g.vista(p['indices'])).reshape(-1,3).astype(int); n=len(P); e=np.concatenate([F[:,:2],F[:,1:]]); k=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)[1]; fatti=0
    for c in set(k[np.isin(S,quali)]):
        i=np.nonzero(k==c)[0]; Q=P[i].astype(float); o=Q.mean(0); m=N[i,:3].astype(float).mean(0); m/=np.linalg.norm(m)+1e-9
        if m@np.array([o[0],0,o[2]])>0: continue
        _,_,V=np.linalg.svd(Q-o); a=V[0] if abs(V[0][1])<abs(V[1][1]) else V[1]; P[i]=Q-2*((Q-o)@a)[:,None]*a; N[i,:3]=-N[i,:3].astype(np.int16) if N.dtype.kind=='i' else -N[i,:3]; fatti+=1
    print('  fogli raddrizzati',fatti)
def gambe(P,X,nm,S,pelle):
    """Sotto il cavallo ogni gamba del calzone segue la sua coscia e basta: un resto di peso dell'altra tira punte dall'orlo quando si corre. Le gonne, che passano da una gamba all'altra, non si toccano."""
    L=[[i for i,k in enumerate(nm) if k in('thigh_'+s,'calf_'+s,'foot_'+s,'ball_'+s)] for s in 'lr']
    for a in set(S):
        q=(S==a)&~pelle; z=q&(np.abs(P[:,0])<.012)
        if q.sum()<200 or P[q,1].min()>.62 or not z.any(): continue
        y0=P[z,1].min()
        if y0<.60: continue                   # gonna: in mezzo arriva fino in fondo
        f=np.clip((y0+.015-P[:,1])/.10,0,1); f=f*f*(3-2*f)*q
        for io,altra,s in((0,1,1),(1,0,-1)): k=q&(P[:,0]*s>0); t=X[np.ix_(k,L[altra])]*f[k][:,None]; X[np.ix_(k,L[altra])]-=t; X[np.ix_(k,L[io])]+=t[:,[0,1,2,3][:len(L[io])]]
    return X
def strati(g,nome):
    nm=[g.nomi[i] for i in g.J]; br=[i for i,k in enumerate(nm) if k.startswith(('upperarm','lowerarm','hand','clavicle','fore'))]
    for m in g.j['meshes']:
        for p in m['primitives']:
            if g.j['materials'][p['material']]['name']!='body': continue
            A=p['attributes']; VP,VN,Vj,Vw,Vc=[g.vista(A[k]) for k in('POSITION','NORMAL','JOINTS_0','WEIGHTS_0','_CLOTH')]; P=VP.astype(float); N=VN[:,:3].astype(float); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; c=Vc.astype(float)*(255 if Vc.dtype.kind=='f' else 1); S=np.round(c[:,2]).astype(int)//8; mosso=(c[:,0]>8)|(c[:,3]>0); pelle=c[:,1]<30; F=np.array(g.vista(p['indices'])).reshape(-1,3).astype(int); S0=S; basso=np.array([P[S==a,1].max()<.30 if (S==a).any() else False for a in range(32)]); S=np.where(basso[S],S-40,S); fs=S[F[:,0]]; scarpe=S<0;      # le scarpe sono modellate per ultime, ma stanno sotto l'orlo dei calzoni
            duri=gruppi(g,p)[0]>=0
            X=np.zeros((len(P),len(nm))); np.add.at(X,(np.repeat(np.arange(len(P)),4),Vj.ravel().astype(int)),Vw.ravel().astype(float)); X/=X.sum(1)[:,None]; X0=X.copy(); X=gambe(P,X,nm,S,pelle)
            if nome in ALZA: s_,su,fu_,ca=ALZA[nome]; k=np.isin(S0,s_); VP[k,1]+=su; VP[k,2]+=fu_; k=np.isin(S0,ca); y=VP[k,1]; Vc[k,3]=np.maximum(Vc[k,3],102*np.clip((1.15-y)/.06,0,1)*(y<1.15)); P=VP.astype(float)
            for a,t in TESSUTO.get(nome,{}).items(): Vc[S0==a,1]=t*60
            if nome in CARTE: raddrizza(g,p,S0,CARTE[nome]); P=VP.astype(float); N=VN[:,:3].astype(float); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
            _,k0,u=np.unique(np.round(np.c_[P*5000,S[:,None]]),axis=0,return_index=True,return_inverse=True); u=u.ravel(); n=len(k0); Q=P[k0].copy(); M=N[k0]; W=X[k0].copy(); cop=np.zeros(n,bool); sotto=np.zeros(n,bool); cambia=(np.abs(X-X0).sum(1)>.004)[k0]; Sk=S[k0]; fermi=pelle[k0]|duri[k0]|scarpe[k0]; U=u[F]
            E=np.concatenate([U[:,:2],U[:,1:],U[:,[0,2]]]); E=np.unique(np.sort(E,1),axis=0); E=E[E[:,0]!=E[:,1]]; l=np.linalg.norm(Q[E[:,0]]-Q[E[:,1]],axis=1)+1e-7; G=coo_matrix((l,(E[:,0],E[:,1])),(n,n)).tocsr(); pass
            for a in sorted(set(S))[::-1]:                 # da fuori a dentro: chi sta sotto si regola su chi e' gia' a posto
                fu=U[fs>a]; io=np.nonzero(Sk==a)[0]
                if not len(fu): continue
                b=BVHTree.FromPolygons(Q.tolist(),fu.tolist()); fm=mosso[k0][fu].any(1); gap=np.zeros(n); ok=np.zeros(n,bool)
                for v in io:
                    h=b.ray_cast(Vector(Q[v]+M[v]*.0005),Vector(M[v]),.035)
                    if h[0] is None or np.dot(h[1],M[v])<=.3: h=b.ray_cast(Vector(Q[v]),Vector(-M[v]),SCAVALCA); segno=-1     # gia' fuori da chi dovrebbe coprirla
                    else: segno=1
                    if h[0] is None or np.dot(h[1],M[v])<=.3: continue
                    gap[v]=segno*h[3]; ok[v]=sotto[v]=True; cop[v]=not fm[h[2]]     # sotto un lembo che ondeggia si rientra e basta: niente si toglie
                if nome in GIA or not ok.any(): continue
                D,_,so=dijkstra(G,directed=False,indices=np.nonzero(ok)[0],min_only=True,return_predecessors=True,limit=.07); z=np.isfinite(D)&(Sk==a)&~fermi; z=np.nonzero(z)[0]; f=1-np.clip(D[z]/per(SFUMA,Q[z][:,1]),0,1); f=f*f*(3-2*f); x=np.clip((W[z][:,br].sum(1)-.10)/.25,0,1); f*=1-x*x*(3-2*x)
                r=np.zeros(n); r[z]=np.maximum(0,ARIA-gap[so[z]])*f; g0=np.maximum(1,np.bincount(E.ravel(),minlength=n))
                for _ in range(4): y=np.zeros(n); np.add.at(y,E[:,0],r[E[:,1]]); np.add.at(y,E[:,1],r[E[:,0]]); r=np.maximum(r,.5*r+.5*y/g0)*(Sk==a)*~fermi      # senza scalini, e mai meno di quanto serve
                r*=1-np.clip((W[:,br].sum(1)-.10)/.25,0,1); Q-=M*r[:,None]; z=np.union1d(z,np.nonzero(r>1e-5)[0]); f=np.ones(len(z)); cambia[z]|=f>.01
            t=cambia[u]; W=W[u]; o=np.argsort(-W,axis=1)[:,:4]; V=np.take_along_axis(W,o,1); V/=V.sum(1)[:,None]; V=np.round(V*255); V[:,0]+=255-V.sum(1); Vj[t]=o[t]; Vw[t]=V[t]; VP[t]=Q[u][t]; k=np.nonzero(sotto[u]&(Vc[:,2]%8<6)&~pelle)[0] if Vc.dtype.kind!='f' else []; Vc[k,2]=S0[k]*8+6      # e nel disegno perde sempre contro chi la copre
            d=dijkstra(G,directed=False,indices=np.nonzero(~cop)[0],min_only=True); via=(cop&(d>per(RESTA,Q[:,1])))[U].all(1); T=F[~via].ravel(); a=g.j['accessors'][p['indices']]; V=g.vista(p['indices']).reshape(-1); V[:len(T)]=T; a['count']=len(T); print(nome,'rientrati',int(t.sum()),'punti, tolti',int(via.sum()),'triangoli su',len(F),flush=True)
if __name__=='__main__':
    os.makedirs(HI+'strati',exist_ok=True)
    for n in sys.argv[1:]: g=Glb(f'{HI}{n}.glb'); strati(g,n); g.salva(f'{HI}strati/{n}.glb')
