# Hero-Bild fürs Startbild: Tisch mit den oberen vier Sofortbildern (ohne Chip/Etikett)
import sys; sys.argv = ['d29_build.py', 'none']
exec(open('d29_build.py').read().split("if __name__")[0])
board(len(P)).crop((250, 380, 2550, 2300)).resize((1380, 1152), Image.LANCZOS).save('d29_img/tisch.jpg', quality=93)
