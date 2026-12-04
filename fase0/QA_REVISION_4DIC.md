# Revisión de QA del paquete · 4-dic-2026

Revisión de consistencia entre el prompt inicial, los agentes y los documentos del repo, antes de entregarlo. Se puede
repetir en cualquier momento con `python3 herramientas/qa_referencias.py .` (la ronda 0 la corre).

## Qué se revisó
1. Toda ruta que se nombra existe, o la crea la Fase 0 (`descubrimiento/`, `fase0/estado/`) o la Fase 1 (`src/`,
   `test/`, …).
2. Ninguna mención a algo que el ciclo ya no usa: cliente de n8n por API, claves de n8n, carpeta de otra instancia,
   el Manager de HubSpot.
3. Cada herramienta MCP que usa un agente está permitida en `.claude/settings.json` y no negada.
4. Cada skill que precarga un agente existe en la organización.
5. Los permisos cubren las 103 herramientas MCP de HubSpot UAndes y n8n que ve una sesión: lecturas permitidas,
   escrituras y Manager negados (`herramientas/revisar_settings.py`).
6. Las referencias externas que el repo no contiene están listadas, con qué hacer con ellas (`insumos/README.md`).

## Hallazgos y corrección

| # | Hallazgo | Corrección |
|---|---|---|
| 1 | 7 rutas a una carpeta de exportación de otra instancia de n8n que nadie creaba | El inventario se guarda en `descubrimiento/r1/` |
| 2 | 23 menciones al cliente de n8n por API y a su clave, en agentes, prompt, tareas y CLAUDE.md | Eliminado el cliente; n8n se lee solo con el MCP de la sesión |
| 3 | El medidor llamaba a un comando `tabla` que no existía en ningún script | Lee las tablas con `mcp__n8n__get_data_table_rows` y sus ids |
| 4 | 15 herramientas MCP de los agentes que la configuración no permitía: habrían pedido permiso | Permitidas; la configuración se revisa contra la lista real de la sesión |
| 5 | El MCP de HubSpot no lista workflows, pero el auditor dependía de un script con clave | Fuente principal: tabla `uandes_inventario_workflows` del n8n canónico (19-oct); la clave queda opcional |
| 6 | El ahorro y los KPIs se medían con «los últimos 30 días» o «10 días hábiles», que hoy incluyen diciembre | Ahorro con sep a nov; KPIs con 10 días hábiles de noviembre o antes; el gate r1 rechaza diciembre |
| 7 | Inventario de otra instancia de n8n (`n8n.5minutos.io`) | Solo el n8n canónico (el del MCP), activos e inactivos; la otra instancia queda anotada como hecho |
| 8 | El prompt pedía Plan Mode y un OK de Roman entre rondas | Ciclo autónomo: la ronda 0 deja los permisos probados y solo para en las paradas escritas |
| 9 | El agente de alertas nombraba el Manager como vía de escritura | Ahora dice «la vía de escritura aprobada de 5minutos, por una persona» |
| 10 | El mapeo nombra A-363, A-406, dec-017, C-20 y otras referencias que no están en el repo | `insumos/README.md` las lista como hechos declarados y prohíbe buscarlas o inventarlas |
| 11 | La tarea T0 y la carpeta de exportación seguían citadas en `tasks.md`, `torre.yaml` y el inventario | T0 queda «reemplazada por F0.2»; las dependencias T6 a T9 apuntan a F0.2 |

## Estado al cerrar la revisión
- `qa_referencias.py`: PASA (0 rutas rotas, 0 menciones prohibidas, 0 problemas de agentes).
- `revisar_settings.py` contra las 103 herramientas MCP de una sesión real: PASA.
- `verificar_descubrimiento.py --self-test`: 10/10. Linter de agentes: 0 errores. Linter del ciclo: 0 errores.
