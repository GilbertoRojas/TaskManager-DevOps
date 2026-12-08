"""Pruebas unitarias de TaskManager (casos CP01 a CP07)."""
import pytest

from app import create_app


@pytest.fixture
def cliente(tmp_path):
    app = create_app(str(tmp_path / "prueba.db"))
    app.config["TESTING"] = True
    return app.test_client()


def registrar(cliente, nombre="Elaborar documentacion", prioridad="Alta"):
    return cliente.post("/api/tareas", json={
        "nombre": nombre, "descripcion": "Manual de usuario", "prioridad": prioridad})


def test_salud(cliente):
    respuesta = cliente.get("/api/salud")
    assert respuesta.status_code == 200
    assert respuesta.get_json()["estado"] == "ok"
