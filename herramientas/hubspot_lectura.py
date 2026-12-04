#!/usr/bin/env python3
"""Lectura de HubSpot UAndes. PROTEGIDO.
  python3 herramientas/hubspot_lectura.py portal
  python3 herramientas/hubspot_lectura.py get '/automation/v4/flows?limit=100'
  python3 herramientas/hubspot_lectura.py search tickets '{"filterGroups":[...],"limit":100}' [--todo]
  python3 herramientas/hubspot_lectura.py batch-read deals '{"inputs":[{"id":"1"}],"properties":["dealstage"]}'
  python3 herramientas/hubspot_lectura.py --self-test
Variables: HUBSPOT_TOKEN_LECTURA, HUBSPOT_PORTAL_ID (6925781)."""
import json, sys
from _http_lectura import pedir, env, NoPermitido

BASE = "https://api.hubapi.com"
PERMITIDAS = [
    ("GET", r"/account-info/v3/details"),
    ("GET", r"/(crm|automation|crm-object-schemas)/v\d+/.*"),
    ("GET", r"/(events|communication-preferences)/v\d+/.*"),
    ("POST", r"/crm/v3/objects/[\w-]+/search"),
    ("POST", r"/crm/v3/objects/[\w-]+/batch/read"),
    ("POST", r"/crm/v4/associations/[\w-]+/[\w-]+/batch/read"),
]


def h():
    return {"Authorization": "Bearer " + env("HUBSPOT_TOKEN_LECTURA")}


def verificar_portal():
    pid = str(pedir(BASE, "GET", "/account-info/v3/details", PERMITIDAS, h()).get("portalId"))
    esperado = env("HUBSPOT_PORTAL_ID")
    if pid != esperado:
        raise SystemExit(f"PORTAL EQUIVOCADO: el token lee {pid}, se esperaba {esperado}. No se lee nada.")
    return pid


def main(a):
    if a[:1] == ["--self-test"]:
        malos = [("PATCH", "/crm/v3/objects/deals/1"), ("POST", "/crm/v3/objects/deals/batch/update"),
                 ("DELETE", "/crm/v3/objects/tickets/1"), ("POST", "/automation/v4/flows")]
        ok = 0
        for m, r in malos:
            try:
                pedir(BASE, m, r, PERMITIDAS, {})
            except NoPermitido:
                ok += 1
        print(f"{ok}/{len(malos)} escrituras rechazadas")
        return 0 if ok == len(malos) else 1
    cmd = a[0]
    if cmd == "portal":
        print(verificar_portal()); return 0
    verificar_portal()
    if cmd == "get":
        print(json.dumps(pedir(BASE, "GET", a[1], PERMITIDAS, h()), ensure_ascii=False)); return 0
    if cmd in ("search", "batch-read"):
        ruta = f"/crm/v3/objects/{a[1]}/" + ("search" if cmd == "search" else "batch/read")
        cuerpo = json.loads(a[2]); res = []
        while True:
            r = pedir(BASE, "POST", ruta, PERMITIDAS, h(), cuerpo)
            res += r.get("results", [])
            nxt = (r.get("paging") or {}).get("next", {}).get("after")
            if cmd != "search" or "--todo" not in a or not nxt:
                break
            cuerpo["after"] = nxt
        total = r.get("total")
        print(json.dumps({"total": total, "leidos": len(res), "piso": bool(total and total > len(res)),
                          "results": res}, ensure_ascii=False)); return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
