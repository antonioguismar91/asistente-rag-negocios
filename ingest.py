"""Lee los documentos del negocio, los trocea y los guarda en ChromaDB.

Uso:
    python ingest.py                    # usa data/taller_demo
    python ingest.py data/otra_carpeta  # usa otra carpeta de documentos
"""
import re
import sys
from pathlib import Path

import chromadb

from embeddings import embed

CARPETA_DEFECTO = Path("data/taller_demo")
RUTA_BD = "vectorstore"
COLECCION = "negocio"
MAX_CHARS = 700  # tamaño máximo aproximado de cada trozo


def trocear(texto: str, fuente: str) -> list[dict]:
    """Divide por secciones '## ' y, si una sección es larga, por párrafos.

    Cada trozo lleva delante el título de su sección: así el buscador sabe
    de qué trata aunque el párrafo, por sí solo, no lo diga.
    """
    trozos = []
    for seccion in re.split(r"\n(?=## )", texto.strip()):
        seccion = seccion.strip()
        if not seccion:
            continue
        lineas = seccion.splitlines()
        if lineas[0].startswith("#"):
            titulo = lineas[0].lstrip("# ").strip()
            cuerpo = "\n".join(lineas[1:]).strip()
        else:
            titulo, cuerpo = "", seccion
        if not cuerpo:
            continue

        bloque = ""
        for parrafo in cuerpo.split("\n\n"):
            if bloque and len(bloque) + len(parrafo) > MAX_CHARS:
                trozos.append(_nuevo_trozo(titulo, bloque, fuente))
                bloque = ""
            bloque = (bloque + "\n\n" + parrafo).strip()
        if bloque:
            trozos.append(_nuevo_trozo(titulo, bloque, fuente))
    return trozos


def _nuevo_trozo(titulo: str, texto: str, fuente: str) -> dict:
    contenido = f"{titulo}\n{texto}" if titulo else texto
    return {"texto": contenido, "fuente": fuente, "seccion": titulo}


def main(carpeta: Path | None = None) -> None:
    if carpeta is None:
        carpeta = Path(sys.argv[1]) if len(sys.argv) > 1 else CARPETA_DEFECTO
    archivos = sorted(carpeta.glob("*.md"))
    if not archivos:
        sys.exit(f"No hay archivos .md en {carpeta}")

    trozos = []
    for archivo in archivos:
        trozos += trocear(archivo.read_text(encoding="utf-8"), archivo.name)

    cliente = chromadb.PersistentClient(path=RUTA_BD)
    try:
        cliente.delete_collection(COLECCION)  # reconstruimos desde cero
    except Exception:
        pass
    coleccion = cliente.create_collection(COLECCION, metadata={"hnsw:space": "cosine"})

    coleccion.add(
        ids=[f"{t['fuente']}-{i}" for i, t in enumerate(trozos)],
        documents=[t["texto"] for t in trozos],
        embeddings=embed([t["texto"] for t in trozos]),
        metadatas=[{"fuente": t["fuente"], "seccion": t["seccion"]} for t in trozos],
    )
    print(f"Listo: {len(trozos)} trozos de {len(archivos)} documentos guardados en '{RUTA_BD}'.")


if __name__ == "__main__":
    main()
