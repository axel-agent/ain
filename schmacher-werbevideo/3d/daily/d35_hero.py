# Hero fürs Startbild: Abreißkalender „23 Dezember“ an der Wand
import sys; sys.argv = ['d35_build.py', 'none']
exec(open('d35_build.py').read().split("if __name__")[0])
body(2.0).crop((0, 260, 1080, 1460)).save('d35_img/kalender.jpg', quality=93)
