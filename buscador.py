import json
import os
from similitud import normalizar, evaluar_consulta

CARPETA_PROYECTO = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_INDICE = os.path.join(CARPETA_PROYECTO, "indice.json")
UMBRAL_SIMILITUD = 75.0

def cargar_indice():
    conexion = open_database()

    try:
        return obtener_documentos_para_busqueda(conexion)
    finally:
        close_database(conexion)


def calcular_coincidencia(consulta, contenido):
    consulta = normalizar_texto(consulta)
    contenido = normalizar_texto(contenido)

    if not consulta or not contenido:
        return 0

    if consulta in contenido:
        return 100

    palabras = consulta.split()
    palabras_contenido = contenido.split()

    coincidencias = 0

    for palabra in palabras:
        if palabra in palabras_contenido:
            coincidencias += 1
            continue

        mejor = max(
            (
                SequenceMatcher(
                    None,
                    palabra,
                    palabra_contenido
                ).ratio()
                for palabra_contenido in palabras_contenido
            ),
            default=0
        )

        if mejor >= 0.80:
            coincidencias += 1

    return (coincidencias / len(palabras)) * 100


def buscar_documentos(consulta, indice=None):
    if not consulta or not consulta.strip():
        return []

    if indice is None:
        indice = cargar_indice()

    resultados = []

    for documento in indice:
        contenido = " ".join([
            str(documento.get("titulo") or ""),
            str(documento.get("autor") or ""),
            str(documento.get("fecha") or ""),
            str(documento.get("contenido") or "")
        ])

        puntuacion = calcular_coincidencia(
            consulta,
            contenido
        )

        if puntuacion >= 50:
            documento_resultado = documento.copy()
            documento_resultado["puntuacion"] = round(
                puntuacion, 2
            )

            resultados.append(documento_resultado)

    resultados.sort(
        key=lambda documento: documento["puntuacion"],
        reverse=True
    )

    return resultados