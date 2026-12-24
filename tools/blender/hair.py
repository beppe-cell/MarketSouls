"""Capelli a ciocche: nastri che crescono dal cuoio capelluto seguendo un verso di pettinatura."""
from people import *
import functools
@functools.lru_cache(None)
def strand_sheet(curl=0.,seed=0,W=1024,H=1024,cols=4,n=58):
    """Foglio di ciocche dipinte pelo per pelo: luminanza e alpha. Radice in alto."""
    from PIL import Image,ImageDraw
    rs=np.random.RandomState(seed); L=Image.new('L',(W,H),0); A=Image.new('L',(W,H),0); dl,da=ImageDraw.Draw(L),ImageDraw.Draw(A); cw=W//cols
    for c in range(cols):
        x0=c*cw+cw/2; tip=rs.uniform(-.12,.12)*cw
        for i in range(n):
            u=rs.uniform(-1,1); ln=rs.uniform(.72,.99) if i>6 else rs.uniform(.9,.99); t=np.linspace(0,ln,40); sp=(1-.62*t**1.6)*(.90+.12*rs.rand()); ph=rs.uniform(0,6); x=x0+u*cw*.46*sp+tip*t**2+cw*(.012+.05*curl)*np.sin(t*(5+16*curl)+ph)*t; lum=int(np.clip(rs.normal(150,34),60,250)); w=rs.choice((3,4,5,6)); pt=[(float(a),float(b*H)) for a,b in zip(x,t)]
            for j in range(39): q=max(1,int(round(w*(1-.75*(t[j]/ln)**2)))); dl.line([pt[j],pt[j+1]],fill=int(lum*(.62+.38*min(1,t[j]*5))),width=q+1); da.line([pt[j],pt[j+1]],fill=255,width=q)
    return np.asarray(L,np.float32)/255,np.asarray(A,np.float32)/255
class Cards(Hair):
    def __init__(s,h,bvh,roots,flow,length,tint,width=.011,lift=.25,seg=6,curl=0.,grav=.6,off=(.0015,.010),seed=0,w=None,grey=0.,tight=1.,centre=None):
        rs=np.random.RandomState(seed); L_,A_=strand_sheet(curl,seed%3); c=lin(tint)**(1/2.2); g=np.random.RandomState(9); im=np.zeros(L_.shape+(4,),np.float32); im[...,:3]=np.clip(c*(L_[...,None]*1.75),0,1)
        if grey: im[...,:3]=np.where((L_>.66)[...,None],im[...,:3]*(1-grey)+np.clip(L_*1.0,0,.85)[...,None]*grey,im[...,:3])
        im[...,3]=A_; s.img=im; s.slot='hair'; V,U,N_,F=[],[],[],[]; Z=[]
        for k,(p,n) in enumerate(roots):
            ln=length(p) if callable(length) else length; ln*=rs.uniform(.78,1.15); d=np.asarray(flow(p,n),float)+rs.normal(0,.16/tight,3); o0=rs.uniform(*off); q=p.copy(); nn=n.copy(); st=ln/seg; pts_=[]; lf=(lift(p) if callable(lift) else lift)*rs.uniform(.6,1.4)
            for i in range(seg+1):
                t=i/seg; pts_.append((q.copy(),nn.copy())); f=d+V3(0,-1,0)*grav*t*1.6; f-=nn*(f@nn)*(1 if t<.65 else .4); f/=np.linalg.norm(f)+1e-9; f=f+nn*lf*(1-t)**1.2; f/=np.linalg.norm(f); q=q+f*st
                if curl: q=q+np.cross(f,nn)*math.sin(t*9+k)*curl*st*.5
                hit=bvh.find_nearest(Vector(q.tolist())); loc,no=np.array(hit[0]),np.array(hit[1]); sd=(q-loc)@no; m=o0*(.35+.65*min(1,t*2.5))
                if sd<m: q=loc+no*m
                nn=no*.7+nn*.3; nn/=np.linalg.norm(nn)
            wd=width*rs.uniform(.75,1.25); col=rs.randint(4); b=len(V); tw=rs.normal(0,.25)
            for i,(q,nn) in enumerate(pts_):
                t=i/seg; a,bb=pts_[max(0,i-1)][0],pts_[min(seg,i+1)][0]; tg=bb-a; sd=np.cross(tg,nn); sd/=np.linalg.norm(sd)+1e-9; sd=sd*math.cos(tw*t)+nn*math.sin(tw*t); ww=wd*(1-.45*t**2)/2
                for e in(-1,1): Z.append(min(.045,ln*.35)*t**1.7); V.append(q+sd*ww*e); U.append(((col+.5+.47*e)/4,.995-.985*t)); nr=nn+sd*e*.45; N_.append(nr/np.linalg.norm(nr))
                if i: F+=[[b+2*i-2,b+2*i-1,b+2*i],[b+2*i-1,b+2*i+1,b+2*i]]
        s.v,s.uv,s.n,s.F=np.array(V),np.array(U),np.array(N_),np.array(F); s.W=(w or w_head)(s.v); s.loose=np.array(Z)
def merge(L):
    """Piu' mazzi con la stessa tinta diventano una sola maglia."""
    a=L[0]; o=0; F=[]
    for q in L: F.append(q.F+o); o+=len(q.v)
    a.v,a.uv,a.n,a.W,a.loose,a.F=[np.concatenate([getattr(q,k) for q in L]) for k in('v','uv','n','W','loose')]+[np.concatenate(F)]; return a
def scalp_line(L,P,back=0.,front=0.,side=0.):
    """>0 dentro l'attaccatura. back/front/side spostano la linea in metri (positivo = arretra)."""
    z=np.clip(P[:,2]-L.hz+.0,-.12,.12); y=np.interp(z,[-.11,-.05,-.022,.012,.040,.070,.100],[-.085+back,-.062+back,.006+side,.018+side,.040+side*.6+front*.5,.066+front,.080+front]); return P[:,1]-L.ey-y-.004*np.sin(P[:,0]*160+P[:,2]*90)
def roots(L,n,mask,seed=0,edge=.35):
    """Radici distribuite sulla testa, piu' fitte lungo l'attaccatura."""
    rs=np.random.RandomState(seed); h=L.h; m=h.W[:h.nb,BN.index('Head')]>.5; T=[]
    for i in h.g['body']:
        f=h.F[i]
        if all(m[j] for j in f): T+=[(f[0],f[j],f[j+1]) for j in range(1,len(f)-1)]
    T=np.array(T); P=h.P; t=P[T]; g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(g,axis=1); c=t.mean(1); k=mask(c); a=a*(k>-.004)*(1+2.5*edge*(k<.018))*(np.abs(c[:,0])<L.hw+.004); i=rs.choice(len(T),n,p=a/a.sum()); r=rs.rand(n,2); r=np.where(r.sum(1)[:,None]>1,1-r,r); p=t[i,0]+(t[i,1]-t[i,0])*r[:,:1]+(t[i,2]-t[i,0])*r[:,1:]; no=g[i]/np.linalg.norm(g[i],axis=1)[:,None]; o=p-V3(0,L.ey+.01,L.hz); no*=np.sign((no*o).sum(1))[:,None]; ok=mask(p)>0; return [(p[j],no[j]) for j in np.nonzero(ok)[0]]
