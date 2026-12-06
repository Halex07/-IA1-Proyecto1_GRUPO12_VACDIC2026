"""Alta, baja y restauración de casos registrados por el usuario.

Los hechos se guardan en SQLite (database.casos_usuario) y se vuelven a
asertar en Prolog al arrancar. Python solo valida y normaliza: las
deducciones siguen siendo de Prolog.
"""
import re
import unicodedata

import database
import prolog_service as ps

TIPOS_EVIDENCIA = ("sintoma", "signo", "laboratorio")
MAX_ITEMS = 60


class CasoInvalido(ValueError):
    """Datos mal formados (HTTP 400)."""


class CasoDuplicado(Exception):
    """Ya existe un paciente con ese nombre (HTTP 409)."""


class CasoProtegido(Exception):
    """Los casos de demostración del .pl no se pueden borrar (HTTP 403)."""


# ---------------------------------------------------------------------------
# Normalización: texto libre -> átomo Prolog seguro (a-z, 0-9, _)
# ---------------------------------------------------------------------------
def slug(texto, campo):
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9]+", "_", t).strip("_")
    if not t:
        raise CasoInvalido(f"«{campo}» está vacío o no tiene caracteres válidos.")
    if not t[0].isalpha():
        raise CasoInvalido(f"«{texto}» ({campo}) debe empezar con una letra; "
                           "escribe los números con palabras (p. ej. «tres días»).")
    if len(t) > 60:
        raise CasoInvalido(f"«{campo}» es demasiado largo (máximo 60 caracteres).")
    return t


def _numero(valor, campo, minimo, maximo, entero=False):
    try:
        n = float(valor)
    except (TypeError, ValueError):
        raise CasoInvalido(f"«{campo}» debe ser un número.")
    if not minimo <= n <= maximo:
        raise CasoInvalido(f"«{campo}» debe estar entre {minimo} y {maximo}.")
    if entero:
        if n != int(n):
            raise CasoInvalido(f"«{campo}» debe ser un número entero.")
        return int(n)
    return round(n, 1)


def _lista(data, clave):
    v = data.get(clave) or []
    if not isinstance(v, list):
        raise CasoInvalido(f"«{clave}» debe ser una lista.")
    if len(v) > MAX_ITEMS:
        raise CasoInvalido(f"«{clave}» admite como máximo {MAX_ITEMS} elementos.")
    return v


def _objetos(data, clave, campos, opcionales=()):
    """Lista de objetos con los campos indicados, todos normalizados."""
    out, vistos = [], set()
    for i, item in enumerate(_lista(data, clave), 1):
        if not isinstance(item, dict):
            raise CasoInvalido(f"«{clave}» #{i}: se esperaba un objeto.")
        fila = {}
        for c in campos:
            bruto = item.get(c)
            if (bruto is None or str(bruto).strip() == "") and c in opcionales:
                fila[c] = "sin_interpretacion"
            elif bruto is None or str(bruto).strip() == "":
                raise CasoInvalido(f"«{clave}» #{i}: falta «{c}».")
            else:
                fila[c] = slug(bruto, f"{clave}.{c}")
        clave_fila = tuple(fila.values())
        if clave_fila not in vistos:
            vistos.add(clave_fila)
            out.append(fila)
    return out


def _atomos(data, clave):
    out = []
    for v in _lista(data, clave):
        a = slug(v, clave)
        if a not in out:
            out.append(a)
    return out


def normalizar(data):
    if not isinstance(data, dict):
        raise CasoInvalido("El cuerpo de la petición debe ser un objeto JSON.")
    visible = str(data.get("nombre") or "").strip()
    if not 2 <= len(visible) <= 40:
        raise CasoInvalido("El nombre debe tener entre 2 y 40 caracteres.")
    embarazo = slug(data.get("embarazo") or "no", "embarazo")
    if embarazo not in ("si", "no"):
        raise CasoInvalido("«embarazo» debe ser «si» o «no».")
    evidencias = _objetos(data, "evidencias", ("tipo", "evidencia"))
    for e in evidencias:
        if e["tipo"] not in TIPOS_EVIDENCIA:
            raise CasoInvalido(f"Tipo de evidencia no válido: {e['tipo']} "
                               f"(usa {', '.join(TIPOS_EVIDENCIA)}).")
    motivo = data.get("motivo")
    return {
        "nombre_visible": visible,
        "nombre": slug(visible, "nombre"),
        "edad": _numero(data.get("edad"), "edad", 0, 120, entero=True),
        "peso_kg": _numero(data.get("peso_kg"), "peso_kg", 1, 400),
        "embarazo": embarazo,
        "motivo": slug(motivo, "motivo") if motivo and str(motivo).strip() else None,
        "evidencias": evidencias,
        "antecedentes": _objetos(data, "antecedentes", ("categoria", "valor")),
        "declaraciones": _objetos(data, "declaraciones", ("fuente", "afirmacion", "valor")),
        "pruebas": _objetos(data, "pruebas", ("prueba", "resultado", "interpretacion"),
                            opcionales=("interpretacion",)),
        "alergias": _atomos(data, "alergias"),
        "cronicas": _atomos(data, "cronicas"),
        "medicamentos_actuales": _atomos(data, "medicamentos_actuales"),
    }


# ---------------------------------------------------------------------------
# Carga / descarga de hechos en Prolog (todos los valores ya son átomos seguros)
# ---------------------------------------------------------------------------
def _enfermedades():
    return sorted({str(r["E"]) for r in ps.query("sintoma_caracteristico(E, _)")})


def aplicar(caso, pac, d):
    hechos = [f"paciente({caso}, {pac}, {d['edad']}, {d['peso_kg']:.1f}, {d['embarazo']})"]
    if d["motivo"]:
        hechos.append(f"motivo_consulta({caso}, {d['motivo']})")
    # El motor puntúa todas las enfermedades conocidas como candidatas.
    hechos += [f"enfermedad_candidata({caso}, {e})" for e in _enfermedades()]
    hechos += [f"evidencia({caso}, {e['tipo']}, {e['evidencia']})" for e in d["evidencias"]]
    hechos += [f"antecedente({caso}, {a['categoria']}, {a['valor']})" for a in d["antecedentes"]]
    hechos += [f"declaracion({caso}, {x['fuente']}, {x['afirmacion']}, {x['valor']})"
               for x in d["declaraciones"]]
    hechos += [f"resultado_prueba({caso}, {p['prueba']}, {p['resultado']}, {p['interpretacion']})"
               for p in d["pruebas"]]
    hechos += [f"alergia({pac}, {a})" for a in (d["alergias"] or ["ninguna"])]
    hechos += [f"enfermedad_cronica({pac}, {a})" for a in (d["cronicas"] or ["ninguna"])]
    hechos += [f"medicamento_actual({pac}, {a})" for a in (d["medicamentos_actuales"] or ["ninguno"])]
    try:
        for h in hechos:
            ps.query(f"assertz({h})")
    except Exception:
        quitar(caso, pac)
        raise


def quitar(caso, pac):
    for patron in (f"paciente({caso}, _, _, _, _)", f"motivo_consulta({caso}, _)",
                   f"enfermedad_candidata({caso}, _)", f"evidencia({caso}, _, _)",
                   f"antecedente({caso}, _, _)", f"declaracion({caso}, _, _, _)",
                   f"resultado_prueba({caso}, _, _, _)", f"alergia({pac}, _)",
                   f"enfermedad_cronica({pac}, _)", f"medicamento_actual({pac}, _)"):
        ps.query(f"retractall({patron})")


# ---------------------------------------------------------------------------
# API pública
# ---------------------------------------------------------------------------
def crear(data):
    d = normalizar(data)
    pac = f"paciente_{d['nombre']}"
    with ps._lock:  # alta atómica: dos peticiones no pueden crear el mismo id
        if ps.query(f"paciente(_, {pac}, _, _, _)"):
            raise CasoDuplicado(f"Ya existe un paciente llamado «{d['nombre_visible']}». "
                                "Usa otro nombre (por ejemplo, agrega un apellido).")
        caso, n = f"caso_{d['nombre']}", 2
        while ps.query(f"paciente({caso}, _, _, _, _)"):
            caso, n = f"caso_{d['nombre']}_{n}", n + 1
        aplicar(caso, pac, d)
        try:
            database.guardar_caso(caso, {**d, "caso": caso, "paciente": pac})
        except Exception:
            quitar(caso, pac)
            raise
    return caso


def eliminar(caso):
    c = ps.atom(caso)
    with ps._lock:
        filas = ps.query(f"paciente({c}, P, _, _, _)")
        if not filas:
            raise LookupError(f"Caso inexistente: {c}")
        if not database.es_caso_usuario(c):
            raise CasoProtegido("Los casos de demostración no se pueden eliminar.")
        quitar(c, str(filas[0]["P"]))
        database.borrar_caso(c)


def restaurar():
    """Vuelve a cargar en Prolog los casos guardados en SQLite."""
    n = 0
    for caso, d in database.casos_usuario():
        try:
            if not ps.query(f"paciente({caso}, _, _, _, _)"):
                aplicar(caso, d["paciente"], d)
                n += 1
        except Exception as e:  # una fila dañada no debe impedir arrancar
            print(f"[aviso] no se pudo restaurar {caso}: {e}")
    return n


# ---------------------------------------------------------------------------
# Vocabulario para el formulario (se calcula UNA vez, antes de restaurar los
# casos del usuario, para que sus errores de tipeo no contaminen las sugerencias)
# ---------------------------------------------------------------------------
_vocabulario = None


def _col(goal, var):
    return {str(r[var]) for r in ps.query(goal)}


def construir_vocabulario():
    global _vocabulario
    pruebas = {}
    for r in ps.query("prueba_caracteristica(_, P, R)"):
        pruebas.setdefault(str(r["P"]), set()).add(str(r["R"]))
    for r in ps.query("resultado_prueba(_, P, R, _)"):
        pruebas.setdefault(str(r["P"]), set()).add(str(r["R"]))
    decl = {}
    for r in ps.query("declaracion_evidencia(A, _, V)"):
        decl.setdefault(str(r["A"]), set()).add(str(r["V"]))
    sin = {"ninguna", "ninguno"}
    _vocabulario = {
        "sintomas": sorted(_col("sintoma_caracteristico(_, S)", "S") | _col("evidencia(_, sintoma, S)", "S")),
        "signos": sorted(_col("signo_caracteristico(_, S)", "S") | _col("signo_alarma(S)", "S")
                         | _col("evidencia(_, signo, S)", "S")),
        "laboratorio": sorted(_col("evidencia(_, laboratorio, E)", "E") | _col("criterio_exclusion(_, E)", "E")
                              | {"prueba_dengue_positiva", "plaquetas_disminuidas"}),
        "antecedentes": {
            "categorias": sorted(_col("antecedente(_, C, _)", "C")),
            "valores": sorted(_col("antecedente(_, _, V)", "V") | _col("criterio_riesgo(_, R)", "R")),
        },
        "declaraciones": [{"afirmacion": a, "valores": sorted(v)} for a, v in sorted(decl.items())],
        "pruebas": [{"prueba": p, "resultados": sorted(v)} for p, v in sorted(pruebas.items())],
        "interpretaciones": sorted(_col("resultado_prueba(_, _, _, I)", "I")),
        "alergias": sorted((_col("alergia(_, A)", "A") | _col("principio_alergeno(_, A)", "A")) - sin),
        "cronicas": sorted(_col("enfermedad_cronica(_, E)", "E") - sin),
        "medicamentos": sorted(_col("medicamento(M, _, _, _)", "M") | {"medicamento_sedante"}),
    }


def vocabulario():
    if _vocabulario is None:
        construir_vocabulario()
    return _vocabulario
