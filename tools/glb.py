"""Scheletro condiviso e scrittura GLB. Spazio: metri, Y in alto, +Z fronte, posa a T."""
import json, struct, os
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BN=['root','pelvis','spine_01','spine_02','spine_03','neck_01','Head','clavicle_l','upperarm_l','lowerarm_l','hand_l','clavicle_r','upperarm_r','lowerarm_r','hand_r',
    'thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r']
FORE=['fore0_l','fore1_l','fore0_r','fore1_r']   # torsione dell'avambraccio: nessuna e meta'
DITA=[f'f{n}{q}_{s}' for s in 'lr' for n in range(1,6) for q in(1,2,3)]   # falangi: dito 1 = pollice; asse X locale = piega (src/dita.js)
BX=BN+FORE+DITA

def write(name,G,ims,path,skinned,extras=None,dita=None):
    blob=bytearray(); views=[]; accs=[]
    def raw(b,**k):
        while len(blob)%4: blob.append(0)
        views.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(b),**k)); blob.extend(b); return len(views)-1
    def add(a,ct,ty,norm=False,target=34962,mm=False,**k):
        d=dict(bufferView=raw(a.tobytes(),**({'target':target} if target else {}),**k),componentType=ct,count=len(a) if a.ndim>1 else a.size,type=ty)
        if norm: d['normalized']=True
        if mm: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
        accs.append(d); return len(accs)-1
    prims=[]; mats=[]; tot=0
    for m,bs in G.items():
        off=0; F=[]
        for b in bs: F.append(b[5]+off); off+=len(b[0])
        v,n,uv,j,w=[np.concatenate([b[i] for b in bs]) for i in range(5)]; F=np.concatenate(F); tot+=len(F)
        n4=np.zeros((len(n),4),np.int8); n4[:,:3]=np.round(n*127)
        at=dict(POSITION=add(v.astype(np.float32),5126,'VEC3',mm=True),NORMAL=add(n4,5120,'VEC3',True,byteStride=4),TEXCOORD_0=add(np.round(uv*65535).astype(np.uint16),5123,'VEC2',True))
        if skinned:
            wi=np.round(w*255).astype(int); wi[:,0]+=255-wi.sum(1); at.update(JOINTS_0=add(j.astype(np.uint8),5121,'VEC4'),WEIGHTS_0=add(wi.astype(np.uint8),5121,'VEC4',True))
        cl=[b[6] if len(b)>6 else np.zeros((len(b[0]),4),np.uint8) for b in bs]; at['_CLOTH']=add(np.concatenate(cl),5121,'VEC4',True)   # x morbidezza, y tipo di tessuto
        ind=add(F.astype(np.uint32 if off>65535 else np.uint16).reshape(-1),5125 if off>65535 else 5123,'SCALAR',target=34963)
        d=dict(name=m,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1),occlusionTexture=dict(index=2),doubleSided=True)
        if m=='hair': d=dict(name=m,doubleSided=True,alphaMode='MASK',alphaCutoff=.38,pbrMetallicRoughness=dict(baseColorTexture=dict(index=3),metallicFactor=0,roughnessFactor=.55))
        mats.append(d); prims.append(dict(attributes=at,indices=ind,material=len(mats)-1))
    g=dict(asset=dict(version='2.0',generator='MarketSouls tools/blender'),scene=0,meshes=[dict(name=name,primitives=prims)],materials=mats,extensionsUsed=['EXT_texture_webp'],extensionsRequired=['EXT_texture_webp'],
      samplers=[dict(magFilter=9729,minFilter=9987)],textures=[dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=i))) for i in range(len(ims))],images=[dict(mimeType='image/webp',bufferView=raw(b)) for b in ims])
    if extras: g['meshes'][0]['extras']=extras
    if skinned:
        from posa import IBMX, AP, TB
        import copy
        nodes=copy.deepcopy(skeleton()[0]); I=BN.index
        for k,q in enumerate(FORE):      # stessa origine dell'avambraccio, figlie del braccio: le muove src/twist.js
            z=nodes[I('lowerarm_'+q[-1])]; nodes.append({'name':q,**{c:z[c] for c in('translation','rotation','scale') if c in z}}); nodes[I('upperarm_'+q[-1])]['children'].append(len(BN)+k)
        ib=IBMX
        if dita:                                 # le falangi hanno la misura della mano di ciascuno
            for q in DITA:
                pa='hand'+q[3:] if q[2]=='1' else q[:2]+str(int(q[2])-1)+q[3:]; M=np.linalg.inv(TB[I(pa)] if pa in BN else dita[pa])@dita[q]; nodes[BX.index(pa)].setdefault('children',[]).append(BX.index(q)); nodes.append(dict(name=q,translation=M[:3,3].tolist(),rotation=quat(M[:3,:3])))
            ib=np.concatenate([IBMX,[np.linalg.inv(AP[I('hand'+q[3:])]@dita[q]) for q in DITA]])
        g['nodes']=nodes+[dict(name=name,mesh=0,skin=0)]
        g['skins']=[dict(joints=list(range(len(nodes))),inverseBindMatrices=add(ib.transpose(0,2,1).reshape(-1,16).astype(np.float32),5126,'MAT4',target=None))]
        g['scenes']=[dict(nodes=[0,len(nodes)])]
    else: g['nodes']=[dict(name=name,mesh=0)]; g['scenes']=[dict(nodes=[0])]
    g.update(accessors=accs,bufferViews=views,buffers=[dict(byteLength=len(blob))])
    save(g,blob,path); print(f'{name:14} tri {tot:6}  {len(blob)//1024} KB (texture {sum(map(len,ims))//1024})',flush=True)

def save(g,blob,path):
    while len(blob)%4: blob.append(0)
    g['buffers'][0]['byteLength']=len(blob); js=json.dumps(g,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(blob))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(blob),0x004E4942)+bytes(blob))

def quat(R):
    """Matrice di rotazione -> quaternione x,y,z,w."""
    w,V=np.linalg.eigh(np.array([[R[0,0]-R[1,1]-R[2,2],R[1,0]+R[0,1],R[2,0]+R[0,2],R[2,1]-R[1,2]],[R[1,0]+R[0,1],R[1,1]-R[0,0]-R[2,2],R[2,1]+R[1,2],R[0,2]-R[2,0]],[R[2,0]+R[0,2],R[2,1]+R[1,2],R[2,2]-R[0,0]-R[1,1],R[1,0]-R[0,1]],[R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1],R[0,0]+R[1,1]+R[2,2]]])/3); q=V[:,-1]; return (q*(1 if q[3]>=0 else -1)).tolist()
_SK=None
def skeleton():
    """Scheletro in posa di bind, letto da assets/anims.glb (prodotto da anims.py)."""
    global _SK
    if _SK is None:
        b=open(ROOT+'/assets/anims.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); buf=b[28+n:]
        s=j['skins'][0]; a=j['accessors'][s['inverseBindMatrices']]; o=j['bufferViews'][a['bufferView']]['byteOffset']
        _SK=([x for x in j['nodes'][:len(BN)]],np.frombuffer(buf,np.float32,a['count']*16,o).reshape(-1,16))
        assert [x['name'] for x in _SK[0]]==BN
    return _SK
