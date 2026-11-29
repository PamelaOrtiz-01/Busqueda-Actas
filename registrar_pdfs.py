
import os

from actas_sqlite import (
    open_database,
    close_database,
    registrar_archivo
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CARPETA_PDFS = os.path.join(BASE_DIR, "pdfs")


def registrar_pdfs():
    conexion = open_database()
    encontrados = 0
    registrados = 0

    try:
        for nombre in os.listdir(CARPETA_PDFS):
            if not nombre.lower().endswith(".pdf"):
                continue

            ruta = os.path.join(CARPETA_PDFS, nombre)
            encontrados += 1

            antes = conexion.total_changes

            archivo_id = registrar_archivo(
                conexion,
                ruta,
                titulo=os.path.splitext(nombre)[0]
            )

            if conexion.total_changes > antes:
                registrados += 1
                print(f"Registrado: {nombre}")
            else:
                print(f"Ya registrado: {nombre}")

        print("\nPDF encontrados:", encontrados)
        print("PDF nuevos registrados:", registrados)

    finally:
        close_database(conexion)


if __name__ == "__main__":
    registrar_pdfs()
