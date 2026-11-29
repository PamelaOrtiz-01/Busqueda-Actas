import datetime
import os

from flask import Flask, redirect, render_template, render_template_string, request, session, url_for
from buscador import cargar_indice, buscar_documentos
from scraper import buscar_pdfs, descargar_pdfs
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
                    descargar_pdfs(enlaces)
                    mensaje = f"{len(enlaces)} enlaces encontrados."
                else:
                    mensaje = "No se encontraron archivos PDF en la URL."
            except Exception as e:
                mensaje = f"Error durante la búsqueda: {e}"

    return render_template("inicio.html",mensaje=mensaje)
    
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