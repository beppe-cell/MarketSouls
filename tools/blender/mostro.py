"""I boss mostrificati dal lavoro: proporzioni mutate (muta.py), poi i pezzi cresciuti addosso. Parte da assets/hi/umano (uscita di cast.py), scrive assets/hi.
uso: python tools/blender/mostro.py nome ...      FORME=1: soltanto le proporzioni; BOZZA=1: cottura veloce; USCITA=cartella
Un'idea per boss, leggibile dalla sagoma: Nando e' appeso ai suoi stessi ganci, Wanda e' un mocio che cammina, Ivo e' il muletto, Ornella un altare a dieci braccia, Righetti un archivio, il Direttore una montagna di chi non se n'e' mai andato."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from muta import *
RAD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); HI=RAD+'/assets/hi/'
su=lambda lo,hi:((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2); dav=lambda lo,hi:((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]); gomito=lambda lo,hi:(hi[0],hi[1],(lo[2]+hi[2])/2)
def gobba(g,R,G):
    """Gonfia la schiena dove dice la tabella: (centro rispetto a spine_03, raggi, verso, quanto). Stoffa e pelle si spostano insieme, le normali seguono la deformazione; testa e braccia restano dov'erano."""
    o=R['Jn'][R['nm'].index('spine_03')]; no=[i for i,k in enumerate(R['nm']) if k=='Head' or k.startswith(('lowerarm','fore','hand','thumb','index','middle','ring','pinky','f'))]
    for m in g.j['meshes']:
        for p in m['primitives']:
            A=p['attributes']; P,N,j,w=[g.vista(A[k]) for k in('POSITION','NORMAL','JOINTS_0','WEIGHTS_0')]; W=w.astype(float); W/=W.sum(1)[:,None]; via=1-(W*np.isin(j,no)).sum(1); P0=P.astype(float).copy(); D=np.zeros(P0.shape); M=np.tile(np.eye(3),(len(P0),1,1))
            for c,r,d,a in G: q=(P0-o-np.array(c))/np.array(r); e=a*np.exp(-(q**2).sum(1)); D+=e[:,None]*np.array(d); M+=np.array(d)[None,:,None]*(-2*q/np.array(r)*e[:,None])[:,None,:]
            P[:]=P0+D*via[:,None]; n=np.einsum('nji,nj->ni',np.linalg.inv(M),N[:,:3].astype(float)); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; k=via>.5; N[k,:3]=np.round(n[k]*127); a=g.j['accessors'][A['POSITION']]; a['min']=P.min(0).tolist(); a['max']=P.max(0).tolist()
# osso -> (x,y,z) per tronco, testa e piedi; (lungo,grosso) per gli arti. rigidi: (osso, condizione, grandezza, spostamento, attacco)
FORMA=dict(
 nando=(dict(pelvis=(1.34,1,1.36),spine_01=(1.56,1.02,1.66),spine_02=(1.70,1.06,1.74),spine_03=(1.66,1.06,1.62),neck_01=(1.55,.55,1.45),Head=.90,clavicle=(1.36,1.40),upperarm_r=(1.16,1.66),lowerarm_r=(1.20,1.60),hand_r=1.22,upperarm_l=(1.12,1.62),lowerarm_l=(1.14,1.62),hand_l=1.30,f_l=1.30,f_r=1.20,thigh=(1,1.36),calf=(1,1.26),foot=(1.28,1,1.18),ball=(1.28,1,1.15),
   rigidi=[('fore1_r',None,1.75,(-.03,0,0),gomito)]),dict(thigh=(.030,0,0),upperarm=(0,-.035,0))),
 wanda=(dict(pelvis=(1.14,1,1.14),spine_01=(1.10,1.10,1.14),spine_02=(1.24,1.14,1.30),spine_03=(1.40,1.10,1.46),neck_01=(1.25,1.15,1.25),Head=.94,clavicle=(1.28,1.25),upperarm=(1.28,1.16),lowerarm=(1.40,1.20),hand=1.34,f=1.38,thigh=(1,1.12),calf=(1,1.10),foot=(1.15,1,1.15),ball=(1.15,1,1.15),
   rigidi=[('spine_03',lambda a,b:b[1]-a[1]>.2,1.62,(0,.02,-.02),dav)]),dict(upperarm=(0,-.02,0))),
 ivo=(dict(pelvis=(1.34,1,1.25),spine_01=(1.44,1.02,1.36),spine_02=(1.60,1.08,1.46),spine_03=(1.70,1.10,1.55),neck_01=(1.75,.60,1.60),Head=.88,clavicle=(1.56,1.56),upperarm=(1.20,1.74),lowerarm=(1.20,1.78),hand=1.40,f=1.38,thigh=(1,1.42),calf=(1,1.36),foot=(1.36,1,1.24),ball=(1.36,1,1.2),
   rigidi=[('spine_03',lambda a,b:b[1]>1.9,lambda d:d*V3(1.78,1.42,1.42),(0,.0,0),None)]),dict(thigh=(.040,0,0),upperarm=(0,-.03,0))),
 ornella=(dict(pelvis=(.94,1,.94),spine_01=(.82,1.10,.86),spine_02=(.88,1.16,.92),spine_03=(1.04,1.14,1.02),neck_01=(.90,1.80,.90),Head=.92,clavicle=(1.18,1.02),upperarm=(1.26,.94),lowerarm=(1.34,.94),hand=(1.22,1.06),f=(1.30,1.02),thigh=(1,.96),calf=(1,.94),
   rigidi=[('spine_03',lambda a,b:b[1]-a[1]>.5,1.38,(0,.03,-.05),None)]),{}),
 righetti=(dict(pelvis=(.92,1,.94),spine_01=(.90,1.06,.94),spine_02=(1.02,1.12,1.08),spine_03=(1.28,1.16,1.20),neck_01=(.95,1.75,.98),Head=.86,clavicle=(1.34,1.16),upperarm=(1.38,.96),lowerarm=(1.48,.94),hand=(1.30,1.12),f=(1.46,1.06),thigh=(1,.90),calf=(1,.88),
   rigidi=[('spine_03',lambda a,b:b[1]-a[1]>.5,1.62,(0,.05,-.06),dav)]),{}),
 direttore=(dict(pelvis=(1.03,1,1.02),spine_01=(1.03,1.02,1.03),spine_02=(1.05,1.03,1.05),spine_03=(1.09,1.04,1.06),neck_01=(1.06,.96,1.06),Head=.99,clavicle=(1.06,1.05),upperarm=(1.04,1.06),lowerarm=(1.05,1.06),hand=1.10,f=1.08,thigh=(1,1.03),calf=(1,1.03),foot=(1.06,1,1.05),ball=(1.06,1,1.05),
   rigidi=[],gobba=[((0,.06,-.18),(.24,.20,.16),(0,.20,-.98),.075)]),dict(Head=(0,-.006,.022)))) # proporzioni da uomo robusto vero: la mole la da' la scala, non il gonfiore
class Corpo:
    """Il corpo mutato come ostacolo e come appoggio per i pezzi nuovi."""
    def __init__(s,g,R):
        import numpy as np; from mathutils.bvhtree import BVHTree; from scipy.spatial import cKDTree
        from glb import BN; p=g.j['meshes'][0]['primitives'][0]; A=p['attributes']; s.P=np.array(g.vista(A['POSITION']),float); s.F=g.vista(p['indices']).reshape(-1,3).astype(int); lab,_=gruppi(g,p); m=lab<0; F=s.F[m[s.F].all(1)]; s.bv=BVHTree.FromPolygons(s.P.tolist(),F.tolist())
        j,w=[np.array(g.vista(A[k])).astype(float) for k in('JOINTS_0','WEIGHTS_0')]; X=np.zeros((len(s.P),len(g.J))); np.add.at(X,(np.repeat(np.arange(len(s.P)),4),j.ravel().astype(int)),w.ravel()); X/=X.sum(1)[:,None]; W=X[:,:len(BN)].copy()
        for i,k in enumerate(R['nm'][len(BN):]): W[:,BN.index(('lowerarm_' if k.startswith('fore') else 'hand_')+k[-1])]+=X[:,len(BN)+i]
        s.W=W; br=W[:,[i for i,k in enumerate(BN) if k.startswith(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))]].sum(1); s.tr=BVHTree.FromPolygons(s.P.tolist(),F[(br[F]<.45).all(1)].tolist()); s.i=np.where(m)[0]; s.t=cKDTree(s.P[s.i]); s.J=dict(zip(R['nm'],R['Jn'])) # giunture nella posa legata
    def pesi(s,Q): d,i=s.t.query(Q,k=6); e=1/(d+.004)**2; e/=e.sum(1)[:,None]; return (s.W[s.i[i]]*e[:,:,None]).sum(1)
    def tocca(s,c,d,da=1.2,tr=False):
        """Punto e normale del corpo guardando da fuori lungo -d."""
        from mathutils import Vector; d=V3(*d)/np.linalg.norm(d); bv=s.tr if tr else s.bv; q=bv.ray_cast(Vector((V3(*c)+d*da).tolist()),Vector((-d).tolist())); q=bv.find_nearest(Vector((V3(*c)+d*da*.5).tolist())) if q[0] is None else q; return np.array(q[0]),np.array(q[1])*(1 if np.array(q[1])@d>0 else -1)
    def fuori(s,P,r,c=(0,1.2,-.02),tr=False):
        """Spinge una linea di punti fuori dal corpo di almeno r."""
        from mathutils import Vector; O=[]
        for p in P:
            p=V3(*p)
            for _ in range(3):
                q=(s.tr if tr else s.bv).find_nearest(Vector(p.tolist())); a=np.array(q[0]); n=np.array(q[1]); cc=V3(c[0]+(p[0]-c[0])*.5,a[1],c[2]); n=n*(1 if n@(a-cc)>0 else -1); e=(p-a)@n; d=np.linalg.norm(p-a)
                if e<r and d<.35: p=a+n*r
                else: break
            O.append(p)
        return np.array(O)
def pezzi(n,C):
    """I pezzi cresciuti addosso, nello spazio del corpo mutato."""
    from boss import obj,Piece,tube,ell,rbox,join,sub,displace,nz,ss,lin,mixc,outward,loft,tornio,fisso,flat,lamiera,corrugato,cassetto,loosen,w_bone,misto,ferro,legno,braccia_legno,mano_,copy,pts,nrm,setpts,BN,painter,stampa_,solid,fabric,mod,bakemods,fuse
    from scipy.ndimage import gaussian_filter
    from scipy.spatial import cKDTree as cKDTree_; rs=np.random.RandomState(7); J=C.J; O=[]
    def R(o,tris,col,osso,rough=.7,metal=0.,bump=None,dens=1.,lo=None): p=Piece(o,tris,col,rough,metal=metal,bump=bump,lo=lo); p.dens=dens; fisso(p,**({'W':osso} if callable(osso) else {'osso':osso})); O.append(p); return p
    def arco(*P,m=40,s=2.): P=np.array(P,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,l[-1],m); Q=np.stack([np.interp(t,l,P[:,i]) for i in range(3)],1); G=gaussian_filter(Q,(s,0),mode='nearest'); G[0],G[-1]=Q[0],Q[-1]; return G
    acciaio=ferro('#8a8782',.35); tinta=lambda c,a=.25,b=.18:(lambda P,N:np.tile(lin(c),(len(P),1))*(1+a*nz(P,22)+b*nz(P,120))[:,None])
    def gancio(c,k=1.): a=np.linspace(-.2,np.pi*1.25,14); g=np.array([c+V3(.028*math.sin(t),-.028*math.cos(t)-.0,0)*k for t in a]); return tube([*(c+V3(-.004,.075*k,0)+V3(0,-.0035*i,0) for i in range(3)),*g[::-1]],np.r_[[.0058]*12,np.linspace(.0058,.0012,5)]*k,n=8,smooth=30)
    spago_=lambda P,N:np.tile(lin('#c9b488'),(len(P),1))*(1+.5*nz(P,320)+.25*nz(P,60))[:,None]
    def rete(c,r,rot_=(0,0,0),nx=9,ny=6,gon=.030,lev=6):
        """Carne legata: cuscini gonfi fra i giri di spago."""
        o=ell(c,r,rot=rot_,lev=lev); P0=pts(o); q=(P0-V3(*c)); import mathutils; M=np.array(mathutils.Euler([math.radians(a) for a in rot_]).to_matrix()); u=(q@M)/V3(*r); an=np.arctan2(u[:,0],u[:,2]); h=np.arcsin(np.clip(u[:,1],-1,1)); e=np.cos(h); A=an*nx/(2*np.pi)+.08*np.sin(h*3+c[0]*9); H=(h/np.pi+.5)*ny+.10*np.sin(an*2+1); da=np.abs((A+.5)%1-.5)/nx*2*np.pi*e*max(r[0],r[2]); dh=np.abs((H+.5)%1-.5)/ny*np.pi*r[1]; d=np.minimum(da+.02*ss(.35,.12,e),dh); sp=ss(.0075,.0045,d); g=gon*(ss(0,.055,d)**.7-1)+.0065*sp*np.sqrt(np.clip(1-(d/.0078)**2,0,1)); setpts(o,P0+nrm(o)*(g+.0035*nz(P0,26)*(1-sp))[:,None]); return o,sp
    def carne(o,sp,a='#7a2f26',b='#c9a184'):
        from scipy.spatial import cKDTree; t=cKDTree(pts(o))
        def f(P,N): s=sp[t.query(P)[1]]; v=nz(P*V3(1,2.2,1),11)+.6*nz(P,31); C=mixc(np.tile(lin(a),(len(P),1)),lin(b),ss(-.15,.45,v)); C=mixc(C,lin('#2c1712'),ss(.30,.60,nz(P,70,3.))*.75); C=mixc(C,lin('#d9d3c4'),ss(.25,.6,nz(P,15,8.))*.45); return mixc(C*(1+.25*nz(P,160))[:,None],spago_(P,N),s)
        return f
    def sacco(c,r,osso,tris,**k): o,sp=rete(c,r,**k); return R(o,tris,carne(o,sp),osso,.52,bump=(260,.3),dens=1.1)
    def prosciutto(c,L,k,osso,gira=0.,rivolto=1,tris=620):
        """Coscia appesa per lo stinco: cotenna, sugna, muffa."""
        T=[(0,.020),(.05,.026),(.16,.030),(.30,.042),(.46,.072),(.62,.100),(.78,.108),(.90,.088),(.97,.052),(1.,.012)]; t=np.linspace(0,1,46); r=np.interp(t,*np.array(T).T)*k; r=gaussian_filter(r,1.2,mode='nearest'); a=np.linspace(0,2*np.pi,40,endpoint=False)+gira; o=outward(loft([np.stack([c[0]+q*np.cos(a)*(1+.10*np.cos(a-gira))+.03*k*math.sin(x*3)*rivolto,np.full(40,c[1]-L*x),c[2]+q*.66*np.sin(a)],1) for x,q in zip(t,r)],(1,1))); sub(o,1); displace(o,lambda P:.006*k*nz(P,14)+.0018*nz(P,60))
        def f(P,N): x=(c[1]-P[:,1])/L; C=mixc(np.tile(lin('#8f5a30'),(len(P),1)),lin('#4f2415'),ss(-.2,.4,nz(P,9))); C=mixc(C,lin('#c8b493'),ss(.15,.5,nz(P,13,5.))*.65); C=mixc(C,lin('#6d1f1a'),ss(.55,.75,N[:,2]*np.sign(rivolto)*.9+.4*nz(P,12,2.))*ss(.42,.6,x)*.8); return C*(1+.25*nz(P,90))[:,None]
        R(o,tris,f,osso,.50,bump=(240,.35)); R(join([gancio(V3(*c)+V3(0,.035,0),k*1.2)]),110,acciaio,osso,.35,metal=.9)
    def salame(c,L,r,osso,tris=150,d=(0,-1,0)):
        d=V3(*d)/np.linalg.norm(d); t=np.linspace(0,1,40); q=r*np.minimum(1,np.sqrt(np.clip(1-(np.abs(2*t-1))**5,0.002,1)))*(1+.05*np.cos(t*L/.03*2*np.pi)); o=tube([V3(*c)+d*L*x for x in t],q,n=20); displace(o,lambda P:.0015*nz(P,50))
        R(o,tris,lambda P,N:(lambda s,m:mixc(mixc(np.tile(lin('#55211a'),(len(P),1))*(1+.3*nz(P,45))[:,None],lin('#cfc8b8'),m),lin('#c9b488'),s))(ss(.55,.9,-np.cos(((P-V3(*c))@d)/.03*2*np.pi)),ss(-.05,.4,nz(P,28))*.7),osso,.62,bump=(300,.3))
    if n=='nando':
        sp=J['spine_03']; z0=C.tocca((0,sp[1]+.05,0),(0,0,-1))[0][2]; y=sp[1]
        sacco((0,y+.11,z0+.055),(.345,.270,.235),'spine_03',2600,nx=10,ny=6,rot_=(16,0,0))                                   # il groppone: l'arrosto che gli e' cresciuto sulla schiena
        for s in(1,-1): u=J['upperarm_l' if s>0 else 'upperarm_r']; sacco(u+V3(s*.030,.050,-.030),(.165,.125,.165) if s>0 else (.185,.145,.180),misto(**{('clavicle_l' if s>0 else 'clavicle_r'):.55,('upperarm_l' if s>0 else 'upperarm_r'):.45}),900,nx=7,ny=4,gon=.022,lev=5)
        zb=z0-.165; yt=y+.72; P=[(-.74,yt-.10,zb+.05),(-.50,yt-.015,zb),(-.25,yt+.02,zb-.01),(0,yt+.03,zb-.015),(.25,yt+.02,zb-.01),(.50,yt-.015,zb),(.74,yt-.10,zb+.05)]; tr=arco(*P,m=30)
        sez=lambda p,a,b:[p+V3(0,b,-a),p+V3(0,b,a),p+V3(0,b*.6,a),p+V3(0,b*.5,a*.25),p+V3(0,-b*.5,a*.25),p+V3(0,-b*.6,a),p+V3(0,-b,a),p+V3(0,-b,-a),p+V3(0,-b*.6,-a),p+V3(0,-b*.5,-a*.25),p+V3(0,b*.5,-a*.25),p+V3(0,b*.6,-a)]
        R(join([outward(loft([np.array(sez(p,.026,.036)) for p in tr],(1,1)))]+[tube([(s*.17,y-.10,z0-.03),(s*.20,y+.30,zb-.045),(s*.16,yt-.01,zb-.01)],.022,n=12,smooth=20) for s in(1,-1)]+[tube([(-.19,y+.33,zb-.04),(.19,y+.33,zb-.04)],.016,n=10)]),900,ferro('#7c7a76',.7),'spine_03',.42,metal=.85,bump=(260,.25))
        for x,k,L in((-.66,1.25,.56),(.66,1.30,.60),(-.43,1.05,.50),(.45,1.0,.46)): q=tr[np.abs(tr[:,0]-x).argmin()]; prosciutto(q+V3(0,-.13,0),L,k,'spine_03',gira=x*3,rivolto=np.sign(x))
        for x,L,r in((-.555,.34,.030),(.56,.30,.033),(-.315,.42,.028),(.325,.38,.031),(-.24,.30,.026),(.25,.33,.027)): q=tr[np.abs(tr[:,0]-x).argmin()]; salame(q+V3(0,-.085,.012),L,r,'spine_03'); R(tube([q+V3(0,-.03,.012),q+V3(0,-.09,.012)],.003,n=6),20,spago_,'spine_03')
        a,b=V3(.20,y+.18,0),V3(-.30,y-.42,0)                                                                                    # la cartucciera di cacciatorini
        for i in range(8): p=a+(b-a)*(i/7); q=C.tocca(p,(0,0,1)); c=q[0]+q[1]*.026; w=C.pesi(c[None])[0]; d=V3(.35,-1,0); salame(c-d/np.linalg.norm(d)*.062,.125,.026,lambda Q,w=w:np.tile(w,(len(Q),1)),110,d=d-q[1]*(d@q[1]))
        q=np.array([(lambda t:t[0]+t[1]*.030)(C.tocca(a+(b-a)*t,(0,0,1))) for t in np.linspace(-.06,1.06,26)]); p=Piece(tube(q,.0055,n=8),260,spago_,.8,w=C.pesi,bump=None); p.space='A'; O.append(p)
    if n=='wanda':
        y=J['spine_03'][1]; yb=J['spine_01'][1]; fil=lambda c:(lambda P,N:np.tile(lin(c),(len(P),1))*(1+.55*nz(P*V3(1,.35,1),260)+.35*nz(P*V3(1,.12,1),70)+.2*nz(P,18))[:,None]*(.38+.62*ss(.05,.75,P[:,1]))[:,None]*V3(1,.985,.95))
        def frange(radici,yf,r,nome,top,amp,scosta=0.,col='#9a948a',vento=.10,tr=True):
            H=[];LO=[]
            for c,d in radici:
                L=c[1]-yf-rs.uniform(-.05,.05); m=max(8,int(L/.022)); t=np.linspace(0,1,m); q=c+d*(vento*ss(0,1,t)**.8)[:,None]+V3(0,-1,0)*(L*t)[:,None]; q[:,0]+=.010*np.sin(t*9+c[0]*40); q[:,2]+=.010*np.cos(t*8+c[2]*40); q=C.fuori(q,r*1.25,tr=tr); q=gaussian_filter(q,(1.1,0),mode='nearest'); rr=r*rs.uniform(.8,1.2); fa=rs.uniform(0,9); u=np.linspace(0,1,int(L/.0065)); f=lambda u:np.stack([np.interp(u,t,q[:,i]) for i in range(3)],1); H.append(tube(f(u),rr*(1+.16*np.sin(u*L*520+fa))*(.55+.45*ss(0,.06,u)),n=9)); v=np.linspace(0,1,max(6,int(L/.055))); LO.append(tube(f(v),rr*1.05,n=5))
            p=Piece(join(H),0,fil(col),.94,w=C.pesi,lo=join(LO),bump=None); p.space='A'; p.dens=.9; p.nome=nome; loosen(p,top,yf,amp); p.scosta=scosta; O.append(p); print('  frange',nome,len(radici),'facce',len(p.lo.data.polygons)); return p
        def giro(y0,n,a0,a1,off):
            L=[]
            for a in np.linspace(a0,a1,n): a+=rs.uniform(-.02,.02); d=V3(math.sin(a),0,math.cos(a)); q=C.tocca((0,y0+rs.uniform(-.012,.012),0),d,tr=True); L.append((q[0]+q[1]*off,d))
            return L
        g=math.radians; B=yb-.02
        frange(giro(B,58,g(38),g(322),.016),.16,.0135,'gonna',B,.10,.016); frange(giro(B+.045,44,g(52),g(308),.030),.34,.0130,'gonna2',B,.11,.030,col='#85796c',vento=.15)
        R(join([tube([(lambda t:t[0]+t[1]*.022)(C.tocca((0,B+.03,0),(math.sin(a),0,math.cos(a)),tr=True)) for a in np.linspace(g(32),g(328),60)],.020,n=10)]),420,tinta('#a31c1a',.3,.2),'pelvis',.45,bump=(200,.2))
        top=[];u=J['upperarm_l']; zn=J['neck_01'][2]
        for s in(1,-1):                                                                                                         # la mantella di frange sulle spalle
            for k,(off,dz) in enumerate(((.018,-.02),(.034,-.07))):
                for x in np.linspace(.10,u[0]+.05,15): q=C.tocca((s*x,1.5,dz+rs.uniform(-.02,.02)),(0,1,0)); top.append((q[0]+q[1]*off,V3(s*.55,0,-.55 if k else -.15)))
        frange(top,y-.16,.0125,'mantella',y+.25,.07,vento=.16,tr=False)
        zt=C.P[:,2].min(); cb=[(.20,.10,-.9,1.00,.42),(-.20,.10,-.9,1.06,.36),(.34,-.06,-.8,.62,.60),(-.34,-.06,-.8,.70,.62)]; W3=np.zeros(len(BN)); W3[BN.index('spine_03')]=1
        for i,(x,dy,_,h_,f_) in enumerate(cb):                                                                                  # le lance: quattro tubi che si alzano dalle bombole come code di scorpione
            s=np.sign(x); a=V3(x*.55,y+.12+dy,zt+.06); P=arco(a,a+V3(s*.10,.12,-.16),a+V3(s*.30,h_*.55,-.24),a+V3(s*.44,h_,-.05),a+V3(s*.42,h_*.98,f_*.55),a+V3(s*.34,h_*.72,f_),m=46,s=3.); c=corrugato(P,.023,np.tile(W3,(len(P),1)),passo=.013,lato=8,seg=.045); fisso(c,osso='spine_03'); O.append(c)
            d=P[-1]-P[-4]; d/=np.linalg.norm(d); e=P[-1]; R(join([tornio(e-d*.02,d,[(.026,0),(.031,.004),(.031,.035),(.022,.045),(.019,.10),(.019,.16),(.030,.175),(.062,.215),(.064,.235),(.058,.238),(.052,.225),(.014,.205),(.001,.205)],30),rbox(e+d*.07+V3(0,-.045,0),(.010,.040,.018),.005)]),420,lambda P,N:mixc(tinta('#c9a21c',.25,.2)(P,N),lin('#1f1f20'),ss(.1,.5,nz(P,30,4.))*.5),'spine_03',.42,bump=(300,.15))
    if n=='ivo':
        gom=lambda P,N:np.tile(lin('#1c1b1a'),(len(P),1))*(1+.35*nz(P,30)+.2*nz(P,150))[:,None]*(1+1.3*ss(.15,.5,nz(P,13,3.)))[:,None]*V3(1.04,1,.94); y=J['spine_03'][1]; zb=C.tocca((0,y,0),(0,0,-1))[0][2]
        def gomma(c,ax,Rg,r,osso):
            """Gomma piena da muletto: tasselli a spina, spalla, cerchio giallo bullonato."""
            ax=V3(*ax)/np.linalg.norm(ax); e1=np.cross(ax,(0,0,1.)); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); a=np.linspace(0,2*np.pi,121)[:-1]; T=np.linspace(0,2*np.pi,29)[:-1]; G=[]; G0=[]
            for t in T: w=np.sign(math.cos(t))*abs(math.cos(t))**.55*r*.95; h=np.sign(math.sin(t))*abs(math.sin(t))**.55*r; G0.append(c+ax*w+e1*((Rg+h)*np.cos(a))[:,None]+e2*((Rg+h)*np.sin(a))[:,None]); bat=ss(.35,.8,h/r); q=np.array([(((k/120*22+abs(w)/r*.55)%1)<.34) for k in range(120)]); ra=Rg+h-.017*bat*gaussian_filter(q.astype(float),.5,mode='wrap'); G.append(c+ax*w+e1*(ra*np.cos(a))[:,None]+e2*(ra*np.sin(a))[:,None])
            G.append(G[0]); o=outward(loft(G,(0,0))); nrm(o); (nrm(o)*(pts(o)-c-(pts(o)-c)@ax[:,None]*ax)).sum()<0 and o.data.flip_normals(); lo=loft([x[::3] for x in G0[::4]]+[G0[0][::3]],(0,0)); (nrm(lo)*(pts(lo)-c-(pts(lo)-c)@ax[:,None]*ax)).sum()<0 and lo.data.flip_normals(); R(o,0,gom,osso,.88,bump=(240,.35),lo=lo)
            pr=[(Rg-r*.72,-r*.72),(Rg-r*.72,r*.55),(Rg-r*.95,r*.66),(Rg-r*1.05,r*.35),(.055,r*.28),(.052,r*.62),(.040,r*.70),(.001,r*.70)]; bu=[ell(c+ax*(r*.34)+(e1*math.cos(t)+e2*math.sin(t))*.078,(.011,)*3,lev=2) for t in np.arange(6)*np.pi/3]; R(join([tornio(c,ax,pr,40)]+bu),360,lambda P,N:mixc(tinta('#c98a12',.25,.2)(P,N),lin('#3a2016'),ss(.0,.35,nz(P,20,2.)+.3*nz(P,70))*.85),osso,.5,metal=.25,bump=(260,.25))
        for s in(1,-1): q='lr'[s<0]; u=J['upperarm_'+q]; gomma(u+V3(s*.075,.085,-.03),(s*.86,.42,.10),.215,.082,misto(**{'clavicle_'+q:.60,'upperarm_'+q:.40}))
        # forche saldate agli avambracci
        for s in(1,-1):
            q='lr'[s<0]; a,b=J['lowerarm_'+q],J['hand_'+q]; d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a); fu=V3(s*.72,.69,0); fu=fu-d*(fu@d); fu/=np.linalg.norm(fu); la=np.cross(d,fu); base=a+d*l*.30+fu*.128; F=[]
            for k in(-1,1):
                c=base+la*k*.062; sz=lambda p,w,h:np.array([p+la*w+fu*h,p-la*w+fu*h,p-la*w-fu*h,p+la*w-fu*h]); F.append(sub(loft([sz(c+d*x,w,h) for x,w,h in((0,.036,.019),(.01,.038,.021),(.10,.038,.021),(l*.7+.25,.037,.018),(l*.7+.52,.032,.011),(l*.7+.60,.020,.006),(l*.7+.615,.008,.003))],(1,1)),0))
            F.append(loft([np.array([base+d*x+la*w*.5+fu*z for w,z in((.24,.030),(-.24,.030),(-.24,.012),(.24,.012))]) for x in(.02,.07)],(1,1))); F.append(loft([np.array([base+d*x+la*w*.5+fu*z for w,z in((.24,.030),(-.24,.030),(-.24,.012),(.24,.012))]) for x in(.16,.21)],(1,1))); [outward(f) for f in F]
            o=join(F); mod(o,'BEVEL',width=.004,segments=2); bakemods(o); mod(o,'SUBSURF',levels=2,render_levels=2,subdivision_type='SIMPLE'); bakemods(o); R(o,420,lambda P,N,b_=base,d_=d:mixc(ferro('#4a4643',.55)(P,N),lin('#b9b4aa'),ss(.35,.62,(P-b_)@d_)*ss(-.35,.1,nz(P,24))*.8),'lowerarm_'+q,.44,metal=.8,bump=(220,.35))
            for x in(.34,.72): c=a+d*l*x; rr=.0; G=[]; \
            [G.append((lambda t:t[0]+t[1]*.010)(C.tocca(c,fu*math.cos(t)+la*math.sin(t),.35))) for t in np.linspace(0,2*np.pi,25)[:-1]]; R(tube(G+[G[0],G[1]],.013,n=8,cap=(0,0)),120,tinta('#171616',.3,.2),'lowerarm_'+q,.7)
        # montante e carico sulla schiena
        zc=zb-.085; yy=(y-.34,y+1.02); R(join([rbox((s*.185,sum(yy)/2,zc+dz),(.030,(yy[1]-yy[0])/2,.012),.004) for s in(1,-1) for dz in(.032,-.032)]+[rbox((s*.158,sum(yy)/2,zc),(.007,(yy[1]-yy[0])/2,.036),.003) for s in(1,-1)]+[rbox((0,h,zc+.02),(.20,.026,.014),.004) for h in(yy[0]+.03,y+.30,yy[1]-.03)]+[tube([(s*.07,yy[0]+.05,zc),(s*.07,yy[1]-.1,zc)],.021,n=16) for s in(1,-1)]),900,lamiera('#b9820f',k=.9),'spine_03',.5,metal=.3,bump=(240,.25))
        zl=zc-.30; yl=y+.50; legn=lambda P,N:np.tile(lin('#8a6a44'),(len(P),1))*(1+.45*nz(P*V3(1,1,1)*V3(6,30,30),1.)+.3*nz(P,40))[:,None]
        R(join([rbox((0,yl+h,zl+z),(.43,.011,.055),.003) for h,Z in((0,(-.20,-.07,.07,.20)),(-.118,(-.2,0,.2))) for z in Z]+[rbox((x,yl-.06,zl+z),(.05,.046,.05),.003) for x in(-.38,0,.38) for z in(-.2,0,.2)]),620,legn,'spine_03',.85,bump=(200,.4))
        cart=lambda P,N:np.tile(lin('#a57a4a'),(len(P),1))*(1+.16*nz(P,8)+.12*nz(P,90))[:,None]*(1-.55*ss(.2,.55,nz(P,10,6.)))[:,None]; BX=[]; SC=[]; \
        cart0=cart; cart=lambda P,N:(lambda q,i:np.where((np.abs((q*SC_[i][:,3:6]).sum(1))<.030)[:,None],lin('#8f7a52')*.9*(1+.2*nz(P,40))[:,None],np.where(((np.abs(q[:,1]+SC_[i][:,7]*.45)<.030)&(np.abs((q*SC_[i][:,3:6]).sum(1)-SC_[i][:,6]*.55)<.05)&(np.sin((q*SC_[i][:,3:6]).sum(1)*700)>-.2))[:,None],lin('#1b1713'),cart0(P,N))))(P-SC_[i_(P)][:,:3],i_(P))
        for x,h,z,w,a,p,r in((-.21,.125,.10,.205,.115,.13,4),(.22,.135,.09,.195,.125,.14,-6),(-.20,.11,-.16,.20,.10,.115,-3),(.21,.12,-.16,.20,.11,.11,5),(-.13,.345,0,.22,.105,.20,-9),(.26,.345,.02,.150,.100,.17,12),(.02,.545,-.02,.20,.095,.16,17)): BX.append(rbox((x,yl+.011+h,zl+z),(w,a,p),.006,rot=(0,r,0))); SC.append((x,yl+.011+h,zl+z,math.cos(math.radians(r)),0,-math.sin(math.radians(r)),w,a,p))
        SC_=np.array(SC); i_=lambda P:np.array([np.maximum(np.abs(P[:,0]-q[0])/q[6],np.maximum(np.abs(P[:,1]-q[1])/q[7],np.abs(P[:,2]-q[2])/q[8])) for q in SC]).argmin(0)
        R(join(BX),420,cart,'spine_03',.9,bump=(160,.3)); R(join([tube([(x,yl-.02,zl+.27),(x*1.0,yl+.33,zl+.285),(x*.7,yl+.655,zl+.14),(x*.7,yl+.655,zl-.16),(x,yl+.33,zl-.29),(x,yl-.02,zl-.27)],.008,n=6,flat=.35) for x in(-.24,.24)]),220,tinta('#2a4f7a',.3,.2),'spine_03',.5)
    def mano(c,d,nn,lato,k,curva=.3):
        if not hasattr(C,'h'):
            from human import Human; C.h=Human('male')
        return sub(mano_(C.h,c,d,nn,lato,k,curva),1)
    def schiena(x,y): return C.tocca((x,y,0),(0,0,-1),tr=True)[0][2]
    if n=='ornella':
        y=J['spine_03'][1]; A=[((.09,y+.17),(.46,y+.66,-.40),(.74,y+1.12,-.16),(.35,1,.35),(.1,-.3,-1),1.5),((.11,y+.08),(.74,y+.34,-.42),(1.14,y+.60,.06),(.55,.55,.9),(.2,-1,.3),1.6),((.10,y-.06),(.80,y+.02,-.40),(1.02,y-.66,-.02),(.10,-1,.35),(.9,-.1,-.2),1.7)]; AR=[];SF=[];MA=[]
        for s in(1,-1):
            for i,(a,g,p,d,nn,k) in enumerate(A):                                                                             # altre sei braccia da vetrina, piu' lunghe di chi le porta
                a=V3(a[0],a[1],schiena(a[0],a[1])-.02); g,p,d,nn=[V3(*q)+(V3(0,.05,0) if s<0 and i==1 and q is not d and q is not nn else 0) for q in(g,p,d,nn)]; a,g,p,d,nn=[q*V3(s,1,1) for q in(a,g,p,d,nn)]; t=np.array([0,.03,.10,.35,.70,.90,.97,1.]); AR+=[tube([a+(g-a)*(.05+.89*x) for x in t],np.array([.70,.93,1.,1.10,.92,.80,.74,.55])*.052,n=22,smooth=26),tube([g+(p-g)*(.07+.88*x) for x in t],np.array([.60,.84,.96,1.05,.80,.62,.56,.42])*.050,n=22,smooth=26)]; SF+=[ell(a,(.056,)*3,lev=3),ell(g,(.049,)*3,lev=3),ell(p,(.032,)*3,lev=3)]; MA.append(mano(p+d/np.linalg.norm(d)*.012,d,nn,s,k,.35))
        R(join(AR),1500,legno,'spine_03',.46,bump=(260,.12)); R(join(SF),700,lambda P,N:legno(P,N)*.80,'spine_03',.42,bump=(260,.1)); R(join(MA),2600,legno,'spine_03',.5,bump=(260,.12))
        q=C.P[(C.W[:,BN.index('spine_03')]>.97)&(np.abs(C.P[:,0])<.34)&(C.P[:,1]>J['Head'][1]+.06)]; c=V3(0,(q[:,1].max()+J['Head'][1])/2,np.median(q[:,2])-.05); ray=[]
        for i in range(36):                                                                                                    # la raggiera: lame d'ottone dietro l'aureola
            t=2*np.pi*(i+.5)/36
            if math.cos(t)<-.55: continue
            l=(.74 if i%3==1 else .56 if i%3 else .48); d=V3(math.sin(t),math.cos(t),-.10); e=V3(math.cos(t),-math.sin(t),0); ray.append(loft([np.array([c+d*r+e*w,c+d*r+V3(0,0,w*.35),c+d*r-e*w,c+d*r-V3(0,0,w*.35)]) for r,w in((.24,.007),(.30,.011),(l*.75,.007),(l,.0008))],(1,1)))
        [outward(o) for o in ray]; cer=tube([c+V3(math.sin(t),math.cos(t),0)*.30 for t in np.linspace(-2.1,2.1,60)],.011,n=8); R(join(ray+[cer]),560,lambda P,N:mixc(np.tile(lin('#a87c34'),(len(P),1))*(1+.3*nz(P,50))[:,None],lin('#3a2614'),ss(.1,.5,nz(P,24))*.6),'spine_03',.34,metal=.88,bump=(300,.15))
    if n=='righetti':
        y=J['spine_03'][1]; rb=[];FG=[];TN=[]; sp=(1.13,.30,-.28),(1.20,-.02,-.36),(1.05,-.40,-.40),(.76,-.72,-.42),(.40,-.92,-.44)
        for s in(1,-1):                                                                                                        # le ali: stecche d'acciaio e pratiche mai evase al posto delle penne
            r0=V3(s*.10,y+.06,schiena(.10,y+.06)-.05); g=V3(s*.50,y+.66,-.58); rb.append(tube(arco(r0,(r0+g)/2+V3(s*.03,.05,-.10),g,m=14),[.020]*14,n=10)); rb.append(ell(g,(.034,)*3,lev=2))
            for i,(x,h,z) in enumerate(sp):
                e=V3(s*x,y+.52+h,z); m=(g+e)/2+V3(s*.05,.10-.02*i,-.04); L=arco(g,m,e,m=30,s=4.); rb.append(tube(L,np.linspace(.012,.005,30),n=8)); nx=V3(s*(.62-.16*i),-1.,.0); nx/=np.linalg.norm(nx)
                for j in range(4,30,2):
                    c=L[j]; tg=L[min(j+1,29)]-L[j-1]; tg/=np.linalg.norm(tg); lu=(.30+.16*math.sin(j/30*3.1))*rs.uniform(.85,1.12); wi=.085*rs.uniform(.9,1.15); dd=nx*(1-.35*j/30)+tg*(.25+.6*j/30)+V3(0,0,rs.uniform(-.12,.02)); dd/=np.linalg.norm(dd); w_=tg-dd*(tg@dd); w_/=np.linalg.norm(w_); nn=np.cross(dd,w_); cu=rs.uniform(-.05,.05); off=nn*rs.uniform(-.012,.012); tw=rs.uniform(-.35,.35); V=[c+off+dd*lu*t+(w_*math.cos(tw*t)+nn*math.sin(tw*t))*wi*q*(.55+.45*min(1,t*5+.2))+nn*(cu*t*t+.012*q*q) for t in(0,.22,.48,.74,1.) for q in(-.5,0,.5)]; FG.append(solid(obj(np.array(V),[[a*3+b,a*3+b+1,a*3+b+4,a*3+b+3] for a in range(4) for b in range(2)]),.003,0.,0)); TN.append((c+dd*lu*.5,dd,w_,rs.uniform(.72,1.12),rs.randint(5)))
        R(join(rb),900,ferro('#77736c',.5),'spine_03',.4,metal=.85,bump=(260,.2)); tc=cKDTree_(np.array([c for c,*_ in TN])); inf=[np.array([t[i] for t in TN]) for i in range(1,5)]
        def foglio(P,N):
            P=P if len(P) else P; d,i=tc.query(P,k=6); D_=inf[0][i]; W_=inf[1][i]; q=P[:,None]-tc.data[i]; n_=np.cross(D_,W_); j=i[np.arange(len(P)),np.abs((q*n_).sum(2)).argmin(1)+0*0]; q=P-tc.data[j]; u=(q*inf[0][j]).sum(1); v=(q*inf[1][j]).sum(1); col=np.array([lin(x) for x in('#d8ceb2','#d3c49d','#cfd0c6','#d9b9a4','#d8ceb2')])[inf[3][j].astype(int)]; C_=col*inf[2][j][:,None]*(1+.12*nz(P,30))[:,None]; ri=(np.abs(((u/.016)%1)-.5)<.11)&(np.abs(v)<.033)&(nz(P,45)>-.25); C_=np.where(ri[:,None],C_*.42,C_); ti=(np.abs(u+.05)<.016)&(np.abs(v-.016)<.016)&(inf[3][j]<2); C_=np.where(ti[:,None],lin('#8e1d1a'),C_); return mixc(C_,lin('#6b5232'),ss(.2,.55,nz(P,12,5.))*.5)
        lo=join([copy(o) for o in FG]); R(join(FG),0,foglio,'spine_03',.9,lo=lo,dens=1.25)
        nk=J['neck_01']; GO=[]                                                                                                 # la gorgiera da avvoltoio: scontrini accartocciati
        for k_,(r,hh) in enumerate(((.105,.05),(.125,.015),(.15,-.03))):
            for a in np.linspace(0,2*np.pi,26)[:-1]+k_*.12: d=V3(math.sin(a),0,math.cos(a)); b=nk+V3(0,hh-.01,-.005)+d*r*V3(1,1,.95); l=rs.uniform(.10,.16); e=np.cross(d,(0,1,0)); w=.017; dd=d*.75+V3(0,.45-.35*k_,0); q=[b+dd*l*t-V3(0,1,0)*l*1.1*t*t+e*x*w*(1+.5*t)+d*.006*math.sin(t*9+a*7) for t in(0,.25,.5,.75,1.) for x in(-1,1)]; GO.append(solid(obj(np.array(q),[[i*2,i*2+1,i*2+3,i*2+2] for i in range(4)]),.0025,0.,0))
        lo=join([copy(o) for o in GO]); R(join(GO),0,lambda P,N:np.tile(lin('#d9d5c8'),(len(P),1))*(1+.15*nz(P,50))[:,None]*np.where((np.sin(P[:,1]*900)>.6)&(nz(P,60)>0),.5,1.)[:,None],misto(spine_03=.5,neck_01=.5),.92,lo=lo)
    if n=='direttore':
        y=J['spine_03'][1]; LE=[];GO=[];OR=[]                                                                                    # i timbri di una vita, cresciuti nella gobba: manici di legno che bucano la stoffa
        def timbro(x,h,k,gira=0.):
            """Un timbro piantato nella schiena: blocco, collo e pomello torniti, orlo di stoffa gonfia attorno."""
            c,nn=C.tocca((x,y+h,-.1),(0,.15,-1),tr=True); d=nn*.72+V3(x*.55,.42,-.30); d/=np.linalg.norm(d); d=d+V3(rs.uniform(-.1,.1),rs.uniform(-.06,.1),0); d/=np.linalg.norm(d); c=c-d*.012*k
            LE.append(tornio(c,d,[(.034*k,-.03*k),(.036*k,.012*k),(.039*k,.016*k),(.039*k,.032*k),(.034*k,.037*k),(.016*k,.044*k),(.0115*k,.060*k),(.0125*k,.074*k),(.021*k,.088*k),(.0275*k,.103*k),(.0265*k,.119*k),(.016*k,.131*k),(.003*k,.134*k)],n=28))
            GO.append(tornio(c,d,[(.036*k,.016*k),(.040*k,.0195*k),(.0425*k,.0215*k),(.040*k,.030*k),(.037*k,.0325*k)],n=28)); o=tornio(c,d,[(.066*k,-.022*k),(.058*k,.004*k),(.048*k,.0135*k),(.040*k,.0150*k),(.036*k,.006*k)],n=32,cap=(0,0)); displace(o,lambda P:.007*k*nz(P,30/k)+.003*nz(P,80)); OR.append(o)
        for h,k in((.155,1.05),(.065,1.35),(-.035,1.2),(-.13,1.0),(-.215,.8)): timbro(rs.uniform(-.018,.018),h,k)
        for x,h,k in((.105,.115,1.0),(.095,.005,.9),(.085,-.095,.75)):
            for s in(1,-1): timbro(s*x*rs.uniform(.94,1.06),h+rs.uniform(-.025,.025),k*rs.uniform(.86,1.12)*(1.12 if s<0 else .92))
        ow=misto(spine_03=.85,spine_02=.15); lc=lambda P,N:(lambda v:mixc(mixc(np.tile(lin('#8a4f26'),(len(P),1)),lin('#3a1a0d'),ss(-.1,.45,v)),lin('#120809'),ss(.05,.5,nz(P,7,3.)+.4*nz(P,40)))*(1+.25*nz(P,110))[:,None])(nz(P*V3(1,1,1),16)+.5*np.sin(P[:,0]*190+4*nz(P,9)))
        R(join(LE),2600,lc,ow,.34,bump=(300,.15),dens=1.2); R(join(GO),900,tinta('#a5201a',.3,.2),ow,.6,bump=(260,.3)); R(join(OR),1500,lambda P,N:mixc(np.tile(lin('#3b0d0e'),(len(P),1)),lin('#0c0607'),ss(-.1,.35,nz(P,26)))*(1+.3*nz(P,90))[:,None],ow,.38,bump=(200,.5))
    return O
def fondi(g,f):
    """Aggiunge a g la maglia, il materiale e le immagini di un altro GLB con lo stesso scheletro."""
    e=Glb(f); j,k=g.j,e.j; vo=len(j['bufferViews']); ao=len(j['accessors']); io_=len(j['images']); to=len(j['textures']); mo=len(j['materials'])
    while len(g.b)%4: g.b.append(0)
    bo=len(g.b); g.b.extend(e.b)
    for v in k['bufferViews']: v['byteOffset']=v.get('byteOffset',0)+bo; j['bufferViews'].append(v)
    for a in k['accessors']: a['bufferView']+=vo; j['accessors'].append(a)
    for i in k['images']: i['bufferView']+=vo; j['images'].append(i)
    for t in k['textures']:
        if 'source' in t: t['source']+=io_
        for x in t.get('extensions',{}).values(): x['source']+=io_
        j['textures'].append(t)
    def tx(o):
        for q,v in o.items():
            if isinstance(v,dict): (v.__setitem__('index',v['index']+to) if 'index' in v else tx(v))
    for m in k['materials']: tx(m); m['name']='mostro'; j['materials'].append(m)
    for p in k['meshes'][0]['primitives']: p['indices']+=ao; p['material']+=mo; p['attributes']={q:v+ao for q,v in p['attributes'].items()}; j['meshes'][0]['primitives'].append(p)
SPALMA=dict(nando=(.06,),wanda=(.05,),direttore=(.05,))                # metri: quanto si allarga il passaggio di peso sotto le ascelle di chi e' stato ingrossato
SOTTO=dict(direttore=([112],[64,68,69,70],dict(sale=(1.30,1.40))))      # strati coperti che devono seguire quello sopra: la camicia sotto il gilet, dal petto in su
if __name__=='__main__':
    dest=os.environ.get('USCITA',HI)
    for n in sys.argv[1:]:
        g=Glb(f'{HI}umano/{n}.glb'); R=muta(g,*FORMA[n]); G=FORMA[n][0].get('gobba'); G and gobba(g,R,G); SPALMA.get(n) and spalma(g,*SPALMA[n])
        if n in SOTTO: sottostrato(g,*SOTTO[n][:2],**SOTTO[n][2])
        if not os.environ.get('FORME'):
            import math,tempfile; from kit import reset,bake; reset(); C=Corpo(g,R); P=pezzi(n,C)
            if P: t=tempfile.mkdtemp()+'/p.glb'; bake(n+'_pezzi',P,size=int(os.environ.get('LATO',1536)),path=t); fondi(g,t)
        g.salva(f'{dest}/{n}.glb'); print(n,'fatto')
