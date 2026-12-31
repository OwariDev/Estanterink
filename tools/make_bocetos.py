#!/usr/bin/env python3
"""Bocetos anotados 480x800. Esquemas GDD, no capturas.
Logo según corrección de Owari: libros verticales de distinto alto,
ancho y gris sobre base oscura tipo repisa, con el último inclinado
apoyado contra el libro anterior (tocándolo), no hacia la nada.
La pantalla Inicio no lleva botón Salir: Biblioteca, Apps y Archivos.
Cabecera: hora/fecha izquierda, batería con % junto, logo grande
centrado a la derecha-centro, casa y engrane grandes a la derecha,
sin texto bajo esos botones y sin nombre app. Iconos dibujados con
líneas simples, proporcionales a la cabecera, sin marcos ni imágenes
que ensucien la interfaz.
Regla visual: título y %/estado DENTRO de la portada (abajo), no debajo;
la repisa queda limpia justo bajo los libros, sin texto entre libro y repisa.
La etiqueta de la segunda repisa va ARRIBA de esa repisa.
Uso: python3 tools/make_bocetos.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math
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

def draw_logo(d, x, y, w=140, h=90):
    """Logo según la imagen de Owari: negro alto, gris claro, blanco ancho
    y gris medio, sobre repisa oscura con patitas. El último, blanco e
    inclinado, se apoya contra la esquina superior del libro gris anterior:
    su borde izquierdo lo toca/solapa, no queda flotando hacia la nada.
    Diseño 140x90."""
    def P(px, py): return (x + px*w/140, y + py*h/90)
    def rect(x0,y0,x1,y1,**kw): d.rectangle([P(x0,y0),P(x1,y1)],**kw)
    lw=max(2,int(w/45))
    # verticales pegados, distinto alto/ancho/gris como la imagen
    books=[(14,32,6,INK),(32,48,19,LIGHT),(48,70,12,PAPER),(70,88,25,MID)]
    for (x0,x1,top,fill) in books:
        rect(x0,top,x1,68,outline=INK,width=lw,fill=fill)
        # franja de lomo / título según contraste
        band = PAPER if fill==INK else GRAY
        d.line([P(x0+4,top+7),P(x1-4,top+7)],fill=band,width=max(1,lw-1))
        d.line([P(x0+4,58),P(x1-4,58)],fill=band,width=max(1,lw-1))
    # Inclinado blanco: la esquina/borde superior izquierdo entra sobre la
    # esquina superior derecha del gris (x=88, top=25) y la punta inferior
    # izquierda descansa en la repisa. Contacto visible, sin hueco.
    d.polygon([P(78,22),P(94,10),P(130,60),P(113,69)],
              outline=INK,width=lw,fill=PAPER)
    # franjitas del lomo inclinado, paralelas a sus extremos
    d.line([P(90,27),P(97,21)],fill=GRAY,width=max(1,lw-1))
    d.line([P(109,55),P(116,49)],fill=GRAY,width=max(1,lw-1))
    # base oscura: libro horizontal / repisa gruesa con patitas
    rect(6,68,136,80,outline=INK,width=lw,fill=INK)
    d.line([P(14,74),P(128,74)],fill=PAPER,width=max(1,lw-1))
    rect(14,80,22,88,fill=INK); rect(118,80,126,88,fill=INK)

def logo_file():
    img=Image.new("L",(512,512),PAPER); d=ImageDraw.Draw(img)
    draw_logo(d,36,110,440,283)
    draw_logo(d,176,420,160,103)  # vista chiquita, como en cabecera
    img.save(OUT/"00-logo.png")

def draw_home_icon(d, cx, cy, size=52):
    """Casa grande y simple, sin texto ni marco de botón."""
    half = size // 2
    # Techo ancho con aleros, cuerpo y puerta: se lee de un vistazo.
    d.line([cx-half, cy-4, cx, cy-half, cx+half, cy-4],
           fill=INK, width=6, joint="curve")
    d.line([cx-half+8, cy-8, cx-half+8, cy+half-3,
            cx+half-8, cy+half-3, cx+half-8, cy-8],
           fill=INK, width=5, joint="curve")
    d.rectangle([cx-7, cy+5, cx+7, cy+half-3], outline=INK, width=4)

def draw_gear_icon(d, cx, cy, size=52):
    """Engrane grande y simple, sin texto ni marco de botón."""
    r_out, r_body, r_hole = size/2, size*0.36, size*0.16
    # Ocho dientes cortos y gruesos alrededor de un cuerpo redondo.
    for i in range(8):
        a = math.radians(i*45)
        # Rectángulo radial de cada diente.
        pts = []
        for r, da in [(r_body-2, -0.20), (r_out, -0.14),
                      (r_out, 0.14), (r_body-2, 0.20)]:
            pts.append((cx + r*math.cos(a+da), cy + r*math.sin(a+da)))
        d.polygon(pts, fill=INK)
    # Cuerpo claro con contorno grueso: mismo peso visual que la casa
    # y una cabecera limpia, sin un bloque negro que domine.
    d.ellipse([cx-r_body, cy-r_body, cx+r_body, cy+r_body],
              fill=PAPER, outline=INK, width=5)
    d.ellipse([cx-r_hole, cy-r_hole, cx+r_hole, cy+r_hole],
              fill=PAPER, outline=INK, width=4)

def canvas(title, subtitle):
    # Cabecera del boceto a mano, igual en todas las pantallas:
    # hora/fecha izquierda, batería %, logo grande derecha-centro y
    # casa/engrane grandes a la derecha, sin texto. Sin nombre de la app.
    img = Image.new("L", (W,H), PAPER); d = ImageDraw.Draw(img)
    d.rectangle([8,8,W-9,H-9], outline=INK, width=3)
    text(d,(24,18),"12:12 p.m.",17,True)
    text(d,(24,44),"01/02/26",15,True)
    # batería con % dentro, junto a la hora
    d.rectangle([128,22,188,58],outline=INK,width=3)
    d.rectangle([188,34,196,46],fill=INK)
    d.rectangle([132,26,168,54],fill=MID)
    text(d,(158,40),"60",17,True,INK,"mm")
    # Logo grande y centrado (derecha-centro), con aire para los botones.
    draw_logo(d,202,10,140,90)
    # Inicio y Ajustes: solo iconos grandes, fáciles de ver y tocar,
    # proporcionales al logo/cabecera; sin texto ni marcos que ensucien.
    draw_home_icon(d,382,54,50)
    draw_gear_icon(d,438,54,50)
    badge(d,16,16,1)
    if title:  # nombre de pantalla, chiquito bajo la fecha (no es la app)
        text(d,(24,70),title,12,True,GRAY)
    return img, d

def bottom_bar(d, active=None, n=None, include_exit=True):
    # Solo borde superior, símbolo y nombre. En Inicio no hay Salir:
    # Biblioteca, Apps y Archivos repartidos a lo ancho.
    y=724
    d.line([18,y,W-18,y], fill=INK, width=3)
    if n: badge(d, 24, y, n)
    items=[("▦","Biblioteca"),("▤","Apps"),("▭","Archivos")]
    if include_exit: items.append(("✕","Salir"))
    centers=[90,240,390] if len(items)==3 else [72,184,296,408]
    for i,((sym,name),cx) in enumerate(zip(items,centers)):
        text(d,(cx,y+10),sym,24,True,INK,"ma")
        text(d,(cx,y+42),name,14,i==active,INK,"ma")
        if i==active: d.line([cx-34,y+66,cx+34,y+66],fill=INK,width=4)

def shelf(d, x0, x1, y):
    # Repisa con ménsulas, siempre debajo de portadas y nombres
    d.line([x0,y,x1,y], fill=INK, width=6)
    d.polygon([(x0+10,y+3),(x0+30,y+3),(x0+10,y+20)], fill=INK)
    d.polygon([(x1-10,y+3),(x1-30,y+3),(x1-10,y+20)], fill=INK)

def book(d, x, y, w, h, title, meta, fill=PAPER):
    """Portada completa con título y %/estado DENTRO, en banda inferior.
    Nada de texto debajo: la repisa va limpia justo bajo el libro.
    Devuelve y del borde inferior de la portada."""
    d.rectangle([x,y,x+w,y+h], outline=INK, width=3, fill=fill)
    d.line([x+10,y+8,x+10,y+h-8], fill=GRAY, width=2)  # lomo
    d.ellipse([x+w//2-16,y+14,x+w//2+16,y+46], outline=GRAY, width=2)
    if title:
        band_h=56 if "\n" in title or len(title)>13 else 40
        by=y+h-band_h
        # banda de título dentro de la portada, contraste según gris
        band = PAPER if fill in (MID,INK) else LIGHT
        d.rectangle([x+3,by,x+w-3,y+h-3],fill=band)
        d.line([x+3,by,x+w-3,by],fill=INK,width=2)
        lines=[]
        for part in title.split("\n"): lines += textwrap.wrap(part, width=16) or [""]
        ty=by+4
        for ln in lines[:2]:
            text(d,(x+w//2,ty),ln,12,True,INK,"ma"); ty+=14
        if meta: text(d,(x+w//2,y+h-17),meta,11,True,GRAY,"ma")
    return y+h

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
    # Libro actual grande
    dashed(d,[24,108,456,306]); badge(d,24,108,2)
    text(d,(40,116),"Seguir leyendo",19,True,INK,"la",serif=True)
    book(d,42,144,104,142,"","")
    text(d,(166,146),"Antes de que se\nenfríe el café",21,True,INK,"la",serif=True)
    text(d,(166,204),"Toshikazu Kawaguchi",15,False,GRAY)
    d.rectangle([166,232,432,248],outline=INK,width=2)
    d.rectangle([166,232,190,248],fill=INK)
    text(d,(166,254),"1 % leído · EPUB",14,True)
    text(d,(166,276),"Continuar  →",16,True)
    # Biblioteca como repisa: libros completos, nombres, repisa debajo
    text(d,(44,320),"Biblioteca",20,True,INK,"la",serif=True)
    text(d,(454,324),"Ver todo ›",14,True,INK,"ra"); badge(d,24,320,3)
    ends=[]
    for i,(t,m,f) in enumerate([("Volumen 1","0 %",LIGHT),("Clave de\nCloudConvert","0 %",PAPER),("Destino","Terminado ✓",MID)]):
        ends.append(book(d,38+i*148,350,116,150,t,m,f))
    shelf(d,24,456,max(ends)+5)
    # Apps recientes
    text(d,(44,552),"Apps recientes",19,True,INK,"la",serif=True); badge(d,24,552,4)
    for i,(name,kind) in enumerate([("Dropboxink","cloud"),("Damas y Ajedrez","chess"),("Buscaminasink","mine"),("Timbirichink","dots")]):
        app_icon(d,70+i*114,584,name,kind)
    bottom_bar(d,None,5,include_exit=False)  # Inicio sin botón Salir
    img.save(OUT/"01-inicio.png")

def biblioteca():
    img,d=canvas("Biblioteca","Boceto 2 · Filtros")
    # Filtros
    dashed(d,[24,108,456,156]); badge(d,24,108,2)
    text(d,(36,114),"Filtrar por:",13,True,GRAY)
    for i,name in enumerate(["Estado","Fecha","Tipo","Autor"]):
        x=118+i*84; d.rounded_rectangle([x,112,x+74,146],radius=8,outline=INK,width=2,fill=LIGHT if i==0 else PAPER)
        text(d,(x+37,121),name,13,i==0,INK,"ma")
    # Buscar + orden + vista
    dashed(d,[24,166,272,212]); badge(d,24,166,3)
    text(d,(40,180),"⌕  Buscar por título",15,False,GRAY)
    dashed(d,[284,166,456,212]); badge(d,284,166,4)
    text(d,(370,172),"Orden: Reciente ▾",14,True,INK,"ma")
    text(d,(370,192),"▦ Cuadrícula · ☰ Lista",12,False,GRAY,"ma")
    # Dos repisas de 3. La etiqueta de cada repisa va ARRIBA de sus libros
    # (en especial la segunda), nunca debajo de la repisa.
    badge(d,24,226,5)
    shelves=[("En curso",[("Antes de que se\nenfríe el café","1 %",PAPER),("Volumen 1","0 %",LIGHT),("Destino","Terminado ✓",MID)]),
             ("También en tu biblioteca",[("La sombra\ndel viento","Sin empezar",PAPER),("Jurassic Park","En curso",LIGHT),("Scott Pilgrim 4","En curso",PAPER)])]
    y=222
    for label,row in shelves:
        text(d,(40,y),label,17,True,INK,"la",serif=True); y+=26
        ends=[book(d,38+i*148,y,116,132,t,m,f) for i,(t,m,f) in enumerate(row)]
        sy=max(ends)+5; shelf(d,24,456,sy); y=sy+26
    badge(d,132,690,6); text(d,(W//2,682),"‹   Página 1 de 4   ›",16,True,INK,"ma")
    bottom_bar(d,0,7)
    img.save(OUT/"02-biblioteca.png")

def apps():
    img,d=canvas("Apps","Boceto 3 · Lanzador")
    text(d,(44,112),"Fijadas",20,True,INK,"la",serif=True)
    text(d,(454,116),"Máximo 2",13,False,GRAY,"ra"); badge(d,24,112,2)
    app_icon(d,92,142,"Dropboxink","cloud"); app_icon(d,228,142,"Buscaminasink","mine")
    dashed(d,[310,142,442,228]); text(d,(376,172),"＋\nFijar otra",14,False,GRAY,"ma")
    text(d,(44,252),"Recientes",20,True,INK,"la",serif=True)
    text(d,(454,256),"Máximo 4",13,False,GRAY,"ra"); badge(d,24,252,3)
    for i,(name,kind) in enumerate([("Damas y Ajedrez","chess"),("Timbirichink","dots"),("Dropboxink","cloud"),("Buscaminasink","mine")]):
        app_icon(d,70+i*114,282,name,kind)
    text(d,(44,398),"Todas",20,True,INK,"la",serif=True); badge(d,24,398,4)
    names=[("Dropboxink","cloud"),("Damas y Ajedrez","chess"),("Buscaminasink","mine"),("Timbirichink","dots"),
           ("Esta app","logo"),("Reloj","◷"),("Notas","✎"),("Ajustes","⚙")]
    for idx,(name,kind) in enumerate(names):
        app_icon(d,70+(idx%4)*114,428+(idx//4)*128,name,kind)
    bottom_bar(d,1,5)
    img.save(OUT/"03-apps.png")

def ajustes():
    img,d=canvas("Ajustes","Boceto 4 · Inicio")
    rows=[("Idioma","Español  |  English",2),("Tema","Auto · Claro · Oscuro",3),
          ("Reloj","12 horas  |  24 horas",4)]
    y=112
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
