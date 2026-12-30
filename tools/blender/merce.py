"""Merce degli scaffali: file di prodotti larghe 1,25 m, profonde 42 cm, in due versioni (f_nome da vicino, f_nome_l da lontano).
Origine sul bordo anteriore del ripiano, al centro; la merce va verso -Z. Occlusione cotta con ripiano sopra e schienale: e' l'ombra tra i prodotti
a farli sembrare appoggiati. Le etichette stanno in src/etichette.js, le posizioni in src/etichette.json."""
import re
from modulo import *
RAD=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'src'); ET=json.load(open(f'{RAD}/etichette.json'))
COL={m[0]:m[1:] for m in re.findall(r"(\w+): \['[^']*', '[^']*', '(#\w{6})', '(#\w{6})', '(#\w{3,6})'",open(f'{RAD}/etichette.js').read())}
def re_(n,u,v): x,y,w,h=ET[n]; return [(x+.8+(w-1.6)*u)/2048,(y+.8+(h-1.6)*v)/2048]     # v scende
class Q:
    """Raccoglie facce con la loro etichetta e la tinta."""
    def __init__(s): s.L={}
    def add(s,m,t='#ffffff'): s.L.setdefault(t,[]).append(m)
    def metti(s,A,mat='prodotti',**k):
        for t,L in s.L.items(): A(L,mat,t,us=0,**k)
def faccia(P,n=None,uv=((0,0),(1,0),(1,1),(0,1)),ang=30):                         # quattro punti: alto sinistra, alto destra, basso destra, basso sinistra visti da fuori
    U=[re_(n or 'bianco',*q) for q in uv]; return Me(P,[[0,2,1],[0,3,2]],None,[[U[0],U[2],U[1]],[U[0],U[3],U[2]]],ang)
def griglia_uv(P,nu,nv,n,uv=(0,0,1,1),ang=60,fuori=None):                          # rete nu x nv, righe dall'alto; rivolta verso l'esterno rispetto a `fuori`
    t=[];U=[]; g=lambda i,j:re_(n or 'bianco',uv[0]+(uv[2]-uv[0])*i/(nu-1),uv[1]+(uv[3]-uv[1])*j/(nv-1))
    for j in range(nv-1):
        for i in range(nu-1): a=j*nu+i; b=a+1;c=a+nu+1;d=a+nu; t+=[[a,c,b],[a,d,c]]; q=g(i,j),g(i+1,j),g(i+1,j+1),g(i,j+1); U+=[[q[0],q[2],q[1]],[q[0],q[3],q[2]]]
    m=Me(P,t,None,U,ang); k=m.norm(); c=m.v[m.t].mean(1); f=V3(0,0,-1) if fuori is None else V3(*fuori)
    if (k*(c-f)).sum()<0: m=Me(m.v,m.t[:,[0,2,1]],None,m.uv[:,[0,2,1]],ang)
    ok=np.linalg.norm(m.norm(),axis=1)>1e-10; return Me(m.v,m.t[ok],None,m.uv[ok],ang)
def scura(c,k): return '#%02x%02x%02x'%tuple(int(min(255,int(c[i:i+2],16)*k)) for i in(1,3,5))
def posa(L,p,ry,rz=0,rx=0): return [(m.mv((0,0,0),(rx,0,rz)).mv(p,(0,ry,0)),t) for m,t in L]
# ---- forme: ognuna restituisce [(maglia, tinta)], base a y=0, fronte +Z, centro in x e z
def conf(n,w,h,d,l,g):
    x,z=w/2,d/2; a,b=COL[n][0],COL[n][1]; s=0 if l else min(.0022,d*.05); b_=.0 if l else g.uniform(.001,.004); lt=n+'_l' if n+'_l' in ET else None; o=[]
    if l: o.append((faccia([(-x,h,z),(x,h,z),(x,0,z),(-x,0,z)],n),'#ffffff'))
    else: P=[((-x+s)+(w-2*s)*i/3,h*(1-j/3),z+b_*(1 if i in(1,2) else 0)*(1 if j in(1,2) else .3)) for j in range(4) for i in range(4)]; o.append((griglia_uv(P,4,4,n),'#ffffff'))
    for q in(-1,1):
        P=[(q*x,h,z-s),(q*x,h,-z),(q*x,0,-z),(q*x,0,z-s)]; P=P if q>0 else [P[1],P[0],P[3],P[2]]; o.append((faccia(P,lt),'#ffffff' if lt else b))
        if s: P=[(q*(x-s),h,z),(q*x,h,z-s),(q*x,0,z-s),(q*(x-s),0,z)]; P=P if q>0 else [P[1],P[0],P[3],P[2]]; o.append((faccia(P),scura(a,1.12)))
    if l: o.append((faccia([(-x,h,-z),(x,h,-z),(x,h,z),(-x,h,z)]),scura(b,1.05)))
    else: k=z*.10; o+=[(faccia([(-x,h,-z),(x,h,-z),(x,h+.0012,k),(-x,h+.0012,k)]),scura(b,1.0)),(faccia([(-x,h+.0004,k),(x,h+.0004,k),(x,h,z),(-x,h,z)]),scura(b,1.12))]
    return o
SCOPERTO=[False]
def giro(pr,n,c0,c1,et=None,tin='#ffffff',cu=.735,liscio=60):                     # tornio aperto dietro: profilo dall'alto in basso; et = etichetta
    ar=95.; m=[]
    for q in range(2 if SCOPERTO[0] else 1):                                       # esposto di fianco: si chiude anche il mezzo giro dietro
        k,lo,hi=(n,-ar,ar) if not q else (max(4,n//2+1),ar,360-ar); u=(cu-ar/360,cu+ar/360) if not q else (cu+ar/360-1,cu-ar/360); P=[(r*math.sin(a),y,r*math.cos(a)) for r,y in pr for a in np.radians(np.linspace(lo,hi,k))]
        m.append(griglia_uv(P,k,len(pr),et,(u[0],0,u[1],1) if et else (.2,.2,.8,.8),liscio,(0,np.mean([y for _,y in pr]),-.002 if not q else .002)))
    return un(m) if len(m)>1 else m[0],tin
def lattina(n,r,h,_,l,g):
    M='#c9ccca'; N=(8 if SCOPERTO[0] else 4) if l else 10; cu=.735+(0 if g.rand()<.7 else g.uniform(-.2,.2))
    if l: return [giro([(r,h),(r,0)],N,0,0,n,cu=cu),(griglia_uv([(0,h,0)]*N+[(r*math.sin(a),h,r*math.cos(a)) for a in np.radians(np.linspace(-95,95,N))],N,2,None,fuori=(0,h-1,0)),scura(M,.8))]
    k=h*.05; e=[(r*.985,h*.93)]+[(r*(.985 if i%2 else 1.0),h*(.93-.86*i/6)) for i in(1,3,5)]+[(r*.985,h*.07)] if h>.07 else [(r*.99,h*.90),(r*.99,h*.10)]
    return [giro(e,N,0,0,n,cu=cu),giro([(0,h-.004),(r*.88,h-.004),(r*.93,h),(r*1.02,h),(r*1.02,h-.003),(r*.985,h*.93)],N,0,0,None,M),giro([(r*.985,h*.07),(r*1.02,.003),(r*.98,0)],N,0,0,None,M)]
def vaso(n,r,h,_,l,g):
    dentro={'marmellata':'#7a1420','miele':'#c9791a','olive':'#6b7a2c','sottaceti':'#a89a4a','crema':'#4a2410','yogurt':'#eef0f0','yogurt2':'#f0d4da','lievito':'#e8e0d0'}.get(n,'#a8a090'); tap=COL[n][1]; N=(8 if SCOPERTO[0] else 4) if l else 11
    if l: return [giro([(r*.98,h*.70),(r*.98,h*.12)],N,0,0,n),giro([(0,h),(r*.86,h),(r*.86,h*.86),(r*.98,h*.70)],N,0,0,None,tap),giro([(r*.98,h*.12),(r*.9,0)],N,0,0,None,dentro)]
    return [giro([(r*1.004,h*.70),(r*1.004,h*.14)],N,0,0,n),giro([(r*.80,h*.84),(r*.93,h*.79),(r,h*.72),(r,h*.70)],N,0,0,None,dentro),giro([(r,h*.14),(r,h*.05),(r*.9,0)],N,0,0,None,dentro),giro([(0,h*.985),(r*.70,h*.985),(r*.80,h),(r*.87,h*.985),(r*.87,h*.86),(r*.84,h*.845)],N,0,0,None,tap,liscio=40)]
VETRO=dict(olio=('#5d6420','#2a2f14'),aceto=('#4a1626','#1a1210'),vino=('#1f2a1a','#6a1220'),birra=('#5a3010','#c9a24a'),passata=('#a8261a','#c9b06a'),cola=('#24100a','#b81c1c'),aranciata=('#e8841c','#e86a10'),acqua=('#a9d2e2','#1c5a9a'),succo=('#e8841c','#2c6a2c'))
def bott(n,r,h,_,l,g):
    v,tap=VETRO[n]; N=(8 if SCOPERTO[0] else 4) if l else 14; F=dict(vino=[(1,.62),(.94,.67),(.62,.74),(.42,.80),(.38,.93)],birra=[(1,.58),(.92,.64),(.55,.74),(.40,.80),(.38,.94)],olio=[(1,.66),(.92,.71),(.50,.80),(.36,.86),(.36,.92)],aceto=[(1,.66),(.92,.71),(.50,.80),(.36,.86),(.36,.92)],passata=[(1,.62),(.96,.68),(.66,.80),(.58,.86),(.58,.92)]).get(n,[(1,.62),(.98,.68),(.74,.80),(.44,.89),(.40,.93)]); e0,e1=(.56,.18) if n not in('cola','aranciata','acqua') else (.60,.34)
    if l: return [giro([(r,h*e0),(r,h*e1)],N,0,0,n),giro([(r*.38,h*.92),(r*F[2][0],h*F[2][1]),(r,h*e0)],N,0,0,None,v),giro([(r,h*e1),(r*.94,0)],N,0,0,None,v),giro([(0,h),(r*.42,h*.995),(r*.42,h*.91)],3,0,0,None,tap)]
    o=[giro([(r*1.004,h*e0),(r*1.004,h*e1)],N,0,0,n),giro([(r*q,h*y) for q,y in F[::-1]]+[(r,h*e0)],N,0,0,None,v),giro([(0,h),(r*.40,h*.998),(r*.44,h*.985),(r*.44,h*.93),(r*.40,h*.925)],N,0,0,None,tap,liscio=35)]
    o.append(giro([(r,h*e1),(r*.96,h*.27),(r,h*.23),(r*.95,h*.18),(r,h*.13),(r*.97,h*.04),(r*.80,0)] if n in('cola','aranciata','acqua') else [(r,h*e1),(r,h*.03),(r*.93,0)],N,0,0,None,v)); return o
def flac(n,w,h,d,l,g):                                                             # flacone ovale col tappo; piu' largo di 12 cm porta il manico
    a,b=COL[n][0],COL[n][1]; tap={'candeggina':'#1c4f9a','ammorbidente':'#e8eef6','sgrassatore':'#c4261c','shampoo':'#e9d9f0','piatti':'#f2f2ec','maionese':'#2c5a94','ketchup':'#f0ece0'}.get(n,b); N=(8 if SCOPERTO[0] else 4) if l else 13; k=d/w; r=w/2; corpo=scura(a,.96)
    def ov(L): return [(Me(m.v*V3(1,1,k),m.t,m.e,m.uv,m.ang),t) for m,t in L]
    if l: return ov([giro([(r,h*.64),(r,h*.16)],N,0,0,n),giro([(r*.30,h*.88),(r*.8,h*.76),(r,h*.64)],N,0,0,None,corpo),giro([(r,h*.16),(r*.92,0)],N,0,0,None,corpo),giro([(0,h),(r*.32,h),(r*.32,h*.87)],3,0,0,None,tap)])
    o=ov([giro([(r*1.004,h*.62),(r*1.01,h*.40),(r*1.004,h*.16)],N,0,0,n),giro([(r*.28,h*.86),(r*.36,h*.84),(r*.72,h*.785),(r*.94,h*.72),(r,h*.62)],N,0,0,None,corpo),giro([(r,h*.16),(r*.99,h*.04),(r*.90,0)],N,0,0,None,corpo)])
    if n=='sgrassatore': o+=[(giro([(0,h*.94),(r*.34,h*.93),(r*.34,h*.86)],8,0,0,None,tap)[0],tap),(prodotto_sca(.030,h*.10,.085,(0,h*.965,.012)),tap),(prodotto_sca(.012,h*.13,.010,(0,h*.86,.040),(18,0,0)),tap)]
    else: o+=ov([giro([(0,h),(r*.27,h*.998),(r*.31,h*.985),(r*.33,h*.87),(r*.28,h*.86)],N,0,0,None,tap,liscio=35)])
    if w>.12: o+=[(prodotto_tubo([(r*.55,h*.82,0),(r*.98,h*.80,0),(r*1.05,h*.62,0),(r*.98,h*.46,0)],.011,6),corpo)]
    return o
def prodotto_sca(w,h,d,c,r=(0,0,0)): m=sca(w,h,d,c,.0015,r); m.uv=np.tile(np.array(re_('bianco',.5,.5)),(len(m.t),3,1)); return m
def prodotto_tubo(P,r,n): m=fil(P,r,n); m.uv=np.tile(np.array(re_('bianco',.5,.5)),(len(m.t),3,1)); return m
def busta(n,w,h,d,l,g):
    a,b=COL[n][0],COL[n][1]; nu,nv=(3,4) if l else (7,9); f=g.uniform(0,6,6); P=[]; R_=[]
    for j in range(nv):
        v=j/(nv-1); s=math.sin(math.pi*min(1,max(0,(v-.06)/.94)))**.55 if v>.06 else 0; s=s if v<.985 else .30
        for i in range(nu): u=2*i/(nu-1)-1; q=(1-abs(u)**2.4)**.6; pie=0 if l else .10*math.sin(u*7+f[0]+v*3)*math.sin(v*9+f[1])*s; x=u*w/2*(1-.05*s*(abs(u)>.9)); P.append((x,h*(1-v),d/2*(q*s*(1+pie))+.002)); R_.append((x,h*(1-v),-d/2*(q*s)-.0))
    o=[(griglia_uv(P,nu,nv,n),'#ffffff')]
    if not l: o.append((griglia_uv(R_,nu,nv,None,fuori=(0,h/2,1)),scura(b,.9)))
    return o
def pacco(n,w,h,d,l,g):                                                            # rotoli nel cellophane: fronte bombato a rotoli
    a,b=COL[n][0],COL[n][1]; nu,nv=(2,2) if l else (13,9); P=[]; f=g.uniform(0,6,4)
    for j in range(nv):
        for i in range(nu): u,v=i/(nu-1),j/(nv-1); k=0 if l else .016*abs(math.sin(u*3*math.pi))**.5-.010+.006*math.sin(v*14+f[0]+u*5); e=min(u,1-u,v,1-v)*6; P.append(((u-.5)*w,h*(1-v),d/2-.012*(1-min(1,e))*(not l)+k*min(1,e)))
    o=[(griglia_uv(P,nu,nv,n),'#ffffff')]; x,z=w/2,d/2-(0 if l else .022); H=h
    for q in(-1,1): P=[(q*x,H,z),(q*x,H,-z),(q*x,0,-z),(q*x,0,z)]; o.append((faccia(P if q>0 else [P[1],P[0],P[3],P[2]]),scura(a,.95)))
    o.append((faccia([(-x,H,-z),(x,H,-z),(x,H,z),(-x,H,z)]),scura(a,1.0))); return o
def fardello(n,w,h,d,l,g):
    o=[]; r=w/6
    for i in range(3):
        for k in range(1 if l else 2): o+=[(m.mv(((i-1)*2*r,0,(d/2-r) if k==0 else -(d/2-r))),t) for m,t in bott('acqua',r*.98,h,0,l or k,g)]
    o.append((griglia_uv([((u-.5)*w,h*(.60-.56*v),d/2+.004+(.006*math.sin(u*9.4) if not l else 0)) for v in np.linspace(0,1,2) for u in np.linspace(0,1,2 if l else 13)],2 if l else 13,2,'fardello',(0,.05,1,.62)),'#ffffff')); return o
def tetra(n,w,h,d,l,g):
    o=conf(n,w,h,d,l,g)
    if not l: o.append((giro([(0,.016),(.012,.016),(.014,.012),(.014,0)],7,0,0,None,COL[n][2])[0].mv((w*.12,h,d*.12)),COL[n][2] if len(COL[n][2])==7 else '#ffffff'))
    return o
FORME=dict(conf=conf,lattina=lattina,vaso=vaso,bott=bott,flac=flac,busta=busta,pacco=pacco,fardello=fardello,tetra=tetra)
LARGO=dict(lattina=lambda w:2*w,vaso=lambda w:2*w,bott=lambda w:2*w)
# (forma, etichetta, larghezza o raggio, altezza, profondita', pila massima)
FILE=dict(
 pasta=[('busta','penne',.165,.25,.075,1),('busta','fusilli',.165,.25,.08,1)], riso=[('conf','riso',.12,.17,.065,2),('conf','lasagne',.165,.235,.055,1)], farina=[('conf','farina',.115,.175,.075,2),('conf','zucchero',.115,.165,.075,2),('conf','sale',.105,.15,.07,2)],
 pelati=[('lattina','pelati',.038,.112,0,3),('lattina','fagioli',.038,.112,0,3),('lattina','ceci',.038,.112,0,2)], mais=[('lattina','mais',.036,.078,0,4),('lattina','piselli',.038,.112,0,3),('lattina','ananas',.044,.115,0,2)], tonno=[('lattina','tonno',.043,.050,0,4),('lattina','minestrone',.038,.112,0,3)], passata=[('bott','passata',.036,.245,0,1),('vaso','olive',.036,.12,0,2),('vaso','sottaceti',.040,.135,0,2)],
 frollini=[('busta','frollini',.185,.28,.09,1),('busta','gocciole',.185,.28,.09,1)], crackers=[('conf','crackers',.155,.225,.075,1),('conf','fette',.165,.235,.085,1),('conf','merendine',.175,.24,.10,1)], patatine=[('busta','patatine',.21,.31,.11,1),('busta','caramelle',.17,.24,.07,1)], grissini=[('conf','grissini',.15,.24,.055,1),('conf','dado',.095,.10,.05,3)],
 candeggina=[('flac','candeggina',.125,.31,.085,1),('flac','ammorbidente',.135,.29,.09,1)], detersivo=[('conf','detersivo',.195,.29,.11,1),('flac','sgrassatore',.095,.285,.06,1),('flac','piatti',.085,.235,.055,1)], carta=[('pacco','carta',.38,.34,.26,1),('pacco','pannolini',.34,.31,.24,1)], igiene=[('flac','shampoo',.075,.21,.05,1),('lattina','deodorante',.024,.165,0,1),('lattina','lacca',.028,.235,0,1)], lavatrice=[('pacco','lavatrice',.27,.30,.18,1),('flac','ammorbidente',.135,.29,.09,1)],
 cereali=[('conf','cereali',.20,.305,.075,1),('conf','cacao',.115,.19,.07,1)], caffe=[('conf','caffe',.10,.155,.065,2),('conf','te',.115,.145,.065,2),('conf','camomilla',.115,.145,.065,2)], marmellata=[('vaso','marmellata',.037,.115,0,2),('vaso','miele',.037,.12,0,2),('vaso','crema',.042,.135,0,2)],
 olio=[('bott','olio',.038,.305,0,1),('bott','aceto',.036,.28,0,1)], vino=[('bott','vino',.038,.315,0,1),('bott','birra',.032,.235,0,1)], cola=[('bott','cola',.046,.325,0,1),('bott','aranciata',.046,.325,0,1)], acqua=[('fardello','acqua',.27,.325,.18,1)], latte=[('tetra','latte',.092,.20,.075,1),('tetra','latte_s',.092,.20,.075,1),('tetra','panna',.07,.11,.05,2)], salse=[('flac','ketchup',.066,.19,.05,1),('flac','maionese',.066,.18,.05,1),('vaso','crema',.042,.135,0,2)], animali=[('busta','crocchette',.25,.33,.12,1),('lattina','gatto',.038,.085,0,3),('conf','lettiera',.19,.28,.12,1)],
 yogurt=[('vaso','yogurt',.038,.080,0,3),('vaso','yogurt2',.038,.080,0,3)], burro=[('conf','burro',.115,.075,.07,4),('conf','ricotta',.12,.085,.09,3),('conf','mozzarella',.13,.11,.05,2)], formaggi=[('conf','grana',.13,.10,.06,2),('conf','stracchino',.13,.09,.08,3),('conf','sottilette',.13,.13,.05,2)], salumi=[('conf','prosciutto',.15,.19,.018,1),('conf','mortadella',.15,.19,.018,1),('conf','salame',.15,.19,.018,1)], uova=[('conf','uova',.16,.075,.12,4),('conf','wurstel',.14,.10,.04,2)], succo=[('tetra','succo',.092,.235,.075,1),('bott','aranciata',.046,.27,0,1)],
)
def disponi(nome,seed,vuoto=.10,resa=1.):
    """Decide una volta sola dove sta ogni prodotto: le due versioni devono coincidere."""
    g=np.random.RandomState(seed); L=[]; x=-.605; T=FILE[nome]; k=g.randint(len(T))
    while x<.60:
        fo,n,w,h,d,pila=T[k%len(T)]; k+=1; W=LARGO.get(fo,lambda q:q)(w)*1.035; dz=2*w if fo in LARGO else d; m=max(1,int(round(g.uniform(.24,.46)/W))); buco=g.rand()<vuoto
        for i in range(m):
            if x+W>.612: break
            cx=x+W/2; x+=W; pre=max(1,int(.36/max(dz,.03))); giu=g.rand()
            if buco and giu<.75: # presi quasi tutti: resta qualcosa in fondo
                if g.rand()<.4: L.append((fo,n,w,h,d,(cx,0,-.30-g.uniform(0,.06)),g.normal(0,14),0,0,1))
                continue
            if giu<.05*resa: # caduto sul ripiano
                L.append((fo,n,w,h,d,(cx,(w if fo in LARGO else d/2),-.10-h*.5),0,0,90,0) if fo!='pacco' else (fo,n,w,h,d,(cx,0,-.02-dz/2),g.normal(0,7),0,0,0)); continue
            st=max(1,pila-(g.rand()<.35)-(g.rand()<.2)); av=g.uniform(0,.012)
            for q in range(st): L.append((fo,n,w,h,d,(cx+g.normal(0,.0012)*(q+1),q*h,-.014-av-dz/2),g.normal(0,2.2)*(4 if g.rand()<.08 else 1),0,0,2 if q<st-1 else 0))
            if pre>1 and dz<.2 and st*h>.09: L.append((fo,n,w,h,d,(cx,0,-.022-av-dz*1.5),g.normal(0,3),0,0,1))
        x+=g.uniform(.002,.012)
    lar=lambda q:LARGO.get(q[0],lambda w:w)(q[2])/2; D=[q for q in L if q[5][2]>-.25 and not q[8]]                  # chi ha un vuoto accanto si vede di fianco
    libero=lambda q,s:q[0]!='fardello' and not any(o is not q and s*(o[5][0]-q[5][0])>0 and s*(o[5][0]-q[5][0])-lar(o)-lar(q)<.06 for o in D)
    return [(*q,bool(q[8]) or libero(q,1) or libero(q,-1)) for q in L]
def fila(nome,seed,lontano,**k):
    A=Pezzo(True,fit=9,raggi=28,R=.32); o=Q()
    for fo,n,w,h,d,p,ry,rz,rx,dietro,sc in disponi(nome,seed,**k):
        if lontano and dietro==1 and p[2]>-.28: continue
        SCOPERTO[0]=sc and not lontano
        for m,t in FORME[fo](n,w,h,d,lontano or dietro==1,np.random.RandomState(int(abs(p[0])*1e4)%9999+3))[:-2 if dietro==2 and fo=='lattina' and not lontano else None]:
            m=m.mv((0,0,0),(rx,0,rz)) if rx or rz else m; o.add(m.mv(p,(0,ry,0)),t)
    SCOPERTO[0]=False; o.metti(A); A(un([Me([(-.62,.385,0),(.62,.385,0),(.62,.385,-.44),(-.62,.385,-.44)],[[0,1,2],[0,2,3]]),Me([(-.62,0,-.44),(.62,0,-.44),(.62,.4,-.44),(-.62,.4,-.44)],[[0,1,2],[0,2,3]])]),'ombra'); return A
def scarti(lontano):
    """Ripiano svaligiato: due lattine storte, un barattolo coricato, un cartone aperto vuoto."""
    A=Pezzo(True,fit=9,raggi=28,R=.32); o=Q(); g=np.random.RandomState(5)
    for fo,n,w,h,d,p,ry,rx in(('lattina','pelati',.038,.112,0,(-.42,0,-.16),30,0),('lattina','ceci',.038,.112,0,(-.30,.038,-.10),0,90),('conf','riso',.12,.17,.065,(.05,.033,-.12),20,90),('vaso','marmellata',.037,.115,0,(.44,0,-.28),-20,0)):
        SCOPERTO[0]=not lontano
        for m,t in FORME[fo](n,w,h,d,lontano,g): o.add(m.mv((0,0,0),(rx,0,0)).mv(p,(0,ry,0)),t)
    SCOPERTO[0]=False; o.metti(A); return A
def scatole(lontano,seed=3):
    """Ripiano di riserva: cartoni ancora chiusi."""
    A=Pezzo(True,fit=9,raggi=28,R=.32); g=np.random.RandomState(seed); x=-.60
    while x<.45:
        w=g.uniform(.24,.38); h=g.uniform(.18,.33)
        if x+w>.62: break
        A(sca(w-.01,h,.30,(x+w/2,h/2,-.18-g.uniform(0,.05)),0 if lontano else .004,(0,g.normal(0,3),0)),'cartone','#ffffff'); 
        if not lontano: A(st(['eterna_v','codice','fragile','alto'][g.randint(4)],.13,.09,(x+w/2,h*.45,-.006)),'stampe')
        x+=w+g.uniform(.005,.05)
    return A
def sciolto(fo,n,w,h,d):
    """Un prodotto solo, chiuso da ogni lato, con l'origine nel centro: e' quello che cade quando si colpisce lo scaffale."""
    A=Pezzo(False,fit=9); o=Q(); SCOPERTO[0]=True; L=FORME[fo](n,w,h,d,0,np.random.RandomState(7)); SCOPERTO[0]=False
    for m,t in L: o.add(m.mv((0,-h/2,0)),t)
    if fo in('conf','tetra','pacco'):                                             # dietro si ripete la faccia davanti, sotto si chiude
        x,z=w/2,d/2-(.022 if fo=='pacco' else 0); o.add(faccia([(x,h/2,-d/2),(-x,h/2,-d/2),(-x,-h/2,-d/2),(x,-h/2,-d/2)],n),'#ffffff'); o.add(faccia([(-x,-h/2,z),(x,-h/2,z),(x,-h/2,-d/2),(-x,-h/2,-d/2)]),scura(COL[n][1],.8))
    elif fo!='busta':
        r=(w if fo in LARGO else w/2)*.97; c='#8e918f' if fo=='lattina' else VETRO[n][0] if n in VETRO else COL[n][0]; N=12; k=1 if fo in LARGO else d/w
        if fo!='fardello': o.add(griglia_uv([(0,-h/2,0)]*N+[(r*math.sin(a),-h/2,r*k*math.cos(a)) for a in np.linspace(0,2*np.pi,N)],N,2,None,fuori=(0,0,0)),c)
    o.metti(A); return A
def registra(D):
    for f,T in FILE.items():
        for j,(fo,n,w,h,d,_) in enumerate(T): D[f's_{f}_{j}']=(lambda q=(fo,n,w,h,d):sciolto(*q))
    i=100
    for n in FILE:
        for v,(vu,re_a) in enumerate(((.10,1.),(.42,2.4))):                       # a: pieno, b: mezzo saccheggiato
            i+=1
            for l in(0,1): D[f"f_{n}{'ab'[v]}{'_l' if l else ''}"]=(lambda n=n,i=i,l=l,vu=vu,re_a=re_a:fila(n,i,l,vuoto=vu,resa=re_a))
    for l in(0,1): D['f_scarti'+'_l'*l]=(lambda l=l:scarti(l)); D['f_scatole'+'_l'*l]=(lambda l=l:scatole(l))
