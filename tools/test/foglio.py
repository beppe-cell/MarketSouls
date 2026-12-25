"""Mette in fila le foto di tools/test/foto: python foglio.py nome [colonne] -> nome.png"""
import sys,glob,os,re
from PIL import Image
d=os.path.dirname(os.path.abspath(__file__))+'/foto'; n=sys.argv[1]; c=int(sys.argv[2]) if len(sys.argv)>2 else 2
F=sorted((f for f in glob.glob(f'{d}/{n}_*.png') if re.fullmatch(re.escape(n)+r'_\d+\.png',os.path.basename(f))),key=lambda f:int(f[:-4].split('_')[-1])); L=[Image.open(f).convert('RGB') for f in F]; w,h=L[0].size
o=Image.new('RGB',(w*min(c,len(L)),h*((len(L)+c-1)//c)))
for i,m in enumerate(L): o.paste(m,(i%c*w,i//c*h))
o.save(f'{d}/{n}.png'); print(o.size)
