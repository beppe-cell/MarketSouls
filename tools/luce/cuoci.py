"""Luce indiretta del supermercato: python tools/luce/cuoci.py cartella [raggi]     (cartella: quella scritta da esporta.cjs; serve embreex)

Un punto ogni metro, sei quote. Da ogni punto partono raggi in tutte le direzioni contro la geometria vera del gioco; dove colpiscono si calcola la luce delle
plafoniere e delle insegne (con i raggi d'ombra) piu' quella gia' rimbalzata, letta dal giro precedente: ogni giro aggiunge un rimbalzo.
Si salva la sola luce indiretta, in armoniche di primo grado: colore medio e direzione da cui arriva di piu' (assets/ui/luce.webp).
L'adattamento ai valori del gioco e il file stanno in tinta.py.
Riferimenti: Majercik e altri 2019 (DDGI), Greger e altri 1998 (irradiance volume), Hazel, "Simplifying Spherical Harmonics for Lighting" (Geomerics)."""
import sys,os,json,time
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
D=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 192; H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../'); t0=time.time(); dico=lambda *a:print(f'{time.time()-t0:5.0f}s',*a,flush=True)
G=json.load(open(D+'/mondo.json')); A=np.fromfile(D+'/mondo.bin',np.float32); n=G['n']; V=A[:n*9].reshape(-1,3,3); K=A[n*9:].reshape(-1,3); X0,Z0=G['X0'],G['Z0']; W,L=136,124; Q=.35+.88*np.arange(6); NY=len(Q)
e1,e2=V[:,1]-V[:,0],V[:,2]-V[:,0]; NN=np.cross(e1,e2); a=np.linalg.norm(NN,axis=1); ok=a>1e-9; V,K,NN=V[ok],K[ok],NN[ok]/a[ok][:,None]
sc=rs.EmbreeScene(); TriangleMesh(sc,V.astype(np.float32)); dico(len(V),'triangoli in scena')
P4=ThreadPoolExecutor(4)
def lancia(o,d,q='INTERSECT',tm=None): # embree in quattro fili
    o=o.astype(np.float32); d=d.astype(np.float32); I=np.array_split(np.arange(len(o)),max(1,min(16,len(o)//20000)))
    r=list(P4.map(lambda i:sc.run(o[i],d[i],dists=None if tm is None else tm[i].astype(np.float32),query=q),I)); return np.concatenate(r)
def urto(o,d): # triangolo e distanza
    i=lancia(o,d); m=i>=0; t=np.full(len(o),1e3); j=i[m]; nn=NN[j]; den=(nn*d[m]).sum(1); den[np.abs(den)<1e-6]=1e-6; t[m]=((V[j,0]-o[m])*nn).sum(1)/den; return i,np.maximum(t,0)
R=G['rooms']; nomi=list(R); stanza=-np.ones((W,L),int); quota=np.full((W,L),5.2); gx=X0+.5+np.arange(W); gz=Z0+.5+np.arange(L)
for k,nm in enumerate(nomi): x0,x1,z0,z1=R[nm]['r']; m=((gx>x0)&(gx<x1))[:,None]&((gz>z0)&(gz<z1))[None]; stanza[m]=k; quota[m]=R[nm]['quota']
for d in G['doors']:
    x0,x1,z0,z1=d['r']; m=((gx>x0-.5)&(gx<x1+.5))[:,None]&((gz>z0-.5)&(gz<z1+.5))[None]&(stanza<0); stanza[m]=len(nomi)
# luci: posizione, colore per intensita', asse; i tubi illuminano soprattutto in giu'
def dove(x,z):
    for nm in nomi: 
        r=R[nm]['r']
        if r[0]<=x<=r[1] and r[2]<=z<=r[3]: return R[nm]['quota']
    return 5.2
T_=[f for f in G['fix'] if f['on']]; E_=G['accesi']; lp=np.array([[f['x'],dove(f['x'],f['z'])-.82,f['z']] for f in T_]+[[q['x'],q['y'],q['z']] for q in E_]); lc=np.array([np.array(f['c'])*f.get('k',1)*14 for f in T_]+[np.array(q['c'])*q['k']*q['r']**2/(q['r']**2+2.2) for q in E_]); lu=np.array([[.7 if f['lx'] else 0,0,0 if f['lx'] else .7] for f in T_]+[[0,0,0]]*len(E_)); tubo=np.array([1]*len(T_)+[0]*len(E_)); ln=np.array([[0,-1,0]]*len(T_)+[[q.get('nx') or 0,0,q.get('nz') or 0] for q in E_],float); lum=lc@np.array([.3,.55,.15]); lp=lp+ln*.06*(1-tubo[:,None])
rng=np.random.default_rng(7); CB=2; bw,bl=W//CB,L//CB; cx=X0+(np.arange(bw)+.5)*CB; cz=Z0+(np.arange(bl)+.5)*CB; dd=(cx[:,None,None]-lp[None,None,:,0])**2+(cz[None,:,None]-lp[None,None,:,2])**2; pw=lum/(dd+6); NC=10; cand=np.argsort(-pw,2)[:,:,:NC]; cw=np.take_along_axis(pw,cand,2); cp=np.cumsum(cw,2)/cw.sum(2,keepdims=True)
def diretta(p,nn,campioni=2):
    """Irradianza diretta: due luci scelte a caso fra le dieci che contano di piu' li' vicino, con il raggio d'ombra."""
    ix=np.clip(((p[:,0]-X0)/CB).astype(int),0,bw-1); iz=np.clip(((p[:,2]-Z0)/CB).astype(int),0,bl-1); E=np.zeros((len(p),3))
    for _ in range(campioni):
        u=rng.random(len(p)); j=np.minimum((cp[ix,iz]<u[:,None]).sum(1),NC-1); l=cand[ix,iz,j]; pr=cw[ix,iz,j]/cw[ix,iz].sum(1); q=lp[l]+lu[l]*(rng.random(len(p))*2-1)[:,None]; v=q-p; r=np.linalg.norm(v,axis=1); d=v/np.maximum(r,1e-6)[:,None]; co=(d*nn).sum(1); gi=-(d*ln[l]).sum(1); em=np.where(tubo[l]==1,.18+.82*np.clip(gi,0,1),np.where(np.abs(ln[l]).sum(1)>0,np.clip(gi,0,1)*1.6,1.)); k=(co>.01)&(em>.01); f=np.zeros(len(p)); i=np.nonzero(k)[0]
        if len(i): lib=lancia(p[i]+nn[i]*.012,d[i],'OCCLUDED',np.maximum(r[i]-.14,.01)); f[i]=(lib!=0) if lib.dtype==bool else (lib<0)
        E+=lc[l]*(f*np.clip(co,0,1)*em/np.maximum(r*r,.09)/pr/campioni)[:,None]
    return E
# punti
gp=np.stack(np.meshgrid(gx,np.arange(NY),gz,indexing='ij'),-1).reshape(-1,3); gp[:,1]=Q[gp[:,1].astype(int)]; ST=np.repeat(stanza[:,None],NY,1).reshape(-1); QU=np.repeat(quota[:,None],NY,1).reshape(-1); vivo=(ST>=0)&(gp[:,1]<QU-.1); I=np.nonzero(vivo)[0]; dico(len(I),'punti,',N,'raggi')
gio=np.pi*(3-5**.5); k_=np.arange(N); y_=1-2*(k_+.5)/N; S=np.stack([np.cos(k_*gio)*np.sqrt(1-y_*y_),y_,np.sin(k_*gio)*np.sqrt(1-y_*y_)],1)
c0=np.zeros((W*NY*L,3)); c1=np.zeros((W*NY*L,3,3)); buono=np.zeros(W*NY*L,bool)
O=[];Dd=[]
pas=max(1,2_000_000//N); giri=[]
from scipy.spatial.transform import Rotation as Ro
for a in range(0,len(I),pas):
    i=I[a:a+pas]; r=Ro.random(len(i),random_state=a+1).as_matrix(); d=np.einsum('nij,kj->nki',r,S).reshape(-1,3); o=np.repeat(gp[i],N,0); h,t=urto(o,d); m=h>=0; hh=np.maximum(h,0); nn=NN[hh].copy(); dietro=(nn*d).sum(1)>0; nn[dietro]*=-1; p=o+d*t[:,None]; vis=m.copy(); tm=t.reshape(-1,N); vicini=(tm<.10).mean(1); buono[i]=vicini<.18
    E=np.zeros((len(o),3)); j=np.nonzero(vis)[0]; E[j]=diretta(p[j],nn[j]); giri.append((i,d.astype(np.float32),hh,nn.astype(np.float32),p.astype(np.float32),vis,E.astype(np.float32))); dico('raggi',a+len(i),'di',len(I))
def allarga(c,b): # i punti dentro muri e scaffali prendono la media dei vicini buoni
    X=c.reshape(W,NY,L,-1).copy(); B=b.reshape(W,NY,L).copy(); 
    for _ in range(3):
        s=np.zeros_like(X); w=np.zeros(B.shape)
        for ax,sh in((0,1),(0,-1),(2,1),(2,-1),(1,1),(1,-1)): k=np.roll(B,sh,ax).astype(float)*(1 if ax!=1 else .7); s+=np.roll(X,sh,ax)*k[...,None]; w+=k
        n_=~B&(w>0); X[n_]=s[n_]/w[n_][:,None]; B|=n_
    X[~B]=0; return X.reshape(c.shape),B.reshape(-1)
def leggi(c0,c1,p,nn): # trilineare, scostata lungo la normale
    q=p+nn*.45; f=[np.clip(q[:,0]-gx[0],0,W-1.001),np.interp(q[:,1],Q,np.arange(NY)).clip(0,NY-1.001),np.clip(q[:,2]-gz[0],0,L-1.001)]; i=[x.astype(int) for x in f]; g=[x-y for x,y in zip(f,i)]; s=np.zeros((len(p),3))
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): w=(g[0] if a else 1-g[0])*(g[1] if b else 1-g[1])*(g[2] if c else 1-g[2]); j=((i[0]+a)*NY+i[1]+b)*L+i[2]+c; s+=w[:,None]*np.maximum(0,c0[j]+2/3*np.einsum('nac,na->nc',c1[j],nn)*1.)
    return s
b0,b1=c0,c1
for giro in range(4):
    n0=np.zeros_like(c0); n1=np.zeros_like(c1)
    for i,d,h,nn,p,vis,E in giri:
        e=E+(leggi(b0,b1,p,nn) if giro else 0); rad=K[h]*e/np.pi*vis[:,None]; rr=rad.reshape(-1,N,3); dn=d.reshape(-1,N,3); n0[i]=rr.mean(1)*np.pi; n1[i]=np.einsum('nka,nkc->nac',dn,rr)/N*3*np.pi  # irradianza = c0 + 2/3 c1.n
    b0,B0=allarga(n0,buono); b1,_=allarga(n1,buono); dico('rimbalzo',giro+1,'media',(b0[I]@np.array([.3,.55,.15])).mean().round(4))
np.savez(D+'/cotto.npz',b0=b0,b1=b1,B0=B0,buono=buono)
import tinta; tinta.scrivi(D)
