# Diseño y acuerdos técnicos

Este documento describe el diseño implementado y las decisiones del equipo. La [especificación técnica](../especificacion_tecnica.md) define el contrato y la política de estados. La evidencia de cada decisión está en la [bitácora](bitacora.md) y en el [registro de pruebas](pruebas.md).

## Problema, alcance y límites

- **Problema que aborda el prototipo.** Centro Horizonte (institución ficticia) recibe consultas sobre cursos, inscripciones, horarios y constancias. El equipo administrativo necesita separar las consultas que se pueden responder con la documentación disponible de las que requieren intervención humana. El prototipo lee consultas desde archivos de texto y las procesa. Si la base de conocimiento respalda una respuesta, la entrega; si no, deriva la consulta a revisión humana. Los resultados se conservan entre ejecuciones.
- **Usuarios previstos.** El personal administrativo del centro, que revisa los resultados en `data/state.json` y atiende las consultas en estado `needs_review`. Las personas que consultan no interactúan con el sistema de forma directa.
- **Información autorizada para responder.** Únicamente `knowledge/knowledge_base.md`, que tiene cinco secciones: `institucion`, `cursos`, `inscripciones`, `calendario` y `certificaciones`. Todos los datos son sintéticos.
- **Límites y casos que requieren atención humana:**
  - falta información, por ejemplo pagos en cuotas o cursos presenciales en enero de 2027;
  - la consulta es ambigua, por ejemplo «¿Cuánto dura el curso?», cuando hay tres cursos;
  - el tema está fuera de alcance;
  - la base reserva la gestión a una persona: convenios empresariales y casos excepcionales de constancias.

  Quedan fuera del prototipo la interfaz gráfica, el envío de correos, las bases de datos externas, RAG, embeddings y el despliegue público.

## Recorrido de una consulta

`inbox/*.txt` → Python → webhook de n8n → Gemini → n8n → Python → `data/state.json`

```text
inbox/consulta_006.txt
   │  (id = nombre del archivo sin extensión)
   ▼
Python: main.py → consumidor.py (polling cada 15 s, cola ≤ 20, de a una)
   │  valida la entrada (validador.py) ─── inválida ──► state.json: error, no se envía
   │  POST {"id", "question"}  (http_client.call_n8n)
   ▼
n8n: Webhook → Leer caché → ¿Está en caché? ─ no ─► Read/Write Files → Extract from File → Guardar en caché
                                   │ sí                                                       │
                                   └───────────────────────► Edit Fields ◄─────────────────────┘
                                                             │ (question + knowledge_base)
                                                             ▼
                                   Basic LLM Chain + Gemini 3.5 flash-lite + Structured Output Parser
                                                             ▼
                                   Respond to Webhook: { id del Webhook, ...salida del modelo }
   ▼
Python: processor.py valida el contrato (6 campos y coherencia)
   │  válido ──► state.json: resolved | needs_review (no se vuelve a enviar)
   └ fallo ────► state.json: error (recoverable, attempts) → se reintenta hasta max_intentos
```

- **Responsabilidad del procesador Python** (`main.py`, `consumidor.py`, `processor.py`, `validador.py`, `persistencia.py`):
  - leer la configuración y el inbox, y usar el nombre del archivo como identificador;
  - validar la entrada (vacía, demasiado corta o larga, texto sin sentido) sin enviarla a n8n;
  - enviar cada consulta con `call_n8n` y validar el contrato de la respuesta;
  - persistir el diccionario de estados;
  - reintentar los errores técnicos con un límite.

  Python no conoce la clave de Gemini.
- **Responsabilidad del workflow n8n** (`n8n/workflow-consultas.json`, workflow «ProyectoUTEC - Gestión Inteligente de Consultas (con caché)»):
  - recibir `{id, question}` por el Webhook (`POST /webhook/consultas`);
  - leer `/files/knowledge/knowledge_base.md` (con caché de 1 h) y extraer su texto;
  - incorporar el documento completo al prompt;
  - llamar a Gemini con salida estructurada y devolver el contrato por el Webhook.

  El `id` se toma del Webhook y no lo genera el modelo.
- **Responsabilidad de Gemini** (`gemini-3.5-flash-lite`): clasificar el tema y decidir entre `resolved` y `needs_review` según la política del prompt. Redacta `answer` o `reason` y cita las secciones usadas en `sources`.
- **Fuente de conocimiento y evidencias.** La base se monta en solo lectura en el contenedor (`./knowledge:/files/knowledge:ro`, prueba T-01) y el acceso de n8n está restringido a esa carpeta (`N8N_RESTRICT_FILE_ACCESS_TO`). Las respuestas se contrastaron con la base en [pruebas](pruebas.md).
- **Persistencia e identificación de consultas.** `data/state.json` es un diccionario indexado por `id`. Python guarda el estado `processing` antes de llamar a n8n y lo reemplaza por el resultado o por un `error`. La escritura es atómica: archivo temporal más reemplazo. Un `state.json.lock` impide dos ejecuciones simultáneas. Para una prueba nueva se usa un identificador nuevo, nunca el contenido modificado de una consulta finalizada.
- **Diagrama o enlace.** El diagrama de arriba y la diapositiva «Workflow n8n» de la [presentación](../presentacion/README.md).

### Cómo se aplica la política en los casos de la consigna

| Caso | Ejemplo real | Comportamiento | Evidencia |
|---|---|---|---|
| Consulta respondible con la documentación | `consulta_006`: «¿Cómo puedo contactar al área administrativa?» | `resolved`, `answer` con el correo institucional, `sources: ["institucion"]` | P-06 en [pruebas](pruebas.md) |
| Consulta ambigua o sin información suficiente | `consulta_012`: «¿Cuánto dura el curso?»; `consulta_011`: presencial en enero de 2027 | `needs_review`. `reason` explica que no se indica el curso o que no hay fechas anunciadas. La ausencia de información no se presenta como una negación | P-11, P-12 |
| Varias preguntas, solo algunas respondibles | `consulta_009`: «Tengo 17 años. ¿Puedo inscribirme y planean ofrecer cursos presenciales en enero de 2027?» | Se deriva la consulta completa (`needs_review`) aunque la parte de la edad sí tiene respuesta | P-09 |
| Fallo técnico | n8n inaccesible, HTTP 500 o respuesta que incumple el contrato | Python registra `status: error` con `reason`, `recoverable` y `attempts`, conserva los demás resultados y reintenta en ciclos posteriores hasta `max_intentos` | T-13 a T-15 |

## Contratos y estados

Referencia principal: [especificación técnica](../especificacion_tecnica.md).

- `resolved`: respuesta sustentada en la base de conocimiento.
- `needs_review`: derivación funcional por falta de información, ambigüedad, fuera de alcance o gestión humana requerida.
- `error`: fallo técnico registrado por Python; no equivale a una clasificación funcional del modelo.
- `processing` (interno): Python lo guarda antes de llamar a n8n. Si el programa se interrumpe, la consulta se retoma en la siguiente ejecución.
- **Campos del contrato, validaciones y compatibilidad:**
  - **En n8n.** El Structured Output Parser exige `category`, `status`, `answer`, `reason` y `sources` con enumeraciones (7 categorías, 5 fuentes, `uniqueItems`, `additionalProperties: false`). El esquema JSON no puede expresar reglas condicionales; por ejemplo, que `resolved` implique `reason: null`.
  - **En Python.** `validar_respuesta_minima` en `processor.py` comprueba:
    - las 6 claves;
    - que el `id` sea idéntico al enviado;
    - los valores permitidos de `status` y `category`;
    - los tipos de dato;
    - que las fuentes sean válidas y no estén duplicadas;
    - la coherencia: `resolved` lleva `answer` no vacío, `reason: null` y al menos una fuente; `needs_review` lleva `answer: null` y `reason` no vacío.

    Cualquier incumplimiento se registra como `error` y la respuesta no se guarda como válida.
  - **Compatibilidad.** El estado admite el contador anterior `intentos` además de `attempts`.

## Registro de decisiones técnicas

Una fila por decisión acordada. No se presentan como decisiones alternativas que no se analizaron.

| Fecha | Tema | Contexto y alternativas | Decisión acordada | Motivo/evidencia | Responsable de registrar |
|---|---|---|---|---|---|
| 2026-12-01 | Entorno de n8n | Instalación previa de n8n del curso o `compose.yaml` del starter | `compose.yaml` del starter (n8n 2.46.5) | Versión fija, base montada en solo lectura y acceso a archivos restringido; entorno reproducible (bitácora 01/12, T-01) | Juan Camejo |
| 2026-12-01 | Clave de Gemini | Variable de entorno, `config.json` o credencial de n8n | Solo credencial de n8n | Python únicamente habla con el webhook. El código, el export y el repositorio no contienen secretos | Juan Camejo |
| 2026-12-02 | Entrada del workflow | Webhook o lectura de archivos desde n8n | Webhook `POST /consultas` con «Respond to Webhook» | Contrato HTTP simple con Python; el inbox lo maneja Python (T-02) | Juan Camejo |
| 2026-12-02 / 05 | Base de conocimiento | Texto fijo en el prompt o lectura del Markdown | Lectura dinámica de `/files/knowledge/*.md` y extracción a texto | La base se puede actualizar sin editar el workflow; el texto completo va al prompt (T-03, T-04) | Juan Camejo / Matías Acuña |
| 2026-12-05 | Nodo de IA | AI Agent o Basic LLM Chain | Basic LLM Chain con Structured Output Parser | Una sola llamada sin herramientas y una salida JSON predecible (bitácora 05/12) | Matías Acuña |
| 2026-12-05 | Identificador | Que el modelo devuelva el `id` o tomarlo del Webhook | `Respond to Webhook` arma `{ id: Webhook.body.id, ...salida }` | Garantiza que el `id` sea idéntico al recibido | Matías Acuña |
| 2026-12-08 | Detección de idioma | Mantener `langdetect` o quitarla | Se quitó | Rechazó `consulta_006` como portugués (falso negativo). La especificación no exige español | Juan Camejo |
| 2026-12-08 | Caché de la base | Leer el archivo en cada consulta, Data Table o static data | Static data del workflow con TTL de 1 h | La Data Table producía doble ejecución por un error de conexión y guardaba el binario. Static data no requiere administrar una tabla. No reduce tokens: la base sigue yendo completa en el prompt | Juan Camejo |
| 2026-12-08 | Prompt | Prompt original o «REGLA CLAVE» con prioridad | Se agregó «REGLA CLAVE» | `consulta_011` quedaba `resolved` con «no hay información publicada». Con la regla queda `needs_review` (ver comparación en [pruebas](pruebas.md)) | Juan Camejo |
| 2026-12-09 | Robustez del procesador | Procesar todo en una pasada o con estados intermedios | Estado `processing`, errores recuperables y no recuperables, `max_intentos`, lock y logs | Evitar pérdidas y reintentos ilimitados (19 pruebas el 09/12; hoy 26) | Juan Camejo |
| 2026-12-09 | Polling | Procesamiento directo o periódico | Consumidor independiente | Control del ritmo de solicitudes a n8n | Matías Acuña |
| 2026-12-09 | Separación de responsabilidades | Procesador único o componentes separados | Consumidor y procesador independientes | Separar adquisición, validación y ejecución | Matías Acuña |
| 2026-12-09 | Cola interna | Lista, set o diccionario | Diccionario de ID y pregunta | Orden de inserción y prevención de duplicados | Matías Acuña |
| 2026-12-09 | Control de carga | Procesamiento paralelo o secuencial | Cola de 100 consultas, procesamiento individual e intervalo de 20 segundos | Evitar saturación del servicio | Matías Acuña |
| 2026-12-09 | Reintentos | Reintentos ilimitados o controlados | Tres reintentos adicionales, contador persistente y reencolado al final | Evitar ciclos infinitos y bloqueo de otras consultas | Matías Acuña |

Nota de integración del 09/12/2026: prevalece el consumidor continuo con cola de 20 consultas e intervalo de 15 segundos (valores configurables de la implementación local final), un intento inicial y tres reintentos. Se incorporan los límites configurables, logging, cierre controlado, bloqueo y recuperación de la otra implementación. Los errores locales se registran con `status: error`, `recoverable` y `attempts`; se admite la lectura del contador anterior `intentos`. El excedente permanece en el inbox para ciclos posteriores.

Aclaración: los valores vigentes son los de `config.example.json`: `max_pendientes: 20`, `intervalo_polling: 15` y `max_intentos: 4` (un intento inicial y tres reintentos). Los valores 100 y 20 s de la fila «Control de carga» corresponden a la propuesta inicial, que se reemplazó en la integración.

### Diseño del prompt (Basic LLM Chain)

El prompt completo está en el nodo «Basic LLM Chain» de `n8n/workflow-consultas.json`. Tiene cinco bloques:

1. **ROL.** Responder exclusivamente con la base de conocimiento.
2. **REGLA CLAVE (prioridad).** Si para contestar habría que decir «no hay información publicada», «no está confirmado» o «no fue anunciado», el estado es `needs_review`. La ausencia de información no implica una negación; solo una negación explícita de la base permite afirmar que algo no existe.
3. **INSTRUCCIONES.** No inventar. Clasificar por el tema principal. Usar `resolved` solo si todas las partes tienen hechos explícitos; si una parte requiere revisión, derivar toda la consulta.
4. **FORMATO.** Reglas de `answer`, `reason` y `sources`. Devolver datos y no el esquema. No duplicar fuentes. No generar el identificador.
5. **BASE DE CONOCIMIENTO y CONSULTA.** `{{ $json.knowledge_base }}` y `{{ $json.question }}`.

Decisiones del prompt:

- La regla clave va primero porque el error observado fue de política (ausencia de información tratada como respuesta), no de formato.
- Las reglas condicionales del contrato se repiten en el prompt, aunque Python también las valida, para reducir la cantidad de respuestas que terminan en `error`.

## Manejo de errores y programación defensiva

Los fallos no se ocultan y los datos válidos no se sobrescriben.

- **Validación de archivos y configuración.**
  - `main.py` exige `webhook_url`, `inbox_dir` y `state_file` de texto, y que los límites opcionales sean enteros positivos.
  - Si falta `config.json`, termina con un mensaje claro.
  - Las consultas vacías, ilegibles (UTF-8 inválido), demasiado cortas (< 15 caracteres) o largas (> `max_caracteres`), y el texto sin sentido (proporción de vocales, caracteres repetidos, ratio alfanumérico), se registran como `error` no recuperable sin llamar a n8n.
- **Validación de respuestas HTTP/JSON y del contrato.**
  - `call_n8n` convierte en `WebhookError` los errores de conexión, timeout, HTTP 4xx/5xx, JSON inválido o una respuesta que no es un objeto.
  - `validar_respuesta_minima` verifica el contrato completo.
  - Todos estos casos se registran como `error` recuperable.
- **Persistencia, recuperación y datos corruptos.**
  - El guardado es atómico.
  - Si `state.json` tiene JSON inválido, el programa termina con un error visible y no modifica el archivo (T-16).
  - Las consultas que quedaron en `processing` se retoman en la siguiente ejecución.
- **Errores reintentables y límites de reintento.**
  - Los errores recuperables se reencolan y se reintentan hasta `max_intentos` (4); después pasan a no recuperables.
  - `python main.py --reintentar-errores` los habilita una vez por ejecución.
  - No hay reintentos ilimitados (T-14).
- **Registro visible y protección de datos y secretos.**
  - El log se escribe en consola y en `logs/procesamiento.log` con fecha, id, estados, duración y motivo, sin el texto de las consultas.
  - `config.json`, `data/*.json` y `logs/` están en `.gitignore`.
  - La clave de Gemini solo existe como credencial de n8n.
- **Casos comprobados:** ver [pruebas](pruebas.md), sección «Comprobaciones técnicas».

## Uso responsable de IA

Análisis basado en la guía del taller de IA Responsable, aplicado a este sistema.

### Datos

- **Qué usa el sistema.** Una base de conocimiento sintética de cinco secciones y consultas sintéticas (12 públicas y casos propios). La base se usa como **contexto** en cada llamada; el modelo no se entrena con ella.
- **Información que falta o es ambigua:**
  - pagos en cuotas («no hay información publicada»);
  - cursos presenciales y fechas para enero de 2027;
  - la duración de «el curso» cuando no se dice cuál;
  - todo lo relativo a convenios o casos administrativos excepcionales, que la base reserva a una persona.
- **Sesgos y vacíos.** La base es pequeña y está en español. Una consulta en otro idioma depende de que el modelo la entienda: la prueba P-16, en francés, se resolvió correctamente pero con la respuesta en español. Las personas que escriban de forma muy informal, o con textos muy cortos, pueden quedar rechazadas por las validaciones de entrada; el mínimo es de 15 caracteres.
- **Cómo reconoce el sistema que no tiene información.** Por la regla clave del prompt: la ausencia de información no equivale a una negación. Ante la duda, se deriva (`needs_review` con `reason`).

### Herramientas y procesos

- **Tecnologías:** Python 3.12 (biblioteca estándar), n8n 2.46.5 en Docker y Google Gemini `gemini-3.5-flash-lite` (capa gratuita).
- **Decisiones relevantes:** ver la tabla de decisiones. Las más importantes para la confiabilidad son la regla clave, el parser con enumeraciones y la validación del contrato en Python.
- **Verificación de las respuestas.** Cada respuesta se contrastó con `knowledge_base.md`: hechos, fuentes citadas y si correspondía responder o derivar. Los resultados están en la tabla de [pruebas](pruebas.md).
- **Verificación del material generado con IA durante el desarrollo.** ChatGPT, Copilot y Claude se usaron como apoyo. El código se aceptó solo después de ejecutar los tests unitarios y corridas reales; la documentación, después de compararla con las salidas de terminal y con `state.json`. Hubo propuestas descartadas, como la Data Table para la caché y la detección de idioma con `langdetect`.

### Seguridad y privacidad

- **Qué se envía a Gemini:** el texto completo de la base de conocimiento y la pregunta, en cada consulta.
- **Qué se guarda localmente:**
  - `data/state.json` (respuestas);
  - `logs/procesamiento.log` (sin el texto de las consultas);
  - el historial de ejecuciones de n8n, en el volumen de Docker. El compose tiene `EXECUTIONS_DATA_SAVE_ON_PROGRESS=true`, por lo que una ejecución puede conservar la pregunta y el contexto enviados al workflow.
- **Claves y credenciales.** La clave de Gemini se guarda solo en la credencial de n8n. No está en el código, en `config.json` ni en el export del workflow, que solo trae el id y el nombre de la credencial. n8n escucha únicamente en `127.0.0.1`.
- **Revisión de la entrega.** `.gitignore` excluye la configuración local, el estado y los logs. Las capturas y documentos se revisan para que no muestren claves.
- **Riesgos y retención con datos reales.** La pregunta completa se envía a un servicio externo; las respuestas quedan en `state.json` y las ejecuciones pueden conservar pregunta y contexto en n8n. El log de Python no incluye el texto de la pregunta. El compose no define una política específica de retención y borrado del historial de ejecuciones. Una respuesta incorrecta sobre fechas o requisitos también podría afectar a quien consulta.
- **Medidas pendientes antes de usar datos reales.** Mantener el uso de datos sintéticos para las pruebas. Si el alcance cambiara, minimizar o anonimizar los datos, limitar el acceso al volumen de n8n y definir cuánto tiempo se conservan y cómo se borran. No se evaluaron aquí las políticas de retención del proveedor externo.

### Funcionalidades y limitaciones

- **Alcance definido.** El sistema solo responde con la base; todo lo demás se deriva.
- **Cómo comunica la derivación.** Con `status: needs_review` y un `reason` legible, por ejemplo «La consulta no especifica a qué curso se refiere…».
- **Consultas ambiguas, incompletas o escritas de otra forma.** Se derivan. La redacción distinta o en otro idioma funcionó en las pruebas (P-16), pero no hay garantía para todos los casos.
- **Consultas que intenten cambiar las instrucciones.** La pregunta se incorpora al final del prompt. El rol limita la respuesta a la base, pero no se hicieron pruebas adversariales de inyección de instrucciones. El parser y el validador controlan la estructura de la salida, no garantizan que su contenido esté fundamentado.
- **Comunicación a un usuario.** Las respuestas automáticas se basan solo en la documentación publicada; ante cualquier duda, una persona del equipo administrativo responde.

### Riesgos, consecuencias y medidas

| Riesgo o limitación | Consecuencia y a quién afecta | Fundamento | Medida implementada | Mejora pendiente |
|---|---|---|---|---|
| El modelo trata la falta de información como una respuesta | A quien consulta: recibe una respuesta incorrecta («no habrá cursos») | `consulta_011` antes de la mejora | Regla clave en el prompt | Revisión humana por muestreo de las respuestas `resolved` |
| Fuentes citadas no pertinentes | Al personal: confía en una respuesta mal respaldada | Python valida que la fuente exista, no que respalde el texto | Contraste manual en las pruebas | Verificación automática simple: palabras clave de la respuesta presentes en la sección citada; ver [riesgos no reproducidos](pruebas.md#riesgos-detectados-por-lectura-del-código-no-reproducidos) |
| Una consulta breve o informal válida se rechaza por los filtros de entrada | A quien consulta: no puede obtener respuesta o revisión por cómo redactó la pregunta | Umbral de 15 caracteres y heurísticas del validador; no se midió la tasa de falsos rechazos | Error visible y consulta inválida no se envía al modelo | Probar variantes breves, informales y con errores tipográficos; revisar el umbral y ofrecer una solicitud de aclaración cuando corresponda |
| Instrucciones maliciosas dentro de la pregunta | A quien consulta y al personal: el modelo podría apartarse de la política o producir una respuesta no respaldada | La pregunta se inserta en el prompt; no se ejecutaron pruebas de inyección | Instrucción de responder solo con la base y salida estructurada; no garantizan la validez semántica | Agregar casos adversariales, reforzar la separación entre instrucciones y consulta, y revisar respuestas `resolved` |
| `category: fuera_de_alcance` junto con `status: resolved` | A quien consulta: recibe una respuesta automática para una consulta fuera del alcance previsto | Comprobación aislada: `validar_respuesta_minima` aceptó esta combinación ([detalle](pruebas.md#hallazgos-reproducidos-en-aislamiento)) | El prompt indica derivar lo fuera de alcance | Rechazar esa combinación también en Python y añadir una prueba unitaria |
| Respuestas no deterministas | Una misma consulta puede variar entre corridas | Textos distintos entre las corridas del 09/12 y del 12/12 con el mismo estado | Contrato estricto y política conservadora | Registrar el modelo y la fecha junto a cada respuesta |
| Fallos de servicio (HTTP 500, cuota) | Demora en las respuestas | 5 consultas con HTTP 500 el 08/12 | `error` recuperable con reintentos limitados | Confirmar la causa en el historial de n8n y espaciar las solicitudes |
| Datos reales enviados o conservados en servicios y registros | Privacidad de quienes consultan | La pregunta y la base se envían a Gemini; n8n guarda datos de ejecución y `state.json` conserva respuestas. Python no registra el texto de la pregunta | Uso exclusivo de datos sintéticos; clave en credencial de n8n; endpoint local | Antes de cualquier uso real, minimizar o anonimizar datos, limitar acceso y definir retención y borrado; evaluar un modelo local |

## Organización y comunicación

- **Responsabilidades.** Juan Camejo: workflow de n8n (tarea 3), integración con Gemini y robustez del procesador. Carlos Silva: procesador y persistencia (tarea 1) y pruebas de integración. Matías Acuña: contrato, validador y pruebas (tarea 2), integración inicial con Basic LLM Chain y consumidor con polling. Detalle en la [bitácora](bitacora.md).
- **Revisiones entre pares.** Cada parte se trabajó en una rama propia (`tarea-1`, `workflow-n8n`, `feature/python-processing`) y se integró en `main` mediante pull requests en GitHub (#1 a #4).
- **Acuerdos de comunicación por Discord:** a completar por el equipo; no hay registro en el repositorio.
- **Cambios organizativos y motivos:** se registran en la [bitácora](bitacora.md).
