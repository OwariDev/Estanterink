# Estanterink

**v1.3.0** · InkApp (`.xtapp`) en Lua para la **Xteink X4 Pro** (firmware stock XTOS Licorice). Una estantería propia en repisas para tu lector: seguir leyendo, biblioteca en repisas con filtros, búsqueda y orden, apps fijadas y recientes, y pantalla de inicio opcional. Bilingüe ES/EN, todo dibujado con código salvo las portadas e iconos reales del lector, y sin red.

A bookshelf InkApp with its own shelf-based design (`.xtapp`, Lua) for the **Xteink X4 Pro** (stock XTOS Licorice): continue reading, shelf library with filters, search and sort, pinned and recent apps, and an optional home screen. Bilingual ES/EN, everything drawn in code except the reader's real covers and app icons, and no network access.

![Inicio](publish/screenshots/01-inicio-es.png) ![Biblioteca](publish/screenshots/02-biblioteca-es.png) ![Apps](publish/screenshots/03-apps-es.png) ![Ajustes](publish/screenshots/04-ajustes-es.png)

## Características / Features

- **Inicio**: reloj grande con fecha y batería, libro en curso con portada, autor, progreso y Continuar; biblioteca en repisa con título y % dentro de la portada; apps recientes. / Big clock with date and battery, current book with cover, author, progress and Continue; shelf library with title and % inside each cover; recent apps.
- **Biblioteca**: filtros por Estado, Fecha, Tipo y Autor, búsqueda por título con el teclado del sistema, orden Reciente/Título/Autor/Progreso/Fecha, cuadrícula de 3 por fila en dos repisas o vista en lista, paginación con flechas y selector de página, botones físicos de página. / Filters by Status, Date, Type and Author, title search with the system keyboard, Recent/Title/Author/Progress/Date sorting, 3-per-row grid on two shelves or list view, arrow pagination with page selector, physical page buttons.
- **Apps**: fijadas (máx. 2) y recientes (máx. 4) sobre su repisa, minimizables para dejar solo Todas, y todas las apps en cuadrícula paginada. Toque largo para abrir, fijar o quitar de fijadas. / Pinned (max 2) and recent (max 4) apps on their shelves, collapsible to leave only All, and every app in a paginated grid. Long-press to open, pin or unpin.
- **Libros**: toque largo para Información y Borrar caché con confirmación; borrar el libro solo si la API del lector expone un borrado seguro. / Long-press a book for Info and Clear cache with confirmation; deleting a book only when the reader API exposes a safe delete.
- **Inicio opcional**: desde Ajustes puedes poner Estanterink como pantalla de inicio del lector o quitarla, siempre con confirmación. Instalar una versión nueva encima conserva idioma, tema, reloj, filtros, orden, vista y fijadas. / From Settings you can set Estanterink as the reader's home screen or remove it, always with confirmation. Installing a new version over it keeps language, theme, clock, filters, sort, view and pins.
- **Ajustes**: idioma ES/EN, tema Auto/Claro/Oscuro/Sistema y reloj de 12/24 horas. Arranque rápido desde una caché pequeña de metadatos. / ES/EN language, Auto/Light/Dark/System theme and 12/24-hour clock. Fast startup from a small metadata cache.

## Instalación / Install

1. Descarga `estanterink.xtapp` desde Releases (o usa `dist/estanterink.xtapp`). / Download `estanterink.xtapp` from Releases (or use `dist/estanterink.xtapp`).
2. Conecta el lector por USB y copia el paquete a la raíz de la microSD. / Connect the reader over USB and copy the package to the microSD root.
3. Expulsa, abre **Archivos / All Files** con el filtro **Todo / All**, toca `estanterink.xtapp` e instala. / Eject, open **Files / All Files** with the **All** filter, tap the package and install.
4. Ábrela desde **≡ → Ink App**. Las actualizaciones se instalan encima; no desinstales primero. / Open it from **≡ → Ink App**. Updates install over the app; do not uninstall first.

## Privacidad / Privacy

Estanterink no usa red ni tiene servidor o analítica: solo lee tu biblioteca y tus apps en el propio lector, y guarda sus ajustes y caché localmente. / Estanterink uses no network and has no server or analytics: it only reads your library and apps on the reader itself, and stores its settings and cache locally.

## Capturas / Screenshots

Capturas simuladas en emulador. / Simulated emulator screenshots.

![Settings EN](publish/screenshots/05-settings-en.png)

## Compilar desde el código / Build from source

La app es `app/manifest.json` + `app/index.lua` (+ `app/icon.png`). Empaqueta con la herramienta comunitaria [xtpack](https://github.com/omer-faruq-xteink/touch-licorice-apps):

```
python3 xtpack.py app -o dist/estanterink.xtapp
```

Pruebas en el emulador [inkemu](https://ermakov-oleg.github.io/inkemu/docs/): `python3 tools/test_app.py` (requiere inkemu instalado).

## Licencia / License

MIT
