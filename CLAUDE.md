# CLAUDE.md · uandes-torre-sla

## Qué es
Torre de control del SLA por negocio de UAndes (HubSpot 6925781). Reemplaza el **monitoreo** que hoy vive en n8n
(M1, Informe SLA, Vigía, monitores de «Para revisar») por jobs de este repo que leen HubSpot, guardan en una base,
avisan una sola vez y publican un tablero con alertas e instructivos. El **motor** SLA-N sigue en n8n y no se toca.

## Dos fases, en este orden
1. **Fase 0 · Descubrimiento** (`fase0/`): seis rondas con once subagentes, **autónomas**. Configuran los permisos,
   miden n8n y HubSpot, validan los KPIs actuales, deciden qué métricas y alertas valen la pena y cómo correrían,
   escriben los playbooks, dibujan el tablero y dejan el plan de pruebas y los casos dorados. Se arranca con
   `fase0/PROMPT_INICIAL.md` y solo se detiene en una parada de `fase0/loop.yaml` o al esperar el feedback de Roman.
2. **Fase 1 · Construcción** (`spec/tasks.md`, T1 en adelante): solo después del APROBADO de Roman en
   `fase0/feedback_roman.md` y del OK de Pedro a la arquitectura (`spec/requirements.md` §6).

## Fuentes y accesos de la Fase 0
- **HubSpot:** solo el MCP de UAndes de la sesión (`mcp__Hubspot_Uandes__*`). Ningún otro conector de HubSpot.
- **n8n:** solo el MCP de n8n de la sesión (`mcp__n8n__*`), que debe apuntar a `cincominutos.app.n8n.cloud`, la **canónica**: se inventaría completa,
  con flujos activos e inactivos. No se usan claves ni APIs de otra instancia.
- **Prohibido** el Manager de HubSpot de 5minutos y cualquier herramienta que escriba, ejecute o publique: lo niegan
  `.claude/settings.json` y el hook `.claude/hooks/solo_lectura.py`.
- Variable de entorno opcional: `HUBSPOT_TOKEN_LECTURA` (app privada de solo lectura), solo para lo que el MCP no
  cubre (lista de workflows). Sin ella el ciclo funciona igual.
- **Períodos:** el ahorro se mide con ejecuciones de **septiembre a noviembre**; los KPIs se validan con 10 días hábiles
  **de noviembre o antes**. Diciembre no entra en ninguna medición.

## Fuente de verdad
`spec/requirements.md` → qué y por qué · `spec/design.md` → cómo · `spec/tasks.md` → orden de trabajo ·
`fase0/ARQUITECTURA_AGENTES.md` → rondas y agentes · `torre.yaml` → todo valor propio de UAndes (nunca un ID del
portal escrito en el código) · `insumos/` → flujos, tablas, configuración, correos actuales, mapeo de Roman.
Si el código y la spec difieren, se para y se reporta; si la realidad cambió, se actualiza la spec en el mismo PR.

## Reparto de modelos
- El modelo y el esfuerzo de cada subagente están en su archivo de `.claude/agents/`; no se cambian en la llamada.
- Medir y conciliar cifras, decidir valor y decidir plataforma: opus. Diseñar alertas: sonnet con esfuerzo alto.
  Inventariar, auditar, dibujar, planificar QA, escribir pruebas: sonnet. Verificar con scripts: haiku.
- Subir de modelo porque «es para un cliente» no corrige nada: lo corrige un gate. Fable no se usa sin permiso.

## Reglas que no se rompen
- **Solo lectura** sobre HubSpot y n8n, en las dos fases.
- **Portal correcto**: se verifica 6925781 antes de leer. Otro portal → abortar.
- **Sin datos personales** de leads ni alumnos en archivos, base, casos de prueba ni logs: solo IDs.
- **Secretos** solo en variables de entorno. Nunca leer `.env`, ni pegarlos en el chat o en commits.
- **Protegidos**: `herramientas/`, `insumos/monitoreo_actual/`, la metodología, `torre.yaml`, `.claude/settings.json`,
  `.claude/hooks/`, el verificador y `fase0/feedback_roman.md` no los edita ningún agente.
- **Pisos declarados**: si una consulta llega a su tope y no se pagina, la cifra es un piso y se dice.
- **Pocas métricas y alertas**: máximo 5 en el primer nivel, 12 en el tablero y 10 alertas.
- Ninguna estadística de cumplimiento del SLA por persona en vistas para UAndes sin autorización escrita.
- No despublicar ni tocar flujos de n8n desde Claude Code: el corte lo hace una persona (T15).

## Cuándo parar
- La revisión de permisos de la ronda 0 no pasa, o falta el MCP de HubSpot UAndes o el de n8n.
- El mismo bloqueante del verificador dos veces seguidas.
- Una cifra difiere de n8n más del 5 % dos días seguidos sin causa encontrada.
- Cambió un archivo protegido, o se superan los topes de `fase0/loop.yaml`.
- Cualquier situación que no calce con lo escrito: parar y reportar, no improvisar.

## Comandos
- `python3 herramientas/revisar_settings.py fase0/estado/herramientas_sesion.txt [--generar-local]`
- `python3 herramientas/qa_referencias.py .`
- `python3 herramientas/verificar_descubrimiento.py descubrimiento/ --ronda r1|r2|r3|r4|r5`
- `python3 herramientas/revisar_kpi.py fichas.json` · `python3 herramientas/lint_procedimiento.py descubrimiento/playbooks/*.md`
- Fase 1 (se completan en T1): `npm test` · `npm run lint` · `npm run typecheck`
