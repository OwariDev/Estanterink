#!/usr/bin/env python3
"""Pruebas inkemu de Estanterink v1.3.0.
Uso: /tmp/inkvenv/bin/python tools/test_app.py
inkemu sigue en contrato 2.33 y rechaza permisos apps/folders
de 2.34; se prueba copia temporal 2.33/reader con mock de
reader/apps/system/clock/battery/files que espeja la sonda
2026-12-30: API 2.47, en progreso 10, biblioteca 12, libro
actual 1%, apps 6, recientes 4, inicio si."""
import json, pathlib, shutil, tempfile
from inkemu import Emu

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "shots"; SHOTS.mkdir(exist_ok=True)
_tmp = pathlib.Path(tempfile.mkdtemp(prefix="estanterink-emu-"))
APP = _tmp / "app"; shutil.copytree(ROOT / "app", APP)
_m = json.loads((APP / "manifest.json").read_text())
assert _m["app_id"] == "estanterink" and _m["version"] == "1.3.0"
assert _m["api"] == "2.34" and _m["home"] is True
assert _m["permissions"] == ["reader", "apps", "folders"]
_m["api"] = "2.33"; _m["permissions"] = ["reader"]; _m.pop("home", None)
(APP / "manifest.json").write_text(json.dumps(_m))

fails = []
def check(c, label):
    print(("OK  " if c else "FAIL") + " " + label)
    if not c: fails.append(label)
def texts(e): return " | ".join(t.get("text", "") for t in e.texts())
def dbg(e): return e.lua_eval("return __estanterink_debug()")
def noerr(e, label):
    check(e.errors == [], f"sin errores Lua: {label} {e.errors}")

MOCK = r"""
__opened = {}
__home = false
__imgs = 0
local function img(w,h)
 __imgs = __imgs + 1
 return {width=w,height=h,release=function() __imgs=__imgs-1 end}
end
local books = {}
local titles = {"Jurassic Park","La sombra del viento",
 "Scott Pilgrim","TMNT The Last Ronin","Dune","Emma",
 "Persuasion","Ulysses","Kim","Middlemarch"}
for i,t in ipairs(titles) do
 books[i] = {id="b"..i,title=t,author="Autor "..i,
  percent=i==1 and 1 or i*7,page=i*10,total_pages=300,
  format=i%2==0 and "epub" or "xtc",
  path="Public/"..t..".epub",folder="Public",
  added="2026-12-"..(10+i),last_date="2026-12-"..(20+i)}
end
local library = {}
for i,b in ipairs(books) do library[i]=b end
library[11]={id="b11",title="Terminado total",author="Autor",
 percent=100,finished=true,format="epub",folder="Public",
 added="2025-11-01",last_date="2026-11-01"}
library[12]={id="b12",title="Sin empezar aun",author="Autor",
 percent=0,format="txt",folder="Downloads",
 added="2026-10-01",last_date="2026-10-01"}
local apps = {
 {id="dropboxink",name="Dropboxink"},
 {id="buscaminasink",name="Buscaminasink / Minesweeper"},
 {id="timbirichink",name="Timbirichink / Dots and Boxes"},
 {id="damas",name="Damas y Ajedrez / Chess and Checkers"},
 {id="notas",name="Notas"},
 {id="estanterink",name="Estanterink",home=true}}
local function folder(name)
 return {list=function() return {
  {name=name.."/libro.epub",size=204800},
  {name=name.."/notas.txt",size=1024}} end}
end
__estanterink_mock({
 api={major=2,minor=47},
 clock={hour=12,minute=12,day=31,month=12,year=2026,weekday=4},
 battery={percent=60,charging=false},
 reader={
  current=function() return books[1] end,
  books=function() return books end,
  all_books=function() return library end,
  cover=function(self,id) return img(200,300) end},
 apps={
  list=function() return apps end,
  recent=function(self,n)
   return {"dropboxink","buscaminasink","timbirichink","damas"} end,
  icon=function(self,id) return img(96,96) end},
 system={
  open=function(self,what,o)
   __opened[#__opened+1]=what..":"..tostring(o and o.id) return true end,
  can_open=function() return true end,
  is_home=function() return __home end,
  set_home=function(self,fn) __home=true fn(nil,true) return true end,
  clear_home=function() local was=__home __home=false return was end}})
"""

emu = Emu(APP, fresh=True, firmware_api=(2, 47), random_seed=7)
emu.advance(100)
emu.lua_exec(MOCK)
# Engrane arriba (solo icono) -> Ajustes; idioma ES; Actualizar
emu.tap(436, 54); emu.advance(50)
check(dbg(emu)["screen"] == "settings"
      and dbg(emu)["header"] == "settings"
      and dbg(emu)["nav"] == "apps,home",
      "engrane abre Ajustes: engrane central, barra Apps+Inicio")
emu.tap(240, 268); emu.advance(50)   # Idioma
emu.tap(240, 472); emu.advance(100)  # Actualizar datos
emu.tap(360, 750); emu.advance(100)  # Inicio abajo derecha
d = dbg(emu); t = texts(emu)
check(d["api"] == "2.47", "API 2.47 de la sonda")
check(d["progress"] == 10 and d["library"] == 12,
      "en progreso 10 y biblioteca 12")
check(d["current"] == "Jurassic Park" and d["current_percent"] == 1,
      "libro actual al 1%")
check(d["apps"] == 5 and d["recent"] == 4,
      "apps 6 menos la propia, recientes 4")
check(d["images"] == 8, f"inicio usa 8 imagenes maximo ({d['images']})")
check("12:12" in t and "60" in t and "Seguir leyendo" in t
      and "Biblioteca" in t and "Apps recientes" in t,
      "inicio: hora, bateria, seguir leyendo, repisa, apps")
check("Estanterink" not in t, "sin nombre de la app en Inicio")
check("Salir" not in t and "Archivos" not in t,
      "Inicio sin Salir ni Archivos")
check("Inicio" not in t, "Inicio sin boton Inicio abajo")
check(d["header"] == "home" and d["nav"] == "library,apps",
      "Inicio: logo app arriba, barra Biblioteca+Apps")
check(emu.frame_commands < 600,
      f"primitivas por frame <600 ({emu.frame_commands})")
emu.save_shot(SHOTS / "20-inicio-es.png")
noerr(emu, "inicio")

# Abrir libro actual y app reciente; toque largo en libro
emu.tap(240, 220); emu.advance(50)
check(emu.lua_eval("return __opened[1]") == "book:b1",
      "toque en libro actual abre el libro")
emu.tap(70, 620); emu.advance(50)
check(emu.lua_eval("return __opened[2]") == "app:dropboxink",
      "toque en app reciente abre la app")
emu.hold(96, 420); emu.advance(100)
t = texts(emu)
check(dbg(emu)["screen"] == "menu" and "Información" in t
      and "Borrar caché" in t and "Ver en carpeta" not in t,
      "toque largo libro sin Archivos")
check("Borrar libro" not in t,
      "sin borrar libro: API no lo expone en el mock")
emu.save_shot(SHOTS / "21-menu-libro-es.png")
emu.tap(240, 382); emu.advance(50)   # Información
check(dbg(emu)["screen"] == "info" and "Autor" in texts(emu),
      "informacion del libro")
emu.tap(240, 670); emu.advance(50)   # Volver
emu.tap(240, 454); emu.advance(50)   # Borrar caché
check("¿Borrar la caché?" in texts(emu),
      "borrar cache pide confirmacion")
emu.tap(240, 570); emu.advance(50)   # Cancelar
check(dbg(emu)["screen"] == "menu", "cancelar vuelve al menu")
# Cancelar menu vuelve a Biblioteca (barra: Apps+Inicio)
emu.tap(240, 518); emu.advance(100)
check(dbg(emu)["screen"] == "library"
      and dbg(emu)["header"] == "library"
      and dbg(emu)["nav"] == "apps,home"
      and "Biblioteca" not in texts(emu)
      and "Inicio" not in texts(emu)
      and "Archivos" not in texts(emu)
      and "Salir" not in texts(emu),
      "fuera de Inicio: iconos sin texto")
t = texts(emu)
check("Filtro" in t and "Estado" in t and "Fecha" in t
      and "Tipo" in t and "Autor" in t and "Buscar por título" in t,
      "biblioteca filtros y busqueda")
check("También en tu biblioteca" in t,
      "etiqueta segunda repisa arriba")
emu.save_shot(SHOTS / "23-biblioteca-es.png")
emu.tap(155, 129); emu.advance(100)  # Estado: Todos -> En curso
check(dbg(emu)["filter"] == "state:progress",
      "filtro estado en curso")
emu.tap(155, 129); emu.advance(100)  # -> Terminados
check(dbg(emu)["filter"] == "state:finished"
      and "Terminado" in texts(emu), "filtro terminados")
emu.tap(239, 129); emu.advance(100)  # Fecha
check(dbg(emu)["filter"] == "date:all", "filtro por fecha")
emu.tap(323, 129); emu.advance(100)  # Tipo
emu.tap(323, 129); emu.advance(100)  # primer tipo
check(dbg(emu)["filter"].startswith("type:")
      and dbg(emu)["filter"] != "type:all", "filtro por tipo")
emu.tap(407, 129); emu.advance(100)  # Autor
check(dbg(emu)["filter"] == "author:all", "filtro por autor")
emu.tap(155, 129); emu.advance(100)  # Estado todos de nuevo
# Orden desplegable
emu.tap(370, 180); emu.advance(50)
check(dbg(emu)["screen"] == "sortmenu", "orden desplegable")
emu.tap(240, 226); emu.advance(100)  # Titulo
check(dbg(emu)["sort"] == "title", "orden por titulo")
# Vista lista y vuelta a cuadricula
emu.tap(370, 202); emu.advance(100)
check(dbg(emu)["view"] == "list", "vista lista")
emu.save_shot(SHOTS / "24-biblioteca-lista-es.png")
emu.tap(370, 202); emu.advance(100)
check(dbg(emu)["view"] == "grid", "vista cuadricula 3 por fila")
check("página 1 de 2" in texts(emu), "paginador biblioteca")
check("Anterior" not in texts(emu)
      and "Siguiente" not in texts(emu),
      "paginador solo flechas sin texto")
emu.tap(410, 690); emu.advance(100)
check("página 2 de 2" in texts(emu), "segunda pagina biblioteca")
emu.tap(240, 690); emu.advance(50)
check(dbg(emu)["screen"] == "pageselect"
      and dbg(emu)["header"] == "library",
      "tocar pagina abre selector con repisa arriba")
emu.tap(78, 198); emu.advance(100)
check(dbg(emu)["screen"] == "library"
      and "página 1 de 2" in texts(emu),
      "selector vuelve a pagina existente")

# Apps desde barra inferior izquierda en Biblioteca
emu.tap(120, 750); emu.advance(100)
check(dbg(emu)["header"] == "apps"
      and dbg(emu)["nav"] == "library,home",
      "Apps: cuadricula arriba, barra Biblioteca+Inicio")
t = texts(emu)
check("/" not in t and "Minesweeper" not in t
      and "Dots and" not in t and "Chess" not in t,
      "apps solo nombre principal sin subtitulo")
check("Fijadas" in t and "Máximo 2" in t and "Recientes" in t
      and "Máximo 4" in t and "Todas" in t,
      "apps fijadas/recientes/todas")
check(dbg(emu)["images"] <= 8, "apps <=8 imagenes")
emu.save_shot(SHOTS / "25-apps-es.png")
emu.tap(84, 180); emu.advance(50)  # + Fijar otra
check("Mantén presionada una app para fijarla" in texts(emu),
      "aviso fijar con fondo solido")
emu.save_shot(SHOTS / "29-apps-aviso-es.png")
emu.tap(100, 120); emu.advance(100)  # minimizar Fijadas
check(dbg(emu)["pinned_collapsed"] is True
      and "Fijar otra" not in texts(emu),
      "Fijadas minimizable")
emu.tap(100, 120); emu.advance(100)  # ampliar Fijadas
check(dbg(emu)["pinned_collapsed"] is False
      and "Fijar otra" in texts(emu),
      "Fijadas ampliable")
emu.tap(100, 282); emu.advance(100)  # minimizar Recientes
check(dbg(emu)["recent_collapsed"] is True,
      "Recientes minimizable")
emu.tap(100, 282); emu.advance(100)  # ampliar Recientes
# Al ampliar Recientes su titulo vuelve a y=270 aprox.
check(dbg(emu)["recent_collapsed"] is False,
      "Recientes ampliable")
emu.hold(70, 337); emu.advance(100)  # toque largo reciente
check("Fijar" in texts(emu), "toque largo app ofrece fijar")
emu.tap(240, 358); emu.advance(100)  # Fijar
check(dbg(emu)["pins"] == 1, "app fijada")
emu.hold(184, 337); emu.advance(100)
emu.tap(240, 358); emu.advance(100)
check(dbg(emu)["pins"] == 2, "segunda fijada")
emu.hold(298, 337); emu.advance(100)
emu.tap(240, 358); emu.advance(100)
check(dbg(emu)["pins"] == 2, "tope de 2 fijadas")

# Ajustes: reloj, idioma EN, ponerse/quitarse inicio
emu.tap(436, 54); emu.advance(100)
check("Ponerme de inicio" in texts(emu)
      and "Reloj" in texts(emu), "ajustes reloj e inicio")
emu.save_shot(SHOTS / "26-ajustes-es.png")
emu.tap(240, 404); emu.advance(50)   # Reloj 12 -> 24
check(dbg(emu)["clock"] == "24", "reloj 24 horas")
emu.tap(240, 192); emu.advance(50)   # Ponerme de inicio
check("Sí, ponerme de inicio" in texts(emu)
      and "Abrirá al encender" in texts(emu),
      "confirmacion de inicio")
emu.save_shot(SHOTS / "27-confirmar-inicio-es.png")
emu.tap(240, 504); emu.advance(100)
check(dbg(emu)["is_home"] is True
      and emu.lua_eval("return __home") is True,
      "set_home tras confirmar")
check("Quitar inicio" in texts(emu), "quitar inicio visible")
emu.tap(240, 268); emu.advance(50)   # Idioma EN
check(dbg(emu)["lang"] == "en" and "Clear home" in texts(emu),
      "ajustes en ingles")
emu.save_shot(SHOTS / "28-settings-en.png")
emu.tap(240, 192); emu.advance(50)
check("Yes, clear home" in texts(emu), "confirmar quitar EN")
emu.tap(240, 504); emu.advance(100)
check(dbg(emu)["is_home"] is False, "clear_home tras confirmar")
emu.tap(240, 268); emu.advance(50)   # ES
emu.tap(360, 750); emu.advance(100)  # Inicio abajo
check("Seguir leyendo" in texts(emu), "vuelta a inicio ES")
check(emu.lua_eval("return __imgs") <= 8,
      f"imagenes vivas <=8 ({emu.lua_eval('return __imgs')})")
noerr(emu, "flujo completo")

# Seccion que falla no tumba la pantalla
emu2 = Emu(APP, fresh=True, firmware_api=(2, 47), random_seed=8)
emu2.advance(100)
emu2.lua_exec(r"""
__estanterink_mock({
 api={major=2,minor=47},
 clock={hour=9,minute=5,day=1,month=1,year=2027,weekday=5},
 battery={percent=87},
 reader={current=function() error("boom") end,
  books=function() error("boom") end,
  all_books=function() return {} end,
  cover=function() return nil end},
 apps={list=function() return {} end,
  recent=function() return {} end,
  icon=function() return nil end},
 system={open=function() return false end,
  is_home=function() return false end,
  set_home=function() end,clear_home=function() return false end}})
""")
emu2.tap(436, 54); emu2.advance(50)
emu2.tap(240, 268); emu2.advance(50)
emu2.tap(240, 472); emu2.advance(100)
emu2.tap(360, 750); emu2.advance(100)
check("Seguir leyendo" in texts(emu2)
      and "Sin libro actual" in texts(emu2),
      "fallo de reader no tumba inicio")
noerr(emu2, "seccion protegida")

# Paginador con mas de 2 paginas: << >> y selector
MOCK3 = MOCK.replace("__estanterink_mock({", """
for i=13,19 do library[i]={id="b"..i,title="Extra "..i,
 author="Autor",percent=0,format="epub",folder="Public",
 added="2026-09-01",last_date="2026-09-01"} end
__estanterink_mock({""")
emu3 = Emu(APP, fresh=True, firmware_api=(2, 47), random_seed=9)
emu3.advance(100); emu3.lua_exec(MOCK3)
emu3.tap(428, 54); emu3.advance(50)
emu3.tap(240, 268); emu3.advance(50)
emu3.tap(240, 472); emu3.advance(100)
emu3.tap(360, 750); emu3.advance(100)  # Ajustes -> Inicio
emu3.tap(120, 750); emu3.advance(100)  # Inicio -> Biblioteca
check("página 1 de 4" in texts(emu3), "biblioteca 4 paginas")
emu3.tap(438, 690); emu3.advance(100)
check("página 4 de 4" in texts(emu3), ">> va a la ultima")
emu3.tap(42, 690); emu3.advance(100)
check("página 1 de 4" in texts(emu3), "<< va a la primera")
emu3.tap(240, 690); emu3.advance(50)
emu3.tap(294, 198); emu3.advance(100)
check("página 3 de 4" in texts(emu3),
      "selector elige pagina 3 existente")
noerr(emu3, "paginador amplio")

print(f"\n{len(fails)} fallos")
raise SystemExit(1 if fails else 0)
