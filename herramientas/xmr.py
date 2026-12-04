#!/usr/bin/env python3
"""Control XmR (individuos y rango móvil): ¿la variación es señal o ruido?

Uso:
  python3 xmr.py serie.csv [--columna valor] [--base 20]
  python3 xmr.py --self-test

serie.csv: una columna numérica en orden temporal (con encabezado). Si hay columna «periodo», se usa
como etiqueta. --base N fija los límites con los primeros N puntos (por defecto, todos).

Límites naturales = media ± 2,66 × rango móvil promedio. Límite superior del rango = 3,268 × promedio.
Señales: (1) punto fuera de los límites; (2) ocho seguidos del mismo lado de la media; (3) tres de
cuatro más cerca de un límite que de la media (del mismo lado). Pide 15 a 20 observaciones.
"""
import argparse
import csv
import sys

E2 = 2.66
D4 = 3.268


def limites(valores):
    if len(valores) < 2:
        raise ValueError("hacen falta al menos dos observaciones")
    media = sum(valores) / len(valores)
    rangos = [abs(b - a) for a, b in zip(valores, valores[1:])]
    rm = sum(rangos) / len(rangos)
    return {"media": media, "rm": rm, "lsn": media + E2 * rm, "lin": media - E2 * rm, "lsr": D4 * rm}


def senales(valores, lim):
    s = []
    media, lsn, lin = lim["media"], lim["lsn"], lim["lin"]
    for i, v in enumerate(valores):
        if v > lsn or v < lin:
            s.append((i, "fuera de los límites"))
    lado = [1 if v > media else (-1 if v < media else 0) for v in valores]
    racha, signo = 0, 0
    for i, l in enumerate(lado):
        if l != 0 and l == signo:
            racha += 1
        else:
            racha, signo = (1, l) if l != 0 else (0, 0)
        if racha == 8:
            s.append((i, "ocho seguidos del mismo lado de la media"))
    mitad_sup, mitad_inf = (media + lsn) / 2, (media + lin) / 2
    for i in range(3, len(valores)):
        ventana = valores[i - 3:i + 1]
        arriba = sum(v > mitad_sup for v in ventana)
        abajo = sum(v < mitad_inf for v in ventana)
        if arriba >= 3 or abajo >= 3:
            s.append((i, "tres de cuatro cerca de un límite"))
    rangos = [abs(b - a) for a, b in zip(valores, valores[1:])]
    for j, r in enumerate(rangos, start=1):
        if r > lim["lsr"]:
            s.append((j, "salto mayor que el límite del rango móvil"))
    vistos, unicas = set(), []
    for x in sorted(s):
        if x not in vistos:
            vistos.add(x)
            unicas.append(x)
    return unicas


def num(x):
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def informe(valores, etiquetas, lim, base):
    out = [f"Base: {base} observaciones. Media {num(lim['media'])}; rango móvil promedio {num(lim['rm'])}.",
           f"Límites naturales: {num(lim['lin'])} a {num(lim['lsn'])}. Límite del rango móvil: {num(lim['lsr'])}."]
    if base < 15:
        out.append(f"Aviso: con {base} observaciones los límites son provisorios (se recomiendan 15 a 20).")
    s = senales(valores, lim)
    if not s:
        out.append("Sin señales: la variación es compatible con ruido. No se alerta ni se investiga por esto.")
    else:
        out.append("Señales:")
        out += [f"  - {etiquetas[i]}: {m} (valor {num(valores[i])})" for i, m in s]
        out.append("Una señal justifica mirar la causa; no dice cuál es.")
    return "\n".join(out)


def self_test():
    estable = [10, 12, 11, 13, 10, 12, 11, 12, 10, 13, 11, 12, 11, 10, 12, 11]
    lim = limites(estable)
    casos = [
        ("media 11,3125 y rango 1,667", abs(lim["media"] - 11.3125) < 1e-9 and abs(lim["rm"] - 25 / 15) < 1e-9),
        ("límites 2,66", abs(lim["lsn"] - (11.3125 + 2.66 * 25 / 15)) < 1e-9),
        ("límite del rango 3,268", abs(lim["lsr"] - 3.268 * 25 / 15) < 1e-9),
        ("serie estable sin señales", senales(estable, lim) == []),
    ]
    con_pico = estable + [20]
    casos.append(("pico fuera de límites", any(m == "fuera de los límites" and i == 16
                                                for i, m in senales(con_pico, lim))))
    corrida = estable + [12, 12.5, 12, 12.2, 12.1, 12.4, 12.3, 12.2]
    casos.append(("racha de ocho sobre la media", any("ocho seguidos" in m for _, m in senales(corrida, lim))))
    cerca = estable + [14.5, 14.6, 11, 14.7]
    casos.append(("tres de cuatro cerca del límite", any("tres de cuatro" in m for _, m in senales(cerca, lim))))
    salto = estable + [4]
    casos.append(("salto de rango", any("salto" in m for _, m in senales(salto, lim))))
    casos.append(("aviso con pocas observaciones", "provisorios" in informe(estable[:8], [str(i) for i in range(8)],
                                                                             limites(estable[:8]), 8)))
    try:
        limites([1])
        casos.append(("rechaza una sola observación", False))
    except ValueError:
        casos.append(("rechaza una sola observación", True))
    for n, ok in casos:
        print(("OK  " if ok else "FALLA ") + n)
    print(f"{sum(ok for _, ok in casos)}/{len(casos)} verificaciones")
    return all(ok for _, ok in casos)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--columna", default="valor")
    ap.add_argument("--base", type=int)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        sys.exit(0 if self_test() else 1)
    if not a.csv:
        ap.error("falta el CSV")
    with open(a.csv, encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    valores = [float(str(f[a.columna]).replace(",", ".")) for f in filas]
    etiquetas = [f.get("periodo") or str(i + 1) for i, f in enumerate(filas)]
    base = a.base or len(valores)
    lim = limites(valores[:base])
    print(informe(valores, etiquetas, lim, base))


if __name__ == "__main__":
    main()
