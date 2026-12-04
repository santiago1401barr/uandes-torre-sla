# Monitoreo actual: los correos que llegan hoy

Descripción de los tres correos que recibe Roman (y Moisés en dos de ellos), tomada de las capturas del 3-dic-2026. En
diciembre salen desde `n8n.5minutos.io`; el inventario y las mediciones de la Fase 0 se hacen en el n8n canónico (ver
`insumos/README.md`). No se versionan las capturas porque una de ellas muestra
nombres de leads; aquí van solo IDs de HubSpot.

## 1. «[SLA-N] Cerrador por lotes: N caso(s) que necesitan revisión»

- **Flujo:** [SLA-N] Cerrador · procesador por lotes (`xEg5RYTfkF5XxVEE`; en `n8n.5minutos.io`, `xMR0bmo9qy24mMrp`). Es **motor**, no monitoreo.
- **Llegó:** 3-dic 16:53 (Bogotá).
- **Contenido:** «el procesador de cierres por lotes no pudo resolver estos negocios después de varios intentos, o
  encontró la configuración inválida». Negocio 69018203991: falló una lectura de actividad en HubSpot, vuelve a la
  cola. Explica que no es grave (el juez lo resuelve al vencer) y qué hacer. Resumen JSON de la corrida 57632:
  `modoSeco:false, duracionMs:5680, avisos:2, negocios:2, llamadasHubSpot:11, llamadasFallidas:1`, falla
  `email:associations.deal: Try spacing your requests out…` (límite de velocidad de HubSpot).
- **Lo que la torre debe hacer con esto:** no reemplaza el correo; lo **muestra** en el panel «Salud del motor» con
  la tasa de llamadas fallidas por 429.

## 2. «[SLA-N] M1 · 1 lead con problema de asignación (ICOM)»

- **Flujo:** [SLA-N] M1 · Asignación de leads. **Monitoreo → migra.**
- **Llegó:** 3-dic 13:08 (Bogotá), a Roman y Moisés.
- **Contenido:** tabla con Área ICOM · «No tiene negocio del programa que pidió» (pidió «Diplomado en Gestión y
  Transformación Organizacional en Odontología», sin negocio trial abierto) · contacto 221782252665 · formulario
  «Diplomado en Gestión Organizacional en Odontología», 3/12 14:35 Chile · ticket 49534021380 · sin negocio ·
  impacto (no sale el brochure, el plazo no queda atado) · qué hacer (revisar el Asignador, crear el negocio a mano).
  Pie: criterio de vuelta atrás (cerrar el interruptor `PASAR_A_NEGOCIOS` si se repite) y enlace a la ejecución.
- **Contrato a conservar:** una fila por lead con área, qué falla, contacto, formulario y hora Chile, ticket,
  negocio, impacto y qué hacer; mismo asunto; mismas cinco causas urgentes; la regla de «2 o más graves en la misma
  vuelta → proponer cerrar el interruptor».

## 3. «N novedades · SLA por negocio · X entraron · Y incumplimientos · Z sin rotar · W en bucle»

- **Flujo:** [SLA-N] Informe SLA por negocio (remitente «Monitoreo SLA por negocio UAndes»). **Monitoreo → migra.**
- **Llegó:** 3-dic 11:00 (Bogotá) = 13:00 Chile.
- **Contenido del 3-dic:** «Asignación de formularios de hoy: 134 de 134 bien asignados». «Hoy entraron 139 leads al
  ciclo de SLA. De los 200 que vencieron hoy: 5 con incumplimiento estampado · 195 sin incumplimiento · 6 novedades».
  Bloque «Cómo se elige el plazo de cada uno» (dueño y plazo leídos del historial del ticket, reasignación medida en el
  historial de propietario, gestión = llamada, correo o WhatsApp del dueño del ciclo). Cuadro de rotación: de 5
  incumplidos, 0 rotaron bien, 0 para revisar, 0 rotaron mal, 5 incumplieron y no rotaron. Aviso **«Lectura cortada:
  casos_respeto 100/100»**. Tabla de los 5 con contacto, plazo, estampado, actividad registrada a nombre de otro y
  «qué puedo afirmar» (p. ej. «4 interacciones en el plazo, pero registradas a nombre de otro usuario»).
- **Contrato a conservar:** las cifras de entrada, vencidos, incumplidos y rotación; la explicación de método; cada
  incumplido con su evidencia y nivel de certeza; la sección «Para revisar»; el aviso de lectura cortada (que debe
  desaparecer porque el port pagina).

## Lo que estos correos no dan y el tablero sí debe dar

- Historia: no se puede ver la tendencia de una semana ni recalcular un día con una definición corregida.
- Un lugar único: cada flujo manda su correo; no hay vista de conjunto ni «actualizado a las …».
- Alerta una sola vez con cierre: hoy cada flujo deduplica a su manera (tablas `avisos vistos`, `avisos rápidos`).
- Severidad y dueño explícitos en cada aviso, y enlace a un procedimiento de respuesta.
