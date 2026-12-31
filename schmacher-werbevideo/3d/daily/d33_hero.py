# Hero-Bilder: Front im Abendrot mit leuchtenden Torfenstern; Front bei Tag
import sys; sys.argv = ['d33_build.py', 'none']
exec(open('d33_build.py').read().split("if __name__")[0])
scene(24.2).save('d33_img/abend.jpg', quality=93)
