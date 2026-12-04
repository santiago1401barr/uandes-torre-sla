# Torre de control para clientes HubSpot · metodología replicable

Borrador de Santi, 3-dic-2026. Sale de lo que aprendimos con la torre de Amoblé (portal 8305932, salida a producción
del 18-nov). Para usarla con otro cliente, se llena la ficha del cliente (sección 4) y se reutiliza el resto.
Lo que se propone como infraestructura nueva (sección 6) es una propuesta: lo decide Pedro.

## 1. Qué es y para qué sirve

Una torre de control responde dos preguntas durante el hypercare, cada día y con evidencia:

1. **¿El cliente de verdad usa HubSpot?** Si las personas crean, toman y mueven sus casos o negocios, o si trabajan
   por fuera.
2. **¿Lo que construimos funciona?** Si las integraciones, los flujos y los datos clave hacen lo que deben.

No es un informe de gestión. Su salida es **una lista corta de cosas para hacer hoy**, cada una con su dueño, y una
alerta solo cuando algo cambia.

## 2. Lo que se replica tal cual (funcionó en Amoblé)

| # | Práctica | Por qué |
|---|---|---|
| 1 | **Solo lectura, y verificar el portal en cada corrida.** Antes de leer se comprueba que el `portalId` es el del cliente | En el entorno hay varios portales conectados; leer el equivocado da cifras falsas sin error |
| 2 | **Secciones con semáforo** (uso, tipificación, flujos, entre áreas, integración, encuesta, migración) y un titular con la conclusión | Se lee en 10 segundos y dice qué mirar primero |
| 3 | **Una alerta suena una sola vez.** Un archivo de estado guarda cada rojo abierto y desde cuándo; se cierra solo cuando deja de salir | Evita la fatiga: el equipo deja de leer avisos repetidos |
| 4 | **Del número a los IDs.** Cada rojo baja a la lista de casos con su dueño («40 casos quietos: estos, de estas personas») | Un número no se puede trabajar; una lista sí |
| 5 | **Medir los flujos por sus efectos.** La API no informa inscripciones ni errores de los flujos: se mide el historial de propiedades con fuente de flujo, las tareas y notas creadas y las repetidas | Es lo único que la API deja ver; los errores quedan «por verificar en pantalla» |
| 6 | **Alertar por el resultado en el sistema de origen, no por el latido de un script.** En Amoblé: «ventas sin pedido hace más de 30 min, medido en HubSpot» | El aviso por latido del Mac sonó en falso dos veces (2 y 3-dic) con el puente sano |
| 7 | **Excluir del denominador** lo que no es uso real: casos de prueba (con su marca), usuarios de 5minutos, de solo lectura y con invitación pendiente | Si no, la adopción se ve mejor o peor de lo que es |
| 8 | **Línea base de antes de la partida**, leída una vez y guardada | Sin base, «19 casos hoy» no dice si es mucho o poco |
| 9 | **Dos vistas:** interna (con personas e IDs) y para el cliente (solo conteos por área, sin personas) | La del cliente se publica solo con OK; la interna nunca sale |
| 10 | **Registro de decisiones** con tres campos: Hecho · Supuse · Para revertir | Cada umbral es una hipótesis; así se puede cambiar sin adivinar por qué estaba |

## 3. Lo que no se replica (errores de Amoblé)

| Error | Qué pasó | Cómo se hace en la próxima |
|---|---|---|
| **Todo vive en un computador** | La torre corre en el Mac de Pedro y guarda JSON locales en `informes/torre/`, fuera del repositorio. El tablero se actualiza solo si ese Mac sube el archivo | El proceso corre en la nube y guarda en una base compartida (sección 6) |
| **Sin historia ni datos crudos** | Solo hay cortes diarios en una carpeta local. No se puede recalcular un día pasado con una definición corregida | Se guarda el dato crudo de cada corrida y se recalcula desde ahí |
| **Dos máquinas, dos verdades** | La torre de Santi y la de Pedro cuentan «activos en 7 días» con cortes distintos | Una sola base; todas las vistas leen de ella |
| **Una métrica definida dos veces** | Dos scripts contaban «movió una etapa» con fuentes distintas. Uno ignoraba la bandeja de Help Desk: Manuel Colorado salía con 0 cambios en vez de 25 | Cada métrica en **un** módulo versionado, con prueba (sección 5) |
| **Rutas escritas a mano** | `/Users/piterock/...` en el código; en Windows hizo falta un adaptador para `fcntl` | Rutas y credenciales por configuración; código que corre igual en cualquier sistema |
| **Sin registro de corridas** | No hay forma de saber si la torre corrió, cuánto tardó o si falló a medias | Una fila por corrida: inicio, fin, filas leídas, errores, estado |
| **El tablero no dice si está viejo** | Si el Mac se cuelga, el tablero muestra datos de ayer sin avisar | La página muestra «actualizado a las …» y se pone en gris pasadas 2 corridas |

## 4. La ficha del cliente (lo único que cambia entre clientes)

Un archivo `torre.yaml` por cliente. Sin esta ficha completa no se enciende la torre.

```yaml
cliente: <slug>
portal_id: <id>                     # se verifica en cada corrida
zona_horaria: America/Santiago
objeto_principal: tickets           # tickets | deals | objeto personalizado
embudos_nuevos: [<id>, ...]         # los que construimos; los antiguos se miden aparte (migración)
primera_etapa: {<embudo>: <etapa>}  # para «sin moverse»
marca_de_prueba: es_caso_de_prueba  # propiedad que excluye registros de práctica
usuarios_excluidos: [<ids de 5minutos>]
areas:                              # equipo de HubSpot → área → jefatura que recibe su lista
  - {equipo: <id>, area: <nombre>, jefatura: <usuario>, dato_clave: <propiedad>}
integraciones:                      # cada una con su medida en el sistema de origen
  - {nombre: puente de pedidos, rojo_si: "venta sin pedido > 30 min"}
umbrales:                           # hipótesis hasta calibrar con el cliente; no son SLA
  sin_moverse_horas_habiles: 8
  sin_duenio_rojo: 25
  activos_rojo_por_100: 15
avisos: {interno: <canal o persona>, cliente: null}   # al cliente, solo con OK de Pedro
```

## 5. Las métricas base (una definición, en código, con prueba)

| Métrica | Definición | Fuente en la API |
|---|---|---|
| Persona activa | Creó, movió de etapa o tomó un registro de los embudos nuevos en el período. Cuenta si lo hizo desde la ficha (`CRM_UI`), la bandeja (`CONVERSATIONS`, `HELP_DESK`) o el celular (`MOBILE_*`), con `updatedByUserId` | `propertiesWithHistory` de `hs_pipeline_stage` y del dueño |
| Activos en 7 días | Personas activas en cualquiera de los últimos 7 días, sobre la base de la ficha | Cortes diarios guardados |
| Uso por área | Cada área con registros tiene al menos una persona activa en la semana | Persona activa + equipo |
| Sin dueño | Abiertos, sin propietario, sin marca de prueba | `search` |
| Quieto | En la primera etapa más de N horas hábiles | `search` + calendario hábil del país |
| Cliente esperando | El último mensaje de la conversación es del cliente | Conversaciones / correos asociados |
| Rastro | Por registro quieto: sin rastro / trabaja pero no mueve la etapa / responde pero no mueve | Actividades e historial |
| Tipificación | Registros nuevos con su clasificación llena, de cada 100 | `search` |
| Dato clave por área | Registros nuevos con la propiedad que más necesita cada área | `search` |
| Flujos | Registros tocados hoy por un flujo, tareas y notas creadas, repetidas (mismo registro, flujo y texto) | Historial con fuente de flujo |
| Integración | La medida de resultado de cada integración, en el sistema de origen | Según la ficha |

**Lo que un login no mide:** inicios de sesión y licencias asignadas no son uso. En Professional el registro de
auditoría solo trae inicios de sesión; la actividad sale del historial de propiedades.

## 6. Arquitectura propuesta (para decidir)

```
HubSpot del cliente (API, app privada de solo lectura)
   │ cada hora en horario hábil · verifica portal_id
   ▼
Trabajo programado en la nube (Cloud Run Job o n8n)        ← no un computador personal
   │ 1. extrae (search + batch read con historial)
   │ 2. guarda crudo   → tabla corrida_crudo (JSON, 30 días)
   │ 3. calcula        → con el módulo único de métricas
   │ 4. guarda         → cortes, eventos de actividad, alertas
   │ 5. registra       → una fila en corridas
   ▼
Supabase (un esquema por cliente, o columna cliente en cada tabla)
   ├─ corridas            (inicio, fin, filas, errores, estado)
   ├─ eventos_actividad   (usuario, cuándo, fuente, objeto, id) — sin datos del cliente final
   ├─ cortes_diarios      (métrica, valor, fecha)
   └─ alertas             (regla, abierta_desde, cerrada_en, avisada)
   ▼
Tablero (lee la base; muestra «actualizado a las …»)  ·  Slack (solo rojos nuevos)
```

Reglas de integración que van sí o sí:
- **Credenciales** en el gestor de secretos del entorno, nunca en el código ni en el chat. Una app privada por cliente,
  con permisos de **solo lectura**.
- **Límites de la API:** lecturas en lote (`batch/read` de a 100), paginación por cursor y reintento con espera
  creciente ante 429 y 5xx, respetando `Retry-After`. Las búsquedas son lo más limitado: se agrupan.
- **Idempotencia:** recorrer el mismo día dos veces deja los mismos cortes (se escribe por clave
  `cliente + fecha + métrica`).
- **Privacidad:** a la base van IDs de registros y usuarios del cliente; nunca nombres, RUT, teléfonos ni correos de
  sus clientes finales.
- **Sin escritura:** la torre nunca escribe en el portal. Lo que propone lo hace una persona.

Alternativa más simple, si no se aprueba la base: tablero nativo de HubSpot con envío por correo (el plan sin Mac de
Amoblé). Es más barato y queda en el portal del cliente, pero no tiene historia propia ni alertas una sola vez.

## 7. Cómo se enciende con un cliente nuevo

| Cuándo | Qué | Listo cuando |
|---|---|---|
| 5 días antes de la partida | Llenar la ficha; crear la app privada de solo lectura; leer la línea base | La corrida de ensayo verifica el portal y da cifras de la base |
| Día de la partida | Encender cada hora; avisos solo a 5minutos | Primer rojo llega una vez y se cierra solo |
| Semana 1 | Revisar cada umbral contra lo que se ve en pantalla (muestrear 3 registros por rojo) | Cada métrica tiene al menos una verificación manual anotada |
| Semana 2 | Lista por jefatura (vista guardada en HubSpot o correo) | Cada jefatura sabe dónde ver los registros quietos de su gente |
| Salida del hypercare | Criterios de salida: integración sana N días hábiles, uso por área, SLA acordado, traspaso | Acta firmada; la torre baja a una corrida diaria o se apaga |

## 8. Antes de encender

- [ ] ¿La ficha está completa y el portal se verifica en cada corrida?
- [ ] ¿Cada métrica tiene una sola definición, con prueba, y cuenta todas las fuentes de una persona?
- [ ] ¿Las alertas miden resultados en el sistema de origen, no latidos de scripts?
- [ ] ¿Cada rojo baja a una lista de IDs con dueño?
- [ ] ¿Corre fuera de un computador personal y deja registro de cada corrida?
- [ ] ¿El tablero dice a qué hora se actualizó?
- [ ] ¿La base no guarda datos personales de los clientes finales?
- [ ] ¿La versión para el cliente no tiene personas, y se publica solo con OK de Pedro?
- [ ] ¿Los umbrales están marcados como hipótesis hasta acordar un SLA con el cliente?

## Fuentes

- `amoble-cierre/docs/torre/README.md` (diseño, fuentes, decisiones y semáforos de la torre de Amoblé)
- `amoble-cierre/docs/sin_mac/README.md` (inventario de lo que corría en el Mac y su reemplazo)
- `amoble-cierre/tools/torre_control.py` y `Downloads/Amoble/tools/adopcion_santi.py` (corrección del 2-dic: fuentes
  de persona)
- Incidentes de las alertas falsas del puente (2 y 3-dic) y de las 31 tareas huérfanas por una importación borrada
  (3-dic)
