# Inventario de flujos n8n de UAndes (SLA y monitoreo)

Leído el 4-dic-2026 con el MCP de n8n, que apunta a la instancia canónica (`cincominutos.app.n8n.cloud`).

**Estado de los flujos.** En la instancia canónica, los flujos `[SLA-N]` figuran despublicados y su última ejecución es
del **17-nov-2026 cerca de las 14:50 UTC**. Siguen siendo el inventario canónico: la ronda 1 de la Fase 0 los
inventaría completos, activos e inactivos, y mide sus ejecuciones de septiembre a noviembre. Los correos de diciembre
llegan desde `n8n.5minutos.io` (el del Cerrador enlaza a la ejecución 57632 del flujo `xMR0bmo9qy24mMrp` de esa
instancia); queda anotado como hecho y no se inventaría.

Columna «Destino» = propuesta de este requerimiento (la decide Pedro en el gate de aprobación):
- **Migra**: pasa al repo; el flujo n8n se despublica después de la paridad.
- **Queda**: sigue en n8n (escribe en HubSpot o es parte del motor). La torre solo lee su efecto.
- **Retira**: legado del camino por contacto (SLA 7 h); no se migra.

## 1. Capa de monitoreo (lo que se migra)

| Flujo | ID (n8n canónico) | Cadencia | Qué produce | Tablas n8n | JSON en `flujos/` | Destino |
|---|---|---|---|---|---|---|
| [SLA-N] M1 · Asignación de leads | `7GykBQ4dw23dEJfQ` | cada 15 min, 24×7 | Revisa formularios de hace 30–45 min (ticket, dueño, negocio trial, área, contacto). Correo «[SLA-N] M1 · N lead(s) con problema de asignación (área)» solo por SIN_TICKET, SIN_DUENO, DUENO_OTRA_AREA, SIN_NEGOCIO, SIN_EVIDENCIA; el resto va a «Para revisar» | escribe `SLA-N M1 asignación resultados`, `SLA-N pendientes para informe`; lee `SLA-N configuración` | no (ronda 1)¹ | Migra |
| [SLA-N] Informe SLA por negocio | `mLZQLeleA0I0bsus` | 13:00 y 21:00 lun–sáb (Chile) + «aviso rápido» 7,37 min de 9 a 20 + webhook por fecha | Correo «N novedades · SLA por negocio · entraron · incumplimientos · sin rotar · en bucle», con asignación del día (de M1), incumplidos, rotación y «Para revisar». Correos de infra y urgentes | lee configuración, M1 resultados, cola juez, pendientes, conciliador bitácora, juez sombra WhatsApp, avisos rápidos; escribe estado del informe y marca pendientes informados | sí | Migra |
| [SLA-N] Vigía por ticket (K11) | `q8uc0j1TGCPXkVUD` | cada 5 min en jornada, cada 30 min fuera; conciliación cada hora (:17) | Red y alertas S1–S8, conciliación horaria (I1, I2, I5, I9, D4, TSK-M, CI-04, volumen) y limpieza de tablas. Correos «Alerta del vigía» y «Conciliación» | lee configuración, avisos vistos, cola juez, pendientes; escribe `SLA-N vigía`, pendientes; borra avisos vistos y vigía viejos | sí | Migra (la limpieza de tablas de n8n queda en n8n mientras existan) |
| [SLA-N] Monitor de contactos con dos dueños en la misma área | `LM5uWYUvW6flQnWq` | cada 30 min | Aviso en «Para revisar» | pendientes | no (ronda 1) | Migra |
| [SLA-N] Seguimiento de ciclos viejos en paralelo | `8rVR2uWay0WXIw0i` | antes de cada informe | Aviso en «Para revisar» | `SLA-N ciclos viejos en paralelo`, pendientes | no (ronda 1) | Migra o Retira (si ya no quedan ciclos viejos abiertos) |
| [SLA-N] Conciliador · control de rotación (en seco) | `0BwSYYqlpUvOH9OW` | cada 30 min | Aviso en «Para revisar» | conciliador bitácora, pendientes | no (ronda 1) | Migra |
| [SLA-N] Aviso único · Lead sin atender (seco) | `x9iY9kCRydoOEjli` | cada 10 min | Re-revisa a los 60 y 120 min los leads que M1 marcó sin atender; anota el aviso que habría salido | `SLA-N aviso único (seco)` | no (ronda 1) | Migra |
| [SLA-N] Control del lead del chat · solo lectura | `aEAFz9AwYD1UOhgA` | cada 15 min | Correo urgente si un lead del chat no tiene negocio Trial a los 15 min | — | no (ronda 1) | Migra (confirmar si está publicado en producción) |
| [SLA-N] Vigía del elector (Salud) | `IhFxyqPWDZSmKPUm` | cada 5 min | Urgente: ticket de Salud sin dueño 8+ min, fallas del elector, dueño distinto entre ticket, negocio y plazo | elector bitácora | no (ronda 1) | Migra |
| [SLA-N] Sombra del chatbot · cadena completa | `SNoDJQwg9kM9HkKu` | cada hora | Tabla de reconstrucción de la cadena del chat | `SLA-N sombra chatbot` | no (ronda 1) | Migra o Retira (confirmar si sigue en uso) |
| [SLA] Revisor de disponibilidad por descanso | `NV0I6EcsalAfaW1r` | cada 15 min | **Mixto.** Mide asignaciones a personas en descanso (correo «[Descanso] URGENTE», a Roman y Moisés) **y además escribe** `away` en usuarios | `Revisor descanso bitácora` (`QoraEVSsV3faWA7S`), pendientes | no (ronda 1)¹ | Se parte: la medición migra; la corrección a `away` queda en n8n |

¹ Se leyó con el MCP, pero su respuesta vino en línea y no quedó en archivo; lo guarda la ronda 1 en `descubrimiento/r1/flujos/`.

## 2. Alertas de error del motor (quedan en n8n; el tablero las muestra)

| Flujo | ID (n8n canónico) | Qué hace | JSON |
|---|---|---|---|
| [SLA] Alerta de fallo · Ecosistema SLA 7h | `FuLzp6xuO1wMw6GC` | `errorWorkflow` de todos los flujos SLA: avisa nombre, ejecución, nodo y mensaje | no (ronda 1) |
| [SLA-N] Cerrador · procesador por lotes | `xEg5RYTfkF5XxVEE` (en `n8n.5minutos.io`: `xMR0bmo9qy24mMrp`) | Motor que cierra ciclos cada 5 min; manda «[SLA-N] Cerrador por lotes: N caso(s) que necesitan revisión» cuando una fila agota intentos o la configuración es inválida | sí |

## 3. Motor SLA-N (queda en n8n; fuera de alcance)

Escriben en HubSpot. La torre nunca escribe: solo mide su efecto en el portal.

| Flujo | ID (n8n canónico) | Rol |
|---|---|---|
| [SLA-N] Decisor por negocio | `tm3sESjcFP1lJh37` | K1+K2: decide por (contacto, programa), reabre o crea ticket |
| [SLA-N] Reloj por ticket | `0Y3QGCZVOdmJgTgG` | K5: calcula vencimiento del ciclo |
| [SLA-N] Juez por ticket · entrada / · lote | `6w8RLDYjfeuhmFaX` / `gD6cnBFrEOTHkDIx` | K7: marca vencido y juzga |
| [SLA-N] Cerrador por negocio / · receptor (cola) | `gGtUNtYUSqbqKoHb` / `yA9GdrLaOjwDGOml` | K9 y su cola |
| [SLA-N] Sellador de gestión | `JgSzcZh6M9uNI8s7` | Asocia actividades y sella gestión |
| [SLA-N] Hermanos de la misma área | `wdBzsey69eHJJY8a` | Copia dueño e inicio de plazo |
| [SLA-N] Conciliador de dueños a mano | `00ag2wrJO07kgcIB` | Pasa plazo, ticket y negocio al dueño nuevo |
| [SLA-N] Elector por fuente y programa | `RufhxY3QuPZXWEh4` | Reparto por fuente y programa |
| [SLA-N] Segunda pasada de formularios seguidos | `FVCqTZ7cEim16XZj` | Reinscribe el segundo formulario |
| [SLA-N] Completar programa (chat / hechos a mano) | `nS1CC74KXUqdmLFW` / `TCl5ehpYYZlByYtu` | Completa programa |
| [SLA-N] Higiene de tickets por negocio | `OuQsS4SQmGabO2bl` | Borra tickets sobrantes con copia |
| [SLA-N] Borrar tarea del dueño anterior (seco) | `XNuSHcA2pl8YQeRk` | — |
| [SLA] Disponibilidad según equipo de descanso | `kHn9ZBnd9nKT71EQ` | Marca away/available por equipo |
| [SLA] Reinicio diario del contador de reasignaciones | `3qaZCUt9JHhfCtQk` | Medianoche Santiago |
| [SLA-N] Poda de tablas del Sellador | `0UES7H8PM76aK3F4` | Mantención de tablas n8n |
| SLA Receptor · Encolar verificación | `J4nUc0aPuOnXTWmG` | **Sigue `active: true`** en la instancia canónica (camino viejo). Verificar si recibe tráfico |

## 4. Legado del camino por contacto (SLA 7 h): se retira, no se migra

| Flujo | ID (n8n canónico) | JSON |
|---|---|---|
| [SLA-MON] Monitoreo operativo SLA 7h | `AMO7rWk9XjFfxuO6` | sí (referencia de diseño: dictamen desde fechas durables) |
| Monitoreo diario vigencias y SLA | `Zfxt8OCFCtOoZFQv` | no |
| Auditor de reasignaciones por SLA 7h | `RR5Qiq0oHkzHzxCS` | no |
| [SLA-AUD] Auditoría del ciclo incumplido | `bGdmqrU6YQ2FNQ4c` | no |
| SLA Consumidor v2 · Juez por lotes / Recuperador / Reproceso | `4iUnF7EeD20F7CiI` / `RtrdRewyQo8atWVI` / `BSPGK3azs25E1lNf` | no |

## 5. Hallazgos al inventariar (no son parte del alcance, pero afectan el ahorro)

1. **Cinco flujos `[5minutos][SOMBRA] SLA …` corren hoy en la instancia canónica** cada 30 min (34 ejecuciones por día cada uno):
   `4Jdi8WCun4faJYOB` falla cerrada del respaldo, `iroN70ghbF0QBN6D` protección de 12 meses, `pz7aa8xZouByJdFm`
   recalcular vencimiento, `ng238KGLNaMhc0lk` un plazo por persona y área, `9yiglQEW2fjbo6jc` vigía. Escriben las tablas
   `sombra_sla_*`. Hay que confirmar si son de UAndes y si siguen haciendo falta: apagarlos es ahorro inmediato.
2. **UANDES · Asignación de Coordinadores** (`VexENJJHDDInHKki`) corre en la instancia canónica por webhook: 143 ejecuciones y
   51 fallidas en las últimas 24 h al 4-dic. No es monitoreo, pero conviene revisarlo aparte.
3. El correo del Informe del 3-dic marcó «Lectura cortada · casos_respeto 100/100»: la consulta llega a su tope sin
   paginar. El port al repo debe paginar (requisito R2.4).
