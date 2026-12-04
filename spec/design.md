# Diseño · Torre de control del SLA por negocio de UAndes

Estado: **propuesta**. Se redacta con `requirements.md` para que Pedro apruebe ambos juntos; las decisiones marcadas
**[DECIDE PEDRO]** tienen recomendación pero no están cerradas.

## 1. Vista general

```
HubSpot 6925781 (app privada, solo lectura)        n8n (API, solo lectura; instancia a decidir)
        │  search + batch/read con historial                │  ejecuciones del motor
        ▼                                                   ▼
┌──────────────────────── Jobs del repo (TypeScript) ────────────────────────┐
│ m1 (15 min) · vigia (5 min jornada / 30 fuera) · conciliacion (hora)       │
│ para-revisar (30 min) · informe (13:00 y 21:00 Chile) · motor (15 min)     │
│ 1 verifica portal → 2 extrae → 3 guarda crudo → 4 calcula (src/reglas)     │
│ 5 escribe resultados por clave → 6 abre/cierra alertas → 7 registra corrida│
└────────────────────────────────────────────────────────────────────────────┘
        │                                   │
        ▼                                   ▼
Supabase · esquema uandes             Correo (avisos una sola vez, informe)
   corridas · crudo · m1_resultados · ciclos · pendientes · alertas · cortes_diarios · motor_ejecuciones
        │
        ▼
Tablero (web del mismo repo) · lee la base · «actualizado a las …» · se refresca con Realtime
```

El repo es la única fuente: código de los jobs, pruebas, migraciones de la base, ficha del cliente, tablero, CI y
despliegue. Claude Code trabaja sobre él.

## 2. Dónde corren los jobs [DECIDE PEDRO]

| Opción | A favor | En contra |
|---|---|---|
| **A · Cloud Run Jobs + Cloud Scheduler**, desplegados por GitHub Actions (recomendada) | Cron exacto (1 min de resolución), sin dependencia de la carga de GitHub, secretos en Secret Manager, el tablero puede vivir en Cloud Run con login Google | Hay que tener un proyecto GCP con facturación |
| B · GitHub Actions `schedule` | Cero infraestructura | Mínimo 5 min, atrasos y descartes en carga alta, minutos de Actions de repos privados se cobran sobre la cuota del plan, y los cron se desactivan tras 60 días sin actividad en el repo |
| C · Supabase `pg_cron` + Edge Functions | Todo en un proveedor | Edge Functions en Deno: la lógica JS se porta, pero el runtime y los límites de tiempo son más estrechos para corridas largas (Informe) |

Recomendación: **A** para los jobs y el tablero; GitHub Actions solo para CI y despliegue. Con B, al menos el Vigía
cada 5 min quedaría poco confiable, y es el aviso más sensible al tiempo.

## 3. Estructura del repo

```
uandes-torre-sla/
├─ CLAUDE.md                 instrucciones para Claude Code (< 100 líneas)
├─ torre.yaml                ficha del cliente (lo único que cambia entre clientes)
├─ spec/                     requirements, design, tasks, resumen ejecutivo (spec viva)
├─ insumos/                  flujos n8n exportados, tablas, configuración, correos actuales, metodología
├─ src/
│  ├─ fuentes/hubspot.ts     cliente solo lectura: lista permitida, paginación, 429/Retry-After, lotes de 100
│  ├─ fuentes/n8n.ts         cliente solo lectura de ejecuciones
│  ├─ reglas/m1.ts           evaluar() portado de M1 (lógica pura, sin I/O)
│  ├─ reglas/informe.ts      SLA del día, rotación, evidencia de gestión
│  ├─ reglas/vigia.ts        S1–S8 y conciliación
│  ├─ reglas/para_revisar/   un módulo por tipo de pendiente
│  ├─ calendario.ts          horas hábiles Chile (el mismo calendario que el motor)
│  ├─ alertas.ts             abrir / mantener / cerrar; aviso una sola vez
│  ├─ correo/                plantillas HTML de M1, informe, urgentes
│  ├─ base/                  acceso a Supabase (upsert por clave)
│  └─ jobs/                  m1.ts, vigia.ts, conciliacion.ts, para_revisar.ts, informe.ts, motor.ts
├─ supabase/migrations/      esquema uandes, RLS, vistas del tablero
├─ web/                      tablero
├─ test/
│  ├─ fixtures/              respuestas reales anonimizadas y filas de las tablas de n8n
│  └─ paridad/               comparación repo vs n8n por regla
├─ docs/adr/  docs/playbooks/
└─ .github/workflows/        ci.yml, deploy.yml (y informe.yml si se elige B)
```

## 4. Modelo de datos (Supabase, esquema `uandes`)

| Tabla | Clave | Columnas principales | Reemplaza |
|---|---|---|---|
| `corridas` | `id` | `job, inicio, fin, estado, filas_leidas, llamadas, llamadas_fallidas, piso_declarado, commit, detalle` | registro inexistente hoy; estados de informe |
| `corrida_crudo` | `corrida_id, fuente, pagina` | `respuesta jsonb` (sin propiedades personales; retención 30 días) | — |
| `m1_resultados` | `contact_id, conversion` | igual a la tabla n8n + `corrida_id` | `SLA-N M1 asignación resultados` |
| `ciclos` | `ticket_id, seq` | `negocio_id, area, dueno, inicio, vence, estampado, gestion_dueno, gestion_otro, rotacion, certeza` | cálculo del Informe |
| `pendientes` | `clave` | `origen, area, registro_url, que_pasa, que_hacer, gravedad, creado, informado` | `SLA-N pendientes para informe` |
| `alertas` | `regla, clave_caso` | `severidad, abierta_desde, ultima_vez_vista, cerrada_en, avisada_en, dueno, playbook` | `vigía`, `avisos rápidos`, `aviso único` |
| `cortes_diarios` | `fecha, metrica, area` | `valor, n, version_definicion` | — |
| `eventos_asignacion` | `ticket_id, cuando` | `tipo, dueno, equipo, disponibilidad, clasificacion` | bitácora del revisor de descanso (parte de medición) |
| `motor_ejecuciones` | `flujo_id, ejecucion_id` | `estado, inicio, duracion_ms, error_resumen` | — |

Escritura siempre por `upsert` en la clave (R1.6). RLS: los jobs escriben con una clave de servicio; el tablero lee
con el rol del usuario autenticado. Nada de nombre, correo, teléfono ni RUT de leads (R7.3).

## 5. Port de la lógica

- La lógica de cada nodo Code se copia a `src/reglas/` como función pura, con la entrada que hoy recibe del nodo
  anterior. Lo que es «pegamento n8n» (`$('nodo')`, `$getWorkflowStaticData`) se reemplaza por los jobs.
- El estado que hoy vive en `$getWorkflowStaticData` (por ejemplo `ultimo_hasta` de la ventana de M1) pasa a la base
  (`corridas`), para que la ventana continua sobreviva a reinicios.
- **Pruebas doradas:** los casos de `descubrimiento/pruebas/casos_dorados/` (ronda 5 de la Fase 0) y las filas reales
  de `SLA-N M1 asignación resultados` y de `pendientes` son
  los casos esperados; las respuestas de HubSpot de esos mismos leads, anonimizadas, son la entrada.
- Diferencias conocidas que se corrigen en el port y se anotan en el reporte de paridad: paginar donde hoy hay tope
  (R1.4).

## 6. Avisos

`alertas.ts` mantiene una fila por caso. Corrida que ve el caso: si no existe, la abre y avisa; si existe, actualiza
`ultima_vez_vista`; si un caso abierto no aparece, lo cierra. M1 urgente avisa dentro de la misma corrida. El informe
de 13:00 y 21:00 se arma desde la base, no desde una corrida propia. Correo por la API de Gmail con una cuenta de
servicio o por SMTP del dominio [DECIDE PEDRO: la cuenta remitente].

## 7. Tablero

- Página única con titular, semáforos, tablas de IDs con enlace a HubSpot y tendencia diaria.
- Lee vistas SQL (`v_tablero_*`), no tablas crudas. Se suscribe a `corridas` por Supabase Realtime y recarga los
  paneles cuando entra una corrida nueva (R4.5).
- Hospedaje: Cloud Run con IAP o inicio de sesión Google restringido a `@5minutos.io` (opción A), o página estática
  con Supabase Auth [DECIDE PEDRO].
- Muestra «actualizado a las …» y se pone en gris pasadas 2 corridas sin datos (R4.1).

## 8. Seguridad y guardas

- App privada de HubSpot nueva, solo `crm.objects.*.read`, `crm.schemas.*.read`, `automation` lectura si hace falta
  para el flujo 1891885379. El cliente rechaza métodos y rutas fuera de lista (R7.1) y lo prueba.
- En la Fase 1, una API key de n8n con permisos de lectura de ejecuciones, si n8n lo permite; si no, solo se usa el
  endpoint de ejecuciones y la guarda la aplica el cliente.
- `.claude/settings.json` niega leer `.env*` y comandos destructivos; las credenciales nunca se copian al chat.

## 9. Migración (corte por flujo)

1. **Sombra** (R5.1): todos los jobs corren sin correo, 5 días hábiles mínimo.
2. **Paridad** (R5.2): `test/paridad/` compara por regla contra las tablas de n8n y produce un reporte por día.
3. **Corte**, en este orden, un flujo por día hábil: monitores de «Para revisar» → Vigía del elector → Aviso único →
   M1 → Vigía → Informe. En cada paso: encender el aviso del job y despublicar el flujo n8n.
4. **Vuelta atrás:** republicar el flujo en n8n y poner el job en `sombra` desde la ficha. < 10 min.
5. A los 30 días sin vuelta atrás, archivar los flujos n8n.

## 10. Riesgos

| Riesgo | Mitigación |
|---|---|
| El port reproduce un error de regla del n8n actual | Se reproduce a propósito; la corrección es una decisión aparte, con su propio cambio en la spec |
| Límite de velocidad de HubSpot compartido con el motor (ya hay 429 en el Cerrador) | Lotes de 100, búsquedas agrupadas, espera por `Retry-After`, y medir llamadas por corrida; el Vigía cada 5 min es el más caro |
| Los correos de diciembre salen de otra instancia (`n8n.5minutos.io`) que la canónica del MCP | La Fase 0 lo anota; el gate decide la instancia de la Fase 1 (pregunta 8) |
| Costo de infraestructura mayor que el ahorro | R7.4: se declara antes del corte |
