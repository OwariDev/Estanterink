# Estanterink — GDD / Documento de diseño

> **Estado:** borrador vivo, para que Yeudiel lo termine de modificar.
> Lo ya sabido está relleno; lo que falta decidir está marcado como
> **`[YEUDIEL: …]`**. Borra cada marca cuando la resuelvas.
>
> Este archivo es el `README.md` del repo a propósito: GitHub lo muestra
> en la portada, con las imágenes ya renderizadas. Si prefieres que la
> portada sea otra cosa, renómbralo a `GDD.md` y las rutas de imágenes
> siguen funcionando igual, porque son relativas.

---

## Cómo se escribe este documento (ejemplo de formato)

Esto es Markdown: texto plano con marcas ligeras. Al verlo en GitHub o
en la vista previa de VS Code se convierte en documento con títulos,
listas, tablas e imágenes.

| Quieres… | Escribes… |
|---|---|
| Título grande | `# Título` |
| Sección | `## Sección` |
| Subsección | `### Subsección` |
| **Negrita** | `**texto**` |
| *Cursiva* | `*texto*` |
| Lista | `- elemento` (una línea por elemento) |
| Lista numerada | `1. elemento` |
| Casilla por hacer | `- [ ] pendiente` |
| Casilla hecha | `- [x] hecho` |
| Código o nombre técnico | `` `ctx.reader` `` |
| Cita o aviso | `> texto del aviso` |
| Nota invisible al renderizar | `<!-- esto no se ve en GitHub -->` |

Una tabla se escribe así, con guiones separando el encabezado:

```markdown
| Símbolo | Significado |
|---|---|
| ⌂ | Inicio |
| ⚙ | Ajustes |
```

### Cómo se ponen las imágenes

La imagen vive en la carpeta `bocetos/` y se referencia con una ruta
relativa desde este archivo:

```markdown
![Descripción corta de la imagen](bocetos/01-inicio.png)
```

- El texto entre corchetes describe la imagen (se ve si la imagen no
  carga y lo leen los lectores de pantalla). Pon algo útil, no «imagen».
- La ruta entre paréntesis es relativa a este `README.md`. Por eso
  funciona igual en GitHub, en VS Code y en tu compu, sin enlaces rotos.
- Para agregar un boceto tuyo: guarda la foto o captura en `bocetos/`
  con un nombre sin espacios ni acentos (ej. `bocetos/05-mi-idea.jpg`)
  y agrega la línea de arriba donde quieras que aparezca.
- Numerar los archivos (`01-`, `02-`…) mantiene el orden en la carpeta.
- Los bocetos de ejemplo de este documento se pueden regenerar con
  `python3 tools/make_bocetos.py`. Son esquemas de acomodo, no capturas.

### Cómo editarlo

**En GitHub web** (sin instalar nada):

1. Abre el repo y entra a este `README.md`.
2. Pulsa el lápiz ✏️ («Edit this file»).
3. Escribe; con la pestaña **Preview** ves cómo queda, imágenes incluidas.
4. Para subir un boceto nuevo: entra a la carpeta `bocetos/`, botón
   **Add file → Upload files**, arrastra la imagen y confirma.
5. Al guardar, GitHub pide un mensaje de cambio (*commit*): una frase
   corta basta, ej. `GDD: acomodo de biblioteca`.

**En VS Code** (en tu compu):

1. Clona el repo o abre la carpeta del proyecto.
2. Edita este archivo y pulsa `Ctrl+Shift+V` para la vista previa
   lado a lado; las imágenes de `bocetos/` se ven ahí mismo.
3. Pegar una imagen en el editor la guarda sola en la carpeta y
   escribe la referencia por ti (según tu configuración).
4. Guarda, y sube los cambios con el panel de Git (*commit* + *push*).

> Regla de la casa: si una decisión cambia el acomodo, actualiza también
> el boceto o agrega uno nuevo. Texto y dibujo cuentan lo mismo.

---

## 1. Nombre

- **Nombre de la app:** Estanterink
- **Repo/paquete:** `OwariDev/Estanterink`, `estanterink.xtapp`
- **app_id:** `estanterink`
- **Versión objetivo:** v1.0.0
- **Familia:** Dropboxink, Buscaminasink, Timbirichink, Damas y Ajedrez

## 2. Idea en una frase

«Estantería tipo KOReader para la X4 Pro: libro actual con portada y
progreso, libros en curso, biblioteca completa y lanzador de apps,
con opción de quedar como pantalla de inicio del lector.»

## 3. Público y plataforma

- **Para quién:** quien usa el firmware stock Licorice y quiere una
  portada más rica que la del sistema, sin cambiar de firmware.
- **Idiomas:** ES / EN, bilingüe completo.
- **Dispositivo:** XTEINK X4 Pro, firmware stock Licorice, vertical.
- **API mínima:** 2.34 (permisos `reader`, `apps`, `folders`,
  `"home": true`). Probada en el lector de Yeudiel: **API 2.47**.
- **Red:** ninguna. Sin permiso `net`; todo es local.

### Lo que la sonda ya comprobó en hardware (2026-12-30)

| Comprobación | Resultado |
|---|---|
| API del lector | 2.47 |
| Libros en progreso | 10 |
| Biblioteca | 12 |
| Libro actual | sí, 1 % |
| Portada del libro actual | sí |
| Apps instaladas / recientes | 6 / 4 |
| Icono de app | sí |
| Abrir libro / app | sí |
| Ponerse / quitarse de inicio | sí / sí |
| Carpetas Public / Downloads | sí / sí |

## 4. Pantallas

### 4.1 Inicio (escritorio)

![Boceto de la pantalla de inicio: libro actual, en curso, apps recientes y barra inferior](bocetos/01-inicio.png)

1. **Libro actual** grande: portada, título, autor, barra de progreso
   y acción de continuar. Un toque abre el libro donde iba.
2. **En curso:** repisa con los demás libros empezados, portada y
   porcentaje leído. `[YEUDIEL: ¿cuántos se ven, 3 como el boceto o más pequeños?]`
3. **Apps recientes:** icono + nombre, un toque las abre.
4. **Barra inferior** sin bordes: Inicio · Biblioteca · Apps · Ajustes · Salir.

### 4.2 Biblioteca

![Boceto de la biblioteca: filtro, orden, cuadrícula de portadas y paginación](bocetos/02-biblioteca.png)

1. **Buscar / filtrar** la biblioteca.
   `[YEUDIEL: ¿filtro por texto, por estado (en curso / sin empezar / terminado), o ambos?]`
2. **Ordenar:** menú desplegable.
   `[YEUDIEL: ¿orden por defecto: reciente, título, autor, progreso?]`
3. **Cuadrícula de portadas** con título y autor debajo.
   `[YEUDIEL: ¿portadas grandes 3 por fila o lista con portada chica?]`
4. **Paginación** con flechas y «Página 1 de N». Nada avanza solo.

### 4.3 Apps

![Boceto del lanzador de apps: recientes arriba y todas abajo](bocetos/03-apps.png)

1. **Recientes** primero, icono + nombre.
2. **Todas** las apps instaladas debajo, en cuadrícula.
   `[YEUDIEL: ¿apps fijadas por ti arriba, como Reading Home, o solo recientes?]`

### 4.4 Ajustes e inicio predefinido

![Boceto de ajustes: idioma, tema, ponerse de inicio con aviso y quitarse de inicio](bocetos/04-ajustes-inicio.png)

1. **Idioma:** ES | EN.
2. **Tema:** Auto · Claro · Oscuro.
3. **Ponerme como pantalla de inicio:** acción principal.
4. **Aviso antes de confirmar:** abrirá al encender, tras el bloqueo
   y al salir del lector y de otras apps. Confirmar / Cancelar.
5. **Quitarme de inicio:** siempre visible, nunca escondido en un menú.

### 4.5 Estados vacíos y de error

- Sin libro actual: la zona 1 invita a elegir uno en Biblioteca.
- Biblioteca vacía: mensaje claro, sin pantalla en blanco.
- Una sección que falle no tumba la pantalla: se omite o se marca,
  el resto sigue funcionando.
- `[YEUDIEL: ¿qué se ve si un libro no tiene portada: lomo dibujado con el título, o recuadro con iniciales?]`

## 5. Flujo principal

1. Al abrir (o al encender, si es inicio): se ve el libro actual y
   la repisa en curso. Arranque rápido, datos en caché pequeña.
2. Toque en libro actual o en uno en curso → se abre en el lector.
3. Al volver del lector, Estanterink se refresca con el progreso nuevo.
4. Biblioteca → filtrar/ordenar → toque en portada → abre el libro.
5. Apps → toque en icono → abre la app.
6. Ajustes → ponerse de inicio solo con confirmación; quitarse
   siempre a un toque visible.
7. Salir (✕) vuelve a la página del sistema sin quitar el inicio.

- **Nada avanza solo:** cada paso importante lo confirma el usuario.
- `[YEUDIEL: ¿un toque abre el libro directo, o dos toques: primero ficha con datos y luego abrir?]`
- `[YEUDIEL: ¿toque largo en un libro hace algo (marcar terminado, quitar de en curso)?]`

## 6. Controles

- **Toque:** portadas, iconos y barra inferior; botones sin borde,
  con símbolo + nombre, nunca solo icono críptico.
- **Botones físicos de página:** avanzar/retroceder página en
  Biblioteca y Apps. `[YEUDIEL: ¿también en Inicio para rotar en curso?]`
- **Back:** en inicio abre funciones del sistema; Back largo va a la
  estantería del sistema (comportamiento del host, documentarlo en ayuda).
- **Refresco parcial** al tocar; refresco completo solo si hace falta.

## 7. Estética e identidad

- **Identidad propia:** lomos de libros sobre repisa como logo,
  todo dibujado con código, sin imágenes salvo portadas e iconos
  que entrega el sistema y el icono de la app.
- **Menú y pantallas con el mismo estilo:** encabezado y barra
  inferior idénticos en todas.
- **Tema:** Auto / Claro / Oscuro, siguiendo el modo del lector.
- **Texto:** medir y ajustar para que ningún título se corte feo;
  truncar con «…» solo como último recurso.
- `[YEUDIEL: ¿repisa dibujada bajo cada fila de portadas, o cuadrícula limpia?]`
- `[YEUDIEL: ¿portada en pantalla de reposo/bloqueo como Reading Home, sí o no?]`

## 8. Símbolos

Cada símbolo significa algo y se explica en la ayuda de la app.

| Símbolo | Significado |
|---|---|
| ⌂ | Inicio |
| ▦ | Biblioteca |
| ▤ | Apps |
| ⚙ | Ajustes |
| ✕ | Salir a la página del sistema |
| ↻ | Recargar datos |
| ? | Ayuda |
| `[YEUDIEL: …]` | ¿símbolo para «terminado» y para «sin empezar»? |

## 9. Vistas / modos con nombre

Nombres, no números, como en los juegos.

| Vista | Qué muestra |
|---|---|
| Inicio | Libro actual + en curso + apps recientes |
| Biblioteca | Todos los libros, con filtro y orden |
| Apps | Recientes y todas |
| Ajustes | Idioma, tema, inicio predefinido |
| `[YEUDIEL: …]` | ¿vista de colecciones/carpetas, o fuera de alcance? |

## 10. Datos que se guardan

- **Ajustes locales:** idioma, tema, orden y filtro elegidos.
- **Caché pequeña:** conteos y datos para arrancar rápido; las
  portadas se piden por página (máx. ~8 imágenes por sesión).
- **Sin claves ni cuentas:** la app no pide credenciales de nada.
- **Al actualizar:** conservar ajustes y estado de inicio, siempre;
  instalar encima nunca debe borrar nada del usuario.
- **Privacidad:** nada sale del lector; sin red, sin telemetría.

## 11. Errores y casos borde

- **Firmware menor que API 2.34:** el paquete ni instala; el README
  lo dice claro antes de descargar.
- **Dos fallos antes del primer frame** siendo inicio: el host
  revierte a la página anterior. Por eso cada sección va protegida
  (`pcall`) y el primer frame debe ser simple y rápido.
- **Libro sin portada / portada corrupta:** lomo dibujado de respaldo.
- **Muchos libros:** paginar; nunca cargar todas las portadas de golpe.
- **Iconos lentos** (~230 ms cada uno): cargar por página o usar
  medallones dibujados con código mientras llegan.
- **Coordenadas enteras** y primitivas por frame bajo control:
  lecciones de hardware ya aprendidas en las apps anteriores.

## 12. Criterios de terminado

- [ ] Se instala encima sin perder ajustes ni estado de inicio
- [ ] Inicio, Biblioteca, Apps y Ajustes se ven bien en hardware
- [ ] Libro actual abre donde iba; progreso se refresca al volver
- [ ] Ponerse de inicio pide confirmación; quitarse siempre visible
- [ ] Ninguna sección rota tumba la pantalla completa
- [ ] Bilingüe ES/EN sin textos cortados
- [ ] Icono limpio en el lanzador y logo dentro de la app
- [ ] `[YEUDIEL: agrega aquí tu criterio personal de «ya quedó»]`

## 13. Pruebas en hardware

1. Instalar encima de la sonda y abrir: ¿se ve el libro actual real?
2. Abrir un libro en curso y volver: ¿el porcentaje se actualizó?
3. Biblioteca completa: filtro, orden y paginación con tus 12 libros.
4. Abrir cada app desde el lanzador y volver.
5. Ponerse de inicio, bloquear/desbloquear y reiniciar: ¿abre sola?
6. Quitarse de inicio y confirmar que vuelve la página del sistema.
7. Tema claro y oscuro en las cuatro pantallas.

- **Solo en emulador:** decirlo claro en cada entrega.
- **Veredicto de Yeudiel:** pendiente, versión y fecha al aprobar.

## 14. Publicación GitHub / tienda

- **Repo:** `OwariDev/Estanterink`, público cuando Yeudiel diga.
- **README bilingüe** con capturas simuladas como los juegos.
- **Topic:** `licorice-ink-app`.
- **Social preview:** imagen 1280×640, para que se vea al buscarla.
- **Release:** versión, asset `estanterink.xtapp`, notas de instalación.
- **Tienda Xteink:** ficha, icono 512 y capturas.
- **Diferencia frente a Reading Home** (comunidad): estantería de
  verdad con biblioteca completa, todas las apps y bilingüe ES/EN.

## 15. Fuera de alcance

- Descargar libros (eso es Dropboxink y OPDS del sistema).
- Editar metadatos, colecciones en la nube o sincronizar progreso
  (eso es KOReader Sync).
- `[YEUDIEL: ¿qué más NO debe hacer esta versión?]`

---

## Decisiones abiertas (resumen para Yeudiel)

1. ¿Cuántos libros en curso en Inicio y de qué tamaño?
2. ¿Filtro por texto, por estado, o ambos? ¿Orden por defecto?
3. ¿Cuadrícula de portadas o lista? ¿Repisa dibujada o limpia?
4. ¿Apps fijadas o solo recientes?
5. ¿Un toque abre el libro o primero ficha?
6. ¿Portada en pantalla de reposo?
7. ¿Qué se ve sin portada? ¿Símbolos de terminado/sin empezar?
8. ¿Colecciones/carpetas dentro o fuera de alcance?

<!-- Al resolver cada decisión, mueve la respuesta a su sección
     y borra el [YEUDIEL: ...] correspondiente. -->
