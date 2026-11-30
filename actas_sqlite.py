
# Operaciones de la base de datos del repositorio digital con SQLite

import sqlite3
import os
import hashlib
from datetime import date, datetime
from urllib.parse import urlsplit, urlunsplit

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "actas_nueva.db")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS URL (
    url_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_registro TEXT NOT NULL,
    url_pegado TEXT NOT NULL,
    url_normalizada TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS AUTOR (
    autor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS FECHA (
    fecha_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_publicacion TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS ARCHIVO (
    archivo_id INTEGER PRIMARY KEY AUTOINCREMENT,
    url_id INTEGER NOT NULL,
    fecha_id INTEGER NOT NULL,
    texto_enlace TEXT,
    url_encontrado TEXT NOT NULL,
    ruta_local TEXT,
    nombre_original TEXT,
    nombre_almacenado TEXT,
    hash_sha256 TEXT UNIQUE,
    titulo TEXT,
    FOREIGN KEY (url_id) REFERENCES URL(url_id),
    FOREIGN KEY (fecha_id) REFERENCES FECHA(fecha_id)
);

CREATE TABLE IF NOT EXISTS ARCHIVO_AUTOR (
    archivo_id INTEGER NOT NULL,
    autor_id INTEGER NOT NULL,
    PRIMARY KEY (archivo_id, autor_id),
    FOREIGN KEY (archivo_id) REFERENCES ARCHIVO(archivo_id)
        ON DELETE CASCADE,
    FOREIGN KEY (autor_id) REFERENCES AUTOR(autor_id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ARCHIVO_DETALLES (
    detalle_id INTEGER PRIMARY KEY AUTOINCREMENT,
    archivo_id INTEGER NOT NULL UNIQUE,
    titulo TEXT,
    fecha_publicacion TEXT,
    descripcion TEXT,
    palabras_clave TEXT,
    FOREIGN KEY (archivo_id) REFERENCES ARCHIVO(archivo_id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS PAGINAS (
    pagina_id INTEGER PRIMARY KEY AUTOINCREMENT,
    archivo_id INTEGER NOT NULL,
    numero_pagina INTEGER NOT NULL,
    texto_original TEXT,
    texto_normalizado TEXT,
    FOREIGN KEY (archivo_id) REFERENCES ARCHIVO(archivo_id)
        ON DELETE CASCADE,
    UNIQUE (archivo_id, numero_pagina)
);

CREATE TABLE IF NOT EXISTS BOOKMARK (
    bookmark_id INTEGER PRIMARY KEY AUTOINCREMENT,
    archivo_id INTEGER NOT NULL,
    fecha_creacion TEXT,
    FOREIGN KEY (archivo_id) REFERENCES ARCHIVO(archivo_id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS CARPETA (
    carpeta_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    fecha_creacion TEXT
);

CREATE TABLE IF NOT EXISTS DESCARGA (
    descarga_id INTEGER PRIMARY KEY AUTOINCREMENT,
    archivo_id INTEGER NOT NULL,
    fecha_descarga TEXT,
    ruta_descarga TEXT,
    FOREIGN KEY (archivo_id) REFERENCES ARCHIVO(archivo_id)
        ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_archivo_url
ON ARCHIVO(url_id);

CREATE INDEX IF NOT EXISTS idx_archivo_fecha
ON ARCHIVO(fecha_id);

CREATE INDEX IF NOT EXISTS idx_paginas_archivo
ON PAGINAS(archivo_id);

CREATE INDEX IF NOT EXISTS idx_paginas_normalizado
ON PAGINAS(texto_normalizado);
"""

def open_database():
    """Abre la conexión y crea las tablas si no existen."""

    conexion = sqlite3.connect(DB_PATH)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    conexion.execute("PRAGMA busy_timeout = 5000")

    conexion.executescript(SCHEMA_SQL)
    conexion.commit()

    return conexion

def close_database(conexion):
    """Cierra la conexión a la base de datos."""

    if conexion:
        conexion.close()

def create_insert_statement(table_name: str, data: dict) -> str:
    """ Create an SQL INSERT statement for the given table and data """
    columns = ', '.join(data.keys())
    placeholders = ', '.join(['?'] * len(data))
    sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
    return sql

def insert_data(conn, table_name: str, data: dict):
    """ Insert data into the specified table """
    try:
        sql = create_insert_statement(table_name, data)
        cur = conn.cursor()
        cur.execute(sql, tuple(data.values()))
        conn.commit()
        return cur.lastrowid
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

def retrieve_data_with_query_parameters(conn, query: str, parameters=()) -> list:
    """ Retrieve data from the database using a custom SQL query
    Returns a list of dictionaries, where each dictionary represents a row in the result set.
    """
    cur = conn.cursor()
    cur.execute(query, parameters)
    fields = [description[0] for description in cur.description]
    rows = [dict(zip(fields, row)) for row in cur.fetchall()]
    return rows  

def guardar_archivos(conn, url_id, lista_datos:list):
    lista_archivos_id = []
    for dict in lista_datos:
        dict["url_id"] = url_id
        archivo_id = insert_data(conn, "ARCHIVO", dict)
        
        if archivo_id is not None:
            lista_archivos_id.append({
                "archivo_id": archivo_id,
                "ruta_local": dict['ruta_local']
            })
            
    return lista_archivos_id

def guardar_contenido(conn, archivo_id, lista_datos:list):
    try:
        cur = conn.cursor()

        for pagina in lista_datos:
            datos = {
                "archivo_id": archivo_id,
                "numero_pagina": pagina['numero_pagina'],
                "texto_original": pagina['texto_original'],
                "texto_normalizado": pagina['texto_normalizado']
            }

            sql = create_insert_statement("PAGINAS", datos)
            cur.execute(sql, tuple(datos.values()))

        conn.commit()

    except sqlite3.Error as e:
        conn.rollback()
        print(f"Error al guardar las páginas: {e}")
        
def guardar_autor(conn, nombre):
    nombre_revision = nombre.strip()
    if nombre_revision == "":
        nombre_revision = "Sin especificar"
        
    query = """
        SELECT autor_id FROM AUTOR WHERE nombre = ?;
    """
    resultado = retrieve_data_with_query_parameters(conn, query, (nombre_revision,))

    if resultado:
        return resultado[0]['autor_id']

    datos_autor = {"nombre": nombre_revision}
    return insert_data(conn, "AUTOR", datos_autor)

def agregar_cola_descargas(conn, archivo):
    query = """
        SELECT archivo_id FROM DESCARGA WHERE archivo_id = ?; 
    """
    resultado = retrieve_data_with_query_parameters(conn, query, (archivo,))
    
    if resultado:
        return "El archivo ya está en la cola de descargas."
    else:
        archivo_id = {"archivo_id": archivo}
        insert_data(conn, "DESCARGA", archivo_id)
        return "El archivo se añadió a la cola de descargas."

def remover_de_descargas(conn, lista_ids):
    cur = conn.cursor()
    for id in lista_ids:
        query = "DELETE FROM DESCARGA WHERE archivo_id = ?;"
        cur.execute(query, (id,))
    conn.commit()

def vaciar_lista(conn):
    cur = conn.cursor()
    query = "DELETE FROM DESCARGA;"
    cur.execute(query, (id,))
    conn.commit()

# ESTE
def descargar_archivos_queue(conn, lista_ids):
    pass


    
    

#here
def obtener_urls(conexion):
    """Obtiene todas las URL registradas."""

    resultados = conexion.execute("""
        SELECT *
        FROM URL
        ORDER BY fecha_registro DESC
    """).fetchall()

    return [dict(fila) for fila in resultados]


def insertar_autor(conexion, nombre):
    """Registra un autor y devuelve su identificador."""

    if not nombre:
        return None

    nombre = nombre.strip()

    if not nombre:
        return None

    conexion.execute("""
        INSERT OR IGNORE INTO AUTOR(nombre)
        VALUES (?)
    """, (nombre,))

    resultado = conexion.execute("""
        SELECT autor_id
        FROM AUTOR
        WHERE nombre = ?
    """, (nombre,)).fetchone()

    return resultado["autor_id"]


def insertar_archivo_autor(conexion, archivo_id, autor_id):
    """Relaciona un archivo con un autor."""

    if archivo_id is None or autor_id is None:
        return

    conexion.execute("""
        INSERT OR IGNORE INTO ARCHIVO_AUTOR(
            archivo_id,
            autor_id
        )
        VALUES (?, ?)
    """, (archivo_id, autor_id))


def registrar_autores_archivo(conexion, archivo_id, autores):
    """Registra varios autores y los relaciona con un archivo."""

    if isinstance(autores, str):
        autores = [autores]

    for nombre in autores or []:
        autor_id = insertar_autor(conexion, nombre)

        if autor_id:
            insertar_archivo_autor(
                conexion,
                archivo_id,
                autor_id
            )


def obtener_autores(conexion):
    """Obtiene los autores registrados."""

    resultados = conexion.execute("""
        SELECT
            AU.autor_id,
            AU.nombre,
            COUNT(AA.archivo_id) AS total_archivos
        FROM AUTOR AU
        LEFT JOIN ARCHIVO_AUTOR AA
            ON AU.autor_id = AA.autor_id
        GROUP BY AU.autor_id
        ORDER BY AU.nombre
    """).fetchall()

    return [dict(fila) for fila in resultados]


def obtener_archivos_por_autor(conexion, autor_id):
    """Consulta los archivos relacionados con un autor."""

    resultados = conexion.execute("""
        SELECT A.*
        FROM ARCHIVO A
        INNER JOIN ARCHIVO_AUTOR AA
            ON A.archivo_id = AA.archivo_id
        WHERE AA.autor_id = ?
        ORDER BY A.titulo
    """, (autor_id,)).fetchall()

    return [dict(fila) for fila in resultados]


def insertar_fecha(conexion, fecha_publicacion):
    """Registra una fecha y devuelve su identificador."""

    fecha_publicacion = (
        str(fecha_publicacion).strip()
        if fecha_publicacion
        else "No especificado"
    )

    conexion.execute("""
        INSERT OR IGNORE INTO FECHA(fecha_publicacion)
        VALUES (?)
    """, (fecha_publicacion,))

    resultado = conexion.execute("""
        SELECT fecha_id
        FROM FECHA
        WHERE fecha_publicacion = ?
    """, (fecha_publicacion,)).fetchone()

    return resultado["fecha_id"]


def obtener_fechas(conexion):
    """Obtiene las fechas de publicación registradas."""

    resultados = conexion.execute("""
        SELECT *
        FROM FECHA
        ORDER BY fecha_publicacion DESC
    """).fetchall()

    return [dict(fila) for fila in resultados]


def calcular_hash(ruta):
    """Calcula el SHA256 de un archivo."""

    sha256 = hashlib.sha256()

    with open(ruta, "rb") as archivo:
        for bloque in iter(lambda: archivo.read(8192), b""):
            sha256.update(bloque)

    return sha256.hexdigest()


def obtener_archivo_por_nombre(conexion, nombre):
    """Busca un archivo por su nombre original o almacenado."""

    resultado = conexion.execute("""
        SELECT *
        FROM ARCHIVO
        WHERE nombre_original = ?
           OR nombre_almacenado = ?
    """, (nombre, nombre)).fetchone()

    return dict(resultado) if resultado else None


def obtener_archivo_por_id(conexion, archivo_id):
    """Busca un archivo por su identificador."""

    resultado = conexion.execute("""
        SELECT *
        FROM ARCHIVO
        WHERE archivo_id = ?
    """, (archivo_id,)).fetchone()

    return dict(resultado) if resultado else None


def registrar_archivo(
    conexion,
    ruta,
    url=None,
    titulo=None,
    texto_enlace=None,
    url_encontrado=None
):
    """Registra un PDF y evita duplicados mediante SHA256."""

    if not os.path.isfile(ruta):
        raise FileNotFoundError(f"No existe el archivo: {ruta}")

    nombre = os.path.basename(ruta)
    hash_pdf = calcular_hash(ruta)

    existente = conexion.execute("""
        SELECT archivo_id
        FROM ARCHIVO
        WHERE hash_sha256 = ?
    """, (hash_pdf,)).fetchone()

    if existente:
        return existente["archivo_id"]

    url = url or "archivo://" + nombre
    url_id = insertar_url(conexion, url)

    fecha_id = insertar_fecha(
        conexion,
        "No especificado"
    )

    conexion.execute("""
        INSERT INTO ARCHIVO (
            url_id,
            fecha_id,
            texto_enlace,
            url_encontrado,
            ruta_local,
            nombre_original,
            nombre_almacenado,
            hash_sha256,
            titulo
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        url_id,
        fecha_id,
        texto_enlace or nombre,
        url_encontrado or url,
        os.path.abspath(ruta),
        nombre,
        nombre,
        hash_pdf,
        titulo or os.path.splitext(nombre)[0]
    ))

    resultado = conexion.execute("""
        SELECT archivo_id
        FROM ARCHIVO
        WHERE hash_sha256 = ?
    """, (hash_pdf,)).fetchone()

    conexion.commit()

    return resultado["archivo_id"]


def obtener_archivos(conexion):
    """Obtiene todos los archivos PDF registrados."""

    resultados = conexion.execute("""
        SELECT
            A.*,
            F.fecha_publicacion
        FROM ARCHIVO A
        LEFT JOIN FECHA F
            ON A.fecha_id = F.fecha_id
        ORDER BY A.archivo_id DESC
    """).fetchall()

    return [dict(fila) for fila in resultados]


def actualizar_archivo(conexion, archivo_id, datos):
    """Actualiza los datos principales de un archivo."""

    campos_permitidos = {
        "titulo",
        "ruta_local",
        "nombre_original",
        "nombre_almacenado",
        "texto_enlace",
        "url_encontrado"
    }

    campos = []
    valores = []

    for campo, valor in datos.items():
        if campo in campos_permitidos:
            campos.append(f"{campo} = ?")
            valores.append(valor)

    if not campos:
        return False

    valores.append(archivo_id)

    conexion.execute(
        f"""
        UPDATE ARCHIVO
        SET {', '.join(campos)}
        WHERE archivo_id = ?
        """,
        valores
    )

    conexion.commit()
    return True

def insertar_archivo_detalles(
    conexion,
    archivo_id,
    titulo=None,
    fecha_publicacion=None,
    descripcion=None,
    palabras_clave=None
):
    """Guarda los detalles adicionales de un archivo."""

    fecha = fecha_publicacion or "No especificado"

    fecha_id = insertar_fecha(conexion, fecha)

    conexion.execute("""
        UPDATE ARCHIVO
        SET titulo = ?,
            fecha_id = ?
        WHERE archivo_id = ?
    """, (
        titulo,
        fecha_id,
        archivo_id
    ))

    conexion.execute("""
        INSERT INTO ARCHIVO_DETALLES (
            archivo_id,
            titulo,
            fecha_publicacion,
            descripcion,
            palabras_clave
        )
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(archivo_id)
        DO UPDATE SET
            titulo = excluded.titulo,
            fecha_publicacion = excluded.fecha_publicacion,
            descripcion = excluded.descripcion,
            palabras_clave = excluded.palabras_clave
    """, (
        archivo_id,
        titulo,
        fecha,
        descripcion,
        palabras_clave
    ))

    conexion.commit()


def obtener_detalles_archivo(conexion, archivo_id):
    """Consulta los detalles de un archivo."""

    resultado = conexion.execute("""
        SELECT *
        FROM ARCHIVO_DETALLES
        WHERE archivo_id = ?
    """, (archivo_id,)).fetchone()

    return dict(resultado) if resultado else None



def guardar_texto_pdf(conexion, archivo_id, paginas):
    """Guarda el texto extraído de cada página del PDF."""

    conexion.execute("""
        DELETE FROM PAGINAS
        WHERE archivo_id = ?
    """, (archivo_id,))

    for pagina in paginas:
        original = pagina.get("texto_original", "")

        normalizado = pagina.get(
            "texto_normalizado",
            original.lower()
        )

        conexion.execute("""
            INSERT INTO PAGINAS (
                archivo_id,
                numero_pagina,
                texto_original,
                texto_normalizado
            )
            VALUES (?, ?, ?, ?)
        """, (
            archivo_id,
            pagina["numero_pagina"],
            original,
            normalizado
        ))

    conexion.commit()


def obtener_paginas_archivo(conexion, archivo_id):
    """Obtiene todas las páginas de un archivo."""

    resultados = conexion.execute("""
        SELECT *
        FROM PAGINAS
        WHERE archivo_id = ?
        ORDER BY numero_pagina
    """, (archivo_id,)).fetchall()

    return [dict(fila) for fila in resultados]


def obtener_texto_archivo(conexion, archivo_id):
    """Une el texto de todas las páginas de un archivo."""

    resultados = conexion.execute("""
        SELECT texto_original
        FROM PAGINAS
        WHERE archivo_id = ?
        ORDER BY numero_pagina
    """, (archivo_id,)).fetchall()

    return "\n".join(
        fila["texto_original"] or ""
        for fila in resultados
    )


def guardar_datos_extraidos(conexion, archivo_id, datos):
    """Guarda título, fecha y autores extraídos del PDF."""

    titulo = datos.get("titulo")
    fecha = datos.get(
        "fecha_publicacion",
        "No especificado"
    )

    autores = datos.get("autores", [])

    if not autores and datos.get("autor"):
        if datos["autor"] != "No especificado":
            autores = [datos["autor"]]

    insertar_archivo_detalles(
        conexion,
        archivo_id,
        titulo=titulo,
        fecha_publicacion=fecha
    )

    registrar_autores_archivo(
        conexion,
        archivo_id,
        autores
    )

    conexion.commit()


def obtener_documentos_para_busqueda(conexion):
    """Obtiene los documentos y su contenido para el buscador."""

    resultados = conexion.execute("""
        SELECT
            A.archivo_id,
            A.titulo,
            A.ruta_local AS ruta,
            A.nombre_original,
            A.nombre_almacenado,
            F.fecha_publicacion AS fecha,
            GROUP_CONCAT(DISTINCT AU.nombre) AS autor,
            GROUP_CONCAT(P.texto_normalizado, ' ') AS contenido
        FROM ARCHIVO A
        LEFT JOIN FECHA F
            ON A.fecha_id = F.fecha_id
        LEFT JOIN ARCHIVO_AUTOR AA
            ON A.archivo_id = AA.archivo_id
        LEFT JOIN AUTOR AU
            ON AA.autor_id = AU.autor_id
        LEFT JOIN PAGINAS P
            ON A.archivo_id = P.archivo_id
        GROUP BY A.archivo_id
        ORDER BY A.titulo
    """).fetchall()

    return [dict(fila) for fila in resultados]


def buscar_archivos_por_titulo(conexion, consulta):
    """Busca archivos por título."""

    resultados = conexion.execute("""
        SELECT *
        FROM ARCHIVO
        WHERE titulo LIKE ?
        ORDER BY titulo
    """, (f"%{consulta}%",)).fetchall()

    return [dict(fila) for fila in resultados]


def buscar_en_contenido(conexion, consulta):
    """Busca palabras dentro del texto de las páginas."""

    resultados = conexion.execute("""
        SELECT DISTINCT
            A.archivo_id,
            A.titulo,
            A.ruta_local,
            P.numero_pagina,
            P.texto_original
        FROM PAGINAS P
        INNER JOIN ARCHIVO A
            ON P.archivo_id = A.archivo_id
        WHERE P.texto_normalizado LIKE ?
        ORDER BY A.titulo, P.numero_pagina
    """, (f"%{consulta.lower()}%",)).fetchall()

    return [dict(fila) for fila in resultados]


def agregar_bookmark(conexion, archivo_id):
    """Agrega un marcador a un archivo."""

    conexion.execute("""
        INSERT INTO BOOKMARK(archivo_id, fecha_creacion)
        VALUES (?, ?)
    """, (
        archivo_id,
        datetime.now().isoformat(timespec="seconds")
    ))

    conexion.commit()


def obtener_bookmarks(conexion):
    """Consulta los archivos guardados como marcadores."""

    resultados = conexion.execute("""
        SELECT
            B.bookmark_id,
            B.fecha_creacion,
            A.archivo_id,
            A.titulo,
            A.ruta_local
        FROM BOOKMARK B
        INNER JOIN ARCHIVO A
            ON B.archivo_id = A.archivo_id
        ORDER BY B.fecha_creacion DESC
    """).fetchall()

    return [dict(fila) for fila in resultados]


def eliminar_bookmark(conexion, bookmark_id):
    """Elimina un marcador."""

    conexion.execute("""
        DELETE FROM BOOKMARK
        WHERE bookmark_id = ?
    """, (bookmark_id,))

    conexion.commit()

# CARPETAS

def insertar_carpeta(conexion, nombre):
    """Crea una carpeta."""

    conexion.execute("""
        INSERT OR IGNORE INTO CARPETA(
            nombre,
            fecha_creacion
        )
        VALUES (?, ?)
    """, (
        nombre.strip(),
        datetime.now().isoformat(timespec="seconds")
    ))

    conexion.commit()


def obtener_carpetas(conexion):
    """Obtiene todas las carpetas."""

    resultados = conexion.execute("""
        SELECT *
        FROM CARPETA
        ORDER BY nombre
    """).fetchall()

    return [dict(fila) for fila in resultados]

# DESCARGAS

def registrar_descarga(conexion, archivo_id, ruta_descarga=None):
    """Registra la descarga de un documento."""

    conexion.execute("""
        INSERT INTO DESCARGA(
            archivo_id,
            fecha_descarga,
            ruta_descarga
        )
        VALUES (?, ?, ?)
    """, (
        archivo_id,
        datetime.now().isoformat(timespec="seconds"),
        ruta_descarga
    ))

    conexion.commit()


def obtener_descargas(conexion):
    """Consulta el historial de descargas."""

    resultados = conexion.execute("""
        SELECT
            D.*,
            A.titulo,
            A.nombre_original
        FROM DESCARGA D
        INNER JOIN ARCHIVO A
            ON D.archivo_id = A.archivo_id
        ORDER BY D.fecha_descarga DESC
    """).fetchall()

    return [dict(fila) for fila in resultados]

# ELIMINACIÓN DE ARCHIVOS

def eliminar_archivo(conexion, archivo_id):
    """Elimina un archivo y sus relaciones dependientes."""

    conexion.execute("""
        DELETE FROM ARCHIVO
        WHERE archivo_id = ?
    """, (archivo_id,))

    conexion.commit()

# ESTADÍSTICAS


def obtener_estadisticas(conexion):
    """Devuelve el total de registros de las tablas principales."""

    tablas = [
        "URL",
        "AUTOR",
        "FECHA",
        "ARCHIVO",
        "ARCHIVO_AUTOR",
        "ARCHIVO_DETALLES",
        "PAGINAS"
    ]

    estadisticas = {}

    for tabla in tablas:
        resultado = conexion.execute(
            f"SELECT COUNT(*) AS total FROM {tabla}"
        ).fetchone()

        estadisticas[tabla.lower()] = resultado["total"]

    return estadisticas

# PRUEBA DEL MÓDULO

if __name__ == "__main__":
    conexion = None

    try:
        conexion = open_database()

        print("Base de datos:", DB_PATH)
        print("Conexión correcta.")

        estadisticas = obtener_estadisticas(conexion)

        print("\nEstadísticas:")

        for tabla, total in estadisticas.items():
            print(f"{tabla}: {total}")

    except sqlite3.Error as error:
        print("Error de SQLite:", error)

    finally:
        close_database(conexion)
