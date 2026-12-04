# uandes-torre-sla

Torre de control del SLA por negocio de UAndes Online (HubSpot 6925781): monitoreo y tablero fuera de n8n.

**Estado (4-dic-2026):** listo para arrancar la **Fase 0** (descubrimiento) con Claude Code. Responsable: Roman, semana del 7-dic. La construcción (Fase 1) espera el APROBADO del catálogo y el OK de Pedro.

**Para arrancar:** subir el repo a GitHub, abrir Claude Code con el MCP de HubSpot UAndes y el MCP de n8n conectados, y pegar `fase0/PROMPT_INICIAL.md` como primer mensaje. La ronda 0 verifica los permisos de `.claude/settings.json` y desde ahí el ciclo corre solo hasta el feedback de Roman. No hacen falta variables de entorno.

## Por dónde empezar
0. `fase0/PROMPT_INICIAL.md` · el prompt que arranca el ciclo; `fase0/ARQUITECTURA_AGENTES.md` · rondas, agentes, modelos.
1. `spec/resumen_ejecutivo.md` · lo que se pide aprobar, en una página.
2. `spec/requirements.md` · qué y por qué, con criterios verificables y preguntas abiertas.
3. `spec/design.md` · cómo: arquitectura, modelo de datos, port de la lógica, migración.
4. `spec/tasks.md` · las tareas de la Fase 0 (F0.0 a F0.7) y de la Fase 1 (T1 a T17).
5. `CLAUDE.md` · instrucciones para la sesión de Claude Code conectada a este repo.

## Insumos
| Ruta | Qué es |
|---|---|
| `insumos/n8n/inventario_flujos.md` | Todos los flujos de SLA y monitoreo de UAndes: qué hacen, cadencia, tablas y destino propuesto |
| `insumos/n8n/tablas.md` | Tablas de datos de n8n del SLA-N y su equivalente en la base nueva |
| `insumos/n8n/configuracion_sla_n.json` | Valores vigentes de «SLA-N configuración» (claves sensibles tachadas) |
| `insumos/n8n/flujos/*.json` | Exportación completa (versión de la nube al 17-nov) del Informe SLA, el Vigía por ticket, el Cerrador por lotes y el SLA-MON legado |
| `insumos/monitoreo_actual/correos_actuales.md` | Los tres correos que llegan hoy y el contrato que la torre debe conservar |
| `insumos/metodologia_torre_de_control_amoble.md` | La metodología replicable de la torre de Amoblé |
| `insumos/monitoreo_actual/mapeo_monitoreo_uandes_4dic.md` | Mapeo de monitoreo de Roman: 12 métricas candidatas, huecos y duplicados |
| `.claude/agents/` | Los 11 subagentes de la Fase 0, cada uno con modelo, esfuerzo, herramientas y contrato de salida |
| `fase0/loop.yaml` (+ `LOOP.md`, `RUN_IN_SESSION.md`) | Especificación del ciclo: objetivo, gates, topes y paradas (compilada con Looper) |
| `herramientas/` | Clientes de solo lectura de HubSpot y n8n, y los gates (`verificar_descubrimiento.py`, `revisar_kpi.py`, `lint_procedimiento.py`). Protegidos |
| `scripts_insumos/guardar_y_resumir.py` | Script con que se guardaron los 4 flujos exportados y se buscaron secretos |
| `insumos/README.md` | Origen y fecha de cada insumo, qué es el n8n canónico y referencias externas que el repo no contiene |
| `.claude/settings.json` y `.claude/hooks/solo_lectura.py` | Permisos para que el ciclo corra solo: lecturas de los dos MCP permitidas, escrituras y Manager negados |

**n8n canónico:** la instancia del MCP de n8n de la sesión. La Fase 0 la inventaría completa (flujos activos e
inactivos) y mide el ahorro con septiembre a noviembre. Ver `insumos/README.md`.
