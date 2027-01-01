"""Toglie la torsione ai pezzi rigidi legati all'avambraccio, in un GLB gia' cotto: ogni pezzo staccato che sta solo su lowerarm/fore0/fore1 prende un peso unico.
uso: python tools/blender/rigidi.py file.glb [--insieme=r]      --insieme=r: i pezzi del braccio destro sono un oggetto solo"""
import sys,os,json,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def correggi(f,insieme=''):
    b=bytearray(open(f,'rb').read()); lj=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+lj]); o=20+lj+8
    def vista(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; ty={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']]; n={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        assert 'extensions' not in v and v.get('byteStride',0) in(0,n*ty().itemsize),'file compresso: usare assets/hi'
        return np.ndarray((a['count'],n),ty,b,o+v.get('byteOffset',0)+a.get('byteOffset',0))
    p=next(p for p in j['meshes'][0]['primitives'] if j['materials'][p['material']]['name']=='body'); A=p['attributes']; P,J,W=vista(A['POSITION']),vista(A['JOINTS_0']),vista(A['WEIGHTS_0']); F=vista(p['indices']).reshape(-1,3).astype(int)
    nm=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]; _,u=np.unique(np.round(P*5000),axis=0,return_inverse=True); u=u.ravel(); E=u[F]; n=u.max()+1; lv=connected_components(coo_matrix((np.ones(len(E)*2),(E[:,[0,1]].ravel(),E[:,[1,2]].ravel())),(n,n)),directed=False)[1][u]; mu=W.max()>1 and 255 or 1; G={}
    for sd in 'lr':
        t=[nm.index(q+sd) for q in('lowerarm_','fore0_','fore1_')]; fuori=((W>mu*.004)&~np.isin(J,t)).any(1); male=np.unique(lv[fuori]); mio=np.isin(J,t).any(1)&~np.isin(lv,male)
        for k in np.unique(lv[mio]): G.setdefault((sd,0 if sd in insieme else k),[]).append(lv==k)
        for (s_,k),m in list(G.items()):
            if s_!=sd: continue
            q=np.any(m,0); w=np.array([(W[q]*(J[q]==x)).sum() for x in t],float); w/=w.sum(); w=np.round(w*mu) if mu>1 else w; w[0]+=mu-w.sum(); J[q]=np.array([*t,0]); W[q]=np.array([*w,0]); print(f'  {os.path.basename(f)} braccio {sd}: {q.sum()} punti, pesi',(w/mu).round(2).tolist())
    open(f,'wb').write(b)
if __name__=='__main__': correggi(sys.argv[1],next((a[10:] for a in sys.argv if a.startswith('--insieme=')),''))
