"""Embeddings multilingües en local: sin API key y sin coste."""
from functools import lru_cache

from fastembed import TextEmbedding

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


@lru_cache(maxsize=1)
def _modelo() -> TextEmbedding:
    # La primera vez descarga el modelo; después queda en caché.
    return TextEmbedding(model_name=MODEL_NAME)


def embed(textos: list[str]) -> list[list[float]]:
    """Convierte una lista de textos en una lista de vectores."""
    return [vector.tolist() for vector in _modelo().embed(textos)]
