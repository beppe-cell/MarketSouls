"""Mani: nocche, pieghe delle falangi, tendini, vene e unghie, calcolati nella posa a mano aperta e riportati sul pugno."""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from kit import nz,ss,V3
from human import POLLICE
class Mani:
    def __init__(s,h,eta=0.):
        s.h=h; s.eta=eta; F=[]; k=np.abs(h.PA[:h.nb,0])>.30
        for i in h.g['body']:
            f=h.F[i]
            if all(k[j] for j in f): F+=[(f[0],f[j],f[j+1]) for j in range(1,len(f)-1)]
        s.T=np.array(F); s.bv=BVHTree.FromPolygons(h.PA.tolist(),F); P=h.nofist; g=np.cross(P[s.T[:,1]]-P[s.T[:,0]],P[s.T[:,2]]-P[s.T[:,0]]); N=np.zeros_like(P); [np.add.at(N,s.T[:,i],g) for i in range(3)]; s.N=N/(np.linalg.norm(N,axis=1)[:,None]+1e-12); s.c={}
        c=P[np.unique(s.T)].mean(0); s.seg=None
    def aperta(s,P):
        """Punti del pugno -> punti e normali della mano aperta."""
        key=(len(P),float(P[0,0]),float(P[-1,1]))
        if key in s.c: return s.c[key]
        A,Q,M=s.h.PA,np.zeros_like(P),np.zeros_like(P); R=s.h.nofist
        for i,p in enumerate(P):
            q=s.bv.find_nearest(Vector(p.tolist())); t=s.T[q[2]]; a,b,c=A[t]; x=np.array(q[0]); u,v,w=b-a,c-a,x-a; d00,d01,d11,d20,d21=u@u,u@v,v@v,w@u,w@v; k=d00*d11-d01*d01+1e-20; y=(d11*d20-d01*d21)/k; z=(d00*d21-d01*d20)/k; e=np.array([1-y-z,y,z]); Q[i]=e@R[t]; M[i]=e@s.N[t]
        s.c[key]=(Q,M); return s.c[key]
    def campi(s,P):
        """rilievo in metri, rossore, piega scura, vena, unghia."""
        Q,M=s.aperta(P); n=len(P); D=np.zeros(n); red=np.zeros(n); ombra=np.zeros(n); vena=np.zeros(n); s.ten=np.zeros(n); j=s.h.ossa; e=s.eta; do=ss(.05,.45,M[:,1]); pa=ss(-.05,-.45,M[:,1])
        for S,x in(('L',1),('R',-1)):
            lato=Q[:,0]*x>0; noc=[]
            for f in range(1,6):
                a0=j[f'finger{f}-1.{S}'][0]; noc.append(a0)
                for q in(1,2,3):
                    a,b=j[f'finger{f}-{q}.{S}']; l=np.linalg.norm(b-a); d=(b-a)/l; r=Q-a; t=r@d; ra=np.linalg.norm(r-t[:,None]*d,axis=1); vic=lato*ss(.0165,.0125,ra)*(ss(.030,.022,np.abs(t)))
                    if f==1: dn=np.cross(d,(0,1.,0)); dn=dn/np.linalg.norm(dn)*(-1 if (dn[2]<0) else 1); dd=V3(.25*x,.75,.6); dd/=np.linalg.norm(dd); do_=ss(.05,.5,M@dd); pa_=ss(-.05,-.5,M@dd)
                    else: do_,pa_=do,pa
                    if q==1 and f>1:                 # nocca grande: bozzo, pelle tirata e rossa
                        g=np.exp(-((t/.0095)**2+(ra/.0125)**2)); D+=lato*.0011*g*do; red+=lato*.75*np.exp(-((t/.011)**2+(ra/.016)**2))*do; ombra+=lato*.12*g*do*ss(.0,.7,np.sin(t*2600+nz(Q,160)*2.2))
                    if q>1:                          # pieghe a ventaglio sul dorso, un solco netto sotto
                        A_=.0062 if q==2 else .0040; w=vic*np.exp(-(t/A_)**2)*do_; cu=t+.10*ra*np.sign(t); on=np.sin(cu*(3400 if q==2 else 4300)+nz(Q,210)*1.6); D+=w*.00019*(1+.7*e)*on; ombra+=w*.13*ss(-.1,-.9,on); red+=w*.42
                        w=vic*pa_*np.exp(-((t+.0008)/.0011)**2); D-=.0005*w; ombra+=.26*w
                    if q==3: red+=lato*.45*ss(.35,1.,t/l)*ss(.017,.012,ra); D+=lato*ss(.0145,.012,ra)*do_*(-.0004)*np.exp(-((t/l-.36)/.05)**2)
            po=noc[2]-V3(x*.085,0,0); po[2]=np.mean([q[2] for q in noc[1:]])
            for f in range(1,5):                     # tendini a raggiera dal polso alle nocche
                a,b=po,noc[f]; d=b-a; l=np.linalg.norm(d); d=d/l; r=Q-a; t=r@d; pz=np.abs((r-t[:,None]*d)[:,2]); g=lato*do*np.exp(-(pz/.0024)**2)*ss(.15,.45,t/l)*ss(1.02,.85,t/l); D+=.0006*(1+.7*e)*g; s.ten=np.maximum(s.ten,g)
            c1,c2=noc[1],noc[4]
            # vene sinuose: davanti stanno nelle valli fra i metacarpi, verso il polso si uniscono e s'ingrossano
            t=(Q[:,0]*x-(po[0]*x-.045))/((c1[0]*x)-(po[0]*x-.045)); fz=lambda k:(noc[k][2]+noc[k+1][2])/2; w0,w1=c1[2]+(c2[2]-c1[2])*.30,c1[2]+(c2[2]-c1[2])*.78
            for tr,am,fa,sp in(((0,w0),(.45,w0),(.70,fz(1)),(1.05,fz(1))),.0022,.4,1.),(((.30,w0),(.52,fz(2)-.003),(.72,fz(2)),(1.05,fz(2))),.0020,2.1,.8),(((0,w1),(.40,w1),(.68,fz(3)),(1.05,fz(3))),.0024,4.,.9),(((.36,w1),(.50,(w0+w1)/2),(.60,fz(2)-.001),(.62,fz(2)-.001)),.0012,5.2,.55):
                tt,zz=np.array(tr).T; zc=np.interp(t,tt,zz); zc=(zc+np.interp(t-.06,tt,zz)+np.interp(t+.06,tt,zz))/3+am*np.sin(t*13+fa)+.0022*nz(Q,60); la=.0019-.0007*np.clip(t,0,1); g=lato*do*np.exp(-((Q[:,2]-zc)/la)**2)*ss(tt[0]-.06,tt[0]+.10,t)*ss(tt[-1]-.06,tt[-1]-.22,t)*sp*(.75+.35*nz(Q,45)); vena=np.maximum(vena,g); D+=.00042*(1+.9*e)*g
            t=(Q[:,0]*x-po[0]*x); palmo=lato*pa*(t>-.01)
            for z0,cv,le in((.30,.9,1.),(.62,.35,.8),(.08,-1.4,.9)): zc=c1[2]+(c2[2]-c1[2])*z0; u=Q[:,0]*x-(noc[2][0]*x-.022)-cv*(Q[:,2]-zc)*.45*np.sign(c2[2]-c1[2])*x*x-9*(Q[:,2]-zc)**2; g=palmo*np.exp(-(u/.0010)**2)*le*(1 if z0<.7 else 0)*ss(.045,.035,np.abs(Q[:,2]-zc)); D-=.0006*g; ombra+=.30*g
        D+=.00012*(1+.8*e)*np.clip(nz(Q,520),-.6,.6)+.00012*e*nz(Q,240)
        return D,np.clip(red,0,1),np.clip(ombra,0,1),np.clip(vena,0,1)
    def unghie(s,P):
        """Lamina (0..1), solco attorno, lunula, bordo libero. L'unghia copre l'ultima meta' della falange, un poco piu' larga che lunga solo sul pollice."""
        k=('u',len(P),float(P[0,0]),float(P[-1,1]))
        if k in s.c: return s.c[k]
        Q,M=s.aperta(P); n=len(P); L,B,U,O=[np.zeros(n) for _ in range(4)]; H=s.h.nofist[:s.h.nb]
        for S,x in(('L',1),('R',-1)):
            for f in range(1,6):
                a,b=s.h.ossa[f'finger{f}-3.{S}']; l=np.linalg.norm(b-a); d=(b-a)/l; la=POLLICE[2]*V3(x,1,1) if f==1 else V3(0,0,1.); la=la-d*(la@d); la/=np.linalg.norm(la); do=np.cross(d,la); do*=1 if do[1]>0 else -1
                K=H-a; t=K@d/l; q=(t>.65)&(t<.95)&(np.linalg.norm(K-(K@d)[:,None]*d,axis=1)<.014); u=(K@la)[q]; c0=(u.min()+u.max())/2; w=(u.max()-u.min())/2*.74
                r=Q-a; t=r@d/l; u=((r@la)-c0)/w; v=(t-.77)/.26; near=(np.abs(u)<1.6)&(np.abs(v)<1.6)&((r@do)>-.001)&(np.abs(r@do)<.012); g=(np.abs(u)**3+np.where(v<0,np.abs(v)**2.4,np.abs(v)**5))**(1/3); m=near*ss(-.05,.35,M@do)
                L=np.maximum(L,m*ss(1.02,.93,g)); B=np.maximum(B,m*np.exp(-((g-1.03)/.075)**2)*ss(.95,.6,v)); U=np.maximum(U,m*ss(1.,.8,np.hypot(u/.62,(v+1.02)/.46))*(1. if f==1 else .45)); O=np.maximum(O,m*ss(1.02,.95,g)*ss(.80,.90,v))
        s.c[k]=(L,B,U,O); return s.c[k]
    def lucido(s,P,g): L=s.unghie(P)[0]; return g*(1-L)+(.36+.12*s.eta)*L
    def rilievo(s,P): L,B,_,_=s.unghie(P); return s.campi(P)[0]*(1-L)-.00026*B+.00010*L
    def tinta(s,P,C):
        D,red,om,ve=s.campi(P); Q=s.aperta(P)[0]; mk=s.eta*ss(.34,.52,nz(Q,150,3.))
        for k,c in((red*.55,V3(1.10,.72,.66)),(s.ten*(1-ve)*.5,V3(1.07,1.06,1.03)),(ve*.45,V3(.76,.88,.93)),(om,V3(.52,.38,.34)),(mk*.45,V3(.70,.54,.42))): C=C*(1-k[:,None]*(1-c))
        C=C*(1+.07*nz(Q,75)+.05*nz(Q,300))[:,None]; L,B,U,O=s.unghie(P); e=s.eta
        for k,c in((L*.75,V3(1.10,.97,.95)*(1-.10*e)+V3(-.02,-.02,-.12)*e),(U*.5,V3(1.12,1.12,1.10)),(O*.7,V3(1.10,1.14,1.08)*(1-.12*e)),(B*.42,V3(.62,.46,.42))): C=C*(1-k[:,None]*(1-c))
        return C
