# Database operations for the digital repository app with SQLite

import sqlite3
import os
import pandas as pd
from typing import Optional
from datetime import date

def create_database(db_path: str):
    """ Create a new SQLite database and return the connection """
    conn = sqlite3.connect(db_path)
    return conn

def open_database(db_path: str):
    """ Open an existing SQLite database and return the connection """
    conn = sqlite3.connect(db_path)
    return conn

def create_table(conn, create_table_sql: str):
    """ Create a table from the create_table_sql statement """
    try:
        c = conn.cursor()
        c.execute(create_table_sql)
    except sqlite3.Error as e:
        print(e)
        
def create_insert_statement(table_name: str, data: dict) -> str:
    """ Create an SQL INSERT statement for the given table and data """
    columns = ', '.join(data.keys())
    placeholders = ', '.join(['?'] * len(data))
    sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
    return sql

def update_folder_name(conn, carpeta_id: int, data: dict) -> bool:
    """Update the bookmark folder name"""
    cur = conn.cursor()
    cur.execute(
        # carpeta_id,nombre
        """UPDATE CARPETA
           SET nombre = ?
           WHERE carpeta_id = ?""",
        (
            data['nombre'],
            carpeta_id,
        ),
    )
    conn.commit()
    return cur.rowcount > 0

def insert_data(conn, table_name: str, data: dict):
    """ Insert data into the specified table """
    try:
        sql = create_insert_statement(table_name, data)
        cur = conn.cursor()
        cur.execute(sql, tuple(data.values()))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error inserting data into {table_name}: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
        
def retrieve_data(conn, table_name: str) -> list:
    """ Retrieve all data from the specified table """
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {table_name}")
    rows = cur.fetchall()
    return rows

def retrieve_data_with_query(conn, query: str) -> list:
    """ Retrieve data from the database using a custom SQL query
    Returns a list of dictionaries, where each dictionary represents a row in the result set.
    """
    cur = conn.cursor()
    cur.execute(query)
    fields = [description[0] for description in cur.description]
    rows = [dict(zip(fields, row)) for row in cur.fetchall()]
    return rows

# AQUI VAN LAS OTRAS PETICIONES
# INICIO
def normalizar_url(url: str) -> str:
    """Return a canonical URL for matching and storage."""
    url = url.strip()

    # Remove http/https
    scheme_separator = url.find("://")
    if scheme_separator != -1:
        url = url[scheme_separator + 3:]

    url = url.split("#", 1)[0]
    if "?" in url:
        base, query = url.split("?", 1)
    else:
        base, query = url, ""

    base = base.strip("/")
    host, separator, path = base.partition("/")
    host = host.lower()

    if host.startswith("www."):
        host = host[4:]

    if host.endswith(":80"):
        host = host[:-3]
    elif host.endswith(":443"):
        host = host[:-4]

    canonical = "https://" + host
    if separator and path:
        canonical += "/" + path.rstrip("/")
    if query:
        canonical += "?" + query

    return canonical

def insertar_url(conn, url: str):
    """Inserta y devuelve el ID de una URL."""
    cur = conn.cursor()
    cur.execute("INSERT INTO URL (fecha_registro, url_pegado) VALUES (?, ?)", (date.today().isoformat(), url),)
    conn.commit()
    return cur.lastrowid

def ver_ultimos_archivos (conn) -> list:
    query_vad = """
    SELECT
        ARCHIVO.archivo_id,
        ARCHIVO.titulo,
        AUTOR.nombre,
        FECHA.fecha_publicacion,
    FROM ARCHIVO    
    LEFT JOIN ARCHIVO_AUTOR ON ARCHIVO.archivo_id = ARCHIVO_AUTOR.archivo_id
    LEFT JOIN AUTOR ON ARCHIVO_AUTOR.autor_id = AUTOR.autor_id
    INNER JOIN FECHA ON ARCHIVO.fecha_id = FECHA.fecha_id
    ORDER BY ARCHIVO.archivo_id DESC
    LIMIT 3;
    """
    return retrieve_data_with_query(conn, query_vad)

# INSERTAR PDFS DESCARGADOS A LA BASE DE DATOS
def insertar_pdfs_descargados(conn, lista):
    for documento in lista:
        query_hash = "SELECT hash_sha256 FROM ARCHIVO WHERE hash_sha256 = ?"
        resultado_hash = retrieve_data_with_query(conn, query_hash, (documento["hash_sha256"],))

        if resultado_hash:
            print(f"El archivo con hash {documento['hash_sha256']} ya aparece en la base de datos.")
            continue
        
        query_url = "SELECT url_id FROM URL WHERE url_pegado = ?"
        resultado_url = retrieve_data_with_query(conn, query_url, (documento["url_pegado"],))
        url_id = resultado_url[0]["url_id"]

        datos_archivo = {
            "url_id": url_id,
            "texto_enlace": documento["texto_enlace"],
            "url_encontrado": documento["url_encontrado"],
            "ruta_local": documento["ruta_local"],
            "hash_sha256": documento["hash_sha256"]
        }

        insert_data(conn, "ARCHIVO", datos_archivo)

# INSERTAR PAGINAS
def insertar_paginas(conn, lista):
    for documento in lista:
        query_ruta = "SELECT ruta FROM ARCHIVO WHERE ruta = ?"
        resultado_hash = retrieve_data_with_query(conn, query_ruta, (documento["ruta"],))

        if resultado_hash:
            print(f"El archivo con hash {documento['hash_sha256']} ya aparece en la base de datos.")
            continue
        
        query_url = "SELECT url_id FROM URL WHERE url_pegado = ?"
        resultado_url = retrieve_data_with_query(conn, query_url, (documento["url_pegado"],))
        url_id = resultado_url[0]["url_id"]

        datos_archivo = {
            "url_id": url_id,
            "texto_enlace": documento["texto_enlace"],
            "url_encontrado": documento["url_encontrado"],
            "ruta_local": documento["ruta_local"],
            "hash_sha256": documento["hash_sha256"]
        }

        insert_data(conn, "ARCHIVO", datos_archivo)

# ARCHIVOS DISPONIBLES
def contar_total_archivos (conn) -> int:
    """ Retrieve the number of files in the repository """
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(archivo_id) FROM ARCHIVO")
    rows = cur.fetchone()
    return rows[0]

def ver_archivos_disponibles (conn) -> list:
    query_vad = """
    SELECT
        ARCHIVO.archivo_id,
        ARCHIVO.titulo,
        AUTOR.nombre,
        FECHA.fecha_publicacion,
    FROM ARCHIVO    
    LEFT JOIN ARCHIVO_AUTOR ON ARCHIVO.archivo_id = ARCHIVO_AUTOR.archivo_id
    LEFT JOIN AUTOR ON ARCHIVO_AUTOR.autor_id = AUTOR.autor_id
    INNER JOIN FECHA ON ARCHIVO.fecha_id = FECHA.fecha_id
    ORDER BY ARCHIVO.titulo;
    """
    return retrieve_data_with_query(conn, query_vad)

# POR AUTOR
def contar_total_autores (conn) -> int:
    """ Retrieve the number of authors in the repository """
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(autor_id) FROM AUTOR")
    rows = cur.fetchone()
    return rows[0]

def listar_autor_numero_archivos(conn) -> list:
    """Retrieve the author and the number of files to their name """
    query_launa = """
    SELECT
        AUTOR.autor_id,
        COALESCE(AUTOR.nombre, 'No especificado') AS autor,
        COUNT(DISTINCT ARCHIVO.archivo_id)
    FROM ARCHIVO
    LEFT JOIN ARCHIVO_AUTOR ON ARCHIVO.archivo_id = ARCHIVO_AUTOR.archivo_id
    LEFT JOIN AUTOR ON ARCHIVO_AUTOR.autor_id = AUTOR.autor_id
    GROUP BY AUTOR.autor_id, AUTOR.nombre
    ORDER BY autor;
    """
    return retrieve_data_with_query(conn, query_launa)

def ver_archivos_por_autor(conn, autor_id) -> list:
    query_vapau = """
    SELECT
        ARCHIVO.archivo_id,
        ARCHIVO.titulo,
        AUTOR.nombre,
        FECHA.fecha_publicacion,
    FROM AUTOR    
    LEFT JOIN ARCHIVO_AUTOR ON AUTOR.autor_id = ARCHIVO_AUTOR.autor_id
    LEFT JOIN ARCHIVO ON ARCHIVO_AUTOR.archivo_id = ARCHIVO.archivo_id
    INNER JOIN FECHA ON ARCHIVO.fecha_id = FECHA.fecha_id
    WHERE AUTOR.autor_id = ?
    ORDER BY ARCHIVO.titulo;
    """
    return retrieve_data_with_query(conn, query_vapau, (autor_id,))

# POR AÑO
def listar_anio_numero_archivos(conn) -> list:
    query_lanna = """
    SELECT
        CASE
            WHEN FECHA.fecha_publicacion IS NULL
                OR FECHA.fecha_publicacion NOT GLOB '[0-9][0-9][0-9][0-9]*'
                THEN 'No especificado'
            ELSE strftime('%Y', FECHA.fecha_publicacion)
        END AS anio,
        COUNT(ARCHIVO.archivo_id)
    FROM FECHA
    LEFT JOIN ARCHIVO
        ON FECHA.fecha_id = ARCHIVO.fecha_id
    GROUP BY anio
    ORDER BY anio;
    """
    return retrieve_data_with_query(conn, query_lanna)

def ver_archivos_por_anio(conn, anio) -> list:
    query_vapan = """
    SELECT
        ARCHIVO.archivo_id,
        ARCHIVO.titulo,
        AUTOR.nombre,
        FECHA.fecha_publicacion,
    FROM FECHA
    INNER JOIN ARCHIVO ON FECHA.fecha_id = ARCHIVO.fecha_id
    LEFT JOIN ARCHIVO_AUTOR ON ARCHIVO.archivo_id = ARCHIVO_AUTOR.archivo_id
    LEFT JOIN AUTOR ON ARCHIVO_AUTOR.autor_id = AUTOR.autor_id
    WHERE
        CASE
            WHEN FECHA.fecha_publicacion IS NULL
                THEN 'No especificado'
            ELSE SUBSTR(FECHA.fecha_publicacion, 1, 4)
        END = ?
    ORDER BY ARCHIVO.titulo;
    """
    return retrieve_data_with_query(conn, query_vapan, (anio,))

# DETALLES DEL ARCHIVO
def ver_detalles_archivo(conn, archivo_id) -> list:
    query_vda = """
    SELECT
        ARCHIVO.archivo_id,
        ARCHIVO.titulo,
        AUTOR.autor_id,
        AUTOR.nombre,
        FECHA.fecha_id,
        FECHA.fecha_publicacion,
        URL.url_id,
        URL.fecha_registro,
        URL.url_pegado
    FROM ARCHIVO
    LEFT JOIN ARCHIVO_AUTOR ON ARCHIVO.archivo_id = ARCHIVO_AUTOR.archivo_id
    LEFT JOIN AUTOR ON ARCHIVO_AUTOR.autor_id = AUTOR.autor_id
    INNER JOIN FECHA ON ARCHIVO.fecha_id = FECHA.fecha_id
    INNER JOIN URL ON ARCHIVO.url_id = URL.url_id
    WHERE ARCHIVO.archivo_id = ?;
    """
    return retrieve_data_with_query(conn, query_vda, (archivo_id,))

# BOOKMARKS
def contar_total_carpetas (conn) -> int:
    """ Retrieve the number of bookmark folders in the repository """
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(carpeta_id) FROM CARPETA")
    rows = cur.fetchone()
    return rows[0]

def listar_carpeta_numero_archivos(conn) -> list:
    query_lcna = """
    SELECT
        CARPETA.carpeta_id
        CARPETA.nombre,    
        COUNT (ARCHIVO.archivo_id)
    FROM CARPETA
    LEFT JOIN BOOKMARK ON CARPETA.carpeta_id = BOOKMARK.carpeta_id
    LEFT JOIN ARCHIVO ON BOOKMARK.archivo_id = ARCHIVO.archivo_id
    GROUP BY CARPETA.carpeta_id, CARPETA.nombre
    ORDER BY CARPETA.carpeta_id;
    """
    return retrieve_data_with_query(conn, query_lcna)

def archivos_guardados_en_carpetas(conn) -> list:
    query_agec = """
    SELECT
        CARPETA.carpeta_id,
        CARPETA.nombre,
        ARCHIVO.archivo_id,
        ARCHIVO.titulo,
        AUTOR.nombre,
        FECHA.fecha_publicacion
    FROM BOOKMARK
    INNER JOIN CARPETA ON BOOKMARK.carpeta_id = CARPETA.carpeta_id
    INNER JOIN ARCHIVO ON BOOKMARK.archivo_id = ARCHIVO.archivo_id
    LEFT JOIN ARCHIVO_AUTOR ON ARCHIVO.archivo_id = ARCHIVO_AUTOR.archivo_id
    LEFT JOIN AUTOR ON ARCHIVO_AUTOR.autor_id = AUTOR.autor_id
    INNER JOIN FECHA ON ARCHIVO.fecha_id = FECHA.fecha_id
    ORDER BY CARPETA.nombre, ARCHIVO.titulo;
    """
    return retrieve_data_with_query(conn, query_agec)

def ver_archivos_por_carpeta(conn, carpeta_id) -> list:
    query_vapc = """
    SELECT
        ARCHIVO.archivo_id,
        ARCHIVO.titulo,
        AUTOR.nombre,
        FECHA.fecha_publicacion
    FROM BOOKMARK
    INNER JOIN ARCHIVO ON BOOKMARK.archivo_id = ARCHIVO.archivo_id
    LEFT JOIN ARCHIVO_AUTOR ON ARCHIVO.archivo_id = ARCHIVO_AUTOR.archivo_id
    LEFT JOIN AUTOR ON ARCHIVO_AUTOR.autor_id = AUTOR.autor_id
    INNER JOIN FECHA ON ARCHIVO.fecha_id = FECHA.fecha_id
    WHERE BOOKMARK.carpeta_id = ?
    ORDER BY ARCHIVO.titulo;
    """
    return retrieve_data_with_query(conn, query_vapc, (carpeta_id,))

def remover_carpeta(conn, carpeta_id):
    conn.execute("DELETE FROM BOOKMARK WHERE carpeta_id = ?", (carpeta_id,))
    conn.execute("DELETE FROM CARPETA WHERE carpeta_id = ?", (carpeta_id,))
    conn.commit()

# Para editar el nombre de la carpeta es con el update_folder_name

# DESCARGAS
def ver_archivos_descarga(conn) -> list:
    query_vad = """
    SELECT
        ARCHIVO.archivo_id,
        ARCHIVO.titulo,
        AUTOR.nombre,
        FECHA.fecha_publicacion
    FROM DESCARGA
    INNER JOIN ARCHIVO ON DESCARGA.archivo_id = ARCHIVO.archivo_id
    LEFT JOIN ARCHIVO_AUTOR ON ARCHIVO.archivo_id = ARCHIVO_AUTOR.archivo_id
    LEFT JOIN AUTOR ON ARCHIVO_AUTOR.autor_id = AUTOR.autor_id
    INNER JOIN FECHA ON ARCHIVO.fecha_id = FECHA.fecha_id
    ORDER BY ARCHIVO.titulo;
    """
    return retrieve_data_with_query(conn, query_vad)

def remover_descarga(conn, archivo_id):
    conn.execute("DELETE FROM DESCARGA WHERE descarga_id = ?", (archivo_id,))
    conn.commit()
    
def vaciar_lista(conn):
    conn.execute("DELETE FROM DESCARGA")
    conn.commit()

# PARA CASOS ESPECIALES
def casos_especiales(conn):
    cur = conn.cursor()
    
    buscar_autor = cur.execute("SELECT autor_id FROM AUTOR WHERE nombre = ?", ("No especificado",)).fetchone() 
    if buscar_autor is None:
        autor_datos = {"nombre": "No especificado"}
        autor = create_insert_statement("AUTOR", autor_datos)
        cur.execute(autor, tuple(autor_datos.values())) 
    
    buscar_fecha = conn.execute("SELECT fecha_id FROM FECHA WHERE fecha_publicacion = ?", ("No especificado",)).fetchone()
    if buscar_fecha is None:
        fecha_datos = {"fecha_publicacion": "No especificado"}
        fecha = create_insert_statement("FECHA", fecha_datos)
        cur.execute(fecha, tuple(fecha_datos.values()))
        
    conn.commit()

def show_rows(rows: list):
    """ Print the rows retrieved from the database as a table """
    df = pd.DataFrame(rows)
    print(df)

def close_database(conn):
    """ Close the database connection """
    conn.close()
    
def main():
    """ Main function """
    db_path = os.path.join(os.path.dirname(__file__), 'actas.db')
    conn = create_database(db_path)
    casos_especiales(conn)
    
    # show the tables in the database
    print("Tables in the database:")
    tables = retrieve_data_with_query(conn, "SELECT name FROM sqlite_master WHERE type='table';")
    show_rows(tables)

    close_database(conn)

if __name__ == "__main__":
    main()