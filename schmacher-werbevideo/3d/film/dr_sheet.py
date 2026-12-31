import sys,glob; from PIL import Image
S=sys.argv[1]; fs=sorted(glob.glob(S+'/dr/*.jpg'),key=lambda f:float(f.split('/t')[-1][:-4])); s=Image.new('RGB',(8*330,2*590))
for i,f in enumerate(fs[:16]): s.paste(Image.open(f).resize((328,583),Image.LANCZOS),(i%8*330,i//8*590))
s.save(S+'/dr.jpg')
