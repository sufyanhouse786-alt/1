import sys, importlib
from PIL import Image
from engine import still
SP='/tmp/claude-0/-home-user-1/02459b8e-36e0-5020-97d2-2ae484033466/scratchpad'
mod=importlib.import_module(sys.argv[1]); ts=[float(x) for x in sys.argv[2].split(',')]
ims=[]
for t in ts:
    f=f'{SP}/f.png'; still(f, mod.draw, t); ims.append(Image.open(f).convert('RGB').resize((270,480)))
cols=5; rows=(len(ims)+cols-1)//cols
s=Image.new('RGB',(270*cols,480*rows))
for i,im in enumerate(ims): s.paste(im,((i%cols)*270,(i//cols)*480))
s.save(f'{SP}/sheet_{sys.argv[1]}.png')
