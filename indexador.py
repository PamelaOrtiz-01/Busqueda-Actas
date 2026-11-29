
import os
import re

from PyPDF2 import PdfReader

from pdf_text_extract import extract_text_from_pdf

from actas_sqlite import (
    open_database,
    close_database,
    obtener_archivo_por_nombre,
    guardar_texto_pdf,
    guardar_datos_extraidos
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CARPETA_PDFS = os.path.join(BASE_DIR, "pdfs")


def obtener_fecha(metadata, nombre):
    fecha = metadata.get("/CreationDate") if metadata else None

    if fecha:
        coincidencia = re.search(r"(\d{4})(\d{2})(\d{2})", fecha)

        if coincidencia:
            anio, mes, dia = coincidencia.groups()
            return f"{anio}-{mes}-{dia}"

    coincidencia = re.search(r"(19|20)\d{2}", nombre)

    if coincidencia:
        return coincidencia.group(0)

    return "No especificado"


def buscar_datos():
    documentos = []

    for nombre in os.listdir(CARPETA_PDFS):
        if not nombre.lower().endswith(".pdf"):
            continue

        ruta = os.path.join(CARPETA_PDFS, nombre)

        titulo = os.path.splitext(nombre)[0]
        titulo = titulo.replace("_", " ").replace("-", " ")

        autor = None
        fecha = "No especificado"

        try:
            lector = PdfReader(ruta)
            metadata = lector.metadata

            if metadata:
                autor = metadata.get("/Author")
                titulo_pdf = metadata.get("/Title")

                if titulo_pdf:
                    titulo = str(titulo_pdf).strip()

            fecha = obtener_fecha(metadata, nombre)

        except Exception as error:
            print(f"Error de metadatos en {nombre}: {error}")

        autores = []

        if autor and str(autor).strip():
            autores = [str(autor).strip()]

        documentos.append({
            "ruta": ruta,
            "titulo": titulo,
            "autor": autor or "No especificado",
            "autores": autores,
            "fecha_publicacion": fecha
        })

    return documentos


def indexar_pdfs():
    conexion = open_database()
    indexados = 0

    try:
        documentos = buscar_datos()

        for documento in documentos:
            nombre = os.path.basename(documento["ruta"])

            registro = obtener_archivo_por_nombre(
                conexion,
                nombre
            )

            if not registro:
                print(f"No registrado en SQLite: {nombre}")
                continue

            archivo_id = registro["archivo_id"]

            paginas_texto = extract_text_from_pdf(
                documento["ruta"]
            )

            if not paginas_texto or not any(
                texto.strip() for texto in paginas_texto
            ):
                print(f"Sin texto extraíble: {nombre}")
                continue

            paginas = []

            for numero, texto in enumerate(paginas_texto, start=1):
                paginas.append({
                    "numero_pagina": numero,
                    "texto_original": texto,
                    "texto_normalizado": texto.lower()
                })

            guardar_texto_pdf(
                conexion,
                archivo_id,
                paginas
            )

            guardar_datos_extraidos(
                conexion,
                archivo_id,
                documento
            )

            indexados += 1
            print(f"Indexado: {nombre}")

        print("\nDocumentos indexados:", indexados)

    finally:
        close_database(conexion)


if __name__ == "__main__":
    print("Documentos encontrados:", len(buscar_datos()))
    indexar_pdfs()