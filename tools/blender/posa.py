"""Posa di bind a braccia basse: le maglie nascono come cadono addosso, le ossa restano quelle delle animazioni.

I nodi dello scheletro restano in posa a T (cosi' valgono le clip); cambiano solo le matrici inverse di bind.
Quattro ossa in piu' distribuiscono la torsione dell'avambraccio: niente strozzature a gomito e polso."""
import math
import numpy as np
from glb import BN, BX, skeleton
V3=lambda *a:np.array(a,float)
_n,_i=skeleton(); TB=np.array([np.linalg.inv(_i[k].reshape(4,4).T.astype(float)) for k in range(len(BN))]); JT={b:TB[k][:3,3] for k,b in enumerate(BN)}
DROP,FWD,BEND,LEG=50.,5.,10.,2.6                 # gradi: braccia giu', avanti, gomito, gambe divaricate
def _rot(c,ax,a):
    ax=np.asarray(ax,float); a=math.radians(a); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); R=np.eye(4); R[:3,:3]=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K; R[:3,3]=np.asarray(c)-R[:3,:3]@np.asarray(c); return R
def _ap():
    M=np.tile(np.eye(4),(len(BN),1,1)); I=BN.index
    for sd,s in(('l',1),('r',-1)):
        C=_rot((s*.03,1.45,-.02),(0,0,1),-s*4); U=C@_rot(JT['upperarm_'+sd],(1,0,0),-FWD)@_rot(JT['upperarm_'+sd],(0,0,1),-s*(DROP-4)); F=U@_rot(JT['lowerarm_'+sd],(0,1,0),-s*BEND); M[I('clavicle_'+sd)]=C; M[I('upperarm_'+sd)]=U; M[I('lowerarm_'+sd)]=M[I('hand_'+sd)]=F
        T=_rot(JT['thigh_'+sd],(0,0,1),s*LEG); f=T@_rot(JT['foot_'+sd],(0,0,1),-s*LEG); M[I('thigh_'+sd)]=M[I('calf_'+sd)]=T; M[I('foot_'+sd)]=M[I('ball_'+sd)]=f
    return M
AP=_ap(); JA={b:(AP[k]@np.append(JT[b],1))[:3] for k,b in enumerate(BN)}
IBM=np.array([np.linalg.inv(AP[k]@TB[k]) for k in range(len(BN))]); IBMX=np.concatenate([IBM,IBM[[BN.index(q) for q in('lowerarm_l','lowerarm_l','lowerarm_r','lowerarm_r')]]])
H1=lambda P:np.concatenate([P,np.ones((len(P),1))],1)
def toA(P,W): W=W/W.sum(1)[:,None]; return np.einsum('nb,bij,nj->ni',W,AP,H1(P))[:,:3]
def toT(P,W,it=0): W=W/W.sum(1)[:,None]; B=np.einsum('nb,bij->nij',W,AP); return np.einsum('nij,nj->ni',np.linalg.inv(B),H1(P))[:,:3]
def split(P,W,N=None,dita=None):
    """Divide il peso dell'avambraccio fra senza torsione, meta' torsione e torsione piena. P in posa di bind."""
    X=np.zeros((len(P),len(BX)),W.dtype); X[:,:len(BN)]=W
    for k,sd in((len(BN),'l'),(len(BN)+2,'r')):
        a,b=JA['lowerarm_'+sd],JA['hand_'+sd]; d=b-a; t=np.clip((P-a)@d/(d@d),0,1); i=BN.index('lowerarm_'+sd); w=X[:,i].copy(); k0,k2=np.clip(1-2*t,0,1),np.clip(2*t-1,0,1); X[:,i]=w*k2; X[:,k]=w*k0; X[:,k+1]=w*(1-k0-k2)
    if dita:                                     # il peso della mano passa alle falangi
        for sd in 'lr':
            i=BN.index('hand_'+sd); m=np.nonzero(X[:,i]>1e-3)[0]
            if len(m): f=dita.pesi(P[m],N[m],sd); w=X[m,i].copy(); X[np.ix_(m,[BX.index(q) for q in dita.nomi(sd)])]=f*w[:,None]; X[m,i]=w*np.clip(1-f.sum(1),0,1)
    return X
