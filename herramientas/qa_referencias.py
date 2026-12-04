#!/usr/bin/env python3
"""QA de consistencia del repo: toda ruta, skill y herramienta MCP que se nombra existe, o se sabe quién la crea.
PROTEGIDO. Uso: python3 herramientas/qa_referencias.py [raíz]   (sale con 1 si hay referencias rotas)

Clases:
  OK          existe en el repo
  LA_CREA_F0  la produce el ciclo de la Fase 0 (descubrimiento/, fase0/estado/)
  LA_CREA_F1  la produce la construcción (src/, test/, supabase/, web/, .github/, docs/costo.md, ...)
  ROTA        no existe y nadie la crea → error
Además: skills de los agentes que no están en SKILLS_DISPONIBLES, herramientas MCP de los agentes que la
configuración no permite o niega, y menciones a cosas que este repo ya no usa (PROHIBIDAS).
"""
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
PREFIJOS = r"(?:fase0|spec|insumos|herramientas|descubrimiento|docs|\.claude|src|test|supabase|web|scripts_insumos|\.github)"
RX = re.compile(r"(?<![\w/.-])(" + PREFIJOS + r"/[\w./*<>{}-]*|torre\.yaml|CLAUDE\.md|README\.md|\.env\.example)")
F0 = ("descubrimiento/", "fase0/estado/", ".claude/settings.local.json")
F1 = ("src/", "test/", "supabase/", "web/", ".github/", "docs/costo.md", "docs/corte.md", "spec/resultado.md",
      "spec/qa.md", "test/paridad/")
SKILLS_DISPONIBLES = {  # skills de la organización en Claude Code al 4-dic-2026
    "sociotechnical-value-alignment", "revops-pareto-analysis", "tableros-revops", "dataviz", "agencia-ai-native",
    "agentic-ai-engineering", "revops-devops", "observability-alerting-design", "incident-response-os", "qa-revops",
    "test-driven-development"}
PROHIBIDAS = [
    (r"n8n_lectura\.py", "cliente de n8n por API: el ciclo usa el MCP de n8n"),
    (r"N8N_API_KEY", "key de n8n: el ciclo no usa variables de n8n"),
    (r"insumos/n8n/produccion", "carpeta de exportación de otra instancia"),
    (r"hubspot_manager|HubSpot Manager(?! [—-] prohibido)", "el ciclo no usa el Manager (solo se permite nombrarlo para prohibirlo)"),
]
TEXTO = {".md", ".yaml", ".yml", ".json", ".py", ".txt", ".csv"}
OMITIR = {"insumos/n8n/flujos", "fase0/loop.resolved.json", "fase0/LOOP.md", "fase0/RUN_IN_SESSION.md",
          "insumos/metodologia_torre_de_control_amoble.md", "insumos/monitoreo_actual/mapeo_monitoreo_uandes_4dic.md",
          "herramientas/qa_referencias.py", "herramientas/revisar_kpi.py", "herramientas/puntuar_tablero.py",
          "herramientas/xmr.py", "herramientas/lint_procedimiento.py"}


def existe(ref):
    ref = re.sub(r"[.,;:)]+$", "", ref)
    if any(c in ref for c in "*<>{}"):
        base = re.split(r"[*<{]", ref)[0].rsplit("/", 1)[0]
        return (RAIZ / base).exists() if base else True
    return (RAIZ / ref).exists()


def clase(ref):
    if existe(ref):
        return "OK"
    if ref.startswith(F0):
        return "LA_CREA_F0"
    if ref.startswith(F1):
        return "LA_CREA_F1"
    return "ROTA"


def main():
    rotas, prohibidas, otros = [], [], []
    for p in sorted(RAIZ.rglob("*")):
        rel = p.relative_to(RAIZ).as_posix()
        if not p.is_file() or p.suffix not in TEXTO or rel.startswith(".git/") or any(rel.startswith(o) for o in OMITIR):
            continue
        t = p.read_text(errors="ignore")
        for m in RX.finditer(t):
            ref = m.group(1).rstrip(".,;:)")
            if clase(ref) == "ROTA":
                rotas.append(f"{rel}: «{ref}» no existe y nadie la crea")
        for rx, por_que in PROHIBIDAS:
            for m in re.finditer(rx, t):
                linea = t[:m.start()].count("\n") + 1
                if "prohib" in t.splitlines()[linea - 1].lower() or "no usa" in t.splitlines()[linea - 1].lower():
                    continue
                prohibidas.append(f"{rel}:{linea}: «{m.group(0)}» ({por_que})")
    # agentes: skills y herramientas contra la configuración
    cfg = json.loads((RAIZ / ".claude/settings.json").read_text())
    allow, deny = set(cfg["permissions"].get("allow", [])), set(cfg["permissions"].get("deny", []))
    for a in sorted((RAIZ / ".claude/agents").glob("*.md")):
        fm = a.read_text().split("---")[1]
        for s in re.findall(r"^\s+-\s+([\w-]+)\s*$", fm, re.M):
            if s not in SKILLS_DISPONIBLES:
                otros.append(f"{a.name}: skill «{s}» no está en la lista de disponibles")
        tools = re.search(r"^tools:\s*(.+)$", fm, re.M)
        for tl in (tools.group(1).split(",") if tools else []):
            tl = tl.strip()
            if tl.startswith("mcp__"):
                if tl in deny:
                    otros.append(f"{a.name}: usa {tl}, que la configuración niega")
                elif tl not in allow and tl.rsplit("__", 1)[0] not in allow:
                    otros.append(f"{a.name}: usa {tl}, que la configuración no permite (pediría permiso)")
    for x in rotas + prohibidas + otros:
        print("ERROR ", x)
    print(f"{'PASA' if not (rotas or prohibidas or otros) else 'NO PASA'} · {len(rotas)} rutas rotas · "
          f"{len(prohibidas)} menciones prohibidas · {len(otros)} problemas de agentes")
    return 1 if (rotas or prohibidas or otros) else 0


if __name__ == "__main__":
    sys.exit(main())
