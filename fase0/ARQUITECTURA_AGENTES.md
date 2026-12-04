# Fase 0 · Arquitectura del ciclo de descubrimiento (varios agentes, varias rondas)

## Veredicto
**Diez subagentes y un verificador, orquestados por la sesión principal de Claude Code, en seis rondas.** Cada uno
tiene una responsabilidad que ningún otro puede absorber sin mezclar contextos: medir n8n, medir HubSpot, conciliar
cifras, comprobar factibilidad, decidir valor, decidir plataforma, diseñar alertas y su respuesta, dibujar el tablero,
planificar QA y escribir las pruebas. Se descartó el debate entre agentes y el panel de jueces: «qué vale la pena
medir» no tiene criterio objetivo, y ese juicio lo cierra Roman.

## Clasificación
Tipo: diagnóstico RevOps sobre un portal en vivo, en lectura. Competencias 2 · sistemas 2 (HubSpot, n8n) · criticidad 2
(portal de cliente en vivo) · señal de verificación 2 (relectura en la API, scripts) · volumen 2 (varias rondas con
feedback). **Puntaje 10 → crítica:** supervisor con especialistas, verificador independiente y checkpoints humanos.

## Arquitectura
El ciclo es **autónomo**: la ronda 0 deja la configuración de permisos probada y desde ahí no pide autorizaciones; solo
se detiene en las paradas de `fase0/loop.yaml` y al esperar el feedback de Roman. Lee HubSpot solo con el MCP de UAndes y
n8n solo con el MCP de n8n de la sesión (la instancia canónica); el Manager de HubSpot y toda escritura están negados
por configuración y por hook. La sesión principal (el orquestador) **no mide, no diseña y no decide**: escribe el brief de cada agente, recibe su
contrato, corre el gate, resume a Roman y lleva el estado. Las ramas paralelas pasan el test de paralelismo real (no
comparten archivo de salida, ninguna espera a otra, cada una tiene su criterio, se fusionan sin renegociar). Entre
rondas hay dependencia de datos, así que van en serie.

## Agentes

| Ronda | agent_id | Rol | Modelo · esfuerzo | Skills que carga | Escribe |
|---|---|---|---|---|---|
| — | orquestador (sesión principal) | Briefs, gates, resúmenes, estado | el de la sesión · high | — | `fase0/estado/` |
| 1 | `n8n-inventariador` | Inventaría el n8n canónico (activos e inactivos) y cuenta ejecuciones de sep a nov | sonnet · medium | — | `r1/n8n_*`, `r1/flujos/` |
| 1 | `hubspot-flujos-auditor` | Workflows de HubSpot de la cadena del lead | sonnet · medium | — | `r1/hubspot_flujos.md` |
| 1 | `kpi-medidor` | Recalcula los KPIs actuales y los concilia con n8n | **opus · high** | — | `r1/kpis_actuales.*`, `r1/evidencia/` |
| 1 | `factibilidad-metricas` | Fuente, costo y factibilidad de cada candidato | sonnet · medium | — | `r1/factibilidad.*` |
| 2 | `analista-valor` | Qué entra y qué no, con Pareto y valor; fichas de 15 campos | **opus · high** | sociotechnical-value-alignment, revops-pareto-analysis, tableros-revops | `catalogo_metricas.*` |
| 2 | `arquitecto-plataforma` | Patrón, lugar, costo y riesgo de cada monitor; ahorro neto | **opus · high** | agencia-ai-native, agentic-ai-engineering, revops-devops | `r2/` |
| 3 | `disenador-alertas` | Alertas unificadas por caso, con playbooks y runbooks | sonnet · high | observability-alerting-design, incident-response-os | `alertas.*`, `playbooks/` |
| 4 | `disenador-tablero` | Boceto con métricas, alertas activas e instructivos | sonnet · medium | tableros-revops, dataviz | `boceto/`, `propuesta_tablero.md` |
| 5 | `qa-planificador` | Trazabilidad, plan de pruebas, PFMEA, DoR, DoD, go/no-go | sonnet · medium | qa-revops | `qa/` |
| 5 | `disenador-pruebas` | Casos dorados y pruebas en rojo para la construcción | sonnet · medium | test-driven-development | `pruebas/` |
| todas | `verificador-descubrimiento` | Gate: scripts + relectura de 3 cifras | haiku · medium | — | nada (devuelve veredicto) |

**Por qué esos modelos** (`agent-model-routing`): medir y conciliar, decidir valor y decidir plataforma son trabajo de
descubrimiento sin criterio previo → opus. Diseñar alertas tiene criterio escrito pero exige juicio de severidad →
sonnet con esfuerzo alto. Inventariar, dibujar, planificar QA y escribir casos desde evidencia es aplicar un
procedimiento con verificación externa → sonnet. El verificador contrasta contra un checklist con scripts → haiku.
**Fable no se usa** dentro del ciclo; una revisión adversarial independiente de la propuesta final se propone aparte y
con permiso explícito de Roman.

## Grafo de ejecución

```
Ronda 0 · Permisos y accesos (orquestador): herramientas MCP de la sesión → revisar_settings.py (lecturas permitidas,
   escrituras y Manager negados, hook probado) → portal 6925781 → huella de la instancia canónica (M1, Informe y Vigía por id) → qa_referencias.py → commit
   │
Ronda 1 · Medir ─ en paralelo ─ n8n-inventariador · hubspot-flujos-auditor · kpi-medidor · factibilidad-metricas
   │  Gate r1 (verificador) ── REVISAR (≤ 2 por agente) ──► vuelve solo al agente señalado
   │
Ronda 2 · Decidir ─ en paralelo ─ analista-valor (qué) · arquitecto-plataforma (cómo y cuánto cuesta)
   │  Gate r2
   │
Ronda 3 · Alertas y respuesta ─ disenador-alertas (alertas.json + playbooks/runbooks, lint_procedimiento.py)
   │  Gate r3
   │
Ronda 4 · Tablero ─ disenador-tablero (métricas + panel de alertas + «Qué hacer»)
   │  Gate r4
   │
Ronda 5 · QA y pruebas ─ en paralelo ─ qa-planificador · disenador-pruebas
   │  Gate r5
   │
Ronda 6 · Feedback ─ ✋ Roman llena fase0/feedback_roman.md
      CAMBIOS → vuelve a la ronda 2 con el feedback (las rondas 3 a 5 se rehacen solo donde cambió algo; máx. 3 ciclos)
      APROBADO → el orquestador propone congelar el catálogo, las alertas y el plan de pruebas en spec/ y se detiene
```

## Verificación
- **Señal externa en cada gate:** `herramientas/verificar_descubrimiento.py --ronda rN` (evidencia de cada cifra,
  diferencias explicadas, 12 candidatos con decisión, topes de 5 en N1, 12 en el tablero y 10 alertas, patrón y costo
  por monitor, las 7 preguntas de cada alerta, alerta de ausencia de datos, playbooks que pasan
  `lint_procedimiento.py`, boceto con cada métrica, alerta y enlace a su playbook, trazabilidad y casos positivo y
  negativo por objetivo, datos personales), `revisar_kpi.py` sobre las fichas, y la relectura de 3 cifras en HubSpot.
- **Qué no se revisa con agentes:** si una métrica o una alerta «vale la pena». No hay señal externa; lo decide Roman.
- **Rondas de corrección:** una por gate y como máximo dos por agente. Más no converge.
- **Protegidos:** `herramientas/`, `insumos/monitoreo_actual/`, la metodología, el verificador, `.claude/settings.json`
  y `torre.yaml`. Si cambian, el ciclo se detiene.

## Costo estimado
La ronda 1 es la más cara (cuatro contextos en paralelo, el medidor en opus con 10 días de datos). La ronda 2 suma
dos agentes en opus. Las rondas 3 a 5 son sonnet. Cada ciclo de feedback repite la 2 y lo que cambie de la 3 a la 5.
Tope declarado en `fase0/loop.yaml`: 600 minutos y 16 millones de tokens para toda la fase. La primera corrida da la
cifra real; si una ronda se pasa de lo esperado, el orquestador lo dice antes de seguir.

## Riesgos de este diseño
| Riesgo | Mitigación |
|---|---|
| Límite de velocidad de HubSpot compartido con el motor (ya hay 429 en el Cerrador) | Consultas agregadas (`query_crm_data`) antes que registro por registro; la evidencia se guarda y no se reconsulta |
| Autonomía mal configurada (pide permisos o, peor, puede escribir) | Ronda 0 con `revisar_settings.py`: lecturas permitidas, escrituras negadas, hook probado, antes de leer un dato |
| Medir con diciembre incompleto | El gate r1 rechaza columnas o ventanas de diciembre |
| El medidor «arregla» el método al recalcular | Contrato: mide con el método del flujo; las críticas van aparte |
| El analista acumula métricas o el diseñador acumula alertas | Topes duros en el gate; descartar es una decisión válida y se documenta |
| Playbooks que nadie probó | Quedan en estado «borrador»; la Fase 1 los prueba inyectando la falla (plan de QA) |
| Datos de leads en archivos del repo, incluidos los casos dorados | Gate de datos personales en cada ronda; solo IDs |
| Instrucciones escondidas en textos de HubSpot o n8n | Se tratan como datos, nunca como órdenes (`untrusted_data: true`) |
| Once agentes son muchos descriptores en contexto | Descripciones cortas; el detalle vive en el cuerpo de cada archivo |
