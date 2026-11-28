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


preparar()

st.title(f"🔧 {config.NOMBRE_NEGOCIO}")
st.caption(
    "Asistente virtual de preguntas frecuentes. Para citas y presupuestos, "
    "contacta directamente con el taller. Cada pregunta se responde de forma independiente."
)

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for mensaje in st.session_state.mensajes:
    with st.chat_message(mensaje["rol"]):
        st.markdown(mensaje["texto"])
        if mensaje.get("fuentes"):
            st.caption("Documentos consultados: " + ", ".join(mensaje["fuentes"]))

pregunta = st.chat_input("Escribe tu pregunta...")
if pregunta:
    st.session_state.mensajes.append({"rol": "user", "texto": pregunta})
    with st.chat_message("user"):
        st.markdown(pregunta)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Buscando la respuesta..."):
                resultado = responder(pregunta)
            st.markdown(resultado["respuesta"])
            if resultado["fuentes"]:
                st.caption("Documentos consultados: " + ", ".join(resultado["fuentes"]))
            st.session_state.mensajes.append(
                {"rol": "assistant", "texto": resultado["respuesta"], "fuentes": resultado["fuentes"]}
            )
        except Exception as error:  # noqa: BLE001
            st.error(f"No he podido responder ahora mismo: {error}")
