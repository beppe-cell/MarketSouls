"""Unisce le due Universal Animation Library di Quaternius (CC0) in assets/anims.glb.

Uso: python tools/anims.py UAL1.glb UAL2.glb
Tiene solo le clip usate dal gioco, scarta le dita, ricampiona a 30 fps e quantizza.
"""
import sys,json,struct,os,numpy as np
from scipy.spatial.transform import Rotation as R
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from glb import BN,save
U1='Death01 Hit_Chest Hit_Head Idle_Loop Idle_Talking_Loop Interact Jog_Fwd_Loop Push_Loop Roll Sprint_Loop Sword_Attack Sword_Idle Walk_Loop Walk_Formal_Loop Sitting_Idle_Loop Punch_Cross Spell_Simple_Shoot PickUp_Table Fixing_Kneeling'.split()
U2='Consume Hit_Knockback Idle_FoldArms_Loop Idle_No_Loop Idle_Shield_Loop Idle_Shield_Break LayToIdle Melee_Hook OverhandThrow Shield_OneShot Sword_Block Sword_Regular_A Sword_Regular_A_Rec Sword_Regular_B Sword_Regular_B_Rec Sword_Regular_C Sword_Dash_RM TreeChopping_Loop Zombie_Idle_Loop Zombie_Scratch Zombie_Walk_Fwd_Loop Idle_TalkingPhone_Loop'.split()
M1={'DEF-hips':'pelvis','DEF-spine.001':'spine_01','DEF-spine.002':'spine_02','DEF-spine.003':'spine_03','DEF-neck':'neck_01','DEF-head':'Head'}
for s in 'LR':
    for a,b in (('shoulder','clavicle'),('upper_arm','upperarm'),('forearm','lowerarm'),('hand','hand'),('thigh','thigh'),('shin','calf'),('foot','foot'),('toe','ball')): M1[f'DEF-{a}.{s}']=f'{b}_{s.lower()}'
def load(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n]),b[28+n:]
def acc(j,b,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; c={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    return np.frombuffer(b,np.float32,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
j1,b1=load(sys.argv[1]); j2,b2=load(sys.argv[2])
# scheletro di riferimento: UAL2, trasformazioni locali ricavate dalla posa di bind
s=j2['skins'][0]; names=[j2['nodes'][i]['name'] for i in s['joints']]; ib=acc(j2,b2,s['inverseBindMatrices']); ibm=np.stack([ib[names.index(b)] for b in BN])
W={b:np.linalg.inv(ibm[i].reshape(4,4).T.astype(float)) for i,b in enumerate(BN)}
par={}
for n in j2['nodes']:
    for c in n.get('children',[]): par[j2['nodes'][c]['name']]=n['name']
nodes=[]
for b in BN:
    L=W[b] if b=='root' else np.linalg.inv(W[par[b]])@W[b]
    nodes.append(dict(name=b,translation=L[:3,3].tolist(),rotation=R.from_matrix(L[:3,:3]).as_quat().tolist()))
for i,b in enumerate(BN):
    ch=[k for k,c in enumerate(BN) if par.get(c)==b]
    if ch: nodes[i]['children']=ch
blob=bytearray(); views=[]; accs=[]; anims=[]
def add(a,ct,ty,norm=False,mm=False):
    while len(blob)%4: blob.append(0)
    views.append(dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes)); blob.extend(a.tobytes()); d=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=ty)
    if norm: d['normalized']=True
    if mm: d['min']=[float(a.min())]; d['max']=[float(a.max())]
    accs.append(d); return len(accs)-1
sk=add(ibm.astype(np.float32),5126,'MAT4')
for j,b,want in ((j1,b1,U1),(j2,b2,U2)):
    for a in j['animations']:
        if a['name'] not in want: continue
        want.remove(a['name']); T=max(j['accessors'][s['input']]['max'][0] for s in a['samplers']); ts=np.linspace(0,T,max(2,round(T*30)+1)); ti=add(ts.astype(np.float32),5126,'SCALAR',mm=True); S=[];C=[]
        for c in a['channels']:
            nm=j['nodes'][c['target']['node']]['name']; nm=M1.get(nm,nm); pth=c['target']['path']
            if nm not in BN or not(pth=='rotation' or (pth=='translation' and nm in('pelvis','root'))): continue
            sm=a['samplers'][c['sampler']]; t=acc(j,b,sm['input'])[:,0]; v=acc(j,b,sm['output']).astype(float)
            if pth=='rotation':
                for k in range(1,len(v)):
                    if v[k]@v[k-1]<0: v[k]=-v[k]
            o=np.stack([np.interp(ts,t,v[:,k]) for k in range(v.shape[1])],1)
            if pth=='rotation':
                o/=np.linalg.norm(o,axis=1)[:,None]
                if np.abs(o-o[0]).max()<1e-4: oi=add(np.round(o[:1]*32767).astype(np.int16),5122,'VEC4',True); si=add(np.zeros(1,np.float32),5126,'SCALAR',mm=True)
                else: oi=add(np.round(o*32767).astype(np.int16),5122,'VEC4',True); si=ti
            else: oi=add(o.astype(np.float32),5126,'VEC3'); si=ti
            S.append(dict(input=si,output=oi)); C.append(dict(sampler=len(S)-1,target=dict(node=BN.index(nm),path=pth)))
        anims.append(dict(name=a['name'],samplers=S,channels=C))
assert not U1 and not U2,(U1,U2)
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/anims.glb')
save(dict(asset=dict(version='2.0',generator='MarketSouls anims.py'),scene=0,scenes=[dict(nodes=[0])],nodes=nodes,skins=[dict(joints=list(range(len(BN))),inverseBindMatrices=sk)],animations=anims,accessors=accs,bufferViews=views,buffers=[{}]),blob,out)
print(len(anims),'clip',os.path.getsize(out)//1024,'KB')
