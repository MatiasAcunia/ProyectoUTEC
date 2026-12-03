# Bitácora del proyecto

Registro de la evolución técnica y organizativa. Añadan hechos y enlaces a evidencias; no completen retroactivamente horas, participantes, discusiones o decisiones que no hayan sido registradas. Mantengan las conversaciones privadas de Discord fuera del repositorio; incluyan solo acuerdos relevantes o enlaces accesibles al equipo.

## Acuerdos iniciales

- Integrantes y responsabilidades: Pendiente de completar por el equipo.
- Canal/servidor de Discord y acuerdos de comunicación: Pendiente de completar por el equipo.
- Horarios y método para registrar horas reales: Pendiente de acordar.
- Revisión entre pares y gestión de cambios: Pendiente de acordar.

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
- Discusión y análisis:
- Trabajo y evidencias:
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


## 2026-12-02 — Desarrollo inicial del workflow n8n

**Responsable:** Integrante 3 — Workflow n8n
**Tiempo dedicado:** 3 horas y 15 minutos.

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

### 2026-12-05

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

### 2026-12-08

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

### 2026-12-09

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
