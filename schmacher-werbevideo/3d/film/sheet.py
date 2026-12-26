import sys; from PIL import Image
o=sys.argv[1]; ns=sys.argv[2:]; s=Image.new('RGB',(len(ns)*560,1210))
for i,n in enumerate(ns): im=Image.open(f'fertig/{n}.jpg'); im.thumbnail((556,1204),Image.LANCZOS); s.paste(im,(i*560,0))
s.save(o,quality=92)
