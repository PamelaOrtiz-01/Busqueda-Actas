
import argparse
import os
import re
import json
from PyPDF2 import PdfReader

CARPETA_PDF = "pdfs"
ARCHIVO_INDICE = "indice.json"


def extract_text_from_pdf(pdf_path):
    
    lista_paginas = []

    try:
        with open(pdf_path, "rb") as pdf_file:
            print(f"Extrayendo texto de: {pdf_path}")

            pdf_reader = PdfReader(pdf_file)

            for numero_pagina, pagina in enumerate(
                pdf_reader.pages, start=1
            ):
                contenido = pagina.extract_text()

                if contenido is None:
                    contenido = ""

                texto_normalizado = limpiar_texto(contenido)

                lista_paginas.append({
                    "numero_pagina": numero_pagina,
                    "texto_original": contenido,
                    "texto_normalizado": texto_normalizado
                })

    except Exception as e:
        print(f"Error al leer el PDF {pdf_path}: {e}")

    return lista_paginas


def limpiar_texto(texto):
    
    texto = texto.lower()
    texto = texto.translate(
        str.maketrans("áéíóúÁÉÍÓÚüÜ", "aeiouAEIOUuU")
    )
    texto = re.sub(r"\s+", " ", texto)
    texto = re.sub(r"[^\w\s]", " ", texto)
    texto = texto.strip()

    return texto

def buscar_fecha(paginas):
    fecha = ""
    dias_semana = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
    meses = {"enero": "01", "febrero": "02", "marzo": "03", "abril": "04", "mayo": "05", "junio": "06",
             "julio": "07", "agosto": "08", "septiembre": "09", "octubre": "10", "noviembre": "11", "diciembre": "12"}
    texto_paginas = " ".join(
        pagina.get("texto_normalizado", "") for pagina in paginas
    )

    rango = texto_paginas.split()[:150]
    texto = " ".join(rango)

    if "fecha de reunion" in texto:
        fecha = texto.split("fecha de reunion", 1)[1].strip()

    elif "celebrada el dia" in texto:
        resultado = texto.split("celebrada el dia", 1)[1].strip()
        palabras_resultado = resultado.split()

        if palabras_resultado:
            siguiente_palabra = palabras_resultado[0]

            if siguiente_palabra in dias_semana:
                fecha = resultado.split(" ", 1)[1].strip()
            else:
                fecha = resultado

    fecha = fecha.replace(" del ", " ")
    fecha = fecha.replace(" de ", " ")

    palabras = fecha.split()

    dia = ""
    mes = ""
    anio = ""

    for palabra in palabras:
        palabra = palabra.strip(",.")

        if palabra in meses:
            mes = meses[palabra]

        elif palabra.isdigit():
            if len(palabra) == 4:
                anio = palabra

            elif not dia:
                dia = palabra

    if dia and mes and anio:
        fecha = f"{anio}-{mes}-{dia.zfill(2)}"
    else:
        fecha = ""

    return fecha
    
if __name__ == "__main__":
    pass
