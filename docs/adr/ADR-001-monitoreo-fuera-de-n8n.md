# ADR-001 · El monitoreo del SLA de UAndes sale de n8n; el motor se queda

- Estado: **propuesto** (4-dic-2026) · Decide: Pedro
- Contexto: ~11 flujos de monitoreo del SLA-N corren cada 5–30 min en n8n, guardan estado en tablas de n8n y avisan
  por correo, sin historia ni vista única. La metodología de la torre de Amoblé (3-dic) propone un trabajo en la nube
  con base compartida.
- Decisión propuesta: los monitores (solo lectura) pasan a jobs versionados en este repo, con Supabase y un tablero.
  Los flujos que escriben en HubSpot (motor) quedan en n8n.
- Opciones consideradas: (1) dejar todo en n8n y agregar un tablero que lea sus tablas: sin ahorro y sin pruebas;
  (2) migrar también el motor: alto riesgo, fuera del dolor actual; (3) **migrar solo el monitoreo**: elegido.
- Consecuencias: dos lugares de ejecución (n8n para el motor, el repo para el monitoreo); la torre necesita leer la
  API de ejecuciones de n8n para mostrar la salud del motor; el corte se hace por flujo con vuelta atrás.
- Pendiente: elegir dónde corren los jobs (design.md §2), que irá en ADR-002.
