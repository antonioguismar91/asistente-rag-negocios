# Asistente RAG para negocios locales

Asistente de preguntas frecuentes que responde **solo** con la información de un negocio
(horarios, servicios, precios, condiciones). Si la respuesta no está en los documentos, dice que no lo sabe.

> Los datos de `data/taller_demo/` son **ficticios** (taller de demostración).

## Cómo funciona
1. Los documentos se trocean y se convierten en vectores (embeddings en local).
2. Los vectores se guardan en ChromaDB.
3. Ante una pregunta se buscan los trozos más parecidos y se los pasan a un LLM, que responde solo con ellos.

## Puesta en marcha
```bash
python -m venv .venv
.venv\Scripts\activate        # en Windows (en Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python ingest.py              # trocea y guarda los documentos
python search.py "¿Abrís los sábados por la tarde?"
```

## Estado
- [x] Documentos de ejemplo y base vectorial
- [ ] Respuestas con LLM (Groq + Llama 3.3)
- [ ] Interfaz con Streamlit
- [ ] Evaluación con `tests/preguntas_prueba.csv`
