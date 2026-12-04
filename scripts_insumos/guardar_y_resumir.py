"""Guarda exportaciones de n8n (salida de get_workflow_details) y genera un resumen por flujo.
Uso: python3 guardar_y_resumir.py <archivo_mcp>... ; escribe insumos/n8n/flujos/<id>.json y imprime resumen."""
import json, re, sys, pathlib
OUT = pathlib.Path("insumos/n8n/flujos")
def cargar(p):
    t = open(p).read()
    try:
        d = json.loads(t)
    except Exception:
        d = None
    if isinstance(d, list):  # formato [{type:text,text:"..."}]
        d = json.loads(d[0]["text"])
    return d["workflow"]
for p in sys.argv[1:]:
    w = cargar(p)
    w.pop("scopes", None)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{w['id']}.json").write_text(json.dumps(w, ensure_ascii=False, indent=1))
    s = json.dumps(w, ensure_ascii=False)
    print("==", w["id"], w["name"], "| nodos:", len(w["nodes"]), "| errorWorkflow:", w.get("settings", {}).get("errorWorkflow"))
    for n in w["nodes"]:
        if "Trigger" in n["type"] or n["type"].endswith("webhook"):
            print("   trigger:", n["name"], json.dumps(n["parameters"].get("rule", n["parameters"].get("path", "")), ensure_ascii=False)[:160])
    print("   tablas:", sorted(set(re.findall(r'"dataTableId":\{"__rl":true,"mode":"id","value":"(\w+)"', s))))
    print("   endpoints:", sorted(set(re.sub(r"\{\{.*?\}\}", "{x}", u) for u in re.findall(r'https://api\.hubapi\.com[^"\\ ]*', s)))[:25])
    print("   gmail/slack:", [n["name"] for n in w["nodes"] if any(k in n["type"] for k in ("gmail", "slack", "emailSend"))])
    print("   posibles secretos:", re.findall(r'(pat-[a-z0-9-]{10,}|Bearer [A-Za-z0-9._-]{20,}|xox[bp]-[A-Za-z0-9-]+)', s)[:3])
