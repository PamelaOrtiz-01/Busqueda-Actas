import argparse
import os
import re
from PyPDF2 import PdfReader

CARPETA_PDF = "pdfs"
ARCHIVO_INDICE = "indice.json"

def extract_text_from_pdf(pdf_path):
    """
    Extract text from a PDF file.

    Args:
        pdf_path (str): Path to the PDF file.
    """
    # Initialize an empty string to hold the extracted text
    lista_paginas = []
    
    # Open the PDF file
    with open(pdf_path, 'rb') as pdf_file:
        print(f"=============== ******** Extracting text from: {pdf_path}")
        try:
            # Create a PDF reader object
            pdf_reader = PdfReader(pdf_file)
             # Iterate through each page in the PDF
            for page, text in enumerate(pdf_reader.pages, start=1):
                # Extract text from the current page and append it to the extracted_text
                content = text.extract_text()
                if content is None:
                    content = ""
                
                texto_normalizado = limpiar_texto(content)
                
                lista_paginas.append(
                    {
                        "numero_pagina": page,
                        "texto_original": content,
                        "texto_normalizado": texto_normalizado
                    }
                )
                
        except Exception as e:
            print(f"Error occurred while reading the PDF: {e}")
       
    return lista_paginas

def limpiar_texto(texto):
    # Normalizar el texto
    texto = texto.lower()
    texto = re.sub(r'\s+', ' ', texto)
    texto = re.sub(r'[^\w\s]', ' ', texto)
    texto = texto.translate(str.maketrans("áéíóúÁÉÍÓÚüÜ","aeiouAEIOUuU"))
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