"""Il cast. Uso: python tools/blender/cast.py nome [...] [--preview cartella]

Ogni personaggio porta addosso la propria storia: volto neutro e stanco, silhouette e oggetti parlanti."""
from hair import *
import people
from sarto import divisa, felpa, calzoni
UNI,GOLD,APR=RED,'#a98a42','#741414'
ix=BN.index
EYE=lambda c:f'{A}/eyes/materials/{c}_eye.png'
class Look:
    """Testa, mani, pelle e capelli, piu' i punti di riferimento per gli accessori."""
    def __init__(s,skin,eye='brown',brow=1,browc='#2a1d14',arms=.68,tint=(1,.95,.90),red=.3,bags=.6,stubble=0.,beard='#1c1613',neck=1.42,legs=False,grime=0.,lips=(.95,.80,.78),scalp=None,lash='#1d1512',moles=6,sallow=.25,seed=0,eyetint=(.90,.86,.82),freckles=0.,**k):
        h=s.h=Human(skin=SKIN(*skin),**k); dress(h); s.near=near(h); T=V3(*tint); e=h.eye; s.ey=e[1]; s.top=h.top; s.hw=h.hw; s.hd=h.hd; s.hz=h.hz; s.e=e; s.nr,s.nz=h.nr,h.nz; rs=np.random.RandomState(seed)
        bf=f'{A}/eyebrows/eyebrow{brow:03d}/eyebrow{brow:03d}'; s.brow=brow_paint(h,bf,browc); mo=[(rs.uniform(-.06,.06),rs.uniform(h.chin,e[1]+.05),rs.uniform(.0009,.0017)) for _ in range(moles)]; sc=scalp
        def col(P,N):
            C=np.tile(T,(len(P),1)); X=np.abs(P[:,0]); fc=ss(1.44,1.47,P[:,1])*(X<.12); C=C*(1+.10*nz(P,34)+.06*nz(P,110))[:,None]
            C=mixc(C,C*V3(1.10,.70,.64),red*(gb(P,h.nose+V3(0,0,-.012),(.017,.016,.026))+.55*gb(P,(.047,h.nose[1]+.004,.09),(.020,.017,.03))*(1+.8*nz(P,85))+.7*gb(P,(h.hw+.006,e[1]-.01,0),(.02,.035,.03))+.5*ss(.80,.83,X)+.25*gb(P,(0,h.chin+.012,.10),(.02,.012,.03))))
            C=mixc(C,C*V3(.93,.95,.80),sallow*fc*(.5+.5*nz(P,18)))
            # occhiaie: solco lacrimale, palpebra livida, ombra dell'orbita
            r=np.hypot((X-e[0]+.0015)/1.28,P[:,1]-e[1]); fr=P[:,2]>e[2]-.03; lo=ss(e[1]-.001,e[1]-.008,P[:,1]); C=mixc(C,C*V3(.60,.45,.50),fr*bags*1.0*np.exp(-((r-.0160)/.0052)**2)*lo); C=mixc(C,C*V3(.72,.58,.62),fr*bags*.75*np.exp(-(r/.0165)**2)); C=mixc(C,C*V3(.70,.55,.58),fr*bags*.6*gb(P,(e[0]-.0155,e[1]-.004,e[2]),(.007,.010,.03)))
            C=mixc(C,C*V3(*lips),.75*gb(P,(0,h.nose[1]-.0395,.12),(.024,.0085,.03)))
            for a,b,q in mo: C=mixc(C,C*V3(.36,.25,.20),(P[:,2]>.03)*ss(q*1.3,q*.6,np.hypot(P[:,0]-a,P[:,1]-b))*.8)
            if freckles: C=mixc(C,C*V3(.62,.42,.30),freckles*ss(.32,.50,nz(P,420))*gb(P,(.026,h.nose[1]+.014,.10),(.030,.020,.05)))
            if stubble: C=mixc(C,C*(lin(beard)*1.6+.16),stubble*ss(h.nose[1]-.006,h.nose[1]-.026,P[:,1]+.35*np.maximum(0,X-.03))*ss(h.chin-.050,h.chin-.008,P[:,1])*ss(-.012,.030,P[:,2])*(1-gb(P,(0,h.nose[1]-.0405,.12),(.027,.0095,.03)))*(X<.12)*(.62+.75*nz(P,620)))
            if sc: C=mixc(C,C*0+lin(sc)*1.5,.88*ss(-.008,.012,scalp_line(s,P,*s.line))*(P[:,1]>e[1]-.09)*(X<h.hw+.003))
            C=s.brow(P,C)
            if grime: C=mixc(C,C*V3(.46,.40,.34),grime*ss(.12,.42,nz(P,26)+.4*nz(P,70)))
            return C
        gl=lambda P,N:.56-.13*gb(P,h.nose,(.02,.02,.02))-.07*gb(P,(0,e[1]+.045,.10),(.03,.02,.05))-.10*gb(P,(0,h.nose[1]-.040,.12),(.02,.007,.03))+.09*nz(P,70)
        s.line=(0,0,0); s.P=[]; s._skin=(col,gl,neck,arms,legs,ec_tint(eyetint)); s.eye=eye; s.lash=lash; s.bf=bf; s.browc=browc
    def photo(s):
        """Pelle da foto: niente trucco dipinto sopra, sopracciglia comprese."""
        c,g,n,a,l,e=s._skin; from face import MAP; A_=s.h.PA; q=lambda i:(A_[MAP['I'][i]]*MAP['W'][i][:,None]).sum(0); lb=np.array([(q(i)+q(j))/2 for i,j in((78,78),(81,178),(13,14),(311,402),(308,308))]); from human import target; ore=[]
        for sd in 'lr': i_,d_=target(f'ears/{sd}-ear-wing-incr'); d_=np.linalg.norm(d_,axis=1); ore.append(A_[i_[d_>.12*d_.max()]])
        def cavo(P,N):                           # orlo interno delle labbra e conca dell'orecchio: la luce di taglio non deve entrarci
            x=P[:,0]; o_=np.argsort(lb[:,0]); y=np.interp(x,lb[o_,0],lb[o_,1]); z=np.interp(x,lb[o_,0],lb[o_,2]); d=P[:,1]-y; k=ss(lb[:,0].min()-.001,lb[:,0].min()+.003,x)*ss(lb[:,0].max()+.001,lb[:,0].max()-.003,x)*(P[:,2]>z-.03)
            m=k*np.maximum(ss(.35,.70,N[:,1])*ss(-.0045,-.0025,d)*ss(.003,.001,d),ss(-.35,-.70,N[:,1])*ss(.0045,.0025,d)*ss(-.003,-.001,d))
            for r in ore:
                sg=np.sign(r[0,0]); a_,b_=r.min(0),r.max(0); c=V3(0,a_[1]*.55+b_[1]*.45,b_[2]*.70+a_[2]*.30); w=ss(1.15,.55,np.sqrt(((P[:,1]-c[1])/.0125)**2+((P[:,2]-c[2])/.0085)**2))*(P[:,0]*sg>s.h.hw-.02); m=np.maximum(m,w*.85)
            return np.repeat((1-.82*m)[:,None],3,1)
        s._skin=(cavo,g,n,a,l,e); s.foto=True
    def flesh(s,hands=True):
        h=s.h; col,gl,neck,arms,legs,et=s._skin
        P=[h.part(lambda P,W:((W[:,ix('Head')]+W[:,ix('neck_01')]>.30)|((P[:,1]>neck)&(np.abs(P[:,0])<.13)&(P[:,2]>-.12))),lev=2,lolev=1,lo_tris=4400,color=col,gloss=gl,dens=2.9,bump=(1300,.05))]
        if hands:
            from mani import Mani
            m=Mani(h,ss(.55,.92,np.array(h.age))*1.); P.append(h.part(lambda P,W:(np.abs(P[:,0])>arms)&(P[:,1]>1.2),lev=3,lolev=2,rilievo=m.rilievo,fitto=h.dita.quota,lo_tris=4000,color=lambda P,N:m.tinta(P,col(P,N)),gloss=lambda P,N:m.lucido(P,gl(P,N)),dens=2.3,bump=(900,.06))); P[-1].aomin=.62; P[-1].grow=9   # nella manica la pelle non diventa un buco nero e il polso continua
        if legs: P.append(h.part(lambda P,W:(P[:,1]<.62)&(P[:,1]>.055),lev=1,lo_tris=700,color=lambda P,N:np.tile(V3(.62,.50,.42),(len(P),1)),rough=.6,dens=.7))
        q=h.proxy(A+'/eyes/low-poly/low-poly.mhclo'); P.append(h.piece(*q,2,340,EYE(s.eye),color=et,rough=.16,bump=None,dens=3.0,kind='eyes'))
        if not getattr(s,'foto',0): P.append(Hair(h,s.bf+'.mhclo',s.bf+'.png',s.browc,'brow'))
        if s.lash: P.append(Hair(h,f'{A}/eyelashes/eyelashes01/eyelashes01.mhclo',f'{A}/eyelashes/eyelashes01/eyelashes01.png',s.lash,'lash'))
        return P+s.P
    def bv(s): surfz(s,0,1.6); return s.bvh
    def skull(s,y,o=0.):
        """Anello che avvolge la testa all'altezza y con agio o."""
        t=np.clip((y-s.ey-.02)/(s.top-s.ey-.02),0,.999); k=math.sqrt(1-t**2.6); return ring(y,s.hw*k+o,s.hd*k+o,s.hd*k+o,z0=s.hz,n=36)
def ec_tint(t):
    def f(P,N): return np.tile(V3(*t),(len(P),1))*(1+.10*nz(P,260))[:,None]
    return f
def brow_paint(h,bf,c):
    """Sopracciglia dipinte nella pelle sotto ai peli: niente bordo netto."""
    from PIL import Image
    from mathutils.bvhtree import BVHTree
    v,_,uv,F,T=h.proxy(bf+'.mhclo'); im=np.asarray(Image.open(bf+'.png').convert('RGBA'),np.float32)[...,3]/255; f=[];t=[]
    for a,b in zip(F,T):
        for j in range(1,len(a)-1): f.append((a[0],a[j],a[j+1])); t.append((b[0],b[j],b[j+1]))
    B_=BVHTree.FromPolygons(v.tolist(),f); mn,mx=v.min(0)-.006,v.max(0)+.006; k=lin(c)*1.7+.05
    def g(P,C):
        for i in np.nonzero(((P>mn)&(P<mx)).all(1))[0]:
            q,_,n,d=B_.find_nearest(Vector(P[i].tolist()),.007)
            if q is None: continue
            a,b,c_=v[list(f[n])]; m=np.linalg.lstsq(np.stack([b-a,c_-a],1),np.array(q)-a,rcond=None)[0]; u=uv[list(t[n])]; w=u[0]+(u[1]-u[0])*m[0]+(u[2]-u[0])*m[1]; H=len(im); y,x=int(np.clip((1-w[1])*H,2,H-3)),int(np.clip(w[0]*H,2,H-3)); al=im[y-2:y+3,x-2:x+3].mean()*.85; C[i]=C[i]*(1-al)+C[i]*k*al
        return C
    return g
def nametag(T,x,y=1.315):
    o,_=patch(T,(x,y,0),(0,0,-1),.030,.017,.0015,.0025,n=14,round_=.05); z=pts(o)[:,2].mean(); r_,w_,k_=lin('#8f1a1a'),lin('#e9e6de'),lin('#26221f'); q=o
    def c(P,N): C=np.tile(w_,(len(P),1)); C=mixc(C,r_,P[:,1]>y+.007); return mixc(C,k_,(np.abs(P[:,1]-y+.005)<.003)&(np.abs(P[:,0]-x)<.021)&(np.sin((P[:,0]-x)*900)>-.5))
    return Piece(sub(o,1),44,c,.35,bump=None,dens=1.6)
def neckpiece(L,h,over=(),w=.022,drop=.030,open=.38): return collar(h,over,L.nr+.006,open,.028,1.,drop,1.492)
def tie(L,a,b,y1,belly_off,wd=1.,pat=125):
    f=lambda q:-.01+prof(q)[1]+belly_off; P=[(0,q,f(q)) for q in np.linspace(1.440,y1,9)]; o=join([sub(loft([ring(1.452+q,.0165*wd*k,.0095*k,.006,z0=f(1.452)+.004,n=16) for q,k in((-.017,.62),(-.013,.74),(.0,.9),(.013,1.),(.016,.9))],(1,1)),1),tube(P,np.array([.011,.017,.021,.024,.027,.030,.032,.033,.004])*wd,n=20,flat=.20,smooth=60)])
    return Piece(o,300,fabric(a,.12,20,lambda P,N,C:mixc(C,lin(b),np.sin((P[:,1]+P[:,0]*.9)*pat)>.70)),.45,w=L.near,bump=(700,.12))
def near_skirt(L,k=.7,y=1.0): return lambda P:np.where((P[:,1]>y)[:,None],L.near(P),w_skirt(P,k))
def wear_(L,ps): return wear(L,ps)
def wear(L,ps):
    for p in ps:
        if p.w is w_body: p.w=L.near
    return ps
def check(s=150):
    def f(P,N,C): a=np.arctan2(P[:,2],P[:,0])*.11; return C*(1-.22*(np.sin(a*s*3)>0)-.22*(np.sin(P[:,2]*s*2)>0)+.10*(np.sin((a+P[:,1])*900)>0))[:,None]
    return f
def surfz(L,x,y):
    if not hasattr(L,'bvh'):
        from mathutils.bvhtree import BVHTree
        m=L.h.W[:L.h.nb,ix('Head')]>.5; L.bvh=BVHTree.FromPolygons(L.h.P[:L.h.nb].tolist(),[L.h.F[i] for i in L.h.g['body'] if all(m[j] for j in L.h.F[i])])
    q=L.bvh.ray_cast(Vector((x,y,.5)),Vector((0,0,-1)))[0]; return q.z if q else .08
def flowers(cs,s=.052):
    K=[lin(c) for c in cs]
    def f(P,N,C):
        u=np.arctan2(P[:,2]+.01,P[:,0])*.17; am=np.abs(P[:,0])>.2; a=np.where(am,np.arctan2(P[:,2]+.066,P[:,1]-1.44)*.05,u); b=np.where(am,P[:,0],P[:,1])
        for sh,sc,g in((0,s,.9),(.37,s*.62,.7)):
            q,w=a/sc+sh*7,b/sc+sh*11; i,j=np.floor(q),np.floor(w); h1=np.abs(np.sin(i*12.9898+j*78.233+sh)*43758.5453)%1; h2=np.abs(np.sin(i*39.34+j*11.135+sh)*24634.63)%1; x,y=q-i-.5-(h1-.5)*.35,w-j-.5-(h2-.5)*.35; r=np.hypot(x,y); t=np.arctan2(y,x)+h1*6; lf=(r<.46*np.abs(np.cos(t*1.5+h2*5))**2)&(r>.18); C=mixc(C,lin('#56734a'),lf*.8); pt=r<.30*(.70+.30*np.cos(5*t)); C=np.where(pt[:,None],np.stack(K)[(h2*(len(K)-.001)).astype(int)]*(.65+1.1*r)[:,None]*g,C); C=mixc(C,lin('#4a2a12'),(r<.06)*1.)
        return C
    return f
def headmesh(L):
    m=(L.h.W[:L.h.nb,ix('Head')]+L.h.W[:L.h.nb,ix('neck_01')])>.4; return obj(L.h.P[:L.h.nb],[L.h.F[i] for i in L.h.g['body'] if all(m[j] for j in L.h.F[i])])

def uniform(L,wear=.0,pants=None,top=None,**k):
    """Divisa: felpa rossa col marchio, pantaloni da lavoro, antinfortunistiche."""
    P=divisa(L.h,pants=pants,tint=top,wear=wear,**k); L.tr,L.sw=P[0],P[1]; L.o=[L.sw.hi]; L.sw.tree=tree(L.sw.hi)
    from scarpe import calzini
    return P+[calzini(L.h)]+safety()
def sottocollo(L,P,davanti=1.):
    """La pelle sotto lo scollo rientra: niente spalla che buca la felpa."""
    from sarto import gola
    nr,nd,zn=gola(L.h)
    for o in(P[0].hi,P[0].lo): Q=pts(o); r=np.hypot(Q[:,0]/(nr+.008),(Q[:,2]-zn+.003)/(nd+.006)); Q[:,1]-=.020*(1-(1-davanti)*ss(.0,.04,Q[:,2]))*ss(1.06,1.28,r)*ss(0,-.012,Q[:,1]-1.530+1.15*np.maximum(0,Q[:,2])); setpts(o,Q)
    return P
def soft(P,fn): return Piece(P,fn[0],fn[1],.9,w=w_cape)
def bun(L,c,r,n,tint,seed=3,**k):
    """Crocchia: ciocche avvolte attorno a una sfera."""
    from mathutils.bvhtree import BVHTree
    b=ell(c,(r,r*.92,r*.8),lev=3); B_=BVHTree.FromPolygons(pts(b).tolist(),[list(p.vertices) for p in b.data.polygons]); bpy.data.objects.remove(b); rs=np.random.RandomState(seed); R=[]
    for _ in range(n): d=rs.normal(0,1,3); d/=np.linalg.norm(d); R.append((np.array(c)+d*r*V3(1,.92,.8),d))
    ax=V3(.25,.2,-1); return Cards(L.h,B_,R,lambda p,q:np.cross(ax,p-np.array(c))/r+V3(0,.2,0),r*1.9,tint,width=.014,lift=.0,grav=0,off=(.001,.004),seed=seed,seg=5,w=w_head,**k)
def torn(o,hem,amp,seed=0,f=(17,61)):
    P=pts(o); a=np.arctan2(P[:,0],P[:,2]+.01); rs=np.random.RandomState(seed); p=rs.rand(3)*6; e=hem+amp*(np.abs(np.sin(a*5+p[0]))**2+.35*np.abs(np.sin(a*13+p[1]))+.18*np.abs(np.sin(a*41+p[2]))); b=bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.verts[i] for i in np.nonzero(P[:,1]<e)[0]],context='VERTS'); b.to_mesh(o.data); b.free(); return o
def cloak(L,a0,a1,y1,y0,off,img=None,col='#d2b04a',hem=0.,tris=1700,folds=1.,seed=0,flare=.16,wearn=.3):
    """Telo sulla schiena: appoggia alle spalle, scende in pieghe."""
    n,m=90,60; A_=np.linspace(a0,a1,n); ys=np.linspace(y1,y0,m); R=[];U=[]; rs=np.random.RandomState(seed); ph=rs.rand(4)*6
    for i,y in enumerate(ys):
        t=i/(m-1); X,F,K=prof(y,1.,off+flare*max(0,1.22-y)*.55,0,0); c,s_=np.cos(A_),np.sin(A_); k=lambda v:np.sign(v)*np.abs(v)**(2/2.25); f=folds*(.006*np.sin(A_*9+ph[0]+t)+.003*np.sin(A_*17+ph[1]-t*1.5)+.004*np.sin(A_*31+ph[2]))*(.25+.75*t)*(1+.6*t); f-=.012*(1-t)**6; x=(X+f)*k(s_); z=-.01+np.where(c>0,F,K)*k(c)+f*c; yy=y-.020*np.cos(A_*2.1+ph[3])*t+.012*np.exp(-t*14)*np.cos(A_*3)
        R.append(np.stack([x,yy,z],1)); U+=[((j)/(n-1),t) for j in range(n)]
    P=np.concatenate(R); o=outward(loft(R,(0,0),closed=False)); fall(o,off*.72,1.44,46,shrink=-.05,bend=.5,mass=.35); P0=pts(o); o=torn(o,y0+.005,hem,seed) if hem else o; displace(o,lambda P:.0035*nz(P*V3(1,.6,1),12)+.0015*nz(P,34)); base=fabric(col,wearn,9); f=painter(P0,np.array(U),img,base) if img is not None else base; o=solid(sub(o,1),.003,1.,0); return loosen(Piece(o,tris,f,.9,w=w_cape,bump=(520,.25),dens=1.15),1.40,y0,.22)

TIRED={'ex:eye-*-closure':.20,'ex:eyebrows-*-inner-up':.22,'mouth/mouth-angles-down':.35,'lr:eyes/eye-bag-incr':.55}
RF=os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs/')
def testa_tobia():
    """Volto dalla foto: forma da tre viste, pelle proiettata, capelli mossi."""
    import face
    L=Look(('young','caucasian','male'),'brownlight',9,'#22170f',sex='male',age=.30,weight=-.02,muscle=.05,morph={'lr:eyes/eye-bag-incr':.8},photo=RF+'tobia_volto.npz',size=.95,collo=.026,eyetint=(.66,.60,.57),lash=None,grip=(1.,.55))
    L.line=(-.012,.0,-.002)
    z0=L.h.eye[2]-.065; Zt=[-.110,-.042,-.036,-.031,-.026,-.022,-.004,.010,.022,.040,.060,.100]; Yt=[-.086,-.080,-.072,-.040,-.010,.000,-.004,.012,.044,.066,.069,.074]
    def m(P):                                    # attaccatura letta nel profilo: tempie arretrate, basetta stretta, dietro l'orecchio scende dritta fino alla nuca
        z=np.clip(P[:,2]-z0,-.12,.12); y=lambda q:np.interp(q,Zt,Yt); pe=np.where(z<-.020,(y(z+.003)-y(z-.003))/.006,0); return (P[:,1]-L.ey-y(z)-.003*np.sin(P[:,0]*160+P[:,2]*90))/np.sqrt(1+pe**2)
    L.h.skinf=face.photoskin(L.h,RF+'tobia_volto.npz',RF+'tobia_volto.jpg',L.h.skinf,os.path.join(os.environ.get('CLOTH_CACHE','/tmp'),'pelle_tobia.png'),scalp=lambda P:m(P)-.018,patch=(665,861,840,1006),grigi=True); L.photo(); *k_,et=L._skin; L._skin=(*k_,lambda P,N:et(P,N)*(1-ss(.0068,.0058,np.hypot(np.abs(P[:,0])-L.e[0],P[:,1]-L.e[1]))[:,None]*V3(.42,.46,.40)))   # iride scura
    bs=lambda p:float(ss(L.ey-.015,L.ey-.055,p[1])*ss(z0-.01,z0-.03,p[2]))
    def flow(p,n):                               # dalla vertigine in avanti, frangia spazzata verso la sua destra, lati e nuca in giu'
        d=p-V3(.012,L.top-.012,z0-.045); f=V3(d[0]*1.1-.03,-.02,d[2]); f/=np.linalg.norm(f)+1e-9; s_=ss(L.top-.045,L.top-.095,p[1]); fr=ss(z0+.03,z0+.075,p[2]); return f*(1-s_)+V3(.06*np.sign(p[0]),-1.,-.40+.75*bs(p))*s_*(1-fr)+V3(-.55,-.10,.45)*fr
    im=os.path.join(os.environ.get('CLOTH_CACHE','/tmp'),'capelli_tobia.png'); t=face.capelli(L.h,RF+'tobia_volto.npz',RF+'tobia_volto.jpg',756,m,im,(665,861,840,1006)); cap=chioma(L,lambda P:m(P)-.011,t,im); L.P.append(cap); bv=cap.base; mh=lambda P:m(P)-.003-.012*ss(L.ey-.015,L.ey-.055,P[:,1])*ss(z0-.004,z0-.024,P[:,2]); hl=lambda p:(.026+.023*ss(L.ey+.035,L.ey+.095,p[1]))*(1-.62*bs(p))   # sfumatura bassa sulla nuca
    su=lambda P:np.minimum(mh(P),P[:,1]-L.ey-.075)   # in cima: ciocche piu' lunghe e spettinate
    for sd,n,off,lift,w,ln,mk in((1,620,(.000,.003),.07,.0085,1.,mh),(5,330,(.001,.005),.18,.0060,1.05,mh),(12,420,(.001,.005),.20,.0075,1.10,su),(7,240,(.002,.007),.34,.0050,1.18,su),(8,150,(.003,.008),.50,.0028,1.25,mh)): L.P.append(Cards(L.h,bv,roots(L,n,mk,sd),flow,lambda p:hl(p)*ln,'#1f1813',width=w,lift=lambda p,q=lift:q*(1-.75*bs(p)),seg=5,curl=.10,grav=.35,off=off,seed=sd,tight=4.,wave=(.35,5.0),coh=.45))
    te=lambda P:np.min([P[:,1]-L.ey+.016,L.ey+.066-P[:,1],np.abs(P[:,0])-.050,z0+.034-P[:,2],P[:,2]-z0+.014,m(P)+.030],0)-.004   # tempie e basette: peli corti dove la foto sfuma
    L.P.append(Cards(L.h,bv,roots(L,460,te,11),lambda p,n:V3(.05*np.sign(p[0]),-1.,-.45),lambda p:.0085+.006*float(ss(-.012,.0,m(p[None])[0])),'#1f1813',width=.0045,lift=lambda p:.05,seg=2,curl=.02,grav=.2,off=(.0,.0012),seed=11,tight=4.,wave=(.1,5.0),coh=.7))
    return L,L.flesh()
def tobia():
    """Il commesso 0417: un dipendente qualunque. Felpa rossa col marchio, pantaloni da lavoro, antinfortunistiche, mani nude."""
    L,P=testa_tobia(); return sottocollo(L,P)+uniform(L)
def old_man(alive,v):
    L=Look(('old','caucasian','male') if v==0 else ('old','asian','male'),('grey','bluegreen')[v],9,'#a9a498',tint=(1.0,.93,.86),red=.55,bags=.85,sallow=.2,lips=(.93,.80,.78),lash='#8a8478',seed=2+v,scalp='#8f8a80',moles=10,eyetint=(.82,.80,.74),sex='male',age=(.92,.86)[v],weight=(-.1,.25)[v],muscle=-.45,morph={'nose/nose-volume-incr':.5,'nose/nose-scale-vert-incr':.3,'nose/nose-point-down':.35,'nose/nose-hump-incr':.35,'lr:ears/ear-scale-incr':.6,'lr:ears/ear-wing-incr':.3,'lr:eyes/eye-bag-incr':.9,'neck/neck-double-incr':.2,'mouth/mouth-laugh-lines-in':.5,'ex:eye-*-closure':(.24,.12)[alive],'ex:eyebrows-*-inner-up':.34,'mouth/mouth-angles-down':(.45,.0)[alive]})
    L.line=(0,.03,0); hv=L.bv(); L.P.append(Cards(L.h,hv,roots(L,250,lambda P:np.minimum(scalp_line(L,P,0,.03,0),(L.ey+(.062 if not alive else .2)-P[:,1])),1),lambda p,n:V3(0,-.9,-.55),.034,'#c2bdb1',width=.011,lift=.10,seg=4,curl=.1,grav=.6,off=(.0015,.007),seed=2)); return L
def fibers(paths,r,h,h2,tris,w=w_head,dens=1.4,vox=.0022,rough=.5):
    """Peli veri sulla versione densa, guscio semplificato su quella leggera."""
    hi=join([tube(p,r*np.linspace(1,.25,len(p)),n=5,smooth=9) for p in paths]); lo=copy(hi); mod(lo,'REMESH',mode='VOXEL',voxel_size=vox); bakemods(lo); mod(lo,'SMOOTH',iterations=3); bakemods(lo); mod(lo,'DECIMATE',ratio=min(1,FITTO*tris/2/len(lo.data.polygons))); bakemods(lo); return Piece(hi,tris,strands(h,h2),rough,w=w,dens=dens,lo=lo,bump=None)
def moustache(L,col,n=260,w=.030,drop=.010):
    rs=np.random.RandomState(1); h=L.h; M=[]; my=h.nose[1]-.0155
    for i in range(n): t=rs.rand()**.8; sg=rs.choice((-1,1)); x=sg*(.001+w*t); y=my-.004*t+rs.uniform(-.004,.004); z=surfz(L,x,y); p=V3(x,y,z); y2=y-.011-drop*t; x2=x+sg*(.004+.004*t); M.append([p-V3(0,0,.002),p+V3(sg*.002,-.004,.0032),V3(x2*.98+x*.02,(y+y2)/2-.002,max(z,surfz(L,x2,(y+y2)/2))+.0032),V3(x2,y2,surfz(L,x2,y2)+.0012)])
    return fibers(M,.00062,col[0],col[1],520)
def flatcap(L,cols,ticket=None,seed=0):
    y=L.ey+.050; o=.010; R=[L.skull(y,o),L.skull(y+.010,o+.003)]
    for dy,ax,fz,bz in((.028,.016,.030,.016),(.052,.010,.024,.006),(.072,-.014,-.002,-.020),(.082,-.052,-.050,-.062)): R.append(ring(y+dy,L.hw+ax,L.hd+fz,L.hd+bz,z0=L.hz,n=36))
    c=sub(loft(R,(0,1)),2); push(c,(0,y+.05,L.hz+L.hd),(.10,.045,.05),(0,-.020,.010),False); displace(c,lambda P:.0025*nz(P,40)+.0022*np.sin(np.arctan2(P[:,2],P[:,0])*9)*ss(y+.02,y+.05,P[:,1])); t=np.linspace(-1,1,25); vz=sub(loft([np.stack([t*(L.hw*.86-.01*q**2),y+.002-.010*q-.016*t**2,L.hz+L.hd+.004+.044*q*np.sqrt(np.maximum(0,1-(t*.96)**2))-.052*t**2],1) for q in np.linspace(0,1,7)],(0,0),closed=False),1); vz=solid(vz,.005,0.,1); T=tree(c)
    out=[Piece(join([c,vz,ell((0,y+.083,L.hz),(.009,.004,.009),lev=2)]),1100,fabric(cols,.25,14,check()),.95,w=w_head,dens=1.3,bump=(520,.5))]
    if ticket:                                   # il numeretto infilato nella fascia
        g=textimg(300,380,'#d9cfae',[('#rect',0,0,300,70,'#7d1614'),('TURNO',150,36,50,'#efe9da'),(ticket,150,210,190,'#1a1613')]); o,_=patch(T,(.062,y+.036,0),(-.32,0,-1),.021,.027,.004,.001,n=30,round_=.0); q=pts(o); r=q-q.mean(0); rt=V3(1,0,-.32)/np.linalg.norm((1,0,-.32)); U=np.stack([r@rt/.042+.5,.5-r[:,1]/.054],1); p=Piece(o,20,painter(q,np.clip(U,0,1),g,lambda P,N:np.ones((len(P),3))*.8),.8,w=w_head,bump=None,dens=2.4,lo=patch(T,(.062,y+.036,0),(-.32,0,-1),.021,.027,.004,.001,n=4,round_=.0)[0]); p.noao=True; out.append(p)
    return out
def shopping(L,side=1,col='#c9c3b2',txt=True):
    """Borsa della spesa vuota appesa all'avambraccio: segue il polso."""
    x=side*.655; z=-.062; R=[]
    for y,a,b in((1.33,.075,.010),(1.28,.105,.030),(1.20,.120,.044),(1.10,.122,.050),(1.04,.110,.042),(1.022,.06,.02)): R.append(ring(y,b,a,a,z0=z,n=28,e=2.6,x0=x))
    o=sub(loft(R,(0,1)),2); displace(o,lambda P:.007*nz(P*V3(1,.6,1),17)+.0035*nz(P,45)); h_=[tube([(x+s*.004,1.325,z+q*.05),(x+s*.006,1.40,z+q*.034),(x,1.482,z),(x-s*.006,1.40,z+q*.030),(x-s*.004,1.325,z+q*.045)],.0045,n=6,flat=.4,smooth=16) for s,q in((1,1),(1,-1))]; c=lin(col); g=textimg(512,512,'#ffffff',[('ETERNA',256,150,104,'#7d1614'),('SEMPRE',256,300,76,'#7d1614'),('APERTI',256,390,76,'#7d1614')])
    def f(P,N): C=np.tile(c,(len(P),1))*(1+.2*nz(P,30))[:,None]; u=np.clip(((P[:,2]-z)/.20*(-side)+.5)*511,0,511).astype(int); v=np.clip((1.28-P[:,1])/.22*511,0,511).astype(int); k=g[v,u]; return np.where(((np.abs(P[:,0]-x)>.022)&(P[:,1]>1.06)&(P[:,1]<1.28))[:,None],C*k,C)
    sd='l' if side>0 else 'r'; return Piece(join([o]+h_),760,f,.45,w=lambda P:np.tile(w_bone('lowerarm_'+sd)(P[:1]),(len(P),1)),bump=(160,.3))
def pensionato(v=0,alive=False):
    """Il Vacuo: aspetta da cosi' tanto che i bollini gli sono cresciuti addosso."""
    L=old_man(alive,v); L.P.append(moustache(L,('#a8a398','#dcd8cc')) if v==0 or alive else Cards(L.h,L.bv(),[],None,.01,'#fff') if 0 else moustache(L,('#a8a398','#dcd8cc'),160,.026,.004)); P=L.flesh(); bd=body(L.h); g=('#6f5a38','#46535a')[v]; 
    if alive: g='#5b2f2a'
    tr=trousers(('#4b4a43','#3e362e')[v],bd,wear=.3); sh=Piece(sub(outward(loft(torso(.007,y0=.92),(0,0))),2),420,fabric('#c3c8c6',.12,12),.85)
    ed=lambda q:.004+.105*max(0,(q-1.17)/.29)**1.15; o=panel(ed,.90,1.462,.021,rows=40); fall(sub(o,1),.010,1.38,34,shrink=-.09,bend=.5,hold=lambda P:.8*(P[:,1]<.945)+.9*(P[:,2]>.02)*(np.abs(P[:,0])<.05)); o=solid(sub(o,1),.006,1.,0); displace(o,lambda P:.006*nz(P*V3(1,.5,1),11)+.006*crease_n(np.arctan2(P[:,2],P[:,0]),P[:,1],1.8,12,.06,2.)*np.exp(-((P[:,1]-1.04)/.10)**2)+.003*nz(P,24)); T=tree(o,sh.hi)
    pk=lambda P:(np.abs(np.abs(P[:,0])-.095)<.045)&(np.abs(P[:,1]-1.00)<.045)&(P[:,2]>0)
    def knit(P,N,C): e=np.array([ed(q) for q in P[:,1]]); f=(P[:,2]>.02)&(np.abs(np.abs(P[:,0])-e)<.015); C=mixc(C,C*.6,f); a=np.arctan2(P[:,2]+.01,P[:,0]); C=mixc(C,C*.72,((np.abs(P[:,1]-1.043)<.005)&pk(P))*1.); return C*(1-.20*(np.sin(a*62)>.3)*(P[:,1]>.945)*(~f)-.25*(np.sin(a*95)>0)*(P[:,1]<.945))[:,None]
    def elbow(P,N,C): k=((np.abs(P[:,0])-.466)/.050)**2+((P[:,2]+.10)/.045)**2; C=C*(1-.25*(np.sin(np.arctan2(P[:,2]+.066,P[:,1]-1.44)*28)>0)*(np.abs(P[:,0])>.655))[:,None]; return mixc(mixc(C,lin('#3d2718'),ss(1.06,.98,k)),lin('#b59a6a'),(np.abs(k-.86)<.06)*(np.sin(np.arctan2(P[:,2]+.1,np.abs(P[:,0])-.466)*26)>0)*.8)
    sl=sleeves(.013,1.,.70); zz=lambda q:-.01+prof(q)[1]+.030
    bow=[] if not alive else [Piece(join([ell((s*.028,1.452,L.nz+L.nr+.026),(.028,.017,.010),rot=(0,0,s*10)) for s in(1,-1)]+[ell((0,1.452,L.nz+L.nr+.032),(.009,.010,.009),lev=2)]),260,fabric('#3a1d22',.1,20,lambda P,N,C:mixc(C,lin('#b8a878'),(np.sin(P[:,0]*520)*np.sin(P[:,1]*520)>.72)*.8)),.5,w=L.near)]
    P+=wear(L,[placket(.915,1.17,.021,fabric(g,.35,8),.012),tr,sh,loosen(Piece(o,1700,fabric(g,.35,8,knit),.95,w=near_skirt(L,.5),bump=(520,.55)),1.05,.88,.03),Piece(sl,1300,fabric(g,.35,8,elbow),.95,bump=(420,.55)),Piece(join([ell((0,q,zz(q)),(.009,.009,.004),lev=2) for q in(.96,1.03,1.10,1.165)]),130,flat('#2c1c10'),.35,bump=None),neckpiece(L,'#c3c8c6'),*(bow or [tie(L,('#4c2129','#2b3f30')[v],'#9c844a',1.12,.020)]),*shoes('#33211a','#17100b',1.,'dress')])
    if alive: P+=flatcap(L,'#4e4a42','47')
    else:
        rs=np.random.RandomState(3+v); S=[(s*(.055+.10*rs.rand()),y+rs.uniform(-.012,.012),1) for y in np.arange(.96,1.40,.030) for s in(1,-1) if rs.rand()<.80]+[(rs.uniform(-.13,.13),rs.uniform(.98,1.40),-1) for _ in range(20)]; q=stickers(T,S,.0125,seed=v); q.w=L.near; P.append(q); cp=flatcap(L,('#5d5340','#3b4249')[v],('46','12')[v]); P+=cp
    # occhiali da lettura appesi al cordino
    gy=1.235; gz=front(T,0,gy,.012); gl=[tube([(s*.027+.021*math.cos(a),gy-.004+.016*math.sin(a),gz) for a in np.linspace(0,2*np.pi,21)],.0016,n=5) for s in(1,-1)]+[tube([(-.008,gy,gz),(0,gy+.004,gz+.002),(.008,gy,gz)],.0015,n=5)]; P.append(Piece(join(gl),340,flat('#8a7136'),.3,metal=.9,w=L.near,bump=None)); P.append(Piece(join([tube([(s*.048,gy+.002,gz),(s*.070,1.33,front(T,s*.070,1.33,.005)),(s*(L.nr+.022),1.45,L.nz+.052),(s*(L.nr+.022),1.478,-.03)],.0016,n=5,smooth=14) for s in(1,-1)]),150,flat('#1d1916'),.8,w=L.near,bump=None))
    P.append(shopping(L)); return P
def pensionata(v=0):
    """La Signora: sciarpa di scontrini lunga ventotto anni, borsetta stretta, spilla buona della domenica."""
    L=Look(('old','caucasian','female'),('grey','brownlight')[v],7,'#8f887c',tint=(1.0,.93,.87),red=.45,bags=.85,sallow=.2,arms=.66,legs=True,lips=(.92,.52,.52),lash='#4a4038',seed=7+v,scalp='#8f8a86',moles=8,eyetint=(.82,.80,.74),sex='female',age=(.92,.86)[v],weight=(.45,.05)[v],muscle=-.4,morph={'nose/nose-volume-incr':.35,'nose/nose-point-down':.3,'lr:eyes/eye-bag-incr':.8,'neck/neck-double-incr':.5,'mouth/mouth-laugh-lines-in':.6,'ex:eye-*-closure':.22,'ex:eyebrows-*-inner-up':.32,'mouth/mouth-angles-down':.45})
    hv=L.bv(); L.P.append(Cards(L.h,hv,roots(L,150,lambda P:np.minimum(scalp_line(L,P),P[:,2]-L.hz-.045),1),lambda p,n:V3(.8*np.sign(p[0]+.004),.1,-.55),.050,'#b9b4b2',width=.016,lift=.35,seg=6,curl=.5,grav=.3,off=(.003,.010),seed=2)); P=L.flesh()
    c0=('#4a3b4c','#34444c')[v]; tw=lambda P,N,C:C*(1+.55*nz(P,330)+.35*nz(P*V3(1,.3,1),190))[:,None]; ed=lambda q:.003; o=panel(ed,.50,1.462,.022,rows=58,flare=.17,n=72); fall(sub(o,1),.014,1.30,40,shrink=-.07,bend=.9,hold=lambda P:.9*(P[:,2]>0)*(np.abs(P[:,0])<.035)); o=solid(sub(o,1),.005,1.,0); displace(o,lambda P:(.012*np.sin(np.arctan2(P[:,2]+.01,P[:,0])*9+.6+P[:,1]*2)*ss(.95,.52,P[:,1])+.005*nz(P*V3(1,.4,1),11)+.0025*nz(P,26)+.006*crease_n(np.arctan2(P[:,2],P[:,0]),P[:,1],1.8,14,.05,4.)*np.exp(-((P[:,1]-1.07)/.07)**2)))
    zz=lambda q:-.01+prof(q,1.,.022,0,.17)[1]+.007; pl=placket(.50,1.445,.022,fabric(c0,.25,8,tw),.020,.17); cf=ell((0,1.44,-.03),(.13,.05,.115),lev=4)
    P+=wear(L,[loosen(Piece(o,2300,fabric(c0,.25,8,tw),.9,w=near_skirt(L,.82),bump=(420,.35)),1.0,.50,.09),pl,Piece(sleeves(.014,1.,.690),1300,fabric(c0,.25,8,tw),.9,bump=(420,.35)),Piece(join([ell((0,q,zz(q)),(.012,.012,.005),lev=2) for q in(1.36,1.24,1.12,1.0,.88,.76,.64)]),200,flat('#1c1214'),.3,bump=None),neckpiece(L,c0,[o],drop=.055,open=.45),*shoes('#2c1816','#140d08',.95,'dress')])
    h=L.h; cy=(L.top+h.chin)/2; hh=(L.top-h.chin)/2; sc=ell((0,cy+.004,L.hz-.006),(L.hw+.017,hh+.022,L.hd+.016),lev=6); push(sc,(0,h.chin-.01,L.hz-.02),(.09,.06,.07),(0,-.035,-.004),False); Q=pts(sc); face=np.sqrt((Q[:,0]/(L.hw*.86))**2+((Q[:,1]-cy+.004)/(hh*.92))**2); b=bmesh.new(); b.from_mesh(sc.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.verts[i] for i in np.nonzero(((face<1)&(Q[:,2]>L.hz))|(Q[:,1]<h.chin-.052))[0]],context='VERTS'); b.to_mesh(sc.data); b.free(); mod(sc,'SMOOTH',iterations=16,factor=.5); bakemods(sc); mod(sc,'SHRINKWRAP',target=headmesh(L),wrap_mode='OUTSIDE',wrap_method='NEAREST_SURFACEPOINT',offset=.007); bakemods(sc); mod(sc,'SMOOTH',iterations=5,factor=.4); bakemods(sc); displace(sc,lambda P:.0050*np.sin(P[:,1]*85+np.abs(P[:,0])*70+3*nz(P,12))*ss(cy+.05,h.chin,P[:,1])+.003*nz(P,25)); sc=solid(sc,.004,1.,1)
    kz=surfz(L,0,h.chin+.004)-.004; ky=h.chin-.016; kn=[sc,ell((0,ky,kz),(.016,.013,.012)),lock([(0,ky,kz),(.026,ky-.030,kz+.030),(.046,ky-.075,kz+.050)],.022,.25),lock([(0,ky,kz),(-.028,ky-.034,kz+.028),(-.038,ky-.088,kz+.048)],.022,.25)]; cc=('#5e2229','#6d5a2c')[v]
    def pz(P,N,C): u,w_=P[:,0]*1.0+P[:,2]*.6,P[:,1]; q=np.sin(u*230)*np.sin(w_*230); C=mixc(C,lin('#c9b98e'),ss(.80,.92,q)); f=np.sqrt((P[:,0]/(L.hw*.86))**2+((P[:,1]-cy)/(hh*.92))**2); return mixc(C,lin('#c9b98e'),((np.abs(f-1.13)<.012)&(P[:,2]>L.hz))*.8)
    P.append(Piece(join(kn),1700,fabric(cc,.2,14,pz),.62,w=w_head,dens=1.3,bump=(700,.2)))
    e=L.e; gz=surfz(L,e[0],e[1]+.022)+.009; G_=[mirx(tube([(e[0]+.0245*math.cos(a),e[1]-.005+.0185*math.sin(a),gz-.006*max(0,math.cos(a))) for a in np.linspace(0,2*np.pi,25)],.0015,n=6)),tube([(-(e[0]-.0245),e[1],gz),(0,e[1]+.004,gz+.006),(e[0]-.0245,e[1],gz)],.0014,n=6,smooth=8),mirx(tube([(e[0]+.0245,e[1],gz-.006),(L.hw+.010,e[1]+.004,.05),(L.hw+.014,e[1]+.004,.010)],.0014,n=6,smooth=8))]; P.append(Piece(join(G_),720,flat('#7a6434'),.3,metal=.85,w=w_head,bump=None))
    # sciarpa di scontrini: testo termico sbiadito, due code fino alle ginocchia
    T=tree(o); rs=np.random.RandomState(5); I=[('ETERNA',150,50,44,'#4b4a56'),('Via del Turno 1998',150,92,20,'#6b6a74')]
    for k in range(44): y=130+k*42; I.append((rs.choice(('CRUDO 2 ETTI','PENTOLA OMAGGIO','LATTE','PANE RAFF.','BOLLINO x1','RESTO','SCONTO SOCI','CASSA 4')),14,y,23,'#5b5a66','lm')); I.append((f'{rs.randint(0,30)},{rs.randint(10,99)}',288,y,23,'#5b5a66','rm'))
    im=textimg(300,2000,'#ddd9cd',I); 
    def tail(s,w0,yb,wob): t=np.linspace(0,1,64); R=[];U=[]; [ (R.append(np.stack([s*(.062+.016*math.sin(q*7+s))+np.linspace(-w0,w0,5),np.full(5,1.432-(1.432-yb)*q),np.array([front(T,s*(.062+.016*math.sin(q*7+s))+x,1.432-(1.432-yb)*q,.010+wob*abs(math.sin(q*21+s))) for x in np.linspace(-w0,w0,5)])],1)),U.extend([(.5+.5*x/w0,q) for x in np.linspace(-w0,w0,5)])) for q in t]; return R,U
    A_=[]; 
    for s,yb,w0 in((1,.62,.034),(-1,.80,.034)): R,U=tail(s,w0,yb,.010); A_.append((R,U))
    ph=np.linspace(0,2*np.pi,60); 
    for rr,yy,tl in((.050,1.468,.018),(.040,1.492,-.012)): R=[np.stack([(L.nr+rr+.004*math.sin(a*9))*math.cos(a)*np.ones(5),yy+tl*math.sin(a)+np.linspace(.028,-.028,5),L.nz-.004+(L.nr+rr+.004*math.sin(a*7))*math.sin(a)*np.ones(5)+np.linspace(0,.010,5)],1) for a in ph]; A_.append((R,[(x,a/6.28) for a in ph for x in np.linspace(0,1,5)]))
    os_=[]; PP=[]; UU=[]
    for R,U in A_: q=loft(R,(0,0),closed=False); os_.append(solid(sub(q,1),.0014,0.,0)); PP.append(np.concatenate(R)); UU+=U
    P.append(loosen(Piece(join(os_),1100,painter(np.concatenate(PP),np.array(UU),im,lambda P,N:np.ones((len(P),3))*.8),.75,w=near_skirt(L,.82),bump=(300,.15),dens=1.3),1.35,.62,.12))
    bx,by=-.082,1.352; bz=front(T,bx,by,.004); P.append(Piece(join([ell((bx,by,bz),(.019,.024,.006),lev=3)]+[ell((bx+.021*math.cos(a),by+.026*math.sin(a),bz),(.0052,.0052,.004),lev=1) for a in np.linspace(0,2*np.pi,15)[:-1]]),420,lambda P,N:mixc(np.tile(lin('#a98a42'),(len(P),1)),lin('#e4d9c3'),(np.hypot((P[:,0]-bx)/.015,(P[:,1]-by)/.019)<1)*1.),.3,metal=.5,w=L.near,bump=None))
    x=-.640; z=-.062; R=[ring(y,b,a,a,z0=z,n=26,e=3.4,x0=x) for y,a,b in((1.335,.070,.012),(1.325,.092,.022),(1.27,.108,.038),(1.20,.112,.044),(1.165,.100,.036))]; bg=sub(loft(R,(1,1)),2); hd=[tube([(x+s*.012,1.33,z+q*.052),(x+s*.010,1.42,z+q*.044),(x,1.486,z),(x+s*.010,1.42,z-q*.044),(x+s*.012,1.33,z-q*.052)],.0050,n=8,smooth=18) for s,q in((1,1),(-1,1))]; P.append(Piece(join([bg]+hd),620,fabric('#2b1512',.25,16),.34,w=lambda P:np.tile(w_bone('lowerarm_r')(P[:1]),(len(P),1)))); P.append(Piece(join([ell((x-.004,1.345,z+s*.010),(.008,.009,.009),lev=2) for s in(1,-1)]+[tube([(x,1.338,z-.07),(x,1.338,z+.07)],.006,n=8)]),160,flat('#a98a42'),.28,metal=.9,w=lambda P:np.tile(w_bone('lowerarm_r')(P[:1]),(len(P),1)),bump=None)); return P
def cardboard(L,s,T):
    """Spallaccio fatto di scatoloni e nastro."""
    im=textimg(512,512,'#8d6c43',[('FRAGILE',256,150,96,'#5a1512'),('ALTO',256,260,84,'#2a1d12'),('ETERNA',256,390,70,'#2a1d12')]); PL=[]
    for k,(x,y,rx,ry,t) in enumerate(((.185,1.462,.080,.030,-10),(.245,1.440,.074,.036,-20),(.300,1.424,.066,.040,-26))):
        a=np.linspace(-1.35,1.35,15); R=[np.stack([np.full(15,x)+q*rx*.62+.004*np.abs(a),y+(ry+.042-.010*k)*np.cos(a)*1.0-.040+(-.10*q*rx if t else 0)-q*rx*.28,-.055+(.092-.004*k)*np.sin(a)],1) for q in np.linspace(-1,1,7)]; o=loft(R,(0,0),closed=False)
        N=nrm(o); o.data.flip_normals() if N[:,1].mean()<0 else None; PL.append(solid(o,.007,1.,0))
    o=join(PL); o=sub(o,2); P0=pts(o)
    def f(P,N): u=np.clip(((P[:,2]+.055)/.20+.5)*511,0,511).astype(int); v=np.clip((np.abs(P[:,0])-.13)/.24*511,0,511).astype(int); C=im[v,u]*(1+.20*nz(P,30))[:,None]; C=mixc(C,lin('#b3a274'),(np.abs(np.abs(P[:,2]+.055)-.050)<.011)*.75); return mixc(C,C*.6,(np.sin(np.abs(P[:,0])*1500)>.2)*(np.abs(N[:,0])>.6)*.7)
    return mirx(o),f
def scaffalista(v=0):
    """Il Responsabile: si e' costruito l'armatura con gli scatoloni che deve svuotare."""
    L=Look((('young','caucasian','male'),('young','african','male'))[v],('blue','brown')[v],(1,12)[v],('#4a3220','#0f0b09')[v],arms=.66,red=(.38,.12)[v],bags=(.75,.55)[v],tint=((.99,.91,.85),(1.12,1.0,.94))[v],stubble=(.35,.45)[v],beard=('#4a3423','#0d0a08')[v],seed=11+v,scalp=('#38271a','#0e0a08')[v],freckles=(.7,0)[v],sex='male',race=('caucasian','african')[v],age=(.12,.30)[v],weight=(.0,.25)[v],muscle=(.40,.6)[v],morph={**TIRED,'chin/chin-width-incr':.35,'ex:eye-*-closure':.13,'ex:eyebrows-*-inner-up':.10,'mouth/mouth-angles-down':.22,'nose/nose-width2-incr':.2})
    hv=L.bv(); L.P.append(Cards(L.h,hv,roots(L,210,lambda P:np.minimum(scalp_line(L,P),L.ey+.060-P[:,1]),1),lambda p,n:V3(0,-.8,-.6),.024,('#4a3220','#120d0a')[v],width=.010,lift=.12,seg=4,grav=.4,off=(.001,.005),curl=(.05,.6)[v],seed=2)); P=L.flesh(False)+gloves(L.h,('#8a7a4e','#5a5f63')[v],'#1d1e20')+uniform(L,.14,'#2c313a'); T=L.sw.tree; P.append(nametag(T,-.078)); P+=wear(L,[lumbar([L.sw.hi],1.00),*kneepads(tree(L.tr.hi))])
    o,f=cardboard(L,1,T); P.append(Piece(o,1500,f,.92,w=lambda P:.62*L.near(P)+.38*w_shoulder(P),bump=(260,.25)))
    st=[ribbon([L.sw.hi],lambda t,s=s:(s*(.35+t*2.35),1.455-.36*math.sin(math.pi*min(1,t*1.0))**.8),.026,.006,n=46,m=4,thick=.002)[0] for s in(1,-1)]; P.append(Piece(join(st),620,fabric('#a58a55',.3,20),.35,w=L.near,bump=None))
    # cinque stelle di valutazione, una per ogni anno senza ferie
    P.append(Piece(join([star(T,-.110+.017*i,1.268) for i in range(5)]),200,flat('#a98a42'),.3,metal=.8,w=L.near,bump=None))
    y=L.ey+.046; c=sub(loft([L.skull(y+dy,.011) for dy in np.linspace(0,1,9)**.8*(L.top-y+.002)],(0,1)),3); c=solid(c,.004,1.,0); displace(c,lambda P:-.0020*np.exp(-(np.sin(np.arctan2(P[:,2]-L.hz,P[:,0])*3)/.05)**2)*(P[:,1]>y+.02)+.0025*nz(P,26)); t=np.linspace(-1,1,25); vz=solid(sub(loft([np.stack([L.hw*.92*t*(1-.08*q*q),y+.004-.010*q-.024*t**2*(.4+.6*q),L.hz+L.hd+.002+(.012+.070*q)*np.sqrt(1-(t*.985)**2)-.052*t**2],1) for q in np.linspace(0,1,9)],(0,0),closed=False),1),.004,0.,1); yc=y+.040; em=logo(tree(c),(0,yc-.002,0),(0,0,-1),.026,fabric(UNI,.2,14)); em.w=w_head
    P+=[em,Piece(c,800,fabric(UNI,.3,14),.85,w=w_head,bump=(700,.3)),Piece(vz,260,fabric('#5e1212',.3,14),.8,w=w_head,bump=(700,.3))]
    X,F,K=prof(.95); th=lambda s:(lambda P:np.tile(w_bone('thigh_'+s)(P[:1]),(len(P),1))); g=V3(-(X+.034),.80,.01); P.append(Piece(join([rbox(g+V3(0,.045,.020),(.020,.030,.062),.009),rbox(g+V3(0,-.010,-.012),(.016,.040,.018),.007,(12,0,0)),rbox(g+V3(-.001,.082,.0),(.017,.014,.026),.006)]),260,fabric('#b08a1e',.4,24),.5,w=th('r'))); c=V3(X+.030,.79,.0); P.append(Piece(join([rbox(c,(.014,.060,.046),.006),rbox(c+V3(.013,.018,0),(.006,.034,.040),.004)]),200,fabric('#26282c',.4,24),.6,w=th('l'))); pn=[tube([c+V3(.008,.05,z),c+V3(.008,.10,z)],.0042,n=7) for z in(-.025,-.008,.012)]; P.append(Piece(join(pn),90,lambda P,N:mixc(np.tile(lin('#1b2f5a'),(len(P),1)),lin('#8c1a1b'),(P[:,2]>.0)*1.),.4,w=th('l'),bump=None)); return P
def w_shoulder(P):
    W=W0(P); l=P[:,0]>=0; W[l,ix('upperarm_l')]=1; W[~l,ix('upperarm_r')]=1; return W
def star(T,x,y,r=.0075):
    z=front(T,x,y,.0025); a=np.linspace(0,2*np.pi,11)[:-1]+np.pi/2; q=np.where(np.arange(10)%2,.42,1.)*r; o=obj(np.concatenate([np.stack([x+q*np.cos(a),y+q*np.sin(a),np.full(10,z)],1),[(x,y,z+.0030)]]),[[i,(i+1)%10,10] for i in range(10)]); return o
def cassiera():
    """La Cassiera: bandoliera di rotolini, tutore al polso, crocchia fatta in ventotto secondi netti."""
    L=Look(('young','caucasian','female'),'green',2,'#4e2415',arms=.66,red=.35,bags=.95,tint=(1.0,.92,.87),freckles=1.,lips=(.95,.60,.58),seed=21,scalp='#4a2010',sex='female',age=.24,weight=-.05,morph={**TIRED,'ex:eye-*-closure':.18,'lr:eyes/eye-bag-incr':.75,'mouth/mouth-angles-down':.28,'mouth/mouth-lowerlip-volume-incr':.3,'ex:eyebrows-*-inner-up':.18,'nose/nose-point-up':.15}); hv=L.bv(); bc=V3(0,L.top-.004,L.hz-L.hd*.72)
    H1=Cards(L.h,hv,roots(L,420,lambda P:scalp_line(L,P),1,edge=.8),lambda p,n:(bc-p)/np.linalg.norm(bc-p),lambda p:np.linalg.norm(bc-p)*1.12,'#6b2e17',width=.017,lift=.02,seg=7,grav=0.,off=(.0015,.006),seed=1,tight=4.); H2=bun(L,bc+V3(0,.012,-.018),.036,130,'#6b2e17'); rs=np.random.RandomState(4); fr=[q for q in roots(L,900,lambda P:np.minimum(scalp_line(L,P),.010-scalp_line(L,P)),5) if q[0][2]>L.hz-.01]; H3=Cards(L.h,hv,fr[:26],lambda p,n:V3(.35*np.sign(p[0]),-.8,.25),.085,'#6b2e17',width=.006,lift=.35,seg=7,grav=.8,curl=.35,off=(.004,.012),seed=6); L.P.append(merge([H1,H2,H3]))
    P=L.flesh()+uniform(L,.10,'#2c313a'); T=L.sw.tree; P.append(nametag(T,-.078)); yb=L.ey-.012; ny=L.h.nose[1]
    hs=[tube([((L.hw+.022)*math.cos(a),yb+(L.top-yb+.016)*math.sin(a),L.hz+.018) for a in np.linspace(0,np.pi,26)],.0050,n=8,flat=.55),mirx(rbox((L.hw+.024,yb,L.hz-.006),(.009,.025,.021),.008)),mirx(ell((L.hw+.017,yb,L.hz-.006),(.010,.028,.025))),tube([(L.hw+.028,yb-.012,L.hz+.006),(L.hw+.020,yb-.045,L.hz+.050),(.056,ny-.044,.112),(.036,ny-.048,.126)],.0022,n=6,smooth=14),ell((.034,ny-.048,.128),(.008,.006,.006))]; P.append(Piece(join(hs),760,flat('#17181c'),.4,w=w_head,bump=None))
    pa=lambda t:(1.95-t*3.9,1.462-.42*(1-math.cos(math.pi*t))/2); st,_,_=ribbon([L.sw.hi],pa,.030,.004,n=60,m=4,thick=.003); P.append(Piece(st,420,fabric('#1d1b1c',.2,20),.6,w=L.near)); RL=[]
    for t in np.linspace(.20,.86,8): a,y=pa(t); D=envelope([L.sw.hi],[y],np.array([[a]]))[0,0]+.024; d=V3(math.sin(a),0,math.cos(a)); c=V3(0,y,-.01)+d*D; a2,y2=pa(t+.02); tg=V3(math.sin(a2)*D,y2,math.cos(a2)*D-.01)-c; tg/=np.linalg.norm(tg); ax=np.cross(d,tg); RL.append(tube([c-ax*.026,c+ax*.026],.0185,n=16,up=d))
    P.append(Piece(join(RL),520,lambda P,N:mixc(np.tile(lin('#cfcabd'),(len(P),1)),lin('#9a8f86'),(np.sin(np.linalg.norm(P*V3(1,.8,1),axis=1)*2400)>.5)*.35),.8,w=L.near,bump=None))
    q=np.array(people.ARM); x0=[.600,.625,.655,.685,.715,.745]; tb=lambda x:[float(np.interp(min(x,.72),q[:,0],q[:,k])) for k in(2,3,4)]; o=tube([(-x,tb(x)[0],tb(x)[1]) for x in x0],[tb(x)[2]+(.012 if x<.70 else .013) for x in x0],n=22,smooth=14); P.append(Piece(o,320,lambda P,N:mixc(np.tile(lin('#23252a'),(len(P),1)),lin('#6d7076'),(np.minimum(np.abs(P[:,0]+.63),np.abs(P[:,0]+.70))<.009)*1.),.85,w=L.near,bump=(520,.3)))
    lab=[(.10,1.06,1),(.085,1.02,1),(-.05,1.05,1),(-.095,1.12,1),(.03,1.10,1),(.11,1.18,1),(-.10,1.01,1),(.05,1.18,-1),(-.06,1.10,-1)]; s=stickers(T,lab,.014,('#d6b23a','#d8d2c0'),3); s.w=L.near; P.append(s)
    X,F,K=prof(.95); a=-.95; c=V3((X+.055)*math.sin(a),.925,-.01+(F+.055)*math.cos(a)); po=sub(rbox(c,(.050,.040,.026),.018,(0,math.degrees(a),0)),1); displace(po,lambda P:.004*nz(P,30)); P.append(Piece(join([po,tube([c+V3(-.035,.036,.006),c+V3(0,.040,.018),c+V3(.035,.036,.012)],.004,n=6,smooth=8)]),320,fabric('#4a2a1a',.35,18),.55,w=L.near)); return P
def ornella():
    """La Dipendente del Mese, da trecentotrentasei mesi: fascia, medaglie, mantellina di attestati."""
    L=Look(('middleage','caucasian','female'),'grey',5,'#5a4326',tint=(1.0,.93,.88),red=.22,bags=.75,sallow=.1,arms=.67,lips=(.86,.36,.36),seed=30,scalp='#8a6a3a',sex='female',age=.46,weight=.05,muscle=.35,height=.35,morph={'lr:eyes/eye-bag-incr':.55,'lr:cheek/cheek-bones-incr':.7,'lr:cheek/cheek-volume-decr':.35,'nose/nose-hump-incr':.35,'chin/chin-prominent-incr':.35,'ex:eyebrows-*-down':.12,'ex:eyebrows-*-inner-up':.14,'ex:eye-*-closure':.20,'mouth/mouth-angles-down':.30,'ex:mouth-compression':.12,'neck/neck-scale-vert-incr':.3}); hv=L.bv(); px=.018
    def flow(p,n): s=1 if p[0]>px else -1; return V3(s*.85*ss(L.top-.10,L.top-.01,p[1])+s*.10,-1.,-.20)
    H1=Cards(L.h,hv,roots(L,460,lambda P:scalp_line(L,P),1,edge=.6),flow,lambda p:.075+(p[1]-(L.h.chin+.035))*1.10,'#a9854a',width=.017,lift=.10,seg=9,grav=.65,off=(.003,.014),seed=2,tight=3.,grey=.15); L.P.append(H1); P=L.flesh(False)+gloves(L.h,'#1b1c20','#101113')+uniform(L,.05,'#1b1c20'); T=L.sw.tree
    im=textimg(2400,200,'#c9bd97',[('#rect',0,0,2400,18,'#8a6f2e'),('#rect',0,182,2400,200,'#8a6f2e')]+[('DIPENDENTE DEL MESE   ★   ',60+k*1180,100,86,'#6b1413','lm') for k in range(3)]); pa=lambda t:(-(1.95-t*3.9),1.460-.44*(1-math.cos(math.pi*t))/2); o,Q,U=ribbon([L.sw.hi],pa,.078,.005,n=80,m=7,thick=.0018); U[:,1]=1-U[:,1]; P.append(Piece(sub(o,1),620,painter(Q,U,im,lambda P,N:np.ones((len(P),3))*.8),.45,w=L.near,bump=(300,.08),dens=1.7))
    md=[];rb=[]
    for r_ in range(4):
        for k in range(4): x,y=.052+.026*k,1.268-.034*r_; z=front([*T,*tree(o)],x,y,.004); md.append(ell((x,y-.012,z+.001),(.0088,.0088,.0025),lev=2)); rb.append(rbox((x,y+.006,z),(.0075,.0085,.0012),.0008))
    P.append(Piece(join(md),520,flat('#a98a42'),.28,metal=.9,w=L.near,bump=None)); P.append(Piece(join(rb),200,lambda P,N:mixc(np.tile(lin('#6b1413'),(len(P),1)),lin('#c9bd97'),(np.sin(P[:,0]*1450)>.4)*.8),.6,w=L.near,bump=None))
    # mantellina: attestati incorniciati cuciti come squame
    n=0; PL=[]; IM=textimg(256,340,'#d4cbb2',[('#rect',0,0,256,14,'#8a6f2e'),('#rect',0,326,256,340,'#8a6f2e'),('#rect',0,0,14,340,'#8a6f2e'),('#rect',242,0,256,340,'#8a6f2e'),('ATTESTATO',128,60,34,'#6b1413'),('#rect',88,96,168,206,'#8b8272'),('ORNELLA',128,240,38,'#1c1815'),('mese n. 336',128,286,26,'#1c1815')]); ps=[];us=[]; cl=cloak(L,4.75,1.53,1.470,.86,.036,None,'#4a0e10',hem=.0,seed=5,folds=.7,tris=1100,wearn=.2); P.append(cl); TC=tree(cl.hi)
    for r_,y in enumerate((1.34,1.215,1.09,.965)):
        for k in range(5):
            a=np.pi+(k-2)*.40+(.20 if r_%2 else 0)
            if abs(a-np.pi)>1.05: continue
            d=V3(math.sin(a),0,math.cos(a)); D=envelope([cl.hi],[y],np.array([[a]]))[0,0]; c=V3(0,y,-.01)+d*(D+.004); g,_=patch(TC,c,-d,.046,.062,.003,.003,n=22,round_=.0); q=pts(g); rt=np.cross((0,1,0),d); rl=q-c; us.append(np.stack([rl@rt/.092+.5,.5-rl[:,1]/.124],1)); ps.append(q); PL.append(g)
    P.append(Piece(join(PL),640,painter(np.concatenate(ps),np.clip(np.concatenate(us),0,1),IM,lambda P,N:np.ones((len(P),3))*.8),.5,w=w_cape,bump=None,dens=1.2)); ch=[tube([(s*.115,1.452,front(T,s*.115,1.44,.030)),(s*.06,1.418,front(T,s*.06,1.42,.016)),(0,1.402,front(T,0,1.402,.014))],.0050,n=7,smooth=12) for s in(1,-1)]; P.append(Piece(join(ch+[ell((0,1.400,front(T,0,1.40,.018)),(.015,.015,.006),lev=3)]),320,flat('#a98a42'),.28,metal=.9,w=L.near,bump=None))
    X,F,K=prof(.95); a=.9; c=V3((X+.032)*math.sin(a),.925,-.01+(F+.032)*math.cos(a)); d=V3(math.sin(a),0,math.cos(a)); tn=np.cross((0,1,0),d); ky=[tube([c+.030*(math.cos(t)*tn+math.sin(t)*V3(0,1,0)) for t in np.linspace(0,2*np.pi,21)],.0028,n=6)]+[tube([c+V3(0,-.030,0)+tn*.006*k,c+V3(0,-.085-.010*(k%2),0)+tn*.016*k+d*.004*k],.0038,n=6) for k in(-2,-1,0,1,2)]; P.append(Piece(join(ky),320,flat('#8c8674'),.3,metal=.9,w=L.near,bump=None)); return P
def direttore():
    """Il Direttore: pastrano col collo di pelliccia, catena di gettoni, dita sporche d'inchiostro rosso."""
    L=Look(('middleage','caucasian','male'),'brown',8,'#1b1512',arms=.675,red=.55,bags=1.,stubble=.42,beard='#2a2522',tint=(.99,.90,.84),sallow=.4,lips=(.90,.70,.68),seed=40,scalp='#1a1513',sex='male',age=.58,weight=.85,muscle=.35,height=.3,morph={'stomach/stomach-pregnant-incr':.6,'neck/neck-double-incr':.8,'head/head-fat-incr':.55,'lr:eyes/eye-bag-incr':1.,'nose/nose-volume-incr':.4,'nose/nose-hump-incr':.45,'nose/nose-scale-horiz-incr':.25,'chin/chin-prominent-incr':.35,'ex:eyebrows-*-down':.22,'ex:eye-*-closure':.24,'mouth/mouth-angles-down':.40,'ex:mouth-compression':.10,'mouth/mouth-laugh-lines-in':.6}); L.line=(0,.030,.004); hv=L.bv(); fl=lambda p,n:V3(p[0]*2.2,-.10-.5*(p[1]<L.ey+.05),-1.); H1=Cards(L.h,hv,roots(L,430,lambda P:scalp_line(L,P,*L.line)-.018*np.exp(-((np.abs(P[:,0])-.045)/.018)**2)*(P[:,2]>L.hz+.03),1,edge=.7),fl,lambda p:.060+.045*ss(L.ey+.04,L.ey+.09,p[1]),'#1d1714',width=.015,lift=.03,seg=7,grav=.18,off=(.0015,.007),seed=3,tight=4.,grey=.45)
    P0=[]; bd=body(L.h); tr=trousers('#1d1e25',bd,wear=.12,tris=1300); sh=Piece(sub(outward(loft(torso(.008,y0=.92),(0,0))),2),420,fabric('#cfc9bb',.1,12),.7)
    ve=lambda q:.003+.075*max(0,(q-1.21)/.24)**1.1+.05*max(0,(.95-q)/.08); vs=panel(ve,.885,1.462,.018,rows=34,n=60); vs=solid(sub(vs,2),.005,1.,0); displace(vs,lambda P:.004*nz(P*V3(1,.5,1),12)+.005*crease_n(np.arctan2(P[:,2],P[:,0]),P[:,1],2.2,16,.03,2.)*np.exp(-((P[:,1]-1.04)/.05)**2)); dam=lambda P,N,C:mixc(C,C*1.9,(np.sin(P[:,0]*260+np.sin(P[:,1]*130)*1.4)*np.sin(P[:,1]*260)>.55)*.55)
    oe=lambda q:.085+.050*max(0,(q-1.10)/.36)+.05*max(0,(1.0-q)/.6); ov=panel(oe,.36,1.470,.046,rows=66,flare=.13,n=78); fall(sub(ov,1),.030,1.36,44,shrink=-.07,bend=1.4,mass=.7); ov=solid(sub(ov,1),.009,1.,0); displace(ov,lambda P:.007*nz(P*V3(1,.35,1),9)+.003*nz(P,20)+.011*np.sin(np.arctan2(P[:,2]+.01,P[:,0])*8+P[:,1]*2)*ss(1.0,.42,P[:,1])); T=tree(vs,sh.hi); zz=lambda q:front(T,0,q,.004); wool=lambda P,N,C:C*(1+.35*nz(P,280)+.2*nz(P*V3(1,.3,1),150))[:,None]
    G_=[tr,sh,Piece(vs,1100,fabric('#4a1216',.12,9,dam),.5,w=L.near,bump=(620,.2)),Piece(join([ell((0,q,zz(q)),(.0085,.0085,.004),lev=2) for q in(.955,1.005,1.055,1.105,1.155,1.205)]),190,flat('#a98a42'),.28,metal=.9,bump=None),neckpiece(L,'#cfc9bb',open=.30),tie(L,'#20222c','#6f5a2c',1.18,.016,1.15,190),loosen(Piece(ov,2700,fabric('#201d20',.18,7,wool),.92,w=near_skirt(L,.62,1.02),bump=(420,.4)),1.05,.36,.13),Piece(sleeves(.030,1.,.672,folds=1.3),1500,fabric('#201d20',.18,7,wool),.92,bump=(420,.4)),*shoes('#120e0c','#060404',1.10,'dress')]; P0+=wear(L,G_)
    q=np.array(people.ARM); c=[float(np.interp(.70,q[:,0],q[:,k])) for k in(2,3,4)]; P0.append(Piece(mirx(tube([(.660,c[0],c[1]),(.710,c[0],c[1])],[c[2]+.012]*2,n=20)),160,fabric('#cfc9bb',.1,20),.7,w=L.near)); P0.append(Piece(join([tube([(.690,c[0],c[1]),(.706,c[0],c[1])],[c[2]+.016]*2,n=20),ell((.698,c[0]+c[2]+.018,c[1]),(.016,.006,.017))]+[mirx(tube([(.848+0*a,1.44+.012*math.cos(a),-.045+.012*math.sin(a)) for a in np.linspace(0,2*np.pi,13)],.003,n=6))]),420,flat('#a98a42'),.26,metal=.9,w=L.near,bump=None))
    # catena di gettoni da carrello, al posto del collare dell'ordine
    tk=[];lk=[]; N_=17
    for i in range(N_): t=i/(N_-1); a=(t-.5)*2; x=.150*math.sin(a*1.35); y=1.44-.150*(1-a*a)**.75; z=front([*T,*tree(ov)],x,y,.010); tk.append(tube([(x,y,z-.0015),(x,y,z+.0022)],.0165 if i!=N_//2 else .027,n=18,up=(0,1,0))); 
    P0.append(Piece(join(tk),900,lambda P,N:np.tile(lin('#a98a42'),(len(P),1))*(1+.35*nz(P,120))[:,None],.3,metal=.9,w=L.near,bump=None)); wz=lambda x,y:front(T,x,y,.006); P0.append(Piece(tube([(.004,1.080,wz(.004,1.08)),(.030,1.045,wz(.03,1.045)),(.066,1.040,wz(.066,1.04)),(.098,1.070,wz(.098,1.07))],.0026,n=6,smooth=16),130,flat('#a98a42'),.28,metal=.9,w=L.near,bump=None))
    # collo di pelliccia
    from mathutils.bvhtree import BVHTree
    rr=[]; TO=tree(ov,vs)
    for t in np.linspace(0,1,40): a=-2.62+t*5.24+np.pi; s=math.sin(a); cz=math.cos(a); f=max(0,cz); x=(.128+.010*f)*s*(1 if f<.6 else 1); 
    pth=[(s*x,y,z) for s,x,y,z in()]; q=[(.092,1.150,None),(.112,1.24,None),(.132,1.33,None),(.140,1.41,None),(.132,1.468,.005),(.100,1.500,-.075),(.050,1.512,-.108),(0,1.514,-.116)]; f_=[(x,y,front(TO,x,y,.016) if z is None else z) for x,y,z in q]; pth=f_+[(-x,y,z) for x,y,z in f_[:-1][::-1]]; cr=tube(pth,np.interp(np.linspace(0,1,15),[0,.15,.5,.85,1],[.016,.036,.044,.036,.016]),n=14,flat=.62,smooth=60); B_=BVHTree.FromPolygons(pts(cr).tolist(),[list(p.vertices) for p in cr.data.polygons]); V,NN=pts(cr),nrm(cr); rs=np.random.RandomState(2); i=rs.choice(len(V),620); near_=L.near; FU=Cards(L.h,B_,[(V[j],NN[j]) for j in i],lambda p,n:V3(p[0]*1.5,-.8,.25*np.sign(p[2]+.05)),.034,'#1d1714',width=.016,lift=.75,seg=4,grav=.5,off=(.001,.004),curl=.3,seed=5,w=lambda P:near_(P),grey=.45); P0.append(Piece(cr,360,fabric('#191412',.3,30),.95,w=L.near)); L.P.append(merge([H1,FU])); P=L.flesh(); base=P[1].color; r_=lin('#6e0f10')/.35; P[1].color=lambda Q,N:mixc(base(Q,N),base(Q,N)*0+r_*.45,.75*(Q[:,0]<0)*ss(-.775,-.835,Q[:,0])*(.55+.8*nz(Q,60))); return P+P0
def samira():
    """Samira, il sindacato: gilet coperto di spille, megafono, fascia rossa del primo sciopero."""
    L=Look(('young','african','female'),'brown',12,'#120c09',arms=.665,red=.15,bags=.6,tint=(1.32,1.16,1.05),lips=(.98,.72,.70),seed=50,scalp='#120c09',sex='female',race='african',age=.26,weight=.05,muscle=.2,morph={'lr:eyes/eye-bag-incr':.35,'nose/nose-hump-incr':.25,'ex:eye-*-closure':.13,'ex:eyebrows-*-inner-up':.10,'mouth/mouth-angles-up':.08}); hv=L.bv(); L.P.append(Cards(L.h,hv,roots(L,620,lambda P:scalp_line(L,P),1,edge=.5),lambda p,n:n+V3(0,.1,-.1),lambda p:.055+.03*ss(L.ey+.03,L.top,p[1]),'#1f130d',width=.022,lift=1.6,seg=5,grav=.10,curl=1.5,off=(.002,.012),seed=2)); P=L.flesh()+uniform(L,.22,'#2b2d31'); y=L.ey+.066; bk=L.hz-L.hd-.020
    hb=sub(loft([L.skull(y+a,.012+b) for a,b in((-.017,0),(-.012,.0045),(0,.0055),(.012,.0045),(.017,0))],(0,0)),1); displace(hb,lambda P:.0015*nz(P*V3(1,3,1),40)); P.append(Piece(join([hb,ell((0,y-.003,bk),(.017,.014,.012)),lock([(.004,y-.004,bk),(.030,y-.045,bk-.020),(.028,y-.11,bk-.022)],.018,.22),lock([(-.004,y-.004,bk),(-.026,y-.05,bk-.016),(-.034,y-.13,bk-.020)],.018,.22)]),760,fabric('#7d1614',.3,18),.85,w=w_head,bump=(620,.3)))
    ed=lambda q:.010+.070*max(0,(q-1.15)/.32); o=panel(ed,.90,1.462,.044,rows=36,n=60); fall(sub(o,1),.026,1.38,30,shrink=-.06,bend=1.); o=sub(o,1); displace(o,lambda P:.007*nz(P,10)+.003*nz(P,24)); import sarto; from mathutils.bvhtree import BVHTree; fe=next(p for p in P if getattr(p,'nome','')=='felpa').hi; qf=pts(fe); sarto.fuori(L.h,o,.010,6,BVHTree.FromPolygons(qf.tolist(),[list(f.vertices) for f in fe.data.polygons if max(abs(qf[v,0]) for v in f.vertices)<.185])); o=solid(o,.006,1.,0); sv=lin('#a9b0b2'); T=tree(o,L.sw.hi); P+=wear(L,[Piece(o,1500,fabric('#a34a16',.45,9,lambda P,N,C:mixc(mixc(C,sv,((np.abs(P[:,1]-1.05)<.020)|(np.abs(P[:,1]-1.20)<.020))),lin('#a8983a'),((np.abs(np.abs(P[:,1]-1.05)-.024)<.004)|(np.abs(np.abs(P[:,1]-1.20)-.024)<.004)))),.75,bump=(620,.3))])
    q=stickers(T,[(.075,1.36,1),(.105,1.325,1),(.070,1.300,1),(.112,1.280,1),(-.085,1.35,1),(-.115,1.31,1),(-.080,1.285,1),(.095,1.125,1),(-.10,1.14,1)],.0145,('#7d1614','#d8d2c0','#1f3f5a','#a98a42'),8,.003); q.w=L.near; P.append(q); im=textimg(1200,420,'#a34a16',[('SCIOPERO',600,150,210,'#e4dcc6'),('GENERALE',600,320,170,'#e4dcc6')]); g,_=patch(T,(0,1.315,0),(0,0,1),.115,.040,.003,.0,n=70,round_=0); r_=pts(g); U=np.stack([.5-r_[:,0]/.23,(1.355-r_[:,1])/.08],1); k=Piece(g,120,painter(r_,np.clip(U,0,1),im,lambda P,N:np.ones((len(P),3))*.8),.8,w=L.near,bump=None,dens=1.8,lo=patch(T,(0,1.315,0),(0,0,1),.115,.040,.003,.0,n=8,round_=0)[0]); k.noao=True; P.append(k)
    X,F,K=prof(.95); c=V3(X+.075,.86,.0); P.append(Piece(join([sub(loft([ring(0,r,r,r,z0=0,n=22)[:,[0,2,1]]*V3(1,1,0)+c+V3(0,0,z) for z,r in((-.105,.018),(-.075,.020),(-.03,.026),(.03,.042),(.085,.066),(.095,.070),(.088,.060),(.04,.036))],(1,1)),1),rbox(c+V3(0,-.045,-.05),(.011,.034,.014),.006)]),460,lambda P,N:mixc(np.tile(lin('#c9c4b6'),(len(P),1)),lin('#7d1614'),(P[:,2]>.062)*1.+((P[:,2]<-.06))*1.),.45,w=lambda P:np.tile(w_bone('pelvis')(P[:1]),(len(P),1)))); st,_,_=ribbon([o],lambda t:(-1.9+t*3.6,1.462-.50*(1-math.cos(math.pi*t))/2),.020,.006,n=54,m=4,thick=.003); P.append(Piece(st,380,flat('#1c1b1d'),.8,w=L.near)); return P
VIEWS=dict(due=[((1.4,1.35,4.4),(0,.92,0),25),((-1.8,1.45,-4.0),(0,.92,0),25)],vita=[((.35,1.10,1.9),(0,.92,0),30),((1.4,1.35,4.4),(0,.92,0),25)],full=[((1.4,1.35,4.4),(0,.92,0),25),((.42,1.66,1.05),(0,1.60,0),24)],low=[((.8,.5,1.6),(0,.35,0),34),((1.2,.5,-1.5),(0,.45,0),34)],back=[((-1.4,1.45,-4.2),(0,.92,0),25),((-.9,1.75,-.8),(0,1.58,0),26)])
CAST=dict(tobia=tobia,pensionato=pensionato,pensionato2=lambda:pensionato(1),pensionata=pensionata,pensionata2=lambda:pensionata(1),scaffalista=scaffalista,scaffalista2=lambda:scaffalista(1),cassiera=cassiera,ornella=ornella,direttore=direttore,samira=samira,gino=lambda:pensionato(1,True))
LATO=dict(tobia=3072)   # il protagonista sta sempre in primo piano: immagini piu' grandi
if __name__=='__main__':
    import time,cast as _c,monsters,clienti,anziani,boss; CAST=dict(_c.CAST,**monsters.MON,**{k:v for k,v in anziani.ANZIANI.items() if k not in monsters.MON}); CAST.update(anziani.ANZIANI); CAST.update(boss.BOSS); import anziani2; CAST.update(anziani2.ANZIANI2)   # i nemici passano dalla mostrificazione
    a=sys.argv[1:]; pv=None
    if '--preview' in a: i=a.index('--preview'); pv=a[i+1]; a=a[:i]+a[i+2:]
    for n in a or list(CAST):
        t=time.time(); reset(); P=CAST[n](); os.environ.get('CONTA') and print([(p.kind,len(p.lo.data.polygons)) for p in P if p.kind!='hair']); print(n,'modellato',round(time.time()-t),'s',sum(len(p.lo.data.polygons) if p.kind!='hair' else len(p.F) for p in P),'tri',flush=True)
        if pv: preview(P,f'{pv}/{n}_',VIEWS.get(os.environ.get('VIEW','full')),(760,900),16)
        else: bake(n,P,size=LATO.get(n,2048))
        print(n,'totale',round(time.time()-t),'s',flush=True)
