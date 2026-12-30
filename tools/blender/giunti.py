"""Controllo delle articolazioni: python tools/blender/giunti.py nome [...] [--lineare]

Per ogni clip del gioco misura quanto ogni triangolo si allunga o si schiaccia rispetto alla posa di riposo e lo assegna al giunto piu' vicino.
Per giunto: percentuale di stoffa stirata oltre 1.9 volte / raccolta sotto .35 (pieghe interne). Legge i modelli alleggeriti (assets/)."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from compenetra import *
CLIPS=['Stanco_Idle_Loop','Stanco_Walk_Loop','Anziano_Attesa_Loop','Anziano_Curvo_Loop','Anziano_Svelto_Loop','Anziano_Zoppo_Loop','Anziano_Bastonata','Anziano_Rovescio','Anziano_Schiaffo','Anziano_Presa','Anziano_Dolore','Morte_Anziano','Zombie_Walk_Fwd_Loop','Jog_Fwd_Loop','Sprint_Loop','Sword_Attack','Sword_Regular_A','Sword_Regular_B','Sword_Regular_C','Sword_Dash_RM','Sword_Idle','Zombie_Scratch','Melee_Hook','Punch_Cross','Spell_Simple_Shoot','TreeChopping_Loop','Shield_OneShot','Idle_Shield_Loop','Idle_FoldArms_Loop','Idle_Talking_Loop','Hit_Chest','Hit_Head','Hit_Knockback','Push_Loop','Roll','Death01','LayToIdle','Fixing_Kneeling','Consume','Critico_Spalle_Punta','Critico_Spalle_Taglio','Risposta_Punta','Risposta_Taglio','Parata_Perfetta','Colto_Spalle','Morte_Spalle','Colto_Fronte','Sbilanciato']
if os.environ.get('CLIP'): CLIPS=os.environ['CLIP'].split(',')
GIUNTI={'spalla':'upperarm_','gomito':'lowerarm_','polso':'hand_','anca':'thigh_','ginocchio':'calf_','caviglia':'foot_','collo':'neck_01','vita':'spine_01'}
def tele(P,F):
    a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; u=b-a; v=c-a; return u,v
def controlla(n,passi=6):
    m=Modello(os.environ.get('MODELLI',A)+'/'+n+'.glb'); m.gobba=0.; F=m.F; u,v=tele(m.P,F); ar=np.linalg.norm(np.cross(u,v),axis=1)/2; ok=ar>2e-7; F=F[ok]; u,v,ar=u[ok],v[ok],ar[ok]
    lu=np.linalg.norm(u,axis=1); e1=u/lu[:,None]; vx=(v*e1).sum(1); vy=np.linalg.norm(v-e1*vx[:,None],axis=1)   # base 2D a riposo: [[lu,vx],[0,vy]]
    M,B=m.mondo(); C0=(m.P[F].mean(1)); K=[];Nm=[]
    from glb import BN; from posa import IBMX
    bind=np.linalg.inv(m.I.reshape(-1,4,4))
    for g,b in GIUNTI.items():
        for k in(('l','r') if b.endswith('_') else ('',)): K.append(bind[[x for x in range(len(m.J)) if m.n[m.J[x]]['name']==b+k][0]][:3,3]); Nm.append(g)
    K=np.array(K); gi=np.argmin(np.linalg.norm(C0[:,None]-K[None],axis=2),axis=1); Nm=np.array(Nm)[gi]; tot={g:ar[Nm==g].sum() for g in GIUNTI}; peg={g:[0,'',0,0] for g in GIUNTI}; som={g:0. for g in GIUNTI}; pie=dict(som); q=0; out={}
    for c in CLIPS:
        C=Clip(c)
        for t in (np.arange(passi)+.5)/passi:
            P,N=m.posa(C(t*C.d)); a,b=tele(P,F); x=a/lu[:,None]; y=(b-x*vx[:,None])/np.maximum(vy,1e-6)[:,None]; xx,yy,xy=(x*x).sum(1),(y*y).sum(1),(x*y).sum(1); D=np.sqrt(np.maximum(0,(xx-yy)**2/4+xy**2)); s1=np.sqrt((xx+yy)/2+D); s2=np.sqrt(np.maximum(0,(xx+yy)/2-D)); male=s1>1.9; q+=1; pi=(s2<.35)&~male
            for g in GIUNTI:
                k=Nm==g; z=100*(ar[k]*male[k]).sum()/max(tot[g],1e-9); som[g]+=z; pie[g]+=100*(ar[k]*pi[k]).sum()/max(tot[g],1e-9)
                if z>peg[g][0]: i=np.nonzero(k&male)[0]; peg[g]=[z,f'{c}@{t:.2f}',float(np.percentile(s1[k],99)),np.round(np.average(C0[i],axis=0,weights=ar[i]),2)]
    print(f'== {n}: tri {len(F)}  '+'  '.join(f"{g} {som[g]/q:.1f}/{pie[g]/q:.1f}%" for g in GIUNTI))
    for g in GIUNTI: print(f'   {g:10} peggiore {peg[g][0]:.1f}% in {peg[g][1]}, stiro p99 {peg[g][2]:.2f}, vicino a {peg[g][3]}')
    return som
if __name__=='__main__':
    for n in [x for x in sys.argv[1:] if not x.startswith('--')]: controlla(n)
