#!/usr/bin/env python3
"""Revisa fichas de definición de KPI antes de publicar un tablero.

Uso:
  python3 revisar_kpi.py fichas.json
  python3 revisar_kpi.py --self-test

fichas.json: lista de objetos con los 15 campos (references/metricas.md §1):
  nombre, descripcion, objetivo, formula, numerador, denominador, unidad, fuente, grano, actualizacion,
  dueno, filtros, limitaciones, interpretacion, decision
y opcionales: tipo ("tasa", "monto", "conteo", "tiempo"), base ("cohorte" | "periodo"), ventana_dias,
n_minimo, actividad (true si es una métrica de actividad), resultado_asociado, nivel ("N1".."N5").

Errores bloquean la publicación; avisos piden revisión.
"""
import json
import re
import sys
from collections import defaultdict

CAMPOS = ["nombre", "descripcion", "objetivo", "formula", "numerador", "denominador", "unidad", "fuente",
          "grano", "actualizacion", "dueno", "filtros", "limitaciones", "interpretacion", "decision"]
VACIOS = {"", "-", "n/a", "na", "tbd", "pendiente", "por definir", "?"}


def vacio(v):
    return v is None or str(v).strip().lower() in VACIOS


def es_tasa(f):
    if f.get("tipo"):
        return f["tipo"] == "tasa"
    return bool(re.search(r"(?i)tasa|rate|conversi|%|porcentaje|cobertura|ratio|razón", f.get("nombre", "") + f.get("unidad", "")))


def revisar(fichas):
    errores, avisos = defaultdict(list), defaultdict(list)
    for f in fichas:
        n = f.get("nombre") or "(sin nombre)"
        for c in CAMPOS:
            if c == "denominador" and not es_tasa(f):
                continue
            if vacio(f.get(c)):
                errores[n].append(f"falta «{c}»")
        if es_tasa(f):
            if vacio(f.get("n_minimo")):
                avisos[n].append("tasa sin n mínimo: definir bajo qué n se muestra en gris con aviso")
            if re.search(r"(?i)conversi|mql|sql|embudo|funnel", n + str(f.get("formula", ""))):
                if f.get("base") != "cohorte":
                    avisos[n].append("conversión de embudo sin base de cohorte: por periodo mezcla cohortes de edades distintas")
                elif vacio(f.get("ventana_dias")):
                    errores[n].append("cohorte sin ventana de maduración (ventana_dias)")
            if re.search(r"(?i)cobertura|coverage", n) and re.search(r"\b3\s*x\b|3x", str(f.get("interpretacion", "")).lower()):
                avisos[n].append("cobertura con meta 3x: derivarla del win rate real (≈ 1 ÷ win rate)")
            if re.search(r"(?i)promedio de|average of", str(f.get("formula", ""))) and "%" in str(f.get("unidad", "")):
                avisos[n].append("posible promedio de tasas: calcular desde el grano del registro")
        if f.get("actividad") and str(f.get("nivel", "")).upper() == "N1" and vacio(f.get("resultado_asociado")):
            errores[n].append("métrica de actividad en N1 sin su resultado asociado")
        if re.search(r"(?i)tiempo real|real[- ]time|instantáne", str(f.get("actualizacion", ""))) and \
                re.search(r"(?i)hubspot", str(f.get("fuente", ""))):
            avisos[n].append("los informes de HubSpot no son en tiempo real (unas 2 h el constructor, 40 min analítica)")
        if re.search(r"(?i)moneda|usd|clp|cop|eur|\$", str(f.get("unidad", ""))) and not re.search(
                r"(?i)moneda|tipo de cambio|convert", " ".join(str(f.get(k, "")) for k in ("formula", "filtros", "limitaciones"))):
            avisos[n].append("monto sin regla de moneda o tipo de cambio")
    por_nombre = defaultdict(set)
    for f in fichas:
        por_nombre[str(f.get("nombre", "")).strip().lower()].add(re.sub(r"\s+", " ", str(f.get("formula", "")).strip().lower()))
    for nombre, formulas in por_nombre.items():
        if nombre and len(formulas) > 1:
            errores[nombre].append(f"el mismo nombre con {len(formulas)} fórmulas distintas")
    return errores, avisos


def informe(fichas, errores, avisos):
    out = [f"{len(fichas)} fichas: {sum(len(v) for v in errores.values())} errores, {sum(len(v) for v in avisos.values())} avisos."]
    for n in sorted(set(errores) | set(avisos)):
        out.append(f"- {n}")
        out += [f"    ERROR: {e}" for e in errores.get(n, [])]
        out += [f"    aviso: {a}" for a in avisos.get(n, [])]
    if not errores:
        out.append("Sin errores: las fichas se pueden publicar (revisar los avisos).")
    return "\n".join(out)


def self_test():
    completa = {c: f"x {c}" for c in CAMPOS}
    completa.update(nombre="Win rate", unidad="%", tipo="tasa", n_minimo=30)
    conv = dict(completa, nombre="Conversión MQL a SQL", base="periodo")
    conv_ok = dict(completa, nombre="Conversión MQL a SQL 30 d", base="cohorte", ventana_dias=30)
    conv_sin_ventana = dict(completa, nombre="Conversión lead a cliente", base="cohorte")
    llamadas = dict(completa, nombre="Llamadas", tipo="conteo", unidad="conteo", actividad=True, nivel="N1")
    cobertura = dict(completa, nombre="Cobertura de pipeline", interpretacion="meta 3x")
    vacia = {"nombre": "Bookings", "tipo": "monto", "unidad": "USD"}
    rt = dict(completa, nombre="Leads hoy", tipo="conteo", unidad="conteo", fuente="HubSpot contactos", actualizacion="tiempo real")
    duplicado = [dict(completa, nombre="NRR", formula="(inicio+exp-churn)/inicio"),
                 dict(completa, nombre="NRR", formula="ingreso actual / ingreso anterior")]
    e, a = revisar([completa])
    casos = [("ficha completa sin errores", not e and not a)]
    e, a = revisar([conv]); casos.append(("conversión por periodo avisa", any("cohorte" in x for x in a["Conversión MQL a SQL"])))
    e, a = revisar([conv_ok]); casos.append(("conversión por cohorte con ventana OK", not e and not a))
    e, a = revisar([conv_sin_ventana]); casos.append(("cohorte sin ventana es error", any("ventana" in x for x in e["Conversión lead a cliente"])))
    e, a = revisar([llamadas]); casos.append(("actividad en N1 sin resultado es error", any("actividad" in x for x in e["Llamadas"])))
    e, a = revisar([cobertura]); casos.append(("cobertura 3x avisa", any("3x" in x for x in a["Cobertura de pipeline"])))
    e, a = revisar([vacia]); casos.append(("monto sin campos: 12 faltantes (sin denominador)", len(e["Bookings"]) == 12 and any("moneda" in x for x in a["Bookings"])))
    e, a = revisar([rt]); casos.append(("tiempo real con HubSpot avisa", any("tiempo real" in x for x in a["Leads hoy"])))
    e, a = revisar(duplicado); casos.append(("mismo nombre, dos fórmulas", any("2 fórmulas" in x for x in e["nrr"])))
    tasa_sin_n = dict(completa); tasa_sin_n.pop("n_minimo")
    e, a = revisar([tasa_sin_n]); casos.append(("tasa sin n mínimo avisa", any("n mínimo" in x for x in a["Win rate"])))
    for n, ok in casos:
        print(("OK  " if ok else "FALLA ") + n)
    print(f"{sum(ok for _, ok in casos)}/{len(casos)} verificaciones")
    return all(ok for _, ok in casos)


def main():
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(0 if self_test() else 1)
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as fh:
        fichas = json.load(fh)
    e, a = revisar(fichas)
    print(informe(fichas, e, a))
    sys.exit(1 if e else 0)


if __name__ == "__main__":
    main()
