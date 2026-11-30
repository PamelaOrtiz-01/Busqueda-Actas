import os
import datetime
import sqlite3
from flask import Flask, redirect, render_template, render_template_string, request, session, url_for
from buscador import cargar_indice, buscar_documentos
from scraper import buscar_pdfs, descargar_pdfs, normalizar_url
from indexador import extract_text_from_pdf, buscar_datos
import actas_sqlite as db

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def inicio():
    mensaje = ""
    if request.method == "POST":
        opcion = request.form.get("opcion")
        consulta = request.form.get("consulta", "").strip()

        if not consulta:
            mensaje = "Debes ingresar una consulta o una URL."

        elif opcion == "buscar":
            return redirect(url_for("resultados", consulta=consulta))

        elif opcion == "url":
            try:
                print("URL recibida por app.py:", consulta)
                enlaces = buscar_pdfs(consulta)
                if enlaces:
                    num_resultados = len(enlaces)
                    pdfs_descargados = descargar_pdfs(enlaces)
                    num_descargas = len(pdfs_descargados)
                    num_existentes = num_resultados - num_descargas
                    
                    if num_descargas>=1:
                        url_normalizado = normalizar_url(consulta)
                        db_path = 'actas.db'
                        conn = db.open_database(db_path)
                        try:
                            # Insertar los registros en las tablas URL y ARCHIVO
                            fecha = datetime.datetime.now().isoformat(timespec="seconds")
                            datos_url = {"fecha_registro": fecha,
                                    "url_pegado": consulta,
                                    "url_normalizado": url_normalizado}
                                                
                            url_id = db.insert_data(conn, "URL", datos_url)
                            lista_archivo_id = db.guardar_archivos(conn, url_id, pdfs_descargados)
                            solo_id = []
                            for archivo in lista_archivo_id:
                                solo_id.append(archivo['archivo_id'])
                                # Extraer el texto de las paginas de cada archivo e insertar en PAGINAS
                                paginas_texto = extract_text_from_pdf(archivo['ruta_local'])
                                db.guardar_contenido(conn, archivo['archivo_id'], paginas_texto)
                                
                                # Hacer los inserts en las tablas AUTOR, ARCHIVO_AUTOR y ARCHIVO_DETALLES
                                otros_datos = buscar_datos(paginas_texto)
                                
                                detalles_archivo = {
                                    "archivo_id": archivo['archivo_id'],
                                    "fecha_publicacion": otros_datos['fecha'],
                                    "titulo": paginas_texto['titulo']
                                }
                                db.insert_data(conn, "ARCHIVO_DETALLES", detalles_archivo)
                                
                                autor_id = db.guardar_autor(conn, otros_datos['autor'])
                                archivo_autor = {
                                    "archivo_id": archivo['archivo_id'], 
                                    "autor_id": autor_id     
                                }
                                db.insert_data(conn, "ARCHIVO_AUTOR", archivo_autor)
                            
                        except sqlite3.Error:
                            mensaje = "Error al insertar la información en la base de datos."
                        finally:
                            db.close_database(conn)
                            
                    mensaje = "No se encontraron archivos PDF en la URL proporcionada."    

                else:
                    mensaje = f"{num_resultados} enlaces encontrados. {num_existentes} archivos preexistentes."
                          
                return redirect(url_for("resultados", solo_id=solo_id, num_descargas=num_descargas))
            except Exception as e:
                mensaje = f"Error durante la búsqueda: {e}"

    return render_template("inicio.html", mensaje=mensaje)

@app.route('/archivos_encontrados')
def archivos_encontrados():
    """ Route to display the files found in the provided URL """
    num_descargas = request.args.get("num_descargas")
    lista_archivo_id = request.args.getlist("solo_id")
    db_path = 'actas.db'
    conn = db.open_database(db_path)
    ids = []
    for id in lista_archivo_id:
        ids.append(int(id))
    signos = ', '.join(['?'] * len(ids))
    query = f"""
        SELECT *
        FROM ARCHIVO
        WHERE archivo_id IN ({signos});
    """
    rows = db.retrieve_data_with_query_parameters(conn, query, ids)
    db.close_database(conn)
    return render_template('archivos_encontrados', num_descargas, rows=rows)
    
@app.route('/resultados')
def resultados():
    """ Route to display the results from the consult """
    """consulta = request.args.get("consulta", "").strip()
    resultados = []

    if consulta:
        db_path = "actas.db"
        conn = db.open_database(db_path)
        try:
            query = "SELECT * FROM PAGINAS"
            rows = db.retrieve_data_with_query(conn, query)
            resultados = buscar_documentos(consulta, rows)
        finally:
            db.close_database(conn)
            
    return render_template("resultados.html", consulta=consulta, resultados=resultados)"""
    #db.close_database(conn)
    return render_template("resultados.html")

# MENU DE ARCHIVOS DISPONIBLES
@app.route('/archivos_disponibles')
def archivos_disponibles():
    """ Route to display the available files in the repository """
    mensaje = ""
    db_path = 'actas.db'
    conn = db.open_database(db_path)
    # numero de archivos
    query = """
    SELECT COUNT(archivo_id) AS num_archivos FROM ARCHIVO;
    """
    num_archivos = db.retrieve_data_with_query(conn, query)
    num_archivos = [0]['num_archivos']
    
    if num_archivos == 0:
        mensaje = "No hay archivos registrados en el repositorio."
    else:
        mensaje = f"{num_archivos} archivos disponibles en el repositorio."
        # archivo_detalles y autor
        query = """
        SELECT
            detalles.titulo,
            autor.nombre,
            detalles.fecha_publicacion
        FROM ARCHIVO_DETALLES AS detalles
        INNER JOIN ARCHIVO_AUTOR AS aa ON detalles.archivo_id = aa.archivo_id
        INNER JOIN AUTOR AS autor ON aa.autor_id = autor.autor_id;
        """    
        todos_archivos = db.retrieve_data_with_query(conn, query)
    db.close_database(conn)
    return render_template('archivos_disponibles.html', mensaje=mensaje, num_archivos=num_archivos, 
                           todos_archivos=todos_archivos)

@app.route('/autores_disponibles')
def autores_disponibles():
    """ Route to display files by author """
    mensaje = ""
    db_path = 'actas.db'
    conn = db.open_database(db_path)
    # contar autores
    query = """
    SELECT COUNT(nombre) AS num_autores FROM AUTOR;
    """
    resultado = db.retrieve_data_with_query(conn, query)
    num_autores = resultado[0]['num_autores']
        
    if num_autores == 0:
        mensaje = "No hay autores registrados en el repositorio."
    else:
        mensaje = "Consulta los archivos elaborados por los autores registrados en el repositorio digital."
        # listar autores
        query_nombres = """
        SELECT nombre AS nombre_autores FROM AUTOR;
        """
        nombre_autores = db.retrieve_data_with_query(conn, query_nombres)
            
        # archivo_detalles y autor
        query_detalles = """
        SELECT
            detalles.titulo,
            autor.nombre,
            detalles.fecha_publicacion
        FROM ARCHIVO_DETALLES AS detalles
        INNER JOIN ARCHIVO_AUTOR AS aa ON detalles.archivo_id = aa.archivo_id
        INNER JOIN AUTOR AS autor ON aa.autor_id = autor.autor_id;
        """
        todos_archivos = db.retrieve_data_with_query(conn, query_detalles)
    
        # contar numero de archivos por autor
        query_archivos = """
        SELECT autor.nombre, COUNT(DISTINCT aa.archivo_id) AS num_archivos
        FROM AUTOR AS autor
        INNER JOIN ARCHIVO_AUTOR AS aa ON autor.autor_id = aa.autor_id
        GROUP BY autor.autor_id, autor.nombre;
        """
        archivos_autor = db.retrieve_data_with_query(conn, query_archivos)
    
    db.close_database(conn)
    return render_template("autores_disponibles.html", mensaje=mensaje, num_autores=num_autores,
                            nombre_autores=nombre_autores, todos_archivos=todos_archivos,
                            archivos_autor=archivos_autor)

@app.route('/anios_disponibles')
def anios_disponibles():
    """ Route to display files by year """
    mensaje = ""
    db_path = 'actas.db'
    conn = db.open_database(db_path)
    # contar años
    query = """
    SELECT COUNT(DISTINCT strftime('%Y', fecha_publicacion)) AS anios
    FROM ARCHIVO_DETALLES
    WHERE fecha_publicacion IS NOT NULL;
    """
    resultado = db.retrieve_data_with_query(conn, query)
    anios = resultado[0]['anios']
        
    if anios == 0:
        mensaje = "No hay archivos registrados en el repositorio."
    else:
        mensaje = "Consulta los archivos elaborados en una fecha especifica."
        # listar autores
        query_anios = """
        SELECT DISTINCT strftime('%Y', fecha_publicacion) AS anio
        FROM ARCHIVO_DETALLES
        WHERE fecha_publicacion IS NOT NULL
        ORDER BY anio;
        """
        lista_anios = db.retrieve_data_with_query(conn, query_anios)
            
        # archivo_detalles y autor
        query_detalles = """
        SELECT
            detalles.titulo,
            autor.nombre,
            detalles.fecha_publicacion
        FROM ARCHIVO_DETALLES AS detalles
        INNER JOIN ARCHIVO_AUTOR AS aa ON detalles.archivo_id = aa.archivo_id
        INNER JOIN AUTOR AS autor ON aa.autor_id = autor.autor_id;
        """
        todos_archivos = db.retrieve_data_with_query(conn, query_detalles)
    
        # contar numero de archivos por año
        query_archivos_anio = """
            SELECT strftime('%Y', fecha_publicacion) AS anio, 
            COUNT(archivo_id) AS num_archivos
            FROM ARCHIVO_DETALLES
            WHERE fecha_publicacion IS NOT NULL
            GROUP BY anio;
        """
        archivos_anio = db.retrieve_data_with_query(conn, query_archivos_anio)
    db.close_database(conn)
    return render_template("anios_disponibles.html", mensaje=mensaje, anios=anios,
                            lista_anios=lista_anios, todos_archivos=todos_archivos,
                            archivos_anio=archivos_anio)

# Pagina individual del archivo
@app.route('/detalles')
def pdf_details():
    """ Route to display PDF details """
    db_path = 'actas.db'
    conn = db.open_database(db_path)
    # archivo_detalles y autor por el archivo_id
    query = """
        SELECT
            detalles.titulo,
            autor.nombre,
            detalles.fecha_publicacion
        FROM ARCHIVO_DETALLES AS detalles
        INNER JOIN ARCHIVO_AUTOR AS aa ON detalles.archivo_id = aa.archivo_id
        INNER JOIN AUTOR AS autor ON aa.autor_id = autor.autor_id
        WHERE detalles.archivo_id = ?;
    """
    archivo = db.retrieve_data_with_query_parameters(conn, query, (archivo_id,))
    
    # si se aprieta el boton Guardar se registra en la tabla GUARDADOS
    
    
    
    
    
    
    
    # si se aprieta el boton Agregarlo a la cola se registra en la tabla DESCARGAS
    mensaje = db.agregar_cola_descargas(conn, archivo_id)
    db.close_database(conn)
    return render_template("archivo_individual.html", mensaje=mensaje, archivo=archivo)

@app.route('/guardados')
def guardados():
    """ Route to display the bookmarked files """
    mensaje = ""
    db_path = 'actas.db'
    conn = db.open_database(db_path)
    # archivo_detalles y autor
    # contar guardados
    # contar numero de bookmarks por carpeta
    db.close_database(conn)
    return render_template("guardados.html")

@app.route('/descargas')
def descargas():
    """ Route to display the queued downloads """
    mensaje = ""
    db_path = 'actas.db'
    conn = db.open_database(db_path)
    # archivo_detalles y autor
    try:
        query = """
            SELECT
                detalles.titulo,
                autor.nombre,
                detalles.fecha_publicacion
            FROM ARCHIVO_DETALLES AS detalles
            INNER JOIN ARCHIVO_AUTOR AS aa ON detalles.archivo_id = aa.archivo_id
            INNER JOIN AUTOR AS autor ON aa.autor_id = autor.autor_id
            INNER JOIN DESCARGA AS descarga ON detalles.archivo_id = descarga.archivo_id;
        """
        archivos_descarga = db.retrieve_data_with_query(conn, query)
        
        # si se aprieta el boton Remover se borra el registro de la tabla DESCARGAS
        db.remover_de_descargas(conn, lista_descargas)
        
        # si se aprieta el boton Vaciar lista se borran todos los registros de la tabla DESCARGAS
        db.vaciar_lista(conn)
        
        # si se aprieta el boton Descargar todo se bajan todos los registros de la tabla DESCARGAS en un zip
    finally:
        db.close_database(conn)
    return render_template("descargas.html")

if __name__ == "__main__":
    app.run(debug=True)