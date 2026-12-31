#!/usr/bin/env python3
"""Icono Estanterink: logo de Owari, grises/tamanos/diagonal
apoyado contra el libro anterior, sobre repisa oscura."""
import pathlib
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parent.parent
INK, PAPER, GRAY, LIGHT, MID = 0, 255, 105, 232, 190

def draw_logo(d, x, y, w=140, h=90):
    def P(px, py): return (x + px*w/140, y + py*h/90)
    lw = max(2, int(w/45))
    books = [(14,32,6,INK),(32,48,19,LIGHT),
             (48,70,12,PAPER),(70,88,25,MID)]
    for (x0,x1,top,fill) in books:
        d.rectangle([P(x0,top),P(x1,68)], outline=INK,
                    width=lw, fill=fill)
        band = PAPER if fill == INK else GRAY
        d.line([P(x0+4,top+7),P(x1-4,top+7)], fill=band,
               width=max(1,lw-1))
        d.line([P(x0+4,58),P(x1-4,58)], fill=band,
               width=max(1,lw-1))
    d.polygon([P(78,22),P(94,10),P(130,60),P(113,69)],
              outline=INK, width=lw, fill=PAPER)
    d.line([P(90,27),P(97,21)], fill=GRAY, width=max(1,lw-1))
    d.line([P(109,55),P(116,49)], fill=GRAY, width=max(1,lw-1))
    d.rectangle([P(6,68),P(136,80)], outline=INK, width=lw,
                fill=INK)
    d.line([P(14,74),P(128,74)], fill=PAPER, width=max(1,lw-1))
    d.rectangle([P(14,80),P(22,88)], fill=INK)
    d.rectangle([P(118,80),P(126,88)], fill=INK)

def draw(size):
    SS = 4
    img = Image.new("L", (size*SS, size*SS), PAPER)
    d = ImageDraw.Draw(img)
    draw_logo(d, size*SS*0.04, size*SS*0.16,
              size*SS*0.92, size*SS*0.62)
    return img.resize((size, size), Image.LANCZOS)

draw(96).save(ROOT/"app"/"icon.png")
draw(512).save(ROOT/"publish"/"icon-512.png")
print("iconos ok")
