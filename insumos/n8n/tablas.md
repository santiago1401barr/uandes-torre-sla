# Tablas de datos de n8n que usa el monitoreo SLA-N de UAndes

Leídas el 4-dic-2026 con el MCP de n8n, en la instancia canónica (proyecto `38cYlah5Ko6qReHw`). La ronda 1 de la
Fase 0 lee sus filas con el mismo MCP. Las tablas marcadas **→ Supabase** tienen equivalente en el modelo de datos del repo
(`spec/design.md` §4); el resto es estado interno del motor y se queda en n8n.

| Tabla | ID (n8n canónico) | La escribe | La lee | Columnas | Destino |
|---|---|---|---|---|---|
| SLA-N configuración | `4B5S0NdOQPQcdNm4` | personas (a mano) | casi todos | `clave`, `valor` (gana el id más alto por clave) | Queda en n8n (el motor la usa). La torre lee una copia en su ficha (`torre.yaml`) y avisa si difieren |
| SLA-N M1 asignación resultados | `BmlOhtCaq8s4HdPP` | M1 | Informe, Aviso único | `ventana_hasta, contact_id, conversion, area, resultado, aviso, minutos, ticket_id, negocio_id, dueno, detalle, evaluado_en` | → Supabase `m1_resultados`. Sus filas históricas son el **conjunto de prueba dorado** del port de M1 |
| SLA-N pendientes para informe | `iDywErtDPiZKkTG0` | M1, Vigía, Revisor, monitores de «Para revisar» | Informe | `origen, clave, registro_url, area, que_pasa, que_hacer, gravedad, creado, informado` | → Supabase `pendientes` |
| SLA-N informe por negocio · estado | `OD2u8VpiXtAobDez` | Informe | Informe | `clave, corrida, incumplio, respeto, sinPlazo, huerfanos, anomalos, firmaCasos, asunto, resumen, html` | → Supabase `corridas` + `cortes_diarios` |
| SLA-N vigía | `moXUN6X0AZgBATtd` | Vigía | Vigía | `tipo, clave, creadoEn, detalle` | → Supabase `alertas` |
| SLA-N avisos vistos | `Cgn9GvmBxj0JvakZ` | Vigía, Cerrador | Vigía, Cerrador | `clave, origen, ejecucion, contactId, programa, recibidoEnMs, expiraMs, resultado, ticketId, accion, marca` | Queda (motor) |
| SLA-N cola juez | `D9sQeeInb5UoaxhY` | Juez | Informe, Vigía | `ticketId, seq, origen, estado, intentos, trozo, encoladoEn, tomadoEn, procesadoEn, veredicto, motivo, ultimoError` | Queda (motor); la torre la lee por API de n8n si hace falta (salud del motor) |
| SLA-N cola cierre | `XbiS8jEBsXfhWOCw` | Cerrador receptor | Cerrador lotes | `dealId, origen, evento, filaCfg, payload, estado, intentos, recibido, procesado, resultado, motivo, ejecucion` | Queda (motor) |
| SLA-N conciliador bitácora | `zLKtFAMuljTYCnck` | Conciliador | Informe, control de rotación | `clave, ticket, seq, negocio, dueno_ciclo, dueno_negocio, resultado, nota, motivo, modo, habria_movido, cambio_ts, cambio_origen, vence, fecha` | Queda; la torre mide el efecto en HubSpot |
| SLA-N avisos rápidos de rotación | `8CY6MWMmVBuMw85k` | Informe (aviso rápido) | Informe | `clave, tipo, ticket, contacto, avisado` | → Supabase `alertas` |
| SLA-N juez sombra WhatsApp | `6Cv1CPVasQ7sTUYI` | (sombra) | Informe | `clave, fecha, ticket, seq, dueno, contactos, desde, hasta, resultado, mensajes, hilos, primer_mensaje, parcial, detalle` | Revisar si sigue en uso |
| SLA-N aviso único (seco) | `2WyVYxJZmYSfsdGk` | Aviso único | — | `clave, contact_id, nombre, programa, area, conversion, etapa, resultado_m1, resultado_ahora, sigue_mal, en_horario, habria_avisado, minutos, asunto, texto, revisado_en` | → Supabase `alertas` (sin `nombre`: dato personal) |
| SLA-N ciclos viejos en paralelo | `kIWlMRX2NzBySqJi` | Seguimiento ciclos viejos | — | `contactId, ticketViejoId, ticketNuevoId, duenoViejo, programa, area, creadoMs, estado, motivo, revisadoMs` | → Supabase si el monitor sigue vivo |
| SLA-N sombra chatbot | `0ku1SO7ZSAE04n3N` | Sombra chatbot | — | 19 columnas (`contacto, nombre, chat, flujo, decision, juez, vence, …`) | Revisar si sigue en uso |
| SLA-N elector bitácora / contadores | `2JVutDUatSd7SZRq` / `PIYguC7N4AMP9dpo` | Elector | Vigía del elector | — | Queda (motor) |
| Revisor descanso bitácora | `QoraEVSsV3faWA7S` | Revisor | Revisor | `fecha, usuario, email, equipo, disponibilidad_antes, accion, modo, motivo, estado, corrida, tipo, clave, ticket, detalle, asig_*` | La parte de asignaciones → Supabase `eventos_asignacion` |
| SLA-MON estado última corrida | `2Ab5fXjkwKeP4xdg` | SLA-MON (legado) | SLA-MON | — | Se retira |
| sombra_sla_* (5 tablas) | proyecto `VRqcoiqEXJqbP6YQ` | flujos `[5minutos][SOMBRA]` | — | — | Ver hallazgo 1 del inventario |

| uandes_inventario_workflows | `YuwMmtlcxJJSUZ29` | flujo «UAndes · Inventario de workflows» (19-oct) | auditor de workflows de HubSpot | `flow_id, nombre, activo, tipo_inscripcion, codigo_o_webhook, inscritos_90d, completados_90d, …` | Fuente de la lista de workflows de HubSpot en la Fase 0 |

Otras tablas del motor que no toca la torre: `SLA-N cerrojos`, `SLA-N sellador estado/hilos/bitácora`,
`SLA-N negocio del ciclo`, `SLA-N hermanos bitácora`, `SLA-N higiene tickets bitácora`, `SLA-N programa manual bitácora`,
`SLA-N completar programa bitácora`, `SLA-N segunda pasada`, `SLA-N cierre en seco`, `SLA-N tareas del dueño anterior`,
`SLA-N líneas WhatsApp`, `SLA cola de verificacion`, `SLA consumidor aviso de atraso`, `SLA-RST estado ultima corrida`,
y las copias `[QA]` y `[BORRAR]`.

La descripción de la Poda del Sellador dice que **las tablas de n8n comparten espacio con otros flujos**: mover
`m1_resultados`, `pendientes`, `alertas` y estados de informe a Supabase libera ese espacio (medida de ahorro M2).
