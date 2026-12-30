"""Ritaglia dalle catture CMU i tratti che servono e li scrive in tools/catture/anziani.npz: orientamenti nel mondo rispetto alla posa a T, 30 al secondo.

Uso: python tools/catture/estrai.py cartella_con_i_bvh
Dati: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), conversione BVH di Bruce Hahne; uso libero anche commerciale.
"The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
"""
import sys,os
import numpy as np
from scipy.spatial.transform import Rotation as R
OSSA=dict(pelvis='Hips',spine_01='LowerBack',spine_02='Spine',spine_03='Spine1',neck_01='Neck1',Head='Head',**{f'{a}_{q}':L+b for q,L in(('l','Left'),('r','Right')) for a,b in(('clavicle','Shoulder'),('upperarm','Arm'),('lowerarm','ForeArm'),('hand','Hand'),('thigh','UpLeg'),('calf','Leg'),('foot','Foot'),('ball','ToeBase'))})
# nome: cattura, da, a (secondi)
TRATTI=dict(attesa=('137_32',4,41.5),curvo=('137_33',1.5,23),vecchio=('142_07',1.5,34),zoppo=('142_12',26,37.3),normale=('137_29',1.5,7.4),terra=('140_03',.3,8.3))
def leggi(f):
    t=open(f,encoding='latin1').read().split('MOTION'); N=[];O=[];P=[];C=[];st=[];cur=None
    for l in t[0].splitlines():
        w=l.split()
        if not w: continue
        if w[0] in('ROOT','JOINT'): N.append(w[1]); P.append(st[-1] if st else -1); O.append([0,0,0]); C.append([]); cur=len(N)-1
        elif w[0]=='End': cur=None
        elif w[0]=='{': st.append(cur)
        elif w[0]=='}': st.pop()
        elif w[0]=='OFFSET' and cur is not None: O[cur]=[float(x) for x in w[1:4]]
        elif w[0]=='CHANNELS': C[cur]=w[2:]
    m=t[1].strip().splitlines(); return N,P,np.array(O,float),C,np.array([[float(x) for x in l.split()] for l in m[2:]]),float(m[1].split(':')[1])
if __name__=='__main__':
    out={}; k=list(OSSA)
    for nome,(f,a,b) in TRATTI.items():
        N,P,O,C,D,dt=leggi(os.path.join(sys.argv[1],f+'.bvh')); p=round(1/30/dt); D=np.concatenate([D[:1],D[round(a/dt):round(b/dt):p]]); Q={}; i=0
        for j,n in enumerate(N):
            c=C[j]; v=D[:,i:i+len(c)]; i+=len(c); r=[x for x,s in enumerate(c) if 'rotation' in s]; q=R.from_euler(''.join(c[x][0] for x in r),v[:,r],degrees=True); Q[n]=Q[N[P[j]]]*q if P[j]>=0 else q
            if P[j]<0: h=v[1:,[x for x,s in enumerate(c) if 'position' in s]]*.0564444     # unita' del file: pollici per 0.45
        w=np.stack([(Q[OSSA[n]][1:]*Q[OSSA[n]][0].inv()).as_quat() for n in k],1)
        for t in range(1,len(w)): w[t]*=np.where((w[t]*w[t-1]).sum(1)<0,-1,1)[:,None]
        gamba=(np.linalg.norm(O[N.index('LeftLeg')])+np.linalg.norm(O[N.index('LeftFoot')]))*.0564444
        out[nome+'_q']=np.round(w*32767).astype(np.int16); out[nome+'_p']=h.astype(np.float32); out[nome+'_g']=np.float32(gamba); print(nome,f,len(w)/30,'s gamba',round(gamba,3))
    out['ossa']=np.array(k); np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)),'anziani.npz'),**out)
