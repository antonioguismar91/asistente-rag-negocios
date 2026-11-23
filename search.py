"""Prueba rápida del buscador.

Uso:
    python search.py "¿Abrís los sábados por la tarde?"
"""
import sys

import chromadb

from embeddings import embed
from ingest import COLECCION, RUTA_BD


def buscar(pregunta: str, k: int = 3) -> list[tuple[str, dict, float]]:
    """Devuelve los k trozos más parecidos a la pregunta (menor distancia = más parecido)."""
    coleccion = chromadb.PersistentClient(path=RUTA_BD).get_collection(COLECCION)
    res = coleccion.query(query_embeddings=embed([pregunta]), n_results=k)
    return list(zip(res["documents"][0], res["metadatas"][0], res["distances"][0]))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Uso: python search.py "tu pregunta"')
    for texto, meta, distancia in buscar(sys.argv[1]):
        print(f"--- {meta['fuente']} | {meta['seccion']} | distancia {distancia:.3f}")
        print(texto, "\n")
