# Bitácora del proyecto

Registro de la evolución técnica y organizativa. Añadan hechos y enlaces a evidencias; no completen retroactivamente horas, participantes, discusiones o decisiones que no hayan sido registradas. Mantengan las conversaciones privadas de Discord fuera del repositorio; incluyan solo acuerdos relevantes o enlaces accesibles al equipo.

## Acuerdos iniciales

- Integrantes y responsabilidades (reparto registrado el 2026-12-02):
  - Juan Camejo: tarea 3, workflow de n8n.
  - Carlos Silva: tarea 1, procesador y persistencia.
  - Matías Acuña: tarea 2, contrato y pruebas.
- Canal/servidor de Discord y acuerdos de comunicación: sin registro en el repositorio (a completar por el equipo).
- Horarios y método para registrar horas reales: cada integrante anota sus horas reales en la entrada del día; donde no hay dato, el campo queda vacío.
- Revisión entre pares y gestión de cambios: cada parte se desarrolla en una rama propia (`tarea-1`, `workflow-n8n`, `feature/python-processing`) y se integra en `main` mediante pull requests en GitHub (#1 a #4).

## Resumen de contribuciones por integrante

Resumen tomado de las entradas de esta bitácora y del historial de Git.

| Integrante | Contribuciones principales | Evidencia |
|---|---|---|
| Juan Camejo | Preparación del entorno (Docker, n8n 2.46.5, credencial de Gemini). Workflow de n8n: Webhook, lectura y extracción de la base, Edit Fields, caché en static data y prompt con «REGLA CLAVE». Pruebas T-01 a T-08. Corrección de `langdetect`. Robustez del procesador (estado `processing`, errores recuperables, límites, lock, logs). Campaña de pruebas del 12/12 y documentación final | Entradas 01, 02, 07, 08, 09 y 12/12; commits en `workflow-n8n` y `feature/python-processing` |
| Carlos Silva | Primera versión integrada de `main.py`, `persistencia.py` y `processor.py` (estado por id, guardado atómico, estado corrupto). Pruebas de integración de punta a punta con `prueba_001` | Entradas 04 y 09/12; PR #1; commit `419f0ec` |
| Matías Acuña | `validador.py` y su integración en el procesador. Integración inicial de Gemini con Basic LLM Chain y Structured Output Parser. Export del workflow sin credenciales. Consumidor con polling (`consumidor.py`). Revisión y merge de los PR | Entradas 05 y 09/12; PR #2 a #4 |

## Resumen del uso de IA en el desarrollo

| Herramienta | Uso | Cómo se verificó | Descartado o corregido |
|---|---|---|---|
| ChatGPT | Expresiones de n8n, diagnóstico de errores, inicialización local, análisis del patrón de polling, documentación | Ejecución en n8n y en la terminal; contraste con la base de conocimiento | Primer intento de caché con Data Table (doble ejecución); detección de idioma con `langdetect` (falso rechazo) |
| GitHub Copilot | Organización del repositorio; código y pruebas del procesador (04/12) | Pruebas unitarias y revisión del equipo | Dos pruebas con consultas de menos de 15 caracteres se corrigieron el 09/12 |
| Asistente de IA (Claude) | Robustez del procesador (09/12); campaña de pruebas, scripts `tests/integracion/` y documentación final (12/12) | Pruebas unitarias (26 OK) y corridas reales contra n8n y Gemini con resultados esperados escritos antes | Las afirmaciones de la documentación se limitaron a lo ejecutado; lo no probado figura como limitación |
| Gemini (AI Studio) | Consulta sobre la identidad del modelo (01/12) | Selector de AI Studio | La autoidentificación del modelo no se aceptó como verificación |

## Registro de organización inicial

### 2026-12-01
Copilot IA- Se utilizo el LLM para poder organizar eficientemente el repositorio.

- Actividad: Se organizó el directorio del repositorio con los archivos del starter v0.3.0 recibido, preservando sus documentos y materiales de ejemplo.
- Decisión de alcance: El starter adjunto se tomó como fuente de verdad para esta estructura inicial.
- Implementación del sistema o configuración de servicios: No realizada en esta actividad.
- Participantes: Todos.
- Horas trabajadas: 2
- Comunicación por Discord: Sin registro disponible.
- Evidencia: estructura inicial de archivos del repositorio.
- Próximo paso: el equipo completará las entradas diarias conforme avance el trabajo.

Pensamientos:
texto->python->flujon8n->gemini->python->json(persistencia)

input

todo en Docker - 


main.py - bucle while, input y consultas
persistencia.py -clase json: primitivas abrir, cerrar, escribir
flujo.py - conectar a n8n clase de primitivas de: abrir conexión, cerrar conexión, mandar request y devolver resultado

n8n flujo-
webhook->consulta con knowledge a agente -> llm -> devolver 

n8n local en Docker - nodo webhook al inicio de flujo y respuesta
api - variables de entorno local

## Diario de trabajo: 1–18 de diciembre de 2026

Completen una entrada por día. La organización inicial del directorio ya está registrada arriba; anoten aquí únicamente otras actividades reales del día.

### 2026-12-01

- Fase del ciclo (diseño / preparación / construcción / integración / pruebas / entrega): preparación
- Participantes: Integrante 3 — Workflow n8n
- Discusión y análisis: También se revisó la estructura y el código del repositorio para identificar trabajo pendiente. Ese análisis fue independiente de las verificaciones de entorno registradas abajo.
- Trabajo y evidencias:
  - El análisis del repositorio señaló pendientes en el procesador, la persistencia y la validación. No se modificó código ni se ejecutaron pruebas durante ese análisis.
  - Versiones verificadas: Python 3.12.10, Docker 29.4.2, Docker Compose v5.1.3. Cumplen los requisitos de la guía (Python ≥ 3.11, Compose ≥ v2).
  - n8n iniciado con `docker compose up -d --wait`. Contenedor `proyectoutec-n8n-1` en estado healthy en `127.0.0.1:5678`. La primera descarga de la imagen tardó unos 310 s.
  - `docker compose exec n8n n8n --version` → `2.46.5`.
  - Base de conocimiento montada en `/files/knowledge/knowledge_base.md` (3049 bytes).
  - Prueba de solo lectura sobre `/files/knowledge` → `Read-only file system` (caso T-01 en [pruebas](pruebas.md)).
  - Clave de Gemini creada en Google AI Studio (nivel gratuito, proyecto propio). Acceso a `gemini-3.5-flash-lite` verificado.
  - Cuenta local de n8n creada y credencial «Google Gemini (PaLM) API» configurada; la prueba de conexión fue exitosa.
  - `config.json` creado localmente a partir de `config.example.json` (no se versiona, está en `.gitignore`).
  - Rama `workflow-n8n` creada para trabajar en el workflow de n8n.
- Decisiones técnicas, alternativas y justificación:
  - Se usa la instancia de n8n definida en `compose.yaml` en lugar de una instalación previa de n8n usada en tareas del curso. Motivo: fija la versión 2.46.5, monta la base de conocimiento en solo lectura y restringe el acceso a archivos, lo que hace el entorno reproducible.
  - La clave de Gemini se guarda únicamente como credencial de n8n. Python no la necesita, porque solo se comunica con el webhook. Así el código, el workflow exportado y el repositorio no contienen secretos.
- Excepciones, errores o programación defensiva analizados:
  - Al clonar en Windows, Git marcaba todos los archivos como modificados por diferencias de fin de línea (CRLF). Se resolvió con `git config core.autocrlf true` y el árbol de trabajo quedó limpio.
- Discord (enlace o resumen):
- Horas reales por persona: Juan Camejo: 2 h 25 min
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
  - Al preguntarle a Gemini en AI Studio qué modelo era, respondió de forma ambigua y apoyándose en búsquedas web. Se concluyó que la autoidentificación de un modelo no es una verificación válida; el modelo se comprueba con el selector de AI Studio o con una llamada a la API que lo indique explícitamente.
- Próximos pasos: construir en la rama `workflow-n8n` el workflow Webhook → lectura de la base de conocimiento → Gemini → respuesta según el contrato de la especificación técnica.

### 2026-12-02

- Fase del ciclo: Organización.
- Participantes: Juan Camejo, Carlos Silva y Matías Acuña.
- Discusión y análisis: Se indicó el siguiente reparto de tareas: Juan Camejo, tarea 3 (workflow de n8n); Carlos Silva, tarea 1 (procesador y persistencia); Matías Acuña, tarea 2 (contrato y pruebas).
- Trabajo y evidencias: Se registró la distribución de tareas en esta bitácora.
- Decisiones técnicas, alternativas y justificación: Responsabilidades anotadas según la indicación recibida; no se registraron alternativas ni justificaciones.
- Excepciones, errores o programación defensiva analizados:
- Discord (enlace o resumen):
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
- Próximos pasos:


## 2026-12-02 — Desarrollo inicial del workflow n8n

- Responsable: Integrante 3 — Workflow n8n
- Tiempo dedicado: 3 horas y 15 minutos.

### Actividades realizadas

Se inició la construcción del workflow de automatización en n8n para el sistema inteligente de gestión de consultas del Centro Horizonte.

Se configuró un nodo Webhook para recibir solicitudes HTTP mediante el método POST, utilizando la ruta `consultas`.

Se realizaron pruebas de integración desde PowerShell enviando solicitudes JSON con los campos `id` y `question`. Se verificó la recepción correcta de los datos y la devolución de una respuesta HTTP con código 200 mediante el nodo Responder a Webhook.

Posteriormente, se incorporó el nodo de lectura de archivos desde disco para acceder a la base de conocimiento institucional ubicada en `/files/knowledge/knowledge_base.md`.

Se agregó el nodo Extraer del archivo para obtener el contenido del documento en formato de texto. Se comprobó que el contenido se extrajera correctamente, conservando los caracteres especiales, las tildes y las cinco fuentes institucionales.

Finalmente, se incorporó y configuró el nodo Editar campos para preparar los datos que posteriormente recibirá el modelo de IA. Se definieron dos campos:

- `question`: recupera la pregunta original recibida por el Webhook.
- `knowledge_base`: contiene el texto completo de la base de conocimiento.

Se ejecutó una prueba del nodo y se verificó que ambos campos se generaran correctamente.

### Decisiones técnicas

- Utilizar un Webhook HTTP POST como punto de entrada de las consultas.
- Mantener la base de conocimiento institucional como archivo Markdown externo al workflow.
- Leer el archivo desde el contenedor de n8n y extraer su contenido a texto.
- Preparar la pregunta y el contexto institucional en campos separados para facilitar su utilización posterior por Gemini.
- Mantener la respuesta del Webhook como respuesta fija de prueba hasta implementar el procesamiento definitivo.

### Problemas y verificaciones

- Se presentó inicialmente un error porque el workflow no tenía configurado un nodo Responder a Webhook.
- Se incorporó dicho nodo y se ajustó la configuración de respuesta.
- Se comprobó la recepción de solicitudes desde PowerShell y la devolución de una respuesta HTTP satisfactoria.
- Se verificó la lectura y extracción correcta de la base de conocimiento.
- Se detectó inicialmente una aparente alteración de caracteres al visualizar el contenido; la salida posterior de extracción confirmó que el texto se encontraba correctamente interpretado.
- Se verificó la recuperación de los campos `question` y `knowledge_base` mediante expresiones de n8n.

### Estado al finalizar la jornada

El workflow cuenta con los siguientes nodos conectados:

1. Webhook.
2. Lectura/escritura de archivos desde disco.
3. Extraer del archivo.
4. Editar campos.
5. Responder a Webhook.

La recepción de consultas, lectura de la base de conocimiento y preparación de los datos fueron verificadas.

Queda pendiente incorporar Gemini, configurar las instrucciones de procesamiento, validar el formato de respuesta definido por el proyecto y realizar las pruebas funcionales correspondientes.

### Uso de inteligencia artificial

Se utilizó ChatGPT como apoyo para comprender las expresiones, resolver errores y diseñar las pruebas de integración. Las configuraciones y resultados fueron comprobados directamente en el entorno de ejecución.


### 2026-12-03

- Fase del ciclo:
- Participantes:
- Discusión y análisis:
- Trabajo y evidencias:
- Decisiones técnicas, alternativas y justificación:
- Excepciones, errores o programación defensiva analizados:
- Discord (enlace o resumen):
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
- Próximos pasos:

### 2026-12-04

- Fase del ciclo: Construcción e integración.
- Participantes: Responsable de la tarea 1.
- Discusión y análisis: Se avanzó en el procesador Python y la persistencia. La tarea queda probada localmente, pero la integración completa depende de que el workflow de n8n esté activo y devuelva el contrato final.
- Trabajo y evidencias:
  - `processor.py` procesa los archivos `.txt` de `inbox/`, envía cada consulta mediante `http_client.py` y conserva el resultado por identificador en `data/state.json`; `main.py` carga la configuración y ejecuta el procesador.
  - Las consultas `resolved` y `needs_review` se omiten en ejecuciones posteriores; las consultas `error` pueden reintentarse.
  - `persistencia.py` carga y guarda el estado y reporta errores si el JSON está corrupto.
  - Se ejecutaron 4 pruebas unitarias: persistencia, estado corrupto, omisión de consultas finalizadas y reintento tras error de Webhook. Resultado: 4 aprobadas.
  - `processor.py`, `main.py`, `persistencia.py`, `http_client.py` y `tests/test_processor.py` compilaron; `python main.py --help` funcionó.
- Decisiones técnicas, alternativas y justificación: La implementación usa un diccionario de estado indexado por ID, como indica la especificación, y guarda el JSON mediante reemplazo atómico para evitar dejar un archivo parcial. Queda sujeta a revisión del equipo.
- Excepciones, errores o programación defensiva analizados:
  - La compilación de todos los módulos falla en `validador.py` con `IndentationError` en la línea 23; ese archivo tiene funciones incompletas y requiere trabajo de la tarea 2.
  - Docker reportó n8n saludable, pero una solicitud a `POST /webhook/consultas` devolvió HTTP 404 porque el Webhook no estaba registrado en la instancia. El workflow exportado está inactivo y aún devuelve una respuesta provisional, por lo que la integración funcional queda pendiente.
- Discord (enlace o resumen): Sin actividad de Discord registrada para esta tarea en esta entrada.
- Horas reales por persona: 2 horas: 43 minutos.
- Cambios de organización o responsabilidades: Sin cambios registrados.
- Uso de IA/ayuda externa y verificación: Copilot IA asistió con el código y las pruebas. El equipo revisará el código generado y decidirá si lo acepta. Los resultados indicados corresponden a ejecuciones observadas en el entorno local.
- Próximos pasos: Activar y completar el workflow con Juan; integrar la validación del contrato con la tarea 2; repetir una prueba de extremo a extremo desde Python y registrar el resultado.

### 2026-12-05

- Fase del ciclo: Construcción, integración y pruebas.
- Participantes: Matías Acuña.
- Entorno de trabajo: Computadora personal, Windows, Git Bash y Docker Desktop.
- Discusión y análisis: Revisión del proyecto y de la especificación técnica.
- Trabajo y evidencias:
  - Inicialización local del proyecto, Docker y n8n.
  - Ejecución de pruebas unitarias (4/4 aprobadas).
  - Integración de Gemini, Basic LLM Chain y Structured Output Parser.
  - Configuración del prompt, esquema JSON y respuesta del Webhook.
  - Primera prueba funcional satisfactoria.
  - Integración de las siete funciones de validador.py en processor.py.
  - Creación de requirements.txt para gestionar las dependencias.
  - Preparación del workflow para compartirlo sin credenciales personales.
- Decisiones técnicas, alternativas y justificación: Uso de Basic LLM Chain en lugar de AI Agent, recuperación del ID desde el Webhook, lectura dinámica del archivo Markdown y validación previa de consultas para evitar solicitudes innecesarias.
- Excepciones, errores o programación defensiva analizados: HTTP 404, formato JSON incorrecto, interpretación del esquema, rutas en Git Bash, dependencia langdetect y rechazo de consultas inválidas.
- Discord (enlace o resumen): Pendiente de registrar.
- Horas reales por persona: 2 horas.
- Cambios de organización o responsabilidades: Sin cambios.
- Uso de IA/ayuda externa y verificación: ChatGPT como apoyo para inicializar el proyecto localmente, configurar n8n e integrar los componentes.
- Próximos pasos: Evaluar las consultas públicas, comprobar las validaciones incorporadas y completar las pruebas solicitadas.

### 2026-12-06

- Fase del ciclo:
- Participantes:
- Discusión y análisis:
- Trabajo y evidencias:
- Decisiones técnicas, alternativas y justificación:
- Excepciones, errores o programación defensiva analizados:
- Discord (enlace o resumen):
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
- Próximos pasos:

### 2026-12-07

- **Fase del ciclo:** Implementación, integración y pruebas del workflow n8n.
- **Participantes:** Integrante 3 — Workflow n8n.
- **Discusión y análisis:** Se trabajó sobre la versión actualizada del workflow del proyecto, incorporando el procesamiento mediante Gemini y la base de conocimiento institucional. Se analizaron los resultados de consultas que pueden responderse con la información disponible, consultas que requieren intervención humana y consultas fuera del alcance institucional.
- **Trabajo y evidencias:**
  - Importación y revisión de la versión actualizada del workflow de 8 nodos en n8n local.
  - Verificación de la configuración de la credencial de Google Gemini.
  - Ejecución de tres pruebas integrales:
    - T-06: consulta respondible mediante Gemini, con estado `resolved`.
    - T-07: consulta que requiere intervención humana, con estado `needs_review`.
    - T-08: consulta fuera del alcance institucional, con estado `needs_review`.
  - Verificación de respuestas HTTP 200 y conservación de los identificadores originales de las consultas.
  - Documentación de las entradas, resultados y limitaciones detectadas en `docs/pruebas.md`.
  - Actualización de la rama local `workflow-n8n` mediante avance directo respecto de `main`, incorporando los cambios recientes del proyecto.
  - Recuperación de los cambios documentales mediante Git Stash y preparación de la documentación para su posterior incorporación a la rama de trabajo.
- **Decisiones técnicas, alternativas y justificación:** Se mantuvo la separación entre respuestas respaldadas por la base de conocimiento y consultas que requieren revisión humana. Se utilizó Git Stash para trasladar los cambios documentales desde `main` hacia `workflow-n8n` sin perder modificaciones ni incluir el archivo de respaldo.
- **Excepciones, errores o programación defensiva analizados:** Se identificaron limitaciones del esquema JSON para imponer relaciones condicionales entre `status`, `answer`, `reason` y `sources`. Quedaron pendientes pruebas de combinaciones inválidas, JSON malformado, errores técnicos y recuperación ante fallos.
- **Discord (enlace o resumen):** Sin información registrada durante esta actividad.
- **Horas reales por persona:** Integrante 3 — 2 horas y 45 minutos.
- **Cambios de organización o responsabilidades:** Se continuó con las tareas correspondientes al Integrante 3, responsable del workflow n8n.
- **Uso de IA/ayuda externa y verificación:** Se utilizó asistencia de IA para revisar la configuración, orientar las pruebas y documentar los resultados. Las respuestas generadas por Gemini se contrastaron con la base de conocimiento institucional.
- **Próximos pasos:** Revisar los cambios de `docs/pruebas.md` y `docs/bitacora.md`, realizar el commit en `workflow-n8n`, subir la rama al repositorio remoto y crear un Pull Request hacia `main`.

### 2026-12-08

- Fase del ciclo: implementación, corrección y pruebas del workflow n8n y su integración con Python.
- Participantes: trabajo individual sobre las tareas correspondientes al Integrante 3 (workflow n8n).
- Discusión y análisis: se investigó un falso rechazo de `consulta_006`. La dependencia `langdetect` había clasificado incorrectamente una consulta breve en español como portugués, provocando que Python la registrara con estado `error`.
- Trabajo y evidencias:
  - Se eliminó la detección automática de idioma de `validador.py` y su uso en `processor.py`.
  - Se quitó `langdetect` de `requirements.txt`.
  - Se conservaron las demás validaciones de entrada.
  - Se comprobó la compilación de `validador.py` y `processor.py` mediante `py_compile`.
  - Se probaron localmente las validaciones de entrada con ejemplos en español y francés.
  - Se ejecutó una prueba aislada de `consulta_006` utilizando directorios temporales. La consulta obtuvo estado `resolved` y fuente `institucion`.
  - Se contrastó la respuesta con `knowledge/knowledge_base.md`. La prueba no modificó `data/state.json`.
  - Se documentó el procedimiento y sus limitaciones en `docs/pruebas.md`.
- Decisiones técnicas, alternativas y justificación: se decidió retirar la detección automática de idioma porque produjo un falso negativo y la especificación técnica no exige que las consultas estén exclusivamente en español. Se mantienen las validaciones de contenido y formato que ya tenía Python.
- Excepciones, errores o programación defensiva analizados: se identificó el riesgo de falsos positivos de la detección automática de idioma. Queda pendiente probar una consulta en francés a través de Gemini y completar las validaciones condicionales del contrato JSON.
- Discord (enlace o resumen):
- Horas reales por persona: 2 horas y 35 minutos.
- Cambios de organización o responsabilidades: sin cambios registrados.
- Uso de IA/ayuda externa y verificación: se utilizó ChatGPT como asistencia para analizar el falso rechazo, orientar las modificaciones y preparar la documentación. Los cambios y resultados se verificaron mediante comandos locales de Python y una ejecución aislada contra el workflow n8n.
- Próximos pasos: revisar la documentación incorporada, continuar con las pruebas integrales de las doce consultas y abordar la validación completa del contrato JSON antes de considerar finalizada la integración.

Parte 2: del mismo día:

2026-12-08 — Caché de la base de conocimiento y ajuste del prompt
- Fase del ciclo: implementación, corrección y pruebas del workflow n8n.
- Participantes: Juan Camejo (Integrante 3 — Workflow n8n).
- Discusión y análisis: el workflow leía knowledge_base.md desde disco en cada consulta. Se buscó que la base se lea una sola vez y quede guardada para las consultas siguientes. Un primer intento con una Data Table (nodo Insert row en paralelo a Extract from File) tenía un error de conexión: la salida de Insert row volvía a la entrada de Extract from File, por lo que Extract, Edit Fields, Gemini y Respond to Webhook se ejecutaban dos veces por consulta. Además, Insert row recibía el archivo binario y no el texto extraído. Ese intento se descartó.
- Trabajo y evidencias:
Se implementó la caché con los datos estáticos del workflow ($getWorkflowStaticData('global')), que n8n conserva entre ejecuciones de producción. Se agregaron tres nodos:
Leer caché (Code): comprueba si el texto está guardado y vigente.
¿Está en caché? (IF): si está vigente, pasa directo a Edit Fields; si no, lee el archivo.
Guardar en caché (Code): después de Read/Write Files y Extract from File, une el texto de los .md leídos, lo guarda junto con la hora de carga y falla con un mensaje claro si el texto está vacío.
- Ambas ramas entregan el campo texto, por lo que Edit Fields, Basic LLM Chain y Respond to Webhook no cambiaron.
- La caché vence a la hora (TTL_MS en Leer caché) para que los cambios en la base de conocimiento se tomen sin intervención manual.
Primera ejecución completa con el workflow nuevo: consulta_007, consulta_008, consulta_010, consulta_011 y consulta_012 devolvieron HTTP 500 y quedaron en error. En ejecuciones posteriores se procesaron sin cambios en el workflow y Python las reintentó correctamente.
Se detectó que consulta_009 y consulta_011 (cursos presenciales en enero de 2027) quedaban resolved, aunque la base solo indica que no hay información publicada ni fechas anunciadas. Según la especificación técnica deben derivarse.
Se reescribió el prompt de Basic LLM Chain con una sección "REGLA CLAVE" al inicio: informar que no hay datos no equivale a resolver la consulta y solo una negación explícita de la base permite responder que algo no existe.
Ejecución final desde cero (sin data/state.json): consulta_001 a consulta_008 quedaron resolved y consulta_009 a consulta_012 quedaron needs_review, en concordancia con knowledge/knowledge_base.md y la especificación técnica.
Se actualizó n8n/workflow-consultas.json con los nodos de caché y el nuevo prompt.
Decisiones técnicas, alternativas y justificación: se eligieron los datos estáticos del workflow en lugar de una Data Table porque no requieren crear ni administrar una tabla y la lógica queda contenida en el propio workflow. La caché no reduce los tokens enviados a Gemini, ya que la base se sigue incluyendo en el prompt de cada consulta; evita la lectura repetida del archivo. n8n sigue leyendo el Markdown en la primera consulta y cada vez que vence la caché.
Excepciones, errores o programación defensiva analizados:
Los datos estáticos solo se guardan en ejecuciones de producción (webhook /webhook/consultas con el workflow publicado); las ejecuciones manuales desde el editor siempre leen el archivo.
Los dos workflows usaban la misma ruta de webhook, por lo que hubo que despublicar el anterior para que las consultas llegaran al nuevo.
En n8n 2.x los cambios guardados en un workflow publicado no se aplican al webhook de producción hasta volver a publicarlo.
La causa de los HTTP 500 no quedó confirmada; la hipótesis es el límite de solicitudes por minuto de la capa gratuita de Gemini, porque las consultas se procesaron sin cambios en una ejecución posterior.
Discord (enlace o resumen): sin información registrada durante esta actividad.
- Horas reales por persona: Juan Camejo — 2 horas y 45 minutos.
- Cambios de organización o responsabilidades: sin cambios registrados.
Los resultados se verificaron ejecutando main.py contra el workflow publicado y contrastando las clasificaciones con la base de conocimiento y la especificación técnica.
Próximos pasos: revisar en data/state.json el texto de answer, reason y sources de cada consulta; confirmar la causa de los HTTP 500 desde el historial de ejecuciones de n8n; documentar las pruebas de la caché en docs/pruebas.md.


### 2026-12-09

- Fase del ciclo: Implementación y robustecimiento del procesamiento Python.
- Participantes: Juan Camejo
- Discusión y análisis: Se revisó `main.py`, `processor.py`, `persistencia.py`, `http_client.py` y las pruebas. Se decidió reutilizar `inbox` como buffer y `state.json` como estado, sin cola ni dependencias nuevas.
- Trabajo y evidencias: `processor.py` con estado `processing`, errores recuperables/no recuperables, límites configurables, bloqueo de ejecución, cierre controlado y logs; `main.py` con configuración opcional y señales. 19 pruebas OK (ver docs/pruebas.md).
- Decisiones técnicas, alternativas y justificación: rechazo por buffer lleno = la consulta no se admite en esa ejecución pero queda en el inbox (no se pierde). Se validó el contrato completo de la respuesta (seis campos). `http_client.py` y el workflow de n8n no se modificaron.
- Excepciones, errores o programación defensiva analizados: n8n apagado, timeout, HTTP 404/500, JSON inválido, contrato incumplido, consulta inválida, fallo de persistencia, interrupción.
- Discord (enlace o resumen):
- Horas reales por persona: 3hs con 45 minutos.
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación: Asistente de IA para implementar; verificado con las pruebas unitarias y una ejecución manual con n8n inaccesible.
- Próximos pasos: probar una corrida completa con n8n/Gemini reales y un Ctrl+C real.

#### 2026-12-09 — Entrada de Matías Acuña

- Fase del ciclo: Diseño y construcción.
- Participantes: Matías Acuña.
- Trabajo y evidencias: Implementación del patrón Polling mediante
  consumidor.py, refactorización de processor.py y adaptación de main.py.
- Decisiones técnicas, alternativas y justificación: Incorporación
  de una cola limitada, procesamiento secuencial, intervalos de
  consulta y reintentos controlados.
- Excepciones, errores o programación defensiva analizados:
  Prevención de duplicados, sobrecarga y reintentos ilimitados.
- Discord:
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación: ChatGPT como apoyo
  para el análisis del patrón Polling y la revisión del código.
- Próximos pasos: Pruebas unitarias e integración.

#### 2026-12-09 — Entrada de Carlos Silva

- Fase del ciclo: Pruebas de integración.
- Participantes: Carlos Silva.
- Discusión y análisis: Al ejecutar `python main.py`, no era evidente si Python estaba enviando consultas a n8n. La prueba directa al webhook había respondido correctamente, pero no incorporaba la consulta al flujo de entrada de Python. Se comprobó que las consultas ya finalizadas se omiten y que el consumidor continúa esperando nuevos archivos en `inbox/`.
- Trabajo y evidencias: Se creó `inbox/prueba_001.txt` con una consulta nueva y se ejecutó `python main.py`. La terminal informó `id=prueba_001 inicial=pending final=resolved duracion=1.27s`. En `data/state.json` quedó registrada la respuesta con categoría `institucion`, el correo `consultas@centrohorizonte.example` y la fuente `institucion`. Se verificó el recorrido Python → n8n/Gemini → persistencia.
- Decisiones técnicas, alternativas y justificación: Para volver a procesar una consulta se utilizó un identificador nuevo, porque el estado persistente evita repetir consultas con estado `resolved` o `needs_review`. No se modificó el código del procesador.
- Excepciones, errores o programación defensiva analizados: Se identificó que la espera de 15 segundos por nuevos archivos podía confundirse con una falla cuando no había consultas pendientes. La llamada directa al webhook y la ejecución mediante `main.py` son pruebas separadas; la primera no agrega archivos a `inbox/`.
- Discord (enlace o resumen):
- Horas reales por persona: 3 horas: 47 minutos
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación: Asistente de IA para orientar el diagnóstico. Resultado contrastado con la salida de terminal y `data/state.json`.
- Próximos pasos: Continuar las pruebas de integración con consultas nuevas y registrar sus resultados.

### 2026-12-10

- Fase del ciclo:
- Participantes:
- Discusión y análisis:
- Trabajo y evidencias:
- Decisiones técnicas, alternativas y justificación:
- Excepciones, errores o programación defensiva analizados:
- Discord (enlace o resumen):
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
- Próximos pasos:

### 2026-12-11

- Fase del ciclo:
- Participantes:
- Discusión y análisis:
- Trabajo y evidencias:
- Decisiones técnicas, alternativas y justificación:
- Excepciones, errores o programación defensiva analizados:
- Discord (enlace o resumen):
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
- Próximos pasos:

### 2026-12-12

- Fase del ciclo: pruebas y entrega.
- Participantes: Juan Camejo.
- Discusión y análisis: se revisó la entrega contra la consigna, la rúbrica y la guía de IA responsable. Pendientes detectados: `diseno.md` casi vacío; en `pruebas.md` faltaban la tabla de las 12 consultas con esperados previos, las comprobaciones técnicas y la comparación de la mejora; README y `presentacion/README.md` sin completar. Se decidió dejar el workflow en `n8n/workflow-consultas.json` porque el docente indicó que el nombre `workflow.json` no afecta.
- Trabajo y evidencias:
  - Se escribieron los esperados de 17 casos antes de ejecutar ([evidencias/2026-12-12/esperados_previos.md](evidencias/2026-12-12/esperados_previos.md)).
  - Se ejecutaron contra n8n y Gemini reales las 12 consultas públicas (12/12 según lo esperado) y 5 casos propios (5/5; observación: la respuesta a la consulta en francés vino en español).
  - Comprobaciones técnicas T-09 a T-16: 26 pruebas unitarias OK; persistencia (0 llamadas al repetir); consulta vacía; n8n inaccesible y recuperación; límite de 4 intentos; 7 variantes de contrato incumplido; estado corrupto. Todas según lo esperado. Ver [pruebas](pruebas.md).
  - Comparación antes/después de la «REGLA CLAVE»: de 11/12 a 12/12 coincidencias con la política, sin regresiones.
  - Se agregaron `tests/integracion/driver.py` y `tests/integracion/falso_n8n.py` para reproducir las pruebas sin tocar `inbox/` ni `data/state.json`.
  - Se completaron `docs/diseno.md` (incluida la sección «Uso responsable de IA»), `docs/pruebas.md`, `README.md` y `presentacion/README.md`, y se agregó la presentación `presentacion/Defensa_ProyectoUTEC.pptx`.
- Decisiones técnicas, alternativas y justificación: las pruebas se ejecutaron sobre carpetas temporales para no alterar el estado real. Para el contrato incumplido se usó un servidor local falso, en lugar de modificar el workflow, para poder forzar cada tipo de error.
- Excepciones, errores o programación defensiva analizados: ver T-12 a T-16 en [pruebas](pruebas.md).
- Discord (enlace o resumen):
- Horas reales por persona: Juan Camejo — (completar).
- Cambios de organización o responsabilidades: sin cambios.
- Uso de IA/ayuda externa y verificación: se usó un asistente de IA (Claude) para el análisis de pendientes, los scripts de prueba, la redacción de la documentación y la presentación. Los resultados provienen de ejecuciones reales cuyas salidas se guardaron en `docs/evidencias/2026-12-12/`. El equipo debe revisar la documentación antes de la entrega.
- Próximos pasos: revisión de la documentación por los tres integrantes; ensayo de la demo (incluido un Ctrl+C real); indicar en el prompt que responda en el idioma de la consulta (opcional); pedir la revisión QA manual.

### 2026-12-13

- Fase del ciclo:
- Participantes:
- Discusión y análisis:
- Trabajo y evidencias:
- Decisiones técnicas, alternativas y justificación:
- Excepciones, errores o programación defensiva analizados:
- Discord (enlace o resumen):
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
- Próximos pasos:

### 2026-12-14

- Fase del ciclo: revisión de calidad y pruebas exploratorias.
- Participantes: Carlos Silva.
- Discusión y análisis: se revisaron la suite Python, casos aislados de estado y contrato, privacidad y adaptación a otra institución. Se distinguieron los fallos reproducidos de los riesgos identificados por lectura del código.
- Trabajo y evidencias: 26 pruebas unitarias OK; dos hallazgos reproducidos en aislamiento; pruebas de integración con Centro Horizonte y una base ficticia para Academia Arpegio. Resultados y límites en [pruebas](pruebas.md) y mejoras de IA en [diseño](diseno.md#uso-responsable-de-ia).
- Decisiones técnicas, alternativas y justificación: no se modificó el código de la aplicación; se registraron los hallazgos y posibles correcciones para revisión del equipo.
- Excepciones, errores o programación defensiva analizados: estado JSON con estructura inválida y combinación `fuera_de_alcance`/`resolved`; riesgos de reenvío tras interrupción y doble Ctrl+C pendientes de reproducir.
- Discord (enlace o resumen):
- Horas reales por persona: 3 horas y 28 minutos.
- Cambios de organización o responsabilidades: ninguno.
- Uso de IA/ayuda externa y verificación: Se utilizó Codex para revisar estáticamente el código, ejecutar las pruebas unitarias y las comprobaciones aisladas, y redactar el informe. Los hallazgos reproducidos se contrastaron con las salidas de las pruebas; la integración, con las respuestas observadas de n8n/Gemini. Los riesgos no reproducidos se identificaron mediante lectura del código y quedaron pendientes de verificación.
- Próximos pasos: revisión del equipo; decidir si se implementan las validaciones propuestas y probar un Ctrl+C real.

### 2026-12-15

- Fase del ciclo:
- Participantes:
- Discusión y análisis:
- Trabajo y evidencias:
- Decisiones técnicas, alternativas y justificación:
- Excepciones, errores o programación defensiva analizados:
- Discord (enlace o resumen):
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
- Próximos pasos:

### 2026-12-16

- Fase del ciclo:
- Participantes:
- Discusión y análisis:
- Trabajo y evidencias:
- Decisiones técnicas, alternativas y justificación:
- Excepciones, errores o programación defensiva analizados:
- Discord (enlace o resumen):
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
- Próximos pasos:

### 2026-12-17

- Fase del ciclo:
- Participantes:
- Discusión y análisis:
- Trabajo y evidencias:
- Decisiones técnicas, alternativas y justificación:
- Excepciones, errores o programación defensiva analizados:
- Discord (enlace o resumen):
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
- Próximos pasos:

### 2026-12-18

- Fase del ciclo:
- Participantes:
- Discusión y análisis:
- Trabajo y evidencias:
- Decisiones técnicas, alternativas y justificación:
- Excepciones, errores o programación defensiva analizados:
- Discord (enlace o resumen):
- Horas reales por persona:
- Cambios de organización o responsabilidades:
- Uso de IA/ayuda externa y verificación:
- Próximos pasos:
