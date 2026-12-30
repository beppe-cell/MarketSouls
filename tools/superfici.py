"""Superfici fotografate (CC0) per gli ambienti: scarica, corregge e impacchetta in assets/sup/.
Ogni superficie diventa due immagini: <nome>_c.webp (colore, e rilievo nella trasparenza) e <nome>_n.webp (normale in R e G, ruvidita' in B).
Uso: python tools/superfici.py [nomi...]   Gli originali restano in assets/hi/sup (fuori dal repository)."""
import sys,os,io,zipfile,json,urllib.request,concurrent.futures as cf
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,gaussian_filter1d
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ORIG,OUT=f'{R}/assets/hi/sup',f'{R}/assets/sup'; os.makedirs(ORIG,exist_ok=True); os.makedirs(OUT,exist_ok=True)
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'texture-fetch/1.0'}),timeout=90).read()
def arr(b,size,mode='RGB'): return np.asarray(Image.open(io.BytesIO(b)).convert(mode).resize((size,size),Image.LANCZOS),np.float32)/255
def fonte(id):
    """a:<id ambientCG> oppure p:<id Poly Haven>; restituisce colore, normale (OpenGL), ruvidita'."""
    k,n=id.split(':'); d=f'{ORIG}/{n}'; os.makedirs(d,exist_ok=True); f=[f'{d}/{x}.jpg' for x in 'cnr']
    if not all(map(os.path.exists,f)):
        if k=='a':
            z=zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={n}_1K-JPG.zip')))
            for p,t in zip(f,('_Color.','_NormalGL.','_Roughness.')): open(p,'wb').write(z.read(next(x for x in z.namelist() if t in x)))
        else:
            j=json.loads(get(f'https://api.polyhaven.com/files/{n}'))
            for p,t in zip(f,('Diffuse','nor_gl','Rough')): open(p,'wb').write(get(j[t]['1k']['jpg']['url']))
    return [open(x,'rb').read() for x in f]
lum=lambda c:c@np.array([.2126,.7152,.0722],np.float32)
def grigio(c,k=1.): return c*(1-k)+lum(c)[...,None]*k
def livella(c,m): return np.clip(c*(m/max(1e-3,c.mean())),0,1)
def rumore(n,f,seed,asse=None):
    """Rumore che si ripete senza giunte, banda di frequenza f."""
    r=np.random.RandomState(seed).randn(n,n); s=n/f; x=gaussian_filter(r,s if asse is None else asse,mode='wrap'); x-=x.min(); return (x/x.max()).astype(np.float32)
gr=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def tinta(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)],np.float32)
def semplice(id,size=1024,sat=1.,media=None,tn=None,ruv=1.,nk=1.,k=1.):
    def f():
        a,b,r=fonte(id); c,n,r=arr(a,size),arr(b,size),arr(r,size,'L'); c=grigio(c,1-sat); c=np.clip(c.mean((0,1))+(c-c.mean((0,1)))*k,0,1); c=c if media is None else livella(c,media); c=c if tn is None else np.clip(c*tinta(tn)/max(tinta(tn)),0,1); return c,np.clip((n-.5)*nk+.5,0,1),np.clip(r*ruv,.04,1)
    return f
def verniciato():
    """Vernice neutra graffiata: dal rosso fotografato resta il chiaro, dove il graffio scopre il metallo diventa scuro. Il gioco la tinge."""
    a,b,r=fonte('a:PaintedMetal004'); c,n,r=arr(a,1024),arr(b,1024),arr(r,1024,'L'); s=c[...,0]-c[...,1:].mean(-1); g=gr(.42,.16,s)*(.10+.50*gr(.56,.80,rumore(len(c),4,21)*.6+rumore(len(c),13,22)*.4)); base=.80*(.9+.2*(c[...,0]/c[...,0].mean()-1)); L=np.clip(base*(1-g)+(.22+.35*lum(c))*g,0,1); return np.repeat(L[...,None],3,2),n,np.clip(r*1.35+.12*(1-g),0,1)
def moquette_rossa():
    """Moquette fotografata, col disegno della Direzione (il segno dell'infinito) tessuto dentro."""
    a,b,r=fonte('a:Carpet012'); size=1024; c,n,r=arr(a,size),arr(b,size),arr(r,size,'L'); L=lum(c); L=L/L.mean(); from PIL import ImageDraw; m=Image.new('L',(size*2,size*2),0); d=ImageDraw.Draw(m); t=np.linspace(0,2*np.pi,90); S=size*2/4
    for y in range(-1,5):
        for x in range(-1,5): k=1+np.sin(t)**2; X=(x+.5*(y%2))*S+S/2+.36*S*np.cos(t)/k; Y=y*S+S/2+.5*S*np.sin(t)*np.cos(t)/k; d.line(list(zip(X,Y)),fill=255,width=26)
    m=gaussian_filter(np.asarray(m.resize((size,size),Image.LANCZOS),np.float32)/255,1.2,mode='wrap')*np.clip(L*.8,.3,1); C=tinta('#5e1613')*(1-m[...,None])+tinta('#9a6a34')*m[...,None]; return np.clip(C*L[...,None]**1.2,0,1),n,np.clip(r,0,1)
def pannello():
    """Lamiera preverniciata bianca dei pannelli coibentati: quasi uniforme, pochi graffi, niente ruggine."""
    c,n,ru=verniciato(); g=lum(c); g=(g-g.mean())/max(1e-3,g.std()); m=.80+.030*np.clip(g,-2.6,1.2)+.02*(rumore(len(c),5,3)-.5); return np.clip(m[...,None]*tinta('#f4fafc'),0,1).astype(np.float32),(n-np.array([.5,.5,1],np.float32))*.45+np.array([.5,.5,1],np.float32),np.clip(ru*.9,.05,1)
def cella_pavimento():
    """Pavimento della Cella: cemento bagnato, ghiaccio nelle conche, brina sui bordi. 2 m^2 di foto, composte su 4 m."""
    s=1024; q=lambda id:[np.tile(x,(2,2,1) if x.ndim==3 else (2,2)) for x in (lambda a,b,r:(arr(a,s//2),arr(b,s//2),arr(r,s//2,'L')))(*fonte(id))]; c0,n0,r0=q('p:concrete_floor_02'); c1,n1,r1=q('a:Ice003'); c2,n2,r2=q('a:Snow006')
    h=rumore(s,9,5)*.62+rumore(s,30,6)*.28+rumore(s,90,7)*.10; ice=gr(.54,.60,h); fr=gr(.44,.545,h+.05*(rumore(s,240,8)-.5))*(1-ice); L=lum(c0); C=grigio(c0,.55)*tinta('#c8d6da')*1.02; I=(grigio(c1,.7)*.55+.10)*tinta('#c4dde4'); N=n0*(1-ice[...,None])+((n1-.5)*.35+.5)*ice[...,None]
    e=h-gaussian_filter(h,6,mode='wrap'); gy,gx=np.gradient(gaussian_filter(ice,1.6,mode='wrap')); N=N.copy(); N[...,0]-=gx*3.2; N[...,1]+=gy*3.2; C=C*(1-ice[...,None])+I*ice[...,None]; C=C*(1-.78*fr[...,None])+c2*np.array([.80,.87,.90],np.float32)*.78*fr[...,None]; N=N*(1-.6*fr[...,None])+n2*.6*fr[...,None]
    return np.clip(C,0,1),np.clip(N,0,1),np.clip((r0*.62+.06)*(1-ice)*(1-fr)+ice*(.10+.22*r1)+fr*.86,.05,1)
S=dict(
 piastrelle=semplice('a:Tiles110',sat=.72,media=.52,ruv=1.25), cemento=semplice('p:concrete_floor_02',sat=.6,media=.42,k=.58), moquette2=semplice('a:Carpet012',512,sat=.75,media=.23), moquette=moquette_rossa, cella=cella_pavimento,
 intonaco=semplice('a:PaintedPlaster015',sat=.8,media=.66,tn='#fff3dc',k=.5,nk=.7), lamiera=semplice('a:CorrugatedSteel005',sat=.5,media=.64,tn='#e9ecdf',k=.50,nk=.65), solaio=semplice('a:CorrugatedSteel005',512,sat=.4,media=.62,k=.40,nk=.55), maiolica=semplice('a:Tiles133A',media=.66), legnoscuro=semplice('a:WoodFloor064',sat=.62,media=.43,ruv=.9), pannello=pannello, controsoffitto=semplice('a:OfficeCeiling001',512,media=.62),
 tessuto=semplice('a:Fabric034',512,sat=0,media=.62,k=.6,ruv=1.3), vernice=verniciato, acciaio=semplice('a:Metal009',512,media=.62), zinco=semplice('a:Metal041B',sat=.22,media=.50,k=.45), legno=semplice('a:Wood088',512,sat=.8,media=.46), cartone=semplice('a:Cardboard004',512,sat=.75,media=.50), mandorlata=semplice('a:DiamondPlate008C',512,media=.36), neve=semplice('a:Snow006',512,media=.80), ghiaccio=semplice('a:Ice003',512,sat=.35,media=.70,k=.75), ruggine=semplice('a:Rust009',512,media=.24))
def sporco():
    """Maschere in coordinate mondo, uguali per tutti i materiali: R macchie larghe, G colature dall'alto, B graffi e aloni fini, scritte in un'immagine sola."""
    s=1024; a,_,r=fonte('p:concrete_floor_02'); L=lum(arr(a,s)); L=gaussian_filter(L,2,mode='wrap'); L=(L-L.min())/(L.max()-L.min()); M=np.clip(rumore(s,7,1)*.5+rumore(s,22,2)*.3+(1-L)*.45-.12,0,1); M=(M-M.min())/(M.max()-M.min())
    col=rumore(s,1,3,(150,1.6))*.6+rumore(s,1,4,(70,4.5))*.4; col=gr(.50,.86,(col-col.min())/(col.max()-col.min())); _,_,q=fonte('a:Metal050C'); q=arr(q,s,'L'); q=(q-q.min())/(q.max()-q.min()); return np.stack([M,col,q],-1)
def rilievo(nn):
    """Altezza ricavata dalle normali (Frankot e Chellappa 1988, si ripete senza giunte), senza le onde larghe. Va nella trasparenza del colore: basso = conca, dove si ferma lo sporco e l'acqua; alto = cresta, dove si consuma."""
    x,y=nn[...,0]*2-1,nn[...,1]*2-1; z=np.sqrt(np.clip(1-x*x-y*y,.05,1)); p,q=-x/z,y/z; n=len(x); f=np.fft.fftfreq(n)*2*np.pi; u,v=np.meshgrid(f,f); d=u*u+v*v; d[0,0]=1; H=(-1j*u*np.fft.fft2(p)-1j*v*np.fft.fft2(q))/d; H*=1-np.exp(-d*(n/26)**2); h=np.real(np.fft.ifft2(H)); a,b=np.percentile(h,[1.5,98.5]); h=gaussian_filter(np.clip((h-a)/max(1e-6,b-a),0,1),1,mode='wrap'); return .16+.84*np.round(h*8)/8 # la trasparenza WebP e' senza perdita: otto gradini pesano un quinto, e il filtro della scheda grafica li ricuce
RIL='piastrelle maiolica cemento vernice zinco lamiera intonaco pannello mandorlata legnoscuro ruggine cella'.split()
def salva(n):
    if n=='sporco': Image.fromarray((sporco()*255).astype(np.uint8)).save(f'{OUT}/sporco.webp',quality=82,method=6); return n,os.path.getsize(f'{OUT}/sporco.webp')
    c,nn,r=S[n](); im=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); a,b=f'{OUT}/{n}_c.webp',f'{OUT}/{n}_n.webp'; im(np.dstack([c,rilievo(nn)]) if n in RIL else c).save(a,quality=80,method=6); im(np.stack([nn[...,0],nn[...,1],r],-1)).save(b,quality=84,method=6,use_sharp_yuv=True); return n,os.path.getsize(a),os.path.getsize(b)
if __name__=='__main__':
    L=sys.argv[1:] or list(S)+['sporco']; tot=0
    with cf.ThreadPoolExecutor(4) as ex:
        for q in ex.map(salva,L): print(*q,flush=True); tot+=sum(q[1:])
    print('totale',tot//1024,'KB')
