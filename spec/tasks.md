# Tareas · Torre de control del SLA por negocio de UAndes

Responsable: **Roman**, en Claude Code conectado a este repo, desde la semana del 7-dic-2026.

## Fase 0 · Descubrimiento (antes de construir)

| # | Tarea | Requisitos | Verifica | Parar si |
|---|---|---|---|---|
| F0.0 | Conectar en Claude Code el MCP de HubSpot UAndes y el MCP de n8n, y subir el repo a GitHub. Opcional: `HUBSPOT_TOKEN_LECTURA` | R0.1, R7.2 | La sesión ve las herramientas `mcp__Hubspot_Uandes__*` y `mcp__n8n__*` | Falta uno de los dos MCP |
| F0.0b | Ronda 0 · permisos: `revisar_settings.py` y `qa_referencias.py` en PASA, portal 6925781, instancia n8n anotada, commit | R0.0 | Las dos revisiones dicen PASA; ninguna lectura pide permiso | La revisión de permisos no pasa |
| F0.1 | Pegar `fase0/PROMPT_INICIAL.md` como primer mensaje; desde ahí el ciclo corre solo hasta el feedback | — | Llega un reporte de máximo 8 líneas por ronda | — |
| F0.2 | Ronda 1 · medir (4 subagentes en paralelo) + gate r1. Reemplaza a T0 | R0.1–R0.3 | `verificar_descubrimiento.py --ronda r1` pasa y la relectura coincide | Mismo bloqueante dos veces |
| F0.3 | Ronda 2 · decidir (analista-valor y arquitecto-plataforma en paralelo) + gate r2 | R0.4, R0.5 | Gate r2 y `revisar_kpi.py` pasan | Más de 12 métricas «imprescindibles», o costo mayor que el ahorro |
| F0.4 | Ronda 3 · alertas y playbooks (disenador-alertas) + gate r3 | R0.5b | Gate r3 pasa, incluido `lint_procedimiento.py` | Más de 10 alertas tras unificar |
| F0.5 | Ronda 4 · boceto con alertas e instructivos (disenador-tablero) + gate r4 | R0.5c | Gate r4 pasa; el boceto abre en el navegador | — |
| F0.6 | Ronda 5 · QA y pruebas (qa-planificador y disenador-pruebas en paralelo) + gate r5 | R0.5d | Gate r5 pasa | Un objetivo sin caso real para probarlo |
| F0.7 | Ronda 6 · feedback de Roman, hasta 3 ciclos; al APROBADO, congelar catálogo, alertas y plan de pruebas en `spec/` | R0.6 | `fase0/feedback_roman.md` dice APROBADO; PR con el cambio a la spec | 3 ciclos sin aprobación → Pedro |

## Fase 1 · Construcción

Se ejecuta **después** del APROBADO de la Fase 0 y del OK de Pedro a `requirements.md` y `design.md`. Las tareas
T6 a T9 se ajustan al catálogo aprobado: lo descartado no se porta.
Cada tarea: prueba primero (TDD), un commit o PR por tarea, CI en verde para cerrar. «Verifica» dice cómo se
comprueba; «Parar si» dice cuándo detenerse y preguntar.

| # | Tarea | Requisitos | Depende de | Verifica | Parar si |
|---|---|---|---|---|---|
| T0 | **Reemplazada por F0.2.** El inventario del n8n canónico, sus ejecuciones de sep a nov y las tablas los deja la ronda 1 en `descubrimiento/r1/` | — | — | — | — |
| T1 | **Montar el repo.** TypeScript, Node 20+, vitest, eslint, tsc estricto, CI en `.github/workflows/ci.yml`, `.claude/settings.json` con los `deny` del CLAUDE.md | R7.6 | aprobación | CI corre en un PR y falla si una prueba falla | — |
| T2 | **Ficha y guarda de portal.** Cargar `torre.yaml` con esquema validado; verificar `portalId` contra la API al iniciar cada job | R1.1, R2.6 | T1 | Prueba: token de otro portal → el job termina sin escribir y la corrida queda `fallida` | — |
| T3 | **Cliente HubSpot solo lectura.** Lista permitida de método+ruta, paginación por cursor, lotes de 100, reintento con espera y `Retry-After`, conteo de llamadas | R1.4, R1.5, R7.1 | T1 | Pruebas: PATCH/DELETE/POST a ruta no permitida lanzan error; 429 con `Retry-After: 2` espera ≥ 2 s; tope alcanzado → pagina hasta el final | Hace falta una ruta de escritura para algo |
| T4 | **Base.** Migraciones del esquema `uandes` (§4 del diseño), RLS, vistas del tablero, retención de 30 días de `corrida_crudo` | R1.2, R1.3, R1.6, R7.3 | decisión de Supabase | `supabase db reset` aplica limpio; prueba: dos upserts iguales dejan una fila | Una columna pediría un dato personal del lead |
| T5 | **Corridas y crudo.** Envoltura común de job: abre corrida, guarda crudo, cierra con estado y conteos | R1.2, R1.3, R1.4 | T2–T4 | Prueba: excepción a mitad → corrida `fallida` con detalle; tope sin paginar → `parcial` con `piso_declarado` | — |
| T6 | **(Las pruebas en rojo ya vienen de F0.6: se mueven de `descubrimiento/pruebas/especificacion/` a `test/`.)** **Port de M1.** `src/reglas/m1.ts` con `evaluar()` y la ventana continua; job `m1` | R2.1 | T5, F0.2 | Pruebas doradas: los casos de `descubrimiento/pruebas/casos_dorados/` y las filas de `M1 asignación resultados` leídas en F0.2 reproduce su `resultado` y `aviso` (≥ 99 %, diferencias listadas) | Diferencias > 1 % que no se explican por datos que cambiaron después |
| T7 | **Port del Informe.** Ciclos del día, incumplimientos, rotación, evidencia de gestión, calendario hábil | R2.2, R7.7 | T5, F0.2 | Pruebas con los casos dorados del Informe de F0.6 (días de noviembre ya conciliados en F0.2) | La cifra no cuadra y la diferencia no es la lectura cortada |
| T8 | **Port del Vigía.** S1–S8 y conciliación horaria | R2.3 | T5, F0.2 | Prueba por señal con su caso positivo y negativo, tomado de `SLA-N vigía` | Una señal depende de una tabla del motor que la torre no lee |
| T9 | **«Para revisar».** Un módulo por tipo (dos dueños, conciliador sin seguir, descanso-medición, chat sin negocio, aviso único, vigía del elector, M1 no urgentes) | R2.4, R2.5 | T5, F0.2 | Pruebas doradas con `pendientes` exportados: misma `clave` y `gravedad` | El monitor está apagado en producción (se retira, no se porta) |
| T10 | **Avisos.** `alertas.ts` + plantillas de correo de M1, urgentes e informe; enlace al tablero y al playbook; modo `sombra` sin envío | R3.1–R3.5 | T6–T9 | Prueba: mismo caso en 3 corridas → 1 correo; caso que desaparece → `cerrada_en` | — |
| T11 | **Salud del motor.** Cliente n8n solo lectura, contra la instancia que se decida (pregunta 8 de `requirements.md` §6); job `motor` que guarda ejecuciones y tasa de 429 | R6.1, R6.2 | T5 | Prueba con respuesta grabada de la API de ejecuciones | La API key de n8n no permite solo lectura (pedir decisión) |
| T12 | **Tablero.** Titular, semáforos, IDs con enlace, tendencia, «actualizado a las …», gris tras 2 corridas, refresco por Realtime, login | R4.1–R4.7 | T4, T6–T11 | Revisión visual con datos de sombra; prueba de la vista: dato viejo → estado `gris` | — |
| T13 | **Infraestructura.** Según decisión del §2 del diseño: jobs programados, secretos, despliegue desde Actions, meta-monitoreo | R7.2, R7.4, R7.5 | T5–T12 | Matar un job 2 ciclos → llega un aviso por la ruta independiente; costo mensual estimado escrito en `docs/costo.md` | Costo estimado > ahorro medido en T0 (decide Pedro) |
| T14 | **Sombra y paridad.** 5 días hábiles en paralelo; reporte diario en `test/paridad/reportes/` | R5.1, R5.2, M3 | T13 | Reporte con ≥ 99 % por regla y cada diferencia explicada | Paridad < 99 % al día 5 |
| T15 | **Corte por flujo** en el orden del §9 del diseño; despublicar en n8n; anotar cada paso en `docs/corte.md` | R5.3, R5.4 | T14 + OK de Roman | Tras cada corte: el aviso llega desde el repo y no desde n8n; prueba de vuelta atrás hecha una vez en el primer flujo | Cualquier aviso urgente que n8n habría mandado y el repo no |
| T16 | **Medir el ahorro y cerrar.** M1, M2, M4–M6 antes/después; playbooks en `docs/playbooks/`; actualizar la spec con lo que cambió | M1–M6 | T15 | Tabla de métricas con fuente y fecha en `spec/resultado.md` | — |
| T17 | **QA final** por alguien distinto de quien construyó, contra cada criterio de `requirements.md` | todos | T16 | Checklist firmado en `spec/qa.md` | Un criterio MUST sin evidencia |

Créditos sugeridos (escala 5minutos): T1–T5 Mediana; T6–T9 Grande en conjunto; T10–T13 Mediana; T14–T17 Mediana.
Total estimado: **proyecto**, no requerimiento chico. Se reparte en el sprint según el cap del cliente.
