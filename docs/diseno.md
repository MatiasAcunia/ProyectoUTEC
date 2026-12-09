# Diseño y acuerdos técnicos

Completen este documento a partir de discusiones y decisiones reales. La especificación técnica del proyecto define el contrato de consulta y la política de estados; enlacen las decisiones con esa especificación y con evidencias en la [bitácora](bitacora.md) y el [registro de pruebas](pruebas.md).

## Problema, alcance y límites

- Problema que aborda el prototipo:
- Usuarios previstos:
- Información autorizada para responder:
- Límites y casos que requieren atención humana:

## Recorrido de una consulta

Describan el recorrido implementado y manténganlo actualizado con evidencia:

`inbox/*.txt` → Python → webhook de n8n/Gemini → Python → `data/state.json`

- Responsabilidad del procesador Python:
- Responsabilidad del workflow n8n:
- Fuente de conocimiento y evidencias:
- Persistencia e identificación de consultas:
- Diagrama o enlace:

## Contratos y estados

Referencia principal: [especificación técnica](../especificacion_tecnica.md).

- `resolved`: respuesta sustentada en la base de conocimiento.
- `needs_review`: derivación funcional por falta de información, ambigüedad, fuera de alcance o gestión humana requerida.
- `error`: fallo técnico registrado por Python; no equivale a una clasificación funcional del modelo.
- Campos del contrato, validaciones y compatibilidad:

## Registro de decisiones técnicas

Añadan una fila por decisión acordada. No presenten alternativas no analizadas como decisiones del equipo.

| Fecha | Tema | Contexto y alternativas | Decisión acordada | Motivo/evidencia | Responsable de registrar |
|---|---|---|---|---|---|
| | | | | | |
| 2026-12-09 | Polling | Procesamiento directo o periódico | Consumidor independiente | Control del ritmo de solicitudes a n8n | Matías Acuña |
| 2026-12-09 | Separación de responsabilidades | Procesador único o componentes separados | Consumidor y procesador independientes | Separar adquisición, validación y ejecución | Matías Acuña |
| 2026-12-09 | Cola interna | Lista, set o diccionario | Diccionario de ID y pregunta | Orden de inserción y prevención de duplicados | Matías Acuña |
| 2026-12-09 | Control de carga | Procesamiento paralelo o secuencial | Cola de 100 consultas, procesamiento individual e intervalo de 20 segundos | Evitar saturación del servicio | Matías Acuña |
| 2026-12-09 | Reintentos | Reintentos ilimitados o controlados | Tres reintentos adicionales, contador persistente y reencolado al final | Evitar ciclos infinitos y bloqueo de otras consultas | Matías Acuña |

Nota de integración del 09/12/2026: prevalece el consumidor continuo con cola de 20 consultas e intervalo de 15 segundos (valores configurables de la implementación local final), un intento inicial y tres reintentos. Se incorporan los límites configurables, logging, cierre controlado, bloqueo y recuperación de la otra implementación. Los errores locales se registran con `status: error`, `recoverable` y `attempts`; se admite la lectura del contador anterior `intentos`. El excedente permanece en el inbox para ciclos posteriores.

## Manejo de errores y programación defensiva

Documenten cómo se tratarán las excepciones y entradas/respuestas inválidas, sin ocultar fallos ni sobrescribir datos válidos.

- Validación de archivos y configuración:
- Validación de respuestas HTTP/JSON y del contrato:
- Persistencia, recuperación y datos corruptos:
- Errores reintentables y límites de reintento:
- Registro visible y protección de datos/secretos:
- Casos comprobados: ver [pruebas](pruebas.md).

## Organización y comunicación

- Responsabilidades y revisiones entre pares:
- Acuerdos de comunicación por Discord:
- Cambios organizativos y motivos: registrar también en la [bitácora](bitacora.md).
