# TaskManager-DevOps

Sistema web para la gestión de tareas de la empresa TechSolutions, desarrollado aplicando las fases de DevOps con GitHub.

## Funcionalidades

| Código | Funcionalidad | Descripción |
|---|---|---|
| RF01 | Registrar tareas | Agregar nuevas tareas con nombre, descripción y prioridad |
| RF02 | Consultar tareas | Mostrar todas las tareas registradas |
| RF03 | Editar tareas | Modificar la información de una tarea |
| RF04 | Eliminar tareas | Eliminar tareas existentes |
| RF05 | Cambiar estado | Pendiente, En proceso o Terminada |
| RF06 | Asignar prioridad | Alta, Media o Baja |

## Tecnologías

Python 3.12, Flask, SQLite, HTML, CSS y JavaScript, pytest, GitHub Actions y Render.

## Ejecutar en local

```
pip install -r requirements.txt
python app.py
```

La aplicación queda disponible en http://127.0.0.1:5000

## Ejecutar las pruebas

```
pytest -v
```

## API

| Método | Ruta | Uso |
|---|---|---|
| GET | /api/tareas | Consultar tareas |
| POST | /api/tareas | Registrar tarea |
| PUT | /api/tareas/{id} | Editar tarea |
| DELETE | /api/tareas/{id} | Eliminar tarea |
| PATCH | /api/tareas/{id}/estado | Cambiar estado |
| GET | /api/salud | Verificar que el servicio está activo |

## Despliegue

URL pública: https://taskmanager-devops-vc9e.onrender.com

Render, comando de instalación `pip install -r requirements.txt` y comando de inicio `gunicorn app:app`.
