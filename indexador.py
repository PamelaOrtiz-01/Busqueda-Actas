
import os
import re

from PyPDF2 import PdfReader

from pdf_text_extract import extract_text_from_pdf

CARPETA_PDF = "pdfs"
ARCHIVO_INDICE = "indice.json"

def limpiar_texto(lista_paginas):
    # Normalizar el texto
    for pagina in lista_paginas:
        texto = pagina['texto_original']
        texto = texto.lower()
        texto = re.sub(r'\s+', ' ', texto)
        texto = re.sub(r'[^\w\s]', ' ', texto)
        texto = texto.translate(str.maketrans("áéíóúÁÉÍÓÚüÜ","aeiouAEIOUuU"))
        pagina['texto_normalizado'] = texto.strip()
    
    return lista_paginas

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

def buscar_datos(indice):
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