import re

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urlsplit, urlunsplit
import os
import hashlib

CARPETA_PDF = "pdfs"

def calcular_hash(contenido):
    return hashlib.sha256(contenido).hexdigest()

def normalizar_url(url: str) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("La URL no puede estar vacía.")

    url = url.strip()

    if "://" not in url:
        url = "https://" + url

    parsed = urlsplit(url)

    if parsed.scheme.lower() not in ("http", "https"):
        raise ValueError("El protocolo de la URL no es válido.")

    if not parsed.hostname:
        raise ValueError("La URL no contiene un dominio válido.")

    scheme = parsed.scheme.lower()
    hostname = parsed.hostname.lower()

    try:
        port = parsed.port
    except ValueError:
        raise ValueError("El puerto de la URL no es válido.")

    if (scheme == "http" and port == 80) or (
        scheme == "https" and port == 443
    ):
        port = None

    if ":" in hostname and not hostname.startswith("["):
        hostname = f"[{hostname}]"

    netloc = hostname

    if port is not None:
        netloc += f":{port}"

    path = parsed.path.rstrip("/") or "/"

    url_normalizada = urlunsplit((
        scheme,
        netloc,
        path,
        parsed.query,
        ""
    ))

    return url_normalizada

def buscar_pdfs(url):
    try:
        respuesta = requests.get(url, timeout=15)
        respuesta.raise_for_status()
        soup = BeautifulSoup(respuesta.text, "html.parser")
        enlaces_pdf = []
        urls_encontradas = set()
        historial = "HISTORIAL DE ACUERDOS DE SESIONES DEL H. CONSEJO DIVISIONAL DE INGENIERÍA 2000-2023"
        sesiones = "ACUERDOS DE SESIONES DEL H. COLEGIO DE LA FACULTAD INTERDISCIPLINARÍA DE INGENIERÍA"
        
        lista_headers = []
        header = soup.find("h1", class_="post-title feature-header-title")

        nombre_header = ""

        if header:
            nombre_header = header.get_text(" ", strip=True)
            lista_headers.append(nombre_header)

        categoria = ""

        if historial in nombre_header:
            categoria = historial

        elif sesiones in nombre_header:
            categoria = sesiones

        lista_anios = []

        for header in lista_headers:
            resultado = re.search(r'\b(?:20[0-2][0-9]|2030)\b', header)

            if resultado:
                lista_anios.append(resultado.group())

        if lista_anios:
            anio = lista_anios[-1]
        else:
            anio = ""
                
        for enlace in soup.find_all("a", href=True):

            enlace_completo = urljoin(url, enlace["href"])

            ruta = urlparse(enlace_completo).path.lower()

            if ruta.endswith(".pdf") and enlace_completo not in urls_encontradas:
                enlaces_pdf.append({
                    "anio": anio, 
                    "categoria": categoria,
                    "texto_enlace": enlace.get_text(" ", strip=True),
                    "url_encontrado": enlace_completo,
                })
                urls_encontradas.add(enlace_completo)

        return enlaces_pdf

    except requests.RequestException as error:
        print("Error al consultar la pagina:", error)
        return []

def descargar_pdfs(enlaces):
    os.makedirs(CARPETA_PDF, exist_ok=True)
    hashes_existentes = {}
    lista_datos = []
    for nombre_archivo in os.listdir(CARPETA_PDF):

        ruta = os.path.join(CARPETA_PDF, nombre_archivo)

        if os.path.isfile(ruta) and nombre_archivo.lower().endswith(".pdf"):

            with open(ruta, "rb") as archivo:
                contenido = archivo.read()

            hash_archivo = calcular_hash(contenido)

            hashes_existentes[hash_archivo] = nombre_archivo

    for documento in enlaces:
        enlace = documento["url_encontrado"]
        try:
            respuesta = requests.get(enlace, timeout=30)
            respuesta.raise_for_status()

            contenido = respuesta.content

            if not contenido.startswith(b"%PDF"):
                print("El archivo no es un PDF valido:", enlace)
                continue

            hash_nuevo = calcular_hash(contenido)

            if hash_nuevo in hashes_existentes:

                print(
                    "PDF duplicado. Ya existe como:",
                    hashes_existentes[hash_nuevo]
                )
                continue

            nombre = os.path.basename(urlparse(enlace).path)

            if not nombre:
                nombre = "documento.pdf"

            ruta = os.path.join(CARPETA_PDF, nombre)

            if os.path.exists(ruta):

                nombre_base, extension = os.path.splitext(nombre)
                contador = 1

                while os.path.exists(ruta):
                    nuevo_nombre = f"{nombre_base}_{contador}{extension}"
                    ruta = os.path.join(CARPETA_PDF, nuevo_nombre)
                    contador += 1

                nombre = os.path.basename(ruta)

            with open(ruta, "wb") as archivo:
                archivo.write(contenido)

            hashes_existentes[hash_nuevo] = nombre
            
            pdf_descargado = {
                "anio": documento['anio'],
                "categoria": documento['categoria'],
                "texto_enlace": documento['texto_enlace'],
                "url_encontrado": enlace,
                "ruta_local": ruta,
                "hash_sha256": hash_nuevo  
            }
            
            lista_datos.append(pdf_descargado)

            print("PDF descargado correctamente:", nombre)

        except requests.RequestException as error:
            print("Error al descargar el documento:", error)
    return lista_datos
    

def main():

    print("====================================")
    print("     BUSCADOR DE ACTAS EN PDF")
    print("====================================")

    url = input("Ingresa la URL de la pagina web: ").strip()

    if not url.startswith(("http://", "https://")):
        print("Error: debes ingresar una URL valida.")
        return

    print("\nBuscando documentos PDF...")

    enlaces = buscar_pdfs(url)

    print("\nDocumentos encontrados:", len(enlaces))

    if enlaces:
        descargar_pdfs(enlaces, url)
    else:
        print("No se encontraron documentos PDF.")


if __name__ == "__main__":
    main()
