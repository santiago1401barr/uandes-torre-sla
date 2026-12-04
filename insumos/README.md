# Insumos

Todo lo que el ciclo de la Fase 0 lee y no puede modificar (salvo `insumos/n8n/`, que es material de referencia).

| Archivo | Qué es | Origen y fecha |
|---|---|---|
| `monitoreo_actual/correos_actuales.md` | Los tres correos que llegan hoy y el contrato que la torre conserva | Capturas del 3-dic-2026 |
| `monitoreo_actual/mapeo_monitoreo_uandes_4dic.md` | Mapeo de Roman: 12 métricas candidatas, duplicados, huecos, horario hábil por régimen | 4-dic-2026 |
| `metodologia_torre_de_control_amoble.md` | Metodología replicable de la torre de Amoblé | Santi, 3-dic-2026 |
| `n8n/inventario_flujos.md` | Flujos de SLA y monitoreo de UAndes, con destino propuesto | MCP de n8n, 4-dic-2026 |
| `n8n/tablas.md` | Tablas de datos de n8n del SLA-N | MCP de n8n, 4-dic-2026 |
| `n8n/configuracion_sla_n.json` | Valores vigentes de «SLA-N configuración» | MCP de n8n, 4-dic-2026 |
| `n8n/flujos/*.json` | Exportación completa de 4 flujos: Informe SLA, Vigía por ticket, Cerrador por lotes, SLA-MON | MCP de n8n, 4-dic-2026 |

**n8n canónico.** `cincominutos.app.n8n.cloud`, la instancia del MCP de n8n de Claude Code (confirmado por Roman el
4-dic). La ronda 0 lo comprueba buscando M1, el Informe y el Vigía por su id. Todo lo de `n8n/` sale de ahí. Los correos de diciembre llegan desde `n8n.5minutos.io`
(el enlace de ejecución del correo del Cerrador lo muestra); eso queda anotado como hecho, pero esa instancia no se
inventaría ni se mide.

## Referencias externas que el repo no contiene
El mapeo y los correos nombran cosas que viven fuera del repo. Los agentes las toman como **hechos declarados por
Roman**; no las buscan ni las inventan, y si una decisión depende de su detalle, la marcan como pregunta.

| Referencia | Qué se sabe | Dónde vive |
|---|---|---|
| A-363 | El Vigía está apagado en el n8n propio | Registro de acciones de 5minutos |
| A-406 | Alumnos con clase vigente en la lista de no marketing (3.366 medidos a mano el 4-nov) | Registro de acciones de 5minutos |
| dec-017, C-20 | Definición de gestión válida (la de dec-017 y las sumas de Roman, no la presentada al cliente) | Registro de decisiones de 5minutos |
| Tarea 17tvd0t1vyq | Migración del monitoreo a Slack (#uandes-alertas), pendiente | ClickUp |
| Restricción de Rocío | Sin estadísticas de cumplimiento del SLA por negocio sin autorización escrita | Acuerdo con UAndes |
| Campaña de Rocío | Las métricas 3 y 4 (rebotes y quejas) esperan esa campaña | — |
| Feriados de Chile | No están en ninguna base; no se cuentan hasta tener la lista | — |
