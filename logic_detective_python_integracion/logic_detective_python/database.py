import json
import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("logic_detective.sqlite3")


def init():
    with sqlite3.connect(DB) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS bitacora(
          id INTEGER PRIMARY KEY AUTOINCREMENT, caso TEXT, usuario TEXT,
          accion TEXT, fecha DATETIME DEFAULT CURRENT_TIMESTAMP)""")
        # Casos registrados por el usuario: se guardan como JSON y se
        # vuelven a cargar en Prolog cada vez que arranca la app.
        c.execute("""CREATE TABLE IF NOT EXISTS casos_usuario(
          caso TEXT PRIMARY KEY, datos TEXT NOT NULL,
          creado DATETIME DEFAULT CURRENT_TIMESTAMP)""")


def log(caso, usuario, accion):
    with sqlite3.connect(DB) as c:
        c.execute("INSERT INTO bitacora(caso,usuario,accion) VALUES(?,?,?)",
                  (caso, usuario, accion))


def listar(caso):
    with sqlite3.connect(DB) as c:
        c.row_factory = sqlite3.Row
        return [dict(x) for x in c.execute(
            "SELECT * FROM bitacora WHERE caso=? ORDER BY id DESC", (caso,))]


def guardar_caso(caso, datos):
    with sqlite3.connect(DB) as c:
        c.execute("INSERT INTO casos_usuario(caso,datos) VALUES(?,?)",
                  (caso, json.dumps(datos, ensure_ascii=False)))


def casos_usuario():
    with sqlite3.connect(DB) as c:
        return [(caso, json.loads(datos)) for caso, datos in c.execute(
            "SELECT caso,datos FROM casos_usuario ORDER BY creado,caso")]


def es_caso_usuario(caso):
    with sqlite3.connect(DB) as c:
        return c.execute("SELECT 1 FROM casos_usuario WHERE caso=?", (caso,)).fetchone() is not None


def borrar_caso(caso):
    with sqlite3.connect(DB) as c:
        c.execute("DELETE FROM casos_usuario WHERE caso=?", (caso,))
