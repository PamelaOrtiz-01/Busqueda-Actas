import os
import datetime
import sqlite3
from flask import Flask, redirect, render_template, render_template_string, request, session, url_for
from buscador import buscar_documentos
from scraper import buscar_pdfs, descargar_pdfs, normalizar_url
from indexador import extract_text_from_pdf, buscar_fecha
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
                    solo_id = []
                    if num_descargas>=1:
                        conn = db.open_database()
                        try:
                            # Insertar los registros en las tablas URL y ARCHIVO
                            fecha = datetime.datetime.now().isoformat(timespec="seconds")
                            conn.execute("""INSERT OR IGNORE INTO URL (fecha_registro, url_pegado) VALUES (?, ?);""", (fecha, consulta))
                            conn.commit()
                            resultado_url = db.retrieve_data_with_query_parameters(conn,
                                                                                   "SELECT url_id FROM URL WHERE url_pegado = ?;", 
                                                                                   (consulta,)) 
                            url_id = resultado_url[0]["url_id"]               
                            lista_archivo_id = db.guardar_archivos(conn, url_id, pdfs_descargados)
                            for archivo in lista_archivo_id:
                                solo_id.append(archivo['archivo_id'])
                                # Extraer el texto de las paginas de cada archivo e insertar en PAGINAS
                                paginas_texto = extract_text_from_pdf(archivo['ruta_local'])
                                db.guardar_contenido(conn, archivo['archivo_id'], paginas_texto)
                                
                                # Hacer los inserts en la tabla ARCHIVO_DETALLES
                                fecha_publicacion = buscar_fecha(paginas_texto)
                                detalles_archivo = {
                                    "archivo_id": archivo['archivo_id'],
                                    "fecha_publicacion": fecha_publicacion
                                }
                                db.insert_data(conn, "ARCHIVO_DETALLES", detalles_archivo)
                            
                        except sqlite3.Error:
                            mensaje = "Error al insertar la información en la base de datos."
                        finally:
                            db.close_database(conn)
                            
                    mensaje = f"{num_resultados} enlaces encontrados. {num_existentes} archivos preexistentes."   
                    return redirect(url_for("archivos_encontrados", solo_id=solo_id, num_descargas=num_descargas))

                else:
                    mensaje = "No se encontraron archivos PDF en la URL proporcionada."   
                          
            except Exception as e:
                mensaje = f"Error durante la búsqueda: {e}"
    return render_template("inicio.html", mensaje=mensaje)

@app.route('/archivos_encontrados')
def archivos_encontrados():
    """ Route to display the files found in the provided URL """
    num_descargas = request.args.get("num_descargas")
    lista_archivo_id = request.args.getlist("solo_id")
    conn = db.open_database()
    ids = []
    for id in lista_archivo_id:
        ids.append(int(id))
    
    resultados_pagina = 20
    pagina = request.args.get("pagina", 1, type=int)
    
    archivos = len(ids)
    resultado = archivos / resultados_pagina
    entero = int(resultado)
    decimal = resultado - entero

    total_paginas = entero
    if decimal > 0:
        total_paginas += 1
        
    if total_paginas == 0:
        total_paginas = 1

    if pagina < 1:
        pagina = 1

    if pagina > total_paginas:
        pagina = total_paginas

    offset = (pagina - 1) * resultados_pagina
    
    if ids:
        signos = ', '.join(['?'] * len(ids))

        query = f"""
            SELECT *
            FROM ARCHIVO
            WHERE archivo_id IN ({signos})
            ORDER BY archivo_id
            LIMIT ? OFFSET ?;
            """
        resultados_finales = ids + [resultados_pagina, offset]
        rows = db.retrieve_data_with_query_parameters(conn, query, resultados_finales)
    else: 
        rows = []
    db.close_database(conn)
    return render_template('archivos_encontrados.html', num_descargas=num_descargas, rows=rows, ids=ids,
                           pagina=pagina, total_paginas=total_paginas)
    
@app.route('/resultados')
def resultados():
    """ Route to display the results from the consult """
    consulta = request.args.get("consulta", "").strip()
    resultados = []
    
    if consulta:        
        conn = db.open_database()
        try:
            # obtener los datos de la busqueda
            query_archivos = """
                SELECT
                    pagina.archivo_id,
                    archivo.texto_enlace,
                    archivo.url_encontrado,
                    pagina.numero_pagina,
                    pagina.texto_normalizado
                FROM PAGINAS pagina
                INNER JOIN ARCHIVO archivo ON pagina.archivo_id = archivo.archivo_id;
            """    
            lista_paginas = db.retrieve_data_with_query(conn, query_archivos)
            resultados = buscar_documentos(consulta, lista_paginas)            
        finally:
            db.close_database(conn)
    return render_template("resultados.html", consulta=consulta, resultados=resultados)

@app.route('/archivos_disponibles')
def archivos_disponibles():
    """ Route to display the available files in the repository """
    mensaje = ""
    categoria = request.args.get('categoria')
    todos_archivos = []
    categorias = []
    conn = db.open_database()
    # numero de archivos
    query = """
    SELECT COUNT(archivo_id) AS num_archivos FROM ARCHIVO;
    """
    resultados = db.retrieve_data_with_query(conn, query)
    num_archivos = resultados[0]['num_archivos']
    
    if num_archivos == 0:
        mensaje = "No hay archivos registrados en el repositorio."
    else:
        # archivo_detalles y autor
        query_archivos = """
            SELECT
                archivo.archivo_id,
                archivo.texto_enlace,
                archivo.categoria,
                archivo.anio,
                detalles.fecha_publicacion
            FROM ARCHIVO AS archivo
            LEFT JOIN ARCHIVO_DETALLES AS detalles
                ON archivo.archivo_id = detalles.archivo_id
            WHERE (? IS NULL OR archivo.categoria = ?)
            ORDER BY archivo.anio DESC;
        """
        todos_archivos = db.retrieve_data_with_query_parameters(conn, query_archivos, (categoria, categoria))
        
        # contar archivos por año
        query_archivos_anio = """
        SELECT anio, COUNT(archivo_id) AS num_archivos
        FROM ARCHIVO
        GROUP BY anio;
        """   
        num_archivos_hist_anios = db.retrieve_data_with_query(conn, query_archivos_anio) 
        
        # numero de archivos por historial
        query_historial = """
        SELECT COUNT(archivo_id) AS num_archivos
        FROM ARCHIVO
        WHERE categoria = "HISTORIAL DE ACUERDOS DE SESIONES DEL H. CONSEJO DIVISIONAL DE INGENIERÍA 2000-2023";
        """    
        archivos_historial = db.retrieve_data_with_query(conn, query_historial)
    
        # listar años de historial
        query_historial_anios = """
        SELECT DISTINCT anio
        FROM ARCHIVO
        WHERE categoria = 'HISTORIAL DE ACUERDOS DE SESIONES DEL H. CONSEJO DIVISIONAL DE INGENIERÍA 2000-2023'
        ORDER BY anio;
        """   
        archivos_hist_anios = db.retrieve_data_with_query(conn, query_historial_anios)       
    
        # numero de archivos por sesiones
        query_sesiones = """
        SELECT COUNT(archivo_id) AS num_archivos
        FROM ARCHIVO
        WHERE categoria = "ACUERDOS DE SESIONES DEL H. COLEGIO DE LA FACULTAD INTERDISCIPLINARÍA DE INGENIERÍA";
        """    
        archivos_sesiones = db.retrieve_data_with_query(conn, query_sesiones)
        
        # listar años de sesiones
        query_sesiones_anios = """
        SELECT DISTINCT anio
        FROM ARCHIVO
        WHERE categoria = 'ACUERDOS DE SESIONES DEL H. COLEGIO DE LA FACULTAD INTERDISCIPLINARÍA DE INGENIERÍA'
        ORDER BY anio;
        """   
        archivos_ses_anios = db.retrieve_data_with_query(conn, query_sesiones_anios)      
    
    db.close_database(conn)
    return render_template('archivos_disponibles.html', mensaje=mensaje, num_archivos=num_archivos, 
                           todos_archivos=todos_archivos)

# Pagina individual del archivo
@app.route('/detalles')
def pdf_details():
    """ Route to display PDF details """
    conn = db.open_database()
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
        
    
    
    
    
    
    
    # si se aprieta el boton Agregarlo a la cola se registra en la tabla DESCARGAS
    mensaje = db.agregar_cola_descargas(conn, archivo_id)
    db.close_database(conn)
    return render_template("archivo_individual.html", mensaje=mensaje, archivo=archivo)

@app.route('/descargas')
def descargas():
    """ Route to display the queued downloads """
    mensaje = ""
    conn = db.open_database()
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