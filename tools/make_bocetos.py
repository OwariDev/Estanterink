#!/usr/bin/env python3
"""Bocetos anotados 480x800. Esquemas GDD, no capturas.
Logo: libro horizontal de base, 3 libros encima y 1 diagonal apoyado.
Arriba va el logo, sin nombre de la app en pantalla.
Regla visual: libro completo, nombre debajo y repisa DEBAJO del nombre;
la etiqueta de la segunda repisa va ARRIBA de esa repisa.
La repisa nunca cruza ni corta una portada.
Uso: python3 tools/make_bocetos.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import textwrap

OUT = Path(__file__).resolve().parent.parent / "bocetos"
W, H = 480, 800
INK, PAPER, GRAY, LIGHT, MID = 0, 255, 105, 232, 190
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def F(p, s): return ImageFont.truetype(p, s)
def text(d, xy, s, size=15, bold=False, fill=INK, anchor="la", serif=False):
    d.text(xy, s, font=F(SERIF_B if serif else (SANS_B if bold else SANS), size),
           fill=fill, anchor=anchor, align="center" if anchor[0]=="m" else "left")

def badge(d, x, y, n):
    d.ellipse([x-13, y-13, x+13, y+13], fill=INK)
    text(d, (x, y), str(n), 14, True, PAPER, "mm")

def dashed(d, box):
    x0,y0,x1,y1 = box
    for x in range(x0, x1, 12):
        d.line([x,y0,min(x+6,x1),y0], fill=GRAY, width=2)
        d.line([x,y1,min(x+6,x1),y1], fill=GRAY, width=2)
    for y in range(y0, y1, 12):
        d.line([x0,y,x0,min(y+6,y1)], fill=GRAY, width=2)
        d.line([x1,y,x1,min(y+6,y1)], fill=GRAY, width=2)

def draw_logo(d, x, y, w=120, h=80):
    """Libro horizontal de base + 3 libros encima + 1 diagonal apoyado.
    Coordenadas de diseño 120x80 escaladas a w x h; legible en chiquito."""
    def P(px, py): return (x + px*w/120, y + py*h/80)
    def rect(x0,y0,x1,y1,**kw): d.rectangle([P(x0,y0),P(x1,y1)],**kw)
    lw=max(2,int(w/40))
    # 3 libros verticales sobre la base (bottom y=58)
    for (x0,x1,top,fill) in [(14,34,18,PAPER),(38,60,10,LIGHT),(64,84,22,PAPER)]:
        rect(x0,top,x1,58,outline=INK,width=lw,fill=fill)
        d.line([P(x0+5,top+6),P(x1-5,top+6)],fill=GRAY,width=max(1,lw-1))
    # libro diagonal apoyado a la derecha, inclinado ~18 grados
    d.polygon([P(88,58),P(104,14),P(118,20),P(102,58)],outline=INK,width=lw,fill=MID)
    d.line([P(96,52),P(108,22)],fill=PAPER,width=max(1,lw-1))
    # libro horizontal de base
    rect(6,58,114,74,outline=INK,width=lw,fill=PAPER)
    d.line([P(12,66),P(108,66)],fill=GRAY,width=max(1,lw-1))
    d.line([P(6,58),P(114,58)],fill=INK,width=lw+1)

def logo_file():
    img=Image.new("L",(512,512),PAPER); d=ImageDraw.Draw(img)
    draw_logo(d,56,116,400,267)
    # vista en chiquito, como se verá en la cabecera
    draw_logo(d,196,420,120,80)
    img.save(OUT/"00-logo.png")

def canvas(title, subtitle):
    # Arriba el logo; el nombre de la app no aparece en ninguna pantalla.
    img = Image.new("L", (W,H), PAPER); d = ImageDraw.Draw(img)
    d.rectangle([8,8,W-9,H-9], outline=INK, width=3)
    draw_logo(d, 22, 16, 96, 64)
    if title:
        text(d, (126,24), title, 22, True, INK, "la", serif=True)
    text(d, (126,54), subtitle, 12, False, GRAY)
    return img, d

def header_status(d, n=1):
    # Cabecera: reloj 12/24, batería, inicio y ajustes, símbolo + nombre
    dashed(d, [282,18,456,76]); badge(d, 282,18,n)
    text(d, (294,26), "1:20 p.m.", 13, True)
    text(d, (294,48), "12 / 24 h", 10, False, GRAY)
    d.rectangle([362,28,388,44], outline=INK, width=2)
    d.rectangle([365,31,381,41], fill=INK); d.rectangle([388,32,392,40], fill=INK)
    text(d, (377,48), "82 %", 10, True, INK, "ma")
    text(d, (412,24), "⌂", 20, True, INK, "ma"); text(d,(412,50),"Inicio",9,False,INK,"ma")
    text(d, (438,24), "⚙", 18, True, INK, "ma"); text(d,(438,50),"Ajustes",9,False,INK,"ma")

def bottom_bar(d, active=None, n=None):
    # Solo borde superior, 4 opciones con símbolo y nombre
    y=724
    d.line([18,y,W-18,y], fill=INK, width=3)
    if n: badge(d, 24, y, n)
    items=[("▦","Biblioteca"),("▤","Apps"),("▭","Archivos"),("✕","Salir")]
    for i,(sym,name) in enumerate(items):
        cx=72+i*112
        text(d,(cx,y+10),sym,24,True,INK,"ma")
        text(d,(cx,y+42),name,14,i==active,INK,"ma")
        if i==active: d.line([cx-34,y+66,cx+34,y+66],fill=INK,width=4)

def shelf(d, x0, x1, y):
    # Repisa con ménsulas, siempre debajo de portadas y nombres
    d.line([x0,y,x1,y], fill=INK, width=6)
    d.polygon([(x0+10,y+3),(x0+30,y+3),(x0+10,y+20)], fill=INK)
    d.polygon([(x1-10,y+3),(x1-30,y+3),(x1-10,y+20)], fill=INK)

def book(d, x, y, w, h, title, meta, fill=PAPER):
    """Portada completa; título/meta debajo. Devuelve y tras el texto."""
    d.rectangle([x,y,x+w,y+h], outline=INK, width=3, fill=fill)
    d.line([x+10,y+8,x+10,y+h-8], fill=GRAY, width=2)  # lomo
    # motivo simple de portada, sin cruzar bordes
    d.ellipse([x+w//2-18,y+22,x+w//2+18,y+58], outline=GRAY, width=2)
    d.line([x+22,y+h-24,x+w-16,y+h-24], fill=GRAY, width=2)
    lines=[]
    for part in title.split("\n"): lines += textwrap.wrap(part, width=15) or [""]
    ty=y+h+7
    for ln in lines[:2]:
        text(d,(x+w//2,ty),ln,13,True,INK,"ma"); ty+=16
    text(d,(x+w//2,ty),meta,12,False,GRAY,"ma"); ty+=16
    return ty

def app_icon(d, cx, y, name, kind):
    x0,y0,x1,y1=cx-34,y,cx+34,y+58
    d.rectangle([x0,y0,x1,y1], outline=INK, width=3, fill=PAPER)
    if kind=="cloud":
        d.arc([cx-22,y+16,cx+2,y+42],180,360,fill=INK,width=3)
        d.arc([cx-4,y+10,cx+24,y+42],180,360,fill=INK,width=3)
        d.line([cx-22,y+40,cx+24,y+40],fill=INK,width=3)
        d.line([cx,y+28,cx,y+48],fill=INK,width=3)
    elif kind=="chess":
        for r in range(3):
            for c in range(3):
                if (r+c)%2==0: d.rectangle([cx-24+c*16,y+7+r*16,cx-8+c*16,y+23+r*16],fill=INK)
    elif kind=="mine":
        for r in range(3):
            for c in range(3): d.rectangle([cx-24+c*16,y+7+r*16,cx-8+c*16,y+23+r*16],outline=INK,width=2)
        text(d,(cx,y+29),"✹",20,True,INK,"mm")
    elif kind=="dots":
        for r in range(3):
            for c in range(3): d.ellipse([cx-22+c*20,y+10+r*18,cx-16+c*20,y+16+r*18],fill=INK)
    elif kind=="logo":
        draw_logo(d,cx-28,y+8,56,38)
    else:
        text(d,(cx,y+29),kind,24,True,INK,"mm")
    # nombre completo en dos líneas si hace falta, sin truncar
    lines=textwrap.wrap(name,width=14)
    ty=y+64
    for ln in lines[:2]: text(d,(cx,ty),ln,10 if len(ln)>11 else 12,False,INK,"ma"); ty+=15
    return ty

def inicio():
    img,d=canvas("","Boceto 1 · Inicio")
    header_status(d,1)
    # Libro actual grande
    dashed(d,[24,90,456,302]); badge(d,24,90,2)
    text(d,(40,100),"Seguir leyendo",19,True,INK,"la",serif=True)
    book(d,42,130,104,142,"","")
    text(d,(166,132),"Antes de que se\nenfríe el café",21,True,INK,"la",serif=True)
    text(d,(166,190),"Toshikazu Kawaguchi",15,False,GRAY)
    d.rectangle([166,222,432,238],outline=INK,width=2)
    d.rectangle([166,222,190,238],fill=INK)
    text(d,(166,246),"1 % leído · EPUB",14,True)
    text(d,(166,270),"Continuar  →",16,True)
    # Biblioteca como repisa: libros completos, nombres, repisa debajo
    text(d,(44,316),"Biblioteca",20,True,INK,"la",serif=True)
    text(d,(454,320),"Ver todo ›",14,True,INK,"ra"); badge(d,24,316,3)
    ends=[]
    for i,(t,m,f) in enumerate([("Volumen 1","0 %",LIGHT),("Clave de\nCloudConvert","0 %",PAPER),("Destino","Terminado ✓",MID)]):
        ends.append(book(d,38+i*148,348,116,126,t,m,f))
    shelf(d,24,456,max(ends)+8)
    # Apps recientes
    text(d,(44,566),"Apps recientes",19,True,INK,"la",serif=True); badge(d,24,566,4)
    for i,(name,kind) in enumerate([("Dropboxink","cloud"),("Damas y Ajedrez","chess"),("Buscaminasink","mine"),("Timbirichink","dots")]):
        app_icon(d,70+i*114,596,name,kind)
    bottom_bar(d,None,5)
    img.save(OUT/"01-inicio.png")

def biblioteca():
    img,d=canvas("Biblioteca","Boceto 2 · Filtros")
    header_status(d,1)
    # Filtros
    dashed(d,[24,90,456,142]); badge(d,24,90,2)
    text(d,(36,98),"Filtrar por:",13,True,GRAY)
    for i,name in enumerate(["Estado","Fecha","Tipo","Autor"]):
        x=118+i*84; d.rounded_rectangle([x,96,x+74,130],radius=8,outline=INK,width=2,fill=LIGHT if i==0 else PAPER)
        text(d,(x+37,105),name,13,i==0,INK,"ma")
    # Buscar + orden + vista
    dashed(d,[24,154,272,204]); badge(d,24,154,3)
    text(d,(40,166),"⌕  Buscar por título",15,False,GRAY)
    dashed(d,[284,154,456,204]); badge(d,284,154,4)
    text(d,(370,160),"Orden: Reciente ▾",14,True,INK,"ma")
    text(d,(370,182),"▦ Cuadrícula · ☰ Lista",12,False,GRAY,"ma")
    # Dos repisas de 3. La etiqueta de cada repisa va ARRIBA de sus libros
    # (en especial la segunda), nunca debajo de la repisa.
    badge(d,24,220,5)
    shelves=[("En curso",[("Antes de que se\nenfríe el café","1 %",PAPER),("Volumen 1","0 %",LIGHT),("Destino","Terminado ✓",MID)]),
             ("También en tu biblioteca",[("La sombra\ndel viento","Sin empezar",PAPER),("Jurassic Park","En curso",LIGHT),("Scott Pilgrim 4","En curso",PAPER)])]
    y=216
    for label,row in shelves:
        text(d,(40,y),label,17,True,INK,"la",serif=True); y+=26
        ends=[book(d,38+i*148,y,116,104,t,m,f) for i,(t,m,f) in enumerate(row)]
        sy=max(ends)+7; shelf(d,24,456,sy); y=sy+28
    badge(d,132,690,6); text(d,(W//2,682),"‹   Página 1 de 4   ›",16,True,INK,"ma")
    bottom_bar(d,0,7)
    img.save(OUT/"02-biblioteca.png")

def apps():
    img,d=canvas("Apps","Boceto 3 · Lanzador")
    header_status(d,1)
    text(d,(44,96),"Fijadas",20,True,INK,"la",serif=True)
    text(d,(454,100),"Máximo 2",13,False,GRAY,"ra"); badge(d,24,96,2)
    app_icon(d,92,128,"Dropboxink","cloud"); app_icon(d,228,128,"Buscaminasink","mine")
    dashed(d,[310,128,442,216]); text(d,(376,158),"＋\nFijar otra",14,False,GRAY,"ma")
    text(d,(44,238),"Recientes",20,True,INK,"la",serif=True)
    text(d,(454,242),"Máximo 4",13,False,GRAY,"ra"); badge(d,24,238,3)
    for i,(name,kind) in enumerate([("Damas y Ajedrez","chess"),("Timbirichink","dots"),("Dropboxink","cloud"),("Buscaminasink","mine")]):
        app_icon(d,70+i*114,270,name,kind)
    text(d,(44,388),"Todas",20,True,INK,"la",serif=True); badge(d,24,388,4)
    names=[("Dropboxink","cloud"),("Damas y Ajedrez","chess"),("Buscaminasink","mine"),("Timbirichink","dots"),
           ("Esta app","logo"),("Reloj","◷"),("Notas","✎"),("Ajustes","⚙")]
    for idx,(name,kind) in enumerate(names):
        app_icon(d,70+(idx%4)*114,420+(idx//4)*132,name,kind)
    bottom_bar(d,1,5)
    img.save(OUT/"03-apps.png")

def ajustes():
    img,d=canvas("Ajustes","Boceto 4 · Inicio")
    header_status(d,1)
    rows=[("Idioma","Español  |  English",2),("Tema","Auto · Claro · Oscuro",3),
          ("Reloj","12 horas  |  24 horas",4)]
    y=96
    for title,val,n in rows:
        dashed(d,[24,y,456,y+62]); badge(d,24,y,n)
        text(d,(44,y+10),title,17,True,INK,"la",serif=True)
        text(d,(44,y+34),val,14,False,GRAY); y+=76
    dashed(d,[24,y,456,y+86]); badge(d,24,y,5)
    d.rectangle([25,y+1,455,y+85],fill=LIGHT)
    text(d,(W//2,y+14),"⌂  Ponerme como pantalla de inicio",17,True,INK,"ma")
    text(d,(W//2,y+44),"Abrirá al encender y al volver del lector",13,False,GRAY,"ma")
    text(d,(W//2,y+64),"Confirmar  ·  Cancelar",14,True,INK,"ma"); y+=102
    dashed(d,[24,y,456,y+76]); badge(d,24,y,6)
    text(d,(W//2,y+14),"Quitarme de inicio",18,True,INK,"ma")
    text(d,(W//2,y+44),"Siempre visible, nunca en un menú oculto",13,False,GRAY,"ma"); y+=92
    text(d,(W//2,y+8),"? Ayuda    ·    Versión 1.0.0",14,False,GRAY,"ma")
    bottom_bar(d,None,7)
    img.save(OUT/"04-ajustes-inicio.png")

if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    logo_file(); inicio(); biblioteca(); apps(); ajustes(); print("Bocetos en",OUT)
