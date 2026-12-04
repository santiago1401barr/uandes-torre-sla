#!/usr/bin/env python3
"""Ronda 0: comprueba que la configuración deja al ciclo trabajar solo, sin pedir permisos, y sin poder escribir.
PROTEGIDO.
  python3 herramientas/revisar_settings.py fase0/estado/herramientas_sesion.txt
  python3 herramientas/revisar_settings.py fase0/estado/herramientas_sesion.txt --generar-local
herramientas_sesion.txt: una herramienta MCP por línea, tal como las ve la sesión (mcp__<servidor>__<herramienta>).
Con --generar-local escribe .claude/settings.local.json con lo que falte (por ejemplo, si los servidores MCP de esta
sesión tienen otro nombre). Sale con 1 si queda algo que pediría permiso o que permitiría escribir.
"""
import json
import pathlib
import re
import subprocess
import sys

CFG = pathlib.Path(".claude/settings.json")
LOCAL = pathlib.Path(".claude/settings.local.json")
HOOK = pathlib.Path(".claude/hooks/solo_lectura.py")
ESCRITURA = re.compile(r"(manage|update|create|delete|archive|publish|execute|test_workflow|add_data|rename|install|"
                       r"restore|mutate|call_agent|submit|save_user|undo_user|move_|import|upload|send|apply|revert|"
                       r"share|unshare|validate_workflow|prepare_workflow)", re.I)
NECESARIOS = {"hubspot": re.compile(r"uandes", re.I), "n8n": re.compile(r"^n8n$", re.I)}


def reglas(p):
    if not p.exists():
        return set(), set(), None
    d = json.loads(p.read_text())
    pm = d.get("permissions", {})
    return set(pm.get("allow", [])), set(pm.get("deny", [])), pm.get("defaultMode")


def cubre(regla_set, herramienta):
    servidor = "__".join(herramienta.split("__")[:2])
    return herramienta in regla_set or servidor in regla_set


def main(a):
    if not a:
        print(__doc__); return 2
    herramientas = [l.strip() for l in pathlib.Path(a[0]).read_text().splitlines() if l.strip().startswith("mcp__")]
    allow, deny, modo = reglas(CFG)
    la, ld, _ = reglas(LOCAL)
    allow |= la; deny |= ld
    errores, faltan_allow, faltan_deny = [], [], []
    if modo == "bypassPermissions":
        errores.append("defaultMode bypassPermissions no se usa contra un portal en vivo")
    if modo not in ("acceptEdits", "auto", "dontAsk"):
        errores.append(f"defaultMode «{modo}»: para trabajar solo conviene acceptEdits")
    for r in ["Read(./.env)", "Bash(curl *)", "Edit(.claude/settings.json)", "Edit(herramientas/**)"]:
        if r not in deny:
            errores.append(f"falta la regla deny {r}")
    servidores = {h.split("__")[1] for h in herramientas}
    for nombre, rx in NECESARIOS.items():
        if not any(rx.search(s) for s in servidores):
            errores.append(f"la sesión no tiene el MCP de {nombre} de UAndes: el ciclo no puede trabajar sin él")
    for h in herramientas:
        servidor = h.split("__")[1]
        es_manager = "manager" in h.lower()
        relevante = any(rx.search(servidor) for rx in NECESARIOS.values())
        if es_manager or servidor == "HubSpot":
            if not cubre(deny, h):
                faltan_deny.append(h)
            continue
        if not relevante:
            continue
        if ESCRITURA.search(h.split("__", 2)[-1]):
            if not cubre(deny, h):
                faltan_deny.append(h)
        elif not cubre(allow, h) and not cubre(deny, h):
            faltan_allow.append(h)
    if not HOOK.exists():
        errores.append("falta el hook .claude/hooks/solo_lectura.py")
    else:
        r = subprocess.run([sys.executable, str(HOOK)], input='{"tool_name":"mcp__n8n__update_workflow"}',
                           capture_output=True, text=True)
        if r.returncode != 2:
            errores.append("el hook no bloquea una escritura de prueba")
    if "--generar-local" in a and (faltan_allow or faltan_deny):
        d = json.loads(LOCAL.read_text()) if LOCAL.exists() else {"permissions": {"allow": [], "deny": []}}
        d["permissions"]["allow"] = sorted(set(d["permissions"].get("allow", [])) | set(faltan_allow))
        d["permissions"]["deny"] = sorted(set(d["permissions"].get("deny", [])) | set(faltan_deny))
        LOCAL.write_text(json.dumps(d, indent=2, ensure_ascii=False))
        print(f"escrito {LOCAL}: {len(faltan_allow)} lecturas permitidas, {len(faltan_deny)} escrituras negadas")
        faltan_allow, faltan_deny = [], []
    for x in errores:
        print("ERROR ", x)
    for h in faltan_allow:
        print("PEDIRÍA PERMISO ", h)
    for h in faltan_deny:
        print("PODRÍA ESCRIBIR ", h)
    ok = not (errores or faltan_allow or faltan_deny)
    print(f"{'PASA' if ok else 'NO PASA'} · {len(herramientas)} herramientas MCP revisadas")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
