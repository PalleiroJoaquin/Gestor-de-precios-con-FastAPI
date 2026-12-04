🏷️ Gestor de Precios — API REST con FastAPI

Una API REST simple, moderna y profesional para gestionar productos, precios y aumentos masivos.  
Hecha con **FastAPI + SQLModel + SQLite**, ideal como backend base para cualquier sistema comercial.

No es contabilidad, no es un ERP gigante.  
Es una API clara, rápida y útil para automatizar tareas comunes en negocios que manejan productos.

---

## 🚀 Características principales

- ➕ **Crear productos** (nombre, categoría, costo y precio)
- 📄 **Listar / buscar productos** por nombre
- ✏️ **Actualizar productos** con historial automático si cambia el precio
- ❌ **Eliminar productos**
- 📈 **Aumentar precios masivamente** por categoría o a todo el catálogo
- 🧪 **Simular aumentos** sin escribir precios ni historial
- 🕒 **Historial completo de cambios** (precio anterior, nuevo, motivo)
- 🗂️ **Documentación automática Swagger** con `/docs`

---

## 🧠 Tecnologías utilizadas

- **FastAPI** — Framework moderno para APIs
- **SQLModel** — ORM basado en SQLAlchemy + Pydantic
- **SQLite** — Base de datos liviana y portable
- **Uvicorn** — Servidor ASGI rápido

---

## Arranque local

Cloná el repositorio (o descomprimí una copia) y abrí una terminal en la carpeta del proyecto. Con Python 3.12:

```bash
python -m venv .venv
```

Activá el entorno:

- Windows (PowerShell): `.\.venv\Scripts\Activate.ps1`
- Linux/macOS: `source .venv/bin/activate`

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Abrí [Swagger](http://127.0.0.1:8000/docs). La primera ejecución crea una base SQLite
vacía en el directorio desde el que arranques la API si no hay una base allí.

## Prueba automatizada

Después de instalar las dependencias, ejecutá `python prueba_api.py` en otra terminal
con el mismo entorno. La prueba inicia Uvicorn en un puerto local libre y usa una
base temporal: no toca tus datos. Comprueba el arranque, Swagger, la búsqueda y el
aumento por categoría, con y sin simulación.

## Corrección de arranque

En `main.py` se eliminaron los marcadores de tres conflictos de Git, conservando
el buscador por nombre y la simulación de aumentos.

- Búsqueda: `GET /products/search?name=mate`.
- Simulación: `POST /products/increase?dry_run=true`. No escribe en la base.
- Aumento real: `POST /products/increase`. Modifica los precios afectados y registra su historial.

Las pruebas también detectaron que la versión actual de SQLModel rechaza fechas sin
zona horaria al crear productos. Esta copia guarda los timestamps en UTC explícito
al crear o actualizar productos y al registrar el historial.

Verificado con Python 3.12.16, FastAPI 0.165.1, Uvicorn 0.55.0 y SQLModel 0.0.50,
sobre una base SQLite nueva. No se modificó ni se probó la base preexistente.
