import os
import shutil
import sys
from pathlib import Path

# Se ocultan por completo del árbol y del proceso
CARPETAS_IGNORADAS: set[str] = {
    ".venv",
    "venv",
    "__pycache__",
    ".git",
    ".idea",
    ".vscode",
    "node_modules",
    "build",
    "dist",
}

# Se muestran en el árbol como carpetas, pero no se exploran ni se copian sus archivos
CARPETAS_SIN_EXPANDIR: set[str] = {"input", "output"}


def obtener_carpeta_proyecto(argumentos: list[str]) -> Path:
    """Valida y devuelve la carpeta del proyecto recibida por argumento."""
    if len(argumentos) < 2 or not argumentos[1].strip():
        raise ValueError(
            "No se recibió ninguna carpeta. Usá 'Enviar a' sobre la carpeta de un proyecto."
        )

    ruta_proyecto: Path = Path(argumentos[1]).resolve()

    if not ruta_proyecto.exists():
        raise ValueError(f"La ruta no existe: {ruta_proyecto}")
    if not ruta_proyecto.is_dir():
        raise ValueError(
            f"La ruta debe ser una carpeta, no un archivo: {ruta_proyecto}"
        )
    if not ruta_proyecto.name:
        raise ValueError(
            "No se puede procesar la raíz de un disco entero. Elegí la carpeta del proyecto."
        )

    return ruta_proyecto


def generar_nombre_unico(ruta_archivo: Path, carpeta_raiz: Path) -> str:
    """
    Genera un nombre basado en la ruta relativa para evitar colisiones
    si existen múltiples archivos con el mismo nombre en diferentes carpetas.
    """
    ruta_relativa: Path = ruta_archivo.relative_to(carpeta_raiz)
    nombre_plano: str = str(ruta_relativa.with_suffix("")).replace(os.sep, "_")
    return f"{nombre_plano}.txt"


def construir_arbol_proyecto(ruta_raiz: Path) -> str:
    """
    Genera una representación visual en formato texto del árbol de directorios.
    Muestra las carpetas 'sin expandir' pero no lista su contenido.
    """
    if not ruta_raiz.exists() or not ruta_raiz.is_dir():
        raise ValueError(f"La ruta raíz no es válida: {ruta_raiz}")

    lineas: list[str] = [f"📁 {ruta_raiz.name}/"]

    def recorrer(directorio: Path, prefijo: str = "") -> None:
        try:
            entradas: list[Path] = sorted(
                [e for e in directorio.iterdir() if e.name not in CARPETAS_IGNORADAS],
                key=lambda x: (not x.is_dir(), x.name.lower()),
            )
        except PermissionError:
            return

        total: int = len(entradas)
        for i, entrada in enumerate(entradas):
            es_ultimo: bool = i == total - 1
            conector: str = "└── " if es_ultimo else "├── "
            icono: str = "📁" if entrada.is_dir() else "📄"
            lineas.append(f"{prefijo}{conector}{icono} {entrada.name}")

            if entrada.is_dir() and entrada.name not in CARPETAS_SIN_EXPANDIR:
                extension_prefijo: str = "    " if es_ultimo else "│   "
                recorrer(entrada, prefijo + extension_prefijo)

    recorrer(ruta_raiz)
    return "\n".join(lineas)


def preparar_carpeta_salida(
    carpeta_base_salida: Path, carpeta_proyecto: Path
) -> Path:
    """
    Crea (o limpia si ya existía) la subcarpeta de salida del proyecto
    para evitar que queden archivos viejos de ejecuciones anteriores.
    """
    base_resuelta: Path = carpeta_base_salida.resolve()
    if carpeta_proyecto.is_relative_to(base_resuelta):
        raise ValueError(
            "No se puede exportar una carpeta que ya está dentro de 'output'."
        )

    base_resuelta.mkdir(parents=True, exist_ok=True)
    carpeta_salida: Path = (base_resuelta / carpeta_proyecto.name).resolve()

    if carpeta_salida.parent != base_resuelta:
        raise ValueError(
            f"Nombre de proyecto no válido para salida: {carpeta_proyecto.name}"
        )

    if carpeta_salida.exists():
        shutil.rmtree(carpeta_salida)

    carpeta_salida.mkdir(parents=True, exist_ok=True)
    return carpeta_salida


def recolectar_scripts_en_salida(
    carpeta_raiz: Path, nombre_carpeta_salida: str = "output"
) -> Path:
    """
    Busca archivos .py recursivamente en carpeta_raiz, los copia como .txt
    dentro de <carpeta_del_script>/<nombre_carpeta_salida>/<nombre_proyecto>/
    y genera un archivo con la estructura del proyecto.
    """
    script_actual: Path = Path(__file__).resolve()
    carpeta_base_salida: Path = script_actual.parent / nombre_carpeta_salida
    carpeta_salida: Path = preparar_carpeta_salida(carpeta_base_salida, carpeta_raiz)

    # 1. Generar la estructura visual y guardarla
    estructura_texto: str = construir_arbol_proyecto(carpeta_raiz)
    ruta_estructura: Path = carpeta_salida / "estructura_proyecto.txt"
    ruta_estructura.write_text(estructura_texto, encoding="utf-8")
    print(f"Mapa del proyecto guardado en: {ruta_estructura.name}\n")

    copiados: int = 0

    # 2. Recolección y copia de scripts
    for root, dirs, files in os.walk(carpeta_raiz):
        dirs[:] = [
            d
            for d in dirs
            if d not in CARPETAS_IGNORADAS and d not in CARPETAS_SIN_EXPANDIR
        ]

        for archivo in files:
            if not archivo.endswith(".py"):
                continue

            ruta_original: Path = (Path(root) / archivo).resolve()

            if ruta_original == script_actual:
                continue

            nuevo_nombre: str = generar_nombre_unico(ruta_original, carpeta_raiz)
            ruta_copia: Path = carpeta_salida / nuevo_nombre

            shutil.copy2(ruta_original, ruta_copia)
            print(f"Copiado: {nuevo_nombre}")
            copiados += 1

    print(
        f"\nProceso finalizado. Estructura y {copiados} copias creadas en:\n{carpeta_salida}"
    )
    return carpeta_salida


def main() -> None:
    try:
        carpeta_proyecto: Path = obtener_carpeta_proyecto(sys.argv)
        carpeta_salida: Path = recolectar_scripts_en_salida(carpeta_proyecto)

        if hasattr(os, "startfile"):
            os.startfile(carpeta_salida)
    except Exception as error:
        print(f"\nError: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()