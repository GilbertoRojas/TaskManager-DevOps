"""TaskManager: sistema web para la gestion de tareas de TechSolutions."""
import os
import sqlite3

from flask import Flask, g, jsonify, render_template, request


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


    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
