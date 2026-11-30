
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

<<<<<<< HEAD
def buscar_fecha(paginas):
    fecha = ""
    dias_semana = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
    rango = paginas['texto_normalizado'].split()[:150]
    texto = " ".join(rango)

    if "fecha de reunion" in texto:
        fecha = texto.split("fecha de reunion", 1)[1].strip()
=======


def buscar_datos(lista_paginas):
    lista_datos = []

    autor = ""
    fecha = "Sin especificar"
    titulo = ""

    primeras_paginas = lista_paginas[:3]

    texto = "\n".join(
        pagina.get("texto_original", "")
        for pagina in primeras_paginas
        if isinstance(pagina, dict)
    )

    texto_busqueda = re.sub(r"[ \t]+", " ", texto)

    patron_acta = (
        r"Acta\s+de\s+Sesi[oó]n\s+"
        r"(?:Ordinaria|Extraordinaria)\s+de\s+"
        r"H\.?\s*Consejo\s+Divisional\s+de\s+Ingenier[ií]a"
        r"\s+No\.?\s*\d+"
    )

    coincidencia = re.search(
        patron_acta,
        texto_busqueda,
        re.IGNORECASE
    )

    if coincidencia:
        titulo = coincidencia.group(0)

    # 2. Buscar título de avisos
    if not titulo:
        patrones_titulo = [
            r"Aviso importante de la División de Ingeniería",
            r"Plan de estudios",
            r"Convocatoria[^\n]{0,150}",
            r"Informe[^\n]{0,150}",
            r"Comunicado[^\n]{0,150}",
            r"Boletín[^\n]{0,150}",
            r"Organigrama[^\n]{0,150}"
        ]

        for patron in patrones_titulo:
            coincidencia = re.search(
                patron,
                texto_busqueda,
                re.IGNORECASE
            )

            if coincidencia:
                titulo = coincidencia.group(0).strip()
                break

    patron_fecha_reunion = (
        r"Fecha\s+de\s+reuni[oó]n\s*:\s*"
        r"(\d{1,2}\s+de\s+[a-záéíóú]+\s+de\s+\d{4}"
        r"|\d{1,2}[/-]\d{1,2}[/-]\d{4})"
    )

    coincidencia = re.search(
        patron_fecha_reunion,
        texto_busqueda,
        re.IGNORECASE
    )

    if coincidencia:
        fecha = re.sub(
            r"\s+",
            " ",
            coincidencia.group(1)
        ).strip()

    if fecha == "Sin especificar":
        meses = (
            "enero|febrero|marzo|abril|mayo|junio|julio|"
            "agosto|septiembre|setiembre|octubre|noviembre|diciembre"
        )

        patrones_fecha = [
            rf"\b\d{{1,2}}\s+de\s+(?:{meses})\s+de\s+\d{{4}}\b",
            r"\b\d{1,2}[/-]\d{1,2}[/-]\d{4}\b",
            r"\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b"
        ]

        for patron in patrones_fecha:
            coincidencia = re.search(
                patron,
                texto_busqueda,
                re.IGNORECASE
            )

            if coincidencia:
                fecha = re.sub(
                    r"\s+",
                    " ",
                    coincidencia.group(0)
                ).strip()
                break

    patrones_autor = [
        r"Autor(?:es)?\s*:\s*([^\n]+)",
        r"Elaborado\s+por\s*:\s*([^\n]+)"
    ]

    for patron in patrones_autor:
        coincidencia = re.search(
            patron,
            texto,
            re.IGNORECASE
        )

        if coincidencia:
            posible_autor = coincidencia.group(1).strip()

            if posible_autor and not re.search(
                r"Revisado\s+por|Aprobado\s+por|Secretari[ao]\s+Académico",
                posible_autor,
                re.IGNORECASE
            ):
                autor = posible_autor
                break

    lista_datos.append({
        "autor": autor,
        "fecha": fecha,
        "titulo": titulo
    })

    return lista_datos

def crear_indice():

    indice = []

    if not os.path.exists(CARPETA_PDF):
        print("No se encontró la carpeta pdfs.")
        return indice
>>>>>>> b7aa80268307cfe99f6bb9e302416b1c8c33ebc1

    elif "celebrada el dia" in texto:
        resultado = texto.split("celebrada el dia", 1)[1].strip()
        siguiente_palabra = resultado.split()[0]

<<<<<<< HEAD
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
=======
    for archivo in archivos:
        if archivo.lower().endswith(".pdf"):

            ruta = os.path.join(CARPETA_PDF, archivo)

            lista_paginas = extract_text_from_pdf(ruta)

            datos = buscar_datos(lista_paginas)

            indice.append({
                "ruta": ruta,
                "paginas": lista_paginas,
                "datos": datos[0]
            })

            print("Indexando:", archivo)

    try:
        with open(ARCHIVO_INDICE, "w", encoding="utf-8") as archivo_json:
            json.dump(
                indice,
                archivo_json,
                ensure_ascii=False,
                indent=4
            )

        print("\nIndexación terminada.")
        print("Documentos indexados:", len(indice))
        print("Archivo creado:", ARCHIVO_INDICE)

    except Exception as e:
        print(f"Error al guardar el índice: {e}")

    return indice


if __name__ == "__main__":
    indice = crear_indice()
    print("Documentos encontrados:", len(indice))
    
>>>>>>> b7aa80268307cfe99f6bb9e302416b1c8c33ebc1
