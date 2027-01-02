"""Aggiunge ad assets/anims.glb due clip nostre: in piedi e camminata di gente stanca, con le spalle giu'.

Le gambe vengono dalle clip Quaternius (CC0); busto, spalle e braccia sono costruiti qui, perche' le originali tengono
la guardia: busto avanti, clavicole alte, gomiti larghi. Uso: python tools/clip_stanche.py   (rilanciabile: sostituisce le proprie clip)
"""
import sys,os,json,struct,math
import numpy as np
from scipy.spatial.transform import Rotation as R
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/blender']
from glb import BN,save
F=H+'/../assets/anims.glb'; b=open(F,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); blob=bytearray(b[28+n:])
base=g.get('extras',{}).get('base')
if base: g['accessors']=g['accessors'][:base[0]]; g['bufferViews']=g['bufferViews'][:base[1]]; blob=blob[:base[2]]; g['animations']=g['animations'][:base[3]]; g['extras'].pop('boss',None)   # le combo dei boss (clip_boss.py) stanno in coda: vanno rifatte dopo
else: g['extras']={'base':[len(g['accessors']),len(g['bufferViews']),len(blob),len(g['animations'])]}
N={x['name']:x for x in g['nodes'][:len(BN)]}; PAR={g['nodes'][c]['name']:x['name'] for x in g['nodes'][:len(BN)] for c in x.get('children',[])}
rq={k:R.from_quat(N[k].get('rotation',[0,0,0,1])) for k in BN}; rt={k:np.array(N[k].get('translation',[0,0,0]),float) for k in BN}
TW={}
for k in BN: TW[k]=TW[PAR[k]]*rq[k] if k in PAR else rq[k]              # orientamento a T
def acc(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; t={5122:np.int16,5126:np.float32}[a['componentType']]; k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; r=np.frombuffer(bytes(blob),t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k).astype(float); return r/32767 if a.get('normalized') else r
def clip(nome):
    a=next(a for a in g['animations'] if a['name']==nome); r={}
    for c in a['channels']: s=a['samplers'][c['sampler']]; r[BN[c['target']['node']],c['target']['path']]=(acc(s['input'])[:,0],acc(s['output']))
    return r,max(t[-1] for t,_ in r.values())
def val(c,k,p,t,d):
    if (k,p) not in c: return d
    T,V=c[k,p]
    if len(T)<2: return V[0]
    i=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-2)); f=(t-T[i])/(T[i+1]-T[i]); a,q=V[i],V[i+1]; q=-q if p=='rotation' and a@q<0 else q; return a*(1-f)+q*f
def add(a,ct,ty,norm=False,mm=False):
    while len(blob)%4: blob.append(0)
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes)); blob.extend(a.tobytes()); d=dict(bufferView=len(g['bufferViews'])-1,componentType=ct,count=len(a),type=ty)
    if norm: d['normalized']=True
    if mm: d['min']=[float(a.min())]; d['max']=[float(a.max())]
    g['accessors'].append(d); return len(g['accessors'])-1
E=lambda ax,d:R.from_euler(ax,d,degrees=True)
def alto(p,osc,yaw,roll,clav,av,fuori,avanti,gomito,capo,testa=(0,0)):
    """Orientamenti nel mondo del busto: p = orientamento del bacino, angoli in gradi. avanti/gomito = (sinistro, destro)."""
    W={}; s1=p*E('X',.5+osc)*E('Y',yaw*.3)*E('Z',roll); s2=s1*E('X',6)*E('Y',yaw*.3); s3=s2*E('X',9+osc)*E('Y',yaw*.4); W['spine_01'],W['spine_02'],W['spine_03']=s1,s2,s3
    W['neck_01']=s3*E('X',5)*E('Y',-yaw*.5); W['Head']=E('Y',testa[1])*E('X',capo+testa[0])   # lo sguardo resta fermo mentre il busto si muove
    for i,(q,s) in enumerate((('l',1),('r',-1))):
        c=s3*E('X',-9)*E('Y',-s*av)*E('Z',-s*clav); u=E('Y',s3.as_euler('YXZ',degrees=True)[0]*.5)*E('X',-avanti[i])*E('Z',-s*(90-fuori)); f=u*E('X',24)*E('Y',-s*gomito[i]); h=f*E('X',10)*E('Y',-s*5)
        W['clavicle_'+q],W['upperarm_'+q],W['lowerarm_'+q],W['hand_'+q]=c,u,f,h
    return W
def scrivi(nome,D,fr,fps=30):
    ts=np.linspace(0,D,max(2,round(D*fps)+1)); K={}; PT=[]; RT=[]
    for t in ts:
        W,lo,pel,root=fr(t); L={}
        for k in BN:
            if k in W: L[k]=(W[k],True)
        Wd={}
        for k in BN:                             # orientamento assoluto = delta nel mondo * posa a T
            pw=Wd[PAR[k]] if k in PAR else R.identity(); w=W[k]*TW[k] if k in W else pw*(lo[k] if k in lo else rq[k]); Wd[k]=w; K.setdefault(k,[]).append((pw.inv()*w).as_quat())
        PT.append(pel); RT.append(root)
    ti=add(ts.astype(np.float32),5126,'SCALAR',mm=True); z=add(np.zeros(1,np.float32),5126,'SCALAR',mm=True); S=[];C=[]
    for k,q in K.items():
        q=np.array(q)
        for i in range(1,len(q)): q[i]*=1 if q[i]@q[i-1]>0 else -1
        co=np.abs(q-q[0]).max()<1e-4; S.append(dict(input=z if co else ti,output=add(np.round((q[:1] if co else q)*32767).astype(np.int16),5122,'VEC4',True))); C.append(dict(sampler=len(S)-1,target=dict(node=BN.index(k),path='rotation')))
    for k,v in(('pelvis',PT),('root',RT)):
        if v[0] is not None: S.append(dict(input=ti,output=add(np.array(v).astype(np.float32),5126,'VEC3'))); C.append(dict(sampler=len(S)-1,target=dict(node=BN.index(k),path='translation')))
    g['animations'].append(dict(name=nome,samplers=S,channels=C)); print(nome,round(D,2),'s',len(ts),'fotogrammi')
s_=lambda x:math.sin(2*math.pi*x)
def fermo(D=5.):
    ab,ks=1.6,5.                                 # gambe quasi unite, ginocchia appena molli
    def f(t):
        u=t/D; o=.7*s_(u); W=alto(R.identity(),o,1.2*s_(u+.2),.5*s_(u+.35),14-1.1*s_(u+.06),20-1.5*s_(u+.06),9.5+.5*s_(u),(4+.8*s_(u+.1),3+.8*s_(u+.15)),(17,20),7,(1.2*s_(u+.4),1.6*s_(u+.7))); W['pelvis']=R.identity()
        for q,s in(('l',1),('r',-1)): T=E('Y',s*7); W['thigh_'+q]=T*E('X',-ks)*E('Z',s*ab); W['calf_'+q]=T*E('X',ks*1.0)*E('Z',s*ab); W['foot_'+q]=T; W['ball_'+q]=T
        Lc=np.linalg.norm(rt['calf_l']); Lf=np.linalg.norm(rt['foot_l']); dy=(Lc+Lf)*(1-math.cos(math.radians(ks))*math.cos(math.radians(ab))); up=TW[PAR['pelvis']].inv().apply([0,-dy,-.006]); return W,{},rt['pelvis']+up,None
    scrivi('Stanco_Idle_Loop',D,f)
def passo(nome,src,curva,braccia,gomito,capo):
    c,D=clip(src); LEG=[k for k in BN if k.startswith(('thigh','calf','foot','ball'))]
    def gamba(t,q): # quanto e' avanti la coscia, -1..1
        w=R.identity()
        for k in('root','pelvis','thigh_'+q): w=w*R.from_quat(val(c,k,'rotation',t%D,rq[k].as_quat()))
        return w.apply(rt['calf_'+q]/np.linalg.norm(rt['calf_'+q]))[2]
    Z={q:np.array([gamba(t,q) for t in np.linspace(0,D,48,endpoint=False)]) for q in 'lr'}; me={q:(z.max()+z.min())/2 for q,z in Z.items()}; am={q:(z.max()-z.min())/2 for q,z in Z.items()}
    def f(t):
        L,Q=[(gamba(t-.03,q)-me[q])/am[q] for q in 'lr']; rw=R.from_quat(val(c,'root','rotation',t,rq['root'].as_quat())); pw=rw*R.from_quat(val(c,'pelvis','rotation',t,rq['pelvis'].as_quat())); dp=pw*TW['pelvis'].inv(); y,x,z=dp.as_euler('YXZ',degrees=True); p=E('Y',y*.6)*E('X',curva)*E('Z',z*.6)
        # le gambe tengono l'orientamento originale nel mondo anche se il bacino si raddrizza
        W=alto(p,0,2.2*(L-Q)/2,0,14,20,8.5,(4+braccia*Q,4+braccia*L),(gomito+4*Q,gomito+4*L),capo,(0,0)); W['pelvis']=p; lo={k:R.from_quat(val(c,k,'rotation',t,rq[k].as_quat())) for k in LEG}
        for q in 'lr': W['thigh_'+q]=dp*(TW['pelvis']*lo['thigh_'+q])*TW['thigh_'+q].inv(); W['thigh_'+q]=pw*lo['thigh_'+q]*TW['thigh_'+q].inv(); lo.pop('thigh_'+q)
        return W,lo,val(c,'pelvis','translation',t,rt['pelvis']),val(c,'root','translation',t,rt['root'])
    scrivi(nome,D,f)
fermo(); passo('Stanco_Walk_Loop','Walk_Loop',1.5,10,20,7)   # del protagonista fuori dal combattimento; gli anziani hanno clip_anziani.py
save(g,blob,F); print(len(g['animations']),'clip',os.path.getsize(F)//1024,'KB')
