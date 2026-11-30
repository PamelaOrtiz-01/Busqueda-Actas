from difflib import SequenceMatcher
from indexador import limpiar_texto
from similitud import evaluar_consulta

UMBRAL_SIMILITUD = 65.0

"""def calcular_coincidencia(consulta, contenido):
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

    return (coincidencias / len(palabras)) * 100"""

def calcular_coincidencia(consulta, contenido):
    if not consulta or not contenido:
        return 0

    if consulta in contenido:
        return 100

    puntuacion = evaluar_consulta(consulta, contenido)
    return puntuacion

def buscar_documentos(consulta, lista_paginas):
    resultados = []
    
    if not consulta or not consulta.strip():
        return []

    consulta = limpiar_texto(consulta)
    for documento in lista_paginas:
        contenido = documento['texto_normalizado']

        # comparar palabras y obtener la similitud
        puntuacion = calcular_coincidencia(consulta, contenido)

        if puntuacion >= UMBRAL_SIMILITUD:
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