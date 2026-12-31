# Hero-Bild fürs Startbild: Lupe über dem Sektionaltor (ohne Chip/Etikett)
import sys; sys.argv = ['d30_build.py', 'none']
exec(open('d30_build.py').read().split("if __name__")[0])
scene_raw(0, 4.5).save('d30_img/lupe.jpg', quality=93)
