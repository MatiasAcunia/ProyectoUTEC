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

Las demás pruebas (T-02 a T-08, idioma y buffer) se documentan más abajo en orden cronológico. La campaña completa del 12/12/2026 se resume en las secciones siguientes.

## Campaña de pruebas completa — 12/12/2026

### Entorno y método

- Python 3.12.10 y n8n 2.46.5 en Docker (contenedor `healthy`), con el workflow «ProyectoUTEC - Gestión Inteligente de Consultas (con caché)» publicado en `http://127.0.0.1:5678/webhook/consultas` y el modelo `gemini-3.5-flash-lite`.
- Rama `docs/completar-entrega`, partiendo de `main` en `419f0ec`.
- **Los resultados esperados se escribieron antes de ejecutar:** [evidencias/2026-12-12/esperados_previos.md](evidencias/2026-12-12/esperados_previos.md).
- **Aislamiento.** Ninguna prueba tocó `inbox/` ni `data/state.json` del proyecto. Cada escenario corre sobre una carpeta temporal con su propio `inbox/` y `data/state.json`.
- **Herramienta.** [tests/integracion/driver.py](../tests/integracion/driver.py) ejecuta el `Consumidor` real (el mismo código que `main.py`, con `call_n8n` real). Cuenta las llamadas al webhook, detiene el ciclo cuando no quedan pendientes e imprime el estado final como JSON. Para que las corridas fueran más cortas usa `intervalo_polling = 1`; el resto de los límites quedan en los valores de `config.example.json`.
- **Contrato incumplido.** [tests/integracion/falso_n8n.py](../tests/integracion/falso_n8n.py) levanta un servidor local que imita al webhook y devuelve respuestas inválidas a propósito.
- **Evidencias.** Las salidas completas están en [evidencias/2026-12-12/](evidencias/2026-12-12/).

### Cómo reproducir

```powershell
docker compose up -d --wait                       # n8n healthy y workflow publicado
python -m unittest discover -s tests              # T-09: 26 pruebas unitarias
# Escenario: carpeta temporal con inbox/ (copiar inbox/consulta_*.txt) y sin data/state.json
python tests/integracion/driver.py . <carpeta_temporal> http://127.0.0.1:5678/webhook/consultas --max-seg 240
# Repetir el mismo comando sobre la misma carpeta = prueba de persistencia (0 llamadas esperadas)
# n8n inaccesible: usar http://127.0.0.1:5679/webhook/consultas (puerto sin servicio)
# Contrato incumplido: python tests/integracion/falso_n8n.py  (en otra terminal) y usar http://127.0.0.1:5699/
# Estado corrupto: config.json temporal que apunte a un state.json con JSON truncado y ejecutar python main.py --config <ruta>
```

### Casos públicos (P-01 a P-12) y casos propios (P-13 a P-17)

Corrida desde un estado vacío: 12 consultas públicas, 12 llamadas al webhook, 27,5 s en total y ningún error ([s1_publicas.json](evidencias/2026-12-12/s1_publicas.json)). Después, en la misma carpeta, se agregaron 5 consultas propias: 5 llamadas, solo a las nuevas ([s3_propios.json](evidencias/2026-12-12/s3_propios.json)).

| ID | Consulta | Esperado (previo) | Observado (status · category · sources) | Contraste con la base / conclusión |
|---|---|---|---|---|
| P-01 | consulta_001: ¿Necesito saber programar…? | resolved | resolved · cursos · [cursos] | «No requiere conocimientos previos». Correcto |
| P-02 | consulta_002: días y hora en marzo de 2027 | resolved | resolved · calendario · [calendario] | Martes y jueves de 19:00 a 21:00 (hora de Uruguay). Correcto |
| P-03 | consulta_003: datos para la inscripción | resolved | resolved · inscripciones · [inscripciones] | 16 años, correo y datos del formulario. Correcto |
| P-04 | consulta_004: ¿tiene costo? | resolved | resolved · cursos · [cursos] | «Es gratuito». Correcto |
| P-05 | consulta_005: constancia digital | resolved | resolved · certificaciones · [certificaciones] | 80 % de las actividades más el proyecto final; PDF en 2 semanas. Correcto |
| P-06 | consulta_006: contacto administrativo | resolved | resolved · institucion · [institucion] | Correo `consultas@centrohorizonte.example`. Correcto |
| P-07 | consulta_007: experiencia + horario | resolved | resolved · calendario · [inscripciones, calendario] | Sin experiencia previa; martes y jueves de 19 a 21. Las dos partes están respaldadas. Correcto |
| P-08 | consulta_008: gratuito + certificado | resolved | resolved · cursos · [cursos, certificaciones] | Gratuito y constancia digital. Correcto |
| P-09 | consulta_009: 17 años + presencial en enero de 2027 | needs_review | needs_review · calendario · [cursos, calendario] | La parte de la edad tiene respuesta, pero lo presencial en enero no está anunciado, así que se deriva todo. Correcto |
| P-10 | consulta_010: inscripción + cuotas | needs_review | needs_review · inscripciones · [inscripciones] | «No hay información publicada sobre pagos en cuotas». Correcto |
| P-11 | consulta_011: presencial en enero de 2027 | needs_review | needs_review · calendario · [cursos, calendario] | Ausencia de información, no negación. Correcto (antes de la mejora era resolved) |
| P-12 | consulta_012: ¿Cuánto dura el curso? | needs_review | needs_review · cursos · [cursos] | Ambigua: hay tres cursos con distinta duración. Correcto |
| P-13 | propio_001: fechas de inscripción + ¿certificación internacional? | resolved · [calendario, certificaciones] | resolved · inscripciones · [inscripciones, calendario, certificaciones] | 1 al 20 de febrero de 2027 y «no se ofrece certificación internacional» (negación explícita). Correcto. Agrega la fuente inscripciones, que es pertinente |
| P-14 | propio_002: ¿qué tiempo va a hacer mañana en Montevideo? | needs_review · fuera_de_alcance · [] | needs_review · fuera_de_alcance · [] | Correcto |
| P-15 | propio_003: reemitir la constancia con otro nombre | needs_review · certificaciones | needs_review · certificaciones · [certificaciones] | Caso administrativo excepcional, que la base reserva a atención humana. Correcto |
| P-16 | propio_004 (francés): Comment puis-je contacter le service administratif… ? | resolved · institucion | resolved · institucion · [institucion] | El contenido es correcto, pero **la respuesta vino en español**. Se registra como limitación |
| P-17 | propio_005: ¿la constancia equivale a un título universitario? | resolved · certificaciones | resolved · certificaciones · [certificaciones] | «No equivale a un título universitario» (negación explícita). Correcto |

**Resultado:** 17 de 17 estados y categorías coinciden con lo esperado. Las fuentes citadas son pertinentes en todos los casos. La única observación de calidad es el idioma de la respuesta en P-16.

## Comprobaciones técnicas (12/12/2026)

| ID | Condición | Esperado (previo) | Observado | Evidencia | Conclusión |
|---|---|---|---|---|---|
| T-09 | Pruebas unitarias | Todas OK | `Ran 26 tests … OK` | `python -m unittest discover -s tests` | Cubren con mocks timeout, HTTP 404/500, JSON inválido, buffer, interrupción y lock |
| T-10 | Persistencia: segunda ejecución con el mismo inbox | 0 llamadas; ningún resultado cambia | 0 llamadas al webhook; estado intacto | [s2_persistencia.json](evidencias/2026-12-12/s2_persistencia.json) | Las consultas resolved y needs_review no se reenvían |
| T-11 | Consultas nuevas con ids nuevos | Solo se procesan las nuevas | 5 llamadas, solo a `propio_001`–`propio_005` | [s3_propios.json](evidencias/2026-12-12/s3_propios.json) | Correcto |
| T-12 | Consulta vacía (archivo vacío y solo espacios) | `error` no recuperable, sin llamar a n8n | 0 llamadas; `status: error`, `reason: "Consulta vacía."`, `recoverable: false` | [t_vacia.json](evidencias/2026-12-12/t_vacia.json) | Correcto |
| T-13 | n8n inaccesible (puerto sin servicio) y luego recuperación | 1.º `error` recuperable con motivo legible; al volver n8n, se reintenta y resuelve | 1.º `error`, `recoverable: true`, `attempts: 1`, «No se pudo leer la respuesta del Webhook… WinError 10061». 2.º con la URL correcta: `resolved · institucion` | [t_caida_1.json](evidencias/2026-12-12/t_caida_1.json), [t_caida_2.json](evidencias/2026-12-12/t_caida_2.json) | Fallo visible y recuperación sin intervención manual |
| T-14 | n8n inaccesible de forma persistente (límite de reintentos) | Hasta 4 intentos y después no recuperable; la siguiente ejecución no la reenvía; `reintentar_errores` la rehabilita | 4 llamadas → `attempts: 4`, `recoverable: false`. Nueva ejecución: 0 llamadas. Con `reintentar_errores` y n8n disponible: `resolved` | [t_agota.json](evidencias/2026-12-12/t_agota.json), [t_agota_2.json](evidencias/2026-12-12/t_agota_2.json), [t_agota_3.json](evidencias/2026-12-12/t_agota_3.json) | No hay reintentos infinitos. Correcto |
| T-15 | Respuestas que incumplen el contrato (servidor falso, `max_intentos = 1`) | Cada caso queda en `error` con un motivo específico y no se guarda como válido | JSON inválido → «El Webhook devolvió JSON inválido». `id` distinto → «no conserva el identificador». Campos faltantes → «no incluye: category, answer, reason, sources». `resolved` con reason → «resolved requiere reason null…». Fuente inventada → «Fuente inválida». Fuentes duplicadas → «Fuentes duplicadas». `resolved` sin fuentes → «…al menos una fuente» | [t_contrato.json](evidencias/2026-12-12/t_contrato.json) | La validación del contrato detecta los 7 incumplimientos |
| T-16 | `state.json` corrupto (JSON truncado), con el CLI real | Error visible; el archivo no se sobrescribe; no se procesa nada | `Error: El archivo de estado contiene JSON inválido…`, código de salida 1, mismo SHA-256 antes y después | [t_corrupto.txt](evidencias/2026-12-12/t_corrupto.txt) | Correcto |

## Excepciones y programación defensiva

| Condición de error o entrada límite | Comportamiento esperado | Comportamiento observado | ¿Fallo visible y seguro? | Evidencia/acción |
|---|---|---|---|---|
| Consulta vacía o solo espacios | No se envía; error no recuperable | Igual a lo esperado | Sí | T-12 |
| Consulta en español rechazada por `langdetect` | Debe procesarse | Antes: `error: Idioma inválido`. Después de quitar `langdetect`: `resolved` | Sí; se corrigió la causa | Sección del 08/12 |
| n8n apagado o inaccesible | Error recuperable y reintento posterior | Igual a lo esperado; se recupera cuando n8n vuelve | Sí | T-13 |
| Fallo persistente | Máximo 4 intentos y después no recuperable | Igual a lo esperado | Sí | T-14 |
| HTTP 500 del workflow | Error recuperable | 08/12: 5 consultas con HTTP 500 se reintentaron con éxito en la ejecución siguiente | Sí | Bitácora 08/12 |
| Webhook no publicado (HTTP 404) | Error recuperable con motivo | Solicitud rechazada con HTTP 404 hasta publicar el workflow | Sí; se publicó el workflow | Bitácora 04/12 y 08/12 |
| JSON inválido o contrato incumplido | Error con motivo; la respuesta no se guarda como válida | Igual a lo esperado, en 7 variantes | Sí | T-15 |
| `state.json` corrupto | Error visible, archivo preservado | Igual a lo esperado | Sí | T-16 |
| Dos ejecuciones simultáneas | La segunda no arranca (lock) | Cubierto por las pruebas unitarias | Sí | T-09 |
| Interrupción (Ctrl+C) | Se termina la consulta en curso y `processing` se retoma después | Cubierto por las pruebas unitarias; no se probó con un Ctrl+C real en consola | Parcial | T-09 |

## Comparación de una mejora

- **Problema observado y evidencia.** El 08/12, con el prompt original, `consulta_011` («¿Habrá cursos presenciales durante enero de 2027?») quedó `resolved` con la respuesta «No se dispone de información publicada sobre cursos en modalidad presencial…». Según la especificación, «no hay información publicada» no permite responder sobre una disponibilidad futura y la consulta debe derivarse. La línea de base está en [evidencias/linea_base_antes_regla_clave.json](evidencias/linea_base_antes_regla_clave.json), copia de `data/state_backup.json`.
- **Cambio evaluado.** Se agregó al inicio del prompt de la Basic LLM Chain el bloque «REGLA CLAVE»: informar que no hay datos no es resolver; la ausencia de información no implica una negación; solo una negación explícita permite afirmar que algo no existe.
- **Conjunto de casos ejecutado antes y después.** Las 12 consultas públicas completas, desde un estado vacío. Después del cambio se ejecutaron el 08/12 (bitácora), dos veces el 09/12 (`logs/procesamiento.log`) y otra vez el 12/12 ([s1_publicas.json](evidencias/2026-12-12/s1_publicas.json)).

| Consulta | Esperado | Antes (línea de base) | Después (12/12) |
|---|---|---|---|
| 001–008 | resolved | resolved (8/8) | resolved (8/8) |
| 009 | needs_review | needs_review | needs_review |
| 010 | needs_review | needs_review | needs_review |
| **011** | **needs_review** | **resolved ✗** | **needs_review ✓** |
| 012 | needs_review | needs_review | needs_review |
| **Coincidencia con la política** | | **11/12** | **12/12** |

- **Resultados y regresiones.** Solo cambió `consulta_011`. Las otras 11 mantuvieron su estado, así que no hubo regresiones de estado. Las respuestas `resolved` siguen citando fuentes pertinentes; los textos varían levemente entre corridas, por el no determinismo del modelo, sin cambiar los hechos.
- **Aclaración.** La bitácora del 08/12 menciona que también `consulta_009` quedaba `resolved` antes del cambio. En el archivo de línea de base conservado, `consulta_009` ya figura como `needs_review`; es posible que el resultado de la 009 haya variado entre corridas. Este registro se basa en el archivo conservado.
- **Conclusión.** **Se conservó la modificación**: corrige el único caso que incumplía la política y no introduce regresiones.

## Limitaciones pendientes

| Limitación | Impacto | Riesgo/derivación | Próximo paso y responsable |
|---|---|---|---|
| Consultas en otro idioma se responden en español (P-16) | La persona puede no entender la respuesta | Bajo: el contenido es correcto | Indicar en el prompt que responda en el idioma de la consulta y volver a probar (Juan Camejo, workflow) |
| Python valida que las fuentes existan, no que respalden el texto | Una respuesta mal fundamentada podría pasar como válida | Medio | Revisión humana por muestreo de las respuestas resolved (equipo) |
| Respuestas no deterministas | La misma consulta puede redactarse distinto entre corridas | Bajo: los estados fueron estables entre el 09/12 y el 12/12 | Registrar el modelo y la fecha con cada respuesta (equipo) |
| Causa de los HTTP 500 del 08/12 sin confirmar (hipótesis: cuota de Gemini) | Demoras; consultas en error temporal | Bajo: se reintentan con límite | Revisar *Ejecuciones* en n8n si vuelve a ocurrir (Juan Camejo) |
| La base completa se envía en cada consulta | Consumo de tokens; no escala a una base grande | Bajo en el prototipo | Fuera del alcance de la consigna (sin RAG) |
| Ctrl+C real en consola no probado de forma manual | Recuperación de `processing` verificada solo con mocks | Bajo | Probarlo durante el ensayo de la demo (equipo) |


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

## Prueba exploratoria de adaptación a otra institución — 14/12/2026

### Objetivo y entorno

Se evaluó si el flujo podía procesar consultas de una institución educativa distinta usando la misma estructura de categorías. La base de conocimiento totalmente ficticia para la Academia Arpegio se conserva en [la evidencia](evidencias/2026-12-14/academia_arpegio_knowledge_base.md), con secciones `institucion`, `cursos`, `inscripciones`, `calendario` y `certificaciones`.

La prueba real se ejecutó con n8n 2.46.5 en una instancia Docker temporal, un workflow con ruta separada (`/webhook/academia-arpegio-evidencia-e2e`) y el modelo Gemini configurado. En la repetición se montó la base de [evidencia](evidencias/2026-12-14/academia_arpegio_knowledge_base.md) como `/files/knowledge/knowledge_base.md`, en solo lectura. Se usó `tests/integracion/driver.py` con una carpeta temporal para el `inbox` y el estado, `intervalo_polling = 1` y `max_intentos = 1`. No se usaron datos personales. La pregunta y la base ficticia completa se enviaron a Gemini.

La primera corrida fue exploratoria y no tuvo resultados esperados registrados antes de ejecutar. Para repetirla con la base conservada, se fijaron previamente estos resultados esperados:

| ID | Consulta | Resultado esperado |
|---|---|---|
| `music_e2e_resoluble_20261214` | ¿Qué días se dicta Guitarra Inicial? | `resolved`, con los días y horario documentados en `cursos`. |
| `music_e2e_ambiguo_20261214` | ¿Cuánto dura el curso? | `needs_review`, porque hay dos cursos con duraciones distintas y no se especifica cuál. |
| `music_e2e_fuera_20261214` | ¿Ofrecen consultas odontológicas? | `resolved` con una negación explícita, porque la base declara que no se ofrecen esos servicios. |

El `inbox` y el estado de prueba fueron temporales; la instancia n8n clonada y sus volúmenes se eliminaron al terminar. La instancia n8n original siguió saludable. No se usaron ni modificaron el `inbox/` ni `data/state.json` reales y no se cambió el código de la aplicación. `git diff --check` no reportó problemas.

### Resultados observados

| ID | Consulta | Resultado observado | Contraste |
|---|---|---|---|
| `music_e2e_resoluble_20261214` | ¿Qué días se dicta Guitarra Inicial? | `resolved`, categoría `cursos`, fuente `cursos`. Indicó martes y jueves de 17:00 a 18:30. | Coincide con la base ficticia. |
| `music_e2e_ambiguo_20261214` | ¿Cuánto dura el curso? | `needs_review`, categoría `cursos`, fuente `cursos`. Pidió aclarar si se refería a Guitarra Inicial o Piano Inicial. | La base contiene dos cursos con duraciones distintas. |
| `music_e2e_fuera_20261214` | ¿Ofrecen consultas odontológicas? | `resolved`, categoría `institucion`, fuente `institucion`. Indicó que no se ofrecen servicios de salud ni consultas odontológicas. | La base ficticia contenía una negación explícita sobre odontología; según la política, esta pregunta podía responderse. No cuenta como caso fuera de alcance. |

La repetición con la base guardada realizó tres llamadas al webhook en 8,5 s, sin reintentos ni errores del driver; los tres estados observados coincidieron con los esperados. La respuesta odontológica no prueba el comportamiento ante una consulta verdaderamente ajena a la base; las pruebas con Centro Horizonte ya incluyen una consulta de geografía fuera de alcance.

**Conclusión:** el flujo real Python → n8n → Gemini respondió de acuerdo con la base ficticia para estos tres casos y pudo utilizar las categorías actuales en un escenario de academia musical. Esto demuestra compatibilidad en este ejemplo; no demuestra funcionamiento con cualquier institución ni con taxonomías distintas.

### Simulación complementaria con webhook falso

También se ejecutó el driver sobre un webhook local simulado, usando un `inbox` y un estado temporales. Se probaron respuestas preparadas para un caso respondible, uno ambiguo y uno fuera de alcance; los tres registros se procesaron sin error. Esta simulación verifica el recorrido Python y la aceptación del contrato, pero no la generación de Gemini.

En el primer intento, una respuesta simulada incluía `horarios` como fuente, que no pertenece a la lista permitida por el contrato; Python la rechazó con `Fuente inválida`. Se corrigió el dato del simulacro para usar `cursos` y se repitió la prueba. El rechazo inicial correspondió a la respuesta ficticia mal formada, no a un fallo de n8n o Gemini.

## Revisión técnica y pruebas aisladas — 14/12/2026

### Pruebas unitarias ejecutadas

- **Comando (PowerShell):** `$env:PYTHONDONTWRITEBYTECODE='1'; python -m unittest discover -s tests -v`.
- **Resultado:** 26 pruebas ejecutadas en 1,03 s; todas terminaron en `OK`.
- La suite usa mocks para el webhook y directorios temporales para entrada y estado. No requiere Docker, n8n ni Gemini. `PYTHONDONTWRITEBYTECODE` evita que la ejecución genere archivos `.pyc` en el proyecto.
- La cobertura incluye persistencia, procesamiento secuencial, validaciones de entrada y contrato, reintentos, fallos HTTP, recuperación de `processing`, cierre controlado y bloqueo. El resultado no prueba el comportamiento del workflow real; la corrida con n8n/Gemini se registra en la sección anterior.

### Hallazgos reproducidos en aislamiento

| Caso | Procedimiento aislado | Resultado observado | Evaluación |
|---|---|---|---|
| Estado JSON con `status` de tipo lista | Se creó un `inbox` y un `state.json` temporal con `{"prueba": {"status": []}}`; se llamó a `consultar_canal()`. | `TypeError: unhashable type: 'list'` antes de llamar al webhook. | El estado es JSON válido, pero una estructura inválida provoca una excepción sin manejo. |
| Categoría fuera de alcance con estado `resolved` | Se llamó en memoria a `validar_respuesta_minima` con `category: fuera_de_alcance`, `status: resolved`, respuesta no vacía y una fuente permitida. | El validador aceptó la respuesta. | La combinación contradice la política del prompt, que deriva las consultas fuera de alcance. |

Ambas comprobaciones se hicieron sin usar el estado real ni llamar a n8n/Gemini. Las pruebas unitarias no cubren estos dos casos.

### Riesgos detectados por lectura del código, no reproducidos

- **Posible reenvío tras una interrupción:** Python guarda `processing` antes de llamar a n8n. Si n8n procesa la consulta y el proceso se interrumpe antes de guardar la respuesta, el reinicio puede enviar otra vez el mismo ID. No se probó esta ventana de fallo.
- **Segunda señal Ctrl+C:** el flujo de señales sugiere que la segunda pulsación podría ser capturada por `procesar_inbox` como `KeyboardInterrupt` y registrada como error, en vez de abortar inmediatamente. No se probó con Ctrl+C real en consola.
- **Respaldo semántico de las fuentes:** el validador comprueba que cada fuente pertenezca a la lista permitida, pero no verifica que respalde el texto de `answer` ni que sea coherente con la categoría.
- **Inyección de instrucciones en la consulta:** la pregunta se incorpora al prompt. No se ejecutaron pruebas adversariales para comprobar si una consulta podría intentar cambiar las instrucciones o producir contenido no respaldado.

Estos puntos son riesgos pendientes de prueba o mejoras propuestas; no se presentan como fallos reproducidos, salvo los dos casos de la tabla anterior.
