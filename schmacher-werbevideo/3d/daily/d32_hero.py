# Hero-Bild fürs Startbild: Schneekugel mit echtem Foto (ohne Chip/Etikett)
import sys; sys.argv = ['d32_build.py', 'none']
exec(open('d32_build.py').read().split("if __name__")[0])
globe(4.2).crop((0, 250, 1080, 1550)).save('d32_img/kugel.jpg', quality=93)
