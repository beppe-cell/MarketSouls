"""Rifinitura delle teste sul modello fitto, prima di optimize.mjs: capelli piu' fini e fitti, attaccatura sfumata sulla pelle.
uso: python tools/blender/teste.py nome [nome...]      legge assets/hi/nome.glb (la copia di partenza resta in assets/hi/base) e lo riscrive.
Metodo: ciocche a strati, le ultime sempre piu' rade, poi peli corti sull'attaccatura (80.lv, "Techniques for Game Character Hair Creation"; documentazione Epic, Hair Card Generator)."""
import sys, os, json, struct, io, shutil
import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); HI=ROOT+'/assets/hi/'
D={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
# copie: quante ciocche nuove per ognuna di prima; riccio: ampiezza dell'onda; calotta: la massa sotto le ciocche; bordo: millimetri di sfumatura
BASE=dict(copie=1.5,riccio=0.,calotta=True,bordo=5.,peli=1500,largo=.62)
MODI=dict(tobia=dict(copie=1.,peli=1100),righetti=dict(copie=2.2),ivo=dict(copie=2.6,bordo=4.),ornella=dict(copie=1.6),direttore=dict(copie=1.6),nando=dict(copie=2.5),wanda=dict(copie=0,peli=300),
    pensionata=dict(copie=.35,largo=.5),bigodini=dict(copie=.45,largo=.5),gino=dict(baffi=420,copie=5.,calotta=False),pensionato=dict(copie=5.,calotta=False),reclamo=dict(copie=2.,calotta=False),samira=dict(copie=2.8,riccio=1.,calotta=False),cassiera=dict(copie=1.2,calotta=False),volantini=dict(copie=4.,calotta=False),umarell=dict(copie=4.,calotta=False),anguria=dict(copie=4.,calotta=False),assaggi=dict(copie=3.,riccio=.6,calotta=False,baffi=420),vedova=dict(copie=1.2,calotta=False),gattara=dict(copie=.7,riccio=.5,calotta=False),scaffalista=dict(copie=4.,calotta=False),scaffalista2=dict(copie=4.,calotta=False))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def leggi(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n]),bytearray(b[28+n:])
def acc(g,B,i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; t=np.dtype(D[a['componentType']]); k=N[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.ndarray((a['count'],k),t,bytes(B),o,(v.get('byteStride',t.itemsize*k),t.itemsize)).copy()
def vista(g,B,b):
    while len(B)%4: B.append(0)
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(b))); B.extend(b); return len(g['bufferViews'])-1
def immagine(g,B,i):
    v=g['bufferViews'][g['images'][i]['bufferView']]; o=v.get('byteOffset',0); return Image.open(io.BytesIO(bytes(B[o:o+v['byteLength']])))
def rimetti(g,B,i,im,q):
    b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6,exact=True); g['images'][i]['bufferView']=vista(g,B,b.getvalue())
def gruppi(P,F):
    _,u=np.unique(np.round(P*2e4).astype(int),axis=0,return_inverse=True); u=u.ravel(); E=np.concatenate([F[:,[0,1]],F[:,[1,2]]]); return u,connected_components(coo_matrix((np.ones(len(E)),(u[E[:,0]],u[E[:,1]])),shape=(u.max()+1,)*2),directed=False)[1][u]
def norma(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def grana(p,s):   # rumore morbido, senza bpy: reticolo casuale interpolato
    R=np.random.RandomState(s).rand(4096).astype(np.float32); i=np.floor(p).astype(np.int64); f=p-i; f=f*f*(3-2*f); o=0
    for k in range(1<<p.shape[1]):
        h=np.zeros(len(p),np.int64); w=1.
        for a,m in enumerate((73856093,19349663,83492791)[:p.shape[1]]): b=k>>a&1; h=h^((i[:,a]+b)*m); w=w*(f[:,a] if b else 1-f[:,a])
        o=o+w*R[(h^(h>>13))&4095]
    return o
def foglio(im,riccio,H=768):
    """Le quattro ciocche di prima ridisegnate con peli piu' sottili, piu' quattro nuove: fitta, media, rada, peli corti. I colori restano quelli della tavola."""
    a=np.asarray(im,np.float32); z=a[:H]; c=z[z[...,3]>200][:,:3]
    if len(c)<50: return im   # niente ciocche, solo ciglia
    q=c[np.argsort(c.sum(1))]; tav=np.array([q[int(k*(len(q)-1))] for k in np.linspace(.04,.98,64)]); med=tav.mean(0); K=4; W=1024*K//2; HH=H*2; rs=np.random.RandomState(5)
    A=Image.new('L',(W*2,HH),0); C=Image.new('RGB',(W*2,HH),tuple(int(x) for x in med)); da,dc=ImageDraw.Draw(A),ImageDraw.Draw(C); cw=W*2//8
    for k in range(8):
        n,r0,l0,sp=([(56,.09,.50,.95)]*4+[(92,.07,.60,.96),(60,.10,.48,.92),(26,.04,.55,.95),(20,.22,.40,.9)])[k]
        x0=(k+.5)*cw; tip=rs.uniform(-.10,.10)*cw; cl=0
        for i in range(n):
            if i%6==0: cl=rs.uniform(-.95,.95)
            u=np.clip(cl+rs.normal(0,.20),-1,1); a0=rs.uniform(0,r0); a1=min(.995,a0+rs.uniform(l0,1)*(1-a0)); t=np.linspace(a0,a1,34); ph=rs.uniform(0,6.3); s=(1-.45*t**1.8)
            x=x0+u*cw*.47*sp*s+tip*t**2+cw*(.010*np.sin(t*rs.uniform(4,9)+ph)+riccio*.055*np.sin(t*rs.uniform(26,34)+ph))*np.minimum(1,t*3); y=t*HH; w=rs.choice((3,3,4,5)) if k!=7 else rs.choice((2,3,3)); lum=np.clip(rs.normal(.5,.24),0,1)
            for j in range(33):
                e=(t[j]-a0)/(a1-a0); g=max(1,int(round(w*(1-.8*e**2.2)))); col=tav[int(np.clip(lum+.10*np.sin(ph+t[j]*7),0,1)*63)]*(.62+.38*min(1,t[j]*6)); p=[(float(x[j]),float(y[j])),(float(x[j+1]),float(y[j+1]))]; dc.line(p,fill=tuple(int(v) for v in col),width=g+3); da.line(p,fill=255,width=g)
    A=np.asarray(A.resize((1024,H),Image.LANCZOS),np.float32); C=np.asarray(C.resize((1024,H),Image.BOX),np.float32); o=a.copy(); o[:H,:,:3]=C; o[:H,:,3]=np.clip(A*1.25,0,255); o[900:,512:,3]*=.42; o[H:900,512:,3]*=.8; q=o[H:,:512]; q[...,:3]*=(1.10,1.,.86) if med.mean()>95 else 1.; np.clip(o,0,255,out=o); return Image.fromarray(o.astype(np.uint8),'RGBA')
def ott(t):
    t=t/(np.abs(t).sum(1,keepdims=True)+1e-9); e=t[:,:2].copy(); m=t[:,2]<0; e[m]=(1-np.abs(t[m][:,[1,0]]))*np.where(t[m][:,:2]>=0,1,-1); return np.round((e*.5+.5)*255).astype(np.uint8)
def uv_tri(uv,F,S):
    """Ogni punto della tavola coperto da questi triangoli: riga, colonna, triangolo, coordinate baricentriche."""
    R=[]
    for k,f in enumerate(F):
        a,b,c=uv[f]*S-.5; x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-1).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+1).astype(int); d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(max(x0,0),min(x1,S-1)+1),np.arange(max(y0,0),min(y1,S-1)+1)); u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; m=1.2/np.sqrt(abs(d)); ok=(u>-m)&(v>-m)&(u+v<1+m); R.append(np.stack([Y[ok],X[ok],np.full(ok.sum(),k),u[ok],v[ok]],1))
    R=np.concatenate(R); return R[:,0].astype(int),R[:,1].astype(int),R[:,2].astype(int),np.clip(R[:,3:],0,1)
def occhi(g,B,pr,P,NN,bA,bF,c,pelle):
    """Occhi e orbite. Ogni vertice dell'occhio riceve in _cloth la posizione sul bulbo vista lungo lo sguardo: src/cloth.js ci disegna sclera, iride e cornea.
    Attorno, l'ombra dipinta nella foto e l'occlusione cotta si sommavano alla luce del gioco: la pelle torna vicina al tono della guancia e le occhiaie restano."""
    e=pr['eyes']; A={k:acc(g,B,v) for k,v in e['attributes'].items()}; F=acc(g,B,e['indices']).reshape(-1,3).astype(int); Q=A['POSITION'].astype(float); T=np.asarray(immagine(g,B,0).convert('RGB'),np.float32).copy(); O=np.asarray(immagine(g,B,2).convert('RGB'),np.float32).copy(); X=T.shape[0]; Y=O.shape[0]; cl=A['_CLOTH'].copy(); cl[:,3]=0; uv=A['TEXCOORD_0']/65535; q=gruppi(Q,F)[1]; ir=[]; cen=[]
    camp=lambda I,u:I[np.clip((u[:,1]*len(I)).astype(int),0,len(I)-1),np.clip((u[:,0]*len(I)).astype(int),0,len(I)-1)]
    L_=[]
    for k in np.unique(q):
        z=q==k; p=Q[z]; m=(p.min(0)+p.max(0))/2
        if z.sum()>90 or np.ptp(p[:,0])<.02: continue
        u=norma(p-m); ff=F[z[F[:,0]]]; r1,c1,kk,bc=uv_tri(uv,ff,X); w=np.stack([1-bc.sum(1),bc[:,0],bc[:,1]],1); loc=np.zeros((len(Q),3)); loc[z]=u; l=norma((loc[ff[kk]]*w[...,None]).sum(1))
        co=T[r1,c1].sum(1); s=l[:,2]>.80; s&=co<np.percentile(co[s],12); gz=norma(np.median(l[s],0)); L_.append((z,m,u,r1,c1,l,gz if gz[2]>.88 else np.array([0,0,1.])))
    def apertura(m,z):   # centro della parte di bulbo che si vede di fronte tra le palpebre, in raggi: x verso la tempia, y in alto
        G=56; h=.017; ax=np.linspace(-h,h,G); zb=np.full((G,G),-9.); zp=zb.copy(); fs=bF[c[bF[:,0]]==pelle]; fs=fs[(np.abs(P[fs]-m).max(1)<[.024,.024,.03]).all(1)]
        for V_,fc,Z_ in((P,fs,zp),(Q,F[z[F[:,0]]],zb)):
            for t in V_[fc]:
                a,b,d=(t[:,:2]-m[:2]+h)/(2*h)*(G-1); D2=(b[0]-a[0])*(d[1]-a[1])-(d[0]-a[0])*(b[1]-a[1])
                if abs(D2)<1e-9: continue
                x0,y0=np.maximum(np.floor(np.min([a,b,d],0)).astype(int),0); x1,y1=np.minimum(np.ceil(np.max([a,b,d],0)).astype(int),G-1)
                if x1<x0 or y1<y0: continue
                X_,Y_=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); u_=((X_-a[0])*(d[1]-a[1])-(d[0]-a[0])*(Y_-a[1]))/D2; v_=((b[0]-a[0])*(Y_-a[1])-(X_-a[0])*(b[1]-a[1]))/D2; ok=(u_>=-.02)&(v_>=-.02)&(u_+v_<=1.02); zz=t[0,2]*(1-u_-v_)+t[1,2]*u_+t[2,2]*v_; q_=Z_[y0:y1+1,x0:x1+1]; q_[ok]=np.maximum(q_[ok],zz[ok])
        y,x=np.nonzero((zb>-8)&(zb>zp)); R=np.ptp(Q[z][:,0])/2
        return (np.array([(ax[x].min()+ax[x].max())/2*np.sign(m[0]),ax[y].mean()])/R if len(x)>30 else None)
    # uno sguardo solo per i due occhi, simmetrico e centrato tra le palpebre: letto occhio per occhio viene lo strabismo
    ap=[q for q in(apertura(t[1],t[0]) for t in L_) if q is not None]; lat,alt=(np.clip(np.mean(ap,0),[-.10,-.20],[.26,.16]) if ap else (0.,0.))
    for z,m,u,r1,c1,l,_ in L_:
        gz=norma(np.array([np.sign(m[0])*(lat-.005),alt,1.])); x=norma(np.cross([0,1,0],gz)); y=np.cross(gz,x); a,b=u@x,u@y; h=np.hypot(a,b)+1e-9; die=(u@gz)<0; a=np.where(die,a/h,a); b=np.where(die,b/h,b)
        cl[z]=np.round(np.stack([(a*.5+.5)*255,(b*.5+.5)*255,np.zeros(len(a)),np.full(len(a),255)],1)).astype(np.uint8); cen.append(m); an=np.degrees(np.arccos(np.clip(l@_,-1,1))); s=(an>10)&(an<17)
        if s.sum()>8: ir.append(np.median(T[r1[s],c1[s]],0))
    e['attributes']['_CLOTH']=(len(g['accessors'])); g['accessors'].append(dict(bufferView=vista(g,B,cl.astype(np.uint8).tobytes()),componentType=5121,count=len(cl),type='VEC4',normalized=True))
    if ir:
        k=np.mean(ir,0); k=k*np.clip(84/max(k.mean(),1),1,2.6); k=k.mean()+(k-k.mean())*.62 if k[1]>k[0] else k; k[1]=max(k[1],.70*k[0]); k[2]=max(k[2],.42*k[0]); g['materials'][e['material']]['pbrMetallicRoughness']['baseColorFactor']=[*(float(v) for v in (np.clip(k,0,235)/255)**2.2),1.]
    U=bA['TEXCOORD_0']/65535; pv=np.nonzero(c==pelle)[0]; L=lambda t:t@np.array([.3,.59,.11],np.float32); tono=L(camp(T,U[pv])); KP=cKDTree(P[pv]); mo=np.mean(cen,0) if cen else None
    if mo is None: return
    # tono di riferimento: guance e zigomi, davanti e sotto gli occhi
    gu=(np.abs(P[pv][:,0])>.025)&(P[pv][:,1]<mo[1]-.022)&(P[pv][:,1]>mo[1]-.05)&(P[pv][:,2]>mo[2]-.02)&(tono>35); gu=gu if gu.sum()>10 else (P[pv][:,2]>mo[2]-.03)&(tono>np.percentile(tono,55)); rgb=camp(T,U[pv]); rif3=np.percentile(rgb[gu],60,axis=0); rif=float(L(rif3))
    # zona dell'orbita per src/cloth.js: 20 pelle, fino a 25 dentro l'orbita
    d=np.min([np.linalg.norm((P[pv]-m)*[.75,1.,.7],axis=1) for m in cen],0); y=bA['_CLOTH'][pv]; y[:,1]=np.where(y[:,1]==20,20+np.round(5*(1-ss(.016,.034,d))),y[:,1]); bA['_CLOTH'][pv]=y
    pr['body']['attributes']['_CLOTH']=len(g['accessors']); g['accessors'].append(dict(bufferView=vista(g,B,bA['_CLOTH'].astype(np.uint8).tobytes()),componentType=5121,count=len(P),type='VEC4',normalized=True))
    f=bF[c[bF[:,0]]==pelle]; dist=np.min([np.linalg.norm(P-m,axis=1) for m in cen],0); f=f[dist[f].min(1)<.042]
    for I,fatto in((T,'t'),(O,'o')):
        r1,c1,k,bc=uv_tri(U,f,len(I)); w=np.stack([1-bc.sum(1),bc[:,0],bc[:,1]],1); p=(P[f[k]]*w[...,None]).sum(1); D_=np.min([np.linalg.norm((p-m)*[.8,1.,.8],axis=1) for m in cen],0); a=(1-ss(.022,.036,D_))*(1-ss(.016,.026,p[:,1]-mo[1]))
        if fatto=='t': di,i=KP.query(p,k=24); wi=np.exp(-(di/.006)**2)+1e-6; m=(rgb[i]*wi[...,None]).sum(1)/wi.sum(1)[:,None]; q=np.clip(.80*rif/np.maximum(L(m),8),1,2.3); q3=np.clip(.80*rif3/np.maximum(m,6),.8,2.8); I[r1,c1]*=1+((.45*q[:,None]+.55*q3)-1)*a[:,None]
        else: v=I[r1,c1,0]; I[r1,c1,0]=v+(np.maximum(v,165+.35*v)-v)*a
    fz=bF[c[bF[:,0]]==pelle]; cf=P[fz].mean(1); fz=fz[(np.abs(cf[:,0])<.05)&(cf[:,2]>mo[2]-.02)&(cf[:,1]>mo[1]-.085)&(cf[:,1]<mo[1]+.085)]; r1,c1,k,bc=uv_tri(U,fz,Y); w=np.stack([1-bc.sum(1),bc[:,0],bc[:,1]],1); p=(P[fz[k]]*w[...,None]).sum(1)-mo; x=np.abs(p[:,0]); y=p[:,1]
    lu=np.maximum((1-ss(.026,.048,x))*ss(.022,.036,y)*(1-ss(.055,.08,y))*.8,(1-ss(.009,.018,x))*ss(-.050,-.036,y)*(1-ss(.01,.03,y))); lu=np.maximum(lu,(1-ss(.014,.026,x))*ss(-.080,-.074,y)*(1-ss(-.064,-.056,y))*.8); O[r1,c1,1]*=1-.24*lu
    rimetti(g,B,0,Image.fromarray(np.clip(T,0,255).astype(np.uint8)),92); rimetti(g,B,2,Image.fromarray(np.clip(O,0,255).astype(np.uint8)),92); print('  occhi',len(cen),'aperture',np.round(ap,3).tolist(),'iride',np.round(np.mean(ir,0)) if ir else '-','guancia',round(float(rif)))
def fai(n):
    m={**BASE,**MODI.get(n,{})}; os.makedirs(HI+'base',exist_ok=True); g,B=leggi(HI+n+'.glb')
    if not g['asset'].get('extras',{}).get('teste'): shutil.copy(HI+n+'.glb',HI+'base/'+n+'.glb')
    g,B=leggi(HI+'base/'+n+'.glb'); rs=np.random.RandomState(3); pr={g['materials'][p['material']]['name']:p for p in g['meshes'][0]['primitives']}; J=[g['nodes'][x]['name'] for x in g['skins'][0]['joints']]; hd=J.index('Head')
    b,h=pr['body'],pr['hair']; bA={k:acc(g,B,v) for k,v in b['attributes'].items()}; bF=acc(g,B,b['indices']).reshape(-1,3).astype(int); P=bA['POSITION'].astype(float); NN=norma(bA['NORMAL'][:,:3].astype(float)); W=(bA['WEIGHTS_0']/255*(bA['JOINTS_0']==hd)).sum(1); u,c=gruppi(P,bF)
    E=acc(g,B,pr['eyes']['attributes']['POSITION']); oc=E.mean(0); cand=[q for q in np.unique(c[W>.4]) if (c==q).sum()>700]; pelle=min((q for q in cand if (c==q).sum()>2500),key=lambda q:cKDTree(P[c==q]).query(E)[0].mean()); isp=c==pelle; cap=None
    if m['calotta']:
        L=[q for q in cand if q!=pelle and np.unique(bA['_CLOTH'][c==q][:,1]).tolist() in([20],[0],[60]) and P[c==q][:,1].max()>oc[1]+.06 and P[c==q][:,2].min()<oc[2]-.12 and P[c==q][:,1].min()<oc[1]-.01 and (c==q).sum()>1200]; cap=min(L,key=lambda q:cKDTree(P[isp]).query(P[c==q])[0].mean()) if L else None
    occhi(g,B,pr,P,NN,bA,bF,c,pelle)
    # orecchie: i lobi erano legati anche alla schiena e restavano indietro quando la testa si piega, una punta sotto l'orecchio
    z=np.nonzero(isp&(np.abs(P[:,0])>.066)&(P[:,1]>oc[1]-.078)&(P[:,2]<oc[2]-.02))[0]; nk=J.index('neck_01'); ji,wi=bA['JOINTS_0'].copy(),bA['WEIGHTS_0'].copy(); ji[z]=np.where((ji[z]!=hd)&(ji[z]!=nk),hd,ji[z]); lobi=int((ji[z]!=bA['JOINTS_0'][z]).any(1).sum())
    for k in z:   # un osso compare una volta sola
        q={}
        for a,w in zip(ji[k],wi[k]): q[int(a)]=q.get(int(a),0)+int(w)
        q=sorted(q.items(),key=lambda t:-t[1]); ji[k]=[a for a,_ in q]+[0]*(4-len(q)); wi[k]=[w for _,w in q]+[0]*(4-len(q))
    for nome,a in(('JOINTS_0',ji),('WEIGHTS_0',wi)): b['attributes'][nome]=len(g['accessors']); g['accessors'].append(dict(bufferView=vista(g,B,a.astype(np.uint8).tobytes()),componentType=5121,count=len(P),type='VEC4',**({'normalized':True} if nome[0]=='W' else {})))
    print('  lobi corretti',lobi)
    # ---- ciocche di prima: linea di mezzo, larghezza, normale
    A={k:acc(g,B,v) for k,v in h['attributes'].items()}; F=acc(g,B,h['indices']).reshape(-1,3).astype(int); U=A['TEXCOORD_0']/65535; Q=A['POSITION'].astype(float); K=len(Q); E_=np.concatenate([F[:,[0,1]],F[:,[1,2]]]); cc=connected_components(coo_matrix((np.ones(len(E_)),(E_[:,0],E_[:,1])),shape=(K,K)),directed=False)[1]; o=np.lexsort((U[:,0],-np.round(U[:,1],4),cc)); S=[]
    for z in np.split(o,np.nonzero(np.diff(cc[o]))[0]+1):
        if U[z,1].max()>.7455 or len(z)<6 or len(z)%2: continue
        if len(np.unique(np.round(U[z,1],4)))*2!=len(z): continue
        z=z.reshape(-1,2); a,d=Q[z[:,0]],Q[z[:,1]]; r=U[z[:,0],1]
        if r[0]>r[-1]: z=z[::-1]; a,d=a[::-1],d[::-1]
        S.append((z,(a+d)/2,d-a))
    # sopracciglia: un millimetro sopra la pelle e illuminate come lei, prima ci affondavano a pezzi
    q=np.nonzero((U[:,1]>.7455)&(U[:,0]<.5))[0]
    if len(q):
        di,i=cKDTree(P[isp]).query(Q[q],k=4); w=1/(di+.0005); w/=w.sum(1)[:,None]; pp=(P[isp][i]*w[...,None]).sum(1); pn=norma((NN[isp][i]*w[...,None]).sum(1)); al=((Q[q]-pp)*pn).sum(1); Q[q]+=pn*(np.maximum(al,.0011)-al)[:,None]; A['POSITION']=Q.astype(np.float32); A['NORMAL']=A['NORMAL'].copy(); A['NORMAL'][q,:3]=np.round(pn*127); A['_CLOTH']=A['_CLOTH'].copy(); A['_CLOTH'][q,1:3]=ott(norma(np.cross(pn,[0,1,0])))
    im=immagine(g,B,3).convert('RGBA'); old=U[:,1]<.7455; U2=U.copy(); U2[old,0]*=.5; rv=[U[z[:,0],1] for z,_,_ in S]; vmax=max((r.max() for r in rv),default=.743); print(n,'ciocche',len(S),'calotta',cap is not None,'vmax',round(float(vmax),3))
    tree=cKDTree(P[W>.3]); PH,NH=P[W>.3],NN[W>.3].copy(); cen=np.array([0,oc[1]+.01,oc[2]-.085]); s_=((PH-cen)*NH).sum(1)<0; NH[s_]*=-1
    V,Nn,Uv,Jn,Wg,Cl,Fn=[],[],[],[],[],[],[]; off=0
    def nastro(C,sd,w,col,sw,j,wg,mn,v0=0.,v1=1.):
        nonlocal off; k=len(C); t=np.linspace(0,1,k); i=tree.query(C,k=3)[1]; nn=norma(NH[i].mean(1)); dd=((C-PH[i[:,0]])*nn).sum(1); su=np.clip(mn*(.25+.75*np.minimum(1,t*3))-dd,0,.004); su[1:-1]=np.maximum(su[1:-1],(su[:-2]+su[1:-1]+su[2:])/3); C=C+nn*su[:,None]; tg=norma(np.gradient(C,axis=0)); q=norma(np.diff(C,axis=0))
        if (q[1:]*q[:-1]).sum(1).min()<.55 or (C[0,2]>oc[2]-.05 and C[:,1].min()>oc[1]+.03 and abs(norma(C[-1]-C[0])[0])>.85 and not m['riccio']) or (fascia is not None and fascia.query(C)[0].min()<.007): return   # piegata a gomito: non e' un capello
        sd=norma(sd-tg*(sd*tg).sum(1)[:,None]); nn=norma(np.cross(sd,tg)); nn*=np.sign((nn*(C-cen)).sum(1))[:,None]; w=w*(1-.35*t**2)
        for e in(-1,1): V.append(C+sd*(w*e/2)[:,None]-nn*(w*.10)[:,None]); Nn.append(norma(nn+sd*e*.5)); Uv.append(np.stack([np.full(k,(col+.5+.47*e)/8),(v0+(v1-v0)*t)*.735+.006],1)); Jn.append(np.repeat(j[None],k,0)); Wg.append(np.repeat(wg[None],k,0)); Cl.append(np.concatenate([sw[:,None],ott(tg),np.zeros((k,1),np.uint8)],1).astype(np.uint8))
        a=off+np.arange(k-1); Fn.append(np.concatenate([np.stack([a,a+k,a+1],1),np.stack([a+k,a+k+1,a+1],1)])); off+=2*k
    fl=[]; 
    for z,C,sd in S: fl.append((C[:-1]+C[1:])/2)
    if S:
        FP=np.concatenate(fl); FD=norma(np.concatenate([np.diff(C,axis=0) for _,C,_ in S])); FT=cKDTree(FP); lun=np.array([np.linalg.norm(np.diff(C,axis=0),axis=1).sum() for _,C,_ in S])
    G0=np.ones(len(F),bool)
    if S:
        via=[]; RD=np.array([C[0] for _,C,_ in S if C[0,1]>oc[1]+.02]); q=P[(bA['_CLOTH'][:,1]==120)&(W>.4)]; fascia_=cKDTree(q) if len(q) else None
        for (z,C,sd),ln in zip(S,lun):
            q=norma(np.diff(C,axis=0)); di,i=FT.query(C[len(C)//2],k=40); vic=norma(FD[i].sum(0)); storta=len(q)>1 and (q[1:]*q[:-1]).sum(1).min()<.35 or norma(C[-1]-C[0])@vic<-.1 or (C[0,2]>oc[2]-.03 and norma(C[-1]-C[0])@vic<.70) or (C[0,2]>oc[2]-.05 and C[:,1].min()>oc[1]+.03 and abs(norma(C[-1]-C[0])[0])>.80)
            if C[0,2]>oc[2]-.05 and C[0,1]>oc[1]+.02 and abs(C[0,0])<.055 and np.median(RD[(np.abs(RD[:,0]-C[0,0])<.012)&(RD[:,2]>oc[2]-.05),1])-C[0,1]>.0065 and abs(C[0,0])<.04: storta=True   # radice isolata in mezzo alla fronte
            if m['riccio']: storta=False
            if fascia_ is not None and fascia_.query(C)[0].min()<.0075: storta=True
            if storta: via.append(z.ravel())
        if via: q=np.zeros(K,bool); q[np.concatenate(via)]=True; G0=~q[F[:,0]]; S=[t for t in S if not q[t[0][0,0]]]; lun=np.array([np.linalg.norm(np.diff(C,axis=0),axis=1).sum() for _,C,_ in S]); print('  ciocche storte tolte',len(via))
    fascia=fascia_ if S else None
    baffi=lambda C:C[0,2]>oc[2]-.01 and C[0,1]<oc[1]-.02 or C[0,2]>oc[2]-.005 and abs(C[0,1]-oc[1])<.03
    for (z,C,sd),ln in zip(S,lun if S else []):
        q=m['copie']*(.6 if baffi(C) else 1); q=int(q)+(rs.rand()<q%1); w0=np.linalg.norm(sd,axis=1).max(); s1=norma(sd)
        for _ in range(q):
            k=len(C); t=np.linspace(0,1,k)[:,None]; C2=C+s1*(rs.normal(0,.75)*w0)+norma(np.gradient(C,axis=0))*rs.normal(0,.12)*ln; C2=C2[0]+(C2-C2[0])*rs.uniform(.72,1.06); C2=C2+s1*(rs.normal(0,.10)*ln*t**1.5)+s1*np.sin(t*rs.uniform(3,6)+rs.uniform(0,6))*.0012*t*(1+3*m['riccio'])
            nastro(C2,s1,w0*m['largo']*rs.uniform(.6,1.15),rs.choice([4,4,5,5,5,6]),np.asarray(A['_CLOTH'][z[:,0],0]),A['JOINTS_0'][z[0,0]],A['WEIGHTS_0'][z[0,0]],rs.uniform(.0004,.0026))
    # ---- baffi modellati come massa: sopra ci crescono i peli
    if m.get('baffi') and S:
        for q in np.unique(c[W>.4]):
            z=(c==q)&(bA['_CLOTH'][:,1]==0)&(P[:,2]>oc[2]-.01)&(P[:,1]<oc[1]-.045)&(np.abs(P[:,0])<.05)
            if z.sum()<300 or z.sum()!=(c==q).sum(): continue
            fb=bF[c[bF[:,0]]==q]; ar=np.linalg.norm(np.cross(P[fb[:,1]]-P[fb[:,0]],P[fb[:,2]]-P[fb[:,0]]),axis=1); mz=P[z].mean(0); l=np.sign(mz[0])
            for f in fb[rs.choice(len(fb),m['baffi'],p=ar/ar.sum())]:
                w=rs.dirichlet([1,1,1]); p=(P[f]*w[:,None]).sum(0); nq=norma((NN[f]*w[:,None]).sum(0)); nq*=np.sign(nq@(p-(mz-[0,0,.02]))) or 1.; k=4; t=np.linspace(0,1,k)[:,None]; v=norma(np.array([l*rs.uniform(.25,1.),-rs.uniform(.5,1.),.15])); v=norma(v-nq*(v@nq)*.8); C=p-nq*.0004+v*rs.uniform(.007,.014)*t+nq*.0016*t; sd=norma(np.cross(v,nq))
                nastro(C,np.repeat(sd[None],k,0),rs.uniform(.0020,.0040),rs.choice([5,6,7]),np.zeros(k,np.uint8)+20,np.array([hd,0,0,0],A['JOINTS_0'].dtype),np.array([255,0,0,0],np.uint8),0.)
    # ---- attaccatura
    if cap is not None and S:
        kf=bF[c[bF[:,0]]==cap]; e=np.sort(np.concatenate([u[kf[:,[0,1]]],u[kf[:,[1,2]]],u[kf[:,[2,0]]]]),axis=1); q,k=np.unique(e,axis=0,return_counts=True); q=q[k==1]; first=np.zeros(u.max()+1,int); first[u[::-1]]=np.arange(len(u))[::-1]; a,d=P[first[q[:,0]]],P[first[q[:,1]]]; ln=np.linalg.norm(a-d,axis=1); PT=cKDTree(P[isp]); near=PT.query((a+d)/2)[0]<.006; a,d,ln=a[near],d[near],ln[near]
        x=np.linspace(0,1,6)[:,None,None]; OR=(a*(1-x)+d*x).reshape(-1,3); OT=cKDTree(OR); kv=np.nonzero(c==cap)[0]
        # il bordo della calotta si adagia sulla pelle, con le stesse normali: niente scalino da parrucca
        do=OT.query(P[kv])[0]; di,i=PT.query(P[kv],k=4); wi=1/(di+.0005); wi/=wi.sum(1)[:,None]; pp=(P[isp][i]*wi[...,None]).sum(1); pn=norma((NN[isp][i]*wi[...,None]).sum(1)); al=((P[kv]-pp)*pn).sum(1); t=(1-ss(.0015,.0085,do))*(di[:,0]<.008); P[kv]+=pn*(np.minimum(al,.0004)-al)[:,None]*t[:,None]; NN[kv]=norma(NN[kv]*(1-t)[:,None]+pn*t[:,None])
        n8=bA['NORMAL'].copy(); n8[kv,:3]=np.round(NN[kv]*127); n8=np.pad(n8,((0,0),(0,4-n8.shape[1]))).astype(np.int8); b['attributes']['NORMAL']=len(g['accessors']); g['accessors'].append(dict(bufferView=vista(g,B,n8.tobytes()),componentType=5120,count=len(P),type='VEC3',normalized=True)); g['bufferViews'][-1]['byteStride']=4
        q=P.astype(np.float32); b['attributes']['POSITION']=len(g['accessors']); g['accessors'].append(dict(bufferView=vista(g,B,q.tobytes()),componentType=5126,count=len(P),type='VEC3',min=q.min(0).tolist(),max=q.max(0).tolist())); KT=cKDTree(P[kv]); print('  bordo',round(ln.sum(),3),'m')
        def verso(p,k=12): di,i=FT.query(p,k=k); w=1/(di+.004)**2; return norma((FD[i]*w[...,None]).sum(1))
        i=rs.choice(len(a),m['peli'],p=ln/ln.sum()); r=rs.rand(len(i),1); R=a[i]*(1-r)+d[i]*r; v=verso(R); nm=NN[isp][PT.query(R)[1]]; fuori=np.cross(norma(d[i]-a[i]),nm); kc=P[kv][KT.query(R,k=30)[1]].mean(1); fuori=norma(fuori*np.sign(((R-kc)*fuori).sum(1))[:,None]); R=R+fuori*(np.abs(rs.normal(0,1,(len(i),1)))*.0034-.0012)
        for p,f_,nq in zip(R,v,nm):
            L_=rs.uniform(.008,.019)*(1 if n!='ivo' else .7); k=4; f_=norma(f_+rs.normal(0,.22,3)); t=np.linspace(0,1,k)[:,None]; C=p+f_*L_*t+nq*(.0003+.0030*t*(1-.6*t)); nastro(C,np.repeat(norma(np.cross(f_,nq))[None],k,0),rs.uniform(.0024,.0052),7 if rs.rand()<.6 else 6,np.round(np.linspace(0,30,k)).astype(np.uint8),np.array([hd,0,0,0],A['JOINTS_0'].dtype),np.array([255,0,0,0],np.uint8),.0002)
        # ---- colore: dal bordo in dentro la calotta parte dalla pelle, fuori la pelle si scurisce di radici
        T=immagine(g,B,0).convert('RGB'); Z=np.asarray(T,np.float32).copy(); X=T.width; uv=bA['TEXCOORD_0']/65535; near=OT.query(P)[0]; pv=np.nonzero(isp)[0]; visto=pv[(near[pv]>.0035)&(KT.query(P[pv])[0]>.004)]; pc=Z[np.clip((uv[visto,1]*X).astype(int),0,X-1),np.clip((uv[visto,0]*X).astype(int),0,X-1)]; ok=pc.sum(1)>120; visto,pc=visto[ok],pc[ok]; VT=cKDTree(P[visto]); med=np.median(Z[np.clip((uv[kv,1]*X).astype(int),0,X-1),np.clip((uv[kv,0]*X).astype(int),0,X-1)],0); bd=m['bordo']/1000
        for chi in(cap,pelle):
            f=bF[c[bF[:,0]]==chi]; f=f[(near[f].min(1)<bd*1.3)|(chi==cap)]; y,x,k,bc=uv_tri(uv,f,X); w=np.stack([1-bc.sum(1),bc[:,0],bc[:,1]],1); p=(P[f[k]]*w[...,None]).sum(1); dd=OT.query(p)[0]; v=verso(p,6); nq=norma((NN[f[k]]*w[...,None]).sum(1)); lt=np.cross(nq,v); q=np.stack([(p*lt).sum(1)*1500,(p*v).sum(1)*130],1); g1=grana(q,1); g2=grana(q*np.array([.42,.6])+7,2); st=.6*g1+.4*g2
            if chi==cap:
                a_=.42+.58*ss(-.05,1.,dd/bd+(st-.5)*1.1); di,i=VT.query(p,k=10); wi=1/(di+.003)**2; pe=(pc[i]*wi[...,None]).sum(1)/wi.sum(1)[:,None]; pe=pe*(1-.55*ss(.35,.8,st))[:,None]+med*(.55*ss(.35,.8,st))[:,None]*.9; col=Z[y,x]*(.74+.52*st)[:,None]; Z[y,x]=pe*(1-a_[:,None])+col*a_[:,None]
            else: a_=.60*np.exp(-(dd/(bd*.55))**2)*(.45+.55*ss(.30,.75,st))*(dd<bd*1.3); Z[y,x]=Z[y,x]*(1-a_[:,None])+med*.9*a_[:,None]
        rimetti(g,B,0,Image.fromarray(np.clip(Z,0,255).astype(np.uint8)),88)
        # l'ombra di contatto cotta disegnava una riga scura lungo tutta l'attaccatura
        O=np.asarray(immagine(g,B,2).convert('RGB'),np.float32).copy(); f=bF[np.isin(c[bF[:,0]],(cap,pelle))]; f=f[near[f].min(1)<bd*1.5]; y,x,k,bc=uv_tri(uv,f,len(O)); w=np.stack([1-bc.sum(1),bc[:,0],bc[:,1]],1); dd=OT.query((P[f[k]]*w[...,None]).sum(1))[0]; q=1-ss(.35,1.5,dd/bd); v=O[y,x,0]; O[y,x,0]=v+(np.maximum(v,205)-v)*q; rimetti(g,B,2,Image.fromarray(np.clip(O,0,255).astype(np.uint8)),92)
    rimetti(g,B,3,foglio(im,m['riccio']),90)
    def metti(a,ct,ty,norm=False,mm=False):
        d=dict(bufferView=vista(g,B,a.tobytes()),componentType=ct,count=len(a) if a.ndim>1 else a.size,type=ty)
        if norm: d['normalized']=True
        if mm: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
        g['accessors'].append(d); return len(g['accessors'])-1
    j=lambda a,L:np.concatenate([a]+L); n0=A['NORMAL']; nw=np.zeros((off,4),np.int8); 
    if off: nw[:,:3]=np.round(np.concatenate(Nn)*127)
    h['attributes']=dict(POSITION=metti(j(A['POSITION'],V).astype(np.float32),5126,'VEC3',mm=True),NORMAL=metti(np.concatenate([np.pad(n0,((0,0),(0,4-n0.shape[1]))),nw]).astype(np.int8)[:,:3].copy(),5120,'VEC3',True),TEXCOORD_0=metti(np.round(j(U2,Uv)*65535).astype(np.uint16),5123,'VEC2',True),JOINTS_0=metti(j(A['JOINTS_0'],Jn).astype(np.uint8),5121,'VEC4'),WEIGHTS_0=metti(j(A['WEIGHTS_0'],Wg).astype(np.uint8),5121,'VEC4',True),_CLOTH=metti(j(A['_CLOTH'],Cl).astype(np.uint8),5121,'VEC4',True))
    # accessori da 3 byte: passo di 4
    ac=g['accessors'][h['attributes']['NORMAL']]; a=np.concatenate([np.pad(n0,((0,0),(0,4-n0.shape[1]))),nw]).astype(np.int8); ac['bufferView']=vista(g,B,a.tobytes()); g['bufferViews'][-1]['byteStride']=4
    G=np.concatenate([F[G0]]+[f+K for f in Fn]); h['indices']=metti(G.astype(np.uint32).reshape(-1),5125,'SCALAR'); g['asset'].setdefault('extras',{})['teste']=1; g['buffers'][0]['byteLength']=len(B)
    while len(B)%4: B.append(0)
    g['buffers'][0]['byteLength']=len(B); js=json.dumps(g,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); open(HI+n+'.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x004E4942)+bytes(B)); print('  capelli',len(F),'->',len(G),'triangoli')
if __name__=='__main__':
    for n in sys.argv[1:]: fai(n)
