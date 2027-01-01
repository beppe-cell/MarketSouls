"""Distende i pesi della schiena in un GLB gia' cotto (assets/hi): dove due zone vicine seguono ossa diverse la stoffa si strappa nei colpi larghi.
uso: python tools/blender/ammorbidisci.py file.glb x0,x1,y0,y1,z0,z1 [giri]      poi node tools/optimize.mjs nome
Lavora sul capo piu' grande che sta nella zona (e sulla sua metà speculare); gli strati sopra e sotto prendono i pesi del punto piu' vicino, cosi' si muovono insieme."""
import sys,os,json,struct
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
def fai(f,z,giri=14):
    b=bytearray(open(f,'rb').read()); lj=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+lj]); o=20+lj+8
    def vista(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; ty={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']]; n={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        assert 'extensions' not in v and v.get('byteStride',0) in(0,n*ty().itemsize),'file compresso: usare assets/hi'
        return np.ndarray((a['count'],n),ty,b,o+v.get('byteOffset',0)+a.get('byteOffset',0))
    p=next(p for p in j['meshes'][0]['primitives'] if j['materials'][p['material']]['name']=='body'); A=p['attributes']; P,J,W=vista(A['POSITION']),vista(A['JOINTS_0']),vista(A['WEIGHTS_0']); F=vista(p['indices']).reshape(-1,3).astype(int); nb=len(j['skins'][0]['joints'])
    _,u=np.unique(np.round(P*5000),axis=0,return_inverse=True); u=u.ravel(); E=u[F]; n=u.max()+1; E=np.concatenate([E[:,[0,1]],E[:,[1,2]],E[:,[2,0]]]); lv=connected_components(coo_matrix((np.ones(len(E)),E.T),(n,n)),directed=False)[1]
    Q=np.zeros((n,3)); Q[u]=P; X=np.zeros((len(P),nb)); np.add.at(X,(np.repeat(np.arange(len(P)),4),J.ravel().astype(int)),W.ravel().astype(float)); X/=X.sum(1)[:,None]; Y=np.zeros((n,nb)); Y[u]=X
    # quanto un punto e' dentro la zona, con 6 cm di passaggio dolce
    ax=np.abs(Q[:,0]); d=np.max([z[0]-ax,ax-z[1],z[2]-Q[:,1],Q[:,1]-z[3],z[4]-Q[:,2],Q[:,2]-z[5]],0); k=np.clip(1-d/.06,0,1); k=k*k*(3-2*k)
    capo=np.bincount(lv[k>.5]).argmax(); c=lv==capo; M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); L=np.linalg.norm(Q[E[:,0]]-Q[E[:,1]],axis=1)
    M=coo_matrix((np.r_[L,L]+1e-5,(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); M=diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1e-9))@M; Z=Y.copy()
    for _ in range(giri): Z=Z+(k*c*.7)[:,None]*(M@Z-Z)
    t=cKDTree(Q[c]); dd,i=t.query(Q); rig=np.array([np.ptp(Y[lv==q],0).max()<.02 for q in range(lv.max()+1)])[lv]; vic=~c&(k>0)&(dd<.03)&~rig; Z[vic]+=((Z[c]-Y[c])[i[vic]])*np.clip(1-dd[vic]/.03,0,1)[:,None]
    Z=np.clip(Z,0,1); tocca=(np.abs(Z-Y).max(1)>1e-4)[u]; X=Z[u][tocca]; I=np.argsort(-X,1)[:,:4]; w=np.take_along_axis(X,I,1); w/=w.sum(1)[:,None]; mu=255 if W.dtype==np.uint8 else 1
    if mu>1: w=np.round(w*255); w[:,0]+=255-w.sum(1)
    J[tocca]=I; W[tocca]=w; open(f,'wb').write(b); print(os.path.basename(f),'punti cambiati',int(tocca.sum()),'di',len(P))
ZONE=dict(scaffalista='0.05,0.30,1.08,1.42,-.25,.02',scaffalista2='0.05,0.30,1.08,1.42,-.25,.02',wanda='0.0,0.30,1.08,1.42,-.25,.04')   # zone gia' scelte (non il Direttore ne' Nando: li' gli strati si scambiano di posto): chiamato col solo nome, da tools/personaggio.sh
if __name__=='__main__':
    n=sys.argv[1]; f=n if n.endswith('.glb') else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','assets','hi',n+'.glb'); z=sys.argv[2] if len(sys.argv)>2 else ZONE.get(n)
    if z: fai(f,[float(x) for x in z.split(',')],int(sys.argv[3]) if len(sys.argv)>3 else 24)
