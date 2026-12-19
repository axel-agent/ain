# Hero-Bild fürs Startbild: Anzeigetafel „Nächster Halt: Klagenfurt-Ebenthal“ mit Foto
import sys; sys.argv = ['d31_build.py', 'none']
exec(open('d31_build.py').read().split("if __name__")[0])
board(4.0).crop((0, 0, 1080, 1250)).save('d31_img/tafel.jpg', quality=93)
