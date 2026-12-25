"""I dieci clienti vacui (persone consumate dalla vita, mai mostri), i tre colleghi e il Responsabile del Personale."""
from monsters import *
w3=w_bone('spine_03')
# ---------------------------------------------------------------- guardaroba comune
def anziano(sex='male',race='caucasian',seed=1,age=.9,hair='#c2bdb1',bald=True,morph={},**k):
    d=dict(brow=9 if sex=='male' else 7,browc='#a9a498',tint=(1.0,.93,.86) if race!='african' else (1.25,1.12,1.02),red=.5 if race!='african' else .15,bags=.85,sallow=.2,lips=(.93,.80,.78),lash='#8a8478',scalp='#8f8a80',moles=9,eyetint=(.82,.80,.74),weight=.1,muscle=-.35,legs=sex=='female'); d.update(k)
    L=Look(('old',race,sex),d.pop('eye','grey'),seed=seed,sex=sex,race=race,age=age,morph={'nose/nose-volume-incr':.45,'nose/nose-point-down':.3,'lr:ears/ear-scale-incr':.45,'lr:eyes/eye-bag-incr':.85,'mouth/mouth-laugh-lines-in':.5,'ex:eye-*-closure':.20,'ex:eyebrows-*-inner-up':.30,'mouth/mouth-angles-down':.40,**morph},**d); eyes_at(L); hv=L.bv()
    if hair and bald: L.line=(0,.03,0); L.P.append(Cards(L.h,hv,roots(L,230,lambda P:np.minimum(scalp_line(L,P,0,.03,0),L.ey+.066-P[:,1]),1),lambda p,n:V3(0,-.9,-.55),.034,hair,width=.011,lift=.10,seg=4,curl=.1,grav=.6,off=(.0015,.007),seed=2))
    return L
def calzoni(col,bd,pat=None,**k): return trousers(col,bd,wear=.3,pat=pat,**k)
def camicia(col='#c3c8c6',pat=None): return Piece(sub(outward(loft(torso(.007,y0=.92),(0,0))),2),420,fabric(col,.12,12,pat),.85)
TW=lambda P,N,C:C*(1+.45*nz(P,330)+.3*nz(P*V3(1,.3,1),190))[:,None]
def righe(c2,f=420.,ax=0,w=.8):
    def g(P,N,C): return mixc(C,lin(c2),(np.sin(P[:,ax]*f+(P[:,2]*f*.6 if ax==0 else 0))>w)*.8)
    return g
def tartan(c2,c3,s=52.):
    def g(P,N,C): u=np.where(np.abs(P[:,0])>.22,P[:,2],P[:,0]+.4*P[:,2])*s; v=np.where(np.abs(P[:,0])>.22,P[:,0],P[:,1])*s; a=(np.sin(u)>.35)*1.; b=(np.sin(v)>.35)*1.; C=mixc(C,lin(c2),.45*a); C=mixc(C,lin(c2),.45*b); return mixc(C,lin(c3),((np.abs(np.sin(u*.5))<.05)|(np.abs(np.sin(v*.5))<.05))*.7)
    return g
def giacca(L,col,ed,y0=.80,off=.024,flare=.05,pat=TW,fr=34,x1=.69,thick=.006,soff=.016,tris=1700,wear_=.3,hold=None,bend=.9):
    o=panel(ed,y0,1.462,off,rows=44,flare=flare,n=64); fall(sub(o,1),off*.5,1.37,fr,shrink=-.07,bend=bend,hold=hold); o=solid(sub(o,1),thick,1.,0); displace(o,lambda P:.0025*nz(P,24)); return [loosen(Piece(o,tris,fabric(col,wear_,8,pat),.92,w=near_skirt(L,.6,1.02),bump=(420,.45)),1.05,y0,.04+.12*max(0,.9-y0)),Piece(sleeves(soff,1.,x1),1200,fabric(col,wear_,8,pat),.92,bump=(420,.45))],o
def cappotto(L,col,y0=.50,flare=.17,off=.022,pat=TW,btn='#1c1214',x1=.69,ys=(1.36,1.24,1.12,1.0,.88,.76,.64)):
    G_,o=giacca(L,col,lambda q:.003,y0,off,flare,pat,40,x1,.005,.014,2200,.25,lambda P:.9*(P[:,2]>0)*(np.abs(P[:,0])<.035)); zz=lambda q:-.01+prof(q,1.,off,0,flare)[1]+.007
    return G_+[placket(y0,1.445,off,fabric(col,.25,8,pat),.020,flare),Piece(join([ell((0,q,zz(q)),(.011,.011,.005),lev=2) for q in ys if q>y0+.05]),180,flat(btn),.3,bump=None)],o
def bottoni(ys,x=0.,off=.030,col='#2c1c10',r=.009): return Piece(join([ell((x,q,-.01+prof(q)[1]+off),(r,r,.004),lev=2) for q in ys]),130,flat(col),.35,bump=None)
def foulard(L,col,pat=None,low=.052,fw=1.,rough=.62,off=.007):
    """Fazzoletto o velo annodato sulla testa."""
    h=L.h; cy=(L.top+h.chin)/2; hh=(L.top-h.chin)/2; sc=ell((0,cy+.004,L.hz-.006),(L.hw+.017,hh+.022,L.hd+.016),lev=6); push(sc,(0,h.chin-.01,L.hz-.02),(.09,.06,.07),(0,-.035,-.004),False); Q=pts(sc); face=np.sqrt((Q[:,0]/(L.hw*.86*fw))**2+((Q[:,1]-cy+.004)/(hh*.92*fw))**2); b=bmesh.new(); b.from_mesh(sc.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.verts[i] for i in np.nonzero(((face<1)&(Q[:,2]>L.hz))|(Q[:,1]<h.chin-low))[0]],context='VERTS'); b.to_mesh(sc.data); b.free(); mod(sc,'SMOOTH',iterations=16,factor=.5); bakemods(sc); mod(sc,'SHRINKWRAP',target=headmesh(L),wrap_mode='OUTSIDE',wrap_method='NEAREST_SURFACEPOINT',offset=off); bakemods(sc); mod(sc,'SMOOTH',iterations=5,factor=.4); bakemods(sc); displace(sc,lambda P:.0050*np.sin(P[:,1]*85+np.abs(P[:,0])*70+3*nz(P,12))*ss(cy+.05,h.chin,P[:,1])+.003*nz(P,25)); return Piece(solid(sc,.004,1.,1),1300,fabric(col,.2,14,pat),rough,w=w_head,dens=1.3,bump=(700,.2))
def cardset(C,img,cols,w,h,curl=.25,seed=0,tris=None,wf=None,dens=1.,rough=.75,off=.0,sway=.016):
    """Foglietti stampati: C=[(punto, normale, verso)]. img e' una fila di cols stampe affiancate."""
    rs=np.random.RandomState(seed); O=[];LO=[];PP=[];UU=[]
    for p,n,d in C:
        k=rs.uniform(.85,1.15); d=np.asarray(d,float)-n*(np.asarray(d,float)@n)*.6+rs.normal(0,.14,3); d/=np.linalg.norm(d); u=np.cross(d,n); u/=np.linalg.norm(u); m=np.cross(u,d); c=rs.randint(cols); cu=curl*rs.uniform(.3,1.6); R=[]
        for t in np.linspace(0,1,6):
            R.append(np.stack([p+n*off+d*h*k*t+m*(h*cu*t*t)+u*a*w*k*.5+m*(.10*w*(a*a)) for a in np.linspace(-1,1,5)])); UU+=[((c+.5+.49*a)/cols,t) for a in np.linspace(-1,1,5)]
        q=loft(R,(0,0),closed=False); li=np.empty(len(q.data.loops),np.int32); q.data.loops.foreach_get('vertex_index',li); u_=np.array(UU[-30:])[li]*V3(1,1,0)[:2]; u_[:,1]=1-u_[:,1]; q.data.uv_layers.new(name='UVMap').data.foreach_set('uv',u_.astype(np.float32).ravel()); O.append(q); PP.append(np.concatenate(R)); LO.append(loft([R[0][[0,4]],R[3][[0,4]],R[5][[0,4]]],(0,0),closed=False))
    hi=solid(sub(join(O),1),.0009,0.,0); lo=join(LO); p=Piece(hi,1,lambda P,N:np.ones((len(P),3))*(1+.12*nz(P,60))[:,None],rough,lo=lo,w=wf or w3,bump=None,dens=dens); p.image=saveimg(img); p.flatprint=True; p.noao=False; p.loose=(9.,8.,sway); return p
def saveimg(im):
    from PIL import Image
    import tempfile,hashlib
    a=(np.clip(im,0,1)**(1/2.2)*255+.5).astype(np.uint8); f=os.path.join(tempfile.gettempdir(),'print_'+hashlib.sha1(a.tobytes()).hexdigest()[:12]+'.png'); Image.fromarray(a).save(f); return f
def spargi(objs,n,mask,seed=0):
    """Punti e normali casuali sulla superficie dei capi."""
    rs=np.random.RandomState(seed); out=[]
    for o in objs:
        P,N=pts(o),nrm(o); i=np.nonzero(mask(P,N))[0]; i=rs.choice(i,min(n//len(objs),len(i)),False); out+=[(P[j],N[j]) for j in i]
    return out
def feltro(L,col,fascia='#1d1a18',tesa=.052,alt=.105):
    """Cappello a tesa."""
    y=L.ey+.052; R=[L.skull(y,.012),L.skull(y+.03,.014)]+[ring(y+dy,L.hw+a,L.hd+b,L.hd+b,z0=L.hz,n=36) for dy,a,b in((.065,.008,.008),(.090,-.004,-.004),(alt,-.030,-.026))]; c=sub(loft(R,(0,1)),2); push(c,(0,y+alt,L.hz),(.022,.03,.07),(0,-.026,0),False); t=np.linspace(0,1,6); br=solid(sub(loft([L.skull(y+.002-.012*math.sin(q*3.1)+.010*q,.012+tesa*q) for q in t],(0,0)),1),.004,0.,0); displace(c,lambda P:.002*nz(P,30)); bd=loft([L.skull(y+a,b) for a,b in((.004,.0135),(.006,.017),(.026,.018),(.029,.0145))],(0,0)); return [Piece(join([c,br]),900,fabric(col,.3,16),.9,w=w_head,bump=(520,.4)),Piece(sub(bd,1),160,fabric(fascia,.1,16),.6,w=w_head)]
def ciabatte(col): return shoes(col,'#3a332c',1.02,'dress')
def finish(L,P,G_,*w): return warp(P+wear(L,G_),compose(*w)) if w else P+wear(L,G_)
# ---------------------------------------------------------------- i dieci clienti: persone, consumate
def spento(P,pale=.42,tone=(.93,.90,.80),cavo=.55,occhi=.5,macchie=.5,seed=0):
    """Pelle di chi non dorme da anni: cera, guance scavate, orbite in ombra, labbra secche. Nessuna mostruosita'."""
    rs=np.random.RandomState(seed); L=LAST[0]; h=L.h; e=L.e; M=[(rs.uniform(-.07,.07),rs.uniform(e[1]+.005,e[1]+.09),rs.uniform(.0016,.0042)) for _ in range(9)]
    for p in P:
        if p.kind!='body' or not getattr(p,'image',None): continue
        def wrap(p=p,b=p.color):
            def f(Q,N):
                C=b(Q,N); C=C*(1-pale)+C.mean(1)[:,None]*V3(*tone)*pale; X=np.abs(Q[:,0]); fr=(Q[:,2]>e[2]-.05)*1.
                C=mixc(C,C*V3(.52,.46,.47),cavo*gb(Q,(.049,h.nose[1]-.018,.075),(.013,.024,.045))*fr); C=mixc(C,C*V3(.70,.62,.62),cavo*.7*gb(Q,(h.hw-.004,e[1]+.018,.035),(.012,.022,.03)))
                r=np.hypot((X-e[0]+.001)/1.3,Q[:,1]-e[1]+.002); C=mixc(C,C*V3(.36,.29,.33),occhi*np.exp(-(r/.0205)**3)*fr); C=mixc(C,C*V3(.55,.45,.50),occhi*.8*np.exp(-((np.hypot((X-e[0]+.002)/1.25,Q[:,1]-e[1])-.0205)/.0035)**2)*(Q[:,1]<e[1]-.004)*fr)
                for x,y,k in M: C=mixc(C,C*V3(.66,.50,.40),macchie*np.exp(-((Q[:,0]-x)**2+(Q[:,1]-y)**2)/k**2)*(N[:,2]>-.2))
                return mixc(C,C*V3(.62,.50,.46),macchie*.7*ss(.22,.42,nz(Q,70,5.))*(X>.70))
            p.color=f
        wrap()
    return P
SMUNTO={'lr:cheek/cheek-volume-decr':.75,'lr:cheek/cheek-bones-incr':.35,'ex:mouth-open':.16,'ex:eye-*-closure':.27,'ex:eyebrows-*-inner-up':.38,'mouth/mouth-angles-down':.55,'lr:eyes/eye-bag-incr':1.}
def vecchio(sex,race,seed,**k):
    m={**SMUNTO,**k.pop('morph',{})}; return anziano(sex,race,seed,morph=m,**{**dict(eyetint=(1.12,1.12,1.06),bags=1.,sallow=.35),**k})
def liso(col,k=.55,amp=.55):
    """Consumo: polvere sulle spalle, pilling, macchie vecchie, orli slavati."""
    def f(P,N,C): C=mixc(C,C*1.55+.03,amp*.6*ss(.55,.95,N[:,1])); C=mixc(C,C*V3(.55,.48,.40),k*ss(.16,.42,nz(P,8,3.)+.25*nz(P,40))); return mixc(C,C*1.35+.02,amp*.5*ss(.25,.5,nz(P,120,1.)))
    return (lambda P,N,C:f(P,N,col(P,N,C))) if callable(col) else f
def toppa(x,y,w=.030,c='#6b4a2c',z=1):
    """Rammendo a mano, con i punti in vista."""
    def f(P,N,C): u,v=(np.abs(P[:,0])-x)/w,(P[:,1]-y)/w; k=np.maximum(np.abs(u),np.abs(v)); s_=(P[:,2]*z>0); C=mixc(C,lin(c)*(1+.3*nz(P,60))[:,None],(k<1)*s_*1.); return mixc(C,lin('#cfc4a4'),((np.abs(k-.93)<.07)&(np.sin((u+v)*22)>.1))*s_*.8)
    return f
def misto(*F):
    def g(P,N,C):
        for f in F: C=f(P,N,C)
        return C
    return g
def occhiali(L,col='#3a2c22',a=.0235,b=.0175,q=2.6,r=.0019,vetro=None):
    e=L.e; gz=surfz(L,e[0],e[1]+.022)+.009; t=np.linspace(0,2*np.pi,29); k=lambda v:np.sign(v)*np.abs(v)**(2/q); G=[mirx(tube([(e[0]+a*k(math.cos(u)),e[1]-.005+b*k(math.sin(u)),gz-.006*max(0,math.cos(u))) for u in t],r,n=6)),tube([(-(e[0]-a),e[1],gz),(0,e[1]+.004,gz+.006),(e[0]-a,e[1],gz)],r,n=6,smooth=8),mirx(tube([(e[0]+a,e[1],gz-.006),(L.hw+.010,e[1]+.004,.05),(L.hw+.014,e[1]+.004,.010)],r,n=6,smooth=8))]
    return Piece(join(G),680,flat(col),.35,w=w_head,bump=None)
def tasca(L,o,im,cols,x,y,n,w,h,seed=0,side=1):
    """Carta che spunta da una tasca."""
    rs=np.random.RandomState(seed); T=TT_(o); return cardset([(V3(x+rs.uniform(-.018,.018),y,front(T,x,y,.004+.0035*i)),V3(.12*rs.normal(),.05,1),V3(.18*rs.normal(),1,.05)) for i in range(n)],im,cols,w,h,.10,seed,wf=L.near,dens=1.2)
VOL=(('#8a1512','#cbb98a','SOTTO',62,'-50%','SOLO OGGI'),('#2c4a2f','#c9c2a6','FRESCHI',52,'0,99','AL KG'),('#8a1512','#d2cbb4','3x2',84,'3x2','FINO A IERI'),('#6b4d12','#c4b07a','SOCI',70,'1998','BOLLINI x2'))
def volantino(): return np.concatenate([textimg(260,360,b,[('#rect',0,0,260,92,a),(t,130,48,s,'#efe6cf'),(q,130,175,96,a),('#rect',30,235,230,300,'#6b6456'),(r_,130,330,32,'#2a211a')]) for a,b,t,s,q,r_ in VOL],1)
CURVO=lambda k=.32:hump(k,.35*k,.0)
def c_pensionato(v=0):
    """IL QUARANTASEI: tiene il numeretto da ventotto anni. Nessuno lo ha mai chiamato."""
    return warp(spento(pensionato(v),seed=v),CURVO(.38))
def c_pensionata(v=0):
    """LA SIGNORA DEL DEAMBULATORE: conserva tutti gli scontrini, casomai volessero indietro la vita."""
    return warp(spento(pensionata(v),occhi=.4,seed=4+v),CURVO(.42))
def c_volantini():
    """IL VOLANTINAIO: confronta offerte scadute. Tracolla piena, cappotto liso, cestino vuoto."""
    L=vecchio('male','asian',21,weight=-.45,morph={'nose/nose-scale-vert-incr':.3}); P=spento(L.flesh(),seed=21); bd=SK(); G_,o=cappotto(L,'#7d6a4a',.54,.12,.024,pat=liso(misto(TW,toppa(.105,.74))),x1=.695); G_+=[calzoni('#3b3a36',bd,liso('#3b3a36'),frames=20),camicia('#a8b0ac'),neckpiece(L,'#a8b0ac',[o]),*shoes('#2c1c14','#140d08',1.,'dress')]
    st,_,_=ribbon([o],lambda t:(-1.9+t*3.75,1.455-.50*ss(0,1,t)**1.05),.036,.010,n=56,m=4,thick=.004); G_.append(Piece(st,360,fabric('#4a4034',.5,12),.9,w=L.near,bump=(520,.3))); c=V3(.225,.80,.030); bg=rbox(c,(.050,.115,.150),.020,(0,0,4)); bg=sub(bg,2); displace(bg,lambda P:.005*nz(P,16)+.002*nz(P,50)); wp=lambda Q:np.tile(.7*w_bone('pelvis')(Q[:1])+.3*w_bone('thigh_l')(Q[:1]),(len(Q),1)); G_.append(Piece(bg,420,fabric('#5b5038',.5,14,liso('#5b5038')),.92,w=wp,bump=(420,.4)))
    im=volantino(); rs=np.random.RandomState(2); P.append(cardset([(c+V3(rs.uniform(-.030,.030),.075,rs.uniform(-.125,.125)),V3(1,.1,.15*rs.normal()),V3(.25*rs.normal()+.1,1,.30*rs.normal())) for _ in range(16)],im,4,.095,.140,.10,3,wf=wp,dens=1.2)); P.append(tasca(L,o,im,4,-.115,.80,5,.080,.125,5)); P.append(tasca(L,o,im,4,.085,1.225,3,.050,.095,7)); P.append(occhiali(L,'#7a6434'))
    return finish(L,P+feltro(L,'#4d4436'),G_,CURVO(.36))
def c_bigodini():
    """LA PERMANENTE: e' uscita un attimo in vestaglia, nel 1998, a prendere il latte."""
    L=vecchio('female','caucasian',22,hair=None,weight=.15,brow=7,eye='grey',lips=(.92,.52,.54),lash='#241a16',morph={'neck/neck-double-incr':.4}); hv=L.bv(); L.P.append(Cards(L.h,hv,roots(L,260,lambda P:scalp_line(L,P),1),lambda p,n:V3(0,.5,-1),.05,'#a79c98',width=.018,lift=.05,seg=4,grav=0.,off=(.001,.004),seed=2)); P=spento(L.flesh(),occhi=.42,seed=22); bd=SK()
    G_,o=cappotto(L,'#a87c86',.44,.10,.026,pat=liso(misto(flowers(('#c9b7a0','#7d3f4d','#6f7d5f')),toppa(.10,.88,.026,'#8a9a8a'))),btn='#d8cdb8',ys=(1.34,1.2,1.06,.92,.78,.64)); G_+=[neckpiece(L,'#8c5f6a',[o],drop=.05,open=.45),*ciabatte('#8a4f63')]; bl,_,_=ribbon([o],lambda t:(-np.pi+.02+t*(2*np.pi-.04),1.02+0*t),.034,.010,n=60,m=4,thick=.004,wob=.002); G_.append(Piece(bl,260,fabric('#8c5f6a',.3,14),.9,w=L.near))
    # bigodini veri: cilindri di plastica traforata, file ordinate dalla fronte alla nuca, una ciocca avvolta su ciascuno
    RO=[];HA=[];CO=[];rs=np.random.RandomState(3); K=('#8f9f6f','#a3707f','#6f8a9a','#b59a5a'); c0=V3(0,L.ey+.010,L.hz)
    def bigo(p,n,ax,r=.0165,l=.027):
        ax=ax/np.linalg.norm(ax); u=np.cross(ax,n); u/=np.linalg.norm(u); a=np.linspace(0,2*np.pi,25)[:-1]; rg=lambda t,q:np.stack([p+ax*t+q*(np.cos(b)*n+np.sin(b)*u) for b in a]); RO.append(outward(loft([rg(t,q) for t,q in((-l+.004,r*.78),(-l,r*.80),(-l,r*1.07),(-l+.004,r*1.07),(-l+.0045,r),(l-.0045,r),(l-.004,r*1.07),(l,r*1.07),(l,r*.80),(l-.004,r*.78))],(0,0)))); CO.append((p,lin(K[rs.randint(4)])))
        HA.append(outward(loft([rg(t,q) for t,q in((-l*.74,r*1.005),(-l*.62,r*1.16),(0,r*1.20),(l*.62,r*1.16),(l*.74,r*1.005))],(0,0))))
    for x in(-1,0,1):                            # tre file dalla fronte alla nuca
        for a in np.linspace(.42,2.75,8 if x==0 else 7):
            el=.36*abs(x); n=V3(math.sin(el)*x*1.6,math.sin(a),math.cos(a)); n/=np.linalg.norm(n); d=hv.ray_cast(Vector((c0+n*.4).tolist()),Vector((-n).tolist()))[0]; 
            if d is None: continue
            bigo(np.array(d)+n*.015,n,V3(1,-.45*x,0.) if x else V3(1,0,0))
    for s in(1,-1):
        for a,y in((1.75,.012),(2.25,-.012),(2.75,-.034),(1.95,-.044)): n=V3(s*math.sin(a),.12,math.cos(a)); n/=np.linalg.norm(n); q=c0+V3(0,y,0); d=hv.ray_cast(Vector((q+n*.4).tolist()),Vector((-n).tolist()))[0]; d is None or bigo(np.array(d)+n*.015,n,V3(0,1,.1))
    CP=np.array([c for c,_ in CO]); CC=np.array([c for _,c in CO]); rc=lambda Q,N:CC[np.argmin(((Q[:,None]-CP[None])**2).sum(2),1)]*(1-.60*((np.sin(Q[:,0]*900)*np.sin(Q[:,1]*900+Q[:,2]*700))>.45))[:,None]
    P+=[Piece(join(RO),1900,rc,.45,w=w_head,bump=None,dens=1.5),Piece(join(HA),900,strands('#8a807c','#c4bbb6',(420,60,420)),.55,w=w_head,bump=(600,.3),dens=1.3)]
    return finish(L,P,G_,CURVO(.34))
def c_umarell():
    """L'UMARELL: mani dietro la schiena, guarda gli altri lavorare. Qui non smette mai nessuno."""
    L=vecchio('male','caucasian',23,weight=-.05,eye='grey',tint=(1.02,.92,.84),red=.7,morph={'nose/nose-scale-vert-incr':.5,'nose/nose-hump-incr':.4}); P=spento(L.flesh(),pale=.34,seed=23); bd=SK(); ed=lambda q:.004+.05*max(0,(q-1.30)/.16)
    G_,o=giacca(L,'#5c6660',ed,.84,.030,.02,liso(misto(lambda P,N,C:C*(1-.25*(np.abs(np.sin(P[:,1]*70))<.12))[:,None],toppa(.10,.98,.024,'#4a4438'))),34,.69,.008,.022,hold=lambda P:.7*(P[:,1]<.87)); G_+=[calzoni('#6b6350',bd,liso(righe('#4a4436',300))),camicia('#b7bcae',tartan('#6f8a9a','#7d3f2d')),neckpiece(L,'#b7bcae',[o]),placket(.86,1.28,.032,fabric('#4c5550',.3,10),.014),*shoes('#b5ae9f','#5a544a',1.05,'sneaker')]; P+=flatcap(L,'#46504f'); P.append(occhiali(L,'#2a2420',.0245,.0185,3.2,.0024))
    im=textimg(300,420,'#cfc9b8',[('CANTIERI',150,46,56,'#1c1815'),('#rect',20,80,280,84,'#1c1815'),('LAVORI IN CORSO',150,112,30,'#1c1815'),('#rect',20,140,280,260,'#6b675c')]+[('#rect',20,280+i*18,280,286+i*18,'#8a8478') for i in range(7)]); P.append(tasca(L,o,im,1,.125,.895,2,.105,.165,3))
    return finish(L,P,G_,CURVO(.45))
def c_anguria():
    """QUELLO DELL'ANGURIA: bussa sulle angurie per sentire se sono buone. Non risponde piu' niente."""
    L=vecchio('male','caucasian',24,weight=.35,eye='brown',red=.75,arms=.18,neck=1.36,legs=True,tint=(1.02,.88,.78),morph={'stomach/stomach-pregnant-incr':.55,'lr:cheek/cheek-volume-decr':.35}); P=spento(L.flesh(),pale=.30,macchie=.9,seed=24); bd=SK(); w0=lambda P,N,C:C*(1-.13*(np.sin(np.arctan2(P[:,2]+.01,P[:,0])*110)>.2))[:,None]
    sh=shirt('#c4bfae',bd,sleeve=.185,hem=.90,off=.012,wear=.45,pat=liso(misto(w0,lambda P,N,C:mixc(C,C*V3(.74,.62,.42),.6*ss(.05,.4,nz(P,8,2.))+.5*gb(P,(0,1.30,.12),(.05,.07,.1))))),frames=30,hole=(.030,1.40)); tr=calzoni('#7d6f55',bd,liso(tartan('#5a5346','#a39674')),y1=.40,frames=26); G_=[sh,tr,*ciabatte('#4a3320')]
    L2=L.h.part(lambda P,W:(P[:,1]<.60)&(P[:,1]>.05),lev=1,lo_tris=900,rough=.55,dens=.7); L2.color=lambda P,N:np.tile(V3(.95,.84,.74),(len(P),1)); P+=spento([L2],macchie=0,occhi=0)
    y=L.ey+.052; st=lambda P,N,C:C*(1-.35*(np.sin(np.arctan2(P[:,2]-L.hz,P[:,0])*90)*np.sin(P[:,1]*500+np.hypot(P[:,0],P[:,2])*500)>.1))[:,None]; hat=feltro(L,'#a58a52','#7d1614',.085,.10); hat[0].color=fabric('#a58a52',.35,14,st)
    ch=tube([(s*x,yy,front(TT_(sh.hi),s*x,yy,.004)) for s,x,yy in((-1,.075,1.40),(-1,.040,1.335),(1,.0,1.305),(1,.040,1.335),(1,.075,1.40))],.0022,n=6,smooth=16); P.append(Piece(join([ch,ell((0,1.297,front(TT_(sh.hi),0,1.297,.005)),(.008,.010,.003),lev=2)]),160,flat('#a98a42'),.28,metal=.9,w=L.near,bump=None)); return finish(L,P+hat,G_,CURVO(.30))
def TT_(o,_c={}):
    k=o.name; _c.setdefault(k,tree(o)); return _c[k]
def fiori(S_,cols,r,wf,seed=0):
    """Crisantemi: tre giri di petali sulla versione densa, cupola su quella leggera."""
    rs=np.random.RandomState(seed); O=[];LO=[];CC=[]
    for p,n in S_:
        k=r*rs.uniform(.7,1.25); u=np.cross(n,(.1,1,.2)); u/=np.linalg.norm(u); v=np.cross(n,u); 
        for a_,m,l,h in((.25,13,1.,.10),(.62,11,.78,.35),(1.02,8,.52,.62)):
            for i in range(m): a=i/m*6.283+a_*3; d=(u*math.cos(a)+v*math.sin(a))*math.cos(a_)+n*math.sin(a_); O.append(tube([p+n*k*h*.4,p+n*k*h*.5+d*k*l*.6,p+n*k*(h*.6+.12)+d*k*l],[k*.05,k*.15,k*.05],n=4,flat=.35,up=n))
        e=ell((0,0,0),(1,1,1),lev=1); q=pts(e); q=q[:,:1]*u*k*.93+q[:,1:2]*v*k*.93+np.maximum(q[:,2:],-.1)*n*k*.72+p; setpts(e,q); LO.append(e); CC.append((p,lin(cols[rs.randint(len(cols))]),k))
    CP=np.array([c for c,_,_ in CC]); C_=np.array([c for _,c,_ in CC]); K=np.array([k for *_,k in CC])
    def f(Q,N): D=((Q[:,None]-CP[None])**2).sum(2); i=D.argmin(1); d=np.sqrt(D[np.arange(len(Q)),i])/K[i]; return mixc(C_[i]*.45,C_[i],ss(.25,.85,d))*(1+.2*nz(Q,60))[:,None]
    return Piece(join(O),1,f,.8,lo=join(LO),w=wf,bump=None)
def c_vedova():
    """LA VEDOVA: compra ogni giorno lo stesso mazzo di crisantemi in offerta. Non ricorda piu' per chi."""
    L=vecchio('female','caucasian',25,weight=-.6,age=.95,hair=None,brow=7,lips=(.80,.64,.66),morph={'lr:cheek/cheek-volume-decr':.95}); P=spento(L.flesh(),pale=.52,occhi=.6,cavo=.7,seed=25); G_,o=cappotto(L,'#1d1b1d',.26,.16,.020,pat=liso(TW,.3,.8),ys=(1.36,1.27,1.18,1.09,1.0,.91,.82,.73,.64,.55)); G_+=[neckpiece(L,'#111012',[o],drop=.03,open=.45),*shoes('#121011','#080607',.95,'dress')]
    lace=lambda P,N,C:C*(1+1.1*((np.sin(P[:,1]*260)*np.sin(np.arctan2(P[:,2],P[:,0])*34))>.55))[:,None]; P.append(foulard(L,'#1b181b',lace,.055,.98,.7)); P.append(cloak(L,4.62,1.66,1.475,.62,.034,None,'#161416',hem=.05,seed=3,folds=1.,tris=1300,wearn=.4))
    # mazzolino appassito appuntato al petto e medaglione con la foto
    T=TT_(o); c=(.105,1.275); rs=np.random.RandomState(1); S_=[(V3(c[0]+.026*math.cos(a)*k,c[1]+.026*math.sin(a)*k,front(T,c[0]+.026*math.cos(a)*k,c[1]+.026*math.sin(a)*k,.016)),V3(.25*math.cos(a)*k,.25*math.sin(a)*k,1)/1.03) for a,k in[(0,0)]+[(i*1.05,1) for i in range(6)]]; P.append(fiori(S_,('#d9d2bd','#c9b04a','#b58f9a'),.021,L.near,1)); st=[tube([(c[0]+.01*i,c[1]-.015,front(T,c[0]+.01*i,c[1]-.015,.008)),(c[0]+.012*i,c[1]-.075,front(T,c[0]+.012*i,c[1]-.075,.008)),(c[0]+.020*i,c[1]-.12-.01*abs(i),front(T,c[0]+.02*i,c[1]-.12,.006))],[.0026,.0024,.0016],n=5,smooth=8) for i in(-2,-1,0,1,2)]; P.append(Piece(join(st),260,flat('#4a4a26'),.8,w=L.near,bump=None))
    g=textimg(200,260,'#8f8468',[('#rect',0,0,200,260,'#a39878')]); bx,by=-.0,1.225; bz=front(T,bx,by,.006); P.append(Piece(join([ell((bx,by,bz),(.017,.022,.005),lev=3)]+[tube([(s*.004,by+.022,bz),(s*.055,1.34,front(T,s*.055,1.34,.006)),(s*(L.nr+.022),1.462,L.nz+.050)],.0014,n=5,smooth=12) for s in(1,-1)]),260,lambda Q,N:mixc(mixc(np.tile(lin('#8a7436'),(len(Q),1)),lin('#b0a58a'),(np.hypot((Q[:,0]-bx)/.013,(Q[:,1]-by)/.017)<1)*1.),lin('#2c2620'),(np.hypot((Q[:,0]-bx)/.0055,(Q[:,1]-by-.003)/.007)<1)*.9+(np.hypot((Q[:,0]-bx)/.010,(Q[:,1]-by+.013)/.007)<1)*.8),.35,metal=.4,w=L.near,bump=None)); return finish(L,P,G_,CURVO(.48))
def c_reclamo():
    """IL RECLAMO: vuole parlare col direttore. Ha la pratica in tasca e nessuno allo sportello."""
    L=vecchio('male','caucasian',26,age=.76,weight=.05,red=.8,tint=(1.03,.86,.79),eye='brown',morph={'ex:mouth-open':.30,'ex:eyebrows-*-down':.25,'ex:eyebrows-*-inner-up':.20}); P=spento(L.flesh(),pale=.34,seed=26); bd=SK(); ed=lambda q:.006+.085*max(0,(q-1.10)/.36)
    G_,o=giacca(L,'#5a5148',ed,.80,.024,.03,liso(tartan('#6d6354','#3a332c',90.)),34,.68); T=TT_(o); G_+=[calzoni('#3e3a36',bd,liso('#3e3a36')),camicia('#b9b39c',lambda P,N,C:mixc(C,C*V3(.60,.42,.30),.7*gb(P,(-.02,1.19,.12),(.025,.04,.1)))),bottoni((.96,1.05)),neckpiece(L,'#b9b39c',drop=.034,open=.50),tie(L,'#6b1f1c','#a98a42',1.13,.020),*shoes('#2c1d15','#120b07',1.,'dress')]
    im=np.concatenate([textimg(220,300,b,[('RECLAMO',110,40,40,'#7d1614'),('N. '+n,110,90,34,'#2a211a')]+[('#rect',24,130+28*i,196-30*(i%3),138+28*i,'#8a8068') for i in range(5)]) for n,b in(('4417','#cfc6ad'),('4418','#d6d0c0'),('4419','#c4b88f'))],1); P.append(tasca(L,o,im,3,.115,1.215,5,.070,.105,3)); P.append(tasca(L,o,im,3,-.125,.90,4,.095,.135,4)); P.append(occhiali(L,'#1c1816',.0250,.0180,3.4,.0030)); return finish(L,P,G_,CURVO(.28))
def c_gattara():
    """LA GATTARA: parla coi gatti del parcheggio. I gatti se ne sono andati, lei continua."""
    L=vecchio('female','caucasian',27,hair=None,weight=-.20,eye='bluegreen',brow=7,morph={'nose/nose-scale-vert-incr':.2}); hv=L.bv(); L.P.append(Cards(L.h,hv,roots(L,480,lambda P:scalp_line(L,P),1),lambda p,n:n*.7+V3(np.sign(p[0])*.4,-.55,-.3),lambda p:.13+.05*ss(L.ey+.02,L.top,p[1]),'#9a9590',width=.020,lift=.75,seg=7,grav=.85,curl=.8,off=(.002,.014),seed=2,grey=.3)); P=spento(L.flesh(),seed=27)
    peli=lambda P,N,C:mixc(C,lin('#c9bfae'),.65*((np.abs(np.sin(P[:,0]*310+9*nz(P,30))*np.sin(P[:,1]*140+11*nz(P,24)))>.93)&(nz(P,7)>-.05))); G_,o=cappotto(L,'#4f5a48',.42,.14,.022,pat=liso(misto(tartan('#6d6a4a','#7d4a2d',38.),peli,toppa(.12,.70,.030,'#7d4a2d')))); G_+=[neckpiece(L,'#3c4538',[o],drop=.06,open=.45),*shoes('#4a3a2c','#1d150f',1.,'dress')]
    # sciarpa di lana fatta a mano e una scatoletta aperta che sporge dalla tasca
    ph=np.linspace(0,2*np.pi,44); sc=[tube([((L.nr+q)*math.cos(a),y+.012*math.sin(a),L.nz-.002+(L.nr+q)*math.sin(a)) for a in ph],.021,n=10) for q,y in((.036,1.462),(.028,1.490))]+[tube([(.055,1.45,front(TT_(o),.055,1.44,.018)),(.066,1.33,front(TT_(o),.066,1.33,.014)),(.060,1.17,front(TT_(o),.060,1.17,.014)),(.072,1.02,front(TT_(o),.072,1.02,.014))],[.022,.026,.028,.026],n=10,flat=.42,smooth=22,up=(0,0,1))]; P.append(loosen(Piece(join(sc),760,fabric('#7a5a3a',.4,12,lambda P,N,C:mixc(C,lin('#a8967a'),(np.sin(P[:,1]*170+P[:,0]*30)>.35)*.7)),.95,w=L.near,bump=(360,.7)),1.3,1.0,.05)); return finish(L,P,G_,CURVO(.46))
def c_assaggi():
    """L'ASSAGGIATORE: pranza di campioni omaggio. Il banco degli assaggi ha chiuso, il tovagliolo e' rimasto."""
    L=vecchio('male','african',28,weight=.55,muscle=-.2,age=.78,eye='brown',scalp='#4a443f',hair='#8a8378',arms=.30,eyetint=(1.02,1.0,.92),morph={'neck/neck-double-incr':.7,'lr:cheek/cheek-volume-decr':.35}); P=spento(L.flesh(),pale=.24,macchie=.3,seed=28); bd=SK(); sh=shirt('#5d6a48',bd,sleeve=.335,hem=.885,off=.016,wear=.3,pat=liso(righe('#b5a06a',150,1,.55)),frames=34,hole=(.008,1.44)); tr=calzoni('#6b5f4a',bd,liso('#6b5f4a'),top=.96); over(sh.hi,[tr.hi],1.0); G_=[sh,tr,neckpiece(L,'#46512f',drop=.03),*shoes('#3a2a1c','#17100b',1.05,'dress')]; T=TT_(sh.hi)
    bi=patch(T,(0,1.27,0),(0,0,-1),.105,.150,.006,.002,n=30,round_=.35)[0]; bc=lambda P,N,C:mixc(mixc(C,lin('#7d1614'),((np.sin(P[:,0]*170)>0)^(np.sin(P[:,1]*170)>0))*.55),lin('#5a3a1c'),.7*ss(.1,.4,nz(P,14,3.))); P.append(loosen(Piece(solid(bi,.003,1.,0),260,fabric('#c9c2ae',.2,12,bc),.9,w=L.near,bump=(520,.3)),1.36,1.12,.04)); my=L.h.nose[1]-.043; z=surfz(L,.012,my); P.append(Piece(tube([(.010,my,z-.006),(.030,my-.004,z+.045)],[.0016,.0008],n=6),30,flat('#b39a6a'),.8,w=w_head,bump=None)); return finish(L,P,G_,CURVO(.32),)
# ---------------------------------------------------------------- mini boss: i colleghi
def b_nando():
    """NANDO, BANCO SALUMI: legato come un arrosto, l'affettatrice al posto della mano."""
    L=Look(('middleage','caucasian','male'),'brown',9,'#2a1d14',arms=.68,red=.8,bags=.95,stubble=.6,tint=(1.04,.86,.80),sallow=.1,seed=60,scalp='#2a211c',sex='male',age=.45,weight=1.,muscle=.6,height=.5,morph={**TIRED,'head/head-fat-incr':.9,'neck/neck-double-incr':.9,'stomach/stomach-pregnant-incr':.5,'nose/nose-volume-incr':.4,'chin/chin-width-incr':.4,'ex:eye-*-closure':.28}); eyes_at(L)
    gr=lambda P,N,C:mixc(mixc(C,C*V3(.45,.36,.34),.6*ss(.1,.4,nz(P,9,4.))),lin('#2a0806'),.75*ss(.18,.40,nz(P,11,9.)+.25*nz(P,45)+.25*ss(1.3,1.0,P[:,1])*(P[:,2]>0))); P=cursed(L.flesh(False),.5,.7,.3)+gloves(L.h,'#8d9290','#6d7072')+uniform(L,.3,'#3a3c40',gr); P+=wear(L,[lumbar([L.sw.hi],1.0,'#2a1512')])
    # rete elastica da arrosto: losanghe che segnano la carne
    hm=headmesh(L); T=tree(hm); y0,y1=L.h.chin-.035,L.top; NT=[]; ce=lambda y:V3(0,y,L.hz)
    def hit(a,y): 
        d=V3(math.sin(a),0,math.cos(a)); o=ce(min(y,L.top-.03)); d2=V3(d[0]*math.cos(max(0,(y-L.top+.03)*22)),math.sin(max(0,(y-L.top+.03)*22)),d[2]*math.cos(max(0,(y-L.top+.03)*22))); q=o+d2*.4
        for t in T:
            g=t.ray_cast(Vector((q[0],-q[2],q[1])),Vector((-d2[0],d2[2],-d2[1])),.42)[0]
            if g is not None: return V3(g[0],g[2],-g[1])+d2*.0025
        return o+d2*.09
    for k in range(18):
        for s in(1,-1): NT.append([hit(k/18*2*np.pi+s*t*1.9,y0+(y1+.045-y0)*t) for t in np.linspace(0,1,34)])
    P.append(Piece(join([tube(q,.0021,n=4) for q in NT]),2600,flat('#b9b09a'),.85,w=w_head,bump=None)); P.append(Piece(join([ell((0,L.top+.028,L.hz),(.020,.030,.020)),tube([(0,L.top+.03,L.hz),(.012,L.top+.09,L.hz-.02),(.035,L.top+.12,L.hz-.05)],.006,n=7,smooth=8)]),220,flat('#a89c80'),.85,w=w_head))
    b0=[p for p in P if getattr(p,'image',None)][0]; nk=np.concatenate(NT); from scipy.spatial import cKDTree
    kt=cKDTree(nk); c0=b0.color; b0.color=lambda Q,N:mixc(c0(Q,N),c0(Q,N)*V3(.62,.30,.28),.8*ss(.012,.002,kt.query(Q)[0])); displace(b0.hi,lambda Q:.0050*ss(.002,.020,kt.query(Q)[0])*(Q[:,1]>L.h.chin-.03)*(np.hypot(np.abs(Q[:,0])-L.e[0],Q[:,1]-L.e[1])>.024)); near=L.near
    # salumi appesi alle spalle e alla schiena
    SA=[];ST=[];CC=[]; rs=np.random.RandomState(4)
    for x,z,l,r,c in((.20,.055,.24,.036,0),(.265,-.02,.30,.030,1),(.17,-.17,.42,.052,2),(.05,-.205,.50,.045,0),(-.08,-.205,.40,.060,2),(-.20,-.16,.36,.038,1),(-.24,.045,.22,.033,0),(-.29,-.05,.27,.030,1)):
        tp=V3(x,1.475 if abs(x)<.22 else 1.455,z); b=tp-V3(0,.10,0); e_=b-V3(rs.uniform(-.02,.02),l,rs.uniform(-.01,.02)); t=np.linspace(0,1,11); SA.append(tube([b*(1-q)+e_*q for q in t],r*np.sqrt(np.clip(1-np.abs(2*t-1)**(5 if c<2 else 2.4),.02,1))*(1 if c<2 else .7+.6*t),n=14)); CC.append((b*.5+e_*.5,('#6d2a20','#8a5a4a','#a8785a')[c])); ST.append(tube([(x*.7,1.49,-.05),tp,b+V3(0,.004,0)],.0028,n=5,smooth=8)); ST+=[tube([(b*(1-q)+e_*q)+r*1.02*V3(math.cos(a),0,math.sin(a)) for a in np.linspace(0,6.283,13)],.0018,n=4) for q in(.2,.4,.6,.8)]
    A=np.array([a for a,_ in CC]); B_=np.array([lin(b) for _,b in CC]); wsal=lambda Q:near(np.stack([Q[:,0],np.full(len(Q),1.43),np.clip(Q[:,2],-.12,.04)],1)); P.append(Piece(join(SA),1500,lambda Q,N:mixc(mixc(B_[(((Q[:,None]-A[None])*V3(1,.05,1))**2).sum(2).argmin(1)],lin('#c9c2b0'),.8*ss(.05,.35,nz(Q,34))),lin('#2a0d0a'),.5*ss(.1,.4,nz(Q,12,5.))),.45,w=wsal,bump=(300,.3))); P.append(Piece(join(ST),700,flat('#b9b09a'),.85,w=wsal,bump=None))
    # affettatrice sull'avambraccio destro
    c=V3(-.800,1.44,.10); bl=tube([c+V3(-.010,0,0),c+V3(-.004,0,0),c+V3(.004,0,0),c+V3(.010,0,0)],[.225,.236,.236,.225],n=64,up=(0,1,0)); sb=lambda Q,N:mixc(steel_('#aab0b0')(Q,N),lin('#3a0a08'),.8*ss(.10,.24,np.hypot(Q[:,1]-c[1],Q[:,2]-c[2])*.6+.5*nz(Q,12)+.0)); hs=[tube([c+V3(.012,0,0),c+V3(.050,0,0),c+V3(.075,0,0)],[.085,.080,.050],n=28,up=(0,1,0)),tube([c+V3(.02,.246*math.cos(a),.246*math.sin(a)) for a in np.linspace(-.6,3.0,26)],.014,n=8,flat=1.4,up=(1,0,0)),rbox((-.700,1.44,.02),(.060,.062,.095),.018),tube([(-.62,1.50,-.05),(-.70,1.53,.03),c+V3(.05,.06,-.02)],.016,n=10,smooth=10),ell(c+V3(-.014,0,0),(.012,.030,.030))]
    wr=lambda Q:np.tile(w_bone('lowerarm_r')(Q[:1])*.35+w_bone('hand_r')(Q[:1])*.65,(len(Q),1)); P.append(Piece(bl,360,sb,.22,metal=.9,w=wr,bump=None)); P.append(Piece(join(hs),900,rust('#8c1a1b',.55),.4,metal=.25,w=wr,bump=None)); return warp(P,compose(swell(1,1.45,.40),hump(.55,.6,.5)))
def steel_(h): a=lin(h); return lambda P,N:np.tile(a,(len(P),1))*(1+.18*nz(P*V3(1,6,1),40)-.12*(np.sin(np.hypot(P[:,1]-1.44,P[:,2]-.10)*900)>.6))[:,None]
def b_wanda():
    """WANDA, TURNO DI NOTTE: lava lo stesso metro di pavimento dal 1998. Respira solo candeggina."""
    L=Look(('middleage','african','female'),'brown',12,'#17100c',arms=.68,red=.1,bags=.9,tint=(1.28,1.14,1.04),lips=(.95,.75,.72),seed=61,scalp='#8a8270',lash='#120c09',sex='female',race='african',age=.5,weight=.25,muscle=.35,height=.35,morph={**TIRED,'lr:cheek/cheek-bones-incr':.4}); eyes_at(L); hv=L.bv(); wet=lambda P,N,C:mixc(mixc(C,C*.45,.8*ss(1.12,.93,P[:,1]+.05*nz(P,9))),lin('#c9a9a0'),.55*ss(.22,.38,nz(P,8,6.))); P=cursed(L.flesh(False),.35,.8,.35,ink=(.5,.42,.44))+gloves(L.h,'#b59a2a','#a3891f')+uniform(L,.35,'#2c313a',wet); near=L.near
    # la testa e' un mocio: frange bagnate fin sulle spalle
    rs=np.random.RandomState(2); FR=[]; R=[q for q in roots(L,900,lambda P:scalp_line(L,P),1,edge=.6)][:135]
    for p,n in R:
        side=np.sign(p[0]+1e-6); f=p[2]>.045; l=rs.uniform(.24,.42)*(1 if not f else .55); q=p+n*.004; pt=[p.copy()]; d=n*1.1+V3(0,.25,0)+rs.normal(0,.15,3)
        for i in range(9): d=d*.62+V3(side*.10*(1 if f else .35),-.62,(.10 if f else -.14)); q=q+d/np.linalg.norm(d)*l/9; hit=hv.find_nearest(Vector(q.tolist())); loc,no=np.array(hit[0]),np.array(hit[1]); s_=(q-loc)@no; q=q+no*max(0,.012-s_) if s_<.012 else q; q=q if q[1]>1.47 or not(abs(q[0])<.2) else V3(q[0],q[1],q[2]+(.022 if q[2]>0 else -.022)); pt.append(q.copy())
        FR.append((pt,rs.uniform(.0065,.0095)))
    fr=join([tube(p,np.linspace(r,r*.8,len(p)),n=7,smooth=18) for p,r in FR]); lo=join([tube(p[::2],r*1.08,n=3) for p,r in FR]); displace(fr,lambda P:.0012*np.sin(P[:,1]*900+P[:,0]*500)); P.append(Piece(fr,1,lambda Q,N:mixc(mixc(np.tile(lin('#a39a82'),(len(Q),1)),lin('#3a3226'),.85*ss(1.62,1.36,Q[:,1]+.05*nz(Q,12))),lin('#6d7a5a'),.3*ss(0,.4,nz(Q,9)))*(1+.25*np.sin(Q[:,1]*900+Q[:,0]*500))[:,None],.85,lo=lo,w=lambda Q:w_head(Q)*ss(1.40,1.54,Q[:,1])[:,None]+near(np.stack([np.clip(Q[:,0],-.15,.15),np.full(len(Q),1.44),Q[:,2]],1))*(1-ss(1.40,1.54,Q[:,1]))[:,None],bump=None,dens=.8)); loosen(P[-1],1.62,1.28,.10); P.append(Piece(tube([(0,L.top-.012,L.hz),(0,L.top+.030,L.hz),(0,L.top+.085,L.hz-.004)],[.055,.045,.022],n=18),160,rust('#8c1a1b',.4),.45,w=w_head,bump=None))
    # respiratore collegato alle taniche
    ny=L.h.nose[1]; z=L.h.nose[2]; ms=[ell((0,ny-.020,z-.018),(.040,.044,.040)),tube([(0,ny-.030,z+.010),(0,ny-.032,z+.040)],[.022,.024],n=18)]+[tube([(s*.030,ny-.030,z-.005),(s*.062,ny-.036,z+.016)],[.021,.026],n=18) for s in(1,-1)]; P.append(Piece(join(ms),620,rust('#23262a',.2),.55,w=w_head,bump=None)); fl=[tube([(s*.0625,ny-.036,z+.016),(s*.070,ny-.037,z+.020)],.024,n=16) for s in(1,-1)]; P.append(Piece(join(fl),120,flat('#b08a1e'),.6,w=w_head,bump=None))
    hs=[tube([(s*.050,ny-.045,z+.004),(s*.120,ny-.115,z+.010),(s*.185,1.42,.060),(s*.205,1.43,-.09),(s*.105,1.40,-.20)],.0125,n=10,smooth=60) for s in(1,-1)]; h_=join(hs); displace(h_,lambda P:.0022*np.sin(np.linalg.norm(P*V3(1,1.3,1.1),axis=1)*620)); P.append(Piece(h_,700,flat('#33373a'),.6,w=lambda Q:w_head(Q)*ss(1.50,1.60,Q[:,1])[:,None]+w3(Q)*(1-ss(1.50,1.60,Q[:,1]))[:,None],bump=None))
    im=textimg(420,420,'#b9b7a6',[('CANDEGGINA',210,120,60,'#1f3f6a'),('PURA',210,210,84,'#7d1614'),('#rect',40,280,380,300,'#1f3f6a'),('NON RESPIRARE',210,350,44,'#1d1a17')]); TK=[]; 
    for s in(1,-1): TK+=[rbox((s*.092,1.24,-.265),(.080,.185,.078),.030,(0,0,s*2),4),tube([(s*.092,1.42,-.265),(s*.092,1.462,-.265)],[.026,.028],n=16)]
    tk=join(TK); 
    def tc(Q,N): s=np.sign(Q[:,0]); u=np.clip(((Q[:,0]-s*.092)/-.15+.5)*419,0,419).astype(int); v=np.clip((.5-(Q[:,1]-1.24)/.30)*419,0,419).astype(int); C=np.where(((N[:,2]<-.6)&(np.abs(Q[:,1]-1.24)<.15))[:,None],im[v,u],lin('#a9a897')); C=np.where((Q[:,1]>1.425)[:,None],lin('#7d1614'),C); return mixc(C,lin('#4a4632'),.55*ss(.05,.35,nz(Q,11)))
    P.append(Piece(tk,620,tc,.4,w=w3,bump=None)); st=[ribbon([L.sw.hi],lambda t,s=s:(s*(.40+t*2.3),1.455-.34*math.sin(math.pi*min(1,t))**.8),.030,.006,n=46,m=4,thick=.003)[0] for s in(1,-1)]; P.append(Piece(join(st),520,fabric('#1d1e20',.3,20),.8,w=near,bump=None))
    # spazzole rotanti al posto dei piedi: ognuna sta tutta dalla sua parte (mai oltre x=0), o i triangoli a cavallo dei due piedi si stirano a ogni passo
    lg=lambda Q:np.where((Q[:,0]>0)[:,None],w_bone('foot_l')(Q),w_bone('foot_r')(Q)); BR=[]; BL=[]
    for s in(1,-1):
        c=V3(s*.124,0,.02); BL.append(tube([c+V3(0,.055,0),c+V3(0,.085,0),c+V3(0,.10,0)],[.104,.098,.056],n=36,up=(0,0,1)))
        for i in range(90): a=i*2.399; r=.036+.062*math.sqrt(i/90); BR.append(tube([c+V3(r*math.cos(a),.060,r*math.sin(a)),c+V3((r+.018)*math.cos(a),.004,(r+.018)*math.sin(a))],[.0062,.0075],n=5))
    P.append(Piece(join(BL),260,rust('#8c1a1b',.5),.45,w=lg,bump=None)); lo=join([tube([V3(s*.124,.060,.02),V3(s*.124,.004,.02)],[.101,.119],n=26,up=(0,0,1)) for s in(1,-1)]); P.append(Piece(join(BR),1,lambda Q,N:mixc(np.tile(lin('#3f5a6a'),(len(Q),1)),lin('#17140f'),ss(.04,.0,Q[:,1])*.8),.9,lo=lo,w=lg,bump=None)); return warp(P,compose(hump(.6,.7,.6),swell(-1,1.2),swell(1,1.2)))
def b_ivo():
    """IVO, IL CARRELLISTA: non scende dal muletto dal 1998. Il muletto, da un po', non c'e' piu'."""
    L=Look(('middleage','caucasian','male'),'blue',9,'#3a2a1c',arms=.68,red=.5,bags=.9,stubble=.75,beard='#4a3a2c',seed=62,scalp='#33271d',sex='male',age=.4,weight=.45,muscle=.9,height=.6,morph={**TIRED,'chin/chin-width-incr':.6,'chin/chin-prominent-incr':.4,'nose/nose-hump-incr':.4,'neck/neck-scale-horiz-incr':.5}); eyes_at(L); hv=L.bv(); L.P.append(Cards(L.h,hv,roots(L,260,lambda P:scalp_line(L,P),1),lambda p,n:V3(0,-.4,-.9),.018,'#3a2a1c',width=.010,lift=.2,seg=3,grav=.2,off=(.001,.004),seed=1)); P=cursed(L.flesh(False),.45,.75,.4)+gloves(L.h,'#3a3c40','#17181a')+uniform(L,.35,'#2a2c30',lambda P,N,C:mixc(C,C*V3(.35,.32,.32),.75*ss(.10,.38,nz(P,9,4.)))); P+=wear(L,[lumbar([L.sw.hi],1.0),*kneepads(tree(L.tr.hi))]); near=L.near
    yb=lambda Q,N:mixc(mixc(np.tile(lin('#b0861a'),(len(Q),1)),lin('#17181a'),(np.sin((Q[:,0]+Q[:,1]+Q[:,2])*62)>.25)*1.),lin('#4a2413'),.6*ss(.08,.35,nz(Q,18))); X=.235; top_=1.93
    cg=[tube([(s*X,1.16,-.19),(s*X,1.50,-.215),(s*(X-.01),top_-.03,-.19),(s*(X-.02),top_,.10),(s*(X-.03),top_-.05,.215)],.0165,n=10,smooth=26) for s in(1,-1)]+[tube([(-X+.02,top_+.004,z),(X-.02,top_+.004,z)],.011,n=8) for z in(-.15,-.08,-.01,.06,.13,.20)]+[tube([(-X,1.22,-.19),(X,1.22,-.19)],.0165,n=10),tube([(-X,1.48,-.213),(X,1.48,-.213)],.0165,n=10)]; P.append(Piece(join(cg),1500,yb,.42,metal=.2,w=w3,bump=None))
    ma=[rbox((s*.075,1.42,-.265),(.018,.52,.026),.005) for s in(1,-1)]+[tube([(0,.98,-.262),(0,1.70,-.262)],.026,n=14),tube([(0,1.66,-.262),(0,1.92,-.262)],.016,n=12)]; P.append(Piece(join(ma),420,rust('#33363a',.6),.35,metal=.8,w=w3,bump=None)); ch=[tube([V3(s*.045,.96+i*.030,-.292)+V3((.008 if i%2 else .002)*math.cos(b),.017*math.sin(b),(.002 if i%2 else .008)*math.cos(b)) for b in np.linspace(0,6.283,7)],.0028,n=4) for s in(1,-1) for i in range(32)]; P.append(Piece(join(ch),900,rust('#6d7072',.7),.4,metal=.8,w=w3,bump=None))
    bc=V3(0,top_+.020,.02); P.append(Piece(tube([bc,bc+V3(0,.022,0)],.045,n=20,up=(0,0,1)),90,flat('#17181a'),.6,w=w3,bump=None)); P.append(Piece(tube([bc+V3(0,.022,0),bc+V3(0,.070,0),bc+V3(0,.090,0)],[.038,.036,.020],n=20,up=(0,0,1)),160,lambda Q,N:np.tile(lin('#ff8a14'),(len(Q),1))*(1-.35*(np.sin(np.arctan2(Q[:,0],Q[:,2])*16)>.3))[:,None],.15,w=w3,bump=None,kind='eyes'))
    ed_=[mirx(ell((L.hw+.016,L.ey-.012,L.hz),(.020,.040,.033))),tube([((L.hw+.020)*math.cos(a),L.ey-.012+(L.top-L.ey+.032)*math.sin(a),L.hz) for a in np.linspace(0,np.pi,24)],.0065,n=8,flat=.6)]; P.append(Piece(join(ed_),420,rust('#8c1a1b',.3),.4,w=w_head,bump=None))
    # volante nello sterno, cicalino di retromarcia al posto della bocca
    T=L.sw.tree; zc=front(T,0,1.20,0); c=V3(0,1.205,zc+.075); ax=V3(0,.55,.83); u=V3(1,0,0); v=np.cross(ax,u); sw=[tube([c+.128*(math.cos(a)*u+math.sin(a)*v) for a in np.linspace(0,6.283,37)],.0125,n=9)]+[tube([c-ax*.012,c+.122*(math.cos(a)*u+math.sin(a)*v)],[.012,.009],n=8) for a in(.5,2.64,4.71)]+[tube([c-ax*.16,c-ax*.02],[.030,.022],n=12),tube([c-ax*.022,c+ax*.010],.036,n=18)]; P.append(Piece(join(sw),900,rust('#1b1c1f',.25),.5,w=w3,bump=None))
    vn=[]; rs=np.random.RandomState(2)
    for a in np.linspace(0,6.283,14)[:-1]:
        pt=[]; aa=a
        for t in np.linspace(0,1,6): r_=.022+t*rs.uniform(.09,.13); aa+=rs.uniform(-.16,.16); x,y=r_*math.cos(aa),1.13+r_*math.sin(aa); pt.append((x,y,front(T,x,y,.001)))
        vn.append(tube(pt,np.linspace(.010,.0015,6),n=6,smooth=12))
    P.append(Piece(join(vn),760,lambda Q,N:mixc(np.tile(lin('#2a1a14'),(len(Q),1)),lin('#6b3a2a'),ss(-.1,.4,nz(Q,40))),.35,w=w3,bump=None)); my=L.h.nose[1]-.041; z=surfz(L,0,my); sp=tube([(0,my,z-.018),(0,my,z+.010),(0,my,z+.013)],[.036,.036,.031],n=30,up=(0,1,0)); sub(sp,2); P.append(Piece(sp,220,lambda Q,N:mixc(mixc(np.tile(lin('#25272a'),(len(Q),1)),lin('#050506'),((np.sin(Q[:,0]*900)*np.sin((Q[:,1]-my)*900)>.25)&(N[:,2]>.6)&(np.hypot(Q[:,0],Q[:,1]-my)<.027))*1.),lin('#6b3a1c'),.6*ss(.12,.4,nz(Q,40))),.45,metal=.4,w=w_head,bump=None,dens=1.8)); P.append(Piece(join([ell((.0335*math.cos(a),my+.0335*math.sin(a),surfz(L,.0335*math.cos(a),my+.0335*math.sin(a))+.010),(.0045,.0045,.005),lev=2) for a in(.78,2.35,3.93,5.5)]),120,rust('#a7abaa',.5),.3,metal=.9,w=w_head,bump=None))
    for sd,s in(('l',1),('r',-1)):                # forche: due denti per braccio, in avanti dal pugno
        fk=[]
        for dx in(-.052,.052): x=s*.805+dx; fk.append(loft([np.array([(x-w_,1.44-.030-h_,z),(x+w_,1.44-.030-h_,z),(x+w_,1.44-.030+h_,z),(x-w_,1.44-.030+h_,z)]) for z,w_,h_ in((-.03,.030,.014),(.05,.030,.013),(.45,.028,.010),(.72,.024,.006),(.80,.014,.003))],(1,1))); fk.append(rbox((x,1.44+.055,-.030),(.030,.105,.013),.004))
        fk+=[rbox((s*.805,1.44+.10,-.052),(.105,.020,.014),.005),rbox((s*.805,1.44+.0,-.052),(.105,.020,.014),.005),tube([(s*.62,1.47,-.07),(s*.74,1.49,-.085),(s*.805,1.50,-.06)],.020,n=10,smooth=8)]; w_=lambda Q,b='hand_'+sd:np.tile(w_bone(b)(Q[:1]),(len(Q),1)); P.append(Piece(join(fk),520,lambda Q,N:mixc(np.tile(lin('#4a4d50'),(len(Q),1)),lin('#a5a9a9'),.9*ss(.30,.75,Q[:,2]))*(1+.25*nz(Q,26))[:,None]*(1-.5*ss(.15,.4,nz(Q,14)))[:,None],.35,metal=.85,w=w_,bump=None))
    return warp(P,compose(swell(1,1.30,.36),swell(-1,1.30,.36),hump(.35,.7,.6)))
# ---------------------------------------------------------------- secondo responsabile
def b_righetti():
    """DOTT. RIGHETTI, RISORSE UMANE: archivia le persone. Il tritadocumenti non e' piu' accanto alla scrivania."""
    L=Look(('middleage','caucasian','male'),'grey',8,'#4a4038',arms=.68,red=.1,bags=1.,tint=(.98,.94,.90),sallow=.55,lips=(.85,.74,.74),seed=63,scalp='#4a4038',sex='male',age=.6,weight=-.75,muscle=-.2,height=.9,morph={**TIRED,'lr:cheek/cheek-volume-decr':.9,'lr:cheek/cheek-bones-incr':.5,'nose/nose-scale-vert-incr':.4,'nose/nose-width2-decr':.4,'ex:eye-*-closure':.25}); eyes_at(L); L.line=(0,.012,.002); hv=L.bv(); fl=lambda p,n:V3(.9*(1 if p[0]>-.022 else -.6),-.15-.5*(p[1]<L.ey+.05),-.5); L.P.append(Cards(L.h,hv,roots(L,420,lambda P:scalp_line(L,P,*L.line),1,edge=.7),fl,lambda p:.055+.06*ss(L.ey+.05,L.ey+.09,p[1]),'#3f362f',width=.014,lift=.02,seg=7,grav=.2,off=(.0015,.006),seed=3,tight=4.,grey=.3)); P=cursed(L.flesh(),.6,.95,.65,(.88,.88,.82)); P+=uniform(L,.05,'#24262c'); near=L.near; T=L.sw.tree
    ed=lambda q:.070+.030*max(0,(q-1.10)/.36)+.03*max(0,(1.0-q)/.2); G_,o=giacca(L,'#3a3f49',ed,.70,.036,.05,lambda P,N,C:C*(1+.28*(np.sin(P[:,0]*520)>.93)+.12*nz(P,300))[:,None],36,.672,.006,.046,tris=1700,wear_=.1); over(G_[0].hi,[L.sw.hi],1.40,.010); G_[0]=loosen(Piece(G_[0].hi,1700,G_[0].color,.92,w=G_[0].w,bump=G_[0].bump),1.05,.70,.08); P+=wear(L,G_)+wear(L,[tie(L,'#7d1614','#c9bd97',1.10,.034)])
    ny=L.h.nose[1]; my=ny-.042; z=surfz(L,0,my); bx=[rbox((0,my+.002,z-.016),(.058,.024,.030),.008,(0,0,0),4),rbox((0,my+.030,z-.022),(.050,.006,.022),.004)]+[ell((s*.052,my+.004,z+.012),(.006,.006,.004),lev=2) for s in(1,-1)]; P.append(Piece(join(bx),360,rust('#33363b',.25),.4,metal=.35,w=w_head,bump=None)); tt=[tube([(x,my+s*.010,z+.013),(x,my-s*.002,z+.017)],[.0036,.0008],n=5) for x in np.linspace(-.042,.042,17) for s in(1,-1)]; P.append(Piece(join(tt),420,flat('#a5a9a9'),.25,metal=.9,w=w_head,bump=None))
    rs=np.random.RandomState(6); im=textimg(64,512,'#cfc9b8',[('CONTRATTO',32,40+60*i,16,'#3a3632') for i in range(8)]); CD=[(V3(x,my-.006,z+.006-.012*(i%2)),V3(rs.uniform(-.2,.2),.15,1),V3(rs.uniform(-.12,.12),-1,.18)) for i,x in enumerate(np.linspace(-.044,.044,34))]; P.append(cardset(CD,im,1,.0062,.24,-.10,2,wf=lambda Q:w_head(Q)*ss(1.42,1.55,Q[:,1])[:,None]+near(np.stack([Q[:,0]*0,np.full(len(Q),1.40),np.full(len(Q),.05)],1))*(1-ss(1.42,1.55,Q[:,1]))[:,None],dens=.9))
    e=L.e; gz=surfz(L,e[0],e[1]+.022)+.010; P.append(Piece(join([mirx(tube([(e[0]+.022*k_,e[1]+.013*j_-.002,gz) for k_,j_ in((-1,1),(1,1),(1,-1),(-1,-1),(-1,1))],.0020,n=6)),tube([(-(e[0]-.022),e[1]+.004,gz),(e[0]-.022,e[1]+.004,gz)],.0018,n=6),mirx(tube([(e[0]+.022,e[1]+.006,gz),(L.hw+.010,e[1]+.006,.05),(L.hw+.012,e[1]+.004,.01)],.0018,n=6,smooth=8))]),420,flat('#8a8d8f'),.25,metal=.9,w=w_head,bump=None))
    # cassetti d'archivio che si aprono dal costato
    zf=front(T,0,1.10,0); bel=lambda Q:np.tile(.6*w_bone('spine_02')(Q[:1])+.4*w_bone('spine_01')(Q[:1]),(len(Q),1)); DR=[];FO=[]; imf=np.concatenate([textimg(256,200,c,[('#rect',150,0,240,28,'#cfc8b4'),(n,195,14,18,'#1c1815'),(t,128,110,34,'#2a1d12')]) for c,n,t in(('#a08a5a','0416','CESSATO'),('#8f7a50','0418','CESSATA'),('#b09a68','0417','IN CORSO'))],1); fd=[]
    for y,d in((1.215,.05),(1.100,.150),(.985,.09)): DR+=[rbox((0,y,zf+d+.012),(.102,.052,.0065),.003),rbox((0,y-.044,zf+d*.5),(.092,.004,d*.5+.03),.002)]+[rbox((s*.093,y-.012,zf+d*.5),(.004,.036,d*.5+.03),.002) for s in(1,-1)]+[tube([(-.028,y+.002,zf+d+.020),(-.024,y+.002,zf+d+.034),(.024,y+.002,zf+d+.034),(.028,y+.002,zf+d+.020)],.0042,n=7,smooth=8),rbox((0,y+.026,zf+d+.0195),(.030,.011,.002),.001)]; fd+=[(V3(rs.uniform(-.008,.008),y-.040+rs.uniform(0,.010),zz),V3(0,.10,1),V3(0,1,-.10)) for zz in np.arange(zf+.004,zf+d,.0125)]
    P.append(Piece(join(DR),900,lambda Q,N:mixc(mixc(np.tile(lin('#6d756f'),(len(Q),1)),lin('#c9c2ae'),((np.abs(Q[:,0])<.026)&(N[:,2]>.8)&(((Q[:,1]-1.241)**2<.00008)|((Q[:,1]-1.126)**2<.00008)|((Q[:,1]-1.011)**2<.00008)))*1.),lin('#4a2413'),.55*ss(.10,.38,nz(Q,16))),.42,metal=.35,w=bel,bump=None)); P.append(cardset(fd,imf,3,.165,.095,.0,3,wf=bel,dens=.8))
    # ventaglio di cartelline sulla schiena
    FA=[]
    for r_,(n_,rad,a0) in enumerate(((13,.10,1.45),(11,.07,1.15),(8,.04,.8))):
        for a in np.linspace(-a0,a0,n_): d=V3(math.sin(a),math.cos(a)*.95+.05,-.16-.05*r_); d/=np.linalg.norm(d); FA.append((V3(0,1.30,-.185-.026*r_)+d*rad,V3(d[0]*.1,.12,-1),d))
    P.append(cardset(FA,np.concatenate([textimg(200,520,c,[('#rect',40,300,160,360,'#cfc8b4'),(n,100,330,44,'#1c1815'),('#rect',0,470,200,520,q)]) for c,n,q in(('#7a2420','0416','#c9bd97'),('#8f7a50','0231','#3a2a1c'),('#39495a','0388','#c9bd97'),('#6b6a5a','0109','#7a2420'))],1),4,.135,.46,.06,9,dens=.75)); P.append(Piece(join([tube([(0,1.18,-.17),(0,1.42,-.19)],.024,n=10),ell((0,1.30,-.20),(.075,.075,.040))]),240,rust('#4a4d50',.5),.4,metal=.7,w=w3,bump=None))
    def lungo(P): t=ss(1.47,1.55,P[:,1])*(np.abs(P[:,0])<.25)*(P[:,2]>-.17); Q=P.copy(); Q[:,1]+=.060*t; Q[:,2]+=.045*t; return Q
    return warp(P,compose(lungo,swell(1,1.10),swell(-1,1.10)))
MON.update(pensionato=c_pensionato,pensionata=c_pensionata,volantini=c_volantini,bigodini=c_bigodini,umarell=c_umarell,anguria=c_anguria,vedova=c_vedova,reclamo=c_reclamo,gattara=c_gattara,assaggi=c_assaggi,nando=b_nando,wanda=b_wanda,ivo=b_ivo,righetti=b_righetti)
