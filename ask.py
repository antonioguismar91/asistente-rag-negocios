"""Pregunta al asistente desde la terminal.

Uso:
    python ask.py "¿Abrís los sábados por la tarde?"
"""
import sys

from rag import responder

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Uso: python ask.py "tu pregunta"')
    resultado = responder(" ".join(sys.argv[1:]))
    print("\n" + resultado["respuesta"])
    if resultado["fuentes"]:
        print("\nDocumentos consultados:", ", ".join(resultado["fuentes"]))
