#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تحويل أيقونة المالك المرفوعة (PNG) إلى pubtool.ico متعدد الأحجام."""
from PIL import Image

SRC = "/home/z/my-project/upload/ايقونة البرنامج.png"
OUT = "/home/z/my-project/scripts/src/pubtool.ico"
PREVIEW = "/home/z/my-project/scripts/src/pubtool_icon_preview.png"

im = Image.open(SRC)
print("source:", im.size, im.mode)

# توحيد الحجم إلى مربع شفاف مع توسيط الصورة
size = 1024
canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
if im.mode != "RGBA":
    im = im.convert("RGBA")
im.thumbnail((size, size), Image.LANCZOS)
x = (size - im.width) // 2
y = (size - im.height) // 2
canvas.paste(im, (x, y), im)

sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
canvas.save(OUT, sizes=sizes, bitmap_format="bmp")
canvas.resize((128, 128), Image.LANCZOS).save(PREVIEW)
print("ico saved:", OUT)

# فحص عدم الفراغ
g = Image.open(PREVIEW).convert("L")
h = g.histogram()
print("non-transparent ratio:", round(1 - h[255] / sum(h), 3))
