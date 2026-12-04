# Resumen para aprobación · Torre de control del SLA de UAndes

**Qué se pide aprobar.** Sacar de n8n el monitoreo del SLA por negocio de UAndes (unos 11 flujos que corren cada 5 a
30 minutos y mandan correos) y pasarlo a un repositorio en GitHub, trabajado con Claude Code, que lee HubSpot, guarda
cada corrida en Supabase, avisa una sola vez por correo y publica un tablero que se actualiza solo. Es la torre de
control de Amoblé aplicada a UAndes, sin repetir sus errores: nada corre en un computador personal, se guarda la
historia y el dato crudo, y cada métrica tiene una sola definición con prueba.

**Primero se descubre, después se construye.** Antes de portar nada, un ciclo de varios agentes en Claude Code mide
los flujos de n8n y los workflows de HubSpot, comprueba si las cifras que hoy llegan por correo son ciertas, evalúa las
12 métricas que Roman propuso desde la operación diaria y propone un tablero corto (máximo 5 cifras arriba y 12 en
total), con un boceto con datos reales. Roman lo ajusta hasta aprobarlo, y solo lo aprobado se construye.

**Qué no cambia.** El motor del SLA (los flujos que deciden, asignan, juzgan y cierran) sigue en n8n. La torre solo
lee; nunca escribe en HubSpot. Las reglas son las mismas de hoy: se portan tal cual y se prueban contra los
resultados reales que n8n ya guardó. Durante al menos 5 días hábiles las dos versiones corren en paralelo; se corta
flujo por flujo solo con 99 % de coincidencia, y volver atrás es republicar el flujo en n8n.

**Qué se gana.** Menos ejecuciones y espacio de tablas en n8n (se mide antes y después), historia diaria para ver
tendencias, un lugar único para ver el estado del SLA y cifras completas: el informe del 3-dic avisó que una consulta
se cortó en 100 registros, y el port pagina.

**Tres ejemplos de lo que se verá:**
1. Hoy llega «[SLA-N] M1 · 1 lead con problema de asignación (ICOM)». Mañana llega el mismo correo una sola vez, con
   enlace al tablero, donde el caso queda abierto hasta que el lead tenga su negocio.
2. Hoy el informe dice «5 incumplieron y no rotaron». En el tablero esos 5 son una lista con su dueño y enlace a
   HubSpot, y al lado la tendencia de la semana.
3. Hoy, si un monitor deja de correr, nadie se entera. En la torre, dos ciclos sin corrida exitosa disparan un aviso
   por una ruta aparte.

**Decisiones que necesita Pedro** (detalle en `requirements.md` §6): dónde corren los jobs (recomendado Cloud Run
Jobs + Cloud Scheduler; GitHub Actions programado tiene mínimo de 5 minutos y puede atrasarse), qué proyecto de
Supabase, qué ahorro se busca en n8n, dónde vive el tablero y quién lo ejecuta.
