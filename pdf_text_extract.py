from PyPDF2 import PdfReader


def extract_text_from_pdf(ruta):
    try:
        lector = PdfReader(ruta)
        textos = []

        for pagina in lector.pages:
            texto = pagina.extract_text() or ""
            textos.append(texto)

        return textos

    except Exception as error:
        print(f"Error al leer {ruta}: {error}")
        return []
