# py_to_txt

Herramienta ligera para Windows que toma la carpeta de cualquier proyecto en Python, genera un mapa visual de su estructura de directorios y copia todos sus archivos `.py` como `.txt` planos en una única carpeta de salida, sin ensuciar el proyecto original.

## Qué hace

- **No ensucia tus proyectos:** todo se guarda en `output/<NombreProyecto>/` dentro de la carpeta donde reside esta herramienta.
- **Evita colisiones de nombres:** renombra los archivos según su ruta relativa (por ejemplo, `core/utils.py` → `core_utils.txt`).
- **Genera el árbol del proyecto:** crea `estructura_proyecto.txt` con la vista jerárquica de carpetas y archivos.
- **Limpia ejecuciones previas:** si volvés a exportar el mismo proyecto, reemplaza su subcarpeta en `output/` para no dejar archivos viejos.
- **Filtra el ruido:**
  - Ignora por completo: `.venv`, `venv`, `__pycache__`, `.git`, `.idea`, `.vscode`, `node_modules`, `build`, `dist`.
  - Muestra en el árbol sin expandir su contenido: `input`, `output`.
- **Apertura automática:** al finalizar, abre directamente la carpeta de salida en el Explorador de Windows.

## Requisitos

- Windows.
- **Python 3** (usa únicamente la librería estándar: `os`, `shutil`, `sys`, `pathlib`) o **`uv`**. No requiere entorno virtual ni dependencias externas.

## Estructura del repositorio

```text
py_to_txt/
├── py_to_txt.py
├── exportar_py.bat
├── README.md
└── .gitignore