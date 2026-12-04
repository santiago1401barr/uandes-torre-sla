#!/usr/bin/env python3
"""Scorecard de calidad de un tablero: 13 dimensiones (0 a 4), compuertas y decisión.

Uso:
  python3 puntuar_tablero.py auditoria.json
  python3 puntuar_tablero.py --self-test

auditoria.json:
  {"tablero": "...", "puntajes": {"decision": 2, ..., "mantenibilidad": 1},
   "sin_evidencia": ["adopcion"],                    # opcional: esas dimensiones quedan en máximo 1
   "audiencias": 4, "solapa_con": "otro tablero",    # opcionales para consolidar y dividir
   "adopcion_baja_trimestres": 0, "decision_vigente": true, "uso_movil_principal": false}

Pesos, compuertas y umbrales: references/validacion-y-gobierno.md §3 (propuesta del documento de origen).
"""
import json
import sys

DIMENSIONES = [  # clave, nombre, peso, mínimo
    ("decision", "Relevancia para la decisión", 12, 3),
    ("jerarquia", "Jerarquía visual", 7, 2),
    ("simplicidad", "Simplicidad cognitiva", 7, 2),
    ("datos", "Integridad de datos", 14, 3),
    ("contexto", "Contexto de la métrica", 8, 2),
    ("grafico", "Gráfico adecuado", 6, 2),
    ("semantica", "Consistencia semántica", 7, 3),
    ("accesibilidad", "Accesibilidad", 7, 2),
    ("interactividad", "Interactividad", 5, 2),
    ("rendimiento", "Rendimiento", 6, 2),
    ("pantallas", "Adaptación a pantallas", 4, 1),
    ("adopcion", "Adopción", 9, 2),
    ("mantenibilidad", "Mantenibilidad", 8, 2),
]
COMPUERTAS = {"decision": 3, "datos": 3, "accesibilidad": 2}


def evaluar(a):
    p = dict(a["puntajes"])
    faltan = [k for k, *_ in DIMENSIONES if k not in p]
    if faltan:
        raise ValueError("faltan dimensiones: " + ", ".join(faltan))
    for k in a.get("sin_evidencia", []):
        p[k] = min(p[k], 1)
    for k, v in p.items():
        if not 0 <= v <= 4:
            raise ValueError(f"{k}: el puntaje va de 0 a 4")
    total = sum(w * p[k] / 4 for k, _, w, _ in DIMENSIONES)
    minimos = {k: m for k, _, _, m in DIMENSIONES}
    if a.get("uso_movil_principal"):
        minimos["pantallas"] = 2
    fallan_compuertas = [k for k, m in COMPUERTAS.items() if p[k] < m]
    bajo_minimo = [k for k in minimos if p[k] < minimos[k] and k not in COMPUERTAS]
    ceros = [k for k in p if p[k] == 0]

    decisiones = []
    if a.get("adopcion_baja_trimestres", 0) >= 2 and not a.get("decision_vigente", True):
        decisiones.append("Retirar")
    else:
        if a.get("solapa_con"):
            decisiones.append("Consolidar")
        if a.get("audiencias", 1) >= 3 and p["simplicidad"] <= 1:
            decisiones.append("Dividir")
        if total >= 75 and not fallan_compuertas and not ceros:
            if not decisiones:
                decisiones.append("Mantener")
        else:
            decisiones.append("Rediseñar")
    return {"total": total, "puntajes": p, "compuertas": fallan_compuertas, "bajo_minimo": bajo_minimo,
            "ceros": ceros, "decision": " y ".join(decisiones), "publicable": not fallan_compuertas and not ceros}


def informe(a, r):
    nombres = {k: n for k, n, _, _ in DIMENSIONES}
    out = [f"{a.get('tablero', 'Tablero')}: {r['total']:.1f} de 100".replace(".", ",")]
    if r["compuertas"]:
        out.append("Compuertas que no cumplen: " + ", ".join(f"{nombres[k]} ({r['puntajes'][k]})" for k in r["compuertas"]))
    if r["ceros"]:
        out.append("En 0 (bloquea la publicación): " + ", ".join(nombres[k] for k in r["ceros"]))
    if r["bajo_minimo"]:
        out.append("Bajo su mínimo: " + ", ".join(f"{nombres[k]} ({r['puntajes'][k]})" for k in r["bajo_minimo"]))
    out.append(f"Decisión: {r['decision']}. {'Se puede publicar.' if r['publicable'] else 'No se publica así.'}")
    out.append("Registrar la decisión con responsables y fecha, y programar la reauditoría.")
    return "\n".join(out)


def self_test():
    ejemplo = {"tablero": "Comercial General v3", "audiencias": 4, "puntajes": dict(
        decision=2, jerarquia=2, simplicidad=1, datos=3, contexto=2, grafico=3, semantica=2, accesibilidad=2,
        interactividad=3, rendimiento=2, pantallas=1, adopcion=2, mantenibilidad=1)}
    r = evaluar(ejemplo)
    bueno = {"puntajes": {k: 3 for k, *_ in DIMENSIONES}}
    rb = evaluar(bueno)
    casos = [
        ("pesos suman 100", sum(w for _, _, w, _ in DIMENSIONES) == 100),
        ("ejemplo del documento: 51,5", abs(r["total"] - 51.5) < 1e-9),
        ("ejemplo: falla la compuerta de decisión", r["compuertas"] == ["decision"]),
        ("ejemplo: dividir y rediseñar", r["decision"] == "Dividir y Rediseñar" and not r["publicable"]),
        ("todo en 3 = 75 y mantener", abs(rb["total"] - 75) < 1e-9 and rb["decision"] == "Mantener"),
        ("sin evidencia baja a 1", evaluar({**bueno, "sin_evidencia": ["adopcion"]})["puntajes"]["adopcion"] == 1),
        ("cero bloquea aunque el total sea alto",
         not evaluar({"puntajes": {**{k: 4 for k, *_ in DIMENSIONES}, "pantallas": 0}})["publicable"]),
        ("dos trimestres sin uso ni decisión: retirar",
         evaluar({**bueno, "adopcion_baja_trimestres": 2, "decision_vigente": False})["decision"] == "Retirar"),
        ("solapado: consolidar", evaluar({**bueno, "solapa_con": "Ventas v2"})["decision"] == "Consolidar"),
        ("móvil principal sube el mínimo",
         "pantallas" in evaluar({"puntajes": {**{k: 3 for k, *_ in DIMENSIONES}, "pantallas": 1},
                                 "uso_movil_principal": True})["bajo_minimo"]),
    ]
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
        a = json.load(fh)
    print(informe(a, evaluar(a)))


if __name__ == "__main__":
    main()
