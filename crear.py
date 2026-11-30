import sqlite3

# Nombre de la base de datos
DB_PATH = "actas.db"

def crear_base_datos():
    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        cursor.execute("PRAGMA foreign_keys = ON;")

        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS URL (
                url_id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha_registro TEXT NOT NULL,
                url_pegado TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS CARPETA (
                carpeta_id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS ARCHIVO (
                archivo_id INTEGER PRIMARY KEY AUTOINCREMENT,
                url_id INTEGER NOT NULL,
                anio INTEGER,
                categoria TEXT,
                texto_enlace TEXT,
                url_encontrado TEXT NOT NULL,
                ruta_local TEXT,
                hash_sha256 TEXT UNIQUE,
                FOREIGN KEY (url_id) REFERENCES URL(url_id)
            );

            CREATE TABLE IF NOT EXISTS ARCHIVO_DETALLES (
                detalle_id INTEGER PRIMARY KEY AUTOINCREMENT,
                archivo_id INTEGER NOT NULL UNIQUE,
                fecha_publicacion TEXT,
                FOREIGN KEY (archivo_id) REFERENCES ARCHIVO(archivo_id)
            );

            CREATE TABLE IF NOT EXISTS PAGINAS (
                pagina_id INTEGER PRIMARY KEY AUTOINCREMENT,
                archivo_id INTEGER NOT NULL,
                numero_pagina INTEGER NOT NULL,
                texto_original TEXT NOT NULL,
                texto_normalizado TEXT NOT NULL,
                FOREIGN KEY (archivo_id) REFERENCES ARCHIVO(archivo_id)
            );

            CREATE TABLE IF NOT EXISTS BOOKMARK (
                bookmark_id INTEGER PRIMARY KEY AUTOINCREMENT,
                archivo_id INTEGER NOT NULL,
                carpeta_id INTEGER NOT NULL,
                fecha_guardado TEXT NOT NULL,
                FOREIGN KEY (archivo_id) REFERENCES ARCHIVO(archivo_id),
                FOREIGN KEY (carpeta_id) REFERENCES CARPETA(carpeta_id),
                UNIQUE (archivo_id, carpeta_id)
            );

            CREATE TABLE IF NOT EXISTS DESCARGA (
                descarga_id INTEGER PRIMARY KEY AUTOINCREMENT,
                archivo_id INTEGER NOT NULL UNIQUE,
                FOREIGN KEY (archivo_id) REFERENCES ARCHIVO(archivo_id)
            );
        """)

        conn.commit()
        print("Base de datos creada correctamente.")

    except sqlite3.Error as e:
        print(f"Error al crear la base de datos: {e}")

    finally:
        conn.close()


if __name__ == "__main__":
    crear_base_datos()