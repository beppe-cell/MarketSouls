"""Toglie dai fogli del volto la fascetta elastica: la foto dei capelli torna intera e si puo' proiettare sulla testa.

Uso: python fascetta.py nome [nome...]  ->  refs/<nome>_capelli.jpg"""
import sys,os,numpy as np,cv2
from scipy.ndimage import map_coordinates,gaussian_filter,distance_transform_edt,binary_dilation
RF=os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs/')
# mezzeria della fascetta nelle tre viste (pixel) e larghezza
F=dict(
 direttore=[([(92,250),(125,200),(167,170),(222,157),(275,167),(317,200),(353,255)],14),([(587,163),(667,250),(733,308),(797,363),(838,390)],20),([(1060,160),(1108,158),(1167,183),(1225,233),(1267,280),(1287,320)],16)],
 ornella=[([(90,263),(115,213),(165,167),(223,155),(282,167),(332,213),(362,277)],14),([(603,163),(682,255),(740,330),(812,405)],20),([(1065,163),(1107,158),(1165,180),(1223,233),(1257,288),(1273,322)],16)],
 righetti=[([(97,263),(125,205),(175,167),(225,157),(275,168),(333,222),(353,255)],12),([(600,165),(667,238),(733,318),(783,367),(828,397)],18),([(1067,163),(1108,158),(1175,185),(1233,243),(1280,320)],14)],
 nando=[([(93,255),(123,200),(173,163),(223,153),(282,168),(332,213),(363,263)],12),([(612,167),(682,230),(757,308),(840,380)],26),([(1077,162),(1115,157),(1182,180),(1240,233),(1277,288),(1287,322)],16)],
 wanda=[([(88,238),(108,172),(158,118),(217,103),(275,118),(333,172),(370,263)],20),([(620,127),(683,180),(750,280),(800,360)],44),([(1050,113),(1108,108),(1167,127),(1225,188),(1258,247),(1258,288)],26)],
 ivo=[([(93,238),(123,183),(173,152),(232,147),(298,172),(348,230),(362,267)],18),([(598,172),(682,230),(757,313),(840,372)],44),([(1057,163),(1115,153),(1173,172),(1240,238),(1273,288),(1283,322)],26)])
def curva(P,n=160):
    P=np.array(P,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; from scipy.interpolate import PchipInterpolator as Q; t=np.linspace(-.02,1.02,n)*l[-1]; return np.stack([Q(l,P[:,i],extrapolate=True)(t) for i in(0,1)],1)
def aggancia(m,s,C,w):
    """Riporta la mezzeria al centro della striscia grigia letta di traverso."""
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.stack([-T[:,1],T[:,0]],1); d=np.arange(-w,w+1.); q=C[:,None]+N[:,None]*d[None,:,None]; at=lambda A:map_coordinates(A,[q[...,1],q[...,0]],order=1,mode='nearest')
    B=((at(s)<.10)&(at(m)>.45)&(at(m)<.75)).astype(float); f=np.array([[b[max(0,i-w//2):i+w//2+1].mean() for i in range(len(d))] for b in B]); f-=.006*np.abs(d); o=np.where(f.max(1)>.72,d[f.argmax(1)],np.nan); ok=np.isfinite(o); i=np.arange(len(o)); o=np.interp(i,i[ok],o[ok]) if ok.sum()>12 else np.zeros(len(o)); return C+N*gaussian_filter(o,5.)[:,None]
def togli(nome):
    I=cv2.imread(RF+nome+'_volto.jpg').astype(np.float32); A=I/255; m=A.mean(2); s=A.max(2)-A.min(2); M=np.zeros(m.shape,np.uint8)
    for P,w in F[nome]:
        C=aggancia(m,s,curva(P),w); cv2.polylines(M,[np.round(C*8).astype(np.int32)],False,255,int(w*1.22+5),cv2.LINE_AA,3)
    M=M>90; fondo=binary_dilation((m>.755)&(s<.05),iterations=1); base=cv2.inpaint(I.astype(np.uint8),(M*255).astype(np.uint8),13,cv2.INPAINT_TELEA).astype(np.float32)
    ix=distance_transform_edt(M,return_distances=False,return_indices=True); Y,X=np.mgrid[:M.shape[0],:M.shape[1]]; g=lambda Z,q:np.stack([gaussian_filter(Z[...,k],q) for k in range(3)],2); al=I-g(I,5.); al[binary_dilation(M,iterations=4)|fondo]=0; my,mx=np.clip(2*ix[0]-Y,0,M.shape[0]-1),np.clip(2*ix[1]-X,0,M.shape[1]-1)
    for _ in range(3): k=M[my,mx]; my=np.where(k,np.clip(my+(ix[0]-Y),0,M.shape[0]-1),my); mx=np.where(k,np.clip(mx+(ix[1]-X),0,M.shape[1]-1),mx)
    r=np.stack([map_coordinates(al[...,k],[my,mx],order=1) for k in range(3)],2); w=gaussian_filter(M.astype(np.float32),1.2)[...,None]; w=np.maximum(w,M[...,None]); O=I*(1-w)+(g(base,2.)+r)*w; cv2.imwrite(RF+nome+'_capelli.jpg',np.clip(O,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
if __name__=='__main__': [togli(n) for n in sys.argv[1:] or F]
