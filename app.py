"""TaskManager: sistema web para la gestion de tareas de TechSolutions."""
import os
import sqlite3

from flask import Flask, g, jsonify, render_template, request

PRIORIDADES = ("Alta", "Media", "Baja")
ESTADOS = ("Pendiente", "En proceso", "Terminada")


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DATABASE"] = db_path or os.environ.get("DATABASE", "tareas.db")
    app.json.ensure_ascii = False

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def cerrar_db(_error):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        with sqlite3.connect(app.config["DATABASE"]) as db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS tareas (
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       nombre TEXT NOT NULL,
                       descripcion TEXT DEFAULT '',
                       prioridad TEXT NOT NULL DEFAULT 'Media',
                       estado TEXT NOT NULL DEFAULT 'Pendiente'
                   )"""
            )

    init_db()

    @app.route("/")
    def inicio():
        return render_template("index.html")

    @app.route("/api/salud")
    def salud():
        return jsonify({"estado": "ok", "servicio": "TaskManager"})

    def validar(datos, parcial=False):
        nombre = (datos.get("nombre") or "").strip()
        if not parcial and not nombre and not datos.get("descripcion"):
            return "El nombre de la tarea es obligatorio"
        if parcial and "nombre" in datos and not nombre:
            return "El nombre de la tarea es obligatorio"
        prioridad = datos.get("prioridad")
        if prioridad is not None and prioridad not in PRIORIDADES:
            return "La prioridad debe ser Alta, Media o Baja"
        return None

    @app.get("/api/tareas")
    def consultar_tareas():
        filas = get_db().execute("SELECT * FROM tareas ORDER BY id").fetchall()
        return jsonify([dict(f) for f in filas])

    @app.post("/api/tareas")
    def registrar_tarea():
        datos = request.get_json(silent=True) or {}
        error = validar(datos)
        if error:
            return jsonify({"error": error}), 400
        db = get_db()
        cursor = db.execute(
            "INSERT INTO tareas (nombre, descripcion, prioridad) VALUES (?, ?, ?)",
            (datos["nombre"].strip(), (datos.get("descripcion") or "").strip(),
             datos.get("prioridad") or "Media"),
        )
        db.commit()
        tarea = db.execute("SELECT * FROM tareas WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return jsonify({"mensaje": "Tarea registrada correctamente", "tarea": dict(tarea)}), 201

    @app.put("/api/tareas/<int:tarea_id>")
    def editar_tarea(tarea_id):
        datos = request.get_json(silent=True) or {}
        error = validar(datos, parcial=True)
        if error:
            return jsonify({"error": error}), 400
        db = get_db()
        tarea = db.execute("SELECT * FROM tareas WHERE id = ?", (tarea_id,)).fetchone()
        if tarea is None:
            return jsonify({"error": "Tarea no encontrada"}), 404
        nuevo = dict(tarea)
        for campo in ("nombre", "descripcion", "prioridad"):
            if campo in datos:
                nuevo[campo] = (datos[campo] or "").strip()
        db.execute(
            "UPDATE tareas SET nombre = ?, descripcion = ?, prioridad = ? WHERE id = ?",
            (nuevo["nombre"], nuevo["descripcion"], nuevo["prioridad"], tarea_id),
        )
        db.commit()
        return jsonify({"mensaje": "Tarea actualizada correctamente", "tarea": nuevo})

    @app.delete("/api/tareas/<int:tarea_id>")
    def eliminar_tarea(tarea_id):
        db = get_db()
        cursor = db.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
        db.commit()
        if cursor.rowcount == 0:
            return jsonify({"error": "Tarea no encontrada"}), 404
        return jsonify({"mensaje": "Tarea eliminada correctamente"})

    @app.patch("/api/tareas/<int:tarea_id>/estado")
    def cambiar_estado(tarea_id):
        estado = (request.get_json(silent=True) or {}).get("estado")
        if estado not in ESTADOS:
            return jsonify({"error": "El estado debe ser Pendiente, En proceso o Terminada"}), 400
        db = get_db()
        cursor = db.execute("UPDATE tareas SET estado = ? WHERE id = ?", (estado, tarea_id))
        db.commit()
        if cursor.rowcount == 0:
            return jsonify({"error": "Tarea no encontrada"}), 404
        return jsonify({"mensaje": "Estado actualizado", "estado": estado})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
