"""Aggiunge ad assets/anims.glb le combo dei sei boss e scrive src/mosse.json con i tempi.

Ogni combo e' un movimento solo, a pose chiave, tagliato in una clip per colpo: il taglio cade sulla stessa posa, quindi fra un colpo e l'altro non c'e' salto.
Ogni colpo ha quattro tempi, come nelle analisi degli attacchi di Dark Souls 3: posa di carica (sagoma propria), pausa, colpo, posa di fine; il ritorno in guardia sta
solo dopo l'ultimo colpo ed e' il momento per rispondere. Il corpo parte prima del braccio, il piede d'appoggio arriva un attimo prima del contatto.
Uso: python tools/clip_boss.py   (pochi secondi: riscrive solo le proprie clip, in coda al file)

src/mosse.json: {clip: [durata, contatto inizio, contatto fine]}.
"""
import os,re
_q=os.path.dirname(os.path.abspath(__file__)); _leggi=lambda n:open(f'{_q}/{n}.py').read()
# dei due generatori servono le funzioni, non le clip: si tiene il resto del file com'e' e si riscrive solo la coda coi boss
_a=_leggi('clip_stanche').split("fermo(); passo('Stanco")[0]; _a=re.sub(r"(?m)^base=.*\n",'',_a); _a=re.sub(r"(?m)^if base:.*\n^else:.*\n","""_x=g.setdefault('extras',{})
if 'boss' in _x: base=_x['boss']; g['accessors']=g['accessors'][:base[0]]; g['bufferViews']=g['bufferViews'][:base[1]]; blob=blob[:base[2]]; g['animations']=g['animations'][:base[3]]
else: _x['boss']=[len(g['accessors']),len(g['bufferViews']),len(blob),len(g['animations'])]
""",_a); _v='ts=np.linspace(0,D,max(2,round(D*fps)+1))'; assert _v in _a; _a=_a.replace(_v,'ts=ISTANTI if ISTANTI is not None else np.linspace(0,D,max(2,round(D*fps)+1))'); ISTANTI=None; exec(compile(_a,'clip_stanche.py','exec'))
PK={}; AUTO=''; POLSO,TORCE=52,72   # lati con la mano libera (torsione di riposo); gradi concessi a polso e avambraccio
_b=_leggi('clip_critiche'); _b=_b.split('# ---------------------------------------------------------------- chi colpisce')[0].replace('from clip_stanche import *\n','')+re.search(r'(?m)^GUARDIA=.*$',_b)[0]; 
_v="d=(g_.inv()*h).as_quat()"; assert _v in _b; _b=_b.replace(_v,"h=g_ if q in AUTO else h; "+_v)
_v="if giri is None: gi=min(range(-80,81,4),key=lambda a:(prova(a)[6]/65)**2+(a/60)**2)"; assert _v in _b
def _arco(a,b): # rotazione minima fra due versi, come setFromUnitVectors
    q=np.r_[np.cross(a,b),1+np.dot(a,b)]; return R.from_quat(q) if np.linalg.norm(q)>1e-6 else R.from_euler('Y',180,degrees=True)
def _omero(C,U,k): # quanto l'omero gira sul suo asse, misurato come in tools/test/snodi.cjs
    rif=R.from_rotvec([-.62,0,0])*_arco(np.array([k,0,0.]),_u([k*.3,-.95,0])); sp=C.inv()*U; d0=rif.apply([k,0,0]); q=((_arco(d0,sp.apply([k,0,0]))*rif).inv()*sp).as_quat(); t=math.degrees(2*math.atan2(q[0],q[3])); return (t+180)%360-180
_u=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def _costo(r,a): return (r[6]/55)**2+(a/60)**2+(math.degrees((r[5].inv()*r[3].inv()*r[4]).magnitude())/45)**2
_b=_b.replace(_v,"if giri is None: gi=min(range(-96,97,8),key=lambda a:(lambda r:(0 if q in AUTO else _costo(r,a))+(a/110)**2+2*(max(0,abs(_omero(C,telaio((s,0,0),(0,-s,0),r[0],r[1]),s))-35)/45)**2)(prova(a)))")
_v="u,n,l,g_,h,tw,k=prova(gi); d=[k,0,0,90];"; assert _v in _b
_b=_b.replace(_v,"u,n,l,g_,h,tw,k=prova(gi); k+=360*round((PK.get(q,k)-k)/360); k=min(max(k,-200),200); PK[q]=k; tw=R.from_euler('X',max(-TORCE,min(TORCE,k)),degrees=True); _p=(tw.inv()*g_.inv()*h).as_rotvec(); _g=math.degrees(np.linalg.norm(_p)); note['voluto '+q]=max(note.get('voluto '+q,0),_g); _p=_p*min(1,(POLSO-12+12*math.tanh(max(0,_g-POLSO+12)/12))/max(_g,1e-6) if _g>POLSO-12 else 1); h=g_*tw*R.from_rotvec(_p);")
exec(compile(_b,'clip_critiche.py','exec'))
TEMPI={}
def serie(nome,base,colpi,torna=.8,attesa=.45,solo=None):
    """colpi: [(tipo, {c: carica, h: pausa, s: colpo, d: dopo, L: passo, q: piede, corsa: (passi, lungo, tempo), ...A, B, C: ritocchi alle tre pose})]"""
    K=[(0,{})]; t=0.; zc=0.; F={'l':list(base['fl']),'r':list(base['fr'])}; bp=np.array(base['p'],float); tagli=[0.]; con=[]
    def k(T,**v): K.append((round(T,4),v))
    for i,(tipo,o) in enumerate(colpi):
        P=POSE[tipo]; A,M,B=[{**P[j],**base.get('stile',{}).get(j,{}),**base.get('stile',{}).get((tipo,j),{}),**o.get('ABC'[j],{})} for j in range(3)]
        c,h,s,d,L=o.get('c',.5),o.get('h',.25),o.get('s',.24),o.get('d',.22),o.get('L',.30); q=o.get('q','l' if i%2==0 else 'r'); altro='r' if q=='l' else 'l'
        def posa(T,v,z,solo=None):
            v=dict(v); p=v.pop('p',None); e={a:b for a,b in v.items() if solo is None or a in solo}
            if p is not None and (solo is None or 'p' in solo): e['p']=(bp[0]+p[0],bp[1]+p[1],bp[2]+p[2]+z)
            if 'p' in e: e['root']=(z,)
            for m in('hl','hr'):
                if m in e: e[m]=(*e[m][:2],e[m][2]+z)
            k(T,**e)
        CORPO=('p','pel','sp','hd'); BR=('hl','hr','el','er','tl','tr')
        # carica: bacino e busto prima, braccia dopo; poi la posa resta viva, si carica ancora un poco
        if 'via' in o: posa(t+c*.5,o['via'],zc)   # dove passa l'arma per arrivare alla carica senza attraversare il corpo
        posa(t+c*.78,A,zc,CORPO); posa(t+c,A,zc,BR); ts=t+c+h
        vivo={a:tuple(np.array(A[a],float)*(1.07 if a in('pel','sp') else 1)+(np.array([0,.015,-.02]) if a in('hl','hr') else 0)) for a in A if a in('pel','sp','hl','hr')}; vivo['p']=tuple(np.array(A.get('p',(0,0,0)),float)+[0,-.015,-.015]); posa(ts,vivo,zc)
        if 'corsa' in o: # avvicinamento: passi veri, la posa di carica resta ferma e si legge
            n,lu,dt=o['corsa']
            for j in range(n):
                g='lr'[(j+(q=='r'))%2]; z1=F[g][2]+lu*(1 if j==0 else 2)*(.5 if j==0 else 1); x,_,z0,yaw,_=F[g]
                k(ts+dt*.15,**{'f'+g:(x,.02,z0+.04,yaw*.5,24)}); k(ts+dt*.55,**{'f'+g:(x,.13,(z0+z1)/2+.03,yaw*.4,16)}); k(ts+dt,**{'f'+g:(x,0,z1,yaw*.5,0)}); F[g]=[x,0,z1,yaw*.5,0]; zc=(F['l'][2]+F['r'][2])/2+(.10 if j<n-1 else .02)
                posa(ts+dt*.5,{'p':(0,-.05,.06)},zc-lu*.5,('p',)); posa(ts+dt,{'p':(0,-.085,.05)},zc,('p',)); posa(ts+dt*.5,{a:vivo[a] for a in('hl','hr') if a in vivo},zc-lu*.5); ts+=dt
            posa(ts,{**{a:vivo[a] for a in('pel','sp','hl','hr') if a in vivo},**{a:A[a] for a in('tr','tl','er','el') if a in A}},zc); q='lr'[(n+(q=='r'))%2]; altro='r' if q=='l' else 'l'
        # passo che porta il peso sul colpo
        x,_,z0,yaw,_=F[q]; z1=z0+L*2 if abs(L)>0 else z0; tc=ts+s*.55
        if L: k(ts-min(.10,h*.5) if 'corsa' not in o else ts+.005,**{'f'+q:(x,0,z0,yaw,6)}); k(ts+s*.22,**{'f'+q:(x,.07,(z0+z1)/2,yaw,10)}); k(tc-.02,**{'f'+q:(x,0,z1,yaw,0)}); F[q]=[x,0,z1,yaw,0]
        else: k(ts+s*.5,**{'f'+q:tuple(F[q])})
        zd=(F['l'][2]+F['r'][2])/2
        posa(ts+s*.45,M,(zc+zd)/2,CORPO); posa(tc,M,zd,BR); posa(ts+s*.85,B,zd,CORPO); posa(ts+s,B,zd,BR)
        x,_,z0,yaw,_=F[altro]; gap=F[q][2]-z0; k(ts+s,**{'f'+altro:(x,0,z0,yaw,min(52,16+46*max(0,gap)))})
        zc=zd; con.append((tc-.05,tc+.11))
        # fine: il peso ricade, rimbalza poco, resta
        r={a:tuple(np.array(B[a],float)*(.90 if a in('pel','sp') else 1)) for a in B if a in('pel','sp')}; r['p']=tuple(np.array(B.get('p',(0,0,0)),float)+[0,-.02,.01]); posa(ts+s+d*.55,r,zc); t=ts+s+d
        if i<len(colpi)-1: # il piede dietro raggiunge l'altro mentre si ricarica
            tagli.append(t); g=altro; x,_,z0,yaw,_=F[g]; z1=F[q][2]-.16
            if z1-z0>.06: c2=colpi[i+1][1].get('c',.5); k(t,**{'f'+g:(x,0,z0,yaw,26)}); k(t+c2*.45,**{'f'+g:(x,.06,(z0+z1)/2,yaw,14)}); k(t+c2*.85,**{'f'+g:(x,0,z1,yaw,0)}); F[g]=[x,0,z1,yaw,0]; zc=(F['l'][2]+F['r'][2])/2
    # recupero: fermo nella posa finale (la finestra per colpire), poi in guardia
    t+=attesa; posa(t,r,zc); z=zc; bl,br=base['fl'],base['fr']; g,a='lr' if F['l'][2]<F['r'][2] else 'rl'
    k(t,**{'f'+g:(*F[g][:2],F[g][2],F[g][3],min(46,12+40*abs(F['l'][2]-F['r'][2])))}); m=(F['l'][2]+F['r'][2])/2; bb={'l':bl,'r':br}; zf=F[a][2]-bb[a][2]; z1=zf+bb[g][2]
    k(t+torna*.35,**{'f'+g:(bb[g][0],.06,(F[g][2]+z1)/2,bb[g][3],14)}); k(t+torna*.68,**{'f'+g:(bb[g][0],0,z1,bb[g][3],0)}); k(t+torna*.7,**{'f'+a:(bb[a][0],0,F[a][2],bb[a][3],0)})
    posa(t+torna*.45,dict(hr=(-.48,1.10,.38),tr=(-.05,.80,.60),er=(-.7,-.5,-.4)) if base.get('armato',True) else dict(hr=(-.46,1.06,.36),hl=(.46,1.06,.36)),z+(zf-z)*.45)   # l'arma torna alta, di fianco alle gambe
    k(t+torna,p=(bp[0],bp[1],bp[2]+zf),root=(zf,),fl=(*bl[:2],bl[2]+zf,*bl[3:]),fr=(*br[:2],br[2]+zf,*br[3:]),**{a:base[a] for a in('pel','sp','hd','el','er','tl','tr')},**{a:(*base[a][:2],base[a][2]+zf) for a in('hl','hr')}); T=t+torna; tagli.append(T)
    global AUTO; PK.clear(); AUTO=base.get('auto','l'); un={}
    for a,v in K: un.setdefault(a,{}).update(v)
    K=sorted(un.items()); pr={}; vero=globals()['scrivi']; globals()['scrivi']=lambda n,D,fr,fps=30: (pr.update(D=D,fr=fr),[fr(j/12) for j in range(int(D*12)+1)]); crea(nome,K,base.get('armato',True),{a:v for a,v in base.items() if a in CAN}); globals()['scrivi']=vero
    out=[]
    for i,(a,b) in enumerate(zip(tagli,tagli[1:])):
        if solo and i+1 not in solo: continue   # i primi colpi sono gli stessi di un'altra serie
        z0=pr['fr'](a)[3][2]
        N=max(2,round((b-a)*30)+1); q=[pr['fr'](min(a+u,T)) for u in np.linspace(0,b-a,N)]; out.append((f'{nome}_{i+1}',b-a,[(W,l,p,r-np.array([0,0,z0])) for W,l,p,r in q],[round(b-a,3),round(con[i][0]-a,3),round(con[i][1]-a,3)]))
    return out
# ---------------------------------------------------------------- pose: carica, contatto, fine. Spostamenti del bacino rispetto alla guardia
TAGLIO_L=dict(hl=(.26,1.14,.50),tl=(-.5,.75,.3),el=(.6,-.75,-.2))
POSE={
 # di dritto, da destra: l'arma lontana dietro la spalla, il petto girato via
 'dx':(dict(p=(-.03,-.06,-.07),pel=(-28,2,-3),sp=(-34,6,-3),hd=(4,3),hr=(-.56,1.30,-.20),tr=(-.45,.45,-.75),er=(-.6,-.4,-.5),**TAGLIO_L),
       dict(p=(.0,-.12,.05),pel=(4,8,0),sp=(8,14,1),hd=(0,6),hr=(-.22,1.14,.56),tr=(-.25,.04,1),er=(-.6,-.7,-.1),hl=(.46,1.02,.06)),
       dict(p=(.03,-.14,.06),pel=(20,8,2),sp=(32,16,4),hd=(-6,8),hr=(.20,1.02,.46),tr=(.85,-.10,.50),er=(-.5,-.8,.1),hl=(.50,1.00,-.10),tl=(.1,.2,.9))),
 # di rovescio, da sinistra: il braccio incrociato davanti al petto, la spalla destra avanti
 'sx':(dict(p=(.04,-.09,-.05),pel=(22,5,2),sp=(36,10,3),hd=(-8,4),hr=(.20,1.22,.34),tr=(.80,.55,-.05),er=(-.7,-.6,.2),hl=(.46,.98,-.06),tl=(.1,.3,.9),el=(.7,-.3,-.6)),
       dict(p=(.0,-.12,.05),pel=(0,8,0),sp=(-2,14,0),hd=(0,6),hr=(-.30,1.12,.56),tr=(-.10,.05,1),er=(-.7,-.6,-.1),hl=(.40,1.04,.16)),
       dict(p=(-.04,-.13,.04),pel=(-16,6,-2),sp=(-28,12,-5),hd=(6,6),hr=(-.62,1.12,.22),tr=(-.92,.05,.30),er=(-.5,-.8,-.3),hl=(.34,1.10,.30),tl=(-.4,.7,.5))),
 # dall'alto: il corpo si allunga, l'arma dietro la testa; poi tutto il peso in terra
 'alto':(dict(p=(-.02,.0,-.07),pel=(-14,-5,-2),sp=(-18,-12,-4),hd=(4,-2),hr=(-.34,1.80,-.06),tr=(.05,.50,-.85),er=(-.9,.0,.3),hl=(.26,1.24,.42),tl=(-.3,.8,.4),el=(.8,-.5,-.2)),
       dict(p=(.0,-.18,.08),pel=(6,16,1),sp=(8,30,2),hd=(0,6),hr=(-.16,1.10,.64),tr=(.02,.25,.97),er=(-.6,-.7,.0),hl=(.44,1.00,.04)),
       dict(p=(.01,-.27,.08),pel=(10,22,2),sp=(12,38,3),hd=(-2,2),hr=(-.10,.74,.60),tr=(.04,-.42,.90),er=(-.6,-.7,-.2),hl=(.46,.88,.02),tl=(.1,.0,1))),
 # obliquo, dalla spalla destra al fianco sinistro
 'obl':(dict(p=(-.03,-.03,-.06),pel=(-22,-2,-3),sp=(-28,-6,-4),hd=(4,2),hr=(-.50,1.62,-.14),tr=(-.15,.60,-.75),er=(-.8,-.2,.1),**TAGLIO_L),
       dict(p=(.0,-.13,.06),pel=(6,10,1),sp=(10,20,2),hd=(0,6),hr=(-.20,1.10,.58),tr=(-.05,.20,.97),er=(-.6,-.7,.0),hl=(.46,1.00,.04)),
       dict(p=(.03,-.18,.06),pel=(18,12,3),sp=(28,26,5),hd=(-6,4),hr=(.16,.82,.48),tr=(.60,-.45,.65),er=(-.5,-.8,.0),hl=(.50,.96,-.12),tl=(.1,.2,.9))),
 # dal basso: l'arma trascinata dietro, poi sale davanti
 'su':(dict(p=(-.03,-.17,-.06),pel=(-30,12,-3),sp=(-30,22,-4),hd=(6,-8),hr=(-.52,.84,-.28),tr=(-.25,-.40,-.88),er=(-.5,-.3,-.8),hl=(.34,1.00,.40),tl=(-.3,.7,.6),el=(.8,-.5,-.3)),
       dict(p=(.0,-.12,.07),pel=(2,8,0),sp=(4,10,1),hd=(0,2),hr=(-.28,1.02,.56),tr=(-.05,.35,.93),er=(-.6,-.7,-.1),hl=(.44,1.00,.06)),
       dict(p=(.02,-.05,.07),pel=(16,0,2),sp=(20,-6,4),hd=(-4,0),hr=(-.10,1.58,.50),tr=(.30,.94,.05),er=(-.8,-.4,.3),hl=(.48,.98,-.10),tl=(.1,.2,.9))),
 # di punta: l'arma tesa all'altezza del fianco, il busto di profilo
 'punta':(dict(p=(-.03,-.13,-.10),pel=(-30,2,-3),sp=(-32,6,-2),hd=(0,6),hr=(-.42,1.10,-.26),tr=(.05,.06,1),er=(-.5,-.2,-.9),hl=(.22,1.20,.46),tl=(-.2,.6,.8),el=(.8,-.5,-.3)),
       dict(p=(.0,-.19,.08),pel=(22,8,2),sp=(20,14,2),hd=(0,4),hr=(-.10,1.18,.66),tr=(.02,.02,1),er=(-.5,-.85,-.1),hl=(.46,1.00,-.06)),
       dict(p=(.0,-.21,.10),pel=(28,9,2),sp=(26,16,2),hd=(0,4),hr=(-.05,1.14,.70),tr=(.03,-.02,1),er=(-.5,-.85,-.1),hl=(.48,1.00,-.12),tl=(.1,.2,.9))),
 # giravolta: il giro lo fa il gioco, qui il corpo si raccoglie e poi si apre
 'gira':(dict(p=(.04,-.20,-.02),pel=(26,8,2),sp=(38,14,3),hd=(-16,4),hr=(.12,1.08,.46),tr=(.90,.10,.25),er=(-.7,-.7,.1),hl=(.50,.95,-.22),tl=(.1,.3,.9),el=(.7,-.4,-.5)),
       dict(p=(.0,-.15,.0),pel=(-4,5,0),sp=(-10,8,-2),hd=(4,4),hr=(-.52,1.14,.34),tr=(-.85,.0,.50),er=(-.5,-.8,-.2),hl=(.56,1.14,.10),tl=(.6,.1,.6)),
       dict(p=(-.02,-.13,.0),pel=(-14,5,-1),sp=(-22,10,-3),hd=(6,5),hr=(-.62,1.08,.14),tr=(-.93,-.10,.25),er=(-.5,-.8,-.3),hl=(.52,1.10,.16),tl=(.5,.2,.7))),
 # braccio sinistro: scudo in faccia
 'scudo':(dict(p=(.03,-.11,-.08),pel=(24,4,2),sp=(26,8,2),hd=(-4,5),hl=(.34,1.16,.14),tl=(-.1,.95,.2),el=(.8,-.5,-.4),hr=(-.42,.96,.16),tr=(-.3,.3,.9),er=(-.6,-.5,-.6)),
       dict(p=(.0,-.15,.07),pel=(-16,8,0),sp=(-18,14,0),hd=(0,4),hl=(.24,1.24,.60),tl=(-.1,1,.1),el=(.8,-.7,.0),hr=(-.50,.98,-.10)),
       dict(p=(.0,-.16,.08),pel=(-22,8,-1),sp=(-24,14,-1),hd=(2,4),hl=(.22,1.22,.62),tl=(-.1,1,.1),el=(.8,-.7,.0),hr=(-.52,1.00,-.16),tr=(-.3,.2,.9))),
 # due mani sopra la testa
 'due':(dict(p=(.0,.0,-.08),pel=(0,-7,0),sp=(0,-16,0),hd=(0,-4),hl=(.20,1.84,.02),hr=(-.20,1.84,.02),tl=(-.25,.95,-.25),tr=(.25,.95,-.25),el=(.9,.1,.3),er=(-.9,.1,.3)),
       dict(p=(.0,-.19,.08),pel=(0,18,0),sp=(0,32,0),hd=(0,8),hl=(.17,1.08,.62),hr=(-.17,1.08,.62),tl=(-.2,-.1,.97),tr=(.2,-.1,.97),el=(.8,-.6,.0),er=(-.8,-.6,.0)),
       dict(p=(.0,-.29,.08),pel=(0,26,0),sp=(0,42,0),hd=(0,2),hl=(.17,.66,.58),hr=(-.17,.66,.58),tl=(-.15,-.55,.82),tr=(.15,-.55,.82),el=(.8,-.5,-.2),er=(-.8,-.5,-.2))),
 # due braccia dal basso in alto
 'alza':(dict(p=(.0,-.25,-.04),pel=(0,20,0),sp=(0,30,0),hd=(0,-10),hl=(.30,.62,.34),hr=(-.30,.62,.34),tl=(-.05,-.35,.93),tr=(.05,-.35,.93),el=(.8,-.2,-.6),er=(-.8,-.2,-.6)),
       dict(p=(.0,-.14,.07),pel=(0,8,0),sp=(0,12,0),hd=(0,0),hl=(.28,1.06,.58),hr=(-.28,1.06,.58),tl=(-.05,.25,.97),tr=(.05,.25,.97),el=(.8,-.6,-.2),er=(-.8,-.6,-.2)),
       dict(p=(.0,-.03,.05),pel=(0,-4,0),sp=(0,-10,0),hd=(0,2),hl=(.28,1.66,.42),hr=(-.28,1.66,.42),tl=(-.05,.80,.55),tr=(.05,.80,.55),el=(.9,-.3,.2),er=(-.9,-.3,.2))),
 # braccia spalancate che si chiudono
 'cesoia':(dict(p=(.0,-.12,-.07),pel=(0,2,0),sp=(0,-6,0),hd=(0,4),hl=(.72,1.26,.06),hr=(-.72,1.26,.06),tl=(.65,.15,.70),tr=(-.65,.15,.70),el=(.3,-.8,-.5),er=(-.3,-.8,-.5)),
       dict(p=(.0,-.15,.07),pel=(0,10,0),sp=(0,16,0),hd=(0,6),hl=(.40,1.14,.52),hr=(-.40,1.14,.52),tl=(-.15,.05,1),tr=(.15,.05,1),el=(.8,-.6,-.1),er=(-.8,-.6,-.1)),
       dict(p=(.0,-.16,.08),pel=(0,12,0),sp=(0,20,0),hd=(0,6),hl=(.20,1.10,.58),hr=(-.20,1.10,.58),tl=(-.25,.0,.97),tr=(.25,.0,.97),el=(.8,-.6,.0),er=(-.8,-.6,.0))),
 # spinta a due braccia
 'spinge':(dict(p=(.0,-.13,-.10),pel=(0,4,0),sp=(0,4,0),hd=(0,4),hl=(.30,1.10,.14),hr=(-.30,1.10,.14),tl=(-.05,.15,1),tr=(.05,.15,1),el=(.7,-.4,-.7),er=(-.7,-.4,-.7)),
       dict(p=(.0,-.16,.08),pel=(0,12,0),sp=(0,18,0),hd=(0,2),hl=(.24,1.16,.64),hr=(-.24,1.16,.64),tl=(-.05,.05,1),tr=(.05,.05,1),el=(.8,-.6,-.1),er=(-.8,-.6,-.1)),
       dict(p=(.0,-.18,.10),pel=(0,14,0),sp=(0,22,0),hd=(0,0),hl=(.22,1.14,.66),hr=(-.22,1.14,.66),tl=(-.05,.0,1),tr=(.05,.0,1),el=(.8,-.6,-.1),er=(-.8,-.6,-.1))),
 # lancio: la sinistra raccoglie dietro e getta avanti, a palmo aperto
 'getta':(dict(p=(.03,-.08,-.06),pel=(22,2,2),sp=(28,-2,3),hd=(-6,3),hl=(.52,1.44,-.12),tl=(.2,.9,-.3),el=(.6,-.5,-.5),hr=(-.40,1.00,.20),tr=(-.3,.55,.75),er=(-.6,-.5,-.5)),
       dict(p=(.0,-.12,.05),pel=(-10,8,0),sp=(-14,14,0),hd=(0,5),hl=(.22,1.30,.56),tl=(-.1,.5,.9),el=(.8,-.6,.1),hr=(-.46,.98,.00)),
       dict(p=(-.02,-.13,.06),pel=(-18,8,-1),sp=(-26,16,-2),hd=(4,5),hl=(-.02,1.14,.54),tl=(-.5,.1,.85),el=(.8,-.6,.1),hr=(-.50,1.00,-.10),tr=(-.3,.4,.85))),
}
# ---------------------------------------------------------------- guardie: la sagoma di partenza di ciascuno
S_=lambda **k:k
NANDO=con(CAN,armato=False,auto='lr',p=(0,-.07,-.01),pel=(0,6,0),sp=(0,14,0),hd=(0,6),fl=(.16,0,.10,12,0),fr=(-.17,0,-.10,-16,0),hl=(.36,.88,.20),hr=(-.38,.90,.20),el=(.7,-.3,-.7),er=(-.7,-.3,-.7),tl=(.0,-.5,.85),tr=(.0,-.5,.85))
ARMATO=con(GUARDIA,p=(0,-.06,-.02),fl=(.14,0,.14,8,0),fr=(-.15,0,-.16,-22,0))
# Ornella: il cartello sta sempre davanti alla spalla sinistra
SC=dict(hl=(.32,1.14,.44),tl=(-.1,.95,.25),el=(.6,-.75,-.2)); ORNELLA=con(ARMATO,auto='',**SC,stile={('obl',2):dict(hr=(.04,.95,.64)),('alto',2):dict(hl=(.40,1.12,.38),el=(.35,-.9,-.25)),0:SC,1:dict(hl=(.46,1.08,.24)),2:dict(hl=(.48,1.06,.20),tl=(.0,.95,.25))})
# Righetti tira di scherma: la sinistra resta indietro, aperta
AP=dict(hl=(.48,1.02,-.02),tl=(.5,.6,-.1),el=(.5,-.7,-.4)); FIANCO={('dx',2):dict(hr=(.08,1.04,.60),tr=(.80,-.05,.60)),('sx',0):dict(hr=(.06,1.20,.56),tr=(.80,.45,.25)),('sx',2):dict(hr=(-.62,1.12,.28),tr=(-.88,.05,.46)),
 ('alto',0):dict(hr=(-.44,1.78,.0),tr=(.10,.55,-.80)),('alto',1):dict(hr=(-.34,1.12,.64),tr=(.18,.25,.95)),('alto',2):dict(hr=(-.34,.80,.62),tr=(.20,-.42,.88)),
 ('obl',2):dict(hr=(.02,.88,.60),tr=(.62,-.40,.68)),('su',0):dict(hr=(-.60,.88,-.22),tr=(-.15,-.40,-.90)),('su',2):dict(hr=(-.30,1.54,.56),tr=(.10,.90,.40)),
 ('punta',1):dict(hr=(-.24,1.18,.64),tr=(.10,.02,1)),('punta',2):dict(hr=(-.20,1.15,.68),tr=(.12,-.02,1))}
GF=dict(hr=(-.46,1.00,.22),tr=(.25,.45,.85))
RIGHETTI=con(ARMATO,**GF,hl=(.34,1.00,.16),stile={**FIANCO,0:dict(hl=(.36,1.10,.30),tl=(.2,.8,.3),el=(.6,-.75,-.2)),1:AP,2:AP})
DIRETTORE=con(ARMATO,**GF,stile=FIANCO,sp=(-4,4,0),pel=(-6,1,0),hl=(.36,.94,.10),tl=(.0,-.5,.85),el=(.7,-.3,-.7))
IVO=con(CAN,armato=False,auto='lr',p=(0,-.08,-.02),pel=(0,4,0),sp=(0,8,0),hd=(0,4),fl=(.17,0,.10,10,0),fr=(-.17,0,-.10,-14,0),hl=(.30,1.08,.40),hr=(-.30,1.08,.40),el=(.7,-.6,-.4),er=(-.7,-.6,-.4),tl=(-.05,.1,1),tr=(.05,.1,1))
SERIE=[
    # Nando affetta: due fette e la mannaia. Uno, due... tre.
    ('Nando_Fette',NANDO,[('dx',S_(c=.55,h=.28,s=.26,d=.20,L=.22)),('sx',S_(c=.22,h=.16,s=.24,d=.24,L=.20)),('due',S_(c=.60,h=.38,s=.26,d=.25,L=.20))],.9,.70),
    ('Nando_Mannaia',NANDO,[('due',S_(c=.62,h=.48,s=.26,d=.25,L=.28))],.9,.80),
    ('Nando_Carica',NANDO,[('su',S_(c=.50,h=.30,s=.28,d=.25,L=.30,corsa=(4,.42,.24)))],.9,.60),
    # Wanda: passa, ripassa e giravolta col mocio steso
    ('Wanda_Passata',ARMATO,[('dx',S_(c=.48,h=.20,s=.22,d=.14,L=.24)),('sx',S_(c=.20,h=.14,s=.22,d=.20,L=.22)),('gira',S_(c=.42,h=.34,s=.46,d=.22,L=0))],.8,.55),
    ('Wanda_Straccio',ARMATO,[('alto',S_(c=.55,h=.36,s=.24,d=.25,L=.26))],.85,.60),
    ('Wanda_Manico',ARMATO,[('punta',S_(c=.45,h=.30,s=.22,d=.25,L=.42,corsa=(2,.40,.20)))],.8,.50),
    ('Wanda_Candeggina',ARMATO,[('alza',S_(c=.50,h=.32,s=.30,d=.20,L=0,A=dict(hr=(-.44,.80,.24),hl=(.44,.80,.24),tr=(-.3,-.2,.9),er=(-.8,-.2,-.6)),B=dict(hr=(-.50,.90,.10),hl=(.50,.90,.10),sp=(0,24,0),tr=(-.35,.0,.9),er=(-.7,-.4,-.6),tl=(.3,.1,.9)),C=dict(hr=(-.54,.96,.00),hl=(.54,.96,.00),sp=(0,30,0),pel=(0,10,0),p=(0,-.15,.06),tr=(-.4,.1,.9),er=(-.7,-.4,-.6),tl=(.4,.2,.9),el=(.7,-.4,-.6))))],.6,.20),
    # Ivo: rincorsa; carica e scarica; cesoia; retromarcia e spinta
    ('Ivo_Rincorsa',IVO,[('spinge',S_(c=.55,h=.55,s=.24,d=.10,L=.20,A=dict(p=(0,-.22,-.12),sp=(0,20,0),pel=(0,12,0),hl=(.30,.86,.24),hr=(-.30,.86,.24)),B=dict(hl=(.28,1.0,.50),hr=(-.28,1.0,.50)),C=dict(hl=(.28,1.06,.46),hr=(-.28,1.06,.46),p=(0,-.10,.05),sp=(0,14,0))))],.5,.1),
    ('Ivo_Carico',IVO,[('alza',S_(c=.55,h=.30,s=.28,d=.24,L=.24)),('due',S_(c=.30,h=.42,s=.24,d=.25,L=.18,A=dict(hl=(.28,1.80,.10),hr=(-.28,1.80,.10),tl=(-.1,.95,.2),tr=(.1,.95,.2)),B=dict(hl=(.28,1.06,.60),hr=(-.28,1.06,.60)),C=dict(hl=(.28,.72,.56),hr=(-.28,.72,.56))))],.9,.80),
    ('Ivo_Cesoia',IVO,[('cesoia',S_(c=.50,h=.32,s=.24,d=.25,L=.26))],.8,.55),
    ('Ivo_Spinta',IVO,[('spinge',S_(c=.60,h=.28,s=.26,d=.25,L=.46,corsa=(1,.34,.24)))],.8,.55),
    # Ornella: uno, due e tre, sempre uguale, da dipendente del mese; il quarto arriva solo in seconda fase
    ('Ornella_Turno',ORNELLA,[('dx',S_(c=.45,h=.20,s=.22,d=.16,L=.24)),('sx',S_(c=.20,h=.16,s=.22,d=.20,L=.24)),('alto',S_(c=.48,h=.30,s=.24,d=.25,L=.34))],.9,.65),
    ('Ornella_Straordinario',ORNELLA,[('dx',S_(c=.45,h=.20,s=.22,d=.16,L=.24)),('sx',S_(c=.20,h=.16,s=.22,d=.20,L=.24)),('alto',S_(c=.48,h=.30,s=.24,d=.32,L=.34)),('gira',S_(c=.40,h=.34,s=.46,d=.22,L=0))],.8,.55,(3,4)),
    ('Ornella_Cartello',ORNELLA,[('scudo',S_(c=.42,h=.22,s=.20,d=.18,L=.24,q='l')),('punta',S_(c=.26,h=.22,s=.22,d=.25,L=.28,q='r'))],.8,.50),
    ('Ornella_Scatto',ORNELLA,[('obl',S_(c=.42,h=.26,s=.24,d=.25,L=.36,corsa=(4,.46,.20)))],.8,.50),
    ('Ornella_Applauso',ORNELLA,[('alto',S_(c=.70,h=.55,s=.24,d=.25,L=.0,A=dict(p=(0,.02,-.05),pel=(0,-6,0),sp=(0,-14,0),hd=(0,-10),hr=(-.40,1.82,.02),hl=(.44,1.36,.36),tl=(.0,1,.1),el=(.5,-.8,-.2)),B=dict(pel=(0,13,0),sp=(0,24,0),hl=(.42,1.02,.46),el=(.4,-.9,-.2)),C=dict(pel=(0,17,0),sp=(0,30,0),hl=(.40,.90,.50),el=(.4,-.9,-.2))))],.9,.60),
    # Righetti firma: un tratto giu', un tratto su... e il punto
    ('Righetti_Firma',RIGHETTI,[('obl',S_(c=.48,h=.22,s=.22,d=.16,L=.22)),('sx',S_(c=.20,h=.16,s=.22,d=.20,L=.20)),('punta',S_(c=.42,h=.48,s=.20,d=.25,L=.40))],.85,.60),
    ('Righetti_Affondo',RIGHETTI,[('punta',S_(c=.50,h=.34,s=.22,d=.25,L=.46,corsa=(3,.48,.19)))],.85,.60),
    ('Righetti_Pratiche',RIGHETTI,[('getta',S_(c=.52,h=.34,s=.24,d=.30,L=.16)),('getta',S_(c=.40,h=.26,s=.24,d=.20,L=0))],.7,.30),
    ('Righetti_Protocollo',RIGHETTI,[('alto',S_(c=.62,h=.46,s=.24,d=.25,L=.20))],.9,.70),
    # Direttore: respinto, respinto... approvato. E la timbratura, a tempo d'orologio
    ('Direttore_Respinto',DIRETTORE,[('dx',S_(c=.62,h=.28,s=.28,d=.22,L=.26)),('sx',S_(c=.26,h=.20,s=.26,d=.24,L=.24)),('alto',S_(c=.60,h=.46,s=.26,d=.25,L=.32))],1.,.75),
    ('Direttore_Approvato',DIRETTORE,[('alto',S_(c=.75,h=.55,s=.26,d=.25,L=.26))],1.,.85),
    ('Direttore_Licenziamento',DIRETTORE,[('su',S_(c=.60,h=.34,via=dict(hr=(-.62,1.02,.08),tr=(-.60,.10,.45),er=(-.5,-.6,-.6)),s=.28,d=.25,L=.38,corsa=(4,.50,.23)))],1.,.70),
    ('Direttore_Timbratura',DIRETTORE,[('alto',S_(c=.60,h=.30,s=.24,d=.16,L=.18)),('alto',S_(c=.34,h=.16,s=.24,d=.16,L=.18)),('alto',S_(c=.34,h=.16,s=.24,d=.25,L=.18))],1.,.80),
    ('Direttore_Cartellini',DIRETTORE,[('getta',S_(c=.55,h=.36,s=.26,d=.20,L=.14))],.8,.35),
]
def scelti(Q,D,gradi=.35,mm=.0015):
    """Fotogrammi che servono: dove il movimento fra due chiavi e' gia' una linea, quelli in mezzo non si scrivono."""
    O=list(Q[0][0]); q=np.stack([[W[k].as_quat() for k in O] for W,*_ in Q]); p=np.array([np.r_[x[2],x[3]] for x in Q]); n=len(Q); L=[0]; i=0
    for a in range(1,n): q[a]*=np.where((q[a]*q[a-1]).sum(-1,keepdims=True)<0,-1,1)
    while i<n-1:
        j=i+1
        while j+1<n and j-i<15:
            f=((np.arange(i+1,j+1)-i)/(j+1-i))[:,None]; m=q[i]*(1-f[...,None])+q[j+1]*f[...,None]; m/=np.linalg.norm(m,axis=-1,keepdims=True); e=2*np.degrees(np.arccos(np.clip(np.abs((m*q[i+1:j+1]).sum(-1)),0,1))).max(); d=np.abs(p[i]*(1-f)+p[j+1]*f-p[i+1:j+1]).max()
            if e>gradi or d>mm: break
            j+=1
        L.append(j); i=j
    return np.array(L)/(n-1)*D
def _una(a):
    import io,contextlib; f=io.StringIO()
    with contextlib.redirect_stdout(f): r=serie(*a)
    return a[0],r,f.getvalue()
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as P:
        for n,r,t in P.imap(_una,SERIE,chunksize=1):
            print(n,t.strip().split('\n')[-1])
            for m,D,Q,te in r: TEMPI[m]=te; ISTANTI=scelti(Q,D); scrivi(m,D,lambda u,Q=Q,D=D:Q[round(u/D*(len(Q)-1))])
    save(g,blob,F); json.dump(TEMPI,open(H+'/../src/mosse.json','w'),separators=(',',':')); print(len(g['animations']),'clip',os.path.getsize(F)//1024,'KB'); print(json.dumps(TEMPI))
