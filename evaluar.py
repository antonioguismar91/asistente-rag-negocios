"""Evalúa el asistente con las preguntas de tests/preguntas_prueba.csv.

Uso:
    python evaluar.py                                  # preguntas de desarrollo
    python evaluar.py tests/preguntas_validacion.csv   # preguntas nuevas (úsalas al final, una vez)
    python evaluar.py tests/preguntas_conversacion.csv # preguntas de seguimiento (con memoria)

Mide tres cosas:
  1. Recuperación: ¿la SECCIÓN correcta aparece en el 1.er resultado / entre los que se pasan al modelo?
  2. Respuestas correctas cuando la información SÍ está en los documentos.
  3. Rechazos correctos cuando la información NO está (o la pregunta es de otro tema).

Las respuestas las puntúa un LLM como juez, así que conviene revisar a mano los fallos
(se guardan en resultados/evaluacion.csv).
"""
import csv
import sys
import time
from pathlib import Path

from groq import RateLimitError

import config
import rag

CSV_PREGUNTAS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("tests/preguntas_prueba.csv")
CSV_RESULTADOS = Path("resultados") / f"evaluacion_{CSV_PREGUNTAS.stem}.csv"

PROMPT_JUEZ = """Eres un evaluador. Compara la RESPUESTA DEL ASISTENTE con la RESPUESTA ESPERADA \
para la PREGUNTA.
Criterio: la respuesta es CORRECTA si contiene el dato clave de la respuesta esperada (el que responde \
a lo que se preguntó) y no contradice nada de ella. No importa que omita detalles secundarios que la \
pregunta no pedía.
Es INCORRECTA si falta el dato clave, si lo contradice, si inventa datos distintos o si dice que no \
tiene la información cuando la respuesta esperada sí la tiene.
Contesta solo con una palabra: CORRECTA o INCORRECTA."""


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
        previa = fila.get("pregunta_previa") or ""
        historial = None
        if previa:  # pregunta de seguimiento: primero se hace la pregunta anterior de verdad
            antes = con_reintentos(rag.responder, previa)
            historial = [
                {"role": "user", "content": previa},
                {"role": "assistant", "content": antes["respuesta"]},
            ]
        r = con_reintentos(rag.responder, fila["pregunta"], historial)
        texto_pregunta = f"(antes preguntó: {previa}) {fila['pregunta']}" if previa else fila["pregunta"]
        esperadas = [s for s in fila["seccion_esperada"].split("|") if s]
        recuperadas = r["secciones"]

        if fila["tipo"] == "fuera_de_documentos":
            hit1 = hitk = None
            correcta = r["sin_info"]
        else:
            hit1 = bool(recuperadas) and recuperadas[0] in esperadas
            hitk = any(s in esperadas for s in recuperadas[: config.TROZOS_A_USAR])
            correcta = (not r["sin_info"]) and con_reintentos(
                juzgar, texto_pregunta, fila["respuesta_esperada"], r["respuesta"]
            )

        print(f"[{n}/{len(filas)}] {'OK ' if correcta else 'FALLO'} {fila['pregunta']}")
        resultados.append(
            {
                "pregunta_previa": previa,
                "pregunta": fila["pregunta"],
                "tipo": fila["tipo"],
                "respuesta_esperada": fila["respuesta_esperada"],
                "respuesta_asistente": r["respuesta"].replace("\n", " "),
                "dijo_no_se": r["sin_info"],
                "seccion_en_1": hit1,
                "seccion_en_k": hitk,
                "correcta": correcta,
            }
        )
        time.sleep(1)
    return resultados


def resumen(resultados: list[dict]) -> None:
    con_info = [r for r in resultados if r["tipo"] == "en_documentos"]
    sin_info = [r for r in resultados if r["tipo"] == "fuera_de_documentos"]

    print("\n=== RESULTADOS ===")
    print(f"Sección correcta en el 1.er resultado    : {porcentaje(sum(r['seccion_en_1'] for r in con_info), len(con_info))}")
    print(f"Sección correcta entre los {config.TROZOS_A_USAR} que se usan   : {porcentaje(sum(r['seccion_en_k'] for r in con_info), len(con_info))}")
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
