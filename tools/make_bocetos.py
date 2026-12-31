#!/usr/bin/env python3
"""Genera bocetos anotados de Estanterink (480x800, escala de grises).

Son esquemas de acomodo para el GDD, no capturas de la app.
Uso: python3 tools/make_bocetos.py  (desde la carpeta gdd/)
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "bocetos"
W, H = 480, 800
INK, PAPER, GRAY, LIGHT = 0, 255, 110, 225
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def canvas(title, subtitle):
    img = Image.new("L", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 9, H - 9], outline=INK, width=3)
    # Lomos sobre repisa: identidad de la app
    x = 150
    for w, h, fill in [(26, 52, PAPER), (20, 64, INK), (24, 44, LIGHT),
                       (28, 58, PAPER), (20, 48, GRAY), (24, 62, PAPER)]:
        d.rectangle([x, 86 - h, x + w, 86], outline=INK, width=2, fill=fill)
        x += w + 6
    d.line([132, 88, 352, 88], fill=INK, width=5)
    d.text((W // 2, 112), title, font=font(SERIF_B, 30), fill=INK, anchor="ma")
    d.text((W // 2, 150), subtitle, font=font(SANS, 15), fill=GRAY, anchor="ma")
    return img, d


def zone(d, box, label, n=None, fill=None):
    x0, y0, x1, y1 = box
    if fill is not None:
        d.rectangle(box, fill=fill)
    # Borde punteado = zona propuesta, no elemento final
    step = 10
    for x in range(x0, x1, step):
        d.line([x, y0, min(x + 5, x1), y0], fill=INK, width=2)
        d.line([x, y1, min(x + 5, x1), y1], fill=INK, width=2)
    for y in range(y0, y1, step):
        d.line([x0, y, x0, min(y + 5, y1)], fill=INK, width=2)
        d.line([x1, y, x1, min(y + 5, y1)], fill=INK, width=2)
    if label:
        d.text(((x0 + x1) // 2, (y0 + y1) // 2), label,
               font=font(SANS, 15), fill=INK, anchor="mm", align="center")
    if n is not None:
        cx, cy, r = x0 + 14, y0 + 14, 12
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)
        d.text((cx, cy), str(n), font=font(SANS_B, 14), fill=PAPER, anchor="mm")


def bottom_bar(d, active):
    d.line([24, 716, W - 24, 716], fill=INK, width=2)
    items = ["⌂\nInicio", "▦\nBiblioteca", "▤\nApps", "⚙\nAjustes", "✕\nSalir"]
    for i, label in enumerate(items):
        cx = 56 + i * 92
        f = font(SANS_B if i == active else SANS, 14)
        d.multiline_text((cx, 726), label, font=f, fill=INK, anchor="ma", align="center")
        if i == active:
            d.line([cx - 26, 780, cx + 26, 780], fill=INK, width=4)


def cover(d, box, label):
    zone(d, box, "")
    x0, y0, x1, y1 = box
    d.line([x0, y0, x1, y1], fill=GRAY, width=1)
    d.line([x1, y0, x0, y1], fill=GRAY, width=1)
    d.text(((x0 + x1) // 2, y1 + 6), label, font=font(SANS, 13),
           fill=INK, anchor="ma", align="center")


def inicio():
    img, d = canvas("Estanterink", "Boceto 1 · Pantalla de inicio / escritorio")
    zone(d, [28, 186, 452, 392], "", 1)
    cover(d, [48, 206, 168, 352], "Portada actual")
    d.text((196, 220), "Título del libro", font=font(SERIF_B, 22), fill=INK)
    d.text((196, 256), "Autor", font=font(SANS, 16), fill=GRAY)
    d.rectangle([196, 300, 424, 316], outline=INK, width=2)
    d.rectangle([196, 300, 330, 316], fill=INK)
    d.text((196, 326), "Progreso · Continuar →", font=font(SANS_B, 16), fill=INK)
    d.ellipse([28,402,52,426], fill=INK); d.text((40,414),"2",font=font(SANS_B,14),fill=PAPER,anchor="mm")
    d.text((60, 404), "En curso", font=font(SERIF_B, 20), fill=INK)
    for i in range(3):
        x = 36 + i * 146
        cover(d, [x, 444, x + 116, 584], f"Libro {i + 1}\n% leído")
    zone(d, [28, 628, 452, 700], "Apps recientes: icono + nombre", 3)
    bottom_bar(d, 0)
    img.save(OUT / "01-inicio.png")


def biblioteca():
    img, d = canvas("Biblioteca", "Boceto 2 · Todos los libros")
    zone(d, [28, 186, 292, 230], "Buscar / filtrar", 1)
    zone(d, [308, 186, 452, 230], "Ordenar ▾", 2)
    for row in range(2):
        for col in range(3):
            x, y = 36 + col * 146, 262 + row * 216
            cover(d, [x, y, x + 116, y + 150], "Título\nAutor")
    d.text((W // 2, 682), "‹  Página 1 de N  ›", font=font(SANS_B, 16),
           fill=INK, anchor="ma")
    bottom_bar(d, 1)
    img.save(OUT / "02-biblioteca.png")


def apps():
    img, d = canvas("Apps", "Boceto 3 · Lanzador")
    d.text((28, 192), "Recientes", font=font(SERIF_B, 20), fill=INK)
    for i in range(4):
        x = 36 + i * 110
        zone(d, [x, 228, x + 84, 312], "icono", 1 if i == 0 else None)
        d.text((x + 42, 318), "Nombre", font=font(SANS, 13), fill=INK, anchor="ma")
    d.text((28, 368), "Todas", font=font(SERIF_B, 20), fill=INK)
    for row in range(2):
        for col in range(4):
            x, y = 36 + col * 110, 404 + row * 142
            zone(d, [x, y, x + 84, y + 84], "icono")
            d.text((x + 42, y + 90), "Nombre", font=font(SANS, 13),
                   fill=INK, anchor="ma")
    bottom_bar(d, 2)
    img.save(OUT / "03-apps.png")


def ajustes():
    img, d = canvas("Ajustes", "Boceto 4 · Inicio predefinido y salida")
    zone(d, [28, 190, 452, 246], "Idioma:  ES  |  EN", 1)
    zone(d, [28, 262, 452, 318], "Tema: Auto · Claro · Oscuro", 2)
    zone(d, [28, 348, 452, 430],
         "Ponerme como pantalla\nde inicio", 3, fill=LIGHT)
    zone(d, [28, 446, 452, 540],
         "Aviso: abrirá al encender\ny al salir del lector.\nConfirmar / Cancelar", 4)
    zone(d, [28, 556, 452, 638],
         "Quitarme de inicio\n(siempre visible)", 5)
    d.text((W // 2, 662), "Versión · Ayuda", font=font(SANS, 15),
           fill=GRAY, anchor="ma")
    bottom_bar(d, 3)
    img.save(OUT / "04-ajustes-inicio.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    inicio(); biblioteca(); apps(); ajustes()
    print("Bocetos en", OUT)
