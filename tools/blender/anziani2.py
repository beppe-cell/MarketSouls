"""Gli altri sei clienti: volantinaio, umarell, anguria, vedova, gattara, assaggiatore.
Stesse stoffe vere della foto dei primi quattro, tinte e tagliate su modelli diversi. Persone consumate, mai mostri: la sagoma li distingue da lontano."""
from boss import *
from scarpe import antinfortunistica,calzini
DERBY=dict(stile='derby',usura=1.6,k=1.03/1.12)
# ---------------------------------------------------------------- stoffe e tagli
def panno(nome,tinta=None,liscia=False):
    """Stoffa dalla foto dei clienti: (vista, panno). Il ritaglio pulito (trama) copre tutto cio' che la foto non mostra."""
    if nome=='lana': sc=Scatto((70,350),215,.00263,[(0,718),(.10,677),(.745,455),(.838,408),(1.26,243),(1.445,172),(1.495,152),(1.55,132)]); c=sc.stoffa(sc.poli([(70,130),(345,130),(345,402),(296,398),(296,420),(140,420),(135,398),(126,374),(70,372)],no=[[(184,146),(204,210),(215,246),(227,210),(247,146)],[(216,366),(202,409),(229,410)],[(80,100),(184,100),(184,146),(80,146)]]),trama=(152,240,206,300),fine=3.,contrast=.56)
    if nome=='velluto': sc=Scatto((70,350),215,.00263,[(0,718),(.10,677),(.745,455),(.838,408),(1.26,243),(1.445,172),(1.495,152),(1.55,132)]); c=sc.stoffa(sc.poli([(137,412),(200,412),(283,412),(283,455),(287,520),(284,672),(230,678),(231,560),(219,470),(204,560),(203,672),(158,678),(143,560)]),3)
    if nome in('tela','maglia'): k=.00262; sc=Scatto((696,1000),826,k,lineare(719,k))
    if nome=='tela': c=sc.stoffa(sc.poli([(800,138),(765,158),(735,185),(722,230),(706,330),(703,395),(704,412),(742,410),(745,440),(739,480),(740,523),(750,535),(791,546),(797,450),(801,400),(809,300),(813,245),(812,215),(803,185),(797,160)],[(852,138),(890,158),(915,180),(935,230),(950,330),(961,380),(962,406),(930,410),(919,396),(916,424),(903,428),(897,444),(877,472),(877,538),(860,546),(855,450),(852,400),(847,300),(842,250),(844,205),(857,165)],no=([[(780,222),(818,222),(812,560),(780,560)]] if liscia else [])+[[(764,177),(798,174),(814,190),(808,198),(764,193)],[(853,160),(893,170),(899,236),(866,240),(846,200),(843,186)]]),trama=(745,240,772,335),fine=2.)
    if nome=='maglia': c=sc.stoffa(sc.poli([(802,184),(846,184),(842,215),(840,250),(846,300),(851,396),(803,396),(811,300),(814,250)]),1,trama=(815,230,842,380))
    if nome=='flanella': k=.00262; sc=Scatto((696,1000),828,k,[(0,719),(.105,676),(.745,478),(.86,400),(1.4,190)]); c=sc.stoffa(sc.poli([(802,402),(852,402),(856,470),(861,549),(890,588),(897,600),(893,672),(842,677),(838,600),(835,520),(828,482),(820,520),(818,600),(812,674),(765,670),(758,600),(761,549),(792,549)]))
    if nome=='calza': k=.00281; sc=Scatto((392,645),521,k,lineare(707,k)); c=sc.stoffa(sc.poli([(479,614),(502,612),(502,672),(480,672)],[(543,612),(563,614),(564,672),(542,672)]),2)
    return sc,(ritinta(c,tinta) if tinta else c)
GP=[(414,216,293),(440,216,292),(470,219,290),(500,221,289),(560,225,287),(600,226,284),(640,228,282),(676,230,280)]      # gamba dei pantaloni di velluto
GF=[(478,828,895),(520,836,897),(560,840,898),(600,842,897),(640,843,896),(674,842,894)]                                 # gamba dei pantaloni di flanella
GC=[(610,541,566),(640,541,566),(672,540,566)]
MAN=dict(lana=([(.0,284,188,19),(.08,292,214,19),(.17,303,250,19.5),(.27,313,292,20),(.36,316,330,19),(.45,315,362,18.5),(.52,312,386,17.5),(.565,310,398,17)],[(.0,148,188,19),(.08,139,214,19),(.17,127,250,20),(.27,107,290,21),(.36,103,322,21),(.45,105,338,20),(.52,107,352,19),(.565,107,361,18)]),
    tela=([(.0,900,190,20),(.08,908,212,20),(.17,917,250,19),(.27,929,300,18),(.40,937,350,19),(.50,944,388,18),(.565,946,406,17)],[(.0,752,190,20),(.08,745,212,20),(.17,735,250,19),(.27,726,300,19),(.40,723,350,19),(.50,723,388,19),(.565,723,406,18)]))
MAN['maglia']=([(s,826+(x-826)*.30,y,w*.45) for s,x,y,w in MAN['tela'][0]],[(s,826-(826-x)*.30,y,w*.45) for s,x,y,w in MAN['tela'][1]])
RM=lambda d=0.:[(0,.058+d),(.08,.060+d),(.17,.057+d),(.27,.056+d),(.40,.053+d),(.50,.050+d),(.565,.045+d)]
apertura=lambda *q:(lambda T:(lambda P:np.interp(P[:,1],T[:,0],T[:,1])))(np.array(sorted(q)))     # (quota, mezza apertura)
def scollo_v(*q,sotto_=None): f=apertura(*q); y=min(a for a,_ in q)-.02; return lambda P:np.where(P[:,1]>y,np.abs(P[:,0])-f(P),.2)
def linea(C,X,Y,Z,zn,x,w=.0016,k=.45): return C*(1-k*ss(w*1.6,w*.6,np.abs(X-x))*(Z>zn))[:,None]
def chiuso_(x=.020,orlo_y=0.,coste=0.,zip_=False,sopra=None):
    """Davanti chiuso: la falda sopra fa uno scalino vero, oppure una cerniera; coste: altezza dell'elastico in fondo."""
    def f(P,N,C,disp,q):
        X,Y,Z,zn=q['X'],q['Y'],q['Z'],q['zn']; fr=(Z>zn)*(q['am']<.3); 
        if sopra is not None: C,disp=sopra(P,N,C,disp,q)
        if zip_: r=ss(.0052,.0040,np.abs(X))*fr; disp=disp-.0014*ss(.014,.006,np.abs(X))*fr+.0010*r*np.sin(Y*1500); C=mixc(C,C*.55,ss(.0075,.0060,np.abs(X))*fr); C=mixc(C,np.tile(lin('#8d8a80'),(len(P),1))*(.75+.35*np.sin(Y*1500))[:,None],r)
        elif x: disp=disp+.0022*ss(-x-.002,-x+.001,X)*ss(x+.10,x,X)*fr; C=linea(C,X,Y,Z,zn,-x,.0014,.5*1)*1.; C=C*(1-.16*ss(.0011,.0004,np.abs(X-x))*fr*(np.sin(Y*900)>-.2))[:,None]
        if coste: e=ss(orlo_y+coste+.002,orlo_y+coste-.003,Y)*(q['am']<.5); a=np.radians(q['th'])*np.sign(X)*40; disp=disp*(1-.7*e)+.0007*np.sin(a)*e-.003*e; C=C*(1-.22*e*(np.sin(a)<-.1)-.3*np.exp(-((Y-orlo_y-coste)/.0016)**2)*(q['am']<.5))[:,None]
        return C,disp
    return f
def bv_di(*G): return BVHTree.FromPolygons(*(lambda V,F:(V,F))(*(lambda A:(sum([a for a,_ in A],[]),[[i+o for i in f] for (a,F_),o in zip(A,np.cumsum([0]+[len(a) for a,_ in A])) for f in F_]))([(pts(g.hi if hasattr(g,'hi') else g).tolist(),[list(f.vertices) for f in (g.hi if hasattr(g,'hi') else g).data.polygons]) for g in G])))
def davanti(bv,x,y,sg=1):
    """Punto e normale del capo visti di fronte (sg=1) o di schiena (-1); fuori sagoma vale il punto piu' vicino."""
    r=bv.ray_cast(Vector((x,y,sg*.6)),Vector((0,0,-sg))); r=r if r[0] is not None else bv.find_nearest(Vector((x,y,sg*.10))); return np.array(r[0]),np.array(r[1])*(1 if r[1][2]*sg>0 else -1)
def fila_bottoni(bv,g,ys,x=0.,col='#2c1c10',r=.0098):
    O=[]
    for y in ys:
        p,n=davanti(bv,x,y); q=ell((0,0,0),(r,r,.0032),lev=3); Q=pts(q); Q[:,2]-=.0012*ss(r*.75,r*.45,np.hypot(Q[:,0],Q[:,1]))*(Q[:,2]>0); u=np.cross((0,1,0),n); u/=np.linalg.norm(u); v=np.cross(n,u); setpts(q,p+Q[:,:1]*u+Q[:,1:2]*v+(Q[:,2:]+.0022)*n); O.append(q)
    p=Piece(join(O),40*len(O),flat(col),.35,w=g.w,bump=None); p.space='A'; return p
def larghezze(h,W,piu=.022):
    """Larghezza del capo per quota: quella disegnata, ma mai meno del corpo che c'e' sotto."""
    return np.array([(y,max(w,(misure(h,y)[0]+piu) if .86<y<1.30 else w)) for y,w in W])
def pancia(h,ys=(.86,.94,1.02,1.10,1.18,1.26),piu=.02): return [(y,float(misure(h,y)[1]+piu)) for y in ys]
def su_a(p): p.space='A'; return p
def carte(bv,g,im,cols,P_,w,h,seed,curl=.10,w_=None):
    """Fogli infilati: P_=(punto, normale, verso)."""
    return su_a(cardset(P_,im,cols,w,h,curl,seed,wf=w_ or g.w,dens=1.2))
def testa(pelle_,seme,sopra='#a9a498',**k):
    """Volto anziano senza foto: lineamenti diversi per ognuno, occhi stanchi e fermi, bocca chiusa."""
    m=dict(**{'lr:ears/ear-scale-incr':.5,'lr:eyes/eye-bag-incr':.75,'mouth/mouth-laugh-lines-in':.5,'mouth/mouth-angles-down':.35,'ex:eye-*-closure':.18,'ex:eyebrows-*-inner-up':.34,'nose/nose-volume-incr':.35},**{}); m.update(k.pop('morph',{})); don=pelle_[2]=='female'
    d=dict(brow=7 if don else 9,browc=sopra,tint=(1.02,.95,.88),red=.45,bags=.85,sallow=.22,lips=(.94,.80,.78),seed=seme,scalp='#8f8a80',moles=9,eyetint=(.86,.84,.80),lash='#54493f',age=.9,weight=.05,muscle=-.35,sex=pelle_[2],race=pelle_[1]); d.update(k)
    L=Look(pelle_,d.pop('eye','grey'),morph=m,**d); eyes_at(L); L.line=(0,.03,0); return L
def corona(L,col,n=300,ln=.030,alto=.064,seme=2,w=.010): ciocche(L,col,n,ln,lambda P:np.minimum(scalp_line(L,P,0,.02,0),L.ey+alto-P[:,1]),lambda p,n_:V3(0,-1,-.55),width=w,seg=4,seed=seme)
def barba_corta(F,L,k=.38,col=None):
    """Ricrescita di due giorni, dipinta nella pelle."""
    h=L.h; b=F[0].color; ny,ch=h.nose[1],h.chin; c=V3(.62,.60,.60) if col is None else lin(col)
    F[0].color=lambda P,N:(lambda C,m:mixc(C,C*c if col is None else np.tile(c,(len(P),1)),m))(b(P,N),k*ss(ny-.010,ny-.030,P[:,1]+.4*np.maximum(0,np.abs(P[:,0])-.03))*ss(ch-.045,ch-.004,P[:,1])*ss(-.01,.03,P[:,2])*(1-gb(P,(0,ny-.0405,.12),(.027,.009,.03)))*np.clip(nz(P,640)+.45,0,1)); return F
def calza_testa(F,L,y0,giu=.020):
    """La testa sta dentro il cappello: la calotta scende sotto la fodera."""
    for p in F:
        if hasattr(p,'hi'):
            for o in(p.hi,p.lo): Q=pts(o); Q[:,1]-=giu*ss(y0,y0+.03,Q[:,1]); setpts(o,Q)
    return F
def cappellino(L,col,tela_,scritta=None):
    """Berretto di tela con visiera: sei spicchi cuciti, bottone in cima, visiera curva."""
    y=L.ey+.046; n=48; prof_=[(0,.0095),(.022,.0125),(.046,.012),(.068,.004),(.084,-.012),(.095,-.034),(.100,-.058)]; R=[]
    for dy,a in prof_: q=L.skull(y+min(dy,.030),.0) if dy<=.030 else None; R.append(ring(y+dy,L.hw+a+.004,L.hd+a+.004,L.hd+a+.004,z0=L.hz,n=36) if q is None else L.skull(y+dy,a))
    c=sub(loft(R,(0,1)),2); P=pts(c); th=np.arctan2(P[:,0],P[:,2]-L.hz); cu=np.min([np.abs((th-a+np.pi)%(2*np.pi)-np.pi) for a in np.arange(6)*np.pi/3],0)*np.hypot(P[:,0],P[:,2]-L.hz); setpts(c,P+nrm(c)*(-.0010*np.exp(-(cu/.0016)**2)*(P[:,1]>y+.02)+.0012*nz(P,28))[:,None])
    a=np.linspace(-1,1,25); V=[]
    for t in np.linspace(0,1,9): x=(L.hw+.004)*.86*a; zf=L.hz+(L.hd+.010)*np.sqrt(np.maximum(0,1-(x/(L.hw+.012))**2)); V.append(np.stack([x*(1+.04*t),y+.008-.012*t*t-.020*a*a*(.4+.6*t),zf-.004+.074*t*np.sqrt(np.maximum(0,1-np.abs(a)**3.2))],1))
    v=loft(V,(0,0),closed=False); v.data.flip_normals() if nrm(v)[:,1].mean()<0 else None; v=solid(sub(v,2),.0034,0.,1); b=ell((0,y+.1015,L.hz),(.0065,.0035,.0065),lev=2); ce=lin(tela_)
    pat=lambda P,N,C:C*(1-.25*(np.sin(P[:,0]*2400)*np.sin((P[:,1]+P[:,2])*2400)>.4))[:,None]
    cuci=lambda P,C:C*(1-.45*np.exp(-(np.min([np.abs((np.arctan2(P[:,0],P[:,2]-L.hz)-a_+np.pi)%(2*np.pi)-np.pi) for a_ in np.arange(6)*np.pi/3],0)*np.hypot(P[:,0],P[:,2]-L.hz)/.0013)**2)*(P[:,1]>y+.01))[:,None]
    return [Piece(join([c,b]),760,fabric(col,.08,16,lambda P,N,C:cuci(P,pat(P,N,C))),.95,w=w_head,bump=(700,.25)),Piece(v,260,fabric(tela_,.08,16,pat),.93,w=w_head,bump=(700,.25))]
def sciarpa(bv,g,L,col,col2,lungo_=1.03):
    """Sciarpa a maglia grossa: due giri morbidi attorno al collo e un capo che scende davanti."""
    nr,nd,zn=kit.GOLA if getattr(kit,'GOLA',None) else gola(L.h); O=[]; K=[]
    for q,y,f,r in((.027,1.458,0.,.0200),(.021,1.487,1.7,.0180)):
        R=[]; n=96; A=np.linspace(0,2*np.pi,n,endpoint=False); b_=np.linspace(0,2*np.pi,40,endpoint=False)
        for t in A: d=V3(math.cos(t),0,math.sin(t)); rr=r*(1+.10*math.sin(3*t+f)+.05*math.sin(7*t)); ce=V3((nr+q+.004*math.sin(3*t+f))*math.cos(t),y+.009*math.sin(t+f)-.012*max(0,math.sin(t)),zn+(nd+q)*math.sin(t)); co=1+.085*np.cos(b_*11); R.append(ce+d*(rr*.72*co*np.cos(b_))[:,None]+V3(0,1,0)*(rr*1.05*co*np.sin(b_))[:,None])
        o=loft(R+[R[0]],(0,0)); mod(o,'WELD',merge_threshold=.0002); bakemods(o); O.append(outward(sub(o,1))); K.append(outward(loft([c_[::5] for c_ in R[::3]]+[R[0][::5]],(0,0))))
    def st(P,N,C): t=np.arctan2(P[:,0],P[:,2]-zn); return mixc(C,lin(col2)*(1+.1*nz(P,90))[:,None],ss(.30,.36,np.sin(t*9+.8))*.9)*(1-.30*(np.sin(t*190)>.3))[:,None]
    gi=Piece(join(O),760,fabric(col,.15,12,st),.97,lo=join(K),w=lambda Q:np.tile(w_bone('spine_03')(Q[:1]),(len(Q),1))*.55+np.tile(w_bone('neck_01')(Q[:1]),(len(Q),1))*.45,bump=(700,.4))
    P=[davanti(bv,x,y)[0] for x,y in((.060,1.425),(.066,1.36),(.070,1.28),(.072,1.20),(.074,1.12),(.076,lungo_))]
    ca=nastro(bv,g,P,[.040,.058,.066,.070,.072,.074],.005,.0085,lambda P_,N_,u,v:np.tile(lin(col),(len(P_),1))*(1+.30*np.sin(v*34)*1.)[:,None]*(1-((np.sin(u*62)>.45)*.75)[:,None])+lin(col2)[None]*((np.sin(u*62)>.45)*.75)[:,None],m=9,rough=.97,tris=260,piega=.003,bump=(360,.6)); ca.fab=4; return [su_a(gi),ca]
# ---------------------------------------------------------------- 1. il volantinaio
def e_volantini():
    """IL VOLANTINAIO: confronta offerte scadute da una vita. Spolverino blu slavato, borsa a tracolla gonfia di volantini, cappello di feltro."""
    L=testa(('old','asian','male'),21,age=.92,weight=-.35,eye='brown',red=.10,sallow=0.,tint=(.90,1.07,1.14),grip=(1.,1.),morph={'nose/nose-scale-vert-incr':.3,'lr:cheek/cheek-volume-decr':.35}); h=L.h; corona(L,'#b4b1ab')
    sc,te=panno('tela','#3f4a57'); _,ma=panno('maglia','#7b6a55'); sp,fl=panno('flanella','#57524b'); ap=scollo_v((1.18,-.004),(1.22,.006),(1.30,.030),(1.40,.052),(1.50,.068)); g=giacchetto(h,sc,te,larghezze(h,[(.40,.215),(.60,.205),(.80,.198),(1.0,.190),(1.2,.190),(1.35,.195)]),.560,.562,*MAN['tela'],RM(.004),D=[(.45,.160),(.7,.150),(.9,.140),(1.2,.125)],off=.017,agio=.028,apre=ap,piu=.006,collo_m=.014,rilievo=.030,dietro=.55,gonna=True,tris=3300,bump=(700,.16),rough=.86,larghe=1.,extra=chiuso_(.022),specchio=float(sc.Y(378)),lato=-1); loosen(g,1.0,.560,.085)
    T=braghe(h,sp,fl,GF,y0=.105,cima=406); M=sotto(h,sc,ma,.009,1.02,.004,-.010,rilievo=.012,bump=(420,.4),visto=ap,alto_=1.375); ci=colletto(h,sc,te,open_=.95,alt=.030,giu=.060,punta=.006,r0=.014,tris=520,tinta=telo(te)); fa=fascia(h,g,sc,te,1.,.010,.0022,orlo_y=.560,tris=300); bv=bv_di(g); Bt=fila_bottoni(bv,g,(1.13,1.02,.91,.80,.69),.002,'#191a1c',.0105)
    # la borsa sta dietro il fianco sinistro: la mano che oscilla non la tocca
    c=V3(.120,.845,-.255); R0=math.radians(-24); ro=lambda Q:np.stack([Q[:,0]*math.cos(R0)+Q[:,2]*math.sin(R0),Q[:,1],-Q[:,0]*math.sin(R0)+Q[:,2]*math.cos(R0)],1); z0=davanti(bv,.120,.845,-1)[0][2]; c[2]=z0-.064
    bg=sub(rbox((0,0,0),(.150,.118,.050),.020,(0,0,0)),3); P=pts(bg); P[:,2]*=1+.28*ss(.10,-.08,P[:,1])*np.cos(P[:,0]/.150*1.5); P+=nrm(bg)*(.0045*nz(P,15)+.0014*nz(P,60))[:,None]; setpts(bg,ro(P)+c); pa=sub(rbox((0,0,0),(.152,.066,.007),.006,(0,0,0)),3); P=pts(pa); P+=V3(0,-.030,-.062); P[:,2]-=.010*ss(.0,-.10,P[:,1])*np.cos(P[:,0]/.152*1.5); setpts(pa,ro(P+nrm(pa)*.0015*nz(P,40)[:,None])+c)
    wp=lambda Q:np.tile(w_bone('pelvis')(Q[:1]),(len(Q),1)); cu=lambda P,N,C:C*(1+.30*(np.sin(P[:,0]*1500)*np.sin(P[:,1]*1500)>.2))[:,None]; bo=su_a(Piece(join([bg]),460,fabric('#6a5a38',.5,14,liso(cu)),.92,w=wp,bump=(520,.35))); pt=su_a(Piece(pa,200,fabric('#5d4e30',.5,14,liso(cu)),.90,w=wp,bump=(520,.35)))
    rs=np.random.RandomState(4); im=volantino(); n0=ro(np.array([[0,0,-1.]]))[0]; vo=carte(bv,g,im,4,[(c+ro(np.array([[rs.uniform(-.105,.105),.085,rs.uniform(-.030,.030)]]))[0],n0,V3(.22*rs.normal(),1,.10*rs.normal())) for _ in range(15)],.092,.120,3,w_=wp)
    tr=lambda P,N,u,v:np.tile(lin('#4a3f28'),(len(P),1))*(1+.16*np.sign(np.sin(u*1900))+.3*nz(P,40))[:,None]*(1-.35*(np.abs(np.abs(v)-.80)<.06))[:,None]; f=lambda x,y,s=1:davanti(bv,x,y,s)[0]
    st=nastro(bv,g,[f(.205,.905,-1),f(.150,1.00,-1),f(.070,1.14,-1),f(-.010,1.28,-1),f(-.080,1.40,-1),np.array(bv.find_nearest(Vector((-.118,1.50,-.03)))[0]),f(-.098,1.40),f(-.050,1.29),f(.020,1.17),f(.095,1.05),f(.155,.95),np.array(bv.find_nearest(Vector((.24,.90,.0)))[0]),f(.190,.895,-1)],.036,.0035,.0032,tr,tris=520,rough=.9)
    F=calza_testa(scollo_pelle(L,L.flesh()),L,L.ey+.056); return F+feltro(L,'#4a4036','#221c18',.046,.100)+[occhiali(L,'#7a6434',.0240,.0180,2.3,.0018),T,M,g,fa,Bt,ci,sprone(h,sc,te,.0105,r0=.013,davanti=.55),bo,pt,vo,st,calzini(h,'#2b2a29',k=1.03/1.12)]+antinfortunistica('#33261d','#14100d','#4a3a2b',lacci_='#1a1410',**DERBY)
# ---------------------------------------------------------------- 2. l'umarell
def e_umarell():
    """L'UMARELL: mani dietro la schiena, guarda gli altri lavorare. Giubbino beige con la cerniera, berretto con visiera, giornale in tasca."""
    L=testa(('old','caucasian','male'),23,eye='bluegreen',red=.70,weight=.10,morph={'nose/nose-scale-vert-incr':.55,'nose/nose-hump-incr':.45,'neck/neck-double-incr':.2}); h=L.h; corona(L,'#cfccc4',360)
    sc,te=panno('tela','#a8956c',True); sv,ve=panno('velluto','#454a50'); sq,_q=panno('lana'); pl=quadri('#c8cfd0','#5f7c92','#8c4a3c',.0115); ap=scollo_v((1.25,-.004),(1.29,.008),(1.35,.030),(1.42,.048),(1.50,.060)); oy=.868
    g=giacchetto(h,sc,te,larghezze(h,[(.80,.186),(.90,.196),(1.0,.206),(1.15,.206),(1.3,.204)],.030),oy,.560,*MAN['tela'],RM(.006),D=[(.84,.150),(1.0,.158),(1.2,.138)],off=.017,agio=.030,apre=ap,piu=.004,collo_m=.015,rilievo=.026,dietro=.6,tris=3000,bump=(760,.14),rough=.80,larghe=1.3,extra=chiuso_(0,oy,.052,True)); fa=fascia(h,g,sc,te,1.,.010,.0022,orlo_y=oy,tris=260)
    T=braghe(h,sv,ve,GP,y0=.098,cima=417); cam=sotto(h,sc,te,.0035,1.14,.004,-.012,tinta=pl,visto=ap,apre=lambda P:np.where(P[:,1]>1.36,np.abs(P[:,0])-np.interp(P[:,1],[1.43,1.447,1.475,1.50],[-.008,0,.021,.040]),.2)); c=colletto(h,sc,te,r0=.007,giu=.040,tinta=pl); ci=colletto(h,sc,te,open_=.95,alt=.030,giu=.052,punta=.012,r0=.016,tris=480,tinta=telo(te)); bv=bv_di(g)
    im=textimg(300,420,'#cfc9b8',[('CANTIERI',150,46,56,'#1c1815'),('#rect',20,80,280,84,'#1c1815'),('LAVORI IN CORSO',150,112,30,'#1c1815'),('#rect',20,140,280,260,'#6b675c')]+[('#rect',20,280+i*18,280,286+i*18,'#8a8478') for i in range(7)]); rs=np.random.RandomState(1); p,n=davanti(bv,.112,.930); gi=carte(bv,g,im,1,[(p-n*(.012-.004*i)+V3(.006*i,0,0),n*V3(.3,0,1),V3(-.10+.05*i,1,.02)+n*.30) for i in(0,)],.105,.185,5,.02)
    ta=lambda s:nastro(bv,g,[davanti(bv,s*x,y)[0] for x,y in((.082,1.035),(.110,1.000),(.138,.965),(.160,.935))],.020,.0016,.0020,lambda P,N,u,v:np.tile(te.col,(len(P),1))*(.86+.08*nz(P,200))[:,None]*(1-.4*(np.abs(np.abs(v)-.78)<.07))[:,None],tris=70,rough=.8)     # le filettature delle tasche oblique
    F=barba_corta(calza_testa(scollo_pelle(L,L.flesh()),L,L.ey+.050),L,.30); return F+cappellino(L,'#7d8a86','#566460')+[occhiali(L,'#2a2420',.0245,.0185,3.2,.0024),T,cam,g,fa,c,ci,sprone(h,sc,te,.0100,r0=.014,davanti=.5),gi,ta(1),ta(-1),calzini(h,'#8a867c',k=1.03/1.12)]+antinfortunistica('#8b857a','#b4afa4','#6a655c',lacci_='#b9b5aa',**DERBY)
# ---------------------------------------------------------------- 3. quello dell'anguria
def e_anguria():
    """QUELLO DELL'ANGURIA: bussa sulle angurie per sentire se sono buone. Camicia a maniche corte sulla pancia, bermuda, cappello di paglia, ciabatte coi calzini."""
    L=testa(('old','caucasian','male'),24,eye='brown',red=.85,weight=.55,age=.80,arms=.14,legs=True,grip=(1.,1.),tint=(1.03,.90,.80),morph={'stomach/stomach-pregnant-incr':.60,'neck/neck-double-incr':.5,'lr:cheek/cheek-volume-incr':.35}); h=L.h; corona(L,'#a8a39a',300)
    sc,te=panno('tela','#c2b795',True); sv,ve=panno('velluto','#6e6a52'); A=lin('#2f6d5d'); B=lin('#b1452f'); foglie=lambda P:np.abs(np.sin(P[:,0]*46+1.6*np.sin(P[:,1]*31))*np.sin(P[:,1]*52+1.3*np.sin(P[:,0]*37+P[:,2]*40)))
    def stampa(P,N,C,d,q): a=np.where(np.abs(P[:,0])>.24,P[:,2],P[:,0]); Q=np.stack([a,P[:,1],P[:,2]*.3],1); k=foglie(Q); C=mixc(C,C*A*4.2,ss(.52,.60,k)*.85); C=mixc(C,C*B*3.0,ss(.50,.58,foglie(Q*V3(1,-1,1)+V3(.31,.17,0)))*ss(.50,.42,k)*.85); return C,d
    ap=scollo_v((1.20,-.004),(1.25,.010),(1.33,.032),(1.42,.052),(1.50,.066)); oy=.850; W=larghezze(h,[(.80,.20),(.90,.215),(1.0,.215),(1.15,.21),(1.3,.205)],.032)
    g=giacchetto(h,sc,te,W,oy,.235,*MAN['tela'],[(0,.074),(.08,.080),(.17,.080),(.235,.082)],D=[(.80,float(misure(h,1.0)[1]+.030)),(1.0,float(misure(h,1.0)[1]+.028)),(1.2,.135)],off=.014,agio=.030,apre=ap,piu=.003,collo_m=.016,rilievo=.022,dietro=.6,tris=3000,bump=(900,.12),rough=.85,larghe=1.2,gonna=True,extra=chiuso_(.018,sopra=stampa)); loosen(g,1.05,oy,.04); fa=fascia(h,g,sc,te,1.,.010,.0022,orlo_y=oy,tris=260)
    T=braghe(h,sv,ve,[(r,215+(a-254.5)*1.0+39.5-9,b+9) for r,a,b in GP],y0=.435,cima=417,stacco=.020,extra=lambda P,N,C,d,t:(C*(1-.35*(np.abs(np.sin(P[:,0]*70+P[:,2]*50))<.10)-.35*(np.abs(np.sin(P[:,1]*70))<.10)+.15*(np.abs(np.sin(P[:,1]*70+1))<.06))[:,None],d)); can=sotto(h,sc,te,.0040,1.10,.006,-.008,tinta=lambda X,Y,C,Yv=None:np.tile(lin('#c9c4b6'),(len(X),1))*(1-.20*(np.sin(X*1500)>.2))[:,None],visto=ap); c=colletto(h,sc,te,open_=.75,alt=.022,giu=.050,punta=.016,r0=.012,tinta=telo(te)); bv=bv_di(g); Bt=fila_bottoni(bv,g,(1.15,1.07,.99,.91),.0,'#d8d0bd',.0075)
    bp=corpo(h)['bv']; f=lambda x,y:davanti(bp,x,y)[0]; ca=spago(bp,None,[f(.070,1.445),f(.050,1.405),f(.025,1.365),f(.0,1.348),f(-.025,1.365),f(-.050,1.405),f(-.070,1.445)],.0019,W=w_bone('spine_03'),col='#b08d3c',tris=16); sk,cz=panno('calza','#b9b4a6')
    st=lambda P,N,C:C*(1-.35*(np.sin(np.arctan2(P[:,2]-L.hz,P[:,0])*90)*np.sin(P[:,1]*500+np.hypot(P[:,0],P[:,2])*500)>.1))[:,None]; hat=feltro(L,'#b39a62','#5d2320',.072,.092); hat[0].color=fabric('#b39a62',.35,14,st)
    F=barba_corta(calza_testa(scollo_pelle(L,L.flesh()),L,L.ey+.056),L,.42); return F+hat+[can,T,g,fa,Bt,c,ca,calze(h,sk,cz,GC,.235)]+ciabatte(L,'#3b3f45','#1d1b1c',.060)
# ---------------------------------------------------------------- 4. la vedova
def e_vedova():
    """LA VEDOVA: compra ogni giorno lo stesso mazzo di crisantemi in offerta. Cappotto nero lungo, velo di pizzo annodato, i fiori appuntati al petto."""
    L=testa(('old','caucasian','female'),25,weight=-.45,age=.96,neck=1.27,legs=True,eye='grey',red=.25,sallow=.30,lips=(.84,.70,.72),grip=(1.,1.),morph={'lr:cheek/cheek-volume-decr':.55,'nose/nose-scale-vert-incr':.25}); h=L.h
    sc,te=panno('lana','#232124'); sp,f2=panno('flanella','#19181a'); ap=scollo_v((1.28,-.004),(1.32,.008),(1.38,.026),(1.44,.040),(1.50,.052)); oy=.300
    g=giacchetto(h,sc,te,[(.28,.212),(.50,.192),(.70,.180),(.85,.172),(1.0,.158),(1.12,.155),(1.25,.172),(1.35,.178)],oy,.560,*MAN['lana'],RM(.0),D=[(.30,.170),(.6,.155),(.9,.135),(1.05,.120),(1.2,.128)],off=.014,agio=.022,apre=ap,piu=.002,collo_m=.012,rilievo=.022,dietro=.6,gonna=True,tris=3500,bump=(520,.3),rough=.95,larghe=1.,seno=1.06,extra=chiuso_(.020)); loosen(g,.95,oy,.085); fa=fascia(h,g,sc,te,1.,.010,.0022,orlo_y=oy,tris=300)
    cam=sotto(h,sc,te,.0040,1.10,.004,.004,tinta=lambda X,Y,C,Yv=None:np.tile(lin('#4b464a'),(len(X),1))*(1+.10*np.sin(X*900)*np.sin(Y*900))[:,None],visto=ap); c=colletto(h,sc,te,open_=.62,alt=.030,giu=.056,punta=.006,r0=.010,tinta=telo(te)); bv=bv_di(g); Bt=fila_bottoni(bv,g,(1.20,1.10,1.0,.90,.80,.70,.60),.0,'#0e0d0e',.0100)
    ciocche(L,'#b9b6b2',420,.034,lambda P:np.minimum(scalp_line(L,P,-.004,-.002,-.010),P[:,2]-L.hz-.046),lambda p,n:V3(.9*(1 if p[0]>.006 else -1),-.25,-.55),width=.010,seg=6,lift=.05,grav=.1,coh=.9,seed=5)
    pizzo=lambda P,N,C:C*(1+1.3*(((np.sin(P[:,1]*330+2*np.sin(P[:,0]*120))*np.sin(np.arctan2(P[:,0],P[:,2]-L.hz)*38))>.45)|(np.abs(np.sin(P[:,1]*165))<.06)))[:,None]; ve=foulard(L,'#1c191d',pizzo,.050,1.02,.80,.010)
    n_=[]; k=V3(0,h.chin-.020,L.nz+L.nr+.030); n_=[ell(tuple(k),(.017,.014,.012),lev=3)]+[tube([tuple(k),tuple(k+V3(s*.026,-.030,.010)),tuple(k+V3(s*.040,-.075,.012))],[.009,.014,.017],n=10,flat=.35,smooth=10) for s in(1,-1)]; no=Piece(join(n_),220,fabric('#1c191d',.2,14,pizzo),.8,w=lambda Q:np.tile(w_bone('neck_01')(Q[:1]),(len(Q),1)),bump=(700,.2))
    p0,n0=davanti(bv,.098,1.255); S_=[]
    for a,r,z in[(0,0,.030)]+[(i*1.05,.026,.022) for i in range(6)]: q=V3(.098+r*math.cos(a),1.255+r*math.sin(a),0); p,n=davanti(bv,q[0],q[1]); S_.append((p+n*z,(n+.6*V3(math.cos(a),math.sin(a),0)*(r>0))/np.linalg.norm(n+.6*V3(math.cos(a),math.sin(a),0)*(r>0))))
    wr=lambda Q:np.tile(np.asarray(g.w(p0[None]),float),(len(Q),1)); fi=su_a(fiori(S_,('#d9d2bd','#c9b04a','#b58f9a'),.021,wr,1)); gb_=su_a(Piece(join([tube([tuple(davanti(bv,.098+.008*i,1.235)[0]+V3(0,0,.014)),tuple(davanti(bv,.098+.011*i,1.19)[0]+V3(0,0,.010)),tuple(davanti(bv,.098+.019*i,1.145-.008*abs(i))[0]+V3(0,0,.007))],[.0026,.0024,.0016],n=6,smooth=8) for i in(-2,-1,0,1,2)]),260,flat('#4a4a26'),.8,w=wr,bump=None))
    sk,cz=panno('calza','#2a282a'); return scollo_pelle(L,L.flesh())+[cam,g,fa,c,Bt,sprone(h,sc,te,.0070,r0=.010,davanti=.45),ve,no,fi,gb_,calze(h,sk,cz,GC,.300,.0032)]+antinfortunistica('#151416','#0c0b0c','#232124',lacci_='#101011',**DERBY)
# ---------------------------------------------------------------- 5. la gattara
def e_gattara():
    """LA GATTARA: parla coi gatti del parcheggio. I gatti se ne sono andati, lei continua. Cappotto verde spelacchiato, sciarpa fatta ai ferri, capelli mai pettinati."""
    L=testa(('old','caucasian','female'),27,weight=-.10,age=.88,neck=1.27,legs=True,eye='bluegreen',red=.6,grip=(1.,1.),morph={'nose/nose-scale-vert-incr':.3,'lr:cheek/cheek-bones-incr':.3}); h=L.h; hv=L.bv()
    sc,te=panno('lana','#55633f'); fl_=fiorellini('#8d5f52',('#c9b06a','#b9b3a4','#5d6f7a','#c47a5a'),.021,.0085); ap=lambda P:np.abs(P[:,0])-np.interp(P[:,1],[.40,.80,1.05,1.25,1.40,1.50],[.110,.075,.045,.040,.055,.066]); oy=.470
    def peli(P,N,C,d,q): r=(np.abs(np.sin(P[:,0]*210+7*nz(P,24))*np.sin(P[:,1]*150+9*nz(P,19)))>.955)&(nz(P,6)>-.05); C=mixc(C,np.tile(lin('#b9ae9a'),(len(P),1)),r*.5); C=C*(1-.30*((np.sin(P[:,0]*58+P[:,2]*58)>.72)|(np.sin(P[:,1]*58)>.72)))[:,None]; return C,d
    sd=Scatto((392,645),521,.00281,lineare(707,.00281)); fio=sd.stoffa(sd.poli([(484,212),(497,212),(520,248),(545,213),(557,210),(561,300),(565,392),(479,392),(481,300)],[(444,475),(597,475),(598,560),(580,576),(522,582),(470,580),(436,562),(442,500)]),1,sig=22,trama=(486,300,517,388))
    ab=sottogonna(h,sd,ritinta(fio,'#7d5a4c'),sd.tab([(585,437,604),(560,435,605),(520,438,602),(480,440,600),(440,446,596),(400,450,592),(330,455,587),(250,455,587)]),.390,[(.34,.165),(.6,.152),(.8,.145),(1.0,.137),(1.12,.134),(1.22,.128),(1.34,.02)],misto=fl_)
    g=giacchetto(h,sc,te,[(.44,.235),(.60,.222),(.80,.205),(1.0,.192),(1.2,.190),(1.35,.195)],oy,.562,*MAN['lana'],RM(.006),D=[(.45,.180),(.7,.170),(.9,.158),(1.2,.138)],sotto=(ab,),off=.020,agio=.038,apre=ap,piu=.006,collo_m=.014,rilievo=.034,dietro=.6,gonna=True,tris=3400,bump=(360,.5),rough=.97,larghe=1.6,seno=True,extra=peli); loosen(g,1.0,oy,.095); fa=fascia(h,g,sc,te,1.,.022,.0045,orlo_y=oy,tris=460); bv=bv_di(g,ab); SC=sciarpa(bv,g,L,'#8a5a34','#b9a684')
    f=lambda x,y:np.array(bv_di(g).ray_cast(Vector((x*3,y,.30)),Vector((-x*3+x,0,-.30)).normalized())[0])
    L.P.append(Cards(h,hv,roots(L,760,lambda P:scalp_line(L,P,-.004,.0,-.004),1),lambda p,n:n*.55+V3(np.sign(p[0])*.45,-.75,-.35),lambda p:.115+.05*ss(L.ey+.02,L.top,p[1]),'#a39e97',width=.014,lift=.50,seg=8,grav=.95,curl=.55,off=(.002,.012),seed=2,grey=.3)); ciocche(L,'#8f8a84',620,.070,lambda P:scalp_line(L,P,-.004,.0,-.004),lambda p,n:V3(np.sign(p[0])*.45,-.6,-.5),width=.012,lift=.16,seg=6,wave=(.5,4.),seed=9)
    sk,cz=panno('calza','#7a6c58'); return scollo_pelle(L,L.flesh())+[ab,g,fa,*SC,calze(h,sk,cz,GC,.300)]+antinfortunistica('#4a3a2c','#1d150f','#6a5a44',lacci_='#2a2018',**DERBY)
# ---------------------------------------------------------------- 6. l'assaggiatore
def e_assaggi():
    """L'ASSAGGIATORE: pranza di campioni omaggio. Il banco degli assaggi ha chiuso, il tovagliolo e' rimasto infilato nel collo."""
    L=testa(('old','african','male'),28,'#a8a298',eye='brown',age=.80,weight=.60,muscle=-.2,red=0.,sallow=0.,tint=(1.02,1.20,1.34),bags=.6,scalp='#8d877d',grip=(1.,1.),morph={'neck/neck-double-incr':.7,'stomach/stomach-pregnant-incr':.45,'lr:cheek/cheek-volume-incr':.3}); h=L.h; corona(L,'#a8a399',1500,.020,.070,w=.0048)
    sc,la=panno('lana','#8f6a2b'); sv,ve=panno('velluto','#403b36'); oy=.860; ap=scollo_v((1.24,-.004),(1.28,.008),(1.36,.032),(1.42,.050),(1.50,.064)); B=lin('#4e2a22'); E_=lin('#c9b98f')
    def righe_(P,N,C,d,q): y=q['Y']; a=q['am']; s=np.where(P[:,0]>0,arm_coord(P,'l')[0],arm_coord(P,'r')[0]); t=np.where(a>.5,(s-.19)/.016,(y-1.185)/.016); k=(np.abs(t)<3.1)*1.; i=np.floor(t+.5); C=mixc(C,C*B*5.,k*((np.abs(i)==2)|(np.abs(i)==3))*.9); C=mixc(C,np.tile(E_,(len(P),1))*(.6+.4*C.mean(1)/C.mean())[:,None],k*(np.abs(i)<=1)*.8); return chiuso_(0,oy,.055)(P,N,C,d,q)
    g=giacchetto(h,sc,la,larghezze(h,[(.80,.200),(.90,.215),(1.0,.220),(1.15,.214),(1.3,.208)],.028),oy,.560,*MAN['lana'],RM(.010),D=[(.80,float(misure(h,1.0)[1]+.028)),(1.0,float(misure(h,1.0)[1]+.026)),(1.2,.138)],off=.014,agio=.028,apre=ap,rilievo=.026,collo_m=.015,dietro=.6,tris=3100,coste_=.00050,larghe=1.3,extra=righe_)
    T=braghe(h,sv,ve,[(r,a-3,b+8) for r,a,b in GP],y0=.098,cima=417); pl=quadri('#b6bcb8','#6f8a86','#8f9a92',.011); fa=fascia(h,g,sc,la,1.,.024,coste=.0006,orlo_y=oy); fa.fab=4; cam=sotto(h,sc,la,.0035,1.12,.004,-.012,tinta=pl,visto=ap); c=colletto(h,sc,la,r0=.007,giu=.042,tinta=pl); bv=bv_di(g,cam,fa); f=lambda x,y:davanti(bv,x,y)[0]; ro_=lin('#8e2622'); bi=lin('#cfc8b8'); ma=lin('#5a3a1c')
    def tov(P,N,u,v): a=(np.sin(P[:,0]*155)>0)*1.; b=(np.sin(P[:,1]*155)>0)*1.; C=mixc(np.tile(bi,(len(P),1)),ro_,.42*a+.42*b); C=mixc(C,C*ma*3.2,.75*ss(.10,.35,nz(P,15,3.))); return C*(1+.06*nz(P,300))[:,None]
    to=nastro(bv,g,[f(0,1.415),f(0,1.37),f(0,1.30),f(0,1.22),f(0,1.14),f(0,1.07)],[.110,.170,.215,.235,.240,.236],.0045,.0022,tov,m=17,tris=560,rough=.93,piega=.0040,liscio=2.,rig=.016,bump=(700,.25)); to.fab=4
    my=h.nose[1]-.043; z=surfz(L,.012,my); st=Piece(tube([(.010,my,z-.006),(.030,my-.004,z+.045)],[.0011,.0006],n=6),30,flat('#b39a6a'),.8,w=w_head,bump=None)
    F=barba_corta(scollo_pelle(L,L.flesh()),L,.55,'#8a857c'); L.P.append(moustache(L,('#8f8a80','#c9c4b8'))) ; return F+[T,cam,g,fa,c,to,st,sprone(h,sc,la,.0050,tinta=pl,r0=.015),calzini(h,'#35312c',k=1.03/1.12)]+antinfortunistica('#3a2a1c','#17100b','#59432c',lacci_='#1c140d',**DERBY)
ANZIANI2=dict(volantini=e_volantini,umarell=e_umarell,anguria=e_anguria,vedova=e_vedova,gattara=e_gattara,assaggi=e_assaggi)
