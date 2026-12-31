# Estanterink — GDD / Documento de diseño

![Logo de Estanterink](bocetos/00-logo.png)

> **Estado:** v1.3.0, candidata a primera versión estable,
> pendiente de la luz verde de Owari en hardware.
> A Git solo se sube cuando Owari dé esa luz verde.
> Después sigue la versión con más ajustes y personalizable.
>
> Este archivo es el `README.md` del repo a propósito: GitHub lo muestra
> en la portada, con las imágenes ya renderizadas.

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
| Casilla por hacer | `- [ ] pendiente` |
| Casilla hecha | `- [x] hecho` |
| Código o nombre técnico | `` `ctx.reader` `` |
| Cita o aviso | `> texto del aviso` |

### Cómo se ponen las imágenes

La imagen vive en la carpeta `bocetos/` y se referencia con una ruta
relativa desde este archivo:

```markdown
![Descripción corta de la imagen](bocetos/01-inicio.png)
```

- Para agregar un boceto propio: guardarlo en `bocetos/` con un nombre
  sin espacios ni acentos (ej. `bocetos/05-mi-idea.jpg`) y agregar la
  línea de arriba donde deba aparecer.
- Numerar los archivos (`01-`, `02-`…) mantiene el orden en la carpeta.
- Los bocetos de este documento se regeneran con
  `python3 tools/make_bocetos.py`. Son esquemas de acomodo, no capturas.

### Cómo editarlo

**En GitHub web:** abrir el repo, entrar a este `README.md`, pulsar el
lápiz ✏️, escribir, revisar con **Preview** y guardar con un mensaje
corto. Para un boceto nuevo: carpeta `bocetos/` →
**Add file → Upload files**.

**En VS Code:** editar el archivo y pulsar `Ctrl+Shift+V` para la vista
previa; las imágenes de `bocetos/` se ven ahí mismo. Guardar y subir
con *commit* + *push*.

> Regla de la casa: si una decisión cambia el acomodo, se actualiza
> también el boceto. Texto y dibujo cuentan lo mismo.

---

## 1. Nombre

- **Nombre de la app:** Estanterink
- **Repo/paquete:** `OwariDev/Estanterink`, `estanterink.xtapp`
- **app_id:** `estanterink`
- **Versión:** v1.3.0, candidata a primera estable
- **Autor en GitHub:** OwariDev / Owari
- **Familia:** Dropboxink, Buscaminasink, Timbirichink, Damas y Ajedrez

## 2. Idea en una frase

«Estantería tipo KOReader para la X4 Pro: libro actual con portada y
progreso, biblioteca completa en repisas y lanzador de apps, con
opción de quedar como pantalla de inicio del lector.»

## 3. Público y plataforma

- **Para quién:** quien usa el firmware stock Licorice y quiere una
  portada más rica que la del sistema, sin cambiar de firmware.
- **Idiomas:** ES / EN, bilingüe completo.
- **Dispositivo:** XTEINK X4 Pro, firmware stock Licorice, vertical.
- **API mínima:** 2.34 (permisos `reader`, `apps`, `folders`,
  `"home": true`). Probada en el lector de Owari: **API 2.47**.
- **Red:** ninguna. Sin permiso `net`; todo es local.

### Lo que la sonda comprobó en hardware (2026-12-30)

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

> Nota: aunque las carpetas responden, la vista **Archivos se quitó**:
> en hardware salía vacía por los límites de la API (la app no ve la
> microSD libremente). Tampoco hay botón **Salir**: no servía.

## 4. Pantallas

### Cabecera y navegación (todas las pantallas)

- **Sin marcos:** ni marco exterior ni marcos que limiten las
  secciones. El contenido ocupa bien el espacio, con márgenes
  mínimos seguros.
- **Izquierda:** hora, fecha y batería con %.
  En **Inicio el reloj va grande**, protagonista y fácil de ver,
  ocupando bien su espacio.
- **Centro:** el **símbolo grande de la sección** donde estás, en
  lugar de un texto chiquito: logo de la app en Inicio, repisa en
  Biblioteca, cuadrícula en Apps y engrane en Ajustes.
  En ningún lado dice el nombre de la app, para no saturar.
- **Derecha:** engrane grande de Ajustes, solo icono, sin texto.
  En Ajustes no se duplica: el engrane central ya es el símbolo.
  No hay botón de casa arriba.
- **Barra inferior:** siempre **dos botones solo icono, sin texto**,
  los de las otras secciones:

  | Estás en | Barra inferior |
  |---|---|
  | Inicio | Biblioteca · Apps |
  | Biblioteca | Apps · Inicio |
  | Apps | Biblioteca · Inicio |
  | Ajustes | Apps · Inicio |

### 4.1 Inicio (escritorio)

![Boceto de Inicio v1.3.0: reloj grande, logo, seguir leyendo, repisa y dos botones](bocetos/01-inicio.png)

1. **Seguir leyendo:** libro actual grande, portada, título, autor,
   barra de progreso, % y **Continuar**. Un toque abre donde iba.
2. **Biblioteca:** repisa de 3 libros completos, con título y
   %/estado **dentro de la portada**; la repisa queda limpia justo
   bajo los libros, sin texto entre libro y repisa y sin cortarlos.
   «Ver todo ›» lleva a Biblioteca.
3. **Apps recientes:** máximo 4, icono + nombre principal.
4. **Barra inferior:** Biblioteca · Apps. Sin Salir ni Archivos.

### 4.2 Biblioteca

![Boceto de Biblioteca v1.3.0: filtros, búsqueda, dos repisas y paginador](bocetos/02-biblioteca.png)

1. **Filtrar por** Estado / Fecha / Tipo / Autor; el valor rota al tocar.
2. **Buscar por título** con el teclado del sistema.
3. **Orden** desplegable, por defecto **Reciente**
   (también Título, Autor, Progreso, Fecha).
4. **Cuadrícula** de portadas 3 por fila en dos repisas, o **lista**.
   La etiqueta de cada repisa va **arriba** de sus libros, en
   especial la de la segunda, para que no se vea rara.
   Título y %/estado dentro de la portada.
5. **Paginador** bien abajo, solo flechas y sin texto
   «Anterior/Siguiente»: `‹  Página X de Y  ›`.
   Si hay **más de 2 páginas** aparecen `«` y `»` para ir a la
   primera o a la última según corresponda. Tocar
   **«Página X de Y»** permite moverse a la página que se
   seleccione, solo si esa página existe.
6. **Toque largo en un libro:** Información, Borrar caché
   (con confirmación) y Borrar libro solo si la API expone
   borrado seguro, también con confirmación.

### 4.3 Apps

![Boceto de Apps v1.3.0: fijadas y recientes minimizables sobre repisa, y todas](bocetos/03-apps.png)

1. **Fijadas:** máximo 2, sobre su repisa. Toque largo en una app
   para fijarla o quitarla. Los avisos (ej. «mantén presionada la
   app») llevan **fondo blanco sólido** para leerse bien.
2. **Recientes:** máximo 4, sobre su repisa.
3. **Fijadas y Recientes se minimizan y amplían** tocando su título
   o la flecha `^`/`v`. Al minimizar, **Todas** ocupa el espacio
   liberado; minimizando ambas queda solo Todas. El estado se guarda.
4. **Todas:** empieza después de la repisa de Recientes, sin
   sobreponerse a ella, en cuadrícula paginada.
5. **Nombres solo principales:** sin el subtítulo tras «/»
   (nada de «/Dots and…»).

### 4.4 Ajustes e inicio predefinido

![Boceto de Ajustes v1.3.0: idioma, tema, reloj y ponerse/quitarse de inicio](bocetos/04-ajustes-inicio.png)

1. **Idioma:** ES | EN.
2. **Tema:** Auto · Claro · Oscuro · Sistema.
3. **Reloj:** 12 horas | 24 horas.
4. **Ponerme como pantalla de inicio:** acción principal, con aviso
   antes de confirmar: abrirá al encender, tras el bloqueo y al
   salir del lector y de otras apps. Confirmar / Cancelar.
5. **Quitarme de inicio:** siempre visible, nunca en un menú oculto.
6. Actualizar datos, ayuda y acerca de con la versión.

### 4.5 Estados vacíos y de error

- Sin libro actual: la zona invita a elegir uno en Biblioteca.
- Biblioteca vacía: mensaje claro, sin pantalla en blanco.
- Una sección que falle no tumba la pantalla: se omite o se marca,
  el resto sigue funcionando.
- Libro sin portada: lomo dibujado con el título.

## 5. Flujo principal

1. Al abrir (o al encender, si es inicio): libro actual y repisa.
   Arranque rápido desde caché pequeña; datos vivos tras el
   primer frame, por secciones protegidas.
2. Toque en libro actual o de la repisa → se abre en el lector.
3. Al volver del lector, el progreso se refresca. Instalar una
   versión nueva encima y volver a Inicio ya entra la nueva.
4. Biblioteca → filtrar/buscar/ordenar → toque en portada → abre.
5. Apps → toque en icono → abre; toque largo → fijar/quitar.
6. Ponerse de inicio solo con confirmación; quitarse siempre
   a un toque visible.
7. **Nada avanza solo:** cada paso importante lo confirma Owari.

## 6. Controles

- **Toque:** portadas, iconos y barra inferior. Los botones de
  navegación y de arriba van **solo con icono grande, sin texto**,
  proporcionales y fáciles de ver, para no ensuciar la interfaz.
- **Toque largo:** opciones de libro y de app.
- **Botones físicos de página:** en Biblioteca y Apps.
- **Paginador:** flechas sin texto, `«`/`»` con más de 2 páginas
  y selector al tocar «Página X de Y» (solo páginas existentes).
- **Back:** en inicio abre funciones del sistema; Back largo va a
  la estantería del sistema (comportamiento del host).
- **Refresco parcial** al tocar; completo solo si hace falta.

## 7. Estética e identidad

- **Logo:** libros verticales de distinto alto, ancho y gris sobre
  base oscura tipo repisa, con el último **inclinado apoyado contra
  el libro anterior**, no hacia la nada. Jugando con grises,
  tamaños y posiciones, como el boceto de Owari.
  Todo dibujado con código, sin imágenes salvo portadas e iconos
  que entrega el sistema y el icono de la app.
- **Símbolo por sección** en la cabecera (ver §4) y mismo estilo
  en todas las pantallas. **Sin marcos** de sección ni exterior.
- **Repisa** limpia bajo cada fila de libros o apps; títulos y
  % dentro de la portada; etiqueta de la segunda repisa arriba.
- **Tema:** Auto / Claro / Oscuro / Sistema, siguiendo el lector.
- **Texto:** medir y ajustar para que ningún título se corte feo;
  truncar con «…» solo como último recurso. Avisos con fondo
  blanco sólido.

## 8. Símbolos

Cada símbolo significa algo; los de navegación van sin texto.

| Símbolo | Significado |
|---|---|
| Logo de libros | Inicio |
| Repisa con lomos | Biblioteca |
| 4 cuadrados, el superior derecho girado 45°, más gris y con trama de puntos, cada uno con gris distinto | Apps |
| Engrane | Ajustes |
| ⌂ Casa | Inicio (en la barra inferior) |
| `‹` `›` | Página anterior / siguiente |
| `«` `»` | Primera / última página (más de 2 páginas) |
| `^` / `v` | Minimizar / ampliar repisa de Apps |
| ✓ | Terminado |
| ? | Ayuda |

## 9. Vistas con nombre

Nombres, no números.

| Vista | Qué muestra |
|---|---|
| Inicio | Reloj grande, seguir leyendo, repisa, apps recientes |
| Biblioteca | Todos los libros, filtro, búsqueda, orden, repisas |
| Apps | Fijadas y recientes minimizables, y todas |
| Ajustes | Idioma, tema, reloj, inicio predefinido |

Sin vista de Archivos ni botón Salir (ver nota en §3).

## 10. Datos que se guardan

- **Ajustes locales:** idioma, tema, reloj, filtro, orden, vista,
  apps fijadas y estado minimizado de las repisas de Apps.
- **Caché pequeña** en la carpeta de la app para arrancar rápido;
  portadas/iconos por página, máximo ~8 imágenes por pantalla.
- **Sin claves ni cuentas:** la app no pide credenciales.
- **Al actualizar:** instalar encima conserva ajustes, fijadas,
  caché y estado de inicio, siempre. Nunca se pone de inicio sola.
- **Privacidad:** nada sale del lector; sin red, sin telemetría.

## 11. Errores y casos borde

- **Firmware menor que API 2.34:** el paquete ni instala; el README
  lo dice claro antes de descargar.
- **Dos fallos antes del primer frame** siendo inicio: el host
  revierte a la página anterior. Por eso cada sección va protegida
  (`pcall`) y el primer frame es simple y rápido.
- **Instalar encima con la app activa:** al volver a Inicio ya
  corre la versión nueva, sin crashear.
- **Portada corrupta / sin portada:** lomo dibujado de respaldo.
- **Muchos libros o apps:** paginar; nunca cargar todo de golpe.
- **Iconos lentos** (~230 ms): por página, máximo 8 imágenes.
- **Coordenadas enteras** y primitivas por frame bajo control:
  lecciones de hardware de las apps anteriores.

## 12. Criterios de terminado — v1.3.0

- [x] Símbolo grande por sección, sin texto chiquito ni nombre
- [x] Barra inferior siempre con dos botones solo icono
- [x] Sin Archivos ni Salir; sin marcos de sección ni exterior
- [x] Reloj grande en Inicio, fácil de ver
- [x] Apps: fijadas/recientes minimizables, Todas sin sobreponerse,
      avisos con fondo blanco, nombres sin subtítulo
- [x] Paginador solo flechas, `«`/`»` y selector de página
- [x] Se instala encima sin perder ajustes ni estado de inicio
- [x] Bilingüe ES/EN sin textos cortados
- [ ] **Luz verde de Owari en hardware** para declararla estable
      y subirla a Git

## 13. Pruebas en hardware

1. Instalar encima y abrir: libro actual real, reloj grande.
2. Abrir un libro y volver: progreso actualizado.
3. Biblioteca: filtros, búsqueda, orden, cuadrícula/lista,
   paginador con `«`/`»` y selector de página.
4. Apps: fijar/quitar, minimizar/ampliar Fijadas y Recientes,
   abrir cada app y volver.
5. Ponerse de inicio, bloquear/desbloquear y reiniciar.
6. Quitarse de inicio y confirmar la vuelta al sistema.
7. Tema claro y oscuro en las cuatro pantallas.

- **Solo en emulador:** decirlo claro en cada entrega
  (v1.3.0: 68 checks en inkemu, 0 fallos).
- **Veredicto de Owari:** pendiente para la v1.3.0.

## 14. Publicación GitHub / tienda

- **Repo:** `OwariDev/Estanterink`. A Git solo se sube tras la
  luz verde de Owari en hardware; público cuando Owari diga.
- **README bilingüe** con capturas simuladas como los juegos.
- **Topic:** `licorice-ink-app`.
- **Social preview:** imagen 1280×640, para que se vea al buscarla.
- **Release:** versión, asset `estanterink.xtapp`, notas de instalación.
- **Tienda Xteink:** ficha, icono 512 y capturas.
- **Diferencia frente a Reading Home** (comunidad): estantería de
  verdad con biblioteca completa, todas las apps y bilingüe ES/EN.

## 15. Fuera de alcance de esta versión

- Descargar libros (eso es Dropboxink y OPDS del sistema).
- Editar metadatos, colecciones en la nube o sincronizar progreso
  (eso es KOReader Sync).
- Vista de Archivos (la API no deja ver la microSD libremente).
- **Siguiente versión:** más ajustes y personalizable, tras la
  luz verde de la v1.3.0 estable.
