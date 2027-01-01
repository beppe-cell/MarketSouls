"""Impugnature: python tools/blender/prese.py [personaggio:oggetto ...]   scrive src/prese.js

Per ogni coppia mano-oggetto cerca dove passa il manico nel palmo e di quanto piegano le falangi, sulle maglie vere: pelle del modello
alleggerito (con lo skinning a centri di rotazione del gioco) e triangoli dell'oggetto. Regole: manico in diagonale nel palmo, dalla radice
dell'indice al calcagno della mano; dita chiuse a cascata, il mignolo piu' dell'indice, affiancate senza forarsi; il pollice chiude dall'altra
parte. Nessun punto della pelle entra nell'oggetto.
Tutto e' risolto come mano sinistra in posa a T (dita +X, palmo -Y, pollice +Z); la destra e' lo specchio."""
import sys,os,math,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from compenetra import leggi,acc,qm,qx,A
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
V3=lambda *a:np.array(a,float); RAD=math.pi/180; un=lambda v:v/np.linalg.norm(v)
RIPOSO=dict(eval(re.search(r'^RIPOSO=(\{.*?\})',open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'human.py')).read(),re.M).group(1)))
# oggetto (o funzione del lato, 1 sinistra e -1 destra): centro della presa, asse verso il pollice, direzione che guarda lontano dal polso, inclinazione nel palmo in gradi (0 = di traverso)
OGGETTI=dict(spazzolone=((0,0,-.005),(0,0,1),(0,-1,0),20),mannaia=((0,0,.018),(0,0,1),(0,-1,0),18),baguette=((0,0,-.03),(0,0,1),(0,-1,0),16),bastone=((0,0,.058),(0,0,1),(0,1,0),20),taglierino=((0,0,.0),(0,0,1),(0,-1,0),16),
    timone=((0,0,-.01),(0,0,1),(0,-1,0),18),ombrello=((0,0,-.04),(0,0,1),(0,-1,0),16),merluzzo=((0,0,-.05),(0,0,1),(0,-1,0),16),formaggio=((0,0,-.002),(0,0,1),(0,-1,0),14),prezzatrice=((0,-.004,-.022),(0,0,1),(0,-1,0),8),megafono=((0,.004,-.030),(0,0,1),(0,-1,0),8),   # le due a pistola: canna lontano dal polso, manico quasi di traverso
    coperchio=((0,0,-.073),(0,1,0),(-1,0,0),8),
    timbro=((0,0,-.01),(0,0,1),(0,-1,0),16),penna=((0,0,-.10),(0,0,1),(0,-1,0),16),tazza=((0,0,0),(0,0,1),(0,-1,0),6),pugno=((0,0,0),(0,0,1),(0,-1,0),14),cestino=lambda k:((0,0,-.100),(k,0,0),(0,1,0),6),   # cestino: dorso della mano verso il fondo, come uno scudo a pugno
    cartello=((0,0,-.074),(0,1,0),(-1,0,0),8),                                     # scudo a pugno: dorso della mano verso il cartello, pollice verso l'alto
    appoggio=((0,.080,-.0350),(0,-1,0),(0,0,1),10),                                    # il bastone per camminare: palmo sopra il manico curvo, indice verso il fusto
    deambulatore=lambda k:((k*.240,.950,-.055),(0,0,1),(k*.67,-.742,0),12))          # manopola: palmo sopra e un po' di fuori
COPPIE=['tobia:spazzolone:r','tobia:mannaia:r','tobia:baguette:r','tobia:cestino:l','tobia:tazza:l',*[f'tobia:{k}:r' for k in('timone','ombrello','merluzzo','formaggio','prezzatrice','megafono')],'tobia:coperchio:l','tobia:pugno:l','pensionato:pugno:l','pensionato:bastone:r','pensionato:appoggio:r','reclamo:cestino:r','pensionata:deambulatore:l','pensionata:deambulatore:r','volantini:cestino:r','umarell:bastone:r','umarell:appoggio:r','vedova:bastone:r','vedova:appoggio:r','gattara:deambulatore:l','gattara:deambulatore:r']
def oggetto(n):
    """Vertici e triangoli; la tazzina e' costruita nel gioco, qui basta la sua sagoma."""
    if n in('tazza','pugno'):                 # il pugno chiuso e' la presa di un filo sottile che poi non si vede
        a=np.linspace(0,2*np.pi,40,endpoint=False); R=[(-.0375,0),(-.0375,.024),(-.018,.0268),(0,.029),(.018,.0315),(.0375,.034),(.0375,0)] if n=='tazza' else [(-.09,0),(-.09,.005),(-.03,.005),(.03,.005),(.09,.005),(.09,0)]; P=np.array([(r*math.cos(t),r*math.sin(t),z) for z,r in R for t in a]); F=[]
        for i in range(len(R)-1):
            for k in range(40): p,q=i*40+k,i*40+(k+1)%40; F+=[(p,q,q+40),(p,q+40,p+40)]
        return P,np.array(F)
    j,d=leggi(A+{'appoggio':'bastone'}.get(n,n)+'.glb'); P=[];F=[];o=0
    for i,nd in enumerate(j['nodes']):
        if 'mesh' not in nd or nd.get('name','').startswith('LOD'): continue   # le versioni da lontano stanno sopra a quella piena
        R=qm(nd.get('rotation',[0,0,0,1.]))*np.array(nd.get('scale',[1,1,1.])); t=np.array(nd.get('translation',[0,0,0.]))
        for p in j['meshes'][nd['mesh']]['primitives']: v=acc(j,d,p['attributes']['POSITION'])@R.T+t; P.append(v); F.append(acc(j,d,p['indices']).reshape(-1,3).astype(int)+o); o+=len(v)
    return np.concatenate(P),np.concatenate(F)
class Campo:
    """Distanza con segno dall'oggetto, campionata attorno alla presa in coordinate del manico (x lontano dal polso, y dorso, z pollice)."""
    def __init__(s,n,k,L=(.06,.06,.08),h=.002):
        g,a,d,s.tilt=OGGETTI[n](k) if callable(OGGETTI[n]) else OGGETTI[n]; g,a,d=map(lambda q:V3(*q),(g,a,d)); s.B=np.stack([d,np.cross(a,d),a],1)@np.diag([1,k,1.]); s.g=g; P,F=oggetto(n); Q=(P-g)@s.B; F=F if k>0 else F[:,::-1]   # la mano destra si risolve allo specchio
        s.h=h; s.L=np.array(L); m=((Q[F].min(1)<s.L+.02)&(Q[F].max(1)>-s.L-.02)).all(1); s.P,s.F=Q,F[m]; s.bv=BVHTree.FromPolygons(Q.tolist(),F.tolist()); n_=[np.arange(-l,l+h/2,h) for l in L]; G=np.stack(np.meshgrid(*n_,indexing='ij'),-1); D=np.array([s.bv.find_nearest(Vector(p))[3] for p in G.reshape(-1,3).tolist()]).reshape(G.shape[:3])
        for b,y in enumerate(n_[1]):             # dentro o fuori: avvolgimento lungo rette parallele a x, vale anche per pezzi che si attraversano
            for c,z in enumerate(n_[2]): D[:,b,c]*=np.where(s.dentro(y,z,n_[0]),-1,1)
        s.D=D
    def dentro(s,y,z,X): return sum(s.avvolto(y+a,z+b,X).astype(int) for a,b in((1.1e-5,1.3e-5),(-1.7e-4,2.3e-4),(2.9e-4,-1.9e-4)))>1   # tre rette vicine a maggioranza: una sola puo' sfiorare uno spigolo
    def avvolto(s,y,z,X):
        x=-1.; w=np.zeros(len(X)); e=Vector((1,0,0))
        for _ in range(40):
            q=s.bv.ray_cast(Vector((x,y,z)),e)
            if q[0] is None: break
            w+=(X>q[0][0])*(-1 if q[1][0]>0 else 1); x=q[0][0]+1e-5
        return np.abs(w)>.5
    def segno(s,p): return s.bv.find_nearest(Vector(p.tolist()))[3]*(-1 if s.dentro(p[1],p[2],np.array([p[0]]))[0] else 1)
    def __call__(s,P): return map_coordinates(s.D,((P+s.L)/s.h).T,order=1,mode='nearest')
class Mano:
    def __init__(s,nome,lato):
        s.nome=nome; k=s.k=1 if lato=='l' else -1; S=V3(k,1,1); j,d=leggi(A+nome+'.glb'); N=j['nodes']; ix={n.get('name'):i for i,n in enumerate(N)}; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}
        def W(i):
            n=N[i]; M=np.eye(4); M[:3,:3]=qm(n.get('rotation',[0,0,0,1.])); M[:3,3]=n.get('translation',[0,0,0.]); return W(par[i])@M if i in par else M
        J=j['skins'][0]; IB=acc(j,d,J['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); nm=[N[i]['name'] for i in J['joints']]; m=next(m for m in j['meshes'] for p in m['primitives'] if j['materials'][p['material']]['name']=='body' and 'JOINTS_0' in p['attributes']); p=m['primitives'][0]; a=p['attributes']
        P=acc(j,d,a['POSITION']); w=acc(j,d,a['WEIGHTS_0']); w/=w.sum(1)[:,None]; ji=acc(j,d,a['JOINTS_0']).astype(int); C=acc(j,d,a['_COR'])[:,:3]*2.5; F=acc(j,d,p['indices']).reshape(-1,3).astype(int)
        s.nomi=['hand_'+lato]+[f'f{n}{q}_{lato}' for n in range(1,6) for q in(1,2,3)]+['lowerarm_'+lato,'fore0_'+lato,'fore1_'+lato]; id_={nm.index(n):i for i,n in enumerate(s.nomi)}; U=np.zeros((len(P),len(s.nomi)))
        for c in range(4):
            for b,i in id_.items(): U[:,i]+=w[:,c]*(ji[:,c]==b)
        mio=(U.sum(1)>.99)&(U[:,:16].sum(1)>.5); s.v=np.nonzero(mio)[0]; mp=-np.ones(len(P),int); mp[s.v]=np.arange(len(s.v)); f=mp[F]; s.F=f[(f>=0).all(1)]; s.U=U[mio]; s.P=P[mio]; s.C=C[mio]
        if k<0: s.F=s.F[:,::-1]
        s.IB=[IB[nm.index(n)] for n in s.nomi]; s.T={n:W(ix[n]) for n in s.nomi}; s.S=S
        L=[]                                      # matrici di riposo delle falangi rispetto alla precedente
        for n in range(1,6):
            for q in(1,2,3): L.append(np.linalg.inv(s.T[f'f{n}{q-1}_{lato}' if q>1 else 'hand_'+lato])@s.T[f'f{n}{q}_{lato}'])
        s.L=L; s.lato=lato; D=s.U[:,1:16].reshape(-1,5,3); s.dito=np.where(D.sum((1,2))>.5,D.sum(2).argmax(1)+1,0); s.fal=D.max(1).argmax(1)+1; s.pf=D.max((1,2)); s.palmo=(s.dito==0)&(s.U[:,0]>.9)
        s.E={n:np.nonzero(D[:,n-1].sum(1)>.02)[0] for n in range(1,6)}; s.fermo=s.pelle({},np.arange(len(s.P)))
        s.scala=np.linalg.norm(s.T['f31_'+lato][:3,3]-s.T['hand_'+lato][:3,3])
    def ossa(s,n,g):
        """Matrici mondo delle tre falangi del dito n; g = gradi (3 pieghe, asse, apertura) come in src/dita.js."""
        r=[]; M=s.T['hand_'+s.lato]
        for q in range(3):
            R=np.eye(4); rx=lambda i,t:(lambda c,s_:np.array([[[1,0,0],[0,c,-s_],[0,s_,c]],[[c,0,s_],[0,1,0],[-s_,0,c]],[[c,-s_,0],[s_,c,0],[0,0,1]]][i]))(math.cos(t),math.sin(t)); R[:3,:3]=rx(0,(g[q]-RIPOSO[n][q])*RAD)
            if q==0: R[:3,:3]=R[:3,:3]@rx(2,g[4]*s.k*RAD)@rx(1,g[3]*s.k*RAD)
            M=M@s.L[(n-1)*3+q]@R; r.append(M)
        return r
    def pelle(s,G,v):
        """Punti v della mano con le dita G, skinning a centri di rotazione, gia' specchiati a mano sinistra."""
        B=[s.T[n]@s.IB[i] for i,n in enumerate(s.nomi)]
        for n,g in G.items():
            for q,M in enumerate(s.ossa(n,g)): i=1+(n-1)*3+q; B[i]=M@s.IB[i]
        B=np.array(B); U=s.U[v]; Q=np.array([quat(b[:3,:3]) for b in B]); r=Q[U.argmax(1)]; sg=np.sign(r@Q.T); sg[sg==0]=1; q=(U*sg)@Q; q/=np.linalg.norm(q,axis=1)[:,None]; c=np.concatenate([s.C[v],np.ones((len(v),1))],1); k=np.einsum('vb,bij,vj->vi',U,B[:,:3],c); x=s.P[v]-s.C[v]; u=q[:,:3]; return (k+x+2*np.cross(u,np.cross(u,x)+q[:,3:]*x))*s.S
def quat(R):
    t=np.trace(R)
    if t>0: w=math.sqrt(1+t)/2; return np.array([(R[2,1]-R[1,2])/(4*w),(R[0,2]-R[2,0])/(4*w),(R[1,0]-R[0,1])/(4*w),w])
    i=int(np.argmax(np.diag(R))); j,k=(i+1)%3,(i+2)%3; x=math.sqrt(max(1e-12,1+R[i,i]-R[j,j]-R[k,k]))/2; q=np.zeros(4); q[i]=x; q[j]=(R[j,i]+R[i,j])/(4*x); q[k]=(R[k,i]+R[i,k])/(4*x); q[3]=(R[k,j]-R[j,k])/(4*x); return q
def normali(P,F): g=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P); [np.add.at(N,F[:,i],g) for i in range(3)]; return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def liberi(P,N,v,i):
    """Punti v che in posa di riposo non sono ne' vicini ne' dietro la superficie i."""
    d,k=cKDTree(P[i]).query(P[v]); return (d>.004)&(((P[v]-P[i][k])*N[i][k]).sum(1)>.001)
ARIA=.0003                                       # la pelle sfiora: tre decimi di millimetro
def risolvi(h,o,campo,verbo=True):
    P0=h.fermo; N0=normali(P0,h.F); kn=[(h.T[f'f{n}1_{h.lato}'][:3,3]*h.S) for n in range(1,6)]; polso=h.T['hand_'+h.lato][:3,3]*h.S; zc=np.mean([kn[i][2] for i in(1,2,3,4)]); r=raggio(campo)
    pal=np.nonzero((h.palmo|((h.dito==1)&(h.fal==1)))&(P0[:,0]>polso[0]+.02))[0]; sotto=np.nonzero(h.palmo&(P0[:,0]>polso[0]+.02))[0]     # palmo e base del pollice fanno da ostacolo
    E={}
    for n in range(1,6):
        v=h.E[n]; mp=-np.ones(len(P0),int); mp[v]=np.arange(len(v)); F=mp[h.F[np.isin(h.F,v).all(1)]]; fal,pf=h.fal[v],h.pf[v]; mio=(h.dito[v]==n)
        ost={0:pal,**{m:h.E[m] for m in range(1,6) if m!=n}}; E[n]=dict(v=v,F=F,fal=fal,q=[mio&(fal==q)&(pf>.55) for q in(1,2,3)],lib={m:liberi(P0,N0,v,i)&(pf>.4)&mio for m,i in ost.items()},nat=(dita_nat(n,r) if n>1 else pollice_nat(r)))
    def costo(n,a,g,R,fatte,tr,pieno=False):
        e=E[n]; nat,sig,lob,upb=e['nat']; X=h.pelle({n:a},e['v']); Q=(X-g)@R; d=campo(Q); L=[np.minimum(d-ARIA,0)*1500.]; vicino=np.full(len(X),.05)
        for m,(p,nn) in fatte.items():               # non entra nel palmo ne' nelle dita gia' chiuse
            k=e['lib'][m]; dd,ii=tr[m].query(X[k]); sd=((X[k]-p[ii])*nn[ii]).sum(1); L.append(np.minimum(sd-.0002,0)*(dd<.012)*600.); vicino[k]=np.minimum(vicino[k],np.where(m>0,dd,.05))
            if n>2 and m==n-1: t=e['fal'][k]>1; L.append([max(0,dd[t].min()-.0010)*90.])      # affiancate, senza vuoti
        for q,k in enumerate(e['q']):
            if n==1 and q==0: continue
            z=np.minimum(d,vicino) if n==1 else d; c=np.sort(z[k])[:4].mean()-ARIA; L.append([c*((60.,200.,220.)[q] if n>1 else (0,40.,200.)[q])])
        if n==1: t=Q[e['q'][2]].mean(0); w=math.atan2(-t[1],-t[0])/RAD; L.append([(w-POLLICE_GIRO(r))/22.,max(0,t[2]-(kn[1][2]-zc)-.030)*60.])        # il polpastrello passa sotto il manico e chiude sulle dita
        else:                                   # la parte che gira attorno al manico sta di traverso, con la punta appena verso il pollice: mai che scappa verso il fondo della mano
            t=Q[e['q'][2]].mean(0)-Q[e['q'][1]].mean(0); L.append([(t[2]/np.linalg.norm(t)-.06)/.09]); t=Q[e['q'][1]].mean(0)-Q[e['q'][0]].mean(0); L.append([(t[2]/np.linalg.norm(t))/.16])
        L.append((a-nat)/sig); return (X,d) if pieno else np.concatenate([np.asarray(x,float).ravel() for x in L])
    griglia={n:[np.clip(V3(*q),E[n]['nat'][2]+.1,E[n]['nat'][3]-.1) for q in ([(E[n]['nat'][0][0]+a,E[n]['nat'][0][1]+b,E[n]['nat'][0][2]+c,E[n]['nat'][0][3],0) for a in(-36,-18,0,14) for b in(-36,-18,0,16) for c in(-22,8)] if n>1 else [(a,b,c,t,z) for a in(-8,14,36) for b in(8,30,52) for c in(10,36,62) for t in(-20,10,36) for z in(-34,-10,16)])] for n in range(1,6)}
    def mano_(g,R,fine):
        fatte={0:(P0[pal],N0[pal])}; tr={0:cKDTree(P0[pal])}; G={}; costi={}
        for n in(2,3,4,5,1):
            f=lambda a:costo(n,a,g,R,fatte,tr); c=[float((f(q)**2).sum())/2 for q in griglia[n]]; k=np.argsort(c); a,m=griglia[n][k[0]],c[k[0]]; nat,sig,lob,upb=E[n]['nat']
            for w in k[:3 if fine==2 else 1]:
                q=least_squares(f,griglia[n][w],bounds=(lob,upb),diff_step=.004,max_nfev=40 if fine==2 else 4,x_scale=sig)
                if q.cost<m: a,m=q.x,q.cost
            X,_=costo(n,a,g,R,fatte,tr,True); G[n]=a; costi[n]=round(float(m),1); fatte[n]=(X,normali(X,E[n]['F'])); tr[n]=cKDTree(X)
        return sum(costi.values()),G,costi
    prove=[]
    for tilt in(campo.tilt,campo.tilt-8):
        T=tilt*RAD; z=V3(math.sin(T),0,math.cos(T)); y=V3(0,1,0); R=np.stack([np.cross(y,z),y,z],1)
        for av in(.70,.78,.86,.94):               # dove passa il manico fra polso e nocche, all'altezza del medio
            g=V3(polso[0]+(kn[2][0]-polso[0])*av,0,zc-.004); lo,hi=polso[1]-.14,polso[1]
            for _ in range(22):                  # sale finche' tocca il palmo
                mi=(lo+hi)/2; g[1]=mi; lo,hi=(mi,hi) if campo((P0[sotto]-g)@R).min()>ARIA else (lo,mi)
            for giu in(0,.003,.006): q=g.copy(); q[1]=lo-giu; prove.append((mano_(q,R,1)[0]+giu*300,tilt,av,giu,q,R))
    prove.sort(key=lambda q:q[0]); fini=[]
    for c,tilt,av,giu,g,R in prove[:3]: tot,G,costi=mano_(g,R,2); fini.append((tot+giu*300,tilt,av,giu,g,R,G,costi))
    tot,tilt,av,giu,g,R,G,costi=min(fini,key=lambda q:q[0]); X=h.pelle(G,np.arange(len(h.P))); Q=(X-g)@R; d=np.array([campo.segno(p) if np.abs(p).max()<.07 else .05 for p in Q]); N=normali(X,h.F); urti={}
    for n in range(1,6):                         # controllo finale fra dita e palmo, con la posa completa
        for m,i in [(0,pal)]+[(m,h.E[m]) for m in range(1,n)]: k=E[n]['v'][E[n]['lib'][m]]; dd,ii=cKDTree(X[i]).query(X[k]); s_=((X[k]-X[i][ii])*N[i][ii]).sum(1); s_=np.where(dd<.010,s_,1); urti[n,m]=(int((s_<-.0004).sum()),max(0,-s_.min(initial=0))*1000)
    if verbo:
        if 'PROVE' in os.environ: np.savez(os.environ['PROVE']+f'/{h.nome}_{o}_{h.lato}.npz',X=Q,F=h.F,P=campo.P,O=campo.F,D=h.dito)
        print(f'  {o}: costo {tot:.1f}  inclinazione {tilt}  avanti {av}  distacco {giu*1000:.0f} mm  raggio {r*1000:.0f} mm  pelle dentro: punti {int((d<-.0002).sum())}, massimo {max(0,-d.min())*1000:.2f} mm')
        for n in(1,2,3,4,5): print('    ',('','pollice','indice','medio','anulare','mignolo')[n].ljust(8),np.round(G[n]).astype(int).tolist(),'distanza falangi mm',[round(float(d[E[n]['v'][k]].min())*1000,1) for k in E[n]['q']],'costo',costi[n],'urti',{m:(a,round(b,1)) for (q,m),(a,b) in urti.items() if q==n and a})
    return G,g,R
def raggio(c): h=c.h; s=c.D.shape; k=np.argwhere(c.D[:,:,s[2]//2]<0); return float(np.sqrt(len(k)*h*h/math.pi)) if len(k) else .01
def dita_nat(n,r):
    """Falangi tangenti a un cilindro di raggio r (mezzo dito piu' in la'): e' la presa di chi stringe davvero. Mignolo e anulare chiudono di piu', e le punte
    convergono verso il pollice. I limiti sono quelli di un'articolazione vera: oltre, la nocca sembra slogata."""
    a=lambda l:math.atan(l/(r+.007))/RAD; c=n-2; return V3(a(.020)+a(.010)+2*c,a(.020)+a(.0125)+6+2*c,a(.0125)+a(.010)-10+c,(-7,-10,-14,-18)[c],0),V3(14,16,14,7,3),V3(0,5,0,(-11,-15,-19,-24)[c],-5),V3(90,108,72,6,5)
def pollice_nat(r): a=np.clip((r-.010)/.022,0,1.4); return V3(16-4*a,34-10*a,40-10*a,14,-8),V3(16,16,16,12,12),V3(-15,0,0,-24,-26),V3(40,55,72,24,20)
def POLLICE_GIRO(r): return float(np.interp(r,(.006,.0125,.03,.04),(118,104,66,50)))   # gradi attorno al manico, dal lato del polso verso il basso
def esporta(R,g,c,k):
    """Matrice oggetto -> posa a T del lato vero: p = M x + t."""
    S=np.diag([k,1.,1.]); M=S@R@c.B.T; return M,S@g-M@c.g
if __name__=='__main__':
    L=sys.argv[1:] or COPPIE; dst=os.path.join(A,'../src/prese.js'); T={}; H={}; K={}
    for c in L:
        n,o,l=c.split(':'); print(c); h=H.get((n,l)) or Mano(n,l); H[n,l]=h; f=K.get((o,h.k)) or Campo(o,h.k); K[o,h.k]=f; G,g,R=risolvi(h,o,f); M,t=esporta(R,g,f,h.k)
        T[f'{n}:{o}:{l}']=dict(d=[np.round(G[i],1).tolist() for i in range(1,6)],p=np.round(t,5).tolist(),q=np.round(quat(M),5).tolist(),c=np.round(f.g,4).tolist(),a=np.round(-f.B[:,2]*h.k,3).tolist()); assert np.linalg.det(M)>.99
    import fcntl; lk=open(dst+'.lock','w'); fcntl.flock(lk,fcntl.LOCK_EX)      # piu' processi insieme: ognuno aggiunge le sue righe
    V=json.loads(open(dst).read().split('PRESE =',1)[1].strip().rstrip(';')) if os.path.exists(dst) else {}; T={k:v for k,v in sorted({**V,**T}.items()) if not k.startswith('zz_')}
    open(dst,'w').write("// Scritto da tools/blender/prese.py: angoli delle dita (d) e posa dell'oggetto nella mano (p, q) per ogni coppia personaggio:oggetto:lato. c e a: centro e asse attorno a cui l'oggetto puo' girare senza spostare le dita (angolo positivo: dal dorso verso le dita).\nexport const PRESE = "+json.dumps(T).replace('}, ','},\n  ')+';\n'); os.remove(dst+'.lock')
