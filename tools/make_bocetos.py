#!/usr/bin/env python3
"""Bocetos anotados 480x800 de Estanterink v1.3.0. Esquemas, no capturas.

Reglas v1.3.0 (correcciones de Owari en hardware):
- Sin marco exterior ni marcos que limiten las secciones: el contenido
  ocupa bien el espacio, con márgenes mínimos seguros.
- Cabecera: hora/fecha y batería % a la izquierda; símbolo grande de la
  sección en el centro (logo en Inicio, repisa en Biblioteca, cuadrícula
  en Apps, engrane en Ajustes); sin texto chiquito de sección y sin
  nombre de la app. Engrane de acceso a la derecha, salvo en Ajustes.
  En Inicio el reloj va grande, protagonista y fácil de ver.
- Logo: libros verticales de distinto alto, ancho y gris sobre base
  oscura tipo repisa; el último inclinado se apoya contra el anterior.
- Barra inferior siempre con DOS botones solo icono, sin texto: los de
  las otras secciones. Sin Archivos ni Salir (Archivos salía vacío por
  límites de la API; Salir no servía).
- Título y %/estado DENTRO de la portada; repisa limpia bajo los libros;
  etiqueta de la segunda repisa ARRIBA. Nombres de apps solo principales,
  sin subtítulo tras «/».
- Apps: Fijadas (máx. 2) y Recientes (máx. 4) sobre su repisa,
  minimizables/ampliables; Todas empieza tras la repisa de Recientes,
  sin sobreponerse. Avisos con fondo blanco sólido.
- Paginador abajo, solo flechas sin texto; «<<»/«>>» si hay más de
  2 páginas; tocar «Página X de Y» permite elegir página existente.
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
           fill=fill, anchor=anchor, align="center" if anchor[0] == "m" else "left")

def badge(d, x, y, n):
    d.ellipse([x-12, y-12, x+12, y+12], fill=INK)
    text(d, (x, y), str(n), 13, True, PAPER, "mm")

# ---------- símbolos ----------
def draw_logo(d, x, y, w=140, h=90):
    """Libros desparejos en grises sobre repisa; inclinado apoyado."""
    def P(px, py): return (x + px*w/140, y + py*h/90)
    def rect(x0, y0, x1, y1, **kw): d.rectangle([P(x0, y0), P(x1, y1)], **kw)
    lw = max(2, int(w/45))
    for (x0, x1, top, fill) in [(14,32,6,INK),(32,48,19,LIGHT),
                                (48,70,12,PAPER),(70,88,25,MID)]:
        rect(x0, top, x1, 68, outline=INK, width=lw, fill=fill)
        band = PAPER if fill == INK else GRAY
        d.line([P(x0+4, top+7), P(x1-4, top+7)], fill=band, width=max(1, lw-1))
        d.line([P(x0+4, 58), P(x1-4, 58)], fill=band, width=max(1, lw-1))
    d.polygon([P(78,22), P(94,10), P(130,60), P(113,69)],
              outline=INK, width=lw, fill=PAPER)
    d.line([P(90,27), P(97,21)], fill=GRAY, width=max(1, lw-1))
    d.line([P(109,55), P(116,49)], fill=GRAY, width=max(1, lw-1))
    rect(6, 68, 136, 80, outline=INK, width=lw, fill=INK)
    d.line([P(14,74), P(128,74)], fill=PAPER, width=max(1, lw-1))
    rect(14, 80, 22, 88, fill=INK); rect(118, 80, 126, 88, fill=INK)

def draw_home_icon(d, cx, cy, size=56):
    half = size // 2
    d.line([cx-half, cy-4, cx, cy-half, cx+half, cy-4],
           fill=INK, width=6, joint="curve")
    d.line([cx-half+8, cy-8, cx-half+8, cy+half-3,
            cx+half-8, cy+half-3, cx+half-8, cy-8],
           fill=INK, width=5, joint="curve")
    d.rectangle([cx-7, cy+5, cx+7, cy+half-3], outline=INK, width=4)

def draw_gear_icon(d, cx, cy, size=64):
    r_out, r_body, r_hole = size/2, size*0.36, size*0.16
    for i in range(8):
        a = math.radians(i*45)
        pts = [(cx + r*math.cos(a+da), cy + r*math.sin(a+da))
               for r, da in [(r_body-2,-0.20),(r_out,-0.14),
                             (r_out,0.14),(r_body-2,0.20)]]
        d.polygon(pts, fill=INK)
    d.ellipse([cx-r_body, cy-r_body, cx+r_body, cy+r_body],
              fill=PAPER, outline=INK, width=5)
    d.ellipse([cx-r_hole, cy-r_hole, cx+r_hole, cy+r_hole],
              fill=PAPER, outline=INK, width=4)

def draw_library_icon(d, cx, cy, size=64):
    """Repisa con lomos: símbolo de Biblioteca."""
    x0, x1 = cx-size//2, cx+size//2
    base = cy + size//2 - 8
    for i, (wdt, hgt, fill) in enumerate([(11,40,INK),(10,32,LIGHT),
                                          (13,44,PAPER),(11,28,MID)]):
        bx = x0 + 4 + i*15
        d.rectangle([bx, base-hgt, bx+wdt, base], outline=INK, width=3, fill=fill)
    d.line([x0-4, base+3, x1+4, base+3], fill=INK, width=6)
    d.line([x0+2, base+3, x0+2, base+13], fill=INK, width=5)
    d.line([x1-2, base+3, x1-2, base+13], fill=INK, width=5)

def draw_apps_icon(d, cx, cy, size=64):
    """4 cuadrados, grises distintos; superior derecho girado 45°,
    más gris y con trama de puntos."""
    s = size*0.38
    gap = size*0.10
    fills = [LIGHT, None, INK, MID]  # TL, TR(girado), BL, BR
    pos = [(cx-gap/2-s, cy-gap/2-s), (cx+gap/2, cy-gap/2-s),
           (cx-gap/2-s, cy+gap/2), (cx+gap/2, cy+gap/2)]
    for i, (x, y) in enumerate(pos):
        if i == 1:  # rombo con trama
            ccx, ccy, r = x+s/2, y+s/2, s*0.72
            d.polygon([(ccx, ccy-r), (ccx+r, ccy), (ccx, ccy+r), (ccx-r, ccy)],
                      outline=INK, width=3, fill=MID)
            for k in range(-2, 3):
                for j in range(-2, 3):
                    px, py = ccx+k*7, ccy+j*7
                    if abs(px-ccx)+abs(py-ccy) < r-5:
                        d.ellipse([px-1, py-1, px+1, py+1], fill=INK)
        else:
            d.rectangle([x, y, x+s, y+s], outline=INK, width=3, fill=fills[i])

ICONS = {"inicio": draw_home_icon, "biblioteca": draw_library_icon,
         "apps": draw_apps_icon, "ajustes": draw_gear_icon}

def canvas(section):
    """Cabecera v1.3.0 sin marcos. section: inicio|biblioteca|apps|ajustes."""
    img = Image.new("L", (W, H), PAPER); d = ImageDraw.Draw(img)
    if section == "inicio":
        # Reloj grande, protagonista; fecha y batería debajo/junto.
        text(d, (14, 8), "2:49", 44, True, INK, "la", serif=True)
        text(d, (16, 62), "jue 31 dic", 16, True, GRAY)
        d.rectangle([118, 66, 168, 92], outline=INK, width=3)
        d.rectangle([168, 74, 175, 84], fill=INK)
        d.rectangle([121, 69, 152, 89], fill=MID)
        text(d, (143, 79), "77", 14, True, INK, "mm")
    else:
        text(d, (14, 12), "2:49 a.m.", 19, True)
        text(d, (14, 40), "jue 31 dic", 15, True, GRAY)
        d.rectangle([122, 20, 178, 52], outline=INK, width=3)
        d.rectangle([178, 30, 185, 42], fill=INK)
        d.rectangle([125, 23, 160, 49], fill=MID)
        text(d, (150, 36), "77", 15, True, INK, "mm")
    # Símbolo grande de la sección, en el centro.
    if section == "inicio":
        draw_logo(d, 205, 6, 150, 96)
    else:
        ICONS[section](d, 285, 52, 84)
    # Engrane de acceso grande, sin texto; en Ajustes ya es el símbolo.
    if section != "ajustes":
        draw_gear_icon(d, 434, 52, 68)
    return img, d

def bottom_bar(d, buttons, n=None):
    """Siempre DOS botones solo icono, sin texto ni marco: las otras
    secciones. buttons: lista de 2 claves de ICONS."""
    y = 726
    d.line([10, y, W-10, y], fill=INK, width=3)
    if n: badge(d, 16, y, n)
    for key, cx in zip(buttons, (140, 340)):
        ICONS[key](d, cx, y+36, 58)

def paginator(d, page=1, pages=4, n=None):
    """Solo flechas, sin texto, bien abajo. << >> si pages > 2."""
    y = 688
    if n: badge(d, 16, y, n)
    if pages > 2:
        text(d, (70, y), "«", 30, True, INK, "mm")
        text(d, (W-70, y), "»", 30, True, INK, "mm")
    text(d, (140, y), "‹", 34, True, INK, "mm")
    text(d, (W-140, y), "›", 34, True, INK, "mm")
    text(d, (W//2, y), f"Página {page} de {pages}", 16, True, INK, "mm")

def shelf(d, x0, x1, y):
    d.line([x0, y, x1, y], fill=INK, width=6)
    d.polygon([(x0+10, y+3), (x0+30, y+3), (x0+10, y+20)], fill=INK)
    d.polygon([(x1-10, y+3), (x1-30, y+3), (x1-10, y+20)], fill=INK)

def book(d, x, y, w, h, title, meta, fill=PAPER):
    """Portada completa; título y %/estado DENTRO, banda inferior."""
    d.rectangle([x, y, x+w, y+h], outline=INK, width=3, fill=fill)
    d.line([x+10, y+8, x+10, y+h-8], fill=GRAY, width=2)
    d.ellipse([x+w//2-16, y+14, x+w//2+16, y+46], outline=GRAY, width=2)
    if title:
        band_h = 56 if "\n" in title or len(title) > 13 else 40
        by = y + h - band_h
        band = PAPER if fill in (MID, INK) else LIGHT
        d.rectangle([x+3, by, x+w-3, y+h-3], fill=band)
        d.line([x+3, by, x+w-3, by], fill=INK, width=2)
        lines = []
        for part in title.split("\n"):
            lines += textwrap.wrap(part, width=16) or [""]
        ty = by + 4
        for ln in lines[:2]:
            text(d, (x+w//2, ty), ln, 12, True, INK, "ma"); ty += 14
        if meta: text(d, (x+w//2, y+h-17), meta, 11, True, GRAY, "ma")
    return y + h

def app_icon(d, cx, y, name, kind):
    x0, y0, x1, y1 = cx-34, y, cx+34, y+58
    d.rectangle([x0, y0, x1, y1], outline=INK, width=3, fill=PAPER)
    if kind == "cloud":
        d.arc([cx-22, y+16, cx+2, y+42], 180, 360, fill=INK, width=3)
        d.arc([cx-4, y+10, cx+24, y+42], 180, 360, fill=INK, width=3)
        d.line([cx-22, y+40, cx+24, y+40], fill=INK, width=3)
        d.line([cx, y+28, cx, y+48], fill=INK, width=3)
    elif kind == "chess":
        for r in range(3):
            for c in range(3):
                if (r+c) % 2 == 0:
                    d.rectangle([cx-24+c*16, y+7+r*16, cx-8+c*16, y+23+r*16], fill=INK)
    elif kind == "mine":
        for r in range(3):
            for c in range(3):
                d.rectangle([cx-24+c*16, y+7+r*16, cx-8+c*16, y+23+r*16],
                            outline=INK, width=2)
        text(d, (cx, y+29), "✹", 20, True, INK, "mm")
    elif kind == "dots":
        for r in range(3):
            for c in range(3):
                d.ellipse([cx-22+c*20, y+10+r*18, cx-16+c*20, y+16+r*18], fill=INK)
    elif kind == "logo":
        draw_logo(d, cx-28, y+8, 56, 38)
    else:
        text(d, (cx, y+29), kind, 24, True, INK, "mm")
    # Solo nombre principal, sin subtítulo tras «/».
    lines = textwrap.wrap(name.split("/")[0].strip(), width=14)
    ty = y + 64
    for ln in lines[:2]:
        text(d, (cx, ty), ln, 10 if len(ln) > 11 else 12, False, INK, "ma")
        ty += 15
    return ty

def logo_file():
    img = Image.new("L", (512, 512), PAPER); d = ImageDraw.Draw(img)
    draw_logo(d, 36, 110, 440, 283)
    draw_logo(d, 176, 420, 160, 103)
    img.save(OUT / "00-logo.png")

def inicio():
    img, d = canvas("inicio")
    badge(d, 14, 128, 2)
    text(d, (34, 118), "Seguir leyendo", 20, True, INK, "la", serif=True)
    book(d, 30, 150, 112, 154, "", "")
    text(d, (162, 152), "Antes de que se\nenfríe el café", 22, True, INK, "la", serif=True)
    text(d, (162, 214), "Toshikazu Kawaguchi", 15, False, GRAY)
    d.rectangle([162, 242, 462, 258], outline=INK, width=2)
    d.rectangle([162, 242, 186, 258], fill=INK)
    text(d, (162, 264), "1 % leído · EPUB", 14, True)
    text(d, (162, 286), "Continuar  →", 16, True)
    badge(d, 14, 336, 3)
    text(d, (34, 326), "Biblioteca", 20, True, INK, "la", serif=True)
    text(d, (466, 330), "Ver todo ›", 14, True, INK, "ra")
    ends = [book(d, 26+i*152, 358, 124, 156, t, m, f) for i, (t, m, f) in
            enumerate([("Volumen 1","0 %",LIGHT),
                       ("Clave de\nCloudConvert","0 %",PAPER),
                       ("Destino","Terminado ✓",MID)])]
    shelf(d, 14, 466, max(ends)+5)
    badge(d, 14, 552, 4)
    text(d, (34, 542), "Apps recientes", 19, True, INK, "la", serif=True)
    for i, (name, kind) in enumerate([("Dropboxink","cloud"),
            ("Damas y Ajedrez","chess"),("Buscaminasink","mine"),
            ("Timbirichink","dots")]):
        app_icon(d, 66+i*116, 576, name, kind)
    bottom_bar(d, ["biblioteca", "apps"], 5)
    img.save(OUT / "01-inicio.png")

def biblioteca():
    img, d = canvas("biblioteca")
    badge(d, 14, 128, 2)
    text(d, (30, 118), "Filtrar por:", 13, True, GRAY)
    for i, name in enumerate(["Estado", "Fecha", "Tipo", "Autor"]):
        x = 112 + i*90
        d.rounded_rectangle([x, 112, x+80, 146], radius=8, outline=INK,
                            width=2, fill=LIGHT if i == 0 else PAPER)
        text(d, (x+40, 121), name, 13, i == 0, INK, "ma")
    badge(d, 14, 176, 3)
    text(d, (34, 164), "Buscar por título", 15, False, GRAY)
    text(d, (466, 160), "Orden: Reciente ▾", 14, True, INK, "ra")
    text(d, (466, 182), "▦ Cuadrícula · ☰ Lista", 12, False, GRAY, "ra")
    shelves = [("En curso", [("Antes de que se\nenfríe el café","1 %",PAPER),
                             ("Volumen 1","0 %",LIGHT),
                             ("Destino","Terminado ✓",MID)]),
               ("También en tu biblioteca",
                [("La sombra\ndel viento","Sin empezar",PAPER),
                 ("Jurassic Park","En curso",LIGHT),
                 ("Scott Pilgrim 4","En curso",PAPER)])]
    y = 214
    for label, row in shelves:  # etiqueta ARRIBA de cada repisa
        text(d, (30, y), label, 17, True, INK, "la", serif=True); y += 26
        ends = [book(d, 26+i*152, y, 124, 140, t, m, f)
                for i, (t, m, f) in enumerate(row)]
        sy = max(ends) + 5; shelf(d, 14, 466, sy); y = sy + 24
    paginator(d, 1, 4, 4)
    bottom_bar(d, ["apps", "inicio"], 5)
    img.save(OUT / "02-biblioteca.png")

def apps():
    img, d = canvas("apps")
    # Fijadas minimizable sobre su repisa
    badge(d, 14, 128, 2)
    text(d, (34, 118), "Fijadas  ^", 20, True, INK, "la", serif=True)
    text(d, (466, 122), "Máximo 2", 13, False, GRAY, "ra")
    app_icon(d, 84, 150, "Dropboxink", "cloud")
    app_icon(d, 224, 150, "Buscaminasink", "mine")
    d.rectangle([300, 150, 440, 228], outline=GRAY, width=2)
    text(d, (370, 172), "+\nFijar otra", 14, False, GRAY, "ma")
    shelf(d, 14, 466, 246)
    # Recientes minimizable sobre su repisa
    badge(d, 14, 282, 3)
    text(d, (34, 272), "Recientes  ^", 20, True, INK, "la", serif=True)
    text(d, (466, 276), "Máximo 4", 13, False, GRAY, "ra")
    for i, (name, kind) in enumerate([("Damas y Ajedrez","chess"),
            ("Timbirichink","dots"),("Dropboxink","cloud"),
            ("Buscaminasink","mine")]):
        app_icon(d, 66+i*116, 304, name, kind)
    shelf(d, 14, 466, 402)
    # Todas tras la repisa, sin sobreponerse
    badge(d, 14, 438, 4)
    text(d, (34, 428), "Todas", 20, True, INK, "la", serif=True)
    names = [("Dropboxink","cloud"),("Damas y Ajedrez","chess"),
             ("Buscaminasink","mine"),("Timbirichink","dots"),
             ("Esta app","logo"),("Reloj","◷"),("Notas","✎"),("Ajustes","⚙")]
    for idx, (name, kind) in enumerate(names):
        app_icon(d, 66+(idx % 4)*116, 460+(idx//4)*112, name, kind)
    bottom_bar(d, ["biblioteca", "inicio"], 5)
    img.save(OUT / "03-apps.png")

def ajustes():
    img, d = canvas("ajustes")
    rows = [("Idioma", "Español  |  English"),
            ("Tema", "Auto · Claro · Oscuro · Sistema"),
            ("Reloj", "12 horas  |  24 horas")]
    y = 124
    for i, (title, val) in enumerate(rows):
        badge(d, 14, y+12, i+2)
        text(d, (34, y), title, 18, True, INK, "la", serif=True)
        text(d, (34, y+28), val, 15, False, GRAY)
        y += 72
    d.rectangle([14, y, 466, y+92], fill=LIGHT)
    badge(d, 26, y+14, 5)
    text(d, (W//2, y+14), "Ponerme como pantalla de inicio", 18, True, INK, "ma")
    text(d, (W//2, y+44), "Abrirá al encender y al volver del lector",
         13, False, GRAY, "ma")
    text(d, (W//2, y+66), "Confirmar  ·  Cancelar", 14, True, INK, "ma")
    y += 112
    badge(d, 14, y+12, 6)
    text(d, (W//2, y), "Quitarme de inicio", 19, True, INK, "ma")
    text(d, (W//2, y+32), "Siempre visible, nunca en un menú oculto",
         13, False, GRAY, "ma")
    text(d, (W//2, y+78), "? Ayuda    ·    Versión 1.3.0", 14, False, GRAY, "ma")
    bottom_bar(d, ["apps", "inicio"], 7)
    img.save(OUT / "04-ajustes-inicio.png")

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    logo_file(); inicio(); biblioteca(); apps(); ajustes()
    print("Bocetos v1.3.0 en", OUT)
