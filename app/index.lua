-- Estanterink v1.3.0 (XTEINK X4 Pro, 480x800, API 2.34+)
-- Bookshelf tipo KOReader bilingue ES/EN, todo dibujado con
-- codigo salvo portadas/iconos reales del lector. Sonda de
-- hardware 2026-12-30: API 2.47, en progreso 10, biblioteca
-- 12, libro actual 1%, portada/apps/recientes/inicio si.
-- Arranque rapido: primera pantalla desde cache pequena en
-- ctx.storage; datos vivos e imagenes llegan despues del
-- primer frame con ctx:after, por secciones protegidas
-- (pcall) para que un fallo no tumbe la pantalla de inicio.
-- Imagenes runtime: maximo 8 por pagina, se liberan al
-- cambiar de pantalla/pagina. Botones sin borde, refresco
-- parcial con ctx:invalidate y completo diferido ocasional.
local W,H=480,800
local lang="es"
local screen="home" -- home|library|apps|settings|confirm|menu|info|sortmenu
local clock_format="12"
local pins={} -- ids de apps fijadas, maximo 2
local apps_pinned_collapsed=false
local apps_recent_collapsed=false
local lib_view_mode="grid" -- grid|list
local lib_search=""
local filter_kind="state" -- state|date|type|author
local filter_value="all"
local menu_book,menu_app,info_book=nil,nil,nil
local long_suppress=nil
local confirm_kind=nil -- set_home|clear_home
local page_pick=nil -- {kind,total,current}
local status=""
local partial_count=0
local generation=0
local mock=nil
function __estanterink_mock(m) mock=m end

local EN={
 ["Seguir leyendo"]="Continue reading",
 ["En curso"]="In progress",
 ["Biblioteca"]="Library",
 ["Apps recientes"]="Recent apps",
 ["Todas las apps"]="All apps",
 ["Ajustes"]="Settings",
 ["Inicio"]="Home",
 ["Sin libro actual"]="No current book",
 ["Abre un libro y vuelve"]="Open a book and come back",
 ["Sin libros en curso"]="No books in progress",
 ["Sin libros"]="No books",
 ["Sin apps"]="No apps",
 ["Autor desconocido"]="Unknown author",
 ["Terminado"]="Finished",
 ["Sin empezar"]="Not started",
 ["Todos"]="All",
 ["Terminados"]="Finished",
 ["Recientes"]="Recent",["Reciente"]="Recent",
 ["Titulo"]="Title",
 ["Orden"]="Sort",
 ["Filtro"]="Filter",
 ["Anterior"]="Previous",
 ["Siguiente"]="Next",
 ["Ver todo"]="See all",
 ["Idioma"]="Language",
 ["Tema"]="Theme",
 ["Auto"]="Auto",["Claro"]="Light",["Oscuro"]="Dark",
 ["Sistema"]="System",
 ["Ponerme de inicio"]="Set as home",
 ["Quitar inicio"]="Clear home",
 ["Soy la pantalla de inicio"]="I am the home screen",
 ["No soy inicio todavia"]="Not home yet",
 ["Actualizar datos"]="Refresh data",
 ["Acerca de"]="About",
 ["Cancelar"]="Cancel",
 ["Sí, ponerme de inicio"]="Yes, set as home",
 ["Sí, quitar inicio"]="Yes, clear home",
 ["Abrirá al encender y al volver"]="Opens on wake and on return",
 ["del lector y de otras apps."]="from the reader and other apps.",
 ["Podrás quitarlo en Ajustes,"]="You can clear it in Settings,",
 ["siempre visible."]="always visible.",
 ["Volvera la pantalla del sistema."]="The system home will return.",
 ["Seguirá instalada."]="It stays installed.",
 ["No pude abrirlo"]="Could not open it",
 ["Ya soy tu inicio"]="I am your home now",
 ["Inicio quitado"]="Home cleared",
 ["No pude cambiar el inicio"]="Could not change home",
 ["Datos actualizados"]="Data refreshed",
 ["Cargando portadas"]="Loading covers",
 ["página"]="page",["de"]="of",
 ["Fijadas"]="Pinned",["Fijar otra"]="Pin another",
 ["Máximo 2"]="Maximum 2",["Máximo 4"]="Maximum 4",
 ["Todas"]="All",["Reloj"]="Clock",
 ["12 horas"]="12-hour",["24 horas"]="24-hour",
 ["Buscar por título"]="Search by title",
 ["Estado"]="Status",["Fecha"]="Date",["Tipo"]="Type",
 ["Autor"]="Author",["Filtro"]="Filter",
 ["Este mes"]="This month",["Este año"]="This year",
 ["Antes"]="Earlier",["Cuadrícula"]="Grid",["Lista"]="List",
 ["También en tu biblioteca"]="Also in your library",
 ["Continuar"]="Continue",["leído"]="read",
 ["Información"]="Information",["Borrar caché"]="Clear cache",
["Borrar libro"]="Delete book",
 ["Abrir"]="Open",["Fijar"]="Pin",["Quitar fijada"]="Unpin",
 ["¿Borrar la caché?"]="Clear the cache?",
 ["Se volverán a cargar los datos."]="Data will be loaded again.",
 ["Sí, borrar caché"]="Yes, clear cache",
 ["¿Borrar este libro?"]="Delete this book?",
 ["No se puede deshacer."]="This cannot be undone.",
 ["Sí, borrar libro"]="Yes, delete book",
 ["Caché borrada"]="Cache cleared",
 ["Libro borrado"]="Book deleted",
 ["No pude borrarlo"]="Could not delete it",
 ["App fijada"]="App pinned",["Fijada quitada"]="Pin removed",
 ["Ya hay 2 fijadas"]="Already 2 pinned",
 ["Progreso"]="Progress",["Formato"]="Format",
 ["Última lectura"]="Last read",["Carpeta"]="Folder",
 ["Versión"]="Version",["Volver"]="Back",
 ["Mantén presionada una app para fijarla"]="Long-press an app to pin it",
 ["Quitar búsqueda"]="Clear search",
 ["Ir a la página"]="Go to page",
 ["Escribir número"]="Type a number",
 ["Página no existe"]="That page does not exist",
}
local function tr(t) return lang=="en" and (EN[t] or t) or t end

-- Tema claro/oscuro: patron Buscaminas/Dropboxink. El host
-- ya invierte en oscuro del sistema; PAPER/INK se ajustan
-- para que el resultado sea el tema pedido.
local dark,theme_setting,system_dark=false,"auto",nil
local PAPER,INK=0,15
local GRAY_L,GRAY_M,GRAY_D=4,8,11
local function detect_system_dark(ctx)
 local probes={
  function() return ctx.device:display().dark end,
  function() return ctx.screen and ctx.screen.dark end,
  function() return ctx.display and ctx.display.dark end}
 for _,p in ipairs(probes) do
  local ok,v=pcall(p)
  if ok and v~=nil then return v and true or false end
 end
 return nil
end
local function apply_theme(ctx)
 local saved=ctx.state and ctx.state.theme
 if saved=="auto" or saved=="light" or saved=="dark"
    or saved=="sys" then theme_setting=saved
 else theme_setting="auto" end
 system_dark=detect_system_dark(ctx)
 local want,sys
 if theme_setting=="dark" then want,sys=true,system_dark or false
 elseif theme_setting=="light" then want,sys=false,system_dark or false
 elseif theme_setting=="sys" then want,sys=true,true
 else sys=system_dark or false want=sys end
 dark=want~=sys
 if dark then PAPER,INK=15,0 GRAY_L,GRAY_M,GRAY_D=11,7,4
 else PAPER,INK=0,15 GRAY_L,GRAY_M,GRAY_D=4,8,11 end
end
local function theme_label()
 if theme_setting=="light" then return tr("Claro") end
 if theme_setting=="dark" then return tr("Oscuro") end
 if theme_setting=="sys" then return tr("Sistema") end
 return tr("Auto")
end

local function refresh(ctx)
 partial_count=partial_count+1
 if partial_count>=8 then
  partial_count=0
  pcall(function() ctx:defer_full_refresh(0) end)
 end
 pcall(function() ctx:invalidate() end)
end
local function save_state(ctx)
 if ctx.save_state then pcall(function() ctx:save_state() end) end
end
local function try(fn)
 local ok,v=pcall(fn)
 if ok then return v end
 return nil
end
local function clean(v,n)
 local s=tostring(v or ""):gsub("[%z\1-\31]"," ")
 s=s:gsub("%s+"," "):gsub("^ ",""):gsub(" $","")
 if n and #s>n then s=s:sub(1,n) end
 return s
end
local function clamp_pct(v)
 local n=tonumber(v)
 if not n then return nil end
 -- percent del lector ya viene en 0..100 (sonda: 1 %)
 if n<0 then n=0 end
 if n>100 then n=100 end
 return math.floor(n+0.5)
end

-- Datos normalizados (campos defensivos: la sonda confirma
-- funciones, no cada nombre de campo en todas las versiones)
local data={current=nil,progress={},library={},apps={},
 recent={},is_home=false,api="",loaded=false}
local pages={progress=1,library=1,apps=1}
local lib_filter="all" -- all|progress|finished|unread
local lib_sort="recent" -- recent|title
local apps_mode="recent" -- recent|all
local page_slice,library_view,reload_page -- adelante
local images={} -- clave -> imagen runtime (max 8)
local image_count=0
local hits={}

local function norm_book(b)
 if type(b)~="table" then return nil end
 local id=b.id or b.book_id or b.path or b.file
 if id==nil then return nil end
 local title=clean(b.title or b.name or b.file or b.path,90)
 if title=="" then title="Libro" end
 title=title:gsub("%.[%w]+$","")
 return {id=id,title=title,
  author=clean(b.author or b.creator,60),
  percent=clamp_pct(b.percent or b.progress or b.pct),
  page=tonumber(b.page or b.current_page),
  total=tonumber(b.total_pages or b.pages or b.page_count),
  finished=b.finished==true,
  last=clean(b.last_date or b.last_read or b.updated,20),
  format=clean(b.format or b.type or
   tostring(b.path or b.file or ""):match("%.([%w]+)$"),12),
  path=clean(b.path or b.file,120),
  folder=clean(b.folder or b.dir or b.directory,80),
  added=clean(b.added or b.added_date or b.created,20)}
end
local function primary_app_name(v)
 local name=clean(v,60)
 name=name:gsub("%s*/.*$",""):gsub("%s*|.*$","")
 return clean(name,60)
end
local function norm_app(a)
 if type(a)~="table" then return nil end
 local id=a.id or a.app_id
 if id==nil then return nil end
 return {id=id,name=primary_app_name(a.name or a.title or a.display_name or id),
  home=a.home==true,outdated=a.outdated==true}
end
local function book_key(b) return "book:"..tostring(b and b.id) end
local function app_key(a) return "app:"..tostring(a and a.id) end

-- Cache pequena: metadatos, nunca imagenes. Tope de libros
-- y apps para que el arranque de inicio sea rapido.
local CACHE_BOOKS,CACHE_APPS=40,24
local function esc(s) return clean(s):gsub("\t"," "):gsub("\n"," ") end
local function book_line(tag,b)
 return table.concat({tag,esc(b.id),esc(b.title),esc(b.author),
  tostring(b.percent or ""),tostring(b.page or ""),
  tostring(b.total or ""),b.finished and "1" or "0",
  esc(b.last),esc(b.format),esc(b.path),esc(b.folder),
  esc(b.added)},"	")
end
local function save_cache(ctx)
 if mock then return end
 local lines={"estanterink-cache-1"}
 if data.current then lines[#lines+1]=book_line("C",data.current) end
 for i,b in ipairs(data.progress) do
  if i>CACHE_BOOKS then break end
  lines[#lines+1]=book_line("P",b) end
 for i,b in ipairs(data.library) do
  if i>CACHE_BOOKS then break end
  lines[#lines+1]=book_line("L",b) end
 for i,a in ipairs(data.apps) do
  if i>CACHE_APPS then break end
  lines[#lines+1]=table.concat({"A",esc(a.id),esc(a.name)},"\t") end
 for i,a in ipairs(data.recent) do
  if i>8 then break end
  lines[#lines+1]=table.concat({"R",esc(a.id),esc(a.name)},"\t") end
 lines[#lines+1]="H\t"..(data.is_home and "1" or "0")
 pcall(function() ctx.storage:write("cache.txt",
  table.concat(lines,"\n")) end)
end
local function parse_book(f)
 return {id=f[2],title=f[3] or "Libro",author=f[4] or "",
  percent=tonumber(f[5]),page=tonumber(f[6]),
  total=tonumber(f[7]),finished=f[8]=="1",
  last=f[9] or "",format=f[10] or "",path=f[11] or "",
  folder=f[12] or "",added=f[13] or ""}
end
local function load_cache(ctx)
 local txt=try(function() return ctx.storage:read("cache.txt") end)
 if type(txt)~="string" then return end
 for line in txt:gmatch("[^\n]+") do
  local f={}
  for part in (line.."\t"):gmatch("([^\t]*)\t") do f[#f+1]=part end
  if f[1]=="C" then data.current=parse_book(f)
  elseif f[1]=="P" then data.progress[#data.progress+1]=parse_book(f)
  elseif f[1]=="L" then data.library[#data.library+1]=parse_book(f)
  elseif f[1]=="A" and f[2] then
   data.apps[#data.apps+1]={id=f[2],name=primary_app_name(f[3] or f[2])}
  elseif f[1]=="R" and f[2] then
   data.recent[#data.recent+1]={id=f[2],name=primary_app_name(f[3] or f[2])}
  elseif f[1]=="H" then data.is_home=f[2]=="1" end
 end
end

local function reader(ctx) return (mock and mock.reader) or ctx.reader end
local function apps_api(ctx) return (mock and mock.apps) or ctx.apps end
local function system_api(ctx) return (mock and mock.system) or ctx.system end
local function fmt_api(v)
 if type(v)=="table" then
  if v.major then return tostring(v.major).."."..tostring(v.minor or 0) end
  if v[1] then return tostring(v[1]).."."..tostring(v[2] or 0) end
 end
 return v==nil and "" or tostring(v)
end

-- Carga viva por secciones protegidas: si una falla, las
-- demas siguen y la cache cubre lo que falte.
local function load_live(ctx)
 pcall(function() ctx.budget:extend() end)
 data.api=fmt_api((mock and mock.api) or ctx.api)
 local R,A,S=reader(ctx),apps_api(ctx),system_api(ctx)
 local cur=try(function() return R:current() end)
 if cur~=nil then data.current=norm_book(cur) end
 local prog=try(function() return R:books() end)
 if type(prog)=="table" then
  local out={}
  for _,b in ipairs(prog) do
   local nb=norm_book(b) if nb then out[#out+1]=nb end end
  data.progress=out
 end
 local all=try(function() return R:all_books() end)
 if type(all)=="table" then
  local by_id={}
  for _,b in ipairs(data.progress) do by_id[tostring(b.id)]=b end
  if data.current then by_id[tostring(data.current.id)]=data.current end
  local out={}
  for _,b in ipairs(all) do
   local nb=norm_book(b)
   if nb then
    local p=by_id[tostring(nb.id)]
    if p then
     nb.percent=nb.percent or p.percent
     nb.author=nb.author~="" and nb.author or p.author
     nb.page=nb.page or p.page nb.total=nb.total or p.total
    end
    out[#out+1]=nb
   end
  end
  data.library=out
 end
 local list=try(function() return A:list() end)
 if type(list)=="table" then
  local out={}
  for _,a in ipairs(list) do
   local na=norm_app(a)
   if na and not na.outdated and tostring(na.id)~="estanterink"
      and na.name~="Estanterink" then out[#out+1]=na end
  end
  data.apps=out
 end
 local recent_ids=try(function() return A:recent(8) end)
 if type(recent_ids)=="table" then
  local by_id={}
  for _,a in ipairs(data.apps) do by_id[tostring(a.id)]=a end
  local out={}
  for _,item in ipairs(recent_ids) do
   local a=nil
   if type(item)=="table" then a=norm_app(item)
   else a=by_id[tostring(item)] end
   if a and tostring(a.id)~="estanterink" and a.name~="Estanterink"
      and #out<8 then out[#out+1]=a end
  end
  if #out>0 then data.recent=out end
 end
 local ih=try(function() return S:is_home() end)
 if ih~=nil then data.is_home=ih==true end
 local t=try(function()
  return (mock and mock.clock) or ctx.clock:now() end)
 if type(t)=="table" and t.year then
  data.today=string.format("%04d-%02d-%02d",
   t.year,t.month or 1,t.day or 1) end
 data.loaded=true
 save_cache(ctx)
end

-- Imagenes de la pagina visible, maximo 8, liberadas al
-- cambiar. Se cargan tras el primer frame (ctx:after).
local function release_images()
 for _,img in pairs(images) do
  if img then pcall(function() img:release() end) end
 end
 images={} image_count=0
end
local function shelf_books()
 local out={}
 for _,b in ipairs(data.progress) do
  if #out>=3 then break end
  if not data.current or tostring(b.id)~=tostring(data.current.id)
     then out[#out+1]=b end
 end
 if #out<3 then
  for _,b in ipairs(data.library) do
   if #out>=3 then break end
   local seen=data.current and tostring(b.id)==tostring(data.current.id)
   for _,o in ipairs(out) do
    if tostring(o.id)==tostring(b.id) then seen=true end end
   if not seen then out[#out+1]=b end
  end
 end
 return out
end
local function visible_books()
 if screen=="home" then
  local out={}
  if data.current then out[#out+1]=data.current end
  for _,b in ipairs(shelf_books()) do out[#out+1]=b end
  return out
 elseif screen=="library" then
  return page_slice(library_view(),pages.library,6)
 end
 return {}
end
local function pinned_apps()
 local out={}
 local by_id={}
 for _,a in ipairs(data.apps) do by_id[tostring(a.id)]=a end
 for _,id in ipairs(pins) do
  local a=by_id[tostring(id)]
  if a and #out<2 then out[#out+1]=a end
 end
 return out
end
local function recent_apps()
 local src=#data.recent>0 and data.recent or data.apps
 local out={}
 for i,a in ipairs(src) do if i>4 then break end out[#out+1]=a end
 return out
end
local function apps_per_page()
 local n=(apps_pinned_collapsed and 0 or 1)
  +(apps_recent_collapsed and 0 or 1)
 if n==2 then return 4 elseif n==1 then return 8 end
 return 12
end
local function visible_apps()
 if screen=="home" then return recent_apps()
 elseif screen=="apps" then
  local out={}
  if not apps_pinned_collapsed then
   for _,a in ipairs(pinned_apps()) do out[#out+1]=a end
  end
  if not apps_recent_collapsed then
   for _,a in ipairs(recent_apps()) do out[#out+1]=a end
  end
  for _,a in ipairs(page_slice(data.apps,pages.apps,
    apps_per_page())) do
   if #out>=8 then break end
   out[#out+1]=a
  end
  return out
 end
 return {}
end
local function load_images(ctx)
 release_images()
 pcall(function() ctx.budget:extend() end)
 local R,A=reader(ctx),apps_api(ctx)
 for _,b in ipairs(visible_books()) do
  if image_count>=8 then break end
  if not images[book_key(b)] then
   local img=try(function() return R:cover(b.id) end)
   if img then images[book_key(b)]=img
    image_count=image_count+1 end
  end
 end
 for _,a in ipairs(visible_apps()) do
  if image_count>=8 then break end
  if not images[app_key(a)] then
   local img=try(function() return A:icon(a.id) end)
   if img then images[app_key(a)]=img
    image_count=image_count+1 end
  end
 end
end
local function schedule(ctx,fn)
 local gen=generation
 local function run(c)
  if gen~=generation then return end
  fn(c or ctx)
 end
 local ok,t=pcall(function() return ctx:after(1,run) end)
 if not (ok and t) then run(ctx) end
end
local function refresh_data(ctx,announce)
 generation=generation+1
 schedule(ctx,function(c)
  load_live(c)
  load_images(c)
  if announce then status="Datos actualizados" end
  refresh(c)
 end)
end
local function goto_screen(ctx,next_screen)
 screen=next_screen
 generation=generation+1
 release_images()
 status=""
 schedule(ctx,function(c) load_images(c) refresh(c) end)
 refresh(ctx)
end

-- Vistas con nombre (filtro/orden/modo), nunca numeros
function page_slice(list,page,per)
 local out={}
 local first=(page-1)*per+1
 for i=first,math.min(#list,first+per-1) do out[#out+1]=list[i] end
 return out
end
local function page_count(n,per) return math.max(1,(n+per-1)//per) end
local function fold(s)
 s=clean(s):lower()
 s=s:gsub("á","a"):gsub("é","e"):gsub("í","i"):gsub("ó","o")
    :gsub("ú","u"):gsub("ñ","n"):gsub("ü","u")
 return s
end
local function book_date(b)
 return (b.added~="" and b.added) or b.last or ""
end
function library_view()
 local out={}
 for _,b in ipairs(data.library) do
  local pct=b.percent or 0
  local keep=true
  if filter_kind=="state" then
   keep=filter_value=="all"
    or (filter_value=="progress" and pct>0 and pct<100 and not b.finished)
    or (filter_value=="finished" and (b.finished or pct>=100))
    or (filter_value=="unread" and pct<=0 and not b.finished)
  elseif filter_kind=="type" then
   keep=filter_value=="all"
    or fold(b.format or "")==fold(filter_value)
  elseif filter_kind=="author" then
   keep=filter_value=="all" or b.author==filter_value
  elseif filter_kind=="date" and filter_value~="all" then
   local d=book_date(b)
   local ym=(data.today or ""):sub(1,7)
   local y=(data.today or ""):sub(1,4)
   if filter_value=="month" then keep=d:sub(1,7)==ym
   elseif filter_value=="year" then keep=d:sub(1,4)==y
   elseif filter_value=="before" then keep=d~="" and d:sub(1,4)<y
   end
  end
  if keep and lib_search~=""
     and not fold(b.title):find(fold(lib_search),1,true) then
   keep=false
  end
  if keep then out[#out+1]=b end
 end
 table.sort(out,function(a,b)
  if lib_sort=="title" then return fold(a.title)<fold(b.title)
  elseif lib_sort=="author" then
   if fold(a.author)~=fold(b.author) then
    return fold(a.author)<fold(b.author) end
   return fold(a.title)<fold(b.title)
  elseif lib_sort=="progress" then
   return (a.percent or 0)>(b.percent or 0)
  end
  local da,db=book_date(a),book_date(b)
  if da~=db then return da>db end
  if (a.last or "")~=(b.last or "") then
   return (a.last or "")>(b.last or "") end
  return fold(a.title)<fold(b.title)
 end)
 return out
end
local function filter_values()
 if filter_kind=="state" then
  return {"all","progress","finished","unread"}
 elseif filter_kind=="date" then
  return {"all","month","year","before"}
 end
 local seen,out={all=true},{"all"}
 for _,b in ipairs(data.library) do
  local v=filter_kind=="type" and fold(b.format or "") or b.author
  if v and v~="" and not seen[v] then
   seen[v]=true out[#out+1]=v end
 end
 return out
end
local function filter_value_label()
 if filter_value=="all" then return tr("Todos") end
 if filter_value=="progress" then return tr("En curso") end
 if filter_value=="finished" then return tr("Terminados") end
 if filter_value=="unread" then return tr("Sin empezar") end
 if filter_value=="month" then return tr("Este mes") end
 if filter_value=="year" then return tr("Este año") end
 if filter_value=="before" then return tr("Antes") end
 if filter_kind=="type" then return filter_value:upper() end
 return filter_value
end
local function filter_label() return filter_value_label() end
local function sort_label()
 if lib_sort=="title" then return tr("Titulo") end
 if lib_sort=="author" then return tr("Autor") end
 if lib_sort=="progress" then return tr("Progreso") end
 if lib_sort=="date" then return tr("Fecha") end
 return tr("Reciente")
end

-- Texto que cabe (fuente real mas ancha que la del emulador)
local FONT_ORDER={"large","medium","small"}
local function text_width(font,t)
 if font and font.measure then
  local ok,w=pcall(function() return font:measure(t) end)
  if ok and type(w)=="number" and w>0 then return w end
 end
 return #t*12
end
local function pick_font(ctx,t,level,max_w)
 local start=level=="large" and 1 or level=="medium" and 2 or 3
 for i=start,3 do
  if text_width(ctx.fonts[FONT_ORDER[i]],t)*1.08<=max_w then
   return FONT_ORDER[i],i-start end
 end
 return "small",3-start
end
local function draw_fit(ctx,g,cx,y,t,level,max_w,bold)
 local name,drop=pick_font(ctx,t,level,max_w)
 local txt=t
 while #txt>4 and text_width(ctx.fonts[name],txt)*1.08>max_w do
  txt=txt:sub(1,#txt-4).."..."
 end
 g:text(cx,y+drop*3,txt,{font=ctx.fonts[name],align="center",
  bold=bold,color=INK})
end
local function draw_left(ctx,g,x,y,t,level,max_w,bold)
 local name,drop=pick_font(ctx,t,level,max_w)
 local txt=t
 while #txt>4 and text_width(ctx.fonts[name],txt)*1.08>max_w do
  txt=txt:sub(1,#txt-4).."..."
 end
 g:text(x,y+drop*3,txt,{font=ctx.fonts[name],align="left",
  bold=bold,color=INK})
end
local function draw_right(ctx,g,x,y,t,level,max_w,bold)
 local name,drop=pick_font(ctx,t,level,max_w)
 g:text(x,y+drop*3,t,{font=ctx.fonts[name],align="right",
  bold=bold,color=INK})
end
-- Titulo en hasta dos lineas por palabras
local function draw_title2(ctx,g,x,y,t,max_w,bold)
 local words={}
 for w in clean(t):gmatch("%S+") do words[#words+1]=w end
 local line1,line2="",""
 for i,w in ipairs(words) do
  local cand=line1=="" and w or line1.." "..w
  if text_width(ctx.fonts.small,cand)*1.08<=max_w or line1=="" then
   line1=cand
  else
   line2=table.concat(words," ",i) break
  end
 end
 draw_left(ctx,g,x,y,line1,"small",max_w,bold)
 if line2~="" then draw_left(ctx,g,x,y+24,line2,"small",max_w,bold) end
end

local function hit(x,y,w,h,fn) hits[#hits+1]={x=x,y=y,w=w,h=h,fn=fn} end
local function pattern(g,x,y,w,h,density)
 if g.pattern then
  pcall(function() g:pattern(x,y,w,h,
   {kind="dot",density=density or 18,color=INK}) end)
 end
end
local function shelf_board(g,x,y,w)
 g:rect(x,y,w,9,{fill=true,color=INK})
 g:rect(x+14,y+9,14,13,{fill=true,color=INK})
 g:rect(x+w-28,y+9,14,13,{fill=true,color=INK})
end
local function progress_bar(g,x,y,w,pct)
 g:rect(x,y,w,12,{line_width=2,color=INK})
 if pct and pct>0 then
  local fw=math.floor((w-4)*math.min(100,pct)/100)
  if fw>0 then g:rect(x+2,y+2,fw,8,{fill=true,color=INK}) end
 end
end
local function initial_of(t)
 local s=clean(t)
 return s:sub(1,1):upper()
end
-- Portada real o lomo dibujado. Con band=true el titulo y
-- el %/estado van DENTRO de la portada, en banda inferior,
-- y la repisa queda limpia justo bajo el libro.
local function pct_label(b)
 if b.finished or (b.percent or 0)>=100 then
  return tr("Terminado") end
 if b.percent then return b.percent.." %" end
 return tr("Sin empezar")
end
local function draw_cover(ctx,g,b,x,y,w,h,band)
 local img=images[book_key(b)]
 g:rect(x,y,w,h,{line_width=3,color=INK})
 if img then
  local iw=tonumber(img.width) or w
  local ih=tonumber(img.height) or h
  local sc=math.min(w/math.max(1,iw),h/math.max(1,ih))
  local dw=math.max(1,math.floor(iw*sc))
  local dh=math.max(1,math.floor(ih*sc))
  pcall(function()
   g:image(img,x+(w-dw)//2,y+(h-dh)//2,{w=dw,h=dh}) end)
 else
  local seed=0
  for i=1,#tostring(b.id) do seed=seed+tostring(b.id):byte(i) end
  local fills={GRAY_L,PAPER,GRAY_M}
  g:rect(x+3,y+3,w-6,h-6,{fill=true,color=fills[seed%3+1]})
  g:line(x+10,y+10,x+10,y+h-10,{line_width=2,color=GRAY_D})
  draw_fit(ctx,g,x+w//2,y+h//3,initial_of(b.title),
   "large",w-16,true)
 end
 if band then
  local bh=72
  g:rect(x+3,y+h-bh,w-6,bh-3,{fill=true,color=PAPER})
  g:line(x+3,y+h-bh,x+w-3,y+h-bh,{line_width=2,color=INK})
  -- titulo en dos lineas centradas dentro de la banda
  local words={}
  for wd in clean(b.title):gmatch("%S+") do words[#words+1]=wd end
  local l1,l2="",""
  for i,wd in ipairs(words) do
   local cand=l1=="" and wd or l1.." "..wd
   if text_width(ctx.fonts.small,cand)*1.08<=w-14 or l1=="" then
    l1=cand
   else l2=table.concat(words," ",i) break end
  end
  if l2=="" then
   draw_fit(ctx,g,x+w//2,y+h-bh+10,l1,"small",w-12,true)
  else
   draw_fit(ctx,g,x+w//2,y+h-bh+2,l1,"small",w-12,true)
   draw_fit(ctx,g,x+w//2,y+h-bh+26,l2,"small",w-12,true)
  end
  draw_fit(ctx,g,x+w//2,y+h-22,pct_label(b),"small",w-12,true)
 end
end
local function draw_app_icon(ctx,g,a,x,y,size)
 local img=images[app_key(a)]
 if img then
  local ok=pcall(function() g:image(img,x,y,{w=size,h=size}) end)
  if ok then return end
 end
 -- medallon dibujado: circulo por segmentos + inicial
 local cx,cy,r=x+size//2,y+size//2,size//2-3
 for ang=0,350,15 do
  local r1=math.rad(ang) local r2=math.rad(ang+12)
  g:line(math.floor(cx+r*math.cos(r1)),math.floor(cy+r*math.sin(r1)),
   math.floor(cx+r*math.cos(r2)),math.floor(cy+r*math.sin(r2)),
   {line_width=3,color=INK})
 end
 draw_fit(ctx,g,cx,cy-16,initial_of(a.name),"medium",size-10,true)
end
local function open_book(ctx,b)
 local S=system_api(ctx)
 local ok,res=pcall(function() return S:open("book",{id=b.id}) end)
 if not ok or res==false then status="No pude abrirlo" refresh(ctx) end
end
local function open_app(ctx,a)
 local S=system_api(ctx)
 local ok,res=pcall(function() return S:open("app",{id=a.id}) end)
 if not ok or res==false then status="No pude abrirlo" refresh(ctx) end
end

-- Simbolos sin borde, grandes y simples. Casa y engrane de
-- la cabecera solo icono, sin texto, proporcionales al logo.
local function icon_home(g,cx,cy,filled,scale)
 local k=scale or 1
 local function X(v) return math.floor(cx+v*k) end
 local function Y(v) return math.floor(cy+v*k) end
 local lw=math.max(4,math.floor(6*k))
 g:line(X(-24),Y(-6),X(0),Y(-26),{line_width=lw,color=INK})
 g:line(X(0),Y(-26),X(24),Y(-6),{line_width=lw,color=INK})
 g:line(X(-17),Y(-12),X(-17),Y(22),{line_width=lw-1,color=INK})
 g:line(X(17),Y(-12),X(17),Y(22),{line_width=lw-1,color=INK})
 g:line(X(-17),Y(22),X(17),Y(22),{line_width=lw-1,color=INK})
 if filled then
  g:rect(X(-7),Y(4),math.floor(14*k),math.floor(18*k),
   {fill=true,color=INK})
 else
  g:rect(X(-7),Y(4),math.floor(14*k),math.floor(18*k),
   {line_width=math.max(3,math.floor(4*k)),color=INK})
 end
end
local function icon_gear(g,cx,cy,scale)
 local k=scale or 1
 for ang=0,315,45 do
  local r1=math.rad(ang)
  g:line(math.floor(cx+15*k*math.cos(r1)),
   math.floor(cy+15*k*math.sin(r1)),
   math.floor(cx+24*k*math.cos(r1)),
   math.floor(cy+24*k*math.sin(r1)),
   {line_width=math.max(6,math.floor(8*k)),color=INK})
 end
 for ang=0,350,15 do
  local r1=math.rad(ang) local r2=math.rad(ang+13)
  g:line(math.floor(cx+16*k*math.cos(r1)),
   math.floor(cy+16*k*math.sin(r1)),
   math.floor(cx+16*k*math.cos(r2)),
   math.floor(cy+16*k*math.sin(r2)),
   {line_width=math.max(4,math.floor(5*k)),color=INK})
 end
 for ang=0,350,20 do
  local r1=math.rad(ang) local r2=math.rad(ang+16)
  g:line(math.floor(cx+7*k*math.cos(r1)),
   math.floor(cy+7*k*math.sin(r1)),
   math.floor(cx+7*k*math.cos(r2)),
   math.floor(cy+7*k*math.sin(r2)),
   {line_width=math.max(3,math.floor(4*k)),color=INK})
 end
end
local function icon_shelf(g,cx,cy,scale)
 local k=scale or 1
 local hs={26,34,22,30}
 for i,h in ipairs(hs) do
  local x=math.floor(cx+(-24+(i-1)*13)*k)
  g:rect(x,math.floor(cy+(12-h)*k),math.floor(10*k),
   math.floor(h*k),{line_width=math.max(3,math.floor(3*k)),color=INK})
 end
 g:rect(math.floor(cx-28*k),math.floor(cy+12*k),
  math.floor(56*k),math.max(4,math.floor(5*k)),
  {fill=true,color=INK})
end
local function icon_grid(g,cx,cy,scale)
 -- 4 cuadrados, cada uno con gris distinto; el superior
 -- derecho va girado 45 grados, mas gris y con trama.
 local k=scale or 1
 local function X(v) return math.floor(cx+v*k) end
 local function Y(v) return math.floor(cy+v*k) end
 local sq={{-18,-18,GRAY_L},{-18,2,GRAY_M},{2,2,INK}}
 for _,q in ipairs(sq) do
  g:rect(X(q[1]),Y(q[2]),math.floor(16*k),math.floor(16*k),
   {fill=true,color=q[3]})
  g:rect(X(q[1]),Y(q[2]),math.floor(16*k),math.floor(16*k),
   {line_width=math.max(3,math.floor(3*k)),color=INK})
 end
 local dx,dy=X(10),Y(-10)
 local r=math.floor(12*k)
 g:polygon({dx,dy-r,dx+r,dy,dx,dy+r,dx-r,dy},
  {fill=true,color=GRAY_M})
 for oy=-r,r,math.max(4,math.floor(5*k)) do
  for ox=-r,r,math.max(4,math.floor(5*k)) do
   if math.abs(ox)+math.abs(oy)<=r-3 then
    g:rect(dx+ox,dy+oy,2,2,{fill=true,color=INK})
   end
  end
 end
 g:line(dx,dy-r,dx+r,dy,{line_width=3,color=INK})
 g:line(dx+r,dy,dx,dy+r,{line_width=3,color=INK})
 g:line(dx,dy+r,dx-r,dy,{line_width=3,color=INK})
 g:line(dx-r,dy,dx,dy-r,{line_width=3,color=INK})
end
local function icon_arrow(g,cx,cy,dir)
 g:line(cx-16*dir,cy-18,cx+14*dir,cy,{line_width=6,color=INK})
 g:line(cx+14*dir,cy,cx-16*dir,cy+18,{line_width=6,color=INK})
end
local function icon_double_arrow(g,cx,cy,dir)
 icon_arrow(g,cx-9*dir,cy,dir)
 icon_arrow(g,cx+11*dir,cy,dir)
end
-- Logo de Owari: negro alto, gris claro, blanco ancho y gris
-- medio sobre repisa oscura con patitas; el ultimo, blanco e
-- inclinado, apoyado contra el libro anterior, no a la nada.
-- Diseno 140x90 escalado a (x,y,w,h), todo con codigo.
local function draw_logo(g,x,y,w,h)
 local function X(px) return math.floor(x+px*w/140) end
 local function Y(py) return math.floor(y+py*h/90) end
 local books={{14,32,6,INK},{32,48,19,GRAY_L},
  {48,70,12,PAPER},{70,88,25,GRAY_M}}
 for _,b in ipairs(books) do
  g:rect(X(b[1]),Y(b[3]),X(b[2])-X(b[1]),Y(68)-Y(b[3]),
   {fill=true,color=b[4]})
  g:rect(X(b[1]),Y(b[3]),X(b[2])-X(b[1]),Y(68)-Y(b[3]),
   {line_width=3,color=INK})
  local band=b[4]==INK and PAPER or GRAY_D
  g:line(X(b[1]+4),Y(b[3]+7),X(b[2]-4),Y(b[3]+7),
   {line_width=2,color=band})
  g:line(X(b[1]+4),Y(58),X(b[2]-4),Y(58),
   {line_width=2,color=band})
 end
 -- inclinado: borde izquierdo sobre la esquina del gris
 g:polygon({X(78),Y(22),X(94),Y(10),X(130),Y(60),X(113),Y(69)},
  {fill=true,color=PAPER})
 g:line(X(78),Y(22),X(94),Y(10),{line_width=3,color=INK})
 g:line(X(94),Y(10),X(130),Y(60),{line_width=3,color=INK})
 g:line(X(130),Y(60),X(113),Y(69),{line_width=3,color=INK})
 g:line(X(113),Y(69),X(78),Y(22),{line_width=3,color=INK})
 g:line(X(90),Y(27),X(97),Y(21),{line_width=2,color=GRAY_D})
 g:line(X(109),Y(55),X(116),Y(49),{line_width=2,color=GRAY_D})
 g:rect(X(6),Y(68),X(136)-X(6),Y(80)-Y(68),
  {fill=true,color=INK})
 g:line(X(14),Y(74),X(128),Y(74),{line_width=2,color=PAPER})
 g:rect(X(14),Y(80),X(22)-X(14),Y(88)-Y(80),
  {fill=true,color=INK})
 g:rect(X(118),Y(80),X(126)-X(118),Y(88)-Y(80),
  {fill=true,color=INK})
end
-- Seccion visible: el simbolo superior cambia segun donde
-- estes y sustituye al texto chiquito de seccion.
local function section_kind()
 if screen=="library" or screen=="sortmenu"
    or screen=="info" then return "library" end
 if screen=="apps" then return "apps" end
 if screen=="settings" then return "settings" end
 if screen=="menu" then
  return menu_app and "apps" or "library" end
 if screen=="confirm" then
  if confirm_kind=="clear_cache"
     or confirm_kind=="delete_book" then
   return "library" end
  return "settings" end
 if screen=="pageselect" and page_pick then
  return page_pick.kind=="apps" and "apps" or "library" end
 return "home"
end
-- Barra inferior: siempre dos botones, los de las otras
-- secciones principales. En Ajustes, Apps e Inicio.
local function nav_targets()
 local kind=section_kind()
 if kind=="home" then return {"library","apps"} end
 if kind=="library" then return {"apps","home"} end
 if kind=="apps" then return {"library","home"} end
 return {"apps","home"} -- settings
end
local DAYS_ES={"dom","lun","mar","mié","jue","vie","sáb"}
local DAYS_EN={"Sun","Mon","Tue","Wed","Thu","Fri","Sat"}
local MON_ES={"ene","feb","mar","abr","may","jun","jul","ago",
 "sep","oct","nov","dic"}
local MON_EN={"Jan","Feb","Mar","Apr","May","Jun","Jul","Aug",
 "Sep","Oct","Nov","Dec"}
local function header_clock(ctx)
 local t=try(function()
  return (mock and mock.clock) or ctx.clock:now() end)
 if type(t)~="table" or not t.hour then return "","" end
 local hh=t.hour or 0
 local time
 if clock_format=="24" then
  time=string.format("%02d:%02d",hh,t.minute or 0)
 else
  local ap=hh<12 and (lang=="es" and "a.m." or "AM")
   or (lang=="es" and "p.m." or "PM")
  local h12=hh%12 if h12==0 then h12=12 end
  time=string.format("%d:%02d %s",h12,t.minute or 0,ap)
 end
 local days=lang=="es" and DAYS_ES or DAYS_EN
 local mons=lang=="es" and MON_ES or MON_EN
 local date=string.format("%s %d %s",
  days[(t.weekday or 0)+1] or "",t.day or 0,
  mons[t.month or 1] or "")
 return time,date
end
local function header_battery(ctx)
 local b=try(function()
  return (mock and mock.battery) or ctx.device:battery() end)
 if type(b)=="table" and tonumber(b.percent) then
  return math.max(0,math.min(100,math.floor(b.percent))),
   b.charging==true
 end
 if tonumber(b) then return math.floor(tonumber(b)),false end
 return nil,false
end
-- Cabecera: hora/fecha y bateria a la izquierda; simbolo
-- grande segun seccion en el centro (logo en Inicio,
-- repisa en Biblioteca, cuadricula en Apps, engrane en
-- Ajustes), sin texto chiquito de seccion ni nombre app.
-- Engrane de acceso a la derecha salvo en Ajustes, donde
-- el engrane central ya es el simbolo y no se duplica.
local function draw_header(ctx,g)
 local time,date=header_clock(ctx)
 local kind=section_kind()
 local home=kind=="home"
 if time~="" then
  if home then
   -- Reloj protagonista en Inicio: grande y facil de ver,
   -- ocupando la cabecera; fecha y bateria proporcionales.
   draw_left(ctx,g,14,4,time,"large",190,true)
   draw_left(ctx,g,14,56,date,"medium",150,true)
  else
   draw_left(ctx,g,14,14,time,"medium",150,true)
   draw_left(ctx,g,14,48,date,"small",140,true)
  end
 end
 local pct,charging=header_battery(ctx)
 if pct then
  local bx=home and 150 or 132
  local by=home and 58 or 22
  g:rect(bx,by,56,32,{line_width=3,color=INK})
  g:rect(bx+56,by+9,7,14,{fill=true,color=INK})
  local fw=math.floor(48*pct/100)
  if fw>0 then
   g:rect(bx+4,by+4,fw,24,{fill=true,color=GRAY_L}) end
  g:text(bx+28,by+5,tostring(pct),{font=ctx.fonts.small,
   align="center",bold=true,color=INK})
  if charging then
   draw_fit(ctx,g,bx+28,by+34,"+","small",30,true) end
 end
 if kind=="home" then
  draw_logo(g,226,4,138,94)
 elseif kind=="library" then
  icon_shelf(g,292,50,1.7)
 elseif kind=="apps" then
  icon_grid(g,292,50,2.1)
 else -- settings
  icon_gear(g,292,52,1.75)
 end
 if kind~="settings" then
  icon_gear(g,438,52,1.45)
  hit(400,4,76,96,function()
   if screen~="settings" then goto_screen(ctx,"settings") end end)
 end
 -- Sin marco ni linea que limite la cabecera.
end
-- Barra inferior: siempre dos botones solo icono, los de
-- las otras secciones; sin Archivos ni Salir.
local function draw_nav(ctx,g)
 local icons={
  library=function(g2,cx,cy) icon_shelf(g2,cx,cy,1.5) end,
  apps=function(g2,cx,cy) icon_grid(g2,cx,cy,1.5) end,
  home=function(g2,cx,cy) icon_home(g2,cx,cy,false,1.5) end}
 local centers={120,360}
 for i,target in ipairs(nav_targets()) do
  local cx=centers[i]
  icons[target](g,cx,758)
  hit(cx-80,714,160,82,function()
   if screen~=target then goto_screen(ctx,target) end
  end)
 end
end
local function draw_status(ctx,g,y)
 if status~="" then
  -- Aviso con fondo solido (blanco en claro) para que no
  -- se mezcle con repisas/iconos de debajo.
  g:rect(28,y-8,424,46,{fill=true,color=PAPER})
  g:rect(28,y-8,424,46,{line_width=2,color=INK})
  draw_fit(ctx,g,240,y+2,tr(status),"small",400,true)
 end
end
local function draw_pager(ctx,g,kind,page,total,on_goto)
 if total<=1 then return end
 local y=690
 if total>2 and page>1 then
  icon_double_arrow(g,42,y,-1)
  hit(8,656,68,66,function() on_goto(1) end)
 end
 if page>1 then
  icon_arrow(g,total>2 and 104 or 70,y,-1)
  hit(total>2 and 76 or 14,656,total>2 and 56 or 112,66,
   function() on_goto(page-1) end)
 end
 draw_fit(ctx,g,240,y-8,tr("página").." "..page.." "..tr("de")
  .." "..total,"small",180,false)
 hit(150,656,180,66,function()
  page_pick={kind=kind,total=total,current=page,
   return_screen=screen}
  screen="pageselect" refresh(ctx) end)
 if page<total then
  icon_arrow(g,total>2 and 376 or 410,y,1)
  hit(total>2 and 348 or 354,656,total>2 and 56 or 112,66,
   function() on_goto(page+1) end)
 end
 if total>2 and page<total then
  icon_double_arrow(g,438,y,1)
  hit(404,656,68,66,function() on_goto(total) end)
 end
end
local function goto_picked_page(ctx,n)
 if not page_pick then return end
 n=tonumber(n)
 if not n or n~=math.floor(n) or n<1 or n>page_pick.total then
  status="Página no existe" refresh(ctx) return
 end
 if page_pick.kind=="library" then pages.library=n
 else pages.apps=n end
 screen=page_pick.return_screen
 page_pick=nil status=""
 reload_page(ctx)
end
local function draw_pageselect(ctx,g)
 draw_header(ctx,g)
 if not page_pick then return end
 draw_fit(ctx,g,240,132,tr("página").." "..page_pick.current
  .." "..tr("de").." "..page_pick.total,"medium",360,true)
 local total=page_pick.total
 local first=1
 if total>24 then
  first=math.max(1,math.min(page_pick.current-11,total-23))
 end
 local last=math.min(total,first+23)
 for n=first,last do
  local i=n-first
  local cx=78+(i%4)*108
  local y=190+(i//4)*72
  if n==page_pick.current then
   g:rect(cx-42,y-8,84,54,{fill=true,color=GRAY_L}) end
  g:rect(cx-42,y-8,84,54,{line_width=2,color=INK})
  draw_fit(ctx,g,cx,y+6,tostring(n),"medium",76,
   n==page_pick.current)
  local target=n
  hit(cx-48,y-12,96,62,function()
   goto_picked_page(ctx,target) end)
 end
 local by=190+((last-first)//4+1)*72+12
 draw_fit(ctx,g,240,by,tr("Escribir número"),"medium",340,true)
 hit(80,by-12,320,58,function()
  local ok,ed=pcall(function()
   return ctx.input:edit({
    rect={x=90,y=by-8,w=300,h=52},text="",
    multiline=false,enter="done",
    placeholder=tr("Ir a la página"),
    on_end=function(_,v,how)
     if how=="enter" then goto_picked_page(ctx,v)
     else refresh(ctx) end
    end}) end)
  if not ok or not ed then status="No pude abrirlo" refresh(ctx) end
 end)
 draw_fit(ctx,g,240,by+72,tr("Cancelar"),"medium",300,false)
 hit(120,by+58,240,58,function()
  screen=page_pick.return_screen page_pick=nil refresh(ctx) end)
 draw_status(ctx,g,by+138)
end

local function book_hit(ctx,b,x,y,w,h)
 hit(x,y,w,h,function() open_book(ctx,b) end)
 hits[#hits].long=function()
  menu_book=b menu_app=nil screen="menu" refresh(ctx) end
end
local function app_hit(ctx,a,x,y,w,h)
 hit(x,y,w,h,function() open_app(ctx,a) end)
 hits[#hits].long=function()
  menu_app=a menu_book=nil screen="menu" refresh(ctx) end
end
local function draw_app_name(ctx,g,cx,y,name)
 draw_fit(ctx,g,cx,y,primary_app_name(name),"small",108,false)
end
local function draw_home(ctx,g)
 draw_header(ctx,g)
 draw_left(ctx,g,16,112,tr("Seguir leyendo"),"medium",320,true)
 local cur=data.current
 if cur then
  draw_cover(ctx,g,cur,16,140,116,156,false)
  draw_title2(ctx,g,148,142,cur.title,318,true)
  draw_left(ctx,g,148,202,
   cur.author~="" and cur.author or tr("Autor desconocido"),
   "small",318,false)
  progress_bar(g,148,230,314,cur.percent or 0)
  local meta=pct_label(cur)
  if cur.percent then
   meta=cur.percent.." % "..tr("leído") end
  if cur.format~="" then
   meta=meta.." · "..cur.format:upper() end
  draw_left(ctx,g,148,250,meta,"small",318,true)
  draw_left(ctx,g,148,274,tr("Continuar").."  →",
   "medium",200,true)
  book_hit(ctx,cur,6,104,468,204)
 else
  draw_fit(ctx,g,240,190,tr("Sin libro actual"),"medium",400,true)
  draw_fit(ctx,g,240,228,tr("Abre un libro y vuelve"),
   "small",400,false)
 end
 draw_left(ctx,g,16,316,tr("Biblioteca"),"medium",280,true)
 draw_right(ctx,g,464,320,tr("Ver todo").." ›","small",150,false)
 hit(334,308,136,42,function() goto_screen(ctx,"library") end)
 local shelf=shelf_books()
 if #shelf==0 then
  draw_fit(ctx,g,240,430,tr("Sin libros"),"small",400,false)
 end
 for i,b in ipairs(shelf) do
  local x=20+(i-1)*154
  draw_cover(ctx,g,b,x,346,128,158,true)
  book_hit(ctx,b,x-10,338,148,174)
 end
 shelf_board(g,10,508,460)
 draw_left(ctx,g,16,548,tr("Apps recientes"),"medium",300,true)
 hit(8,540,320,42,function() goto_screen(ctx,"apps") end)
 local rec=recent_apps()
 if #rec==0 then
  draw_fit(ctx,g,240,640,tr("Sin apps"),"small",400,false)
 end
 for i,a in ipairs(rec) do
  local cx=66+(i-1)*116
  draw_app_icon(ctx,g,a,cx-31,582,62)
  draw_app_name(ctx,g,cx,650,a.name)
  app_hit(ctx,a,cx-54,574,108,108)
 end
 if status~="" then
  draw_right(ctx,g,464,112,tr(status),"small",230,true) end
end

reload_page=function(ctx)
 generation=generation+1 release_images()
 schedule(ctx,function(c) load_images(c) refresh(c) end)
 refresh(ctx)
end
local function draw_library(ctx,g)
 draw_header(ctx,g)
 -- Filtrar por: Estado Fecha Tipo Autor
 draw_left(ctx,g,14,118,tr("Filtro")..":","small",88,true)
 local kinds={{"state",tr("Estado")},{"date",tr("Fecha")},
  {"type",tr("Tipo")},{"author",tr("Autor")}}
 for i,k in ipairs(kinds) do
  local x=104+(i-1)*90
  if filter_kind==k[1] then
   g:rect(x,112,82,34,{fill=true,color=GRAY_L}) end
  g:rect(x,112,82,34,{line_width=2,color=INK})
  draw_fit(ctx,g,x+41,119,k[2],"small",78,filter_kind==k[1])
  local kind=k[1]
  hit(x,108,82,42,function()
   if filter_kind==kind then
    local vals=filter_values()
    local nxt=vals[1]
    for j,v in ipairs(vals) do
     if v==filter_value then nxt=vals[j%#vals+1] end end
    filter_value=nxt
   else
    filter_kind=kind filter_value="all"
   end
   pages.library=1
   if ctx.state then
    ctx.state.filter_kind=filter_kind
    ctx.state.filter_value=filter_value save_state(ctx) end
   reload_page(ctx) end)
 end
 draw_left(ctx,g,16,154,filter_value_label(),"small",220,true)
 -- Buscar por titulo (teclado) y orden desplegable + vista
 draw_left(ctx,g,16,180,lib_search~="" and lib_search
  or tr("Buscar por título"),"small",220,false)
 g:line(14,208,286,208,{line_width=2,color=INK})
 hit(6,166,286,48,function()
  local ok,ed=pcall(function()
   return ctx.input:edit({
    rect={x=40,y=166,w=400,h=48},text=lib_search,
    multiline=false,enter="done",
    placeholder=tr("Buscar por título"),
    on_end=function(_,v,how)
     if how=="enter" and type(v)=="string" then
      lib_search=clean(v,60) pages.library=1 end
     reload_page(ctx)
    end}) end)
  if not ok or not ed then status="No pude abrirlo" refresh(ctx) end
 end)
 if lib_search~="" then
  draw_right(ctx,g,286,154,tr("Quitar búsqueda"),"small",180,true)
  hit(150,146,122,24,function()
   lib_search="" pages.library=1 reload_page(ctx) end)
 end
 draw_fit(ctx,g,382,172,tr("Orden")..": "..sort_label().." ▾",
  "small",170,true)
 hit(296,164,176,32,function()
  screen="sortmenu" refresh(ctx) end)
 draw_fit(ctx,g,382,192,(lib_view_mode=="grid" and "▦ " or "☰ ")
  ..tr(lib_view_mode=="grid" and "Cuadrícula" or "Lista"),
  "small",170,false)
 hit(296,190,176,28,function()
  lib_view_mode=lib_view_mode=="grid" and "list" or "grid"
  pages.library=1
  if ctx.state then
   ctx.state.lib_view_mode=lib_view_mode save_state(ctx) end
  reload_page(ctx) end)
 local view=library_view()
 local total=page_count(#view,6)
 pages.library=math.max(1,math.min(pages.library,total))
 local page=page_slice(view,pages.library,6)
 if #page==0 then
  draw_fit(ctx,g,240,400,tr("Sin libros"),"medium",420,true)
 elseif lib_view_mode=="grid" then
  -- Dos repisas de 3; etiqueta de cada repisa ARRIBA
  local labels={tr("En curso"),
   tr("También en tu biblioteca")}
  for row=0,1 do
   local y=222+row*196
   draw_left(ctx,g,16,y,labels[row+1],"medium",400,true)
   for col=0,2 do
    local b=page[row*3+col+1]
    if b then
     local x=20+col*154
     draw_cover(ctx,g,b,x,y+26,128,132,true)
     book_hit(ctx,b,x-10,y+18,148,148)
    end
   end
   shelf_board(g,10,y+163,460)
  end
 else
  for i,b in ipairs(page) do
   local y=226+(i-1)*68
   draw_cover(ctx,g,b,16,y,46,58,false)
   draw_left(ctx,g,78,y+2,b.title,"small",386,true)
   draw_left(ctx,g,78,y+28,(b.author~="" and b.author
    or tr("Autor desconocido")).." · "..pct_label(b),
    "small",386,false)
   book_hit(ctx,b,6,y-4,468,66)
  end
 end
 draw_pager(ctx,g,"library",pages.library,total,
  function(n) pages.library=n reload_page(ctx) end)
 draw_status(ctx,g,612)
end
local function draw_sortmenu(ctx,g)
 draw_header(ctx,g)
 local opts={{"recent",tr("Recientes")},{"title",tr("Titulo")},
  {"author",tr("Autor")},{"progress",tr("Progreso")},
  {"date",tr("Fecha")}}
 for i,o in ipairs(opts) do
  local y=150+(i-1)*76
  if lib_sort==o[1] then
   g:rect(70,y-6,340,58,{fill=true,color=GRAY_L}) end
  draw_fit(ctx,g,240,y+6,o[2],"medium",340,lib_sort==o[1])
  local v=o[1]
  hit(60,y-10,360,66,function()
   lib_sort=v pages.library=1
   if ctx.state then ctx.state.lib_sort=v save_state(ctx) end
   screen="library" reload_page(ctx) end)
 end
 draw_fit(ctx,g,240,560,tr("Cancelar"),"medium",300,false)
 hit(120,548,240,56,function()
  screen="library" refresh(ctx) end)
end

local function draw_app_cell(ctx,g,a,cx,y)
 draw_app_icon(ctx,g,a,cx-29,y,58)
 draw_app_name(ctx,g,cx,y+64,a.name)
 app_hit(ctx,a,cx-52,y-8,104,104)
end
local function apps_section_header(ctx,g,y,title,max_label,
 collapsed,toggle)
 draw_left(ctx,g,16,y,tr(title),"medium",220,true)
 -- Flecha: ^ ampliada, v minimizada.
 local cx,cy=252,y+14
 if collapsed then
  g:line(cx-13,cy-8,cx,cy+8,{line_width=5,color=INK})
  g:line(cx,cy+8,cx+13,cy-8,{line_width=5,color=INK})
 else
  g:line(cx-13,cy+8,cx,cy-8,{line_width=5,color=INK})
  g:line(cx,cy-8,cx+13,cy+8,{line_width=5,color=INK})
 end
 if max_label then
  draw_right(ctx,g,464,y+4,tr(max_label),"small",140,false)
 end
 hit(0,y-6,480,42,toggle)
end
local function draw_apps(ctx,g)
 draw_header(ctx,g)
 local y=108
 apps_section_header(ctx,g,y,"Fijadas","Máximo 2",
  apps_pinned_collapsed,function()
   apps_pinned_collapsed=not apps_pinned_collapsed
   pages.apps=1
   if ctx.state then
    ctx.state.apps_pinned_collapsed=
     apps_pinned_collapsed and "1" or "0" save_state(ctx) end
   reload_page(ctx) end)
 y=y+38
 if not apps_pinned_collapsed then
  local pinned=pinned_apps()
  for i=1,2 do
   local cx=84+(i-1)*140
   if pinned[i] then draw_app_cell(ctx,g,pinned[i],cx,y)
   else
    g:rect(cx-42,y,84,86,{line_width=2,color=GRAY_D})
    draw_fit(ctx,g,cx,y+18,"+","large",60,false)
    draw_fit(ctx,g,cx,y+54,tr("Fijar otra"),"small",90,false)
    hit(cx-52,y-8,104,104,function()
     status="Mantén presionada una app para fijarla"
     refresh(ctx) end)
   end
  end
  shelf_board(g,10,y+94,460)
  y=y+124
 end
 apps_section_header(ctx,g,y,"Recientes","Máximo 4",
  apps_recent_collapsed,function()
   apps_recent_collapsed=not apps_recent_collapsed
   pages.apps=1
   if ctx.state then
    ctx.state.apps_recent_collapsed=
     apps_recent_collapsed and "1" or "0" save_state(ctx) end
   reload_page(ctx) end)
 y=y+38
 if not apps_recent_collapsed then
  for i,a in ipairs(recent_apps()) do
   draw_app_cell(ctx,g,a,66+(i-1)*116,y) end
  shelf_board(g,10,y+94,460)
  y=y+124
 end
 -- Todas empieza despues de la repisa y sus patas, sin
 -- sobreponerse; al minimizar ocupa el espacio liberado.
 draw_left(ctx,g,16,y,tr("Todas"),"medium",220,true)
 y=y+36
 local per=apps_per_page()
 local total=page_count(#data.apps,per)
 pages.apps=math.max(1,math.min(pages.apps,total))
 local view=page_slice(data.apps,pages.apps,per)
 if #view==0 then
  draw_fit(ctx,g,240,y+70,tr("Sin apps"),"medium",420,true) end
 for i,a in ipairs(view) do
  local cx=66+((i-1)%4)*116
  local cy=y+((i-1)//4)*124
  draw_app_cell(ctx,g,a,cx,cy)
 end
 draw_pager(ctx,g,"apps",pages.apps,total,
  function(n) pages.apps=n reload_page(ctx) end)
 draw_status(ctx,g,612)
end

local function save_pins(ctx)
 if ctx.state then
  ctx.state.pins=table.concat(pins,",") save_state(ctx) end
end
local function draw_menu(ctx,g)
 draw_header(ctx,g)
 local rows={}
 if menu_book then
  local b=menu_book
  draw_cover(ctx,g,b,40,130,88,118,true)
  draw_title2(ctx,g,148,138,b.title,290,true)
  draw_left(ctx,g,148,196,b.author,"small",290,false)
  rows={{tr("Abrir"),function() open_book(ctx,b) end},
   {tr("Información"),function()
     info_book=b screen="info" refresh(ctx) end},
   {tr("Borrar caché"),function()
     confirm_kind="clear_cache" screen="confirm"
     refresh(ctx) end},
}
  local R=reader(ctx)
  if R and (R.delete_book or R.remove_book or R.delete) then
   rows[#rows+1]={tr("Borrar libro"),function()
    confirm_kind="delete_book" screen="confirm"
    refresh(ctx) end}
  end
 elseif menu_app then
  local a=menu_app
  draw_app_icon(ctx,g,a,60,130,72)
  draw_left(ctx,g,160,150,primary_app_name(a.name),"medium",280,true)
  local pinned=false
  for _,id in ipairs(pins) do
   if tostring(id)==tostring(a.id) then pinned=true end end
  rows={{tr("Abrir"),function() open_app(ctx,a) end}}
  if pinned then
   rows[#rows+1]={tr("Quitar fijada"),function()
    local out={}
    for _,id in ipairs(pins) do
     if tostring(id)~=tostring(a.id) then
      out[#out+1]=id end end
    pins=out save_pins(ctx)
    status="Fijada quitada" screen="apps"
    reload_page(ctx) end}
  else
   rows[#rows+1]={tr("Fijar"),function()
    if #pins>=2 then
     status="Ya hay 2 fijadas" screen="apps" refresh(ctx)
    else
     pins[#pins+1]=a.id save_pins(ctx)
     status="App fijada" screen="apps" reload_page(ctx)
    end end}
  end
 end
 for i,row in ipairs(rows) do
  local y=286+(i-1)*72
  draw_left(ctx,g,60,y,row[1],"medium",360,false)
  hit(40,y-10,400,62,row[2])
 end
 draw_fit(ctx,g,240,286+#rows*72+16,tr("Cancelar"),
  "medium",300,false)
 hit(120,286+#rows*72,240,60,function()
  screen=menu_book and "library" or "apps"
  menu_book,menu_app=nil,nil reload_page(ctx) end)
end
local function draw_info(ctx,g)
 draw_header(ctx,g)
 local b=info_book or menu_book
 if not b then
  draw_fit(ctx,g,240,300,tr("Sin libros"),"medium",400,true)
  return
 end
 draw_cover(ctx,g,b,40,130,116,150,true)
 draw_title2(ctx,g,180,138,b.title,260,true)
 local rows={{tr("Autor"),b.author},
  {tr("Progreso"),pct_label(b)},
  {tr("Formato"),b.format:upper()},
  {tr("Última lectura"),b.last},
  {tr("Fecha"),b.added},
  {tr("Carpeta"),b.folder~="" and b.folder or b.path}}
 for i,row in ipairs(rows) do
  if row[2] and row[2]~="" then
   local y=320+(i-1)*54
   draw_left(ctx,g,60,y,row[1],"small",180,true)
   draw_left(ctx,g,60,y+24,row[2],"small",380,false)
  end
 end
 draw_fit(ctx,g,240,660,tr("Volver"),"medium",300,true)
 hit(120,646,240,60,function()
  screen="menu" refresh(ctx) end)
end

local function setting_row(ctx,g,y,label,value,fn,bold)
 draw_left(ctx,g,16,y,label,"medium",300,bold)
 if value and value~="" then
  draw_right(ctx,g,464,y+4,value,"small",180,false) end
 if fn then hit(6,y-8,468,58,fn) end
end
local function draw_settings(ctx,g)
 draw_header(ctx,g)
 if data.is_home then
  icon_home(g,58,146,true)
  draw_left(ctx,g,100,130,tr("Soy la pantalla de inicio"),
   "medium",340,true)
  setting_row(ctx,g,176,tr("Quitar inicio"),"",function()
   confirm_kind="clear_home" screen="confirm" refresh(ctx) end,true)
 else
  icon_home(g,58,146,false)
  draw_left(ctx,g,100,130,tr("No soy inicio todavia"),
   "medium",340,false)
  setting_row(ctx,g,176,tr("Ponerme de inicio"),"",function()
   confirm_kind="set_home" screen="confirm" refresh(ctx) end,true)
 end
 setting_row(ctx,g,252,tr("Idioma"),
  lang=="es" and "Español" or "English",function()
   lang=lang=="es" and "en" or "es"
   if ctx.state then ctx.state.lang=lang save_state(ctx) end
   refresh(ctx) end)
 setting_row(ctx,g,320,tr("Tema"),theme_label(),function()
  local order={"auto","light","dark","sys"}
  local nxt="auto"
  for i,v in ipairs(order) do
   if v==theme_setting then nxt=order[i%#order+1] end end
  if ctx.state then ctx.state.theme=nxt save_state(ctx) end
  apply_theme(ctx) refresh(ctx) end)
 setting_row(ctx,g,388,tr("Reloj"),
  tr(clock_format=="12" and "12 horas" or "24 horas"),
  function()
   clock_format=clock_format=="12" and "24" or "12"
   if ctx.state then
    ctx.state.clock_format=clock_format save_state(ctx) end
   refresh(ctx) end)
 setting_row(ctx,g,456,tr("Actualizar datos"),"",function()
  refresh_data(ctx,true) end)
 draw_left(ctx,g,36,534,tr("Acerca de"),"medium",280,true)
 draw_left(ctx,g,36,574,tr("Versión").." 1.3.0","small",400,false)
 draw_left(ctx,g,36,604,"API "..(data.api~="" and data.api or "2.34+")
  .." · "..#data.library.." "..tr("Biblioteca"):lower()
  .." · "..#data.apps.." apps","small",420,false)
 draw_status(ctx,g,656)
end
local function draw_confirm(ctx,g)
 draw_header(ctx,g)
 if confirm_kind=="clear_cache"
    or confirm_kind=="delete_book" then
  local is_cache=confirm_kind=="clear_cache"
  draw_fit(ctx,g,240,220,tr(is_cache
   and "¿Borrar la caché?" or "¿Borrar este libro?"),
   "large",430,true)
  if menu_book then
   draw_fit(ctx,g,240,286,menu_book.title,"small",420,false) end
  draw_fit(ctx,g,240,330,tr(is_cache
   and "Se volverán a cargar los datos."
   or "No se puede deshacer."),"small",430,false)
  draw_fit(ctx,g,240,440,tr(is_cache
   and "Sí, borrar caché" or "Sí, borrar libro"),
   "medium",420,true)
  g:rect(90,484,300,5,{fill=true,color=INK})
  hit(60,416,360,84,function()
   if is_cache then
    pcall(function() ctx.storage:write("cache.txt","") end)
    release_images()
    status="Caché borrada" screen="library"
    refresh_data(ctx,false)
   else
    local R=reader(ctx) local b=menu_book
    local ok,res=pcall(function()
     if R.delete_book then return R:delete_book(b.id)
     elseif R.remove_book then return R:remove_book(b.id)
     else return R:delete(b.id) end end)
    if ok and res~=false then
     status="Libro borrado"
    else status="No pude borrarlo" end
    screen="library" refresh_data(ctx,false)
   end
   confirm_kind=nil refresh(ctx) end)
  draw_fit(ctx,g,240,560,tr("Cancelar"),"medium",300,false)
  hit(120,544,240,64,function()
   screen="menu" confirm_kind=nil refresh(ctx) end)
  return
 end
 icon_home(g,240,190,confirm_kind=="set_home")
 if confirm_kind=="set_home" then
  draw_fit(ctx,g,240,250,tr("Ponerme de inicio"),"large",420,true)
  draw_fit(ctx,g,240,312,tr("Abrirá al encender y al volver"),
   "small",430,false)
  draw_fit(ctx,g,240,340,tr("del lector y de otras apps."),
   "small",430,false)
  draw_fit(ctx,g,240,386,tr("Podrás quitarlo en Ajustes,"),
   "small",430,false)
  draw_fit(ctx,g,240,414,tr("siempre visible."),"small",430,false)
  draw_fit(ctx,g,240,486,tr("Sí, ponerme de inicio"),
   "medium",420,true)
  g:rect(90,530,300,5,{fill=true,color=INK})
  hit(60,462,360,84,function()
   local S=system_api(ctx)
   local ok=pcall(function()
    return S:set_home(function(c,done)
     if done then data.is_home=true status="Ya soy tu inicio"
     else status="No pude cambiar el inicio" end
     screen="settings" save_cache(c or ctx) refresh(c or ctx)
    end) end)
   if not ok then
    status="No pude cambiar el inicio"
    screen="settings" refresh(ctx)
   end
  end)
 else
  draw_fit(ctx,g,240,250,tr("Quitar inicio"),"large",420,true)
  draw_fit(ctx,g,240,312,tr("Volvera la pantalla del sistema."),
   "small",430,false)
  draw_fit(ctx,g,240,340,tr("Seguirá instalada."),
   "small",430,false)
  draw_fit(ctx,g,240,486,tr("Sí, quitar inicio"),"medium",420,true)
  g:rect(90,530,300,5,{fill=true,color=INK})
  hit(60,462,360,84,function()
   local S=system_api(ctx)
   local ok,res=pcall(function() return S:clear_home() end)
   if ok and res~=false then
    data.is_home=false status="Inicio quitado"
   else status="No pude cambiar el inicio" end
   screen="settings" save_cache(ctx) refresh(ctx)
  end)
 end
 draw_fit(ctx,g,240,584,tr("Cancelar"),"medium",300,false)
 hit(120,566,240,64,function()
  screen="settings" confirm_kind=nil refresh(ctx) end)
end

local function draw(ctx,g)
 hits={}
 g:rect(0,0,W,H,{fill=true,color=PAPER})
 -- Sin marco exterior: el contenido ocupa la pantalla.
 local fn=draw_home
 if screen=="library" then fn=draw_library
 elseif screen=="apps" then fn=draw_apps
 elseif screen=="settings" then fn=draw_settings
 elseif screen=="confirm" then fn=draw_confirm
 elseif screen=="menu" then fn=draw_menu
 elseif screen=="info" then fn=draw_info
 elseif screen=="sortmenu" then fn=draw_sortmenu
 elseif screen=="pageselect" then fn=draw_pageselect end
 -- Seccion protegida: un fallo no tumba la pantalla
 local ok=pcall(fn,ctx,g)
 if not ok then
  hits={}
  draw_logo(g,170,300,140,90)
  draw_fit(ctx,g,240,430,tr("Actualizar datos"),"small",400,false)
  hit(60,280,360,200,function() refresh_data(ctx,true) end)
 end
 draw_nav(ctx,g)
end

function on_load(ctx)
 local saved=ctx.state and ctx.state.lang
 if saved=="es" or saved=="en" then lang=saved
 else
  local loc=ctx.i18n and ctx.i18n.locale
  if type(loc)=="string" and loc:sub(1,2)=="en" then lang="en" end
 end
 if ctx.state then
  if ctx.state.lib_sort then lib_sort=ctx.state.lib_sort end
  if ctx.state.filter_kind then
   filter_kind=ctx.state.filter_kind end
  if ctx.state.filter_value then
   filter_value=ctx.state.filter_value end
  if ctx.state.lib_view_mode then
   lib_view_mode=ctx.state.lib_view_mode end
  if ctx.state.clock_format then
   clock_format=ctx.state.clock_format end
  apps_pinned_collapsed=
   ctx.state.apps_pinned_collapsed=="1"
  apps_recent_collapsed=
   ctx.state.apps_recent_collapsed=="1"
  if type(ctx.state.pins)=="string" then
   pins={}
   for id in ctx.state.pins:gmatch("[^,]+") do
    if #pins<2 then pins[#pins+1]=id end end
  end
 end
 apply_theme(ctx)
 load_cache(ctx) -- primer frame rapido desde cache
 refresh_data(ctx,false)
end
function on_resume(ctx)
 apply_theme(ctx)
 refresh_data(ctx,false)
end
function on_draw(ctx,g) draw(ctx,g) end
function on_input(ctx,ev)
 if ev.type=="pointer" then
  local is_long=ev.phase=="hold" or ev.gesture=="long"
   or ev.gesture=="long_press" or ev.gesture=="hold"
  if is_long and ev.x and ev.y then
   for i=#hits,1,-1 do
    local h=hits[i]
    if h.long and ev.x>=h.x and ev.x<h.x+h.w
       and ev.y>=h.y and ev.y<h.y+h.h then
     long_suppress={x=ev.x,y=ev.y}
     local ok=pcall(h.long)
     if not ok then status="No pude abrirlo" refresh(ctx) end
     return true
    end
   end
   return true
  end
  if ev.phase=="up" and ev.gesture=="tap" then
   if long_suppress then
    local near=math.abs(ev.x-long_suppress.x)<40
     and math.abs(ev.y-long_suppress.y)<40
    long_suppress=nil
    if near then return true end
   end
   for i=#hits,1,-1 do
    local h=hits[i]
    if ev.x>=h.x and ev.x<h.x+h.w and ev.y>=h.y
       and ev.y<h.y+h.h then
     local ok=pcall(h.fn)
     if not ok then status="No pude abrirlo" refresh(ctx) end
     return true
    end
   end
   return true
  end
 end
 if ev.type=="key" and ev.phase=="down" then
  if ev.key=="back" then
   if screen=="pageselect" then
    screen=page_pick and page_pick.return_screen or "home"
    page_pick=nil refresh(ctx) return true end
   if screen=="confirm" or screen=="info"
      or screen=="sortmenu" then
    screen=screen=="confirm" and "settings" or "library"
    if screen=="library" and info_book then
     screen="menu" end
    refresh(ctx) return true end
   if screen=="menu" then
    screen=menu_book and "library" or "apps"
    menu_book,menu_app=nil,nil reload_page(ctx)
    return true end
   if screen~="home" then goto_screen(ctx,"home") return true end
   return false -- en inicio, Back es del sistema
  end
  if ev.key=="next" or ev.key=="down" or ev.key=="right" then
   if screen=="library" then
    pages.library=pages.library+1 reload_page(ctx) return true
   elseif screen=="apps" then
    pages.apps=pages.apps+1 reload_page(ctx) return true
   end
  end
  if ev.key=="prev" or ev.key=="up" or ev.key=="left" then
   if screen=="library" and pages.library>1 then
    pages.library=pages.library-1 reload_page(ctx) return true
   elseif screen=="apps" and pages.apps>1 then
    pages.apps=pages.apps-1 reload_page(ctx) return true
   end
  end
 end
 return false
end
function __estanterink_debug()
 return {lang=lang,screen=screen,api=data.api,
  current=data.current and data.current.title or nil,
  current_percent=data.current and data.current.percent or nil,
  progress=#data.progress,library=#data.library,
  apps=#data.apps,recent=#data.recent,is_home=data.is_home,
  images=image_count,filter=filter_kind..":"..filter_value,
  sort=lib_sort,view=lib_view_mode,search=lib_search,
  pins=#pins,clock=clock_format,page_library=pages.library,
  page_apps=pages.apps,
  apps_mode=apps_mode,loaded=data.loaded,status=status,
  header=section_kind(),nav=table.concat(nav_targets(),","),
  pinned_collapsed=apps_pinned_collapsed,
  recent_collapsed=apps_recent_collapsed}
end
