# Presentación y demostración

La presentación se basa en la [bitácora](../docs/bitacora.md), el [diseño](../docs/diseno.md), las [pruebas](../docs/pruebas.md) y el [README del proyecto](../README.md). Solo muestra funcionalidades que están implementadas y probadas.

## Diapositivas

**[Defensa_ProyectoUTEC.pptx](Defensa_ProyectoUTEC.pptx)**: 15 diapositivas con notas del orador.

| # | Diapositiva | Contenido |
|---|---|---|
| 1 | Portada | Equipo y curso |
| 2 | Problema | Responder solo lo que la documentación respalda |
| 3 | Arquitectura | Recorrido inbox → Python → n8n → Gemini → Python → state.json y responsabilidades |
| 4 | Política de estados | resolved, needs_review y error |
| 5 | Workflow n8n | Los 11 nodos, caché en static data, id desde el Webhook |
| 6 | Prompt | Bloques del prompt, REGLA CLAVE y Structured Output Parser |
| 7 | Decisiones | Alternativas evaluadas y motivos |
| 8 | Procesador Python | Validaciones, contrato, persistencia, reintentos y 26 tests |
| 9 | Resultados | Las 12 consultas públicas (8 resolved, 4 needs_review) |
| 10 | Mejora | Antes/después de la REGLA CLAVE: de 11/12 a 12/12 |
| 11 | Problemas resueltos | HTTP 404, ruta duplicada, langdetect, HTTP 500, doble ejecución |
| 12 | Guion de la demo | Ver abajo |
| 13 | Uso responsable de IA | Datos, privacidad, limitaciones y medidas |
| 14 | Equipo | Contribuciones y uso de IA en el desarrollo |
| 15 | Cierre | Próximos pasos y preguntas |

## Datos de la defensa

- **Integrantes y responsabilidades:**
  - Juan Camejo: workflow de n8n, prompt y pruebas.
  - Carlos Silva: procesador, persistencia e integración.
  - Matías Acuña: contrato, validador y consumidor con polling.
- **Fecha y duración:** (completar con la fecha asignada). Unos 15 minutos de presentación y demo, más preguntas.
- **Escenario de demostración y datos:** consultas sintéticas nuevas (`demo_001` a `demo_003`) sobre la base de conocimiento ficticia del Centro Horizonte.
- **Evidencias:**
  - [docs/pruebas.md](../docs/pruebas.md): 17 casos funcionales, comprobaciones T-09 a T-16 y comparación de la mejora.
  - Salidas guardadas en [docs/evidencias/2026-12-12/](../docs/evidencias/2026-12-12/).
- **Limitaciones reconocidas:**
  - Las consultas en otro idioma se responden en español.
  - No se verifica de forma automática que las fuentes respalden el texto.
  - El modelo no es determinista.
  - La base completa va en cada llamada.
  - La causa de los HTTP 500 del 08/12 no está confirmada.

## Guion de la demo

### Preparación (antes de la clase)

```powershell
docker compose up -d --wait
```

1. En <http://localhost:5678>, verificar que el workflow «ProyectoUTEC - Gestión Inteligente de Consultas (con caché)» esté **publicado** y que sea el único con la ruta `consultas`.
2. Dejar abiertas tres ventanas: la terminal, *Ejecuciones* en n8n y `data/state.json` en el editor.
3. Arrancar el procesador y dejarlo corriendo:

   ```powershell
   python main.py
   ```

Usar ids nuevos: las consultas ya finalizadas no se reprocesan, a propósito.

### 1. Consulta resuelta con información respaldada

```powershell
Set-Content -Encoding utf8 inbox\demo_001.txt "¿Cómo puedo contactar al área administrativa?"
```

Esperado (en menos de 15 s): en el log aparece `id=demo_001 … final=resolved`. En `state.json` queda `category: institucion`, el correo `consultas@centrohorizonte.example` y `sources: ["institucion"]`. Mostrar la ejecución en n8n y la sección Institución de la base.

### 2. Consulta derivada a revisión humana

```powershell
Set-Content -Encoding utf8 inbox\demo_002.txt "¿Habrá cursos presenciales durante enero de 2027?"
```

Esperado: `final=needs_review`, `answer: null` y un `reason` que explica que no hay fechas anunciadas. Explicar que la ausencia de información no permite responder «no» (REGLA CLAVE).

### 3. Fallo técnico y recuperación

1. Simular la caída de n8n:

   ```powershell
   docker compose stop n8n
   Set-Content -Encoding utf8 inbox\demo_003.txt "¿Cómo consigo la constancia digital?"
   ```

   Esperado: `id=demo_003 … final=error … recuperable=True motivo=No se pudo leer la respuesta del Webhook…`. Mostrar en `state.json` el `status: error` con `attempts: 1` y que las consultas anteriores siguen intactas.

2. Detener el procesador con **Ctrl+C** (cierre controlado). Así no se agotan los 4 intentos mientras n8n arranca, ya que el consumidor reintenta en cada ciclo de 15 s.

3. Recuperar:

   ```powershell
   docker compose start n8n
   docker compose ps          # esperar "healthy"
   python main.py
   ```

   Esperado: `demo_003` se reintenta y queda `resolved · certificaciones`. Esta prueba se ejecutó con éxito el 12/12 (T-13).

### Después de la demo (opcional)

Para dejar el inbox como estaba:

```powershell
Remove-Item inbox\demo_00*.txt
```

Las entradas `demo_*` quedan en `data/state.json`. Ese archivo es local y no se versiona.

## Preguntas previstas y quién responde

| Pregunta | Responde |
|---|---|
| ¿Por qué Basic LLM Chain y no AI Agent? ¿Cómo funciona la caché? | Juan Camejo |
| ¿Qué hace el prompt cuando falta información? ¿Por qué se derivó la 011? | Juan Camejo |
| ¿Cómo se evita reprocesar y qué pasa con un `state.json` corrupto? | Carlos Silva |
| ¿Qué valida Python del contrato? ¿Qué pasa si Gemini devuelve algo inválido? | Matías Acuña |
| ¿Cómo funcionan el polling, los reintentos y el límite de intentos? | Matías Acuña / Juan Camejo |
| ¿Qué datos se envían a Gemini y dónde está la clave? | Cualquier integrante |
| ¿Cómo verificaron lo generado con IA? | Cualquier integrante |

Todos los integrantes deben poder explicar el recorrido completo, no solo su parte.
