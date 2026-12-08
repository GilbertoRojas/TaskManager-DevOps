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


def test_cp01_registrar_tarea(cliente):
    respuesta = registrar(cliente)
    assert respuesta.status_code == 201
    datos = respuesta.get_json()
    assert datos["mensaje"] == "Tarea registrada correctamente"
    assert datos["tarea"]["nombre"] == "Elaborar documentacion"
    assert datos["tarea"]["estado"] == "Pendiente"


def test_cp02_registrar_tarea_sin_nombre(cliente):
    respuesta = cliente.post("/api/tareas", json={"nombre": "  ", "descripcion": "x"})
    assert respuesta.status_code == 400
    assert "obligatorio" in respuesta.get_json()["error"]


def test_cp03_consultar_tareas(cliente):
    registrar(cliente, "Tarea uno")
    registrar(cliente, "Tarea dos")
    tareas = cliente.get("/api/tareas").get_json()
    assert [t["nombre"] for t in tareas] == ["Tarea uno", "Tarea dos"]


def test_cp04_editar_tarea(cliente):
    tarea_id = registrar(cliente).get_json()["tarea"]["id"]
    respuesta = cliente.put(f"/api/tareas/{tarea_id}", json={"nombre": "Documentacion final"})
    assert respuesta.status_code == 200
    assert cliente.get("/api/tareas").get_json()[0]["nombre"] == "Documentacion final"


def test_cp05_eliminar_tarea(cliente):
    tarea_id = registrar(cliente).get_json()["tarea"]["id"]
    assert cliente.delete(f"/api/tareas/{tarea_id}").status_code == 200
    assert cliente.get("/api/tareas").get_json() == []


def test_cp06_cambiar_estado(cliente):
    tarea_id = registrar(cliente).get_json()["tarea"]["id"]
    respuesta = cliente.patch(f"/api/tareas/{tarea_id}/estado", json={"estado": "En proceso"})
    assert respuesta.status_code == 200
    assert cliente.get("/api/tareas").get_json()[0]["estado"] == "En proceso"
    invalido = cliente.patch(f"/api/tareas/{tarea_id}/estado", json={"estado": "Archivada"})
    assert invalido.status_code == 400


def test_cp07_seleccionar_prioridad(cliente):
    datos = registrar(cliente, prioridad="Baja").get_json()
    assert datos["tarea"]["prioridad"] == "Baja"
    assert registrar(cliente, prioridad="Urgente").status_code == 400
