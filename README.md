# Sistema inteligente de gestión de consultas

Sistema de automatización de consultas institucionales que integra Python, n8n y Gemini para elaborar respuestas basadas en documentación y derivar casos que requieren revisión humana.

El escenario de trabajo es el Centro Horizonte, una institución ficticia con una base de conocimiento propia.

## Funcionamiento previsto

1. El procesador Python recibe consultas almacenadas en archivos de texto.
2. Las consultas se envían mediante HTTP a un workflow de n8n.
3. Gemini procesa la consulta utilizando la documentación institucional.
4. El sistema valida la respuesta y determina su estado.
5. El resultado se registra de forma persistente.

## Arquitectura

- `processor.py`: procesamiento de consultas.
- `http_client.py`: transporte HTTP.
- `n8n/workflow-consultas.json`: workflow de automatización.
- `knowledge/knowledge_base.md`: documentación institucional.
- `validador.py`: validación de resultados.
- `persistencia.py`: almacenamiento de estados en JSON.
- `main.py`: punto de entrada.
- `compose.yaml` y `config.example.json`: configuración del entorno.
- `tests/`: pruebas del procesador.

## Estados de procesamiento

- `resolved`: consulta resuelta.
- `needs_review`: requiere revisión humana.
- `error`: error técnico.

## Documentación

- [Guía de inicio y configuración](guia_de_inicio.md)
- [Especificación técnica](especificacion_tecnica.md)
- [Diseño](docs/diseno.md)
- [Pruebas](docs/pruebas.md)
- [Bitácora](docs/bitacora.md)
- [Criterios de evaluación](criterios_evaluacion.md)
- [Presentación](presentacion/README.md)

## Contexto y estado

Proyecto integrador de formación en inteligencia artificial aplicada de UTEC. En desarrollo.
