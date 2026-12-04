#!/usr/bin/env python3
"""Gate programático de la Fase 0 (descubrimiento). Archivo PROTEGIDO: ningún agente lo edita.

Uso:
  python3 herramientas/verificar_descubrimiento.py descubrimiento/ --ronda r1|r2|r3|r4|r5
  python3 herramientas/verificar_descubrimiento.py --self-test

Sale con 0 si pasa, 1 si hay errores. Una línea por hallazgo: ERROR bloquea, AVISO se informa.
Acumulativo por ronda:
  r1  medición: archivos, evidencia de cada cifra, diferencias con n8n explicadas, 12 candidatos del mapeo,
      ejecuciones por mes de sep a nov y ninguna ventana ni columna de diciembre.
  r2  catálogo (decisión por candidato, topes) + arquitectura de ejecución (patrón y riesgo por monitor).
  r3  alertas (las 7 preguntas, severidad, playbook existente y que pasa lint_procedimiento.py,
      una alerta de ausencia de datos) y cobertura de las métricas marcadas como alerta.
  r4  boceto: frescura, una marca por métrica y por alerta, enlace a cada playbook, sección «Qué hacer».
  r5  QA y pruebas: trazabilidad completa y casos dorados positivo y negativo por métrica y alerta.
  Siempre: datos personales en todo lo producido.
"""
import csv
import json
import pathlib
import re
import subprocess
import sys
import tempfile

RONDAS = ["r1", "r2", "r3", "r4", "r5"]
TOPE_N1, TOPE_TABLERO, TOPE_ALERTAS = 5, 12, 10
DECISIONES = {"incluir_tablero", "incluir_alerta", "incluir_ambos", "diferir", "descartar"}
CAMPOS_DECISION = ["id", "origen", "decision", "razon", "dueno", "nivel", "decision_que_cambia"]
CAMPOS_ALERTA = ["id", "metrica", "que_falla", "impacto", "a_quien_afecta", "severidad", "que_hacer", "playbook",
                 "escalar_cuando", "dueno", "canal", "clase", "umbral", "ventana", "deduplicacion", "categoria_sintoma"]
PATRONES = {"codigo_determinista", "codigo_con_paso_de_modelo", "agente_lectura", "queda_en_n8n", "retirar"}
R1_ARCHIVOS = ["r1/n8n_inventario.md", "r1/n8n_ejecuciones.csv", "r1/hubspot_flujos.md",
               "r1/kpis_actuales.json", "r1/factibilidad.json"]
PII = [
    ("correo que no es de 5minutos", re.compile(r"[A-Za-z0-9._%+-]+@(?!5minutos\.io\b)[A-Za-z0-9.-]+\.[a-z]{2,}")),
    ("teléfono", re.compile(r"\+?(56|51|593)[\s-]?9?\d[\s-]?\d{3,4}[\s-]?\d{4}")),
    ("RUT", re.compile(r"\b\d{1,2}\.\d{3}\.\d{3}-[\dkK]\b")),
]
LINT_PB = pathlib.Path(__file__).with_name("lint_procedimiento.py")


def cargar(p):
    try:
        return json.loads(p.read_text())
    except Exception as e:  # noqa: BLE001
        return e


def lista(p, clave=None):
    if not p.exists():
        return None
    d = cargar(p)
    if clave:
        d = d.get(clave) if isinstance(d, dict) else None
    return d if isinstance(d, list) else None


def revisar(base: pathlib.Path, ronda: str, lint_playbooks=True):
    E, A = [], []
    n = RONDAS.index(ronda)

    # ---------- r1 ----------
    for f in R1_ARCHIVOS:
        if not (base / f).exists():
            E.append(f"falta {f}")
    kp = lista(base / "r1/kpis_actuales.json")
    if (base / "r1/kpis_actuales.json").exists() and kp is None:
        E.append("r1/kpis_actuales.json no es una lista JSON")
    for k in kp or []:
        nom = k.get("kpi", "?")
        for c in ["id", "kpi", "valor", "n", "ventana", "fuente_consulta", "evidencia"]:
            if k.get(c) in (None, ""):
                E.append(f"kpi «{nom}»: falta {c}")
        if k.get("evidencia") and not (base / k["evidencia"]).exists():
            E.append(f"kpi «{nom}»: la evidencia {k['evidencia']} no existe")
        dif = k.get("diferencia_pct")
        if isinstance(dif, (int, float)) and abs(dif) > 1 and not k.get("explicacion"):
            E.append(f"kpi «{nom}»: difiere {dif}% de n8n sin explicación")
        if k.get("piso") is True and "piso" not in str(k.get("nota", "")).lower():
            A.append(f"kpi «{nom}»: es piso y la nota no lo dice")
    for k in kp or []:
        if "2026-12" in json.dumps(k.get("ventana", "")) or "dic" in str(k.get("ventana", "")).lower():
            E.append(f"kpi «{k.get('kpi', '?')}»: la ventana toca diciembre; se valida con noviembre o antes")
    ce = base / "r1/n8n_ejecuciones.csv"
    if ce.exists():
        cab = (ce.read_text().splitlines() or [""])[0].lower()
        for c in ["ejecuciones_sep", "ejecuciones_oct", "ejecuciones_nov"]:
            if c not in cab:
                E.append(f"r1/n8n_ejecuciones.csv: falta la columna {c}")
        if "dic" in cab or "dec" in cab:
            E.append("r1/n8n_ejecuciones.csv: tiene columnas de diciembre; el ahorro se mide con sep a nov")
    fa = lista(base / "r1/factibilidad.json")
    if (base / "r1/factibilidad.json").exists() and fa is None:
        E.append("r1/factibilidad.json no es una lista JSON")
    if fa is not None:
        ids = {str(x.get("id")) for x in fa}
        for i in range(1, 13):
            if f"mapeo-{i}" not in ids:
                E.append(f"factibilidad: falta el candidato mapeo-{i}")
        for x in fa:
            for c in ["id", "fuente", "medible_hoy", "costo_medicion"]:
                if x.get(c) in (None, ""):
                    E.append(f"factibilidad {x.get('id', '?')}: falta {c}")

    ms = []
    if n >= 1:  # ---------- r2 ----------
        ms = lista(base / "catalogo_metricas.json", "metricas")
        if ms is None:
            E.append("falta catalogo_metricas.json con {\"metricas\": [...]}")
            ms = []
        vistos = set()
        for m in ms:
            mid = str(m.get("id", "?")); vistos.add(mid)
            for c in CAMPOS_DECISION:
                if m.get(c) in (None, "") and not (c == "nivel" and m.get("decision") in ("diferir", "descartar", "incluir_alerta")):
                    E.append(f"métrica {mid}: falta {c}")
            if m.get("decision") not in DECISIONES:
                E.append(f"métrica {mid}: decisión «{m.get('decision')}» no válida")
        incl = [m for m in ms if m.get("decision") in ("incluir_tablero", "incluir_ambos")]
        if sum(m.get("nivel") == "N1" for m in incl) > TOPE_N1:
            E.append(f"más de {TOPE_N1} métricas en el primer nivel")
        if len(incl) > TOPE_TABLERO:
            E.append(f"{len(incl)} métricas en el tablero; el tope es {TOPE_TABLERO}. Priorizar, no acumular")
        for x in (fa or []) + (kp or []):
            if x.get("id") and str(x["id"]) not in vistos:
                E.append(f"el candidato {x['id']} no tiene decisión en el catálogo")
        pm = lista(base / "r2/patron_por_monitor.json")
        if pm is None:
            E.append("falta r2/patron_por_monitor.json (lista)")
        else:
            for x in pm:
                if x.get("patron") not in PATRONES:
                    E.append(f"patrón de {x.get('id', '?')}: «{x.get('patron')}» no válido")
                if x.get("escribe_en_hubspot") is True and x.get("patron") != "queda_en_n8n":
                    E.append(f"{x.get('id', '?')}: la torre no escribe en HubSpot; si escribe, queda en n8n")
                for c in ["id", "patron", "donde_corre", "costo_mensual_usd", "supuestos_costo"]:
                    if x.get(c) in (None, ""):
                        E.append(f"patrón {x.get('id', '?')}: falta {c}")
        if not (base / "r2/arquitectura_ejecucion.md").exists():
            E.append("falta r2/arquitectura_ejecucion.md")

    al = []
    if n >= 2:  # ---------- r3 ----------
        al = lista(base / "alertas.json", "alertas")
        if al is None:
            E.append("falta alertas.json con {\"alertas\": [...]}")
            al = []
        if len(al) > TOPE_ALERTAS:
            E.append(f"{len(al)} alertas; el tope es {TOPE_ALERTAS}. Unificar por caso")
        for a in al:
            aid = a.get("id", "?")
            for c in CAMPOS_ALERTA:
                if a.get(c) in (None, ""):
                    E.append(f"alerta {aid}: falta {c}")
            if a.get("severidad") not in ("SEV-1", "SEV-2", "SEV-3", "SEV-4"):
                E.append(f"alerta {aid}: severidad «{a.get('severidad')}» no válida")
            pb = base / str(a.get("playbook", ""))
            if a.get("playbook") and not pb.is_file():
                E.append(f"alerta {aid}: el playbook {a.get('playbook')} no existe")
        if al and not any(a.get("clase") == "ausencia" for a in al):
            E.append("ninguna alerta de ausencia de datos: falta el vigilante de que los monitores corren")
        con_alerta = {m.get("id") for m in ms if m.get("decision") in ("incluir_alerta", "incluir_ambos")}
        for mid in con_alerta - {a.get("metrica") for a in al}:
            E.append(f"la métrica {mid} se decidió como alerta y no tiene alerta definida")
        pbs = sorted((base / "playbooks").glob("*.md")) if (base / "playbooks").exists() else []
        if lint_playbooks and pbs and LINT_PB.exists():
            r = subprocess.run([sys.executable, str(LINT_PB), *map(str, pbs)], capture_output=True, text=True)
            if r.returncode == 1:
                E.append("playbooks/runbooks no pasan lint_procedimiento.py:\n" + r.stdout[-1500:])

    if n >= 3:  # ---------- r4 ----------
        if not (base / "propuesta_tablero.md").exists():
            E.append("falta propuesta_tablero.md")
        bp = base / "boceto/index.html"
        if not bp.exists():
            E.append("falta boceto/index.html")
        else:
            html = bp.read_text()
            if "ctualizado" not in html:
                E.append("el boceto no muestra «actualizado a las …»")
            if "Qué hacer" not in html and "Que hacer" not in html:
                E.append("el boceto no tiene la sección «Qué hacer» de las alertas")
            for m in ms:
                if m.get("decision") in ("incluir_tablero", "incluir_ambos") and f'data-metrica="{m.get("id")}"' not in html:
                    E.append(f"la métrica {m.get('id')} está incluida y no aparece en el boceto")
            for a in al:
                if f'data-alerta="{a.get("id")}"' not in html:
                    E.append(f"la alerta {a.get('id')} no aparece en el boceto")
                if a.get("playbook") and pathlib.Path(str(a["playbook"])).name not in html:
                    E.append(f"el boceto no enlaza el playbook de la alerta {a.get('id')}")

    if n >= 4:  # ---------- r5 ----------
        if not (base / "qa/plan_pruebas.md").exists():
            E.append("falta qa/plan_pruebas.md")
        tz = base / "qa/trazabilidad.csv"
        objetivos = {m.get("id") for m in ms if m.get("decision") in ("incluir_tablero", "incluir_alerta", "incluir_ambos")}
        objetivos |= {a.get("id") for a in al}
        if not tz.exists():
            E.append("falta qa/trazabilidad.csv")
        else:
            filas = list(csv.DictReader(tz.open()))
            cubiertos = {f.get("id") for f in filas if f.get("requisito") and f.get("prueba")}
            for o in sorted(objetivos - cubiertos):
                E.append(f"trazabilidad: {o} no tiene requisito y prueba")
        cd = base / "pruebas/casos_dorados"
        tipos = {}
        for p in (cd.glob("*.json") if cd.exists() else []):
            c = cargar(p)
            if isinstance(c, dict):
                tipos.setdefault(c.get("objetivo"), set()).add(c.get("tipo"))
                for k in ["objetivo", "tipo", "entrada", "esperado", "fuente"]:
                    if c.get(k) in (None, ""):
                        E.append(f"caso {p.name}: falta {k}")
        for o in sorted(objetivos):
            if not {"positivo", "negativo"} <= tipos.get(o, set()):
                E.append(f"casos dorados: {o} necesita al menos un caso positivo y uno negativo")

    for p in base.rglob("*"):
        if p.is_file() and p.suffix in {".md", ".json", ".csv", ".html", ".txt", ".ts", ".py"}:
            t = p.read_text(errors="ignore")
            for nombre, rx in PII:
                m = rx.search(t)
                if m:
                    E.append(f"{p.relative_to(base)}: posible {nombre} («{m.group(0)[:30]}»). Solo IDs")
    return E, A


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if len(argv) < 2:
        print(__doc__); return 2
    ronda = argv[argv.index("--ronda") + 1] if "--ronda" in argv else "r1"
    if ronda not in RONDAS:
        print("ronda no válida"); return 2
    E, A = revisar(pathlib.Path(argv[1]), ronda)
    for a in A:
        print("AVISO ", a)
    for e in E:
        print("ERROR ", e)
    print(f"{'PASA' if not E else 'NO PASA'} · ronda {ronda} · {len(E)} errores, {len(A)} avisos")
    return 0 if not E else 1


def self_test():
    ok, total = 0, 0

    def chequeo(nombre, cond):
        nonlocal ok, total
        total += 1
        ok += bool(cond)
        if not cond:
            print("FALLA", nombre)

    with tempfile.TemporaryDirectory() as t:
        b = pathlib.Path(t); w = lambda f, x: ((b / f).parent.mkdir(parents=True, exist_ok=True), (b / f).write_text(x if isinstance(x, str) else json.dumps(x)))
        for f in R1_ARCHIVOS[:3]:
            w(f, "x")
        w("r1/n8n_ejecuciones.csv", "flujo_id,ejecuciones_sep,ejecuciones_oct,ejecuciones_nov\n")
        w("r1/ev.json", "{}")
        w("r1/kpis_actuales.json", [{"id": "k1", "kpi": "bien asignados", "valor": 134, "n": 134, "ventana": "d",
                                     "fuente_consulta": "q", "evidencia": "r1/ev.json", "diferencia_pct": 0}])
        w("r1/factibilidad.json", [{"id": f"mapeo-{i}", "fuente": "api", "medible_hoy": True, "costo_medicion": "bajo"} for i in range(1, 13)])
        chequeo("r1 limpio", not revisar(b, "r1")[0])
        w("r1/n8n_ejecuciones.csv", "flujo_id,ejecuciones_nov,ejecuciones_dic\n")
        chequeo("rechaza diciembre", any("diciembre" in e for e in revisar(b, "r1")[0]))
        w("r1/n8n_ejecuciones.csv", "flujo_id,ejecuciones_sep,ejecuciones_oct,ejecuciones_nov\n")
        w("r1/n8n_inventario.md", "contacto juan@gmail.com")
        chequeo("detecta correo", any("correo" in e for e in revisar(b, "r1")[0]))
        w("r1/n8n_inventario.md", "roman@5minutos.io")
        ms = [{"id": i, "origen": "mapeo", "decision": "descartar", "razon": "r", "dueno": "Roman", "nivel": None,
               "decision_que_cambia": "d"} for i in [f"mapeo-{i}" for i in range(1, 13)] + ["k1"]]
        ms[0].update(decision="incluir_ambos", nivel="N1"); ms[12].update(decision="incluir_tablero", nivel="N2")
        w("catalogo_metricas.json", {"metricas": ms})
        w("r2/patron_por_monitor.json", [{"id": "m1", "patron": "codigo_determinista", "donde_corre": "job", "costo_mensual_usd": 3, "supuestos_costo": "s"}])
        w("r2/arquitectura_ejecucion.md", "x")
        chequeo("r2 limpio", not revisar(b, "r2")[0])
        chequeo("r3 exige alerta de la métrica y de ausencia", len(revisar(b, "r3", False)[0]) >= 1)
        base_al = {c: "x" for c in CAMPOS_ALERTA}
        w("playbooks/PB-1.md", "x")
        al = [dict(base_al, id="a1", metrica="mapeo-1", severidad="SEV-1", playbook="playbooks/PB-1.md", clase="funcional"),
              dict(base_al, id="a2", metrica="torre", severidad="SEV-1", playbook="playbooks/PB-1.md", clase="ausencia")]
        w("alertas.json", {"alertas": al})
        chequeo("r3 limpio sin lint", not revisar(b, "r3", False)[0])
        w("propuesta_tablero.md", "x")
        w("boceto/index.html", '<p>Actualizado 10:00</p><h2>Qué hacer</h2><div data-metrica="mapeo-1"></div><div data-metrica="k1"></div>'
                               '<div data-alerta="a1"></div><a href="PB-1.md"></a>')
        chequeo("r4 detecta alerta faltante en boceto", any("a2" in e for e in revisar(b, "r4", False)[0]))
        w("boceto/index.html", '<p>Actualizado</p><h2>Qué hacer</h2><div data-metrica="mapeo-1"></div><div data-metrica="k1"></div>'
                               '<div data-alerta="a1"></div><div data-alerta="a2"></div><a href="PB-1.md"></a>')
        chequeo("r4 limpio", not revisar(b, "r4", False)[0])
        w("qa/plan_pruebas.md", "x")
        w("qa/trazabilidad.csv", "id,requisito,prueba\n" + "".join(f"{i},R,P\n" for i in ["mapeo-1", "k1", "a1", "a2"]))
        chequeo("r5 exige casos dorados", any("casos dorados" in e for e in revisar(b, "r5", False)[0]))
        for o in ["mapeo-1", "k1", "a1", "a2"]:
            for tp in ["positivo", "negativo"]:
                w(f"pruebas/casos_dorados/{o}_{tp}.json", {"objetivo": o, "tipo": tp, "entrada": {"ticket": "1"}, "esperado": {"r": 1}, "fuente": "r1/ev.json"})
        chequeo("r5 limpio", not revisar(b, "r5", False)[0])
    print(f"{ok}/{total} verificaciones")
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
