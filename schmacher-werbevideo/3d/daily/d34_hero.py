# Hero-Bild fürs Startbild: Postkarte „Grüße aus EBENTHAL“ auf dem Tisch
import sys; sys.argv = ['d34_build.py', 'none']
exec(open('d34_build.py').read().split("if __name__")[0])
card_on_desk(front(4.0), 4.0).crop((0, 300, 1080, 1500)).save('d34_img/karte.jpg', quality=93)
