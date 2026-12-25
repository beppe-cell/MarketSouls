"""Foglio dei ritratti della Direzione (assets/sup/ritratti.webp, 3x2 riquadri da 256x320) dalle foto di tools/test/ritratti.cjs.
Uso: python tools/ritratti.py chi1 ... chi6"""
import sys,os
import numpy as np
from PIL import Image,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W=Image.new('RGB',(768,640),(42,33,26)); y,x=np.mgrid[0:320,0:256]; vig=np.clip(1.18-(((x-128)/150)**2+((y-140)/200)**2)*.62,.18,1.1)[...,None]
for i,k in enumerate(sys.argv[1:7]):
    p=f'{R}/tools/test/foto/rit_{k}.png'
    if not os.path.exists(p): print('manca',k); continue
    im=Image.open(p).convert('RGB'); w,h=im.size; c=w*.40; im=im.crop((int(w/2-c),int(h*.0),int(w/2+c),int(2*c*1.25))).resize((256,320),Image.LANCZOS); a=np.asarray(im,np.float32)/255; g=a.mean(-1,keepdims=True); a=(a*.62+g*.38)*np.array([1.10,.98,.80]); a=np.clip((a*1.12+.02)*vig,0,1)+np.random.RandomState(i).normal(0,.012,(320,256,1)); W.paste(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)),((i%3)*256,(i//3)*320))
W.save(f'{R}/assets/sup/ritratti.webp',quality=84,method=6); print(os.path.getsize(f'{R}/assets/sup/ritratti.webp'))
