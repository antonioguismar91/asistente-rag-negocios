"""Evalúa el asistente con las preguntas de tests/preguntas_prueba.csv.

Uso:
    python evaluar.py

Mide tres cosas:
  1. Recuperación: ¿el documento correcto aparece en el 1.er resultado / entre los 3 primeros?
  2. Respuestas correctas cuando la información SÍ está en los documentos.
  3. Rechazos correctos cuando la información NO está (o la pregunta es de otro tema).

Las respuestas las puntúa un LLM como juez, así que conviene revisar a mano los fallos
(se guardan en resultados/evaluacion.csv).
"""
import csv
import time
from pathlib import Path

from groq import RateLimitError

import config
import rag

CSV_PREGUNTAS = Path("tests/preguntas_prueba.csv")
CSV_RESULTADOS = Path("resultados/evaluacion.csv")

PROMPT_JUEZ = """Eres un evaluador estricto. Compara la RESPUESTA DEL ASISTENTE con la RESPUESTA ESPERADA \
para la PREGUNTA.
Contesta solo la palabra CORRECTA si la respuesta del asistente transmite lo mismo que la esperada, \
sin contradecirla ni inventar datos distintos.
Contesta solo la palabra INCORRECTA en cualquier otro caso (por ejemplo, si dice que no tiene la \
información cuando sí debería tenerla)."""


def con_reintentos(funcion, *args, intentos: int = 3):
    """Si Groq limita las peticiones, espera y reintenta."""
    for intento in range(intentos):
        try:
            return funcion(*args)
        except RateLimitError:
            if intento == intentos - 1:
                raise
            print("  (límite de peticiones, esperando 15 s...)")
            time.sleep(15)


def juzgar(pregunta: str, esperada: str, respuesta: str) -> bool:
    ajustes = {
        "model": config.MODELO,
        "messages": [
            {"role": "system", "content": PROMPT_JUEZ},
            {
                "role": "user",
                "content": f"PREGUNTA: {pregunta}\nRESPUESTA ESPERADA: {esperada}\n"
                f"RESPUESTA DEL ASISTENTE: {respuesta}",
            },
        ],
        "temperature": 0,
        "max_tokens": 1000,
    }
    if config.RAZONAMIENTO:
        ajustes["reasoning_effort"] = config.RAZONAMIENTO
    salida = rag._cliente().chat.completions.create(**ajustes)
    veredicto = (salida.choices[0].message.content or "").strip().strip("*").upper()
    return veredicto.startswith("CORRECTA")


def porcentaje(parte: int, total: int) -> str:
    return f"{parte}/{total} ({100 * parte / total:.0f}%)" if total else "sin datos"


def evaluar() -> list[dict]:
    with open(CSV_PREGUNTAS, encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))

    resultados = []
    for n, fila in enumerate(filas, start=1):
        r = con_reintentos(rag.responder, fila["pregunta"])
        esperados = [d for d in fila["documento_esperado"].split("|") if d]
        recuperados = r["recuperados"]

        if fila["tipo"] == "fuera_de_documentos":
            hit1 = hit3 = None
            correcta = r["sin_info"]
        else:
            hit1 = bool(recuperados) and recuperados[0] in esperados
            hit3 = any(d in esperados for d in recuperados[:3])
            correcta = (not r["sin_info"]) and con_reintentos(
                juzgar, fila["pregunta"], fila["respuesta_esperada"], r["respuesta"]
            )

        print(f"[{n}/{len(filas)}] {'OK ' if correcta else 'FALLO'} {fila['pregunta']}")
        resultados.append(
            {
                "pregunta": fila["pregunta"],
                "tipo": fila["tipo"],
                "respuesta_esperada": fila["respuesta_esperada"],
                "respuesta_asistente": r["respuesta"].replace("\n", " "),
                "dijo_no_se": r["sin_info"],
                "documento_en_1": hit1,
                "documento_en_3": hit3,
                "correcta": correcta,
            }
        )
        time.sleep(1)
    return resultados


def resumen(resultados: list[dict]) -> None:
    con_info = [r for r in resultados if r["tipo"] == "en_documentos"]
    sin_info = [r for r in resultados if r["tipo"] == "fuera_de_documentos"]

    print("\n=== RESULTADOS ===")
    print(f"Documento correcto en el 1.er resultado : {porcentaje(sum(r['documento_en_1'] for r in con_info), len(con_info))}")
    print(f"Documento correcto entre los 3 primeros : {porcentaje(sum(r['documento_en_3'] for r in con_info), len(con_info))}")
    print(f"Respuestas correctas (info en documentos): {porcentaje(sum(r['correcta'] for r in con_info), len(con_info))}")
    print(f"Rechazos correctos (sin info / otro tema): {porcentaje(sum(r['correcta'] for r in sin_info), len(sin_info))}")
    print(f"TOTAL correcto                           : {porcentaje(sum(r['correcta'] for r in resultados), len(resultados))}")

    fallos = [r for r in resultados if not r["correcta"]]
    if fallos:
        print("\nPreguntas a revisar a mano:")
        for r in fallos:
            print(f"- {r['pregunta']}\n    esperado : {r['respuesta_esperada']}\n    asistente: {r['respuesta_asistente']}")


def guardar(resultados: list[dict]) -> None:
    CSV_RESULTADOS.parent.mkdir(exist_ok=True)
    with open(CSV_RESULTADOS, "w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=list(resultados[0].keys()))
        escritor.writeheader()
        escritor.writerows(resultados)
    print(f"\nDetalle guardado en {CSV_RESULTADOS}")


if __name__ == "__main__":
    datos = evaluar()
    resumen(datos)
    guardar(datos)
