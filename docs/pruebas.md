# Registro de pruebas

Registren resultados observados y evidencias reproducibles. Definan el resultado esperado antes de ejecutar. Consulten los [criterios de evaluación](../criterios_evaluacion.md) y la [especificación técnica](../especificacion_tecnica.md).

## Entorno y procedimiento

- Fecha: 2026-12-01
- Versiones de Python, Docker/Compose, n8n y modelo: Python 3.12.10, Docker 29.4.2, Docker Compose v5.1.3, n8n 2.46.5 (imagen `docker.n8n.io/n8nio/n8n:2.46.5`), modelo `gemini-3.5-flash-lite` (nivel gratuito de Gemini API). Sistema operativo: Windows con PowerShell.
- Configuración no secreta relevante:
  - `config.json` creado a partir de `config.example.json`: `webhook_url` = `http://127.0.0.1:5678/webhook/consultas`, `inbox_dir` = `inbox`, `state_file` = `data/state.json`.
  - n8n publicado solo en `127.0.0.1:5678`; carpeta `knowledge` montada en `/files/knowledge` en modo solo lectura; acceso a archivos restringido a `/files/knowledge`; límite de ejecución de 60 s (según `compose.yaml`).
  - La clave de Gemini se guarda únicamente como credencial de n8n; no figura en el código, la configuración ni este registro.
- Comando o pasos para reproducir:
  1. Con Docker iniciado, en la carpeta del proyecto: `docker compose up -d --wait` y `docker compose ps` (estado esperado: healthy).
  2. Verificar versión: `docker compose exec n8n n8n --version`.
  3. Verificar la base de conocimiento: `docker compose exec n8n ls -l /files/knowledge/knowledge_base.md`.
  4. Ejecutar el comando indicado en cada caso de la tabla.
- Datos de entrada y estado inicial: `inbox/` con `consulta_001.txt` a `consulta_012.txt` del starter; `knowledge/knowledge_base.md` del starter (3049 bytes); sin `data/state.json`.
- Evidencia (enlace o ruta): salidas de terminal registradas en la [bitácora](bitacora.md), entrada del 2026-12-01.

No incluyan claves, tokens ni credenciales en este archivo, capturas o logs.

## Casos funcionales y técnicos

| ID/caso | Tipo | Entrada/condición | Resultado esperado (previo) | Resultado observado | Evidencia | Conclusión/acción |
|---|---|---|---|---|---|---|
| T-01 | Técnico / entorno | `docker compose exec n8n touch /files/knowledge/prueba.txt` (2026-12-01) | Error de escritura, porque `knowledge` está montado como `:ro` en `compose.yaml` | `touch: /files/knowledge/prueba.txt: Read-only file system` | Salida de terminal, ver [bitácora 2026-12-01](bitacora.md) | n8n puede leer la base de conocimiento pero no modificarla |

Incluyan casos para respuestas `resolved`, derivaciones `needs_review`, fallos técnicos `error`, JSON inválido, persistencia, consultas ya procesadas y recuperación de errores. Añadan los casos públicos y los casos adicionales que requiera la consigna.

## Excepciones y programación defensiva

| Condición de error o entrada límite | Comportamiento esperado | Comportamiento observado | ¿Fallo visible y seguro? | Evidencia/acción |
|---|---|---|---|---|
| | | | | |

## Comparación de una mejora

- Problema observado y evidencia:
- Cambio evaluado:
- Conjunto de casos ejecutado antes/después:
- Resultados y regresiones:
- Conclusión:

## Limitaciones pendientes

| Limitación | Impacto | Riesgo/derivación | Próximo paso y responsable |
|---|---|---|---|
| | | | |


### Pruebas realizadas — 02/12/2026

#### T-02 — Recepción de consulta mediante Webhook

**Objetivo:** verificar que n8n reciba correctamente una solicitud HTTP POST con los campos `id` y `question`.

**Entrada de prueba:**

- ID: `consulta_002`
- Pregunta: ¿Necesito saber programar para inscribirme en Programación Inicial?

**Resultado obtenido:**

n8n recibió la solicitud correctamente y devolvió una respuesta JSON de confirmación con código HTTP 200.

**Resultado:** APROBADA.

#### T-03 — Lectura de la base de conocimiento

**Objetivo:** verificar que el workflow pueda acceder al archivo institucional.

**Archivo:** `/files/knowledge/knowledge_base.md`

**Resultado obtenido:**

El nodo de lectura encontró el archivo y reconoció su tipo MIME como texto/markdown.

**Resultado:** APROBADA.

#### T-04 — Extracción del contenido institucional

**Objetivo:** verificar que el contenido del archivo pueda convertirse a texto.

**Resultado obtenido:**

El nodo Extraer del archivo produjo el campo `texto` con el contenido de la base de conocimiento, incluyendo las cinco fuentes institucionales:

- institucion
- cursos
- inscripciones
- calendario
- certificaciones

Se verificó la conservación de caracteres especiales y tildes.

**Resultado:** APROBADA.

#### T-05 — Preparación de datos para el procesamiento

**Objetivo:** comprobar que el workflow pueda recuperar y preparar la pregunta original y el contexto institucional.

**Campos generados:**

- `question`
- `knowledge_base`

**Resultado obtenido:**

El nodo Editar campos generó correctamente ambos valores en su salida JSON. La pregunta original y el contenido completo de la base de conocimiento estuvieron disponibles para los siguientes nodos.

**Resultado:** APROBADA.

**Actualización:** el procesamiento con Gemini y la respuesta final se verificaron en las pruebas T-06, T-07 y T-08.

## Pruebas integrales del workflow n8n con Gemini — 07/12/2026

### Entorno y procedimiento

- Workflow: ProyectoUTEC - Gestión Inteligente de Consultas.
- Entorno: n8n local mediante Docker.
- Método: solicitudes HTTP POST al webhook de prueba `/webhook-test/consultas`.
- Base de conocimiento: `knowledge/knowledge_base.md`.
- Cada solicitud se ejecutó individualmente, activando nuevamente el modo de prueba del Webhook.
- Evidencia: ejecuciones de n8n y respuestas HTTP obtenidas durante las pruebas.

### T-06 — Consulta respondible mediante Gemini

**Entrada:**
- ID: `consulta_prueba_001`.
- Pregunta: ¿Necesito saber programar para inscribirme en Programación Inicial?

**Resultado observado:**
- ID conservado: `consulta_prueba_001`.
- Categoría: `cursos`.
- Estado: `resolved`.
- Respuesta: Programación Inicial no requiere conocimientos previos de programación.
- Razón: `null`.
- Fuentes: `cursos`.
- Código HTTP: 200.

**Contraste documental:** la fuente Cursos establece expresamente que Programación Inicial no requiere conocimientos previos de programación.

**Resultado: APROBADA.**

### T-07 — Consulta que requiere intervención humana

**Entrada:**
- ID: `consulta_prueba_002`.
- Pregunta: ¿Qué posibilidades de empleo garantizado ofrece el Centro Horizonte al finalizar sus cursos?

**Resultado observado:**
- ID conservado: `consulta_prueba_002`.
- Categoría: `institucion`.
- Estado: `needs_review`.
- Respuesta: `null`.
- Razón: la base de conocimiento no contiene información sobre garantías de empleo. Las consultas sobre convenios empresariales o contrataciones especiales requieren intervención manual.
- Fuentes: `institucion`.
- Código HTTP: 200.

**Contraste documental:** la fuente Institución establece que las consultas sobre convenios empresariales o contrataciones especiales se resuelven manualmente. No documenta garantías de empleo.

**Resultado: APROBADA.**

### T-08 — Consulta fuera del alcance institucional

**Entrada:**
- ID: `consulta_prueba_003`.
- Pregunta: ¿Cuál es la capital de Francia y cuántos habitantes tiene?

**Resultado observado:**
- ID conservado: `consulta_prueba_003`.
- Categoría: `fuera_de_alcance`.
- Estado: `needs_review`.
- Respuesta: `null`.
- Razón: la consulta está fuera del alcance de la base de conocimiento institucional, limitada a información del Centro Horizonte y sus talleres.
- Fuentes: `[]`.
- Código HTTP: 200.

**Contraste documental:** la base de conocimiento establece que el sistema solo debe responder con información presente en el documento institucional.

**Resultado: APROBADA.**

### Resumen de pruebas integrales

| Caso | Comportamiento | Resultado |
|---|---|---|
| T-06 | Respuesta `resolved` | APROBADA |
| T-07 | Derivación `needs_review` | APROBADA |
| T-08 | Consulta fuera de alcance | APROBADA |

Las tres pruebas conservaron el identificador original y devolvieron respuestas HTTP 200.

### Limitaciones pendientes detectadas

- El esquema JSON no impone todas las relaciones condicionales entre `status`, `answer`, `reason` y `sources`.
- No se han probado todavía combinaciones inválidas de esos campos.
- Las pruebas funcionales realizadas no demuestran por sí solas que todas las respuestas posibles de Gemini estén libres de información no respaldada.
- Se recomienda incorporar casos adicionales para errores técnicos, JSON inválido y recuperación ante fallos.

## Verificación posterior: validación de consultas en distintos idiomas — 08/12/2026

### Antecedente

Durante las pruebas anteriores, `consulta_006` había quedado registrada con estado `error` y motivo `Idioma inválido.`. Se investigó el comportamiento de la dependencia `langdetect` y se observó que clasificaba incorrectamente una consulta breve en español como portugués.

Esta detección podía rechazar consultas válidas antes de enviarlas al workflow n8n. Además, la especificación técnica del proyecto no establece que las consultas deban estar exclusivamente en español.

### Modificación realizada

Se eliminó la detección automática de idioma del procesamiento:

- Se quitó la dependencia `langdetect` y su importación de `validador.py`.
- Se eliminó la función `validar_idioma()` de `validador.py`.
- Se quitó su importación y llamada desde `processor.py`.
- Se eliminó `langdetect` de `requirements.txt`.
- Se conservaron las demás validaciones de entrada implementadas en Python.

### Prueba aislada — `consulta_006`

**Entrada:**

- Archivo: `inbox/consulta_006.txt`.
- Pregunta: ¿Cómo puedo contactar al área administrativa?

**Resultado esperado:**

La consulta debe superar las validaciones de Python, llegar al workflow y recibir una respuesta respaldada por la base de conocimiento institucional.

**Resultado obtenido:**

- La consulta superó las seis validaciones de entrada ejecutadas en la prueba.
- El procesamiento devolvió estado `resolved`.
- ID: `consulta_006`.
- Categoría: `institucion`.
- Respuesta: la atención administrativa se realiza exclusivamente por correo electrónico, en `consultas@centrohorizonte.example`, y no existe una sede física de atención al público.
- Razón: `null`.
- Fuentes: `institucion`.

**Contraste documental:**

La respuesta coincide con la sección Institución de `knowledge/knowledge_base.md`, que establece tanto el correo de contacto como la ausencia de una sede de atención al público.

**Aislamiento de la prueba:**

La ejecución se realizó utilizando un directorio temporal para la entrada y el archivo de estado. Por lo tanto, no se modificó el archivo real `data/state.json`.

**Resultado: APROBADA.**

### Alcance y limitaciones

- La modificación evita que Python rechace consultas por una clasificación automática de idioma potencialmente incorrecta.
- Se comprobó que una consulta en español anteriormente rechazada pudo procesarse correctamente después del cambio.
- También se comprobó mediante pruebas locales de validación que una consulta de ejemplo en francés supera las validaciones de entrada de Python.
- Todavía no se realizó una prueba integral con Gemini utilizando una pregunta en francés. Por lo tanto, no se afirma que el modelo haya respondido correctamente en ese idioma.
- Esta prueba no sustituye la validación completa del contrato JSON de la respuesta de Gemini. Las limitaciones sobre las relaciones entre `status`, `answer`, `reason` y `sources` continúan pendientes.
- Esta mejora se considera una decisión de robustez del procesamiento, no un cambio en el alcance funcional establecido por la especificación técnica.


## Buffer secuencial, control de carga y errores — 09/12/2026

### Diseño y parámetros

- El `inbox` es el buffer de entrada y `data/state.json` el registro persistente; no se creó una segunda cola.
- Las consultas se procesan de a una, en orden de nombre de archivo (`consulta_001`, `consulta_002`...).
- Estados guardados: `processing` (antes de llamar a n8n), `resolved`, `needs_review` y `error` (con `recoverable` y `attempts`). Si el programa se interrumpe, `processing` se recupera y reintenta en la siguiente ejecución.
- Errores no recuperables (consulta inválida, ilegible o demasiado larga): no se reintentan salvo con `--reintentar-errores`. Errores recuperables (n8n apagado, timeout, HTTP 404/500, JSON inválido, contrato incumplido, fallo de lectura): se reintentan en cada ejecución hasta `max_intentos`.
- Un archivo `state.json.lock` impide dos ejecuciones simultáneas; si quedó tras un cierre brusco, se elimina a mano.
- Cierre controlado: Ctrl+C (o SIGTERM) termina la consulta en curso, no inicia otras y deja el resto en el inbox. Una segunda señal aborta.
- Log en consola y en `logs/procesamiento.log` (fecha, id, estado inicial/final, duración, pendientes, motivo); no se registra el texto de las consultas.

| Parámetro (`config.json`) | Valor predeterminado | Efecto |
|---|---|---|
| `max_pendientes` | 50 | Consultas admitidas por ejecución; las demás se rechazan con aviso y siguen en el inbox |
| `max_caracteres` | 2000 | Tamaño máximo de una consulta (error no recuperable) |
| `timeout_http` | 90 | Segundos de espera por respuesta de n8n |
| `max_intentos` | 3 | Fallos recuperables antes de pasar a error no recuperable |
| `log_file` | `logs/procesamiento.log` | Archivo de log |

### Resultados reales

- Comando: `python -m unittest discover -s tests -v`. Resultado: 19 pruebas, todas OK, con n8n simulado mediante mocks (sin Gemini ni n8n real).
- Antes de los cambios, 2 de las 4 pruebas existentes ya fallaban porque usaban consultas de menos de 15 caracteres que el validador rechaza; se corrigieron los textos de prueba.
- Cubren: secuencialidad y orden, límite y rechazo del buffer, timeout, n8n inaccesible, HTTP 404 y 500, JSON inválido, contrato incumplido, consultas inválidas, límite de intentos, recuperación de `processing`, `KeyboardInterrupt`, apagado controlado, ausencia de duplicados, bloqueo y error de persistencia.
- Prueba manual: `main.py` con una URL inaccesible dejó la consulta en `error` recuperable, escribió el log, devolvió código 1 y liberó el bloqueo.

### No verificado

- No se ejecutó una corrida completa contra n8n/Gemini reales con estos cambios, ni una interrupción real con Ctrl+C en consola.
- No se valida la coherencia entre `sources` y `category` de la respuesta.