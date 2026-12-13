import re
from threading import RLock
from pyswip import Prolog
from config import PROLOG_FILE

_atom_re = re.compile(r"^[a-z][a-z0-9_]*$")
_lock = RLock()
_engine = Prolog()
_loaded = False


def atom(value):
    value = str(value)
    if not _atom_re.fullmatch(value):
        raise ValueError(f"Identificador no válido: {value}")
    return value


def cargar():
    """Carga el archivo Prolog una sola vez (se llama al arrancar la app)."""
    global _loaded
    with _lock:
        if not _loaded:
            if not PROLOG_FILE.exists():
                raise FileNotFoundError(f"No se encontró {PROLOG_FILE}")
            _engine.consult(str(PROLOG_FILE))
            _loaded = True


def query(goal):
    with _lock:
        cargar()
        return list(_engine.query(goal))


# ---------------------------------------------------------------------------
# Conversión de términos Prolog (que pyswip entrega como texto) a estructuras
# ---------------------------------------------------------------------------
def _split_top(s):
    """Separa por comas del nivel superior, respetando paréntesis y comillas."""
    parts, depth, cur, quote = [], 0, "", None
    for ch in s:
        if quote:
            cur += ch
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
            cur += ch
        elif ch == "(":
            depth += 1
            cur += ch
        elif ch == ")":
            depth -= 1
            cur += ch
        elif ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def parse_term(text):
    """'a(b, c(d))' -> {'nombre': 'a', 'args': ['b', {'nombre': 'c', 'args': ['d']}]}"""
    text = str(text).strip()
    m = re.fullmatch(r"(.+?)\((.*)\)", text, re.S)
    if m:
        return {"nombre": m.group(1).strip("'"),
                "args": [parse_term(a) for a in _split_top(m.group(2))]}
    return text.strip("'")


def _flat(t):
    """Texto plano de un término: 'condicion_del_caso(sospecha_dengue)' -> ['sospecha_dengue']"""
    if isinstance(t, dict):
        out = []
        for a in t["args"]:
            out.extend(_flat(a))
        return out
    return [t]


# ---------------------------------------------------------------------------
# Consultas
# ---------------------------------------------------------------------------
def casos():
    return sorted({str(x["Caso"]) for x in query("paciente(Caso, _, _, _, _)")})


def paciente(caso):
    c = atom(caso)
    rows = query(f"paciente({c}, Nombre, Edad, Peso, Embarazo)")
    if not rows:
        raise LookupError(f"Caso inexistente: {c}")
    r = rows[0]
    motivo = query(f"motivo_consulta({c}, M)")
    return {"caso": c, "nombre": str(r["Nombre"]), "edad": int(r["Edad"]),
            "peso_kg": float(r["Peso"]), "embarazo": str(r["Embarazo"]),
            "motivo": str(motivo[0]["M"]) if motivo else None}


def evidencias(caso):
    c = atom(caso)
    return [{"tipo": str(r["T"]), "evidencia": str(r["E"])}
            for r in query(f"evidencia({c}, T, E)")]


def antecedentes(caso):
    c = atom(caso)
    return [{"categoria": str(r["T"]), "valor": str(r["V"])}
            for r in query(f"antecedente({c}, T, V)")]


def declaraciones(caso):
    c = atom(caso)
    return [{"fuente": str(r["F"]), "afirmacion": str(r["A"]), "valor": str(r["V"])}
            for r in query(f"declaracion({c}, F, A, V)")]


def pruebas(caso):
    c = atom(caso)
    return [{"prueba": str(r["P"]), "resultado": str(r["R"]),
             "interpretacion": str(r["I"])}
            for r in query(f"resultado_prueba({c}, P, R, I)")]


def diagnosticos(caso):
    c = atom(caso)
    found = {}
    for r in query(f"enfermedad_candidata({c}, E)"):
        e = str(r["E"])
        if e in found:
            continue
        score = query(f"puntaje_diagnostico({c}, {e}, P)")
        level = query(f"nivel_probabilidad({c}, {e}, N)")
        excluded = query(f"diagnostico_descartado({c}, {e}, R)")
        found[e] = {"enfermedad": e,
                    "puntaje": int(score[0]["P"]) if score else 0,
                    "nivel": str(level[0]["N"]) if level else "sin_evaluar",
                    "descartado": bool(excluded),
                    "razones": sorted({str(x["R"]) for x in excluded})}
    return sorted(found.values(), key=lambda x: x["puntaje"], reverse=True)


def diagnostico_final(caso):
    c = atom(caso)
    rows = query(f"diagnostico_mas_probable({c}, E, P)")
    if rows:
        return {"enfermedad": str(rows[0]["E"]), "puntaje": int(rows[0]["P"])}
    return {"enfermedad": "requiere_evaluacion_medica", "puntaje": 0}


def contradicciones(caso):
    """Devuelve una lista de objetos en lugar de un texto tipo "['...']"."""
    c = atom(caso)
    rows = query(f"lista_contradicciones({c}, L)")
    out = []
    for item in (rows[0]["L"] if rows else []):
        t = parse_term(item)
        if not isinstance(t, dict):
            out.append({"tipo": "otra", "texto": str(item)})
            continue
        a = [_flat(x)[0] if _flat(x) else "" for x in t["args"]]
        if t["nombre"] == "contradiccion_evidencia" and len(a) == 4:
            out.append({"tipo": "evidencia_vs_declaracion", "fuente": a[0],
                        "afirmacion": a[1], "valor": a[2], "evidencia": a[3]})
        elif t["nombre"] == "contradiccion_declaracion" and len(a) == 5:
            out.append({"tipo": "declaracion_vs_declaracion", "afirmacion": a[0],
                        "fuente_1": a[1], "valor_1": a[2],
                        "fuente_2": a[3], "valor_2": a[4]})
        else:
            out.append({"tipo": "otra", "texto": str(item)})
    return out


def medicamentos_seguros(caso, enfermedad):
    c, e = atom(caso), atom(enfermedad)
    return sorted({str(r["M"]) for r in query(f"medicamento_seguro({c}, {e}, M)")})


def medicamentos_descartados(caso):
    """Devuelve [{'medicamento', 'motivo', 'detalle'}] en lugar de "['-(a, b(c))']"."""
    c = atom(caso)
    rows = query(f"lista_medicamentos_descartados({c}, L)")
    out = []
    for item in (rows[0]["L"] if rows else []):
        t = parse_term(item)
        if isinstance(t, dict) and t["nombre"] == "-" and len(t["args"]) == 2:
            med, razon = t["args"]
            if isinstance(razon, dict):
                out.append({"medicamento": _flat(med)[0] if isinstance(med, dict) else med,
                            "motivo": razon["nombre"], "detalle": _flat(razon)})
            else:
                out.append({"medicamento": med if isinstance(med, str) else _flat(med)[0],
                            "motivo": razon, "detalle": []})
        else:
            out.append({"medicamento": str(item), "motivo": "desconocido", "detalle": []})
    return out


def referencia_medica(caso):
    """Explica por qué la lista de medicamentos seguros puede salir vacía."""
    c = atom(caso)
    rows = query(f"requiere_referencia_medica({c}, M)")
    return {"requerida": bool(rows), "motivo": str(rows[0]["M"]) if rows else None}


def catalogo():
    return [{"id": str(r["M"]), "principio_activo": str(r["P"]),
             "indicacion": str(r["I"]), "grupo": str(r["G"])}
            for r in query("medicamento(M, P, I, G)")]


def pista(caso):
    c = atom(caso)
    rows = query(f"pista({c}, T)")
    return str(rows[0]["T"]) if rows else None
