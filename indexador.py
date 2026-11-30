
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
    rango = paginas['texto_normalizado'].split()[:150]
    texto = " ".join(rango)

    if "fecha de reunion" in texto:
        fecha = texto.split("fecha de reunion", 1)[1].strip()

    elif "celebrada el dia" in texto:
        resultado = texto.split("celebrada el dia", 1)[1].strip()
        siguiente_palabra = resultado.split()[0]

        if siguiente_palabra in dias_semana:
            fecha = resultado.split(" ", 1)[1].strip()
        else:
            fecha = resultado
            
    fecha_texto = ""
    for palabra in fecha.split():
        fecha_texto += palabra + " "

        if palabra.isdigit() and len(palabra) == 4:
            break

    fecha = fecha_texto.strip()
    return fecha
    
if __name__ == "__main__":
    pass
