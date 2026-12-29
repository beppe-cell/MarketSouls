"""Aggiunge ad assets/anims.glb le clip del colpo alle spalle, della parata perfetta e del contrattacco.

Tutto e' costruito qui, a pose chiave: bacino, busto e sguardo in gradi, piedi e polsi come punti nello spazio, gomiti e ginocchia trovati da due ossa.
Cosi' i piedi restano piantati, la pala dell'arma va dritta sul bersaglio e chi colpisce e chi e' colpito hanno gli stessi tempi (TEMPI in src/critici.js).
Uso: python tools/clip_critiche.py   (rifa' anche le clip stanche, che tagliano il file nello stesso punto)

Assi: metri, Y in alto, +Z fronte, +X sinistra di chi si muove. Giro (yaw) positivo: spalla destra avanti. Inclinazione positiva: in avanti.
"""
from clip_stanche import *
from scipy.interpolate import PchipInterpolator
TP={}                                            # posizioni a T nel mondo
for k in BN: TP[k]=TP[PAR[k]]+TW[PAR[k]].apply(rt[k]) if k in PAR else rt[k]
OFF={k:TP[k]-TP[PAR[k]] for k in PAR}
u_=lambda v:np.asarray(v,float)/max(1e-9,np.linalg.norm(v))
def telaio(a,b,A,B):
    """Rotazione che porta a in A esattamente e b il piu' vicino possibile a B."""
    def f(x,y): x=u_(x); y=u_(np.asarray(y)-x*(np.asarray(y)@x)); return np.stack([x,y,np.cross(x,y)],1)
    return R.from_matrix(f(A,B)@f(a,b).T)
def due_ossa(A,T,p,l1,l2):
    d=np.asarray(T)-A; D=np.linalg.norm(d); e=min(D,(l1+l2)*.997); d=d/max(D,1e-9); p=u_(np.asarray(p)-d*(np.asarray(p)@d)); h=(l1*l1+e*e-l2*l2)/(2*l1*e); K=A+d*h*l1+p*math.sqrt(max(0,1-h*h))*l1; F=A+d*e
    return u_(K-A),u_(F-K),np.cross(p,d),D/(l1+l2)
SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
Lu,Lf=np.linalg.norm(OFF['lowerarm_l']),np.linalg.norm(OFF['hand_l']); Lc,Ls=np.linalg.norm(OFF['calf_l']),np.linalg.norm(OFF['foot_l'])
ARMA=u_([-.21,0,.98])                            # verso dell'arma nella mano destra a T (src/prese.js)
CAN=dict(p=(0,-.03,0),pel=(0,0,0),sp=(0,6,0),hd=(0,4),fl=(.12,0,.06,8,0),fr=(-.12,0,-.08,-10,0),hl=(.30,.93,.12),hr=(-.30,.92,.10),el=(.6,-.3,-.8),er=(-.6,-.3,-.8),tl=(.1,-.3,1),tr=(.1,-.35,1),root=(0,),kp=(0,0,1))   # kp: verso delle ginocchia
def corpo(c,note,giri=None):
    W={}; Y=lambda a:E('Y',a); X=lambda a:E('X',a); Z=lambda a:E('Z',a); P={}
    b=np.array(c['p'],float); P['pelvis']=TP['pelvis']+b; y,x,z=c['pel']; W['pelvis']=Y(y)*X(x)*Z(z); y,x,z=c['sp']; w=W['pelvis']
    for k,q in(('spine_01',.22),('spine_02',.36),('spine_03',.42)): w=w*Y(y*q)*X(x*q)*Z(z*q); W[k]=w
    W['Head']=Y(c['hd'][0])*X(c['hd'][1]); m=(W['spine_03'].inv()*W['Head']).as_rotvec(); W['neck_01']=W['spine_03']*R.from_rotvec(m*.45)
    for k in('spine_01','spine_02','spine_03'): P[k]=P[PAR[k]]+W[PAR[k]].apply(OFF[k])
    s3=W['spine_03']
    for q,s in(('l',1),('r',-1)):
        H=np.array(c['h'+q],float); cl=P['spine_03']+s3.apply(OFF['clavicle_'+q])
        S=cl+s3.apply(OFF['upperarm_'+q])
        for _ in range(3):
            a=s3.inv().apply(u_(H-S)); su=SS(60,150,math.degrees(math.acos(np.clip(-a[1],-1,1)))); C=s3*X(-9)*Y(-s*(20+16*a[2]))*Z(-s*(14-34*su)); S=cl+C.apply(OFF['upperarm_'+q])
        note['S'+q]=S
        t=np.array(c['t'+q],float); W['clavicle_'+q]=C
        def prova(gi): # gomito girato di gi gradi attorno alla linea spalla-polso
            u,f,n,l=due_ossa(S,H,R.from_rotvec(u_(H-S)*math.radians(gi)).apply(u_(c['e'+q])),Lu,Lf); g_=telaio((s,0,0),(0,-s,0),f,n); h=telaio(ARMA,(-1,0,0),t,f) if q=='r' and note['armato'] else telaio((s,0,0),(0,0,1),f,t)
            d=(g_.inv()*h).as_quat(); d=d if d[3]>=0 else -d; k=d[0]; return u,n,l,g_,h,R.from_quat([k,0,0,d[3]] if abs(k)+abs(d[3])>1e-6 else [0,0,0,1]),math.degrees(2*math.atan2(k,d[3]))
        if giri is None: gi=min(range(-80,81,4),key=lambda a:(prova(a)[6]/65)**2+(a/60)**2); note.setdefault('g'+q,[]).append(gi) # il gomito va dove l'avambraccio si torce meno
        else: gi=giri[q]
        u,n,l,g_,h,tw,k=prova(gi); d=[k,0,0,90]; note['braccio '+q]=max(note.get('braccio '+q,0),l); W['upperarm_'+q]=telaio((s,0,0),(0,-s,0),u,n); W['lowerarm_'+q]=g_*tw; W['hand_'+q]=h
        note['polso '+q]=max(note.get('polso '+q,0),math.degrees((tw.inv()*g_.inv()*h).magnitude())); note['giro '+q]=max(note.get('giro '+q,0),abs(k)); note.setdefault('ev',[]).append((q,round(k),round(math.degrees((tw.inv()*g_.inv()*h).magnitude()))))
        x,y,z,yaw,li=c['f'+q]; Ry=Y(yaw); F=Ry*X(li); v=OFF['ball_'+q]; an=np.array([x,TP['foot_l'][1]+y,z]); an=an+Ry.apply(v)-F.apply(v) if li>0 else an
        A=P['pelvis']+W['pelvis'].apply(OFF['thigh_'+q]); 
        pk0=Ry.apply([s*.10,0,0])+np.array(c['kp'])*Ry.apply([0,0,1.])[2]; t,sh,n,l=due_ossa(A,an,pk0,Lc,Ls); note['gamba '+q]=max(note.get('gamba '+q,0),l)
        for _ in range(12): # il ginocchio non scende mai sotto lo spessore della gamba: il piano della gamba si apre
            if A[1]+t[1]*Lc>=.075: break
            if li>74: g=u_((an-A)*[1,0,1]); an=an+g*.025     # sdraiato: la gamba si distende, il ginocchio resta verso terra
            else: pk0=np.array(pk0)+np.array([s*.12,.22,0])
            t,sh,n,l=due_ossa(A,an,pk0,Lc,Ls)
        K_=A+t*Lc; note['ginocchio']=min(note.get('ginocchio',9),K_[1])
        W['thigh_'+q]=telaio((0,-1,0),(1,0,0),t,n); W['calf_'+q]=telaio((0,-1,0),(1,0,0),sh,n); W['foot_'+q]=F; W['ball_'+q]=Ry if li>0 and y<.03 else F
    return W
def crea(nome,K,armato=True,base=CAN):
    """K: [(secondo, {canale: valore})]. Ogni canale ha le sue chiavi: chi non e' nominato resta dov'era e arriva dove serve, sfasato."""
    D=K[-1][0]; ch={}; REL=[(t,d['dr']) for t,d in K if 'dr' in d]; K=[(t,{k:v for k,v in d.items() if k!='dr' and not(k=='hr' and 'dr' in d)}) for t,d in K]
    for t,d in K:
        for k,v in d.items(): ch.setdefault(k,[]).append((t,np.atleast_1d(np.array(v,float))))
    f={}
    if REL: # 'dr': mano destra data dalla spalla destra; serve la posa intera di quell'istante per sapere dov'e' la spalla
        g0={k:(lambda T,V:PchipInterpolator(T,V,axis=0) if len(T)>1 else (lambda t,V=V:V[0]))(*zip(*sorted(({0.:np.atleast_1d(np.array(base[k],float))}|dict(ch.get(k,[]))).items(),key=lambda a:a[0]))) for k in base}
        for t,o in REL:
            c={k:np.asarray(g_(min(t,ch[k][-1][0]) if k in ch else 0)) for k,g_ in g0.items()}; H=c['hr']; o=np.array(o,float)
            for _ in range(8): m={'armato':armato}; c['hr']=H; c.pop('root',0); corpo(c,m); H=m['Sr']+o
            ch.setdefault('hr',[]).append((t,H))
        ch['hr'].sort(key=lambda a:a[0])
    for k,v0 in base.items():
        L=ch.get(k,[]); v0=np.atleast_1d(np.array(v0,float))
        if not L or L[0][0]>0: L=[(0.,v0)]+L
        if L[-1][0]<D: L=L+[(D,L[-1][1])]
        T=np.array([a for a,_ in L]); V=np.stack([b for _,b in L]); f[k]=PchipInterpolator(T,V,axis=0)
    note={'armato':armato}
    from scipy.ndimage import gaussian_filter1d
    ts=np.linspace(0,D,max(2,round(D*30)+1)); corpi=[corpo({k:g_(t) for k,g_ in f.items()},note) for t in ts]; G_={q:gaussian_filter1d(np.array(note.pop('g'+q),float),2.2,mode='nearest') for q in 'lr'}; note.clear(); note['armato']=armato
    def fr(t):
        c={k:g_(t) for k,g_ in f.items()}; z=float(c.pop('root')[0]); W=corpo(c,note,{q:float(np.interp(t,ts,G_[q])) for q in 'lr'}); up=TW[PAR['pelvis']].inv().apply(np.array(c['p'])+[0,0,-z]); return W,{},rt['pelvis']+up,np.array([0,0,z])
    scrivi(nome,D,fr); ev=note.pop('ev'); print('   ','  '.join(f'{i/60:.2f}{q}:{k}/{w}' for i,(q,k,w) in enumerate(ev) if (abs(k)>100 or w>58) and i%4<2)); note={k:v for k,v in note.items() if k[0]!='S'}; print('   ',' '.join(f'{k} {v:.2f}' if v<9 else f'{k} {v:.0f}' for k,v in note.items() if k!='armato'))
def con(b,**k): return {**b,**k}
# ---------------------------------------------------------------- chi colpisce
GUARDIA=con(CAN,p=(0,-.05,-.02),pel=(-8,3,0),sp=(-6,8,0),hd=(0,3),fl=(.13,0,.14,6,0),fr=(-.14,0,-.16,-22,0),hl=(.30,1.05,.26),hr=(-.30,.98,.16),el=(.8,-.5,-.4),er=(-.6,-.5,-.6),tl=(.0,.6,.8),tr=(.10,.45,.9))
# Alle spalle, di punta: si carica sul piede dietro, affondo lungo col destro, pressione, spinta che stacca, passo indietro.
crea('Critico_Spalle_Punta',[(0,{}),
 (.05,dict(fr=(-.14,0,-.16,-22,4))),
 (.12,dict(fr=(-.14,.08,-.20,-22,14),fl=(.13,0,.14,6,8),p=(-.02,-.08,-.07),tl=(0,.6,.8))),
 (.20,dict(fl=(.13,.07,.10,6,12),fr=(-.14,0,-.18,-24,0))),
 (.30,dict(p=(-.03,-.13,-.15),pel=(-26,2,-3),sp=(-26,6,-2),hd=(0,6),hl=(.20,1.20,.42),hr=(-.40,1.06,-.24),er=(-.5,-.2,-.9),tr=(.06,.06,1),fr=(-.14,0,-.16,-26,0),fl=(.13,0,.14,6,0))),
 (.36,dict(tl=(.2,.9,.3),fr=(-.15,.10,.12,-14,14),hr=(-.36,1.05,-.12))),
 (.46,dict(dr=(0.05, -0.28, 0.45),tr=(0, 0.46, 1),p=(.0,-.25,.33),pel=(28,10,2),sp=(24,18,2),hd=(0,0),hl=(.46,.98,-.10),er=(-.5,-.85,-.1),fr=(-.12,0,.74,-6,0),fl=(.14,0,.14,16,30))),
 (.56,dict(dr=(0.05, -0.28, 0.45),tr=(0, 0.46, 1),p=(.0,-.28,.37),pel=(32,11,2),sp=(27,21,2),fl=(.14,0,.14,18,40))),
 (.86,dict(dr=(0.05, -0.29, 0.44),tr=(0, 0.46, 1),p=(.01,-.29,.40),pel=(35,12,3),sp=(30,23,3),hd=(0,2),hl=(.44,1.02,-.04))),
 (.96,dict(dr=(0.05, -0.33, 0.4),tr=(0, 0.46, 1),p=(.0,-.26,.30),pel=(22,9,1),sp=(16,16,1))),
 (1.06,dict(dr=(0.05, -0.25, 0.47),tr=(0, 0.46, 1),p=(.0,-.24,.50),pel=(40,10,2),sp=(30,16,2),hl=(.48,.98,-.10),fl=(.14,0,.14,20,56))),
 (1.18,dict(dr=(0.05, -0.28, 0.44),tr=(0, 0.46, 1),p=(.0,-.23,.47),pel=(38,9,2),sp=(27,15,2),fr=(-.12,0,.74,-6,0))),
 (1.40,dict(p=(-.01,-.12,.12),pel=(6,4,0),sp=(0,8,0),hd=(0,4),hr=(-.28,1.02,.46),hl=(.36,1.02,.10),tr=(.06,.30,1),fr=(-.14,.07,.22,-12,10),fl=(.13,0,.14,10,6))),
 (1.56,dict(p=(-.01,-.09,.02),fr=(-.14,0,-.12,-20,0),fl=(.13,0,.14,6,0))),
 (1.85,{k:GUARDIA[k] for k in GUARDIA if k not in('root',)})],base=GUARDIA)
# Alle spalle, di taglio: braccio in alto, colpo sulla schiena, l'arma resta li', pedata nel sedere per staccarla.
crea('Critico_Spalle_Taglio',[(0,{}),
 (.14,dict(p=(0,-.09,-.05),hr=(-.42,1.14,.0),tr=(.05,.8,.5))),
 (.38,dict(p=(-.02,-.01,-.06),pel=(-18,-3,-2),sp=(-24,-10,-5),hd=(0,6),hl=(.22,1.22,.42),hr=(-.32,1.84,-.10),er=(-.9,.1,.3),tr=(.1,.45,-.9),fl=(.13,0,.14,6,0),fr=(-.14,0,-.16,-26,10))),
 (.46,dict(fl=(.12,.07,.34,4,8),hr=(-.28,1.88,.06),tr=(.1,.8,-.55))),
 (.52,dict(dr=(.0,.20,.44),tr=(.03,.96,.25))),
 (.58,dict(dr=(0.04, -0.16, 0.49),tr=(0, 0.62, 0.85),p=(.0,-.17,.22),pel=(14,12,2),sp=(20,22,3),hd=(0,10),hl=(.44,1.06,-.02),er=(-.5,-.9,.0),fl=(.12,0,.44,2,0),fr=(-.14,0,-.16,-20,24))),
 (.68,dict(dr=(0.04, -0.2, 0.48),tr=(0, 0.5, 0.85),p=(.0,-.19,.24),pel=(16,13,2),sp=(22,25,3))),
 (.92,dict(dr=(0.04, -0.2, 0.47),tr=(0, 0.5, 0.85),p=(.02,-.17,.22),pel=(14,10,0),sp=(18,20,2),hl=(.46,1.10,.06),fr=(-.14,0,-.16,-18,30))),
 (1.05,dict(dr=(0.04, -0.24, 0.42),tr=(0, 0.55, 0.85),p=(.06,-.09,.32),pel=(0,-4,-4),sp=(10,12,2),hd=(0,12),hl=(.46,1.16,.18),fr=(-.08,.52,.36,-4,-16),fl=(.12,0,.44,10,0))),
 (1.15,dict(p=(.06,-.10,.58),pel=(8,-16,-4),sp=(4,2,2),hl=(.50,1.12,-.02),hr=(-.34,1.18,.50),tr=(.05,.5,.9),fr=(-.05,.62,1.33,-2,-30))),
 (1.24,dict(p=(.06,-.09,.49),pel=(6,-14,-4),fr=(-.05,.58,1.10,-2,-26),hr=(-.38,1.12,.38))),
 (1.44,dict(p=(.03,-.11,.20),pel=(0,2,0),sp=(-2,10,0),hd=(0,5),hl=(.38,1.06,.16),hr=(-.36,1.02,.28),tr=(.08,.45,.9),fr=(-.11,.22,.34,-10,10))),
 (1.60,dict(p=(.0,-.10,.16),fr=(-.14,0,-.02,-20,0),fl=(.12,0,.44,6,0))),
 (1.76,dict(fl=(.13,.05,.28,6,8),p=(0,-.07,.06))),
 (1.98,{k:GUARDIA[k] for k in GUARDIA if k!='root'})],base=GUARDIA)
# Dopo la parata: il braccio col cestino e' ancora aperto in fuori.
APERTO=con(GUARDIA,p=(0,-.06,-.04),pel=(14,-2,0),sp=(16,-2,0),hl=(.60,1.26,.10),hr=(-.34,1.02,.06),el=(.4,-.8,-.4),tl=(-.2,.9,.3))
# Contrattacco di punta: scende sotto la guardia e spinge dal basso in alto, poi seconda spinta con tutto il corpo.
crea('Risposta_Punta',[(0,{}),
 (.06,dict(fr=(-.14,0,-.16,-22,4))),
 (.12,dict(fr=(-.15,.07,-.20,-24,14),fl=(.13,0,.14,6,6))),
 (.18,dict(fl=(.14,.06,.12,6,10),fr=(-.15,0,-.19,-28,0))),
 (.26,dict(p=(-.03,-.26,-.10),pel=(-30,12,-3),sp=(-26,18,-3),hd=(0,-2),hl=(.34,1.12,.36),hr=(-.46,.80,-.26),er=(-.6,-.1,-.8),tr=(.06,.05,1),fl=(.14,0,.16,6,0),fr=(-.15,0,-.18,-28,6))),
 (.33,dict(fr=(-.16,.08,.10,-14,14),p=(-.02,-.29,.02))),
 (.42,dict(dr=(0.05, -0.31, 0.43),tr=(0, 0.52, 1),p=(.0,-.36,.34),pel=(30,14,2),sp=(26,14,2),hd=(0,-10),hl=(.50,.92,-.14),er=(-.5,-.9,-.1),fr=(-.12,0,.78,-4,0),fl=(.15,0,.10,14,48))),
 (.54,dict(dr=(0.05, -0.29, 0.44),tr=(0, 0.52, 1),p=(.0,-.29,.40),pel=(35,6,2),sp=(28,10,2))),
 (.80,dict(dr=(0.05, -0.29, 0.44),tr=(0, 0.52, 1),p=(.0,-.27,.42),pel=(37,7,3),sp=(30,12,3),hd=(0,-4))),
 (.90,dict(dr=(.05,-.34,.38),tr=(0,.44,1),p=(.0,-.33,.27),pel=(20,10,1),sp=(12,17,1))),
 (1.00,dict(dr=(0.05, -0.25, 0.47),tr=(0, 0.52, 1),p=(.0,-.22,.55),pel=(44,6,3),sp=(32,10,2),hd=(0,0),hl=(.50,.98,-.10),fl=(.15,0,.10,18,62))),
 (1.14,dict(dr=(0.05, -0.28, 0.44),tr=(0, 0.52, 1),p=(.0,-.22,.52),pel=(41,6,2),sp=(28,11,2),fr=(-.12,0,.78,-4,0))),
 (1.38,dict(p=(-.01,-.12,.14),pel=(6,4,0),sp=(0,8,0),hd=(0,4),hr=(-.28,1.02,.46),hl=(.36,1.02,.10),tr=(.06,.30,1),fr=(-.14,.07,.24,-12,10),fl=(.13,0,.14,10,8))),
 (1.55,dict(p=(-.01,-.09,.02),fr=(-.14,0,-.12,-20,0),fl=(.13,0,.14,6,0))),
 (1.85,{k:GUARDIA[k] for k in GUARDIA if k!='root'})],base=APERTO)
# Contrattacco di taglio: carica alta e larga, fendente sulla spalla, calcio frontale nella pancia.
crea('Risposta_Taglio',[(0,{}),
 (.30,dict(p=(-.03,-.04,-.08),pel=(-30,-2,-4),sp=(-34,-8,-8),hd=(0,5),hl=(.26,1.24,.42),hr=(-.52,1.76,-.16),er=(-.7,-.1,.2),tr=(.2,.5,-.85),fl=(.13,0,.14,6,0),fr=(-.14,0,-.18,-28,8))),
 (.38,dict(fl=(.12,.08,.34,4,8),hr=(-.46,1.84,.0),tr=(.2,.85,-.5))),
 (.44,dict(dr=(-.02,.22,.42),tr=(.1,.96,.2))),
 (.50,dict(dr=(0.06, -0.16, 0.49),tr=(0.12, 0.62, 0.85),p=(.0,-.18,.24),pel=(18,12,3),sp=(26,20,5),hd=(0,8),hl=(.50,1.02,-.08),er=(-.5,-.9,.0),fl=(.12,0,.46,2,0),fr=(-.14,0,-.18,-20,26))),
 (.60,dict(dr=(0.06, -0.2, 0.48),tr=(0.12, 0.5, 0.85),p=(.0,-.20,.26),pel=(20,13,3),sp=(28,22,5))),
 (.84,dict(dr=(0.06, -0.2, 0.47),tr=(0.12, 0.5, 0.85),p=(.02,-.17,.22),pel=(14,8,0),sp=(20,17,2),hl=(.48,1.10,.04),fr=(-.14,0,-.18,-18,32))),
 (.98,dict(dr=(0.06, -0.24, 0.42),tr=(0.12, 0.55, 0.85),p=(.06,-.08,.32),pel=(-4,-8,-4),sp=(10,10,2),hd=(0,8),hl=(.44,1.22,.24),fr=(-.08,.62,.32,-4,-18),fl=(.12,0,.46,10,0))),
 (1.08,dict(p=(.06,-.08,.53),pel=(10,-24,-4),sp=(2,-2,2),hl=(.56,1.18,-.04),hr=(-.40,1.18,.44),tr=(.05,.55,.9),fr=(-.05,.80,1.20,-2,-38))),
 (1.18,dict(p=(.06,-.09,.47),pel=(8,-21,-4),fr=(-.05,.75,1.08,-2,-34),hr=(-.42,1.10,.32))),
 (1.40,dict(p=(.03,-.12,.20),pel=(0,2,0),sp=(-2,10,0),hd=(0,5),hl=(.38,1.06,.16),hr=(-.36,1.02,.28),tr=(.08,.45,.9),fr=(-.11,.22,.34,-10,10))),
 (1.56,dict(p=(.0,-.10,.16),fr=(-.14,0,-.02,-20,0),fl=(.12,0,.46,6,0))),
 (1.72,dict(fl=(.13,.05,.28,6,8),p=(0,-.07,.06))),
 (1.95,{k:GUARDIA[k] for k in GUARDIA if k!='root'})],base=APERTO)
# La parata perfetta: il cestino incontra il colpo e lo spazza via in fuori e in alto.
SCUDO=con(GUARDIA,pel=(-10,3,0),sp=(-14,10,0),hl=(.12,1.24,.44),el=(.8,-.6,-.2),tl=(-.1,1,.1),hr=(-.34,.98,.02))
crea('Parata_Perfetta',[(0,{}),
 (.05,dict(p=(0,-.08,.04),hl=(.04,1.26,.50),sp=(-20,12,0))),
 (.15,dict(p=(.02,-.05,.05),pel=(8,0,0),sp=(18,-2,2),hl=(.52,1.44,.32),hr=(-.40,.98,-.08),tl=(-.4,.9,.0),hd=(0,2))),
 (.24,dict(p=(.02,-.05,.03),pel=(14,-2,0),sp=(24,-5,3),hl=(.66,1.40,.12),tl=(-.4,.9,.1))),
 (.42,dict(p=(.0,-.06,-.02),sp=(18,-2,1),hl=(.61,1.27,.10),tl=(-.2,.9,.3),hr=(-.34,1.02,.06))),
 (.80,{k:GUARDIA[k] for k in GUARDIA if k!='root'})],base=SCUDO)
# ---------------------------------------------------------------- chi e' colpito (il tempo zero e' il contatto)
FERMO=con(CAN,p=(0,-.04,0),sp=(0,10,0),hl=(.30,.90,.10),hr=(-.30,.90,.12),tl=(.1,-.3,1),tr=(.05,-.2,1))
# Colpito alle spalle: il petto scappa in avanti e si inarca, resta appeso, poi due passi storti, ginocchia e mani a terra, si rialza.
CADUTA=[(0,{}),
 (.07,dict(p=(0,-.05,.09),pel=(4,-10,0),sp=(6,-24,0),hd=(4,-26),hl=(.50,1.06,-.10),hr=(-.48,1.04,-.08),el=(.7,-.2,-.6),er=(-.7,-.2,-.6),fl=(.12,0,.06,8,10),fr=(-.12,0,-.08,-10,16))),
 (.20,dict(p=(0,-.07,.10),pel=(3,-8,1),sp=(5,-20,2),hd=(-4,-20),hl=(.52,1.16,-.02),hr=(-.50,1.12,.0),fl=(.12,0,.06,8,4),fr=(-.12,0,-.08,-10,20))),
 (.36,dict(p=(.01,-.09,.09),pel=(2,-7,-1),sp=(8,-18,-2),hd=(6,-16),hl=(.50,1.12,.02),hr=(-.52,1.16,-.02))),
 (.54,dict(p=(0,-.11,.08),pel=(3,-5,0),sp=(3,-14,0),hd=(0,-12),hl=(.48,1.10,.04),hr=(-.48,1.10,.04),fl=(.12,0,.06,8,6),fr=(-.12,0,-.08,-10,18),root=(0,))),
 (.66,dict(p=(0,-.10,.30),pel=(0,16,0),sp=(-6,-16,0),hd=(0,-18),hl=(.52,1.16,.10),hr=(-.50,1.20,.08),fl=(.13,.10,.34,6,16),fr=(-.12,0,-.08,-8,34),root=(.14,))),
 (.78,dict(p=(.02,-.15,.55),pel=(4,28,3),sp=(-8,8,2),hd=(0,2),hl=(.46,1.08,.72),hr=(-.46,1.12,.62),el=(.8,-.4,-.3),er=(-.8,-.4,-.3),fl=(.13,0,.72,8,0),fr=(-.12,.06,.10,-6,30),root=(.36,))),
 (.92,dict(p=(.0,-.22,.80),pel=(-4,38,-3),sp=(6,16,-2),fl=(.13,0,.72,8,20),fr=(-.13,.09,.72,-8,14),root=(.58,))),
 (1.04,dict(p=(-.01,-.32,.96),pel=(-4,42,-2),sp=(4,20,-2),hl=(.36,.60,1.36),hr=(-.36,.62,1.38),tl=(-.9,.1,.5),tr=(.8,.0,.6),fr=(-.13,0,1.02,-8,0),fl=(.13,.02,.74,6,40),root=(.74,))),
 (1.24,dict(p=(0,-.43,1.03),pel=(0,48,0),sp=(0,24,0),hd=(0,30),hl=(.27,.13,1.62),hr=(-.27,.15,1.60),el=(.8,-.1,-.7),er=(-.8,-.1,-.7),tl=(-.9,.05,.6),tr=(.75,.02,.7),fl=(.13,.02,.60,4,62),fr=(-.13,.02,.62,-4,60),root=(.88,),kp=(0,-.6,1)))]
crea('Colto_Spalle',CADUTA+[
 (1.40,dict(p=(0,-.455,1.00),pel=(0,60,0),sp=(0,26,0),hd=(0,46),hl=(.27,.10,1.62),hr=(-.27,.12,1.60),fl=(.13,.02,.55,2,72),fr=(-.13,.02,.57,-2,70),root=(.92,))),
 (1.75,dict(p=(0,-.445,1.00),pel=(0,58,0),sp=(0,30,0),hd=(3,40),hl=(.27,.10,1.62),hr=(-.27,.12,1.60),fl=(.13,.02,.55,2,72),fr=(-.13,.02,.57,-2,70),root=(.92,))),
 (2.02,dict(p=(.03,-.40,1.00),pel=(4,36,3),sp=(4,26,0),hd=(0,20),hl=(.24,.40,1.40),hr=(-.27,.14,1.56),fl=(.13,.02,.55,2,70),fr=(-.13,.07,.96,-6,6),root=(.94,))),
 (2.18,dict(p=(.0,-.33,1.04),pel=(4,32,1),sp=(2,26,0),hl=(.22,.56,1.28),hr=(-.22,.56,1.36),el=(.8,-.2,-.5),er=(-.8,-.2,-.5),tl=(-.3,.2,1),tr=(.3,.1,1),fr=(-.13,0,1.12,-8,0),fl=(.13,.02,.62,4,52),root=(.98,),kp=(0,-.1,1))),
 (2.42,dict(p=(0,-.17,1.06),pel=(0,18,0),sp=(0,20,0),hd=(0,10),hl=(.28,.78,1.24),hr=(-.28,.78,1.26),fl=(.13,.06,.88,8,16),root=(1.03,))),
 (2.58,dict(p=(0,-.08,1.06),pel=(0,8,0),sp=(0,14,0),fl=(.12,0,1.02,8,0),root=(1.05,))),
 (2.80,dict(p=(0,-.04,1.06),pel=(0,0,0),sp=(0,10,0),hd=(0,4),hl=(.30,.90,1.16),hr=(-.30,.90,1.18),tl=(.1,-.3,1),tr=(.05,-.2,1),el=(.6,-.3,-.8),er=(-.6,-.3,-.8),fr=(-.12,0,1.0,-10,0),fl=(.12,0,1.10,8,0),root=(1.06,),kp=(0,0,1)))],base=FERMO)
# Stessa caduta, ma le braccia cedono: scivola in avanti e resta faccia a terra.
crea('Morte_Spalle',CADUTA+[
 (1.46,dict(p=(0,-.58,1.12),pel=(-2,70,2),sp=(-3,16,0),hd=(-14,50),hl=(.40,.10,1.74),hr=(-.40,.12,1.70),el=(1,.1,-.3),er=(-1,.1,-.3),fl=(.13,.02,.34,2,84),fr=(-.13,.02,.36,-2,82),root=(.95,),kp=(0,-1,.4))),
 (1.66,dict(p=(0,-.765,1.20),pel=(-3,86,2),sp=(-3,2,0),hd=(-34,74),hl=(.50,.09,1.78),hr=(-.48,.10,1.72),fl=(.14,.0,.14,14,130),fr=(-.14,.0,.16,-12,130),root=(1.0,))),
 (1.74,dict(p=(0,-.750,1.20),pel=(-3,85,2),sp=(-3,-2,0),hd=(-38,74))),
 (1.90,dict(p=(0,-.772,1.21),pel=(-3,87,2),sp=(-3,1,0),hd=(-42,80),hl=(.52,.08,1.76),hr=(-.50,.09,1.68),fl=(.15,.0,.12,20,140),fr=(-.15,.0,.14,-16,138),root=(1.0,))),
 (2.10,dict(root=(1.0,)))],base=FERMO)
# Colpito davanti: si piega sull'arma e resta appeso. Il volo all'indietro e' Hit_Knockback, la rialzata LayToIdle.
crea('Colto_Fronte',[(0,{}),
 (.07,dict(p=(0,-.08,-.12),pel=(0,16,0),sp=(-4,34,0),hd=(0,28),hl=(.44,1.00,.28),hr=(-.44,.98,.30),el=(.8,-.1,-.6),er=(-.8,-.1,-.6),fl=(.12,0,.06,8,0),fr=(-.12,0,-.08,-10,0),tr=(-.62,.70,.34),tl=(-.3,.85,.45))),
 (.18,dict(p=(0,-.11,-.16),pel=(0,20,0),sp=(-6,38,2),hd=(4,24),hl=(.42,.86,.30),hr=(-.42,.86,.34),fr=(-.13,0,-.28,-14,10))),
 (.34,dict(p=(.01,-.10,-.14),pel=(0,16,1),sp=(-3,26,-2),hd=(-4,2),hl=(.44,.92,.30),hr=(-.42,.90,.34),fr=(-.13,0,-.28,-14,4))),
 (.58,dict(p=(0,-.12,-.19),pel=(0,15,0),sp=(-5,24,0),hd=(2,2),hl=(.42,.86,.32),hr=(-.42,.88,.32),fr=(-.13,0,-.28,-14,6))),
 (.90,dict(p=(0,-.12,-.19)))],base=con(FERMO,p=(0,-.05,-.06),sp=(4,-6,0),tr=(-.62,.55,.55)))
# Guardia aperta dalla parata: braccia spalancate, mezzo passo indietro, barcolla e fatica a tornare dritto.
crea('Sbilanciato',[(0,{}),
 (.09,dict(p=(-.02,-.04,-.10),pel=(-18,-8,-2),sp=(-26,-16,-4),hd=(6,-12),hl=(.50,1.22,.10),hr=(-.62,1.50,-.10),el=(.6,-.5,-.6),er=(-.4,-.7,-.5),tl=(0,.7,.6),tr=(-.2,.95,-.2),fl=(.12,0,.06,8,0),fr=(-.12,.05,-.22,-16,14))),
 (.24,dict(p=(-.03,-.10,-.22),pel=(-20,-10,-3),sp=(-26,-18,-5),hd=(10,-10),hl=(.60,1.30,-.02),hr=(-.64,1.44,-.30),tr=(-.35,.9,-.35),fr=(-.15,0,-.42,-24,0),fl=(.12,0,.06,8,-10))),
 (.48,dict(p=(-.02,-.14,-.24),pel=(-12,2,2),sp=(-14,2,4),hd=(4,8),hl=(.56,1.06,.06),hr=(-.58,1.12,-.16),er=(-.6,-.6,-.5),tr=(-.5,.7,.5),fl=(.13,.05,-.06,10,8))),
 (.72,dict(p=(.02,-.15,-.22),pel=(-4,10,3),sp=(-4,20,3),hd=(-6,18),hl=(.46,.92,.10),hr=(-.46,.94,.02),fl=(.14,0,-.18,12,0),tr=(-.6,.45,.65),tl=(.1,.0,1))),
 (1.05,dict(p=(-.02,-.15,-.23),pel=(-8,9,-3),sp=(-6,22,-3),hd=(6,20),hl=(.44,.88,.08),hr=(-.46,.90,.0))),
 (1.40,dict(p=(.02,-.12,-.22),pel=(-4,8,2),sp=(-2,18,2),hd=(-3,14),hl=(.42,.90,.10),hr=(-.42,.90,.06),fr=(-.15,0,-.42,-22,0),tr=(-.55,.35,.75))),
 (1.90,dict(p=(0,-.05,-.24),pel=(0,2,0),sp=(0,10,0),hd=(0,4),hl=(.30,.90,-.14),hr=(-.30,.90,-.12),tl=(.1,-.3,1),tr=(.05,-.2,1),el=(.6,-.3,-.8),er=(-.6,-.3,-.8)))],base=con(FERMO,hr=(-.30,1.1,.36),hl=(.32,1.0,.2),tr=(.0,.55,.8)))
save(g,blob,F); print(len(g['animations']),'clip',os.path.getsize(F)//1024,'KB')
