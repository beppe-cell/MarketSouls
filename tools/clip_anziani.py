"""Aggiunge ad assets/anims.glb le clip degli anziani: attese, quattro passi, colpi, dolore e caduta.

Attese, passi e caduta vengono da catture vere (tools/catture/anziani.npz, attori che recitano da anziani). I colpi sono a pose chiave, con il costruttore
di clip_critiche.py: passo corto, piedi quasi sotto il bacino, braccio che non va oltre la testa, e dopo il colpo l'equilibrio da ritrovare.
Uso: python tools/clip_anziani.py   (rifa' tutte le clip nostre)

Le catture sono orientamenti nel mondo rispetto alla posa a T, la stessa forma di clip_stanche.scrivi. Dalle misure sugli anziani: caviglia che spinge poco,
anca e ginocchio sempre un po' piegati, busto avanti, passi corti, braccia che oscillano poco.
"""
from clip_critiche import *
from scipy.spatial.transform import Slerp
from scipy.ndimage import gaussian_filter1d
Z_=np.load(H+'/catture/anziani.npz'); OSSA=[str(k) for k in Z_['ossa']]; GAMBA=Lc+Ls; SU=TW[PAR['pelvis']].inv(); I_=R.identity()
def tratto(n,a,b):
    """Orientamenti e bacino fra a e b secondi, girati verso +Z: la direzione media e la deriva lenta non ci sono piu'."""
    i,j=round(a*30),round(b*30)+1; q=R.from_quat(Z_[n+'_q'][i:j].reshape(-1,4)/32767.).as_quat().reshape(-1,len(OSSA),4); p=Z_[n+'_p'][i:j].astype(float)*GAMBA/float(Z_[n+'_g']); return q,p
def dritto(q,p,liscio=22):
    f=R.from_quat(q[:,0]).apply([0,0,1]); a=gaussian_filter1d(np.unwrap(np.arctan2(f[:,0],f[:,2])),liscio,mode='nearest'); r=R.from_rotvec(np.outer(-a,[0,1,0])); q=np.stack([(r*R.from_quat(q[:,k])).as_quat() for k in range(q.shape[1])],1)
    v=np.diff(p,axis=0,prepend=p[:1]); v=r.apply(v); h=p[:,1].copy(); p=np.cumsum(v,0); p[:,1]=h; return q,p
def fase(q,lung=.0): # quanto il piede sinistro e' davanti al destro
    k={n:i for i,n in enumerate(OSSA)}; d=[sum(R.from_quat(q[:,k[a+s]]).apply(o)[:,2] for a,o in(('thigh_',[0,-Lc,0]),('calf_',[0,-Ls,0]))) for s in 'lr']; return gaussian_filter1d(d[0]-d[1],2)
def mescola(a,b,w): # slerp per osso
    s=np.sign((a*b).sum(-1,keepdims=True)); s[s==0]=1; r=a*(1-w)+b*s*w; return r/np.linalg.norm(r,axis=-1,keepdims=True)
def anello(q,p,n,coda):
    """Chiude il giro: gli ultimi `coda` fotogrammi scivolano su quelli che precedono l'inizio. q e p hanno `coda` fotogrammi in piu' davanti."""
    N=n+1; Q=q[coda:coda+N].copy(); P=p[coda:coda+N].copy(); passo=(P[-1]-P[0]); passo[1]=0
    for i in range(coda+1): w=SS(0,1,i/coda); j=N-1-coda+i; Q[j]=mescola(Q[j],q[i],w); P[j]=P[j]*(1-w)+(p[i]+passo)*w
    v=(P[-1]-P[0])[2]; t=np.linspace(0,1,N)[:,None]; d=P[-1]-P[0]; P=P-t*d; P[:,[0,2]]-=P[:,[0,2]].mean(0); return Q,P,v
def media(q): return np.stack([R.from_quat(q[:,k]).mean().as_quat() for k in range(q.shape[1])])
def postura(q,da,a,peso):
    """Sposta la posa media di un'andatura verso un'altra, osso per osso, lasciando intatto il movimento."""
    r=q.copy()
    for k,n in enumerate(OSSA):
        w=peso(n)
        if w: d=R.from_rotvec((R.from_quat(a[k])*R.from_quat(da[k]).inv()).as_rotvec()*w); r[:,k]=(d*R.from_quat(q[:,k])).as_quat()
    return r
def stendi(q,w):
    """Ginocchia e anche meno piegate di quelle dell'attore, che recita accucciato: toglie una parte della piega media, il movimento resta."""
    m=media(q); z=np.stack([R.from_euler('YXZ',R.from_quat(m[k]).as_euler('YXZ')*[1,0 if n.startswith(('thigh','calf')) else 1,1]).as_quat() for k,n in enumerate(OSSA)]); return postura(q,m,z,lambda n:w if n.startswith(('thigh','calf')) else 0)
def stringi(q,w):
    """Porta le cosce verso il centro: tutta la gamba gira insieme attorno all'anca."""
    q=q.copy(); ix={n:i for i,n in enumerate(OSSA)}
    for s in 'lr':
        d=R.from_quat(q[:,ix['thigh_'+s]]).apply([0,-1,0]); e=d.copy(); e[:,0]*=1-w; e/=np.linalg.norm(e,axis=1)[:,None]; a=np.cross(d,e); n=np.linalg.norm(a,axis=1); r=R.from_rotvec(a/np.maximum(n,1e-9)[:,None]*np.arcsin(np.clip(n,0,1))[:,None])
        for b in('thigh_','calf_','foot_','ball_'): q[:,ix[b+s]]=(r*R.from_quat(q[:,ix[b+s]])).as_quat()
    return q
def liscia(q,s):
    r=q.copy()
    for i in range(1,len(r)):
        if (r[i]*r[i-1]).sum()<0: r[i]*=-1
    r=gaussian_filter1d(r,s,axis=0,mode='nearest'); return r/np.linalg.norm(r,axis=1)[:,None]
def solleva(q,p,min_=.035):
    """A terra nessun piede entra nel pavimento: la gamba intera ruota attorno all'anca quanto basta."""
    q=q.copy(); ix={n:i for i,n in enumerate(OSSA)}
    for s in 'lr':
        W=lambda n:R.from_quat(q[:,ix[n]]); a=W('thigh_'+s).apply(OFF['calf_'+s])+W('calf_'+s).apply(OFF['foot_'+s]); b=a+W('foot_'+s).apply(OFF['ball_'+s]); t=b+W('foot_'+s).apply(OFF['ball_'+s])*.45; o=p[:,1]+W('pelvis').apply(OFF['thigh_'+s])[:,1]; g=np.zeros(len(q)); asse=np.cross(b,[0,1,0]); asse/=np.linalg.norm(asse,axis=1)[:,None]
        for v in(a,b,t): l=np.linalg.norm(v[:,[0,2]],axis=1); g=np.maximum(g,np.where(l>.3,(min_-o-v[:,1])/np.maximum(l,.3),0))
        g=np.minimum(gaussian_filter1d(g,2,mode='nearest')*1.1,.4); r=R.from_rotvec(asse*g[:,None])
        for n in('thigh_','calf_','foot_','ball_'): q[:,ix[n+s]]=(r*R.from_quat(q[:,ix[n+s]])).as_quat()
    return q
TORSO={'spine_01','spine_02','spine_03','neck_01','Head'}
def veste(q,p,busto=1.,testa=1.,braccia=1.,fuori=0,spalle=.55):
    """Dal corpo dell'attore al nostro: quanto busto curvo tenere, quanto oscillano le braccia, clavicole a riposo."""
    q=q.copy(); m=media(q); ix={n:i for i,n in enumerate(OSSA)}
    s3=R.from_quat(q[:,ix['spine_03']].copy())
    for n in TORSO:
        w=testa if n in('Head','neck_01') else busto
        if w!=1: e=R.from_quat(q[:,ix[n]]).as_euler('YXZ'); e[:,1]*=w; q[:,ix[n]]=R.from_euler('YXZ',e).as_quat()
    n3=R.from_quat(q[:,ix['spine_03']])
    for s,l in(('l',1),('r',-1)):
        c=s3.inv()*R.from_quat(q[:,ix['clavicle_'+s]]); base=E('X',-9)*E('Y',-l*20)*E('Z',-l*14); c0=c.mean(); q[:,ix['clavicle_'+s]]=(n3*(base*R.from_rotvec((c0.inv()*c).as_rotvec()*spalle))).as_quat()   # spalle basse, come le altre clip: dell'attore resta solo il movimento
        for b in('upperarm_','lowerarm_','hand_'):
            k=ix[b+s]; w=R.from_quat(q[:,k]); 
            if braccia!=1: w0=w.mean(); w=w0*R.from_rotvec((w0.inv()*w).as_rotvec()*braccia)
            if fuori: w=E('Z',l*fuori)*w
            q[:,k]=w.as_quat()
        a,f=R.from_quat(q[:,ix['lowerarm_'+s]]),R.from_quat(q[:,ix['hand_'+s]]); q[:,ix['hand_'+s]]=(a*R.from_rotvec((a.inv()*f).as_rotvec()*.35)).as_quat()   # i marcatori della mano sono pochi: il polso segue l'avambraccio
    return q,p
def appoggia(q,p,saldo=True):
    """Quota del bacino: la suola piu' bassa sta a terra. Le piccole salite del bacino restano, smussate."""
    ix={n:i for i,n in enumerate(OSSA)}; W=lambda n:R.from_quat(q[:,ix[n]]); y=[]
    for s in 'lr':
        a=W('pelvis').apply(OFF['thigh_'+s])+W('thigh_'+s).apply(OFF['calf_'+s])+W('calf_'+s).apply(OFF['foot_'+s]); b=a+W('foot_'+s).apply(OFF['ball_'+s]); t=a+W('foot_'+s).apply([0,-TP['foot_l'][1],-.05]); y+=[b[:,1]-TP['ball_l'][1],t[:,1]]
    m=-np.min(y,0); p=p.copy(); p[:,1]=np.maximum(gaussian_filter1d(m,2,mode='wrap' if saldo else 'nearest'),m-.004); return p
def posa(nome,q,p,fps=30,raggio=None):
    """Scrive la clip. q orientamenti nel mondo, p posizione del bacino (metri, y assoluta)."""
    D=(len(q)-1)/30; T=np.arange(len(q))/30; sl={n:Slerp(T,R.from_quat(q[:,k])) for k,n in enumerate(OSSA)}
    def fr(t): t=min(t,T[-1]); c=np.array([np.interp(t,T,p[:,i]) for i in range(3)]); return {n:s(t) for n,s in sl.items()},{},rt['pelvis']+SU.apply(c-[0,TP['pelvis'][1],0]),None
    scrivi(nome,D,fr,fps)
def passo_vero(nome,n,a,giri,coda=7,post=None,**k):
    c0=round(a*30); q,p=tratto(n,0,1e9 if False else (len(Z_[n+'_q'])-1)/30); q,p=dritto(q,p); f=fase(q); z=[i for i in range(1,len(f)) if f[i-1]<0<=f[i]]; i=min(range(len(z)),key=lambda i:abs(z[i]-c0)); A,B=z[i],z[i+giri]; q,p=q[A-coda:B+1],p[A-coda:B+1]
    if post: q=post(q)
    q,p,v=anello(q,p,B-A,coda); q,p=veste(q,p,**k); q[-1]=q[0]; p=appoggia(q,p); p[-1]=p[0]; D=(B-A)/30; posa(nome,q,p,20 if D>2.5 else 30); print(f'    falcata {v/giri:.2f} m, {v/D:.2f} m/s, {giri*120/D:.0f} passi al minuto, bacino {p[:,1].min():.2f}-{p[:,1].max():.2f}'); VEL[nome]=v/D
def attesa_vera(nome,a,b,coda=26,**k):
    q,p=tratto('attesa',a-coda/30,b); q,p=dritto(q,p,60); q,p,_=anello(q,p,len(q)-1-coda,coda); q=stendi(q,.55); q=np.stack([R.from_quat(mescola(np.roll(q,1,0),np.roll(q,-1,0),.5)[:,j]).as_quat() for j in range(len(OSSA))],1); q,p=veste(q,p,**k); q[-1]=q[0]; p=appoggia(q,p); p[-1]=p[0]; posa(nome,q,p,12)
VEL={}
MED={n:media(dritto(*tratto(n,a,b))[0]) for n,a,b in(('curvo',1.5,5),('vecchio',21,25),('normale',2.6,3.7),('zoppo',6,8.2))}
attesa_vera('Anziano_Attesa_Loop',16.2,24.2,busto=.55,testa=.7,fuori=-3)
attesa_vera('Anziano_Schiena_Loop',2.2,9.2,busto=.55,testa=.7,fuori=-3)
passo_vero('Anziano_Curvo_Loop','curvo',1.5,4,post=lambda q:stendi(q,.4),busto=.60,testa=.75,fuori=-3)
passo_vero('Anziano_Passo_Loop','vecchio',21.9,3,busto=1.,testa=1.,fuori=-2)
gambe=lambda n:.55 if n.startswith(('thigh','calf','pelvis')) else .3 if n.startswith(('foot','ball')) else .95
passo_vero('Anziano_Svelto_Loop','normale',2.6,1,post=lambda q:postura(q,MED['normale'],MED['vecchio'],gambe),braccia=.6,fuori=-2)
passo_vero('Anziano_Zoppo_Loop','zoppo',6.1,2,post=lambda q:postura(q,MED['zoppo'],MED['vecchio'],lambda n:.3 if n.startswith(('thigh','calf','pelvis','foot','ball')) else .9),braccia=.7,fuori=-2)
def distendi(q,da=.50,a=.94,w=.88):
    """A terra le gambe si allungano, vicine: con le ginocchia ritte la gonna resta su come un tubo e si vede dentro."""
    q=q.copy(); ix={n:i for i,n in enumerate(OSSA)}; t=np.linspace(0,1,len(q)); k=np.clip((t-da)/(a-da),0,1); k=k*k*(3-2*k)*w
    v=sum(R.from_quat(q[-1,ix[n+s]]).apply([0,-1,0]) for s in 'lr' for n in('thigh_','calf_')); g=math.degrees(math.atan2(v[0],v[2]))
    for s,z in(('l',1),('r',-1)):
        for n,x,y in(('thigh_',-94,1.5),('calf_',-86,1.5),('foot_',-62,14),('ball_',-62,14)): M=R.from_euler('YX',[g+z*y,x],degrees=True).as_quat(); q[:,ix[n+s]]=np.stack([Slerp([0,1],R.from_quat([c,M]))(h).as_quat() for c,h in zip(q[:,ix[n+s]],k)])
    return q
# Caduta: rialzarsi da terra al contrario. Un ginocchio, la mano cerca il pavimento, poi giu' su un fianco.
def cede(nome,a,b,veloce):
    q,p=tratto('terra',a,b); y=p[:,1].copy(); q,p=q[::-1],p[::-1]; n=len(q); D=n/30/veloce; t=np.linspace(0,1,round(D*30)+1); u=(t*.88+.12*t**2.2); T=np.linspace(0,1,n); q=np.stack([Slerp(T,R.from_quat(q[:,k]))(u).as_quat() for k in range(len(OSSA))],1); p=np.stack([np.interp(u,T,p[:,i]) for i in range(3)],1)
    f=R.from_quat(q[0,0]).apply([0,0,1]); r=R.from_euler('Y',-math.atan2(f[0],f[2])); q=np.stack([(r*R.from_quat(q[:,k])).as_quat() for k in range(len(OSSA))],1); p[:,[0,2]]-=p[0,[0,2]]; p=r.apply(p); p[:,1]=np.maximum(p[:,1],.115); q,_=veste(stringi(q,.75),p); q=np.stack([liscia(q[:,k],2.2 if n.startswith(('upperarm','lowerarm','hand','clav')) else 1) for k,n in enumerate(OSSA)],1); q=solleva(distendi(q),p); posa(nome,q,p); print('    a terra in',round(D,2),'s, bacino finale',p[-1].round(2))
cede('Morte_Anziano',1.1,6.0,2.35)
# ---------------------------------------------------------------- colpi: pose chiave
V_=con(CAN,p=(0,-.075,-.02),pel=(0,7,0),sp=(0,20,0),hd=(0,8),fl=(.11,0,.06,10,0),fr=(-.12,0,-.05,-14,0),hl=(.27,.84,.16),hr=(-.27,.84,.18),el=(.5,-.3,-.8),er=(-.5,-.3,-.8),tl=(-.1,.35,.95),tr=(0,.10,1))
# Dall'alto: carica lenta all'indietro, un passetto, il bastone pesa piu' di lui e se lo porta dietro; poi ci si appoggia sopra per tirarsi su.
crea('Anziano_Bastonata',[(0,{}),
 (.22,dict(p=(0,-.07,-.07),sp=(-9,14,0),hd=(0,2),hr=(-.36,1.18,.02),tr=(-.12,.85,.35),hl=(.32,.98,.30),tl=(-.6,.75,.2),er=(-.7,-.6,-.4))),
 (.48,dict(p=(-.01,-.06,-.09),pel=(-5,3,0),sp=(-15,5,-3),hd=(3,-2),hr=(-.27,1.52,.07),tr=(-.05,.80,-.55),hl=(.34,1.02,.36),er=(-.8,-.2,.1),fl=(.11,.0,.06,10,0))),
 (.58,dict(p=(0,-.07,-.02),sp=(-6,14,-1),hr=(-.23,1.50,.30),tr=(-.02,.90,.35),fl=(.12,.05,.20,8,0))),
 (.68,dict(p=(.01,-.11,.08),pel=(4,13,0),sp=(10,32,2),hd=(0,10),hr=(-.17,1.10,.56),tr=(.02,.38,.92),hl=(.32,.90,.14),fl=(.12,0,.30,6,0),er=(-.5,-.6,-.4))),
 (.80,dict(p=(.02,-.14,.14),pel=(6,17,0),sp=(12,38,3),hd=(-2,14),hr=(-.12,.88,.52),tr=(.08,-.10,1),hl=(.24,.78,.24))),
 (.98,dict(p=(.0,-.135,.13),sp=(6,36,-1),hr=(-.17,.80,.44),tr=(.02,-.28,.95),hl=(.15,.70,.33),tl=(-.75,.5,.3))),
 (1.18,dict(p=(-.01,-.125,.11),sp=(4,33,1),hd=(2,18),hr=(-.19,.79,.42),tr=(.0,-.30,.95),fl=(.12,0,.30,6,0))),
 (1.42,dict(p=(0,-.095,.05),pel=(2,10,0),sp=(1,25,0),fl=(.115,.03,.18,8,0),hr=(-.24,.83,.28),tr=(-.02,-.10,1),hl=(.24,.80,.22),tl=(-.2,.4,.9))),
 (1.62,dict(p=(0,-.075,-.02),pel=(0,7,0),sp=(0,20,0),hd=(0,8),fl=(.11,0,.06,10,0),hr=(-.27,.84,.18),tr=(0,.10,1),hl=(.27,.84,.16),er=(-.5,-.3,-.8)))],base=V_)
# Di rovescio, da sinistra a destra: tutto il busto gira, il piede destro si apre per non cadere.
crea('Anziano_Rovescio',[(0,{}),
 (.20,dict(p=(.01,-.08,-.04),sp=(16,17,0),hr=(-.02,1.02,.34),tr=(.45,.75,.45),hl=(.30,.95,.20),tl=(-.5,.8,.2),er=(-.8,-.5,.0))),
 (.42,dict(p=(.03,-.09,-.05),pel=(8,7,0),sp=(26,16,3),hd=(-4,5),hr=(.13,1.14,.32),tr=(.70,.70,.10),hl=(.36,.94,.06))),
 (.52,dict(p=(.02,-.10,.0),sp=(12,20,1),hr=(-.02,1.10,.52),tr=(.45,.55,.70))),
 (.60,dict(p=(-.01,-.11,.04),pel=(-2,9,0),sp=(-6,23,-2),hr=(-.28,1.06,.52),tr=(-.25,.50,.82),fr=(-.14,.03,.02,-18,0))),
 (.72,dict(p=(-.04,-.12,.04),pel=(-8,9,-2),sp=(-18,24,-5),hd=(4,8),hr=(-.52,1.02,.24),tr=(-.75,.45,.45),hl=(.34,1.04,.22),fr=(-.19,.0,.10,-26,0),er=(-.6,-.6,-.4))),
 (.90,dict(p=(-.045,-.12,.02),sp=(-16,25,-4),hr=(-.50,.94,.14),tr=(-.65,.10,.75))),
 (1.20,dict(p=(-.02,-.10,.0),pel=(-3,8,0),sp=(-6,22,0),hr=(-.36,.86,.18),tr=(-.20,.0,.97),fr=(-.15,.02,.02,-18,0))),
 (1.40,dict(p=(0,-.075,-.02),pel=(0,7,0),sp=(0,20,0),hd=(0,8),hr=(-.27,.84,.18),tr=(0,.10,1),hl=(.27,.84,.16),fr=(-.12,0,-.05,-14,0),er=(-.5,-.3,-.8)))],base=V_)
# Ceffone a mano aperta.
crea('Anziano_Schiaffo',[(0,{}),
 (.24,dict(p=(-.01,-.08,-.06),sp=(-18,14,-2),hd=(4,3),hr=(-.50,1.20,.04),tr=(.2,.95,.1),hl=(.30,.96,.26),tl=(-.5,.8,.2),er=(-.8,-.4,-.3))),
 (.34,dict(p=(0,-.085,-.02),sp=(-10,16,0),hr=(-.42,1.27,.34),tr=(.2,.95,-.1),fr=(-.13,.03,.02,-10,0))),
 (.42,dict(p=(.01,-.10,.05),pel=(5,9,0),sp=(8,22,2),hr=(-.10,1.28,.55),tr=(-.1,.98,.0),fr=(-.13,.0,.12,-8,0))),
 (.54,dict(p=(.03,-.115,.07),pel=(8,10,0),sp=(22,26,4),hd=(-4,10),hr=(.20,1.12,.42),tr=(-.3,.9,.3),hl=(.36,.90,.02))),
 (.80,dict(p=(.02,-.11,.05),sp=(14,26,1),hr=(.06,.94,.34),tr=(-.1,.7,.7))),
 (1.10,dict(p=(0,-.075,-.02),pel=(0,7,0),sp=(0,20,0),hd=(0,8),hr=(-.27,.84,.18),tr=(0,.10,1),hl=(.27,.84,.16),fr=(-.12,0,-.05,-14,0),er=(-.5,-.3,-.8)))],armato=False,base=V_)
# Si aggrappa: le mani arrivano insieme, poi tira giu' con il peso del corpo.
crea('Anziano_Presa',[(0,{}),
 (.30,dict(p=(0,-.075,-.05),sp=(0,14,0),hd=(0,2),hl=(.30,1.12,.26),hr=(-.30,1.06,.24),tl=(-.7,.7,.1),tr=(.7,.7,.1),el=(.8,-.5,-.3),er=(-.8,-.5,-.3))),
 (.54,dict(p=(0,-.09,.02),sp=(-3,18,0),hl=(.20,1.32,.50),hr=(-.20,1.28,.48),tl=(-.8,.6,.0),tr=(.8,.6,.0),fl=(.11,.04,.18,8,0))),
 (.64,dict(p=(0,-.11,.09),pel=(0,11,0),sp=(0,26,0),hd=(0,8),hl=(.13,1.28,.64),hr=(-.13,1.25,.63),tl=(-.85,.5,.1),tr=(.85,.5,.1),fl=(.12,0,.28,6,0))),
 (.84,dict(p=(.01,-.15,.08),pel=(0,14,0),sp=(3,36,1),hd=(-2,14),hl=(.13,1.02,.50),hr=(-.13,.99,.50),tl=(-.7,.6,.4),tr=(.7,.6,.4))),
 (1.10,dict(p=(-.01,-.14,.07),sp=(-2,34,-1),hl=(.17,.94,.42),hr=(-.17,.92,.42))),
 (1.42,dict(p=(0,-.10,.02),pel=(0,9,0),sp=(0,24,0),fl=(.11,.03,.15,8,0),hl=(.25,.87,.24),hr=(-.25,.87,.26))),
 (1.60,dict(p=(0,-.075,-.02),pel=(0,7,0),sp=(0,20,0),hd=(0,8),fl=(.11,0,.06,10,0),hl=(.27,.84,.16),hr=(-.27,.84,.18),tl=(-.1,.35,.95),tr=(0,.10,1),el=(.5,-.3,-.8),er=(-.5,-.3,-.8)))],armato=False,base=V_)
# Colpito: il fiato se ne va, un passo indietro per restare in piedi, la mano al petto.
crea('Anziano_Dolore',[(0,{}),
 (.07,dict(p=(0,-.09,-.10),pel=(-3,2,0),sp=(-8,8,-2),hd=(4,-6),hl=(.34,.98,.26),hr=(-.36,.94,.24),tl=(-.5,.8,.2),tr=(-.1,.5,.8))),
 (.20,dict(p=(-.01,-.12,-.17),pel=(-5,7,-1),sp=(-10,20,-3),hd=(4,12),hl=(.26,1.06,.24),hr=(-.40,.90,.16),fr=(-.14,.05,-.20,-20,6))),
 (.32,dict(p=(-.01,-.145,-.19),sp=(-6,31,0),hd=(0,20),hl=(.10,1.10,.20),tl=(-.2,.95,.2),el=(.8,-.6,-.2),fr=(-.15,0,-.34,-22,0))),
 (.60,dict(p=(.01,-.135,-.18),sp=(-3,32,2),hd=(-3,20),hl=(.09,1.08,.20))),
 (.85,dict(p=(0,-.115,-.16),pel=(-2,8,0),sp=(-1,26,0),hd=(0,14),fl=(.115,.03,-.02,10,0))),
 (1.10,dict(p=(0,-.085,-.15),pel=(0,7,0),sp=(0,21,0),hd=(0,9),hl=(.24,.88,.06),hr=(-.27,.85,.04),fl=(.11,0,-.08,10,0),fr=(-.12,0,-.19,-14,0),tl=(-.1,.35,.95),el=(.5,-.3,-.8)))],base=V_)
if __name__=='__main__': save(g,blob,F); print(len(g['animations']),'clip',os.path.getsize(F)//1024,'KB',VEL)
