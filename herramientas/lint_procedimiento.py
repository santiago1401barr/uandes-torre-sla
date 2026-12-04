#!/usr/bin/env python3
"""Revisor de playbooks y runbooks en Markdown.

Terminología (AWS Well-Architected, OPS07-BP03 y BP04):
  - Playbook: guía de investigación. Síntoma conocido, causa desconocida. Lleva un árbol de
    decisión cuyos nodos se comprueban con evidencia y deriva a runbooks.
  - Runbook: procedimiento determinista para corregir una causa ya confirmada. Pasos con
    resultado esperado, rollback y límite de reintentos. Es lo que se automatiza.

El tipo se detecta por el campo «Tipo» del control documental, por el prefijo del ID (PB- o
RB-) o se fuerza con --tipo. Un documento que diagnostica y corrige a la vez es dos documentos:
el revisor lo señala.

Pasar el revisor NO valida un procedimiento. Solo descarta defectos evidentes; la validación real
es que alguien distinto del autor lo ejecute en un entorno de prueba (para un playbook,
inyectando el fallo que dice diagnosticar).

Uso:
    python lint_procedimiento.py archivo.md [otro.md ...] [--tipo playbook|runbook]
                                 [--json] [--hoy AAAA-MM-DD]

Código de salida: 0 sin errores, 1 si hay al menos un ERROR, 2 si un archivo no se pudo leer.
"""
import argparse
import datetime as dt
import json
import re
import sys
import unicodedata


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


# ── Secciones obligatorias por tipo: nombre visible → claves aceptadas en el encabezado ──
COMUNES = {
    "Control documental": ["control documental"],
    "Propósito": ["proposito"],
    "Permisos y herramientas": ["permisos", "precondiciones"],
    "Condiciones de parada": ["condiciones de parada", "detener si", "parada"],
    "Escalamiento": ["escalamiento"],
}
PLAYBOOK = {
    "Criterios de entrada": ["criterios de entrada", "activacion"],
    "Impacto y severidad": ["impacto"],
    "Respuesta inicial": ["respuesta inicial", "primeros"],
    "Contención": ["contencion"],
    "Diagnóstico": ["diagnostico"],
    "Remediación": ["remediacion"],
    "Verificación": ["verificacion", "recuperacion"],
    "Cierre": ["cierre"],
}
RUNBOOK = {
    "Causa que lo activa": ["causa", "criterios de entrada"],
    "Riesgos": ["riesgos"],
    "Pasos": ["pasos", "procedimiento", "ejecucion"],
    "Verificación": ["verificacion"],
    "Rollback": ["rollback", "reversion", "vuelta atras"],
}

CONTROL_FIELDS = ["id", "tipo", "propietario", "version", "estado", "ultima validacion"]
VALID_STATES = {"borrador", "en revision", "probado", "aprobado", "retirado"}
CATEGORIAS = {"disponibilidad", "errores de aplicacion", "integracion y api", "rendimiento",
              "datos y consistencia", "seguridad y autenticacion", "automatizacion y colas",
              "infraestructura y cuotas"}

VAGUE = [
    r"revis\w* y solucion\w*", r"solucionar el problema", r"arreglar(lo)?\b",
    r"verificar que todo (este|funcione) bien", r"segun corresponda", r"hacer lo necesario",
    r"a quien corresponda", r"lo que sea necesario", r"si es necesario\b", r"investigar el problema",
]
SECRET_PATTERNS = [
    r"(?i)\b(api[_-]?key|token|secret|password|passwd|contrasena|bearer)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-\.]{12,}",
    r"\bpat-(na|eu)\d-[0-9a-f\-]{20,}",          # tokens de app privada de HubSpot
    r"\bsk-[A-Za-z0-9]{20,}",
    r"\bAKIA[0-9A-Z]{16}\b",
    r"-----BEGIN (RSA |EC )?PRIVATE KEY-----",
]
DESTRUCTIVE = (r"\b(borra\w*|elimina\w*|delete|drop|truncate|fusiona\w*|merge|reinici\w*|restart|kill|"
               r"termin\w* sesion|sobrescrib\w*|reprocesa\w*)\b")


def split_sections(text):
    out, cur_title, cur_level, buf = [], None, 0, []
    for line in text.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m and not line.startswith("#!"):
            if cur_title is not None:
                out.append((cur_level, cur_title, "\n".join(buf)))
            cur_level, cur_title, buf = len(m.group(1)), m.group(2).strip(), []
        else:
            buf.append(line)
    if cur_title is not None:
        out.append((cur_level, cur_title, "\n".join(buf)))
    return out


def find_section(sections, keys):
    for _, title, body in sections:
        t = norm(title)
        if any(k in t for k in keys):
            return title, body
    return None, None


def parse_table(body):
    rows = [l for l in body.splitlines() if l.strip().startswith("|")]
    if len(rows) < 2:
        return None, []
    header = [norm(c) for c in rows[0].strip().strip("|").split("|")]
    data = []
    for r in rows[2:]:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        if any(cells):
            data.append(cells)
    return header, data


def col_index(header, keys):
    for i, h in enumerate(header):
        if any(k in h for k in keys):
            return i
    return None


def cell(row, i):
    return row[i] if i is not None and i < len(row) else ""


def control_fields(sections):
    _, body = find_section(sections, ["control documental"])
    fields = {}
    for l in (body or "").splitlines():
        m = re.match(r"^\s*[-*]\s*([^:]+):\s*(.*)$", l)
        if m:
            fields[norm(m.group(1))] = m.group(2).strip()
    return body, fields


def field(fields, prefix):
    return next((v for k, v in fields.items() if k.startswith(prefix)), "")


def detectar_tipo(text, sections, forzado):
    if forzado:
        return forzado, "forzado por --tipo"
    _, fields = control_fields(sections)
    t = norm(field(fields, "tipo"))
    if t.startswith("playbook"):
        return "playbook", "campo Tipo"
    if t.startswith("runbook"):
        return "runbook", "campo Tipo"
    ident = field(fields, "id") or (sections[0][1] if sections else "")
    if re.search(r"\bPB-", ident, re.I):
        return "playbook", "prefijo PB- del ID"
    if re.search(r"\bRB-", ident, re.I):
        return "runbook", "prefijo RB- del ID"
    return None, "sin campo Tipo ni prefijo PB-/RB-"


def lint(text, today, tipo_forzado=None):
    findings = []

    def add(level, rule, msg, line=None):
        findings.append({"nivel": level, "regla": rule, "mensaje": msg, "linea": line})

    sections = split_sections(text)
    if not sections:
        add("ERROR", "estructura", "El archivo no tiene encabezados Markdown: no parece un procedimiento.")
        return findings, None

    tipo, origen = detectar_tipo(text, sections, tipo_forzado)
    if tipo is None:
        add("ERROR", "tipo", "No se pudo determinar si es playbook o runbook (" + origen + "). "
            "Agregá «Tipo: playbook | runbook» al control documental o usá un ID PB-/RB-.")
        return findings, None

    # 1. Secciones obligatorias
    requeridas = dict(COMUNES, **(PLAYBOOK if tipo == "playbook" else RUNBOOK))
    for name, keys in requeridas.items():
        title, body = find_section(sections, keys)
        if title is None:
            add("ERROR", "seccion-faltante", f"Falta la sección «{name}» (obligatoria en un {tipo}).")
        elif not re.sub(r"[\s\-|:]", "", body):
            add("ERROR", "seccion-vacia", f"La sección «{title}» está vacía.")

    # 2. Control documental y ciclo de vida
    body, fields = control_fields(sections)
    if body is not None:
        for f in CONTROL_FIELDS:
            if not field(fields, f):
                add("ERROR", "control-documental", f"El campo «{f}» del control documental está vacío o falta.")
        estado = norm(field(fields, "estado"))
        if estado and estado not in VALID_STATES:
            add("AVISO", "estado", f"Estado «{estado}» fuera de borrador | en revisión | probado | aprobado | retirado.")
        if estado == "retirado":
            add("AVISO", "retirado", "Procedimiento retirado: sacalo de la biblioteca activa y de los enlaces de las alertas.")
        uv = field(fields, "ultima validacion")
        m = re.search(r"(\d{4}-\d{2}-\d{2})", uv)
        if m and (today - dt.date.fromisoformat(m.group(1))).days > 180:
            add("AVISO", "vigencia", f"Última validación hace {(today - dt.date.fromisoformat(m.group(1))).days} días: revalidar.")
        m = re.search(r"(\d{4}-\d{2}-\d{2})", field(fields, "proxima revision"))
        if m and dt.date.fromisoformat(m.group(1)) < today:
            add("AVISO", "vigencia", f"La próxima revisión ({m.group(1)}) ya venció.")
        if estado == "aprobado" and not uv:
            add("ERROR", "vigencia", "Estado «aprobado» sin fecha de última validación.")
        if not field(fields, "origen"):
            add("AVISO", "origen", "No declara su origen (incidente, RCA o simulacro que lo justificó).")

    if tipo == "playbook":
        _lint_playbook(sections, fields, add)
    else:
        _lint_runbook(sections, fields, text, add)

    _lint_comun(text, sections, add)
    return findings, f"{tipo} ({origen})"


def _lint_playbook(sections, fields, add):
    # Categoría de síntoma: enlaza el playbook con la taxonomía de alertas
    cat = norm(field(fields, "categoria"))
    if not cat:
        add("AVISO", "categoria", "Falta «Categoría de síntoma»: sin ella ninguna alerta sabe que debe enlazar a este playbook.")
    elif not any(c in cat for c in CATEGORIAS):
        add("AVISO", "categoria", f"Categoría «{cat}» fuera de la taxonomía (ver references/taxonomia-de-sintomas.md).")

    # Árbol de decisión: cada nodo comprobable, las dos ramas definidas, y una salida a escalamiento
    _, body = find_section(sections, ["diagnostico"])
    if body is not None:
        header, rows = parse_table(body)
        if header is None:
            add("ERROR", "arbol", "El diagnóstico no es un árbol en tabla. Usá columnas Paso | Comprobación | Si sí | Si no.")
        elif not rows:
            add("ERROR", "arbol", "El árbol de decisión no tiene nodos.")
        else:
            ic = col_index(header, ["comprobacion", "consulta", "accion exacta", "condicion"])
            isi = col_index(header, ["si si", "si coincide"])
            ino = col_index(header, ["si no"])
            if ic is None or isi is None or ino is None:
                add("ERROR", "arbol", "Al árbol le faltan columnas: necesita comprobación, «si sí» y «si no».")
            else:
                for n, r in enumerate(rows, 1):
                    if not cell(r, ic):
                        add("ERROR", "nodo-sin-comprobacion", f"Nodo {n}: sin comprobación concreta (consulta, métrica o prueba).")
                    for col, nombre in ((isi, "si sí"), (ino, "si no")):
                        if not cell(r, col):
                            add("ERROR", "callejon-sin-salida", f"Nodo {n}: la rama «{nombre}» está vacía. Ninguna rama termina sin instrucción.")
                todo = norm(" ".join(" ".join(r) for r in rows))
                if "escal" not in todo:
                    add("ERROR", "sin-escalamiento", "Ninguna rama del árbol escala. Si nada calza, se preserva la evidencia y se escala.")
                if not re.search(r"\bRB-", " ".join(" ".join(r) for r in rows)) and "runbook" not in todo:
                    add("AVISO", "arbol-sin-runbook", "Ninguna rama del árbol deriva a un runbook.")

    # Remediación: deriva a runbooks, no ejecuta pasos
    _, body = find_section(sections, ["remediacion"])
    if body is not None and not re.search(r"\bRB-", body) and "runbook" not in norm(body):
        add("ERROR", "remediacion-sin-runbook", "La remediación no enlaza a ningún runbook. El playbook diagnostica; la corrección vive en el runbook.")

    # Contención: rollback por opción y preservación de evidencia
    _, body = find_section(sections, ["contencion"])
    if body is not None:
        header, rows = parse_table(body)
        if header is not None:
            irb = col_index(header, ["rollback", "reversion"])
            for n, r in enumerate(rows, 1):
                if not cell(r, irb):
                    add("ERROR", "sin-rollback", f"Contención, opción {n}: sin forma de revertirla.")
        if not re.search(r"preserv|evidencia|captur", norm(body)):
            add("AVISO", "contencion-sin-evidencia", "La contención no dice qué evidencia preservar antes de actuar.")
        if re.search(DESTRUCTIVE, norm(body)) and "aprob" not in norm(body):
            add("AVISO", "contencion-destructiva", "La contención incluye una acción destructiva (reiniciar, borrar, reprocesar…) sin aprobación declarada. Reiniciar no es seguro por defecto.")

    # Verificación: ventana de observación
    _, body = find_section(sections, ["verificacion", "recuperacion"])
    if body is not None and "ventana" not in norm(body):
        add("AVISO", "sin-ventana", "La verificación no fija ventana de observación: el cierre prematuro produce alertas que reaparecen.")


def _lint_runbook(sections, fields, text, add):
    # Un runbook no investiga: si trae un árbol con bifurcaciones de diagnóstico, es un playbook mezclado
    _, body = find_section(sections, ["diagnostico"])
    if body is not None:
        header, rows = parse_table(body)
        if header is not None and rows and col_index(header, ["si no", "si si", "si coincide"]) is not None:
            add("AVISO", "mezcla-diagnostico", "El runbook contiene un árbol de diagnóstico. Separalo: el diagnóstico va a un playbook y el runbook arranca con la causa confirmada.")

    if not re.search(r"\bPB-", text) and "playbook" not in norm(field(fields, "playbook")):
        add("AVISO", "sin-playbook", "No indica qué playbook lo invoca: sin eso, nadie llega a este runbook desde una alerta.")

    # Pasos: cada uno con resultado esperado
    _, body = find_section(sections, ["pasos", "procedimiento", "ejecucion"])
    if body is not None:
        header, rows = parse_table(body)
        if header is not None:
            ie = col_index(header, ["esperado", "resultado"])
            if not rows:
                add("ERROR", "pasos", "La tabla de pasos está vacía.")
            for n, r in enumerate(rows, 1):
                if not cell(r, ie):
                    add("ERROR", "paso-sin-esperado", f"Paso {n}: sin resultado esperado.")
        else:
            pasos = re.findall(r"^\s*\d+\.\s+\S", body, re.M)
            if not pasos:
                add("ERROR", "pasos", "Los pasos no están numerados ni en tabla.")
            elif not re.search(r"esperad|resultado|deberia ver|debe mostrar", norm(body)):
                add("AVISO", "paso-sin-esperado", "Los pasos no indican el resultado esperado de cada uno.")

    # Rollback: sección con contenido o declaración explícita de irreversibilidad con aprobación
    _, body = find_section(sections, ["rollback", "reversion", "vuelta atras"])
    if body is not None:
        nb = norm(body)
        if re.search(r"no reversible|irreversible|sin rollback", nb) and "aprob" not in nb:
            add("ERROR", "irreversible-sin-aprobacion", "Declara que no es reversible pero no exige aprobación.")

    # Destructivas sin aprobación declarada en riesgos
    _, body = find_section(sections, ["riesgos"])
    if re.search(DESTRUCTIVE, norm(text)):
        ok = False
        if body is not None:
            header, rows = parse_table(body)
            if header is not None:
                ia = col_index(header, ["aprobacion"])
                ok = ia is not None and any(cell(r, ia) for r in rows)
            else:
                ok = "aprob" in norm(body)
        if not ok:
            add("ERROR", "destructiva-sin-aprobacion", "Hay acciones destructivas (borrar, fusionar, reiniciar, reprocesar…) y los riesgos no declaran su aprobación.")

    if not re.search(r"(maximo de (re)?intentos|reintentos?\s*(maximo|max)|\bmax\w*\s+\d+\s+(re)?intentos|intentos maximos|\d+\s+(re)?intentos)", norm(text)):
        add("AVISO", "reintentos", "No se declara un máximo de reintentos.")
    if not re.search(r"idempot", norm(text)):
        add("AVISO", "idempotencia", "No dice si es idempotente. Si se ejecuta dos veces, ¿qué pasa?")


def _lint_comun(text, sections, add):
    for i, line in enumerate(text.splitlines(), 1):
        nl = norm(line)
        for p in VAGUE:
            if re.search(p, nl):
                add("AVISO", "paso-vago", f"Frase vaga: «{line.strip()[:80]}». Reemplazala por acción exacta y resultado esperado.", i)
                break
        for p in SECRET_PATTERNS:
            if re.search(p, line):
                add("ERROR", "secreto", "Posible secreto embebido. Usá el gestor de secretos y referencialo por nombre.", i)
                break
    in_code = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code and re.search(DESTRUCTIVE, norm(line)) and not re.search(r"(prod|staging|sandbox|dev\b|\$\{?env|entorno)", norm(line)):
            add("AVISO", "entorno", f"Comando destructivo sin entorno visible: «{line.strip()[:80]}».", i)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archivos", nargs="+")
    ap.add_argument("--tipo", choices=["playbook", "runbook"], help="fuerza el tipo en vez de detectarlo")
    ap.add_argument("--json", action="store_true", help="salida en JSON")
    ap.add_argument("--hoy", help="fecha de referencia AAAA-MM-DD (por defecto, hoy)")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.hoy) if a.hoy else dt.date.today()

    report, worst = {}, 0
    for path in a.archivos:
        try:
            text = open(path, encoding="utf-8").read()
        except OSError as e:
            report[path] = {"tipo": None, "hallazgos": [{"nivel": "ERROR", "regla": "lectura", "mensaje": str(e), "linea": None}]}
            worst = 2
            continue
        f, tipo = lint(text, today, a.tipo)
        report[path] = {"tipo": tipo, "hallazgos": f}
        if any(x["nivel"] == "ERROR" for x in f) and worst < 1:
            worst = 1

    if a.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for path, r in report.items():
            f = r["hallazgos"]
            e = sum(x["nivel"] == "ERROR" for x in f)
            w = sum(x["nivel"] == "AVISO" for x in f)
            print(f"\n{path} — {r['tipo'] or 'tipo desconocido'}: {e} errores, {w} avisos")
            for x in sorted(f, key=lambda x: (x["nivel"] != "ERROR", x["linea"] or 0)):
                loc = f" (línea {x['linea']})" if x["linea"] else ""
                print(f"  [{x['nivel']}] {x['regla']}{loc}: {x['mensaje']}")
            if not f:
                print("  Sin hallazgos. Pasar el revisor no valida el procedimiento: probalo con alguien distinto del autor.")
    sys.exit(worst)


if __name__ == "__main__":
    main()
