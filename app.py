import os
import datetime
import sqlite3
from flask import Flask, redirect, render_template, render_template_string, request, session, url_for
from buscador import cargar_indice, buscar_documentos
from scraper import buscar_pdfs, descargar_pdfs, normalizar_url
# from extractor_texto import extract_text_from_pdf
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
                            
                            for archivo in lista_archivo_id:
                                # Extraer el texto de las paginas de cada archivo e insertar en PAGINAS
                                paginas_texto = extract_text_from_pdf(archivo['ruta_local'])
                                db.guardar_contenido(conn, archivo['archivo_id'], paginas_texto)
                                
                                # Hacer los inserts en las tablas AUTOR, ARCHIVO_AUTOR y ARCHIVO_DETALLES
                                otros_datos = buscar_datos(paginas_texto)
                                
                                
                                
                                
                        except sqlite3.Error:
                            mensaje = "Error al insertar la información en la base de datos."
                            
                            
                else:
                    mensaje = "No se encontraron archivos PDF en la URL proporcionada."
                    

                                    
                return redirect(url_for("resultados", consulta=consulta, url_normalizado=url_normalizado, 
                                         pdfs_descargados=pdfs_descargados, num_descargas=num_descargas))
            except Exception as e:
                mensaje = f"Error durante la búsqueda: {e}"

    return render_template("inicio.html", mensaje=mensaje, num_resultados=num_resultados, num_existentes=num_existentes)

@app.route('/archivos_encontrados')
def archivos_encontrados():
    """ Route to display the files found in the provided URL """
    consulta = request.args.get("consulta")
    pdfs_descargados = request.args.get("pdfs_descargados")
    num_resultados = request.args.get("num_resultados")
    db_path = 'actas.db'
    conn = db.open_database(db_path)
    
    
    
    
    return render_template("archivos_encontrados.html")
    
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
    return render_template("resultados.html")

# MENU DE ARCHIVOS DISPONIBLES
@app.route('/archivos_disponibles')
def archivos_disponibles():
    """ Route to display the available files in the repository """
    return render_template("archivos_disponibles.html")

@app.route('/autores_disponibles')
def autores_disponibles():
    """ Route to display files by author """
    return render_template("autores_disponibles.html")

@app.route('/anios_disponibles')
def anios_disponibles():
    """ Route to display files by year """
    return render_template("anios_disponibles.html")

# Pagina individual del autor
@app.route('/autor')
def autor():
    """ Route to display files by an author """
    return render_template("autor_individual.html")

# Pagina individual del año
@app.route('/anio')
def anio():
    """ Route to display files by a specific year """
    return render_template("anio_individual.html")

# Pagina individual del archivo
@app.route('/detalles')
def pdf_details():
    """ Route to display PDF details """
    return render_template("archivo_individual.html")

@app.route('/guardados')
def guardados():
    """ Route to display the bookmarked files """
    return render_template("guardados.html")

@app.route('/descargas')
def descargas():
    """ Route to display the queued downloads """
    return render_template("descargas.html")

#OJITO AQUÍ
"""CODIGO ANTERIOR DE LA APP, MODIFIQUE EL return render_template_string POR return render_template 
PARA QUE FUNCIONE CON EL ARCHIVO HTML"""

"""@app.route("/", methods=["GET", "POST"])
def inicio():
    resultados = []
    consulta = ""

    if request.method == "POST":
        consulta = request.form["consulta"]
        indice = cargar_indice()
        resultados = buscar_documentos(consulta, indice)

    return render_template_string(
        HTML,
        consulta=consulta,
        resultados=resultados
    )"""

if __name__ == "__main__":
    app.run(debug=True)