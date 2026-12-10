# Asistente RAG para negocios locales

Asistente de preguntas frecuentes que responde **solo** con la información de un negocio
(horarios, servicios, precios, condiciones). Si la respuesta no está en los documentos, dice que no la sabe
en lugar de inventarla.

> Los datos de `data/taller_demo/` son **ficticios** (un taller mecánico de demostración).

![Captura de la interfaz](docs/captura.png)

## Cómo funciona
1. Los documentos se trocean por secciones y se convierten en vectores (embeddings multilingües en local, sin coste).
2. Los vectores se guardan en ChromaDB.
3. Si es una pregunta de seguimiento ("¿Y cuánto cuesta?"), se reescribe primero como pregunta completa usando los últimos mensajes de la conversación. Después se buscan los 5 fragmentos más parecidos.
4. Un LLM abierto (`openai/gpt-oss-120b` vía Groq, configurable en `config.py`) redacta la respuesta usando **solo** esos fragmentos y rechaza lo que no esté en ellos o intente cambiarle las reglas.

**Tecnologías:** Python, ChromaDB, fastembed, Groq, Streamlit.

## Resultados

Tres conjuntos de preguntas en `tests/`. La respuesta la puntúa un LLM como juez (criterio: contiene el dato clave y no inventa ni contradice) y los fallos se revisan a mano.

| | Desarrollo (16) | Validación (8) | Seguimientos (6) |
|---|---|---|---|
| Sección correcta en el 1.er resultado | 7/13 | 5/6 | 4/5 |
| Sección correcta entre los 5 que se pasan al modelo | 13/13 | 6/6 | 5/5 |
| Respuestas correctas cuando la información está en los documentos | 13/13 | 6/6 | 5/5 |
| Rechazos correctos (sin información o fuera de tema) | 3/3 | 2/2 | 1/1 |
| **Total** | **16/16** | **8/8** | **6/6** |

- Las preguntas de **desarrollo** se usaron para ajustar el sistema, así que su resultado es optimista.
- Las de **validación** se escribieron aparte y se ejecutaron **una sola vez**, al final, sin cambiar nada después.
- Las de **seguimiento** (una pregunta anterior y otra que depende de ella) se escribieron antes de medir el sistema con memoria y se ejecutaron una sola vez.
- Son conjuntos pequeños: una sola pregunta mueve entre 6 y 17 puntos. Es una prueba de concepto, no una garantía de calidad.

### Historial de iteraciones
1. **Punto de partida (3 fragmentos):** 15/16. Fallaba "¿Hacéis financiación para reparaciones grandes?": la búsqueda no recuperaba la sección *Formas de pago*.
2. **De 3 a 5 fragmentos:** sin cambios. El problema no era la cantidad.
3. **Documento reescrito con palabras de cliente** (se añadió "pago a plazos"): la sección sube hasta el 5.º puesto, llega al modelo y la pregunta se responde bien. Resultado: 16/16.

4. **Memoria de conversación:** en la interfaz, "¿Cuánto me puede costar?" justo después de hablar de un cambio de aceite recibía "No tengo información", porque cada pregunta se trataba por separado. Ahora la pregunta se reescribe con el contexto antes de buscar. Resultado en preguntas de seguimiento: 6/6.

Correcciones hechas por el camino:
- La primera métrica de búsqueda medía por documento y daba un 100% falso. Se cambió a medir por sección.
- Una pregunta del ITV estaba mal planteada (la respuesta esperada pedía un precio que la pregunta no solicitaba). Se reformuló.
- El juez automático era inconsistente entre ejecuciones con respuestas correctas pero más cortas. Se afinó el criterio a "dato clave".

## Limitaciones conocidas
- Conjuntos de evaluación pequeños, con preguntas escritas por quien conoce los documentos.
- El juez es un LLM y puede equivocarse; por eso se revisan los fallos a mano.
- La búsqueda es solo semántica y da poco peso a palabras clave concretas (como "financiación"). Un sistema real combinaría varias técnicas.
- "Documentos consultados" muestra los fragmentos recuperados, no necesariamente los que el modelo usó.
- La memoria solo recuerda los últimos 4 mensajes, gasta una llamada extra al modelo en cada seguimiento y se ha probado solo con seguimientos de un salto (una pregunta y su continuación).

## Mejoras futuras
- Búsqueda híbrida (embeddings + palabras clave) y reordenación de resultados.
- Que el modelo indique de qué fragmento sale cada respuesta.
- Más preguntas de evaluación, con redacciones más variadas.
- Despliegue público.

## Puesta en marcha
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env        # Mac/Linux: cp .env.example .env  -> y pon tu GROQ_API_KEY
python ingest.py              # trocea y guarda los documentos
python ask.py "¿Abrís los sábados por la tarde?"
streamlit run app.py          # interfaz web
python evaluar.py             # evaluación (preguntas de desarrollo)
python evaluar.py tests/preguntas_validacion.csv   # evaluación (validación)
python evaluar.py tests/preguntas_conversacion.csv # evaluación (preguntas de seguimiento)
```

## Estructura
| Archivo | Para qué sirve |
|---|---|
| `data/taller_demo/` | Documentos del negocio (ficticios) |
| `ingest.py` | Trocea los documentos y los guarda en ChromaDB |
| `embeddings.py` | Convierte textos en vectores (modelo multilingüe en local) |
| `search.py` | Busca los fragmentos más parecidos a una pregunta |
| `rag.py` | Une búsqueda y LLM, con las reglas del asistente |
| `config.py` | Nombre del negocio, mensaje de "no lo sé", modelo, nº de fragmentos, ejemplos de la interfaz |
| `ask.py` | Pregunta al asistente desde la terminal |
| `app.py` | Interfaz web con Streamlit |
| `evaluar.py` | Mide el acierto con las preguntas de `tests/` |
| `tests/` | Preguntas de desarrollo, de validación y de seguimiento |
| `resultados/` | Detalle de cada evaluación |

## Usarlo con otro negocio
Cambia `config.py` y sustituye los documentos de `data/` por los del negocio.
La clave de la API va siempre en `.env`, que no se sube al repositorio.

## Si falla el modelo (error 404)
Groq retira modelos de vez en cuando. Para ver cuáles tiene tu cuenta:
```bash
python -c "from dotenv import load_dotenv; load_dotenv(); from groq import Groq; print(sorted(m.id for m in Groq().models.list().data))"
```
Cambia `MODELO` en `config.py`. Con modelos que no sean de razonamiento, pon `RAZONAMIENTO = None`.