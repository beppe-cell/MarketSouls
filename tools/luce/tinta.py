"""Secondo passo di cuoci.py: porta la luce calcolata sui valori del gioco e scrive assets/ui/luce.webp. Da solo, dopo un calcolo gia' fatto: python tools/luce/tinta.py cartella

In ogni stanza la media resta quella decisa a mano (mappa delle plafoniere, bakeLight in src/world.js). Il calcolo dice dove, di che colore e da che parte.
CONTRASTO e COLORE accentuano lo scarto dalla media della stanza: con 1 e 1 si ha il risultato fisico, che accanto alla luce diretta del gioco si nota appena."""
import sys,os,json
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
CONTRASTO,COLORE,STANZA,MAX=1.35,1.9,.8,4.
Y=np.array([.3,.55,.15]); W,L,NY=136,124,6; H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../')
def scrivi(D):
    G=json.load(open(D+'/mondo.json')); c=np.load(D+'/cotto.npz'); b0,b1,B0,buono=c['b0'],c['b1'],c['B0'],c['buono']; X0,Z0=G['X0'],G['Z0']; gx=X0+.5+np.arange(W); gz=Z0+.5+np.arange(L); R=G['rooms']; nomi=list(R); st=-np.ones((W,L),int)
    for k,nm in enumerate(nomi): x0,x1,z0,z1=R[nm]['r']; st[((gx>x0)&(gx<x1))[:,None]&((gz>z0)&(gz<z1))[None]]=k
    for d in G['doors']: x0,x1,z0,z1=d['r']; st[((gx>x0-.5)&(gx<x1+.5))[:,None]&((gz>z0-.5)&(gz<z1+.5))[None]&(st<0)]=len(nomi)
    lm=np.zeros((W,L))
    for f in G['fix']:
        if f['on']: dx,dz=gx[:,None]-f['x'],gz[None]-f['z']; d2=dx**2/(2.2 if f['lx'] else 1)+dz**2/(1 if f['lx'] else 2.2); lm+=np.maximum(0,1-np.sqrt(d2)/5.5)**2*.6*f.get('k',1)
    li=.30+1.25*np.minimum(1,lm*170/255); b=b0.reshape(W,NY,L,3); B=buono.reshape(W,NY,L); vivi=B0.reshape(W,NY,L)&((b@Y)>1e-5); C=np.zeros_like(b); lum=np.maximum(b@Y,1e-6); cr=b/lum[...,None]
    for k in range(len(nomi)+1):
        m=np.repeat((st==k)[:,None],NY,1)
        if not m.any(): continue
        u=m&B; u[:,3:]=False; u[:,0]=False; q=b[u]; med=q.mean(0); g=med@Y; mc=med/g; t=mc**STANZA; t/=t@Y; t=1+(t-1)*min(1,.42/max(1e-6,np.abs(t-1).max())); ob=li[st==k].mean(); a=np.clip(lum[m]/g,.02,8)**CONTRASTO; norma=(np.clip(lum[u]/g,.02,8)**CONTRASTO).mean(); a=np.minimum(a/norma,3.2); a=.16+.84*a; x=np.clip(cr[m]/np.maximum(mc,1e-3),.3,3.3)**COLORE*t; x/=(x@Y)[:,None]; C[m]=ob*a[:,None]*x; z=C[u]@Y/ob; print(f"  {(nomi+['porte'])[k]:12} tinta {np.round(t,2)} media {ob*z.mean():.2f} (voluta {ob:.2f}) fra {np.percentile(z,5):.2f} e {np.percentile(z,95):.2f}")
    # i muri fra le stanze prendono il valore dei punti vicini, altrimenti la lettura sfumata scurirebbe le pareti
    V=vivi&(C.sum(-1)>0); dz=np.einsum('nac,c->na',b1,Y).reshape(W,NY,L,3)/lum[...,None]/3; l=np.linalg.norm(dz,axis=-1,keepdims=True); dz*=np.minimum(1,.95/np.maximum(l,1e-6)); dz[~V]=0; C[~V]=0
    def sfuma(X,w,s): p=gaussian_filter(w.astype(float),s); return np.stack([gaussian_filter(X[...,k]*w,s) for k in range(3)],-1)/np.maximum(p,1e-6)[...,None],p
    C1,p=sfuma(C,V,(.5,.3,.5)); D1,_=sfuma(dz,V,(.5,.3,.5)); C1[~V]=0; D1[~V]=0; N=V.copy()
    for _ in range(2):
        s0=np.zeros_like(C1); s1=np.zeros_like(D1); w=np.zeros(N.shape)
        for ax,sh in((0,1),(0,-1),(2,1),(2,-1),(1,1),(1,-1)): k=np.roll(N,sh,ax)*1.; s0+=np.roll(C1,sh,ax)*k[...,None]; s1+=np.roll(D1,sh,ax)*k[...,None]; w+=k
        n=~N&(w>0); C1[n]=s0[n]/w[n][:,None]; D1[n]=s1[n]/w[n][:,None]; N|=n
    q0=np.round(np.sqrt(np.clip(C1/MAX,0,1))*85)*3; q1=np.round((D1*.5+.5)*51)*5; q1[~N]=130; im=np.concatenate([q0,q1],1).transpose(1,2,0,3).reshape(-1,W,3).clip(0,255).astype(np.uint8); f=H+'assets/ui/luce.webp'; Image.fromarray(im).save(f,lossless=True,quality=100,method=6,exact=True); print(im.shape,os.path.getsize(f)//1024,'KB, oltre il massimo',round(float((C1>MAX).mean()*100),2),'%')
if __name__=='__main__': scrivi(sys.argv[1])
