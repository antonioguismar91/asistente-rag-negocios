"""Interfaz web del asistente (Streamlit).

Uso:
    streamlit run app.py
"""
from pathlib import Path

import streamlit as st

import config
import ingest
from rag import responder

st.set_page_config(page_title=config.NOMBRE_NEGOCIO, page_icon="🔧")


@st.cache_resource(show_spinner="Preparando el asistente...")
def preparar() -> None:
    """Si la base vectorial no existe (por ejemplo, en un despliegue nuevo), la crea."""
    if not Path(ingest.RUTA_BD).exists():
        ingest.main()


def mostrar(rol: str, texto: str, fuentes: list[str] | None = None) -> None:
    with st.chat_message(rol):
        st.markdown(texto)
        if fuentes:
            with st.expander("Ver fuentes"):
                st.write(", ".join(fuentes))


preparar()

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

with st.sidebar:
    st.header(f"🔧 {config.NOMBRE_NEGOCIO}")
    st.markdown(config.TEXTO_CONTACTO)
    st.caption(
        "Asistente virtual de preguntas frecuentes. Para citas y presupuestos, "
        "contacta directamente con el taller."
    )
    if st.button("🗑️ Nueva conversación", use_container_width=True):
        st.session_state.mensajes = []
        st.rerun()

st.title("Asistente virtual")

# La pregunta puede venir de la caja de texto o de un botón de ejemplo.
pregunta = st.chat_input("Escribe tu pregunta...") or st.session_state.pop("pendiente", None)
if pregunta:
    st.session_state.mensajes.append({"rol": "user", "texto": pregunta})

if not st.session_state.mensajes:
    st.write("Pregúntame sobre horarios, servicios, precios o condiciones. Por ejemplo:")
    for columna, ejemplo in zip(st.columns(len(config.EJEMPLOS)), config.EJEMPLOS):
        if columna.button(ejemplo, use_container_width=True, key=f"ejemplo_{ejemplo}"):
            st.session_state.pendiente = ejemplo
            st.rerun()

for mensaje in st.session_state.mensajes:
    mostrar(mensaje["rol"], mensaje["texto"], mensaje.get("fuentes"))

if pregunta:
    # Los mensajes anteriores (sin la pregunta actual) dan contexto a las preguntas de seguimiento.
    historial = [
        {"role": m["rol"], "content": m["texto"]} for m in st.session_state.mensajes[:-1]
    ]
    try:
        with st.spinner("Buscando la respuesta..."):
            resultado = responder(pregunta, historial)
        mostrar("assistant", resultado["respuesta"], resultado["fuentes"])
        st.session_state.mensajes.append(
            {"rol": "assistant", "texto": resultado["respuesta"], "fuentes": resultado["fuentes"]}
        )
    except Exception as error:  # noqa: BLE001
        with st.chat_message("assistant"):
            st.error(f"No he podido responder ahora mismo: {error}")
