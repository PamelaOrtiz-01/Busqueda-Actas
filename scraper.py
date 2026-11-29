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

        for enlace in soup.find_all("a", href=True):

            enlace_completo = urljoin(url, enlace["href"])

            ruta = urlparse(enlace_completo).path.lower()

            if ruta.endswith(".pdf") and enlace_completo not in urls_encontradas:
                enlaces_pdf.append({
                    "texto_enlace": enlace.get_text(" ", strip=True),
                    "url_encontrado": enlace_completo,
                })
                urls_encontradas.add(enlace_completo)

        return enlaces_pdf

    except requests.RequestException as error:
        print("Error al consultar la pagina:", error)
        return []

def descargar_pdfs(enlaces, url):
    os.makedirs(CARPETA_PDF, exist_ok=True)
    hashes_existentes = {}
    url_normalizado = normalizar_url(url)
    lista_datos = {"url_pegado": url, "url_normalizado":url_normalizado, "pdfs":[]}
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
                "texto_enlace": documento['texto_enlace'],
                "url_encontrado": enlace,
                "ruta_local": ruta,
                "hash_sha256": hash_nuevo  
            }
            
            lista_datos["pdfs"].append(pdf_descargado)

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