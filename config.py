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
TROZOS_A_USAR = 3  # cuántos fragmentos se pasan al modelo como contexto
