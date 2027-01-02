"""Ritratto veloce di un GLB in posa: python tools/blender/guarda.py uscita.jpg file.glb ... -> una riga a testa: davanti, lato, tre quarti dietro, sagoma."""
import sys,os,io,math
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from muta import *
import bpy
from mathutils import Matrix,Quaternion as Qt,Vector
def asse(a,g): return np.array(Qt(Vector(a),math.radians(g)).to_matrix())
POSA=dict(spine_01=((1,0,0),4),spine_02=((1,0,0),9),spine_03=((1,0,0),11),neck_01=((1,0,0),-6),Head=((1,0,0),-16),upperarm_l=((0,0,1),-24),upperarm_r=((0,0,1),24),lowerarm_l=((1,.35,0),-26),lowerarm_r=((1,-.35,0),-26))
def posa(g,PO):
    pa=mondo(g)[1]; M=legata(g); nm=[g.nomi[i] for i in g.J]; A=M.copy()
    R=[np.eye(3)]*len(nm); T=[None]*len(nm)
    for i,k in enumerate(nm):
        k=k.replace('fore0','lowerarm').replace('fore1','lowerarm'); r=asse(*PO[k]) if k in PO else np.eye(3); j=M[i][:3,3]
        if pa[i]<0: R[i],T[i]=r,j-r@j
        else: p=pa[i]; c=R[p]@j+T[p]; R[i]=R[p]@r; T[i]=c-R[i]@j
    return np.array(R),np.array(T)
def carica(f,PO=POSA,alto=None):
    g=Glb(f); R,T=posa(g,PO); O=[]
    def imm(t): i=g.j['images'][g.j['textures'][t].get('source',g.j['textures'][t].get('extensions',{}).get('EXT_texture_webp',{}).get('source'))]; v=g.j['bufferViews'][i['bufferView']]; return Image.open(io.BytesIO(bytes(g.b[v['byteOffset']:v['byteOffset']+v['byteLength']]))).convert('RGBA')
    c={}
    for m in g.j['meshes']:
        for p in m['primitives']:
            A=p['attributes']; P,N,uv,j,w=[np.array(g.vista(A[k]),float) for k in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]; w/=w.sum(1)[:,None]; j=j.astype(int); Q=sum(w[:,c_,None]*(np.einsum('nij,nj->ni',R[j[:,c_]],P)+T[j[:,c_]]) for c_ in range(4)); F=g.vista(p['indices']).reshape(-1,3).astype(int); uv/=65535.
            me=bpy.data.meshes.new('m'); me.from_pydata((Q*V3(1,1,1))[:,[0,2,1]]*V3(1,-1,1),[],F.tolist()); u=me.uv_layers.new(); k=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',k); z=uv[k].copy(); z[:,1]=1-z[:,1]; u.data.foreach_set('uv',z.ravel()); me.shade_smooth(); o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o); O.append(o)
            mt=g.j['materials'][p['material']]; t=mt['pbrMetallicRoughness']['baseColorTexture']['index']
            if t not in c: a=imm(t); a=a.resize((min(1024,a.width),min(1024,a.height))); I=bpy.data.images.new('i',a.width,a.height,alpha=True); I.pixels.foreach_set((np.asarray(a,np.float32)[::-1]/255).ravel()); c[t]=I
            ma=bpy.data.materials.new('m'); ma.use_nodes=True; n=ma.node_tree; b=n.nodes['Principled BSDF']; x=n.nodes.new('ShaderNodeTexImage'); x.image=c[t]; n.links.new(x.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6
            if mt.get('alphaMode')=='MASK': n.links.new(x.outputs[1],b.inputs['Alpha'])
            me.materials.append(ma)
    return O,max(np.array([v.co.z for v in o.data.vertices]).max() for o in O)
def scena(w,h):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=10; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=w,h; s.view_settings.view_transform='Standard'; W=bpy.data.worlds.new('w'); W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.32,.33,.35,1); s.world=W
    for p,e,c in(((2.5,-3.5,4),260,(1,.9,.8)),((-3,2.5,3.5),300,(.75,.85,1))): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=1.5; l.color=c; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector((0,0,1.1))-Vector(p)).to_track_quat('-Z','Y').to_euler()
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; return s,o
def scatta(s,o,d,alto,cy=None,lato=None):
    c=Vector((0,0,cy or alto*.5)); o.location=c+Vector(d).normalized()*8; o.rotation_euler=(c-o.location).to_track_quat('-Z','Y').to_euler(); o.data.ortho_scale=lato or alto*1.1; s.render.filepath='/tmp/_g%d.png'%os.getpid(); bpy.ops.render.render(write_still=True); return Image.open(s.render.filepath).convert('RGB')
if __name__=='__main__':
    w,h=int(os.environ.get('L',420)),int(os.environ.get('A',560)); alto=float(os.environ.get('ALTO',2.25)); R=[]
    for f in sys.argv[2:]:
        s,o=scena(w,h); O,q=carica(f); print(os.path.basename(f),'alto %.2f'%q,flush=True); r=[scatta(s,o,d,alto) for d in((0,-1,.06),(1,-.12,.05),(-.75,.9,.25))]
        for x in O:
            for m in x.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links and m.node_tree.links.remove(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links[0]); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); r.append(scatta(s,o,(.35,-1,.06),alto)); im=Image.new('RGB',(w*4,h)); [im.paste(a,(i*w,0)) for i,a in enumerate(r)]; R.append(im)
    out=Image.new('RGB',(w*4,h*len(R))); [out.paste(a,(0,i*h)) for i,a in enumerate(R)]; out.save(sys.argv[1],quality=88)
