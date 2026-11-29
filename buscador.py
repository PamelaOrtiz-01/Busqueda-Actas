
import re
import unicodedata
from difflib import SequenceMatcher

from actas_sqlite import (
    open_database,
    close_database,
    obtener_documentos_para_busqueda
)


def normalizar_texto(texto):
    texto = str(texto or "").lower()

    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    texto = re.sub(r"\s+", " ", texto)

    return texto.strip()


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