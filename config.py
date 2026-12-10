"""Ajustes del asistente.

Para usarlo con otro negocio solo hay que cambiar este archivo y la carpeta de documentos.
"""

NOMBRE_NEGOCIO = "Taller Mecánico AutoSur (demo)"

# Respuesta que debe dar el asistente cuando la información no está en los documentos.
MENSAJE_SIN_INFO = (
    "No tengo esa información. Para consultarlo, "
    "contacta directamente con el taller por teléfono o WhatsApp."
)

# Modelo de Groq. Groq retira modelos de vez en cuando: si da error 404,
# mira la lista de modelos de tu cuenta (está explicado en el README) y cambia solo esta línea.
MODELO = "openai/gpt-oss-120b"
# Solo para modelos de razonamiento (familia gpt-oss): "low", "medium" o "high".
# Con otros modelos (por ejemplo Llama) pon None.
RAZONAMIENTO = "low"
TROZOS_A_USAR = 5  # cuántos fragmentos se pasan al modelo como contexto

# Saludo que se muestra al abrir la app, antes de la primera pregunta.
SALUDO = (
    "¡Hola! Soy el asistente virtual del taller. "
    "Pregúntame sobre horarios, servicios, precios o condiciones."
)

# Colores de la interfaz. Cámbialos para adaptar el asistente a otro negocio.
# (El fondo de la página y el color de la caja de texto se cambian en .streamlit/config.toml.)
COLOR_BANNER_1 = "#14233B"  # azul marino (banner y barra lateral)
COLOR_BANNER_2 = "#1F4E8C"  # azul (banner y mensajes del cliente)
COLOR_ACENTO = "#E8590C"  # naranja, solo para detalles decorativos
COLOR_BOTON = "#C2410C"  # naranja oscuro: con texto blanco cumple el contraste recomendado
COLOR_BURBUJA_CLIENTE = "#1F4E8C"
COLOR_TEXTO_CLIENTE = "#FFFFFF"
COLOR_BURBUJA_ASISTENTE = "#FFFFFF"
COLOR_TEXTO_ASISTENTE = "#0F1B2D"
COLOR_BORDE = "#B8C7DE"
COLOR_ENLACE_BARRA = "#FFD2B8"

# Datos que se muestran en la barra lateral (en este demo son ficticios).
TEXTO_CONTACTO = "📞 600 000 000  \n✉️ citas@autosur-demo.example"
