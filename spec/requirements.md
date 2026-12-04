# Requerimiento · Torre de control del SLA por negocio de UAndes fuera de n8n

| Campo | Valor |
|---|---|
| Cliente / portal | UAndes Online · HubSpot `6925781` |
| Pedido por | Roman, 4-dic-2026 |
| Aprueba | **Pedro** (arquitectura, costo, infraestructura nueva) · Roman (contenido de los avisos) |
| Estado | **Borrador para aprobación.** La Fase 0 puede arrancar; la Fase 1 (construcción) espera el APROBADO de Roman al catálogo y el OK de Pedro a la arquitectura |
| Ejecuta | Roman, en Claude Code conectado a este repo · semana del 7-dic-2026 |
| Triage `itr-express` | **Escala**: toca varios sistemas (HubSpot, n8n, GitHub, base nueva), lee un portal en vivo, crea infraestructura y son más de 3 tareas. Va por spec completa |
| Método base | `insumos/metodologia_torre_de_control_amoble.md` (torre de Amoblé, borrador de Santi del 3-dic) |

## 1. Problema

El monitoreo del SLA por negocio de UAndes vive en ~11 flujos de n8n que corren cada 5 a 30 minutos y avisan por
correo. Funciona, pero:

1. **Cuesta ejecuciones y espacio en n8n**: los monitores corren de día y de noche y guardan su estado en tablas de
   n8n que comparten espacio con otros flujos.
2. **No tiene historia**: cada correo es una foto. No se ve la tendencia ni se puede recalcular un día pasado.
3. **No hay vista única**: cada flujo manda su correo, con su propia deduplicación. Nadie ve el conjunto.
4. **Algunas lecturas se cortan**: el informe del 3-dic avisó «Lectura cortada 100/100»; la cifra es un piso.
5. **La lógica no está versionada ni probada fuera de n8n**: está en nodos Code, cambiada a mano, con fechas en
   comentarios como único historial.

El dolor real no es «tener un tablero». Es **saber cada día, con evidencia y sin ruido, si los leads de UAndes se
asignan y se atienden a tiempo, y qué hay que arreglar hoy**, gastando menos n8n.

## 2. Resultado esperado

Un repositorio en GitHub, trabajado con Claude Code, que:
- **lee** HubSpot y n8n (solo lectura; en la Fase 0, con los MCP de la sesión de Claude Code),
- **calcula** las mismas reglas que hoy calculan M1, el Informe, el Vigía y los monitores de «Para revisar»,
- **guarda** cada corrida y su dato crudo en una base compartida,
- **publica** un tablero que se actualiza solo y dice a qué hora se actualizó,
- **avisa** por correo una sola vez cuando algo cambia,
- y permite **apagar** esos flujos en n8n.

El motor SLA-N (Decisor, Reloj, Juez, Cerrador, Sellador, Hermanos, Conciliador, Elector y afines) **queda en n8n**:
escribe en HubSpot y no es parte de este requerimiento.

## 3. Métricas de éxito (se miden antes y después)

| ID | Métrica | Hoy (lo mide la Fase 0, con sep a nov) | Meta |
|---|---|---|---|
| M1 | Ejecuciones por mes de los flujos de monitoreo en n8n (promedio de sep, oct y nov) | estimado ~25.000/mes¹ | 0 tras el corte |
| M2 | Filas en tablas de n8n del monitoreo (`M1 resultados`, `pendientes`, `vigía`, estados) | a medir | 0 nuevas tras el corte |
| M3 | Paridad del port contra n8n en la corrida en paralelo | — | ≥ 99 % por regla (§R5) |
| M4 | Antigüedad del dato que muestra el tablero en jornada | — | ≤ 15 min el 95 % del tiempo |
| M5 | Avisos repetidos del mismo caso | hoy depende del flujo | 0 (alerta una sola vez) |
| M6 | Lecturas cortadas | ≥ 1 por día (3-dic) | 0 sin declarar |

¹ Suma de cadencias declaradas: Vigía cada 5 min en jornada, Vigía del elector cada 5 min, M1 y Revisor cada 15 min,
Aviso único cada 10 min, monitores de 30 min, Informe con aviso rápido. Se reemplaza por la cifra real que mide la
ronda 1 de la Fase 0 con septiembre a noviembre; diciembre no se usa porque al 4-dic lleva cuatro días.

## 4. Requisitos

### R0 · Fase 0: descubrir antes de construir
No se porta todo lo que hay: primero se mide y se decide qué vale la pena.
- **R0.0** El ciclo DEBE ser autónomo: su primera ronda DEBE verificar que `.claude/settings.json` permite sin preguntar
  todas las lecturas de los MCP de HubSpot UAndes y de n8n, niega todas sus escrituras y el Manager de HubSpot, y que el
  hook de solo lectura bloquea una escritura de prueba (`herramientas/revisar_settings.py`). Si no pasa, el ciclo no lee.
- **R0.1** El ciclo DEBE inventariar el n8n canónico (el del MCP de n8n de la sesión) completo, con flujos activos e
  inactivos, y los workflows de HubSpot de la cadena del lead, con ejecuciones por mes de septiembre a noviembre.
- **R0.2** DEBE recalcular desde HubSpot los KPIs que hoy reportan los correos, para 10 días hábiles de noviembre o
  antes en que n8n tenga datos, y
  explicar cada diferencia mayor al 1 % con lo que guardó n8n.
- **R0.3** DEBE evaluar la fuente, la factibilidad y el costo de las 12 métricas y los 5 tramos del embudo del mapeo de
  Roman (`insumos/monitoreo_actual/mapeo_monitoreo_uandes_4dic.md`).
- **R0.4** Cada KPI actual y cada candidato DEBE terminar con una decisión (tablero, alerta, ambos, diferir, descartar),
  la decisión de negocio que habilita, su dueño y su razón. Máximo 5 métricas en el primer nivel y 12 en el tablero.
- **R0.5** DEBE definir cómo correría cada monitor (código determinista por defecto; modelo solo donde haga falta
  criterio y siempre en lectura), dónde, con qué costo mensual y cuánto ahorra en n8n, con los supuestos escritos.
- **R0.5b** DEBE definir hasta 10 alertas unificadas por caso, cada una con las 7 preguntas respondidas, su severidad,
  dueño, canal y un playbook de respuesta que pase `lint_procedimiento.py`; al menos una de ausencia de datos.
- **R0.5c** DEBE entregar un boceto HTML del tablero con cifras reales, panel de alertas e instructivos «Qué hacer».
- **R0.5d** DEBE dejar trazabilidad requisito → métrica o alerta → prueba, el plan de pruebas de la Fase 1 y casos
  dorados positivo y negativo por cada métrica y alerta incluida.
- **R0.6** La Fase 0 termina cuando Roman escribe APROBADO. El catálogo aprobado **reemplaza** la lista de R2.1 a R2.4
  como alcance de la construcción: lo que se descartó no se porta, aunque exista hoy en n8n.
- **R0.7** Todo lo de R7.1 (solo lectura) y R7.3 (privacidad) aplica también a la Fase 0, verificado por
  `herramientas/verificar_descubrimiento.py` en cada ronda.

Notación: **DEBE** = obligatorio, **DEBERÍA** = recomendado, **PUEDE** = opcional. Cada criterio es verificable;
`tasks.md` dice cómo.

### R1 · Corridas confiables
- **R1.1** CUANDO arranca una corrida, EL SISTEMA DEBE verificar que el token lee el portal `6925781` y abortar sin
  escribir nada si no coincide.
- **R1.2** EL SISTEMA DEBE registrar cada corrida con inicio, fin, job, filas leídas, llamadas, llamadas fallidas,
  estado (`ok`, `parcial`, `fallida`) y versión del código (commit).
- **R1.3** EL SISTEMA DEBE guardar el dato crudo de cada corrida (respuestas de la API, sin datos personales del lead
  final) durante 30 días, para poder recalcular un día con una definición corregida.
- **R1.4** CUANDO una consulta devuelve tantos registros como su tope, EL SISTEMA DEBE paginar hasta el final; si no
  puede, DEBE marcar la cifra como piso y la corrida como `parcial`. Nunca presenta un piso como total.
- **R1.5** CUANDO HubSpot responde 429 o 5xx, EL SISTEMA DEBE reintentar con espera creciente, respetando
  `Retry-After`, hasta un máximo configurable; agotado el máximo, la corrida queda `parcial` con el detalle.
- **R1.6** Recorrer la misma ventana dos veces DEBE dejar el mismo resultado (escritura por clave
  `cliente + job + ventana + registro`).

### R2 · Mismas reglas que hoy (port de la lógica)
Alcance provisorio: lo que sigue es lo que existe hoy. Tras la Fase 0, solo se porta lo que el catálogo aprobado mantiene (R0.6).
- **R2.1 M1.** DADO un formulario de hace 30 a 45 min, CUANDO corre M1, ENTONCES EL SISTEMA DEBE clasificarlo con los
  mismos resultados que hoy (`ASIGNADO`, `ASIGNADO_TARDE`, `SIN_TICKET`, `SIN_DUENO`, `SIN_NEGOCIO`,
  `DUENO_OTRA_AREA`, `CONTACTO_OTRO_DUENO`, `NEGOCIO_CERRADO`, `YA_PAGO`, `SIN_EVIDENCIA` y las exclusiones) y la misma
  ventana continua entre corridas (sin huecos ni dobles conteos).
- **R2.2 Informe.** EL SISTEMA DEBE calcular por día: entraron al ciclo, vencieron, con y sin incumplimiento, rotación
  de los incumplidos (bien con certeza, para revisar, mal con gestión en plazo, sin rotar) y la evidencia de gestión
  por caso (llamadas, correos y WhatsApp del dueño del ciclo, y actividad a nombre de otro usuario), con el mismo
  método que explica el correo actual.
- **R2.3 Vigía.** EL SISTEMA DEBE evaluar las señales S1–S8 y la conciliación horaria (I1, I2, I5, I9, D4, TSK-M,
  CI-04, volumen) que hoy evalúa el Vigía por ticket.
- **R2.4 «Para revisar».** EL SISTEMA DEBE producir los mismos tipos de pendiente que hoy alimentan esa sección (M1 no
  urgentes, dos dueños en la misma área, conciliador sin seguir, asignación a persona en descanso, lead del chat sin
  negocio, aviso único, vigía del elector), cada uno con clave estable, área, qué pasa, qué hacer y gravedad.
- **R2.5** Cada regla DEBE vivir en **un** módulo con pruebas; ninguna métrica se define dos veces.
- **R2.6** Los parámetros que hoy están en `SLA-N configuración` (áreas abiertas, etapas, pipelines, umbrales,
  destinatarios) DEBEN leerse de la ficha `torre.yaml`. CUANDO la ficha difiere de la tabla de n8n en una clave que
  usa la torre, EL SISTEMA DEBE avisarlo una vez.

### R3 · Avisos
- **R3.1** EL SISTEMA DEBE avisar por correo **una sola vez** por caso abierto, y cerrar el caso solo cuando deja de
  salir; el tablero muestra desde cuándo está abierto.
- **R3.2** Los correos urgentes de M1 DEBEN salir en el mismo plazo que hoy (dentro de la corrida que detecta el caso)
  y conservar el contenido descrito en `insumos/monitoreo_actual/correos_actuales.md` §2, más el enlace al tablero.
- **R3.3** El informe de las 13:00 y 21:00 (Chile, lun–sáb) DEBE seguir llegando, con su contenido actual y un enlace
  al tablero.
- **R3.4** Cada aviso DEBE llevar severidad (SEV-1 a SEV-4), dueño y el enlace a su playbook de respuesta
  (`docs/playbooks/`, que nacen de `descubrimiento/playbooks/`).
- **R3.5** Los destinatarios DEBEN salir de la ficha; hoy `roman@5minutos.io` (y `moises@5minutos.io` en M1 y en el
  revisor de descanso).

### R4 · Tablero
- **R4.1** EL SISTEMA DEBE publicar un tablero que lea de la base y muestre «actualizado a las …»; CUANDO el dato
  tiene más de 2 corridas de atraso, el tablero DEBE ponerse en gris y decirlo.
- **R4.2** Primera fila: un titular con la conclusión del día y semáforos por sección (asignación de formularios,
  SLA del día, rotación, «Para revisar», salud del motor n8n, salud de la propia torre).
- **R4.2b** El tablero DEBE tener un panel de **alertas abiertas** (severidad, desde cuándo, dueño, caso) y, por cada
  una, el instructivo **«Qué hacer»**: síntoma, primeros pasos, cuándo escalar y enlace al playbook completo. Debe poder
  seguirlo alguien que no construyó el sistema.
- **R4.3** Cada rojo DEBE bajar a la lista de IDs con su dueño y enlace a HubSpot («5 incumplieron y no rotaron:
  estos, de estas personas»).
- **R4.4** EL SISTEMA DEBE mostrar historia: cortes diarios desde el arranque, con la línea base de antes del corte.
- **R4.5** El tablero DEBERÍA refrescarse solo (sin recargar) cuando entra una corrida nueva.
- **R4.6** El tablero interno muestra IDs y dueños; NO DEBE mostrar nombre, correo, teléfono ni RUT de los leads.
  Una vista para UAndes (solo conteos por área) PUEDE construirse después y se publica solo con OK de Pedro.
- **R4.7** El acceso al tablero DEBE requerir inicio de sesión con cuenta de 5minutos.

### R5 · Migración sin perder vigilancia
- **R5.1** El repo DEBE correr **en paralelo** con los flujos de n8n al menos 5 días hábiles, sin mandar correos
  (modo sombra), guardando lo que habría avisado.
- **R5.2** EL SISTEMA DEBE producir un reporte de paridad por regla: casos donde n8n y el repo coinciden, difieren, y
  el porqué de cada diferencia. El corte exige ≥ 99 % de coincidencia en M1 y en las cifras del Informe, y cada
  diferencia explicada.
- **R5.3** El corte se hace flujo por flujo: se enciende el aviso en el repo y se despublica el flujo en n8n en el
  mismo paso. La vuelta atrás DEBE ser republicar el flujo en n8n y apagar el job, en menos de 10 minutos.
- **R5.4** Los flujos despublicados se conservan 30 días antes de archivarse.

### R6 · Salud del motor (lo que queda en n8n)
- **R6.1** EL SISTEMA DEBERÍA leer por API de n8n (solo lectura, en la instancia que se decida en el gate) las ejecuciones de los flujos del
  motor y mostrar fallidas, duración y tasa de 429 por flujo.
- **R6.2** EL SISTEMA DEBE mostrar los correos de error del motor que hoy llegan (Cerrador por lotes, Alerta de fallo)
  como eventos del panel, sin reemplazarlos.

### R7 · No funcionales
- **R7.1 Solo lectura.** La torre NUNCA escribe en HubSpot ni en n8n. El cliente HTTP DEBE rechazar por código todo
  método o ruta fuera de una lista permitida (GET, y POST solo a `/search` y `/batch/read`), con prueba.
- **R7.2 Secretos.** Tokens en el gestor de secretos del entorno de ejecución y en GitHub Secrets; nunca en el
  código, en la ficha ni en el chat. App privada de HubSpot dedicada, con permisos de solo lectura.
- **R7.3 Privacidad.** A la base van IDs de registros y de usuarios; nunca nombre, RUT, teléfono ni correo de leads.
- **R7.4 Costo.** El costo mensual de la infraestructura nueva DEBE declararse antes del corte y ser menor que el
  ahorro medido en n8n, o Pedro lo aprueba explícitamente.
- **R7.5 Meta-monitoreo.** CUANDO no hay corrida exitosa de un job en 2 ciclos seguidos, EL SISTEMA DEBE avisar una
  vez por una ruta que no dependa del propio job.
- **R7.6 Calidad.** Toda regla se construye con prueba primero (TDD). CI corre pruebas, lint y tipos en cada push; no
  se despliega con CI en rojo.
- **R7.7 Zona horaria y calendario.** Todo cálculo de plazo usa `America/Santiago` y el calendario hábil chileno
  vigente, igual que el motor.

## 5. Fuera de alcance
- Cambiar el motor SLA-N o cualquier flujo que escribe en HubSpot.
- Cambiar las reglas de negocio del SLA (plazo de 7 h hábiles, rotación, áreas). Si al portar aparece un error de
  regla, se anota y se decide aparte; el port reproduce lo que hay.
- Vista para el cliente (R4.6) más allá de dejarla posible.
- Los flujos `[5minutos][SOMBRA]` y «Asignación de Coordinadores» (hallazgos del inventario): se informan, no se tocan.

## 6. Preguntas abiertas para el gate (decide Pedro)
1. **Dónde corren los jobs.** GitHub Actions programado tiene intervalo mínimo de 5 minutos y GitHub advierte que
   las corridas programadas pueden atrasarse en horas de carga y, con carga alta, descartarse. Para jobs cada 5–15
   min se recomienda **Cloud Run Jobs + Cloud Scheduler** desplegados desde el repo; GitHub Actions queda para CI,
   despliegue y el informe de 13:00/21:00. Alternativa: Supabase `pg_cron` + Edge Functions. Ver `design.md` §2.
2. **Base:** ¿proyecto de Supabase existente de 5minutos con esquema `uandes`, o proyecto nuevo?
3. **Ahorro:** se mide con ejecuciones de septiembre a noviembre en el n8n canónico. ¿Se busca ahorro de ejecuciones del
   plan, de carga del servidor o de espacio de tablas? Cambia cómo se presenta M1/M2.
4. **Hospedaje y acceso del tablero:** Cloud Run con inicio de sesión Google de 5minutos (recomendado), o Supabase
   Auth + página estática.
5. **Lenguaje:** TypeScript (recomendado: la lógica actual es JavaScript y se porta casi sin reescribir) o Python.
6. **Flujos dudosos:** ¿siguen en uso el Control del lead del chat, la Sombra del chatbot, el Seguimiento
   de ciclos viejos y el juez sombra de WhatsApp? Los que no, se retiran sin portar.
7. ~~Responsable y fecha~~: Roman, semana del 7-dic-2026.
8. **Instancia de n8n para la Fase 1:** la Fase 0 usa el MCP de n8n de la sesión. Los correos de diciembre salen de
   `n8n.5minutos.io`; en el gate se decide de qué instancia leerá la salud del motor el sistema construido.
