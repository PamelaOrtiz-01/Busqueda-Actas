import argparse
import os
import re
from PyPDF2 import PdfReader
from extractor_texto import extract_text_from_pdf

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

def crear_indice():
    indice = []

    if not os.path.exists(CARPETA_PDF):
        print("No se encontró la carpeta pdfs.")
        return

    archivos = os.listdir(CARPETA_PDF)

    for archivo in archivos:
        if archivo.lower().endswith(".pdf"):
            ruta = os.path.join(CARPETA_PDF, archivo)            
            lista_paginas = extract_text_from_pdf (ruta)
            paginas_limpias = limpiar_texto(lista_paginas)
            indice.append(
                {
                "ruta": ruta, 
                "paginas": paginas_limpias
                }
            )
            print("Indexando:", archivo)
            
    print("\nIndexación terminada.")
    print("Documentos indexados:", len(indice))
    print("Archivo creado:", ARCHIVO_INDICE)
    return indice

def buscar_datos(lista_paginas):
    lista_datos =[]
    
    for documento in indice:
        ruta = documento[0]
        paginas = documento[1]

        primeras_paginas = paginas[:3]

        texto = ""

        for pagina in primeras_paginas:
            texto += pagina["texto_original"] + "\n"
        
    return 
#TIENE QUE DEVOLVER UNA LISTA CON LA RUTA DEL ARCHIVO (QUE LA VAS A SACAR DE INDICE), AUTOR, FECHA Y TITULO DEL PDF


if __name__ == "__main__":
    print("Documentos encontrados:", len(buscar_datos()))
    indexar_pdfs()