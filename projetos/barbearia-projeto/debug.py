lines = open("app_web.py", encoding="utf-8").readlines()
for i, l in enumerate(lines):
    if 122 <= i + 1 <= 185:
         print(i + 1, repr(l))