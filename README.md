# Asistente RAG para negocios locales

Asistente de preguntas frecuentes que responde **solo** con la información de un negocio
(horarios, servicios, precios, condiciones). Si la respuesta no está en los documentos, dice que no la sabe.

> Los datos de `data/taller_demo/` son **ficticios** (taller de demostración).

## Cómo funciona
1. Los documentos se trocean y se convierten en vectores (embeddings en local, sin coste).
2. Los vectores se guardan en ChromaDB.
3. Ante una pregunta se buscan los trozos más parecidos.
4. Un LLM abierto (vía Groq, configurable en `config.py`) redacta la respuesta usando **solo** esos trozos. Si la información no está, lo dice en lugar de inventarla.

## Puesta en marcha
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env        # Mac/Linux: cp .env.example .env  -> y pon tu GROQ_API_KEY
python ingest.py              # trocea y guarda los documentos
python ask.py "¿Abrís los sábados por la tarde?"
streamlit run app.py          # interfaz web
python evaluar.py             # evaluación con las preguntas de prueba
```

## Estructura
| Archivo | Para qué sirve |
|---|---|
| `data/taller_demo/` | Documentos del negocio (ficticios) |
| `ingest.py` | Trocea los documentos y los guarda en ChromaDB |
| `embeddings.py` | Convierte textos en vectores (modelo multilingüe en local) |
| `search.py` | Busca los trozos más parecidos a una pregunta |
| `rag.py` | Une búsqueda y LLM, con las reglas del asistente |
| `config.py` | Nombre del negocio, mensaje de "no lo sé", modelo |
| `ask.py` | Pregunta al asistente desde la terminal |
| `app.py` | Interfaz web con Streamlit |
| `evaluar.py` | Mide el acierto del asistente con las preguntas de prueba |
| `tests/preguntas_prueba.csv` | Preguntas para medir el acierto |

## Usarlo con otro negocio
Cambia `config.py` y sustituye los documentos de `data/` por los del negocio.
La clave de la API va siempre en `.env`, que no se sube al repositorio.

## Si falla el modelo (error 404)
Groq retira modelos de vez en cuando. Para ver cuáles tiene tu cuenta disponibles:
```bash
python -c "from dotenv import load_dotenv; load_dotenv(); from groq import Groq; print(sorted(m.id for m in Groq().models.list().data))"
```
Elige uno y cámbialo en `MODELO` dentro de `config.py`. Con modelos que no son de razonamiento, pon `RAZONAMIENTO = None`.

## Estado
- [x] Documentos de ejemplo y base vectorial
- [x] Respuestas con LLM (Groq) y rechazo cuando no hay información
- [x] Interfaz con Streamlit
- [x] Evaluación con `tests/preguntas_prueba.csv` (resultados abajo)
- [ ] Despliegue público

## Evaluación
_(Se rellena con los resultados de `python evaluar.py`.)_
