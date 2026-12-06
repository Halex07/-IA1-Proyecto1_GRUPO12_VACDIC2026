import os
from functools import wraps
from flask import Flask, jsonify, render_template, request
import prolog_service as ps
import database
import casos as gestor

app = Flask(__name__)
database.init()
ps.cargar()  # falla al arrancar (no en la primera consulta) si falta el .pl o SWI-Prolog
gestor.construir_vocabulario()  # antes de restaurar, para no mezclar datos del usuario
RESTAURADOS = gestor.restaurar()


def log(caso, accion):
    database.log(caso, "usuario_demo", accion)


def api(accion):
    """Decorador: registra en bitácora y convierte errores en JSON."""
    def deco(fn):
        @wraps(fn)
        def wrapper(caso):
            try:
                data = fn(caso)
                log(caso, accion)
                return jsonify(data)
            except (ValueError, LookupError) as e:
                return jsonify({"error": str(e)}), 404
        return wrapper
    return deco


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify({"estado": "ok", "motor": "SWI-Prolog/PySwip"})


@app.get("/api/casos")
def casos():
    return jsonify({"casos": ps.casos()})


@app.post("/api/casos")
def crear_caso():
    try:
        caso = gestor.crear(request.get_json(silent=True))
    except gestor.CasoInvalido as e:
        return jsonify({"error": str(e)}), 400
    except gestor.CasoDuplicado as e:
        return jsonify({"error": str(e)}), 409
    log(caso, "crear_caso")
    return jsonify({"caso": caso, "diagnostico_final": ps.diagnostico_final(caso)}), 201


@app.delete("/api/casos/<caso>")
def eliminar_caso(caso):
    try:
        gestor.eliminar(caso)
    except (ValueError, LookupError) as e:
        return jsonify({"error": str(e)}), 404
    except gestor.CasoProtegido as e:
        return jsonify({"error": str(e)}), 403
    log(caso, "eliminar_caso")
    return jsonify({"eliminado": caso})


@app.get("/api/vocabulario")
def vocabulario():
    return jsonify(gestor.vocabulario())


@app.get("/api/casos/<caso>/investigacion")
@api("consultar_investigacion")
def investigacion(caso):
    return {"paciente": ps.paciente(caso), "evidencias": ps.evidencias(caso),
            "antecedentes": ps.antecedentes(caso),
            "declaraciones": ps.declaraciones(caso), "pruebas": ps.pruebas(caso),
            "pista": ps.pista(caso),
            "personalizado": database.es_caso_usuario(caso)}


@app.get("/api/casos/<caso>/diagnostico")
@api("consultar_diagnostico")
def diagnostico(caso):
    ps.paciente(caso)  # valida que el caso exista
    return {"evaluacion": ps.diagnosticos(caso),
            "diagnostico_final": ps.diagnostico_final(caso),
            "contradicciones": ps.contradicciones(caso)}


@app.get("/api/casos/<caso>/medicamentos")
@api("consultar_medicamentos")
def medicamentos(caso):
    ps.paciente(caso)
    final = ps.diagnostico_final(caso)
    e = final["enfermedad"]
    return {"diagnostico": final,
            "referencia_medica": ps.referencia_medica(caso),
            "seguros": ps.medicamentos_seguros(caso, e) if e != "requiere_evaluacion_medica" else [],
            "descartados": ps.medicamentos_descartados(caso)}


@app.get("/api/medicamentos")
def medicamentos_catalogo():
    return jsonify({"medicamentos": ps.catalogo()})


@app.get("/api/casos/<caso>/bitacora")
def bitacora(caso):
    try:
        ps.paciente(caso)
        return jsonify({"bitacora": database.listar(caso)})
    except (ValueError, LookupError) as e:
        return jsonify({"error": str(e)}), 404


@app.errorhandler(Exception)
def error_general(e):
    from werkzeug.exceptions import HTTPException
    if isinstance(e, HTTPException):
        return jsonify({"error": e.description}), e.code
    return jsonify({"error": f"{type(e).__name__}: {e}"}), 500


if __name__ == "__main__":
    # use_reloader=False evita cargar el motor Prolog dos veces.
    app.run(host="127.0.0.1", port=5000,
            debug=os.getenv("FLASK_DEBUG") == "1", use_reloader=False)
