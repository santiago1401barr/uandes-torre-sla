"""Cliente HTTP de solo lectura compartido. PROTEGIDO: ningún agente lo edita.
Rechaza por código cualquier método o ruta fuera de la lista permitida, reintenta 429/5xx respetando Retry-After."""
import json, os, re, time, urllib.error, urllib.request


class NoPermitido(Exception):
    pass


def pedir(base, metodo, ruta, permitidas, cabeceras, cuerpo=None, intentos=5):
    if not any(m == metodo and re.fullmatch(rx, ruta.split("?")[0]) for m, rx in permitidas):
        raise NoPermitido(f"{metodo} {ruta} no está en la lista permitida (solo lectura)")
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    espera = 2
    for i in range(intentos):
        req = urllib.request.Request(base + ruta, data=datos, method=metodo,
                                     headers={**cabeceras, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < intentos - 1:
                ra = e.headers.get("Retry-After")
                time.sleep(float(ra) if ra and ra.replace(".", "").isdigit() else espera)
                espera *= 2
                continue
            raise


def env(nombre):
    v = os.environ.get(nombre)
    if not v:
        raise SystemExit(f"falta la variable de entorno {nombre} (se carga desde el gestor de secretos, no desde el chat)")
    return v
