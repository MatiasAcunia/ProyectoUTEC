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
