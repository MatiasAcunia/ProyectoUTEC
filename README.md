# Sistema inteligente de gestión de consultas

Prototipo que integra Python, n8n y Gemini para responder consultas institucionales con la documentación disponible. Lo que la documentación no respalda se deriva a revisión humana. Los resultados se conservan entre ejecuciones.

El escenario es Centro Horizonte, una institución ficticia con su propia base de conocimiento. Todos los datos son sintéticos.

Proyecto final del Certificado en Desarrollo de Soluciones con IA (UTEC), diciembre de 2026.

## Integrantes

| Integrante | Responsabilidad principal |
|---|---|
| Juan Camejo | Workflow de n8n (tarea 3), integración con Gemini, robustez del procesador y pruebas |
| Carlos Silva | Procesador y persistencia (tarea 1), pruebas de integración |
| Matías Acuña | Contrato, validador y pruebas (tarea 2), consumidor con polling |

El detalle de las contribuciones está en la [bitácora](docs/bitacora.md#resumen-de-contribuciones-por-integrante).

## Funcionamiento

1. **Python** (`main.py` → `consumidor.py`) revisa `inbox/` cada 15 s (`intervalo_polling`). Cada archivo `.txt` es una consulta y su nombre sin extensión es el `id`.
2. Cada consulta se valida (vacía, longitud, texto sin sentido) con `validador.py`. Las inválidas quedan en `error` sin enviarse.
3. `processor.py` envía `{"id", "question"}` al webhook de n8n con `call_n8n` (`http_client.py`). Las consultas se procesan de a una.
4. **n8n** lee `knowledge/knowledge_base.md` (montado en `/files/knowledge`, con caché de 1 h) y arma el prompt con la base completa. **Gemini** (`gemini-3.5-flash-lite`) responde con salida estructurada. n8n devuelve el JSON del contrato con el `id` original.
5. Python valida el contrato (6 campos y su coherencia) y guarda el resultado en `data/state.json`:
   - `resolved`: respuesta respaldada por la base, con fuentes.
   - `needs_review`: falta información, es ambigua, está fuera de alcance o requiere una persona. Incluye `reason`.
   - `error`: fallo técnico registrado por Python (n8n caído, HTTP 4xx/5xx, JSON inválido, contrato incumplido). Se reintenta hasta `max_intentos` (4).
6. Las consultas `resolved` y `needs_review` no se vuelven a enviar. Un estado corrupto produce un error visible y no se sobrescribe.

Diseño y decisiones: [docs/diseno.md](docs/diseno.md). Contrato y política: [especificación técnica](especificacion_tecnica.md).

## Estructura

| Archivo | Función |
|---|---|
| `main.py` | Punto de entrada: configuración, logging, cierre controlado (Ctrl+C) |
| `consumidor.py` | Polling del inbox, cola limitada, reintentos y reencolado |
| `processor.py` | Procesa una consulta y valida el contrato de la respuesta |
| `validador.py` | Validaciones de la entrada |
| `persistencia.py` | Carga y guardado atómico de `data/state.json` |
| `http_client.py` | Transporte HTTP hacia el webhook (provisto por el starter) |
| `n8n/workflow-consultas.json` | Workflow exportado, incluido el prompt (equivale al `workflow.json` de la consigna) |
| `knowledge/knowledge_base.md` | Base de conocimiento institucional |
| `inbox/` | Consultas (`consulta_001` a `consulta_012` del starter y `prueba_*` del equipo) |
| `tests/` | Pruebas unitarias (`test_processor.py`) y scripts de integración (`integracion/`) |
| `compose.yaml`, `config.example.json` | Entorno de n8n y configuración de ejemplo, sin secretos |
| `docs/` | [Diseño](docs/diseno.md), [bitácora](docs/bitacora.md), [pruebas](docs/pruebas.md) y [evidencias](docs/evidencias/) |
| `presentacion/` | [Presentación y guion de la demo](presentacion/README.md) |

## Requisitos

- Docker con Compose v2 (o Docker Desktop).
- Python 3.11 o posterior. Solo usa la biblioteca estándar, así que no hay dependencias que instalar.
- Una clave gratuita de Gemini API ([Google AI Studio](https://aistudio.google.com/apikey)).

## Configuración (desde una copia limpia)

1. Iniciar n8n en la carpeta del proyecto:

   ```powershell
   docker compose up -d --wait
   docker compose exec n8n n8n --version   # 2.46.5
   ```

2. Abrir <http://localhost:5678> y crear la cuenta local de n8n.
3. Crear una credencial **Google Gemini (PaLM) API** con su clave. La clave queda solo en n8n.
4. Importar `n8n/workflow-consultas.json` (menú *Import from File*).
5. En el nodo «Google Gemini Chat Model», seleccionar la credencial creada.
6. **Publicar** el workflow. En n8n 2.x, después de cada cambio hay que volver a publicar para que llegue a la URL de producción. No debe haber otro workflow publicado con la ruta `consultas`.
7. Crear la configuración local, que no se versiona:

   ```powershell
   Copy-Item config.example.json config.json
   ```

   `webhook_url` debe ser la URL de producción: `http://127.0.0.1:5678/webhook/consultas`. Los límites opcionales son `max_pendientes` (20), `max_caracteres` (2000), `timeout_http` (90), `max_intentos` (4) e `intervalo_polling` (15).

## Ejecución

```powershell
python main.py
```

- El programa queda revisando `inbox/` cada 15 s y procesa cada consulta nueva. Para detenerlo, presionar **Ctrl+C** una vez (cierre controlado) o dos veces (abortar).
- Los resultados se guardan en `data/state.json` y el registro en `logs/procesamiento.log`, que no incluye el texto de las consultas.
- Para agregar una consulta, crear `inbox/<id_nuevo>.txt`. No modificar el texto de una consulta ya finalizada: usar un id nuevo.
- `python main.py --reintentar-errores` habilita una vez más las consultas en error no recuperable o con los intentos agotados.
- Para empezar de cero, mover o borrar `data/state.json`.

Prueba rápida del webhook sin Python:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5678/webhook/consultas -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes('{"id":"ping_001","question":"¿Cómo puedo contactar al área administrativa?"}'))
```

## Reproducir las pruebas

```powershell
python -m unittest discover -s tests
```

Esto ejecuta 26 pruebas unitarias con n8n simulado.

Las pruebas de integración usan `tests/integracion/driver.py`, que ejecuta el consumidor real sobre una carpeta temporal y no toca `inbox/` ni `data/state.json`. Los pasos para cada escenario están en [docs/pruebas.md](docs/pruebas.md#cómo-reproducir):

- casos públicos y propios;
- persistencia;
- consulta vacía;
- n8n caído y recuperación;
- límite de intentos;
- contrato incumplido (con `tests/integracion/falso_n8n.py`);
- estado corrupto.

Las salidas del 12/12/2026 están en [docs/evidencias/2026-12-12/](docs/evidencias/2026-12-12/).

Resultado: 12/12 consultas públicas y 5/5 casos propios según lo esperado; todas las comprobaciones técnicas pasaron.

## Limitaciones conocidas

- Solo responde con la base de conocimiento. Todo lo demás se deriva, incluido lo que la base no confirma, como fechas futuras no anunciadas.
- Las consultas en otro idioma se responden en español (prueba P-16).
- Python valida que las fuentes existan, pero no que respalden el texto de la respuesta.
- El modelo no es determinista: la redacción puede variar entre corridas.
- La base completa se envía a Gemini en cada consulta. Sirve para una base chica; no escala sin RAG, que está fuera del alcance.
- Con la capa gratuita de Gemini pueden aparecer HTTP 500 ocasionales. Se registran como `error` recuperable y se reintentan.
- La caché de n8n funciona solo en ejecuciones de producción; desde el editor siempre se lee el archivo.

Más detalle en [docs/pruebas.md](docs/pruebas.md#limitaciones-pendientes) y en la sección «Uso responsable de IA» de [docs/diseno.md](docs/diseno.md#uso-responsable-de-ia).

## Documentación

- [Diseño y decisiones](docs/diseno.md)
- [Bitácora](docs/bitacora.md)
- [Pruebas](docs/pruebas.md)
- [Presentación y demo](presentacion/README.md) https://www.canva.com/design/DAHdqBNIaOI/X4KQwvc5lBFXIBP0HTLU1A/edit
- [Guía de inicio](guia_de_inicio.md) · [Especificación técnica](especificacion_tecnica.md) · [Criterios de evaluación](criterios_evaluacion.md)
