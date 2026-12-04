# Mapeo de monitoreo de UANDES

**Para:** Roman · **Fecha:** 4-dic-2026 · **Estado:** propuesta, sin cambios en HubSpot ni en n8n.

Cubre el sistema de asignación por negocio (HubSpot 6925781 y n8n propio). Cada alerta nueva necesita tu OK; los cambios en el portal también el de Rocío.

## En 5 minutos

- **Lo que más duele si falla es que no se note.** Pasó del 17 al 24 de noviembre: n8n no corrió y nadie lo vio hasta que se restauró.
- **Un punto ciego crítico:** el Vigía, que revisa los tickets sin dueño, sigue apagado en el n8n propio (A-363). Mientras esté apagado, nadie avisa cuando un lead queda sin dueño.
- **Hay 4 alertas nuevas que valen el esfuerzo:** las 1, 2, 5 y 9 de la lista de abajo.
- **Hay 3 superposiciones:** Vigía, Control de dueño conservado y Monitor de vigencia avisan sobre lo mismo. Conviene que cada caso tenga un solo dueño de aviso.

## 1. Lo que ya existe

| Monitor | Qué vigila | Canal hoy | Estado a verificar |
|---|---|---|---|
| M1 | Avisos de leads de áreas abiertas | Correo, una vez por corrida | Publicado |
| Informe SLA por negocio | Resumen de gestión y plazos | Correo 13:00 y 21:00 | Publicado |
| Aviso rápido del Informe | Casos nuevos que rotaron mal o no rotaron | Correo urgente | Publicado desde el 28-oct |
| Vigía | Tickets sin dueño, plazos, reasignando | Correo urgente y «Para revisar» | **Apagado en n8n propio (A-363)** |
| Control de dueño conservado | Negocios con dueño del área que lo pierden | Correo urgente, cada 30 min | Publicado desde el 30-nov |
| Control del 0190 | Cursos y diplomados en el área equivocada | Correo urgente o «Para revisar», cada hora | Publicado desde el 10-nov |
| Monitor de vigencia por meses | Negocios soltados por las reglas de 2, 3, 6 y 12 meses | Correo urgente | Revisar su uso |
| Monitor de duplicados y pagos | Compras sin negocio, duplicados | Correo urgente | Publicado |
| Sellador | Sello de gestión válida en el negocio | Sin alerta propia | Escribe desde el 29-oct; hueco desde el 17-nov |
| Juez del SLA | Veredicto de cada plazo | Sin alerta propia | Lee WhatsApp desde el 9-nov |

## 2. Las 12 métricas propuestas

Umbrales en lenguaje de negocio. Donde no hay un objetivo declarado, el umbral es una propuesta a validar.

| # | Métrica | Tipo | Umbral propuesto | Severidad | Dueño | Canal | Ya existe |
|---|---|---|---|---|---|---|---|
| 1 | Ejecuciones de n8n por hora | Ausencia de datos | Cero ejecuciones en 30 min en horario hábil | SEV-1 | Roman | Correo urgente | No. Hoy no hay monitor externo |
| 2 | Leads sin ticket ni dueño a los 10 min | Funcional | Cualquier caso | SEV-1 | Roman; Pedro informado | Correo urgente | Parcial: el Vigía (apagado) |
| 3 | Rebote duro por envío masivo | Tasa | Más de 3 % en el lote | SEV-2 | Roman | Correo urgente y pausa | No (campaña propuesta) |
| 4 | Quejas de spam por envío | Tasa | Más de 0,3 % | SEV-1 | Roman | Correo urgente y pausa | No (campaña propuesta) |
| 5 | Autenticación del dominio (SPF, DKIM, DMARC) | Configuración | Falta cualquiera de los tres | SEV-2 | TI de UANDES; Roman | Correo diario | No |
| 6 | Reasignaciones a alguien en descanso o ausente | Funcional | Cualquier caso | SEV-2 | Roman; Pedro | Correo urgente | Parcial: Control de dueño conservado |
| 7 | Pago sin negocio a los 30 min | Funcional | Cualquier caso | SEV-2 | Roman | Correo urgente | Sí: Monitor de duplicados y pagos |
| 8 | Propiedad «Admisión» vacía en Magíster nuevos | Funcional | Más de 0 registros nuevos sin valor, después de la fecha de corte | SEV-3 | Pedro | Informe diario | No |
| 9 | Alumnos con clase vigente en la lista de no marketing | Funcional | Cualquier caso | SEV-1 | Roman; Rocío informada | Correo urgente | No. Medido a mano el 4-nov (3.366) |
| 10 | Gestión sin sellar en más de 48 h | Ausencia de datos | Sin sello nuevo en 48 h | SEV-2 | Roman | Correo diario | No |
| 11 | Tickets en «reasignando» más de 60 min | Funcional | Más de 0 casos | SEV-2 | Roman | Informe | Parcial: Vigía |
| 12 | Cambios manuales de dueño por día | Diagnóstico | Sin umbral: solo tablero | Informativa | Roman | Tablero | Parcial: Conciliador (en seco) |

**Notas de diseño:**
- **1 y 10 son de ausencia de datos.** Un monitor de ejecución dentro de n8n no sirve si n8n está caído: necesita un vigilante externo, por ejemplo un heartbeat que el propio n8n escriba y que otra ruta verifique.
- **2 depende del Vigía.** Mientras el Vigía esté apagado, la métrica 2 no tiene cobertura. Hay que reactivarlo o reemplazarlo antes de dar la métrica por cubierta.
- **3 y 4 solo existen cuando haya campaña.** Se conectan a los eventos de la plataforma de envío (rebote, queja) y frenan el envío automáticamente.
- **5** puede ser una consulta DNS diaria. Hoy el dominio no tiene ninguno de los tres registros.
- **9 es el riesgo más serio de la lista.** Se midió a mano el 4-nov y el flujo mensual sigue publicado en Cloud (ola 1b). Hay que confirmar si el contador ya corrió y si la lista sigue incluyendo alumnos. Este punto ya está como A-406.
- **12 es un tablero, no una alerta.** Solo sirve para detectar cambios masivos como los de enero (11.146) y julio (13.089).

## 3. Huecos y duplicados

**Duplicados a unificar:**
- **Vigía, Control de dueño conservado y Monitor de vigencia** avisan del mismo lead cuando pierde el dueño. Propuesta: una sola alerta por caso, con el motivo en el texto.
- **Aviso rápido y M1** pueden llegar el mismo día sobre el mismo lead. Propuesta: un solo correo por caso, con todos los motivos.
- **Monitor de duplicados y la regla de duplicados por otro correo** (propuesta, flujo despublicado) se pisan. Decidir cuál queda.

**Huecos:**
- **Vigilante del monitoreo (crítico).** Nadie vigila si los monitores corren. Propuesta: un heartbeat externo a la hora, y una alerta si pasa una hora sin latido.
- **Canal.** Hoy todo sale por correo. La migración a Slack (#uandes-alertas, tarea 17tvd0t1vyq) sigue pendiente.
- **Dueño de cada alerta.** Hoy todo cae en Roman. Hay que decidir quién recibe cada una, con Pedro y Moisés.
- **Playbook.** Ninguna alerta tiene playbook enlazado. Según la skill de observabilidad, una alerta sin playbook no está terminada. Propuesta: una línea por alerta con qué hacer.
- **Métricas de salud del funnel.** No hay tablero de lead a ticket a dueño a gestión a matrícula (ver sección 4).

## 4. Salud del proceso (diagnóstico)

Estas son para tablero, no para alerta, porque la mayoría se mide con días de retraso:

| Tramo | Medida | Trampa conocida |
|---|---|---|
| Lead a ticket | Porcentaje con ticket en 10 min | Ninguna, si se mide por registro |
| Ticket a dueño | Porcentaje con dueño | El campo de dueño de Ticket es stock, no flujo. El flujo sale del historial de `hubspot_owner_id` |
| Dueño a gestión | Porcentaje con gestión válida antes del plazo | **Pedido de Rocío sin estadísticas de cumplimiento del SLA por negocio.** Antes de mostrarlo, pedir autorización escrita |
| Gestión a matrícula | Conversión por cohorte | Cohortes con menos de 90 días no sirven para conversión. Matrícula = etapa ganada (hs_is_closed_won), no texto |
| Matrícula | Conteo por semana | Negocios duplicados por ventas registradas dos veces (582 sobrantes). No se limpian; cualquier conteo los incluye |

**Horario hábil por régimen:** Chile 9:00 a 18:30 (lunes a jueves) y 9:00 a 16:00 (viernes). Perú y Ecuador, turno B: 12:00 a 20:30 (lunes a jueves), 10:00 a 16:00 (viernes) y 10:00 a 15:00 (sábado). Cualquier tiempo de respuesta debe medirse con el reloj del régimen de cada área. Los feriados de Chile no están en la base: no los cuento hasta tener la lista.

**Definiciones que cambian el número:** gestión válida (la de dec-017 y las sumas de Roman, no la presentada al cliente, C-20) y matrícula (etapa ganada).

## 5. Qué sigue

1. **Confirmar en n8n** qué monitores están publicados hoy (ver la columna «Estado a verificar»).
2. **Reactivar el Vigía** o reemplazarlo, porque es la única cobertura de los leads sin dueño (A-363).
3. **Construir el vigilante externo** (heartbeat) antes que cualquier alerta nueva.
4. **Agregar las métricas 1, 2, 5 y 9.**
5. **Unificar los avisos duplicados** de la sección 3.
6. **Las métricas 3 y 4** esperan a la campaña de Rocío.
7. **Las métricas 6 a 8, 10, 11 y 12** después, con su playbook.

**Fuera de este documento:** no se propone ningún reporte de cumplimiento del SLA por negocio sin autorización de Roman.
