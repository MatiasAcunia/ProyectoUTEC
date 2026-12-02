# Bitácora del proyecto

Registro de la evolución técnica y organizativa. Añadan hechos y enlaces a evidencias; no completen retroactivamente horas, participantes, discusiones o decisiones que no hayan sido registradas. Mantengan las conversaciones privadas de Discord fuera del repositorio; incluyan solo acuerdos relevantes o enlaces accesibles al equipo.

## Acuerdos iniciales

* Integrantes y responsabilidades: Pendiente de completar por el equipo.
* Canal/servidor de Discord y acuerdos de comunicación: Pendiente de completar por el equipo.
* Horarios y método para registrar horas reales: Pendiente de acordar.
* Revisión entre pares y gestión de cambios: Pendiente de acordar.

## Registro de organización inicial

### 2026-12-01

Copilot IA- Se utilizo el LLM para poder organizar eficientemente el repositorio.

* Actividad: Se organizó el directorio del repositorio con los archivos del starter v0.3.0 recibido, preservando sus documentos y materiales de ejemplo.
* Decisión de alcance: El starter adjunto se tomó como fuente de verdad para esta estructura inicial.
* Implementación del sistema o configuración de servicios: No realizada en esta actividad.
* Participantes: Todos.
* Horas trabajadas: 2
* Comunicación por Discord: Sin registro disponible.
* Evidencia: estructura inicial de archivos del repositorio.
* Próximo paso: el equipo completará las entradas diarias conforme avance el trabajo.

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

* Fase del ciclo (diseño / preparación / construcción / integración / pruebas / entrega):
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:



\- Fase del ciclo (diseño / preparación / construcción / integración / pruebas / entrega): preparación

\- Participantes:   (Integrante 3 — Workflow n8n)

\- Discusión y análisis:

\- Trabajo y evidencias:

&#x20; - Versiones verificadas: Python 3.12.10, Docker 29.4.2, Docker Compose v5.1.3. Cumplen los requisitos de la guía (Python ≥ 3.11, Compose ≥ v2).

&#x20; - n8n iniciado con `docker compose up -d --wait`. Contenedor `proyectoutec-n8n-1` en estado healthy en `127.0.0.1:5678`. La primera descarga de la imagen tardó unos 310 s.

&#x20; - `docker compose exec n8n n8n --version` → `2.46.5`.

&#x20; - Base de conocimiento montada en `/files/knowledge/knowledge\_base.md` (3049 bytes).

&#x20; - Prueba de solo lectura sobre `/files/knowledge` → `Read-only file system` (caso T-01 en \[pruebas](pruebas.md)).

&#x20; - Clave de Gemini creada en Google AI Studio (nivel gratuito, proyecto propio). Acceso a `gemini-3.5-flash-lite` verificado.

&#x20; - Cuenta local de n8n creada y credencial «Google Gemini (PaLM) API» configurada; la prueba de conexión fue exitosa.

&#x20; - `config.json` creado localmente a partir de `config.example.json` (no se versiona, está en `.gitignore`).

&#x20; - Rama `workflow-n8n` creada para trabajar en el workflow de n8n.

\- Decisiones técnicas, alternativas y justificación:

&#x20; - Se usa la instancia de n8n definida en `compose.yaml` en lugar de una instalación previa de n8n usada en tareas del curso. Motivo: fija la versión 2.46.5, monta la base de conocimiento en solo lectura y restringe el acceso a archivos, lo que hace el entorno reproducible.

&#x20; - La clave de Gemini se guarda únicamente como credencial de n8n. Python no la necesita, porque solo se comunica con el webhook. Así el código, el workflow exportado y el repositorio no contienen secretos.

\- Excepciones, errores o programación defensiva analizados:

&#x20; - Al clonar en Windows, Git marcaba todos los archivos como modificados por diferencias de fin de línea (CRLF). Se resolvió con `git config core.autocrlf true` y el árbol de trabajo quedó limpio.

\- Discord (enlace o resumen):

\- Horas reales por persona: Juan Camejo: 2 h 25 min

\- Cambios de organización o responsabilidades:

\- Uso de IA/ayuda externa y verificación:

&#x20; - Al preguntarle a Gemini en AI Studio qué modelo era, respondió de forma ambigua y apoyándose en búsquedas web. Se concluyó que la autoidentificación de un modelo no es una verificación válida; el modelo se comprueba con el selector de AI Studio o con una llamada a la API que lo indique explícitamente.

\- Próximos pasos: construir en la rama `workflow-n8n` el workflow Webhook → lectura de la base de conocimiento → Gemini → respuesta según el contrato de la especificación técnica.







### 2026-12-02

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-03

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-04

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-05

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-06

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-07

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-08

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-09

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-10

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-11

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-12

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-13

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-14

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-15

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-16

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-17

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

### 2026-12-18

* Fase del ciclo:
* Participantes:
* Discusión y análisis:
* Trabajo y evidencias:
* Decisiones técnicas, alternativas y justificación:
* Excepciones, errores o programación defensiva analizados:
* Discord (enlace o resumen):
* Horas reales por persona:
* Cambios de organización o responsabilidades:
* Uso de IA/ayuda externa y verificación:
* Próximos pasos:

