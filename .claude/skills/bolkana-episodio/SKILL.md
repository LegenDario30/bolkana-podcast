---
name: bolkana-episodio
description: Dirige un episodio completo del podcast de Bolkana de principio a fin. Prepara la carpeta, transcribe el máster, propone ~20 guiones de clips verticales para que el usuario elija 12–15, los edita con 2 agentes en paralelo en el Codespace (skill bolkana-podcast-vertical-clip) y los renderiza de uno en uno. Después saca frames del invitado y del presentador sonriendo para la miniatura, prepara una ficha de publicación por clip (Instagram, TikTok, YouTube Shorts y LinkedIn) y lleva el estado al día. Úsala cuando el usuario diga "vamos con el 17", "ya tengo el máster del episodio X", "nuevo episodio", "sácame los clips de este podcast", "sigue con el episodio", "¿cómo va el 17?", o cuando deje un máster nuevo del podcast. Para editar un único clip suelto, usa directamente bolkana-podcast-vertical-clip.
---

# Bolkana · un episodio de principio a fin

Esta skill dirige y las demás ejecutan. Desde el #18 la sesión principal (abierta en `~/Bolkana/Bolkana Podcast`) es el
**coordinador de un equipo de agentes** (`.claude/agents/`; flujo y archivos de relevo en `_sistema/equipo-agentes.md`): no
transcribe, ni escribe guiones, ni edita. Lanza a cada agente con la herramienta Agent (`subagent_type` = su nombre), le pasa
el episodio y el encargo, enseña al usuario lo que tiene que decidir y es el **único** que escribe `EPISODIO.md`, `estado.json`
y `CANCIONES.md`. Buffer y Brevo también los lleva el coordinador. Lee primero el `CLAUDE.md` de la raíz: sus reglas fijas
(marca, gráficos, cortes, música) mandan sobre todo lo de aquí. Las secciones de abajo siguen siendo el «cómo» de cada fase:
cada agente lee solo la suya.

### Cómo lanza el coordinador a los agentes
- Encargo corto: episodio (`episodios/<NN | Invitado>`), qué fase o qué clip, y los datos que el agente no puede saber
  (ruta del máster en Drive, clips elegidos…). El resto lo lee el agente en sus archivos.
- Agentes largos (productor preparando, editores) con `run_in_background: true`. Para correcciones, al **mismo** agente con
  SendMessage solo en la 1.ª vuelta; desde la 2.ª, un editor nuevo con el proyecto y la revisión (ahorra tokens). Los editores y el revisor pasan `qa_frames.py`.
- Después de cada render: revisor (`fase render, clip NN`). Si da NO APRUEBA en la 1.ª, se corrige y pasa la 2.ª.
  Si la 2.ª tampoco aprueba, **no corregir ni revisar más**: enseñar el render con los fallos pendientes y esperar al usuario.
  Salvo ese caso, al usuario solo le llega el clip aprobado por el revisor: enlace + dudas.
- Con cada informe: `estado.py`, fila en `EPISODIO.md` y en `CANCIONES.md` (valores reales del editor).
- Al cerrar el episodio: analista con las revisiones y las correcciones del cliente.

`E="$HOME/Bolkana/Bolkana Podcast/.claude/skills/bolkana-episodio/scripts"` (siempre entre comillas: la ruta tiene espacios; en el Codespace `~/Bolkana/Bolkana Podcast` enlaza al repo) · `PY=~/Bolkana/Bolkana Podcast/_sistema/tools/whisper-venv/bin/python3`
(con whisper y numpy) · `EP="episodios/<NN | Invitado>"`

## Retomar siempre desde el estado

Cada episodio tiene un `estado.json` con la fase de cada clip. Al empezar o al oír "sigue con el 17" / "¿cómo va?":
```bash
python3 "$E"/estado.py "$EP"
```
Hay que continuar desde lo que falte y no rehacer lo que ya está. Fases de un clip:
`propuesto → elegido → editando → revision → aprobado → ficha → subido` (o `descartado`).

## Fases y puntos de control

| Fase | Quién la hace | Resultado | ✋ Quién decide |
|---|---|---|---|
| 0 · Preparar | Coordinador (carpeta, datos del invitado) + **productor** (máster) | carpeta, máster, `EPISODIO.md`, `equipo/produccion.md` | — |
| 1 · Transcribir | **productor**, en segundo plano | `02_transcripcion/` | — |
| 2 · Guiones | **guionista** → **revisor** | `guiones.md` con ~20 clips + 2 fijos (vinos, pregunta Ibinn) | **El usuario elige 12–15** |
| 3 · Edición | **productor** (corte) + **músico** + 2 **editores** en paralelo → **revisor** por render | `04_renders/final/` | **El usuario revisa cada clip** |
| 4 · Frames para la miniatura | **fotógrafo** (en paralelo con la edición) | `05_miniaturas/frames/` (invitado y Lavin sonriendo) | **El usuario elige y hace la miniatura** |
| 5 · Fichas | **redactor** | `06_pies-de-foto/` (una por clip) | — |
| 6 · Subida | Coordinador (skill bolkana-buffer) + el usuario publica LinkedIn | Buffer (IG, TikTok, YouTube; el jueves de salida, la portada 4:5 en IG) + Linktree (6b) | **El usuario da la carpeta de Drive** |
| 7 · Cierre | **productor** (limpieza, consumo) + **analista** (lecciones) | `_sistema/lecciones.md` | — |

No hay que avanzar a la fase siguiente sin la decisión de los puntos marcados con ✋. Lo que sí se puede hacer es solapar
fases: mientras el usuario revisa los primeros clips, siguen editándose los demás.

### 0 · Preparar
- Si la carpeta no existe: `./_sistema/nuevo-episodio.sh <NN> "<Invitado>" [máster]`. Si existe pero está vacía, el script
  la rellena con la plantilla.
- El máster va en `01_fuente/#NN | Invitado.mp4`. Hay que medirlo con ffprobe (resolución, fps, duración).
- Hay que pedir al usuario **una sola vez para todo el episodio** el nombre completo del invitado, su cargo y su empresa,
  porque los pies de foto y las miniaturas los necesitan. Nunca hay que inventarlos. Se apuntan en `EPISODIO.md`.

### 1 · Transcribir (una vez por episodio)
```bash
"$PY" "$E"/transcribe.py "$EP"        # con run_in_background: tarda bastante con 1 h de audio
```
Genera `podcast_words.json` (palabra a palabra) y `podcast.txt` (por segmentos y con tiempos). Mientras transcribe, se
sacan unos frames del máster para saber dónde se sienta cada hablante y en qué planos sale. Eso se apunta en
`EPISODIO.md` → Hablantes.

### 2 · Guiones (~20 → el usuario elige 12–15)
Ver `references/guiones.md`: criterios, método gancho → retención → recompensa (Alex Hormozi, 11-11-2026), formato y
registro en el estado. Se hace en la sesión principal, que lee la
transcripción completa. Al usuario se le da una tabla corta y se espera a que elija.

### 3 · Edición en paralelo (en el Codespace, desde el #17)
El máster y los proyectos viven en el Codespace; la sesión principal y los agentes lo manejan desde el Mac con
`bash "$E/cs.sh" '<comando>'` (ver `references/agente-clip.md` → «Modo Codespace»). Antes de empezar: `cs.sh 'git pull'`
para que el Codespace tenga las skills del repo, y comprobar disco (`df -h /workspaces`, hacen falta ~8 GB libres).
1. Con los clips elegidos se escribe `03_clips/fragments.json` (rangos de palabra exactos de `guiones.md`) y se crea un
   proyecto por clip copiando `_base` (`cp -a`; cambiar el id de `meta.json`). Se cortan todos de una vez en el Codespace,
   con `nohup` (tarda ~3 min por cada 30 s de clip) y lanzando el script desde un `.sh` propio (nunca `pkill -f` con un
   patrón que aparezca en el comando ssh: se mata a sí mismo):
   `cut_fragments.py --master "../01_fuente/#NN | Invitado.mp4" --words ../02_transcripcion/podcast_words.json --fragments fragments.json --root . --height 1440 --preset fast`
   (`--height 1440` = versión de trabajo de un máster 4K; `--preset fast` ≈ 2× más rápido que `slow`).
2. **Límite de uso del plan (lo que manda de verdad):** cada clip gasta ~10–15 % del límite de 5 h. Con 7 agentes se
   agotó la sesión en minutos. Por defecto **2 agentes a la vez** (4 si hay margen); mirar el uso con `get_usage` en cada
   aviso de un agente y pausar (TaskStop) los más atrasados antes de llegar al tope que diga el usuario. Un agente
   pausado o cortado por el límite conserva su trabajo: se retoma con SendMessage («retoma desde donde lo dejaste;
   el Codespace puede haberse apagado: relanza procesos perdidos»), nunca con un agente nuevo. Si el usuario lo
   autoriza, programar con CronCreate un aviso de un solo uso para retomarlos al reiniciarse el límite.
   Empezar por los clips con más ★; los dos fijos (vinos, Ibinn) al final,
   salvo que el usuario marque otro orden por fecha de publicación (en el #18 fueron antes).
3. Los agentes renderizan **de uno en uno** con `render_queue.sh` en el Codespace (~6 s por segundo de vídeo) y bajan el
   MP4 al Mac **comprobando que el tamaño coincide** (una descarga truncada pareció una «imagen congelada» en el #17).
4. Con cada informe: `estado.py set NN fase=revision proyecto=… dur=… cancion=…`, fila en `EPISODIO.md` y en
   `CANCIONES.md`, y al usuario **solo el enlace del clip** y, si las hay, las dudas que debe escuchar (lo pidió así).
5. **Revisión del usuario.** «Ok» → `aprobado`. Cambios → regla de versiones del `CLAUDE.md`: copiar a `_vN` con
   `rsync -a --exclude media OLD/ NEW/ && cp -al OLD/media NEW/media` (solo los vídeos de `media/` quedan como enlaces
   duros y no duplican GB; el resto se copia de verdad, porque `cat >` reescribe en sitio y tocaría la versión anterior;
   nunca reescribir un vídeo de `media/` con el mismo nombre), cambiar el id de `meta.json`, editar la copia, render al mismo nombre (render_queue guarda el anterior en `_prev/` con
   fecha si ya existe). Agrupar 3–4 clips de cambios pequeños por agente. Para alargar un clip, la sesión principal
   saca los rangos nuevos de `podcast_words.json`, los corta con `cut_fragments.py` en `clip_NN_<slug>_vN` y el agente
   rehace la edición desde el paso 1b.3.
6. **Al terminar cada tanda: parar el Codespace** (`gh codespace stop -c <nombre>`) e informar del consumo. Al pararlo se
   pierden `/tmp` y los procesos en marcha (renders a medias incluidos); el disco se conserva.

### 4 · Miniaturas: aquí solo se sacan los frames
Frame y miniatura **no son lo mismo**. Claude **solo extrae los frames**. La miniatura la hace el usuario después con la
skill **bolkana-podcast-miniaturas**, que no se ejecuta en esta fase salvo que él lo pida. Ejemplo de referencia:
`episodios/16 | Cristina Guzman/05_miniaturas/`.

1. Se sacan del máster, a resolución completa, frames candidatos del **invitado sonriendo** y de **Lavin sonriendo**: cara
   de frente o mirando hacia el centro, nítidos, sin manos delante de la cara y sin la boca a medio hablar. Hay que
   recorrer todo el episodio (las risas suelen estar en los momentos que se marcaron como humor en los guiones) y quedarse
   con unos 5 del invitado y unos 3 de Lavin.
2. Se guardan en `05_miniaturas/frames/` con el nombre `<persona>_<letra>_<mm>m<ss>s[_nota].png`, por ejemplo
   `cristina_A_06m47s.png` o `lavin_B_07m30s_mirando_izq.png`. Se le enseñan al usuario.
3. **El usuario elige** un frame de cada persona y los deja en `05_miniaturas/final/` como `#NN | Frame <Invitado>.png` y
   `#NN | Frame Lavin.png`. Con ellos crea las miniaturas usando bolkana-podcast-miniaturas:
   `#NN | <Invitado> 16-9.png` (YouTube) y `#NN | <Invitado> 4-5.png` (redes). Si lo pide, se le puede proponer una frase
   gancho sacada de los mejores guiones.

### 5 · Fichas de publicación
Ver `references/ficha-publicacion.md`. Hay una por clip aprobado, con los textos de la skill **bolkana-pies-de-foto**:
Instagram, TikTok, título y descripción de YouTube Shorts, y LinkedIn. Al final se le da al usuario un orden sugerido de
publicación.

### 5b · Textos del episodio
Descripciones de YouTube y Spotify, subtítulos .srt y post de LinkedIn del episodio: ver el apartado «Textos del episodio completo» de la skill **bolkana-pies-de-foto**.

### 6 · Subida (skill bolkana-buffer)
El usuario sube los finales a una carpeta de Google Drive y da el enlace; Claude los programa en Buffer con la skill
**bolkana-buffer** (un clip al día en IG, TikTok y YouTube, colaborador de la empresa del invitado en los Reels, portada
en el segundo 2, máximo 10 por canal). LinkedIn lo publica el usuario a mano con el texto de la ficha. Los clips
programados se marcan como `subido`.

### 6b · Linktree del podcast (al publicar el episodio)
Cada episodio nuevo hay que actualizar el Linktree «Bolkana Podcast» (MCP de Bolkana: empresa `bolkana`, página `podcast`,
id 1; `links.bolkana.com/podcast`). Mirar con `linktree_get_page` y cambiar:
- **Escuchar en YouTube** (imagen grande): URL del episodio **y la miniatura 16:9 del episodio nuevo**.
- **Escuchar en Spotify**: URL del episodio nuevo.
- **Apple Podcasts y Amazon Music**: **no se tocan**. Desde el #18 (19-11-2026) apuntan a la página del podcast (no a un
  episodio) para no tener que actualizarlos cada vez:
  Apple `https://podcasts.apple.com/es/podcast/bolkana-podcast/id1841861058?l=en-GB`,
  Amazon `https://music.amazon.es/podcasts/c7927683-e35a-4c01-90d7-ae4d1cadfc53/bolkana-podcast`.
Límites del MCP (comprobados en el #18, 19-11-2026): `linktree_update_link` cambia label, URL e icono, pero **no la imagen**,
y `linktree_add_link` tampoco la admite. Subir la miniatura por `assets_add` exige mandar el archivo en base64 por el chat
(muy caro en uso), así que **la imagen del enlace de YouTube la cambia el usuario a mano** en Bolkana: abrirle el PNG con
`reveal_path` (`05_miniaturas/final/#NN | <Invitado> 16-9.png`) y decirle qué enlace. Claude solo cambia las URLs.

Se puede hacer de forma opcional, si el usuario lo pide: unas semanas después, revisar con `get_aggregated_post_metrics`
de Buffer qué tipo de gancho funcionó mejor y tenerlo en cuenta en los guiones del siguiente episodio.

## Al terminar cada sesión de trabajo
`EPISODIO.md` (tabla de clips y estado), `estado.json` y `CANCIONES.md` tienen que estar al día. El usuario tiene que
poder abrir una sesión nueva, decir "sigue con el 17" y que todo continúe sin explicaciones.
