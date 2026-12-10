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

ESTILO = """
<style>
#MainMenu, footer {visibility: hidden;}

/* Cabecera */
.banner {
    background: linear-gradient(135deg, %%BANNER1%%, %%BANNER2%%);
    padding: 1.4rem 1.6rem;
    border-radius: 14px;
    border-bottom: 4px solid %%ACENTO%%;
    margin-bottom: 1.2rem;
}
.banner h1 {color: #FFFFFF; margin: 0; padding: 0; font-size: 1.7rem;}
.banner p {color: #E3EDFA; margin: 0.3rem 0 0 0;}

/* Barra lateral oscura con texto claro */
[data-testid="stSidebar"] {background: %%BANNER1%%; border-right: 4px solid %%ACENTO%%;}
[data-testid="stSidebar"] * {color: #FFFFFF;}
[data-testid="stSidebar"] a {color: %%ENLACE%% !important;}
[data-testid="stSidebar"] button {
    background: %%BOTON%%; border: 0; border-radius: 10px; font-weight: 600;
}
[data-testid="stSidebar"] button:hover {filter: brightness(1.15);}

/* Mensajes: el contenedor con clave "asistente_*" o "cliente_*" los distingue */
[class*="st-key-asistente_"] [data-testid="stChatMessage"] {
    background: %%BURBUJA_ASISTENTE%%;
    border: 1px solid %%BORDE%%;
    border-left: 6px solid %%ACENTO%%;
    border-radius: 14px;
    padding: 0.8rem 1rem;
}
[class*="st-key-asistente_"] [data-testid="stChatMessage"] * {color: %%TEXTO_ASISTENTE%%;}
[class*="st-key-cliente_"] [data-testid="stChatMessage"] {
    background: %%BURBUJA_CLIENTE%%;
    border-radius: 14px;
    padding: 0.8rem 1rem;
}
[class*="st-key-cliente_"] [data-testid="stChatMessage"] * {color: %%TEXTO_CLIENTE%%;}

/* Caja de texto */
[data-testid="stChatInput"] {background: #FFFFFF; border: 2px solid %%BANNER2%%; border-radius: 12px;}
[data-testid="stChatInput"] textarea {color: #0F1B2D;}
[data-testid="stChatInput"] textarea::placeholder {color: #4A5568; opacity: 1;}
</style>
"""
for marca, valor in {
    "%%BANNER1%%": config.COLOR_BANNER_1,
    "%%BANNER2%%": config.COLOR_BANNER_2,
    "%%ACENTO%%": config.COLOR_ACENTO,
    "%%BOTON%%": config.COLOR_BOTON,
    "%%ENLACE%%": config.COLOR_ENLACE_BARRA,
    "%%BORDE%%": config.COLOR_BORDE,
    "%%BURBUJA_ASISTENTE%%": config.COLOR_BURBUJA_ASISTENTE,
    "%%TEXTO_ASISTENTE%%": config.COLOR_TEXTO_ASISTENTE,
    "%%BURBUJA_CLIENTE%%": config.COLOR_BURBUJA_CLIENTE,
    "%%TEXTO_CLIENTE%%": config.COLOR_TEXTO_CLIENTE,
}.items():
    ESTILO = ESTILO.replace(marca, valor)
st.markdown(ESTILO, unsafe_allow_html=True)

AVATARES = {"assistant": "🔧", "user": "🙂"}
CLASES = {"assistant": "asistente", "user": "cliente"}  # prefijo de la clave de cada contenedor


@st.cache_resource(show_spinner="Preparando el asistente...")
def preparar() -> None:
    """Si la base vectorial no existe (por ejemplo, en un despliegue nuevo), la crea."""
    if not Path(ingest.RUTA_BD).exists():
        ingest.main()


def mostrar(rol: str, texto: str, fuentes: list[str] | None, numero: int) -> None:
    """Pinta un mensaje. La clave del contenedor permite darle color distinto a cada tipo."""
    with st.container(key=f"{CLASES[rol]}_{numero}"):
        with st.chat_message(rol, avatar=AVATARES[rol]):
            st.markdown(texto)
            if fuentes:
                with st.expander("Ver fuentes"):
                    st.write(", ".join(fuentes))


preparar()

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

with st.sidebar:
    st.subheader("Contacto")
    st.markdown(config.TEXTO_CONTACTO)
    st.caption(
        "Asistente virtual de preguntas frecuentes. Para citas y presupuestos, "
        "contacta directamente con el taller."
    )
    if st.button("🗑️ Nueva conversación", use_container_width=True):
        st.session_state.mensajes = []
        st.rerun()

st.markdown(
    f'<div class="banner"><h1>🔧 {config.NOMBRE_NEGOCIO}</h1>'
    "<p>Asistente virtual de preguntas frecuentes</p></div>",
    unsafe_allow_html=True,
)

pregunta = st.chat_input("Escribe tu pregunta...")
if pregunta:
    st.session_state.mensajes.append({"rol": "user", "texto": pregunta})

if not st.session_state.mensajes:
    mostrar("assistant", config.SALUDO, None, 0)

for numero, mensaje in enumerate(st.session_state.mensajes):
    mostrar(mensaje["rol"], mensaje["texto"], mensaje.get("fuentes"), numero)

if pregunta:
    # Los mensajes anteriores (sin la pregunta actual) dan contexto a las preguntas de seguimiento.
    historial = [
        {"role": m["rol"], "content": m["texto"]} for m in st.session_state.mensajes[:-1]
    ]
    try:
        with st.spinner("Buscando la respuesta..."):
            resultado = responder(pregunta, historial)
        mostrar("assistant", resultado["respuesta"], resultado["fuentes"], len(st.session_state.mensajes))
        st.session_state.mensajes.append(
            {"rol": "assistant", "texto": resultado["respuesta"], "fuentes": resultado["fuentes"]}
        )
    except Exception as error:  # noqa: BLE001
        with st.container(key=f"asistente_error_{len(st.session_state.mensajes)}"):
            with st.chat_message("assistant", avatar=AVATARES["assistant"]):
                st.error(f"No he podido responder ahora mismo: {error}")
