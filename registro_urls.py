import sqlite3

import os

from datetime import date

from urllib.parse import urlsplit, urlunsplit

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

def insertar_url(conn, url: str):
    """ Registrar una URL evitando duplicados.
    """

    if not isinstance(url, str) or not url.strip():
        raise ValueError("La URL no puede estar vacía.")

    url_original = url.strip()

    url_normalizada = normalizar_url(url_original)

    cur = conn.cursor()

    cur.execute(
        """
        SELECT url_id
        FROM URL
        WHERE url_normalizada = ?
        """,
        (url_normalizada,)
    )

    resultado = cur.fetchone()

    if resultado:
        return resultado[0]

    try:

        cur.execute(
            """
            INSERT OR IGNORE INTO URL (
                fecha_registro,
                url_pegado,
                url_normalizada
            )
            VALUES (?, ?, ?)
            """,
            (
                date.today().isoformat(),
                url_original,
                url_normalizada
            )
        )

        conn.commit()

        cur.execute(
            """
            SELECT url_id
            FROM URL
            WHERE url_normalizada = ?
            """,
            (url_normalizada,)
        )

        resultado = cur.fetchone()

        if resultado:
            return resultado[0]

        return None

    except sqlite3.Error as e:
        conn.rollback()
        print(f"Error al registrar la URL: {e}")
        return None
