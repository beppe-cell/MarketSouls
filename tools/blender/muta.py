"""Muta le proporzioni di un personaggio gia' cotto: ogni osso si allarga o si allunga e la maglia lo segue coi suoi pesi.
Le gambe non cambiano lunghezza: le clip portano il bacino a quota fissa (la statura si regola con scale in src/data.js)."""
import json,struct,os,sys
import numpy as np
V3=lambda *a:np.array(a,float)
class Glb:
    def __init__(s,f):
        b=open(f,'rb').read(); l=struct.unpack_from('<I',b,12)[0]; s.j=json.loads(b[20:20+l]); s.b=bytearray(b[28+l:]); s.f=f
        s.nomi=[x.get('name') for x in s.j['nodes']]; s.J=s.j['skins'][0]['joints']
    def vista(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; ty={5120:np.int8,5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; st=v.get('byteStride',n*ty().itemsize)
        return np.ndarray((a['count'],n),ty,s.b,v.get('byteOffset',0)+a.get('byteOffset',0),(st,ty().itemsize))
    def aggiungi(s,a,ct,ty,norm=False,target=34962,mm=False,stride=None):
        while len(s.b)%4: s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=a.nbytes); target and v.update(target=target); stride and v.update(byteStride=stride); s.b.extend(a.tobytes()); s.j['bufferViews'].append(v); d=dict(bufferView=len(s.j['bufferViews'])-1,componentType=ct,count=len(a) if a.ndim>1 else a.size,type=ty)
        if norm: d['normalized']=True
        if mm: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def salva(s,f):
        while len(s.b)%4: s.b.append(0)
        s.j['buffers'][0]['byteLength']=len(s.b); js=json.dumps(s.j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(s.b))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(s.b),0x004E4942)+bytes(s.b))
def rot(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mondo(g):
    N=g.j['nodes']; pa={c:i for i,x in enumerate(N) for c in x.get('children',[])}; M={}
    def f(i):
        if i not in M: x=N[i]; m=np.eye(4); m[:3,:3]=rot(x.get('rotation',(0,0,0,1)))*np.array(x.get('scale',(1,1,1))); m[:3,3]=x.get('translation',(0,0,0)); M[i]=f(pa[i])@m if i in pa else m
        return M[i]
    return np.array([f(i) for i in g.J]),[pa.get(i,-1) for i in g.J]
def legata(g):
    """Posizione e giro delle ossa nella posa in cui la maglia e' legata (braccia basse): i nodi del GLB invece stanno a T."""
    return np.linalg.inv(np.array(g.vista(g.j['skins'][0]['inverseBindMatrices']),float).reshape(-1,4,4).transpose(0,2,1))
LUNGO=('upperarm','lowerarm','hand','thigh','calf','fore','clavicle')
def muta(g,S,sposta={}):
    """S: osso -> (x,y,z) per tronco, testa e piedi, (lungo,grosso[,profondo]) per braccia, gambe e dita. Nome senza _l/_r = tutti e due i lati; f = tutte le falangi, f1.. un dito. sposta: osso -> metri in piu' dell'articolazione (x verso l'esterno)."""
    T_,pa=mondo(g); M=legata(g); n=len(g.J); nm=[g.nomi[i] for i in g.J]; J=M[:,:3,3]; L=np.zeros((n,3,3)); ver=np.zeros((n,3))
    for i,k in enumerate(nm):
        base=k[:-2] if k.endswith(('_l','_r')) else k; q=S.get(k,S.get(base,S.get(k[:2]+k[3:],S.get(base[:2],S.get(k[0]+k[-2:],S.get('f' if base[0]=='f' and base[1].isdigit() else '-')))))) ; q=q if q is not None else S.get('lowerarm'+k[-2:],S.get('lowerarm')) if base.startswith('fore') else q
        if base.startswith('fore') and q is None: q=None
        ver[i]=M[i][:3,1]/np.linalg.norm(M[i][:3,1])
        if q is None: L[i]=np.eye(3)
        elif base in('pelvis','spine_01','spine_02','spine_03','neck_01','Head','foot','ball','root'): L[i]=np.diag(q if np.ndim(q) else (q,)*3)
        else:
            if not np.ndim(q): q=(q,q)
            d=ver[i]; L[i]=q[1]*np.eye(3)+(q[0]-q[1])*np.outer(d,d)
    Jn=J.copy()
    for i in range(n):
        if pa[i]>=0: o=np.array(sposta.get(nm[i],sposta.get(nm[i][:-2],(0,0,0))),float); o=o*V3(-1 if nm[i].endswith('_r') else 1,1,1); Jn[i]=Jn[pa[i]]+L[pa[i]]@(J[i]-J[pa[i]])+o
    # le gambe restano lunghe uguali: caviglie e pianta alla quota di prima
    R=dict(J=J,Jn=Jn,L=L,nm=nm); inv=np.array([np.linalg.inv(l).T for l in L])
    for m in g.j['meshes']:
        for e in m.get('extras',{}).get('gambe',[]): i=nm.index(e[0]); gr=S.get(e[0],S.get(e[0][:-2],(1,1))); e[1]*=gr[1]; e[3]*=gr[1]; e[4]*=gr[1]
        for p in m['primitives']:
            A=p['attributes']; P,N,j,w=[g.vista(A[k]) for k in('POSITION','NORMAL','JOINTS_0','WEIGHTS_0')]; W=w.astype(float); W/=W.sum(1)[:,None]; P0=P.copy(); Q=np.zeros(P.shape); T=np.zeros(P.shape); N0=N[:,:3].astype(float)
            for c in range(4): b=j[:,c]; Q+=W[:,c,None]*(Jn[b]+np.einsum('nij,nj->ni',L[b],P-J[b])); T+=W[:,c,None]*np.einsum('nij,nj->ni',inv[b],N0)
            P[:]=Q; T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N[:,:3]=np.round(T*127); a=g.j['accessors'][A['POSITION']]; a['min']=P.min(0).tolist(); a['max']=P.max(0).tolist()
            # gli oggetti rigidi (un osso solo, pesi uguali in tutto il pezzo) non si schiacciano: si spostano e crescono in proporzione, tenendo fermo l'attacco
            if g.j['materials'][p['material']]['name']=='body' and 'rigidi' in S: rigidi(g,p,P0,N0,j,W,L,Q,P,N,S['rigidi'],nm,inv)
    Mn=M.copy(); Mn[:,:3,3]=Jn; IB=g.vista(g.j['skins'][0]['inverseBindMatrices']); IB[:]=np.linalg.inv(Mn).transpose(0,2,1).reshape(-1,16)
    Tn=T_.copy(); giro=np.einsum('nij,nkj->nik',T_[:,:3,:3],M[:,:3,:3])                             # dalla posa a braccia basse a quella a T, osso per osso
    for i in range(n):
        if pa[i]>=0: p=pa[i]; Tn[i][:3,3]=Tn[p][:3,3]+giro[p]@(Jn[i]-Jn[p]); g.j['nodes'][g.J[i]]['translation']=(np.linalg.inv(Tn[p])@np.r_[Tn[i][:3,3],1])[:3].tolist()
    return R

def spalma(g,quanto,raggio=.17,giu=.05):
    """Chi e' stato allargato ha l'ascella piu' larga: il passaggio di peso dal braccio al busto va allargato con lei, o a braccio alto la stoffa si stira. Calore sulla maglia, solo attorno alle ascelle; i pezzi rigidi restano come sono."""
    from scipy.sparse import coo_matrix,eye,diags
    from scipy.sparse.linalg import splu
    nm=[g.nomi[i] for i in g.J]; J=legata(g)[:,:3,3]
    for m in g.j['meshes']:
        for p in m['primitives']:
            if g.j['materials'][p['material']]['name']!='body': continue
            A=p['attributes']; P,j,w=[g.vista(A[k]) for k in('POSITION','JOINTS_0','WEIGHTS_0')]; duri=gruppi(g,p)[0]>=0; F=np.array(g.vista(p['indices'])).reshape(-1,3).astype(int)
            X=np.zeros((len(P),len(g.J))); np.add.at(X,(np.repeat(np.arange(len(P)),4),j.ravel().astype(int)),w.ravel().astype(float)); X/=X.sum(1)[:,None]
            _,k0,u=np.unique(np.round(P*5000),axis=0,return_index=True,return_inverse=True); u=u.ravel(); n=len(k0); Q=P[k0].astype(float); W=X[k0]; E=u[F]; E=np.unique(np.sort(np.concatenate([E[:,:2],E[:,1:],E[:,[0,2]]]),axis=1),axis=0); E=E[E[:,0]!=E[:,1]]
            z=np.zeros(n)
            for q in 'lr': c=J[nm.index('upperarm_'+q)]-np.array([0,giu,0]); z=np.maximum(z,np.exp(-((Q-c)**2).sum(1)/raggio**2))
            z[z<.05]=0; z[u[duri]]=0; k=quanto*z; c=k[E[:,0]]*k[E[:,1]]/np.maximum(((Q[E[:,0]]-Q[E[:,1]])**2).sum(1),4e-6); A_=coo_matrix((np.r_[c,c],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsc()
            W=np.maximum(0,splu((eye(n)+diags(np.asarray(A_.sum(1)).ravel())-A_).tocsc()).solve(W))[u]; t=z[u]>0; o=np.argsort(-W,axis=1)[:,:4]; V=np.take_along_axis(W,o,1); V/=V.sum(1)[:,None]; V=np.round(V*255); V[:,0]+=255-V.sum(1); j[t]=o[t]; w[t]=V[t]; print('  ascelle spalmate',int(t.sum()),'punti')

def sottostrato(g,sopra,sotto,rientro=.007,sfuma=.045,sale=(0,0)):
    """La stoffa coperta segue quella che la copre: prende i suoi pesi e rientra di qualche millimetro, sfumando appena oltre il bordo. Senza, la camicia buca il giromanica del gilet appena il braccio scende. sopra e sotto: numero dello strato (_CLOTH z). sale: quote fra cui l'effetto entra, perche' nel sottobraccio la camicia deve seguire il braccio."""
    from scipy.spatial import cKDTree
    for m in g.j['meshes']:
        for p in m['primitives']:
            if g.j['materials'][p['material']]['name']!='body': continue
            A=p['attributes']; P,N,j,w,c=[g.vista(A[k]) for k in('POSITION','NORMAL','JOINTS_0','WEIGHTS_0','_CLOTH')]; z=np.round(c[:,2].astype(float)*(255 if c.dtype.kind=='f' else 1)).astype(int); a=np.isin(z,sopra); b=np.where(np.isin(z,sotto))[0]; n=len(g.J)
            X=np.zeros((len(P),n)); np.add.at(X,(np.repeat(np.arange(len(P)),4),j.ravel().astype(int)),w.ravel().astype(float)); X/=X.sum(1)[:,None]; PA=P[a].astype(float); NA=N[a][:,:3].astype(float); NA/=np.linalg.norm(NA,axis=1)[:,None]+1e-9
            d,i=cKDTree(PA).query(P[b].astype(float),k=8); v=PA[i]-P[b][:,None]; h=np.einsum('nki,nki->nk',v,NA[i]); lato=np.sqrt(np.maximum(0,d**2-h**2)).min(1); q=1/(d+.004)**2; q/=q.sum(1)[:,None]; f=1-np.clip((lato-.006)/sfuma,0,1); f=f*f*(3-2*f)*(np.clip((P[b][:,1]-sale[0])/(sale[1]-sale[0]),0,1) if sale[1] else 1)*(d[:,0]<.07)*(np.einsum('ni,ni->n',NA[i[:,0]],N[b][:,:3].astype(float))>0)
            W=X[b]*(1-f)[:,None]+(X[np.where(a)[0]][i]*q[:,:,None]).sum(1)*f[:,None]; t=f>0; o=np.argsort(-W,axis=1)[:,:4]; V=np.take_along_axis(W,o,1); V/=V.sum(1)[:,None]; V=np.round(V*255); V[:,0]+=255-V.sum(1); j[b[t]]=o[t]; w[b[t]]=V[t]
            u=N[b][:,:3].astype(float); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; P[b]-=(u*(rientro*np.clip(1-(lato-.004)/.010,0,1)*t)[:,None]).astype(P.dtype); print('  sottostrato',int(t.sum()),'punti')

def gruppi(g,p):
    """Pezzi rigidi vicini fra loro e con gli stessi pesi: etichetta per vertice (-1 = stoffa o pelle)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    A=p['attributes']; P,j,w=[np.array(g.vista(A[k])) for k in('POSITION','JOINTS_0','WEIGHTS_0')]; F=g.vista(p['indices']).reshape(-1,3).astype(int); _,u=np.unique(np.round(P*5000),axis=0,return_inverse=True); u=u.ravel(); E=u[F]; n=u.max()+1; E=np.concatenate([E[:,:2],E[:,1:]]); lab=connected_components(coo_matrix((np.ones(len(E)),E.T),(n,n)),directed=False)[1][u]
    X=np.zeros((len(P),len(g.J)),np.float32); np.add.at(X,(np.repeat(np.arange(len(P)),4),j.ravel().astype(int)),w.ravel().astype(np.float32)); X/=X.sum(1)[:,None]; m=lab.max()+1; lo=np.full((m,X.shape[1]),9.,np.float32); hi=-lo; np.minimum.at(lo,lab,X); np.maximum.at(hi,lab,X); rig=(hi-lo).max(1)<.03
    key={}; out=np.full(len(P),-1); ch=[]
    for i in np.where(rig)[0]: k=tuple(np.round(lo[i]*12).astype(int)); key.setdefault(k,[]).append(i)
    from scipy.spatial import cKDTree
    for k,L in key.items():                                   # stesso peso e a meno di 3 cm: un solo oggetto
        T=[P[lab==i][::3] for i in L]; B=np.array([[t.min(0)-.015,t.max(0)+.015] for t in T]); a=list(range(len(L))); f=lambda i:i if a[i]==i else f(a[i])
        for x in range(len(L)):
            for y in range(x): (B[x,0]<B[y,1]).all() and (B[y,0]<B[x,1]).all() and a.__setitem__(f(x),f(y))
        for r in sorted({f(i) for i in range(len(L))}):
            q=np.isin(lab,[L[i] for i in range(len(L)) if f(i)==r]); out[q]=len(ch); ch.append((int(np.abs(lo[L[r]]).argmax()),int(q.sum()),P[q].min(0),P[q].max(0)))
    return out,ch
def rigidi(g,p,P0,N0,j,W,L,Q,P,N,regole,nm,inv):
    """regole: (osso, prova(min,max) o None, grandezza o None, spostamento): la prima che vale decide; 'attacco' = punto del pezzo che resta sul corpo."""
    lab,ch=gruppi(g,p)
    for i,(b,n,lo,hi) in enumerate(ch):
        if nm[b][:4] in('foot','ball'): continue
        k=lab==i; r=next((r for r in regole if (r[0] is None or nm[b]==r[0]) and (r[1] is None or r[1](lo,hi))),None); s=float(np.cbrt(np.linalg.det(L[b]))) if r is None or r[2] is None else r[2]; o=V3(0,0,0) if r is None else np.array(r[3],float); at=(r[4] if r is not None and len(r)>4 else None); c=P0[k].mean(0) if at is None else np.array(at(lo,hi),float)
        c1=Q[k].mean(0) if at is None else Q[k][((P0[k]-c)**2).sum(1).argsort()[:40]].mean(0)+(c-P0[k][((P0[k]-c)**2).sum(1).argsort()[:40]].mean(0)); P[k]=c1+(s(P0[k]-c) if callable(s) else (P0[k]-c)*s)+o; N[k,:3]=np.round(N0[k]/np.linalg.norm(N0[k],axis=1)[:,None]*127)
    a=g.j['accessors'][p['attributes']['POSITION']]; a['min']=P.min(0).tolist(); a['max']=P.max(0).tolist()
