# Equipo de agentes del podcast (16-11-2026)

**Por qué:** un solo chat que transcribe, escribe guiones, edita 15 clips, elige música, revisa y redacta se satura de contexto
y pierde calidad. Ahora cada agente tiene una función y lee solo su parte. Es el mismo modelo que «En un minuto».

Los agentes están en `.claude/agents/`: **productor, guionista, músico, editor, revisor, fotógrafo, redactor y analista**.
El **coordinador** es el chat principal con la skill `bolkana-episodio`. Lanza a los agentes, enseña cosas al usuario y es el
**único** que escribe `EPISODIO.md`, `estado.json` y `_sistema/musica/CANCIONES.md`. Buffer y Brevo también los lleva el
coordinador, porque son acciones externas y necesitan el OK del usuario.

| Agente | Modelo | Función |
|---|---|---|
| coordinador | Sonnet en el día a día (Opus para decisiones gordas) | dirige, habla con el usuario, lleva el estado, Buffer y Brevo |
| productor | Sonnet | Codespace: máster, transcripción, hablantes, cámaras, corte de fragmentos y cierre |
| guionista | **Opus** | ~20 guiones + 2 fijos (método Hormozi) |
| músico | Sonnet | canción y tramo de todos los clips elegidos de una vez |
| editor | **Opus** | un clip, de principio a fin; 2 a la vez por el límite de uso |
| revisor | Sonnet (Opus solo para guiones, con `model: opus`) | revisa los guiones y cada render: primero `qa_frames.py` (todos los fotogramas), luego lo que el script no ve |
| fotógrafo | Sonnet | frames del invitado y de Lavin sonriendo |
| redactor | Sonnet | fichas de publicación y newsletter (json + html) |
| analista | Sonnet | revisiones, correcciones y métricas → `_sistema/lecciones.md` |

El modelo de cada agente está fijado en la línea `model:` de su archivo. No se cambia sin preguntar al usuario.

## Cómo se comunican
Los agentes no hablan entre sí. El coordinador los lanza y les pasa el relevo con archivos. Los archivos internos van en
`episodios/<NN | Invitado>/equipo/`:

| Archivo | Lo escribe | Lo leen |
|---|---|---|
| `equipo/produccion.md` | productor | todos los del episodio |
| `guiones.md` (raíz del episodio) | guionista | revisor, productor, músico, editor, fotógrafo |
| `equipo/revision-guiones.md` | revisor | guionista (para corregir), analista |
| `03_clips/fragments.json` + proyectos | productor | editor |
| `equipo/musica.md` | músico | editor, redactor, coordinador |
| render en `04_renders/final/` + informe | editor | revisor, coordinador |
| `equipo/revision-clip_NN.md` | revisor | editor (para corregir), analista |
| `05_miniaturas/frames/` | fotógrafo | usuario |
| `06_pies-de-foto/`, `newsletter.json/.html` | redactor | coordinador (Buffer, Brevo) |
| `_sistema/lecciones.md` | analista (y el usuario a mano) | **todos**, al empezar |

## Flujo de un episodio
1. **Coordinador:** `nuevo-episodio.sh` y pedir al usuario cargo, empresa, Instagram de la empresa y dónde está el máster en Drive.
2. **Productor (preparar):** máster en el Codespace, transcripción, hablantes y cámaras → `equipo/produccion.md`.
3. **Guionista** → `guiones.md`. Después, **revisor (guiones)**. Si da NO APRUEBA, corrige el guionista.
4. ✋ **El usuario elige 12–15.** El coordinador registra en `estado.json` los elegidos y los descartados.
5. A la vez: **productor (cortar)**, **músico** → `equipo/musica.md` y **fotógrafo** → frames (✋ el usuario elige y hace la miniatura).
6. **Editores, 2 a la vez**, de más ★ a menos y los 2 fijos al final. Después de cada render, **revisor (render)**.
   Si da NO APRUEBA, corrige el mismo editor solo en la 1.ª vuelta; a partir de la 2.ª (o si ya lleva muchas llamadas) un **editor nuevo** con solo el proyecto y `equipo/revision-clip_NN.md` (SendMessage al viejo arrastra todo su historial y cuesta mucho más). Como máximo 2 revisiones: si la 2.ª no
   aprueba, no se corrige ni se revisa más sin el OK del usuario (se le enseña el render con los fallos pendientes).
7. ✋ **El usuario revisa cada clip** (solo recibe el enlace y las dudas). Si pide cambios (agrupados en un solo mensaje), los hace un
   editor nuevo con la regla `_vN` y el informe del anterior como contexto.
8. **Redactor:** fichas de los aprobados y newsletter. **Coordinador:** Buffer (skill bolkana-buffer) y borrador en Brevo, con OK del usuario.
9. **Productor (cerrar)** y **analista** (revisiones y correcciones del episodio; las métricas, unas semanas después).

## Límite de uso (plan Pro)
- Lo que más gasta es el editor en Opus (~10–15 % del límite de 5 h por clip). Por eso van **2 editores a la vez**.
- El coordinador mira `get_usage` en cada aviso de un agente y para (TaskStop) al más atrasado antes del tope que diga el
  usuario. Lo retoma con SendMessage cuando se reinicia el límite.
- El revisor es ligero a propósito: mira fotogramas y los números del informe, no vuelve a ver el clip entero.

## Cómo aprenden
Con `_sistema/lecciones.md`: corta, con evidencia y leída por todos. El usuario puede añadir líneas a mano. Cuando una lección
está confirmada y es de oficio (p. ej. una corrección del cliente), el analista propone subirla a la skill correspondiente.
