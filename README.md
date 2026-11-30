# Busqueda-Actas
Proyecto final de la clase de Desarrollo de Sistemas IV: Sistema de recopilación y búsqueda de actas en PDF

Integrantes:
Montoya Ramírez Fátima Priscila 
Ortíz Navarro Pamela Lizeth

Descripción del sistema:
Nuestro sistema comienza desde la inserción de un URL o un archivo en la página de inicio de nuestra página web. Si se consulta un URL, el programa va a escanear la página web proporcionada, en caso de que sea valida, con nuestro SCRAPER en busca de archivos pdf y va a ir recopilando información de los archivos, comparándolos con los archivos existentes en la carpeta de pdfs de nuestro repositorio digital, por medio del contenido (hash SHA-256). Si ya se encuentra el archivo en nuestro repositorio no lo descarga. Una vez que ya tenemos los pdfs descargados, nuestro programa registra su URL de origen en nuestra base de datos y los datos del archivo en la tabla de ARCHIVOS. Posteriormente, se utiliza el INDEXADOR para recuperar el texto original y normalizado de los pdfs, y se registran en nuestra base de datos ordenados por PAGINAS.

Ahora, en caso de haber realizado una consulta en nuestro repositorio digital, nuestro BUSCADOR es el que se encarga de verificar la similitud de la consulta con los textos extraídos (por coincidencia exacta y distancia de Levenshtein), si la consulta coincide con algún texto, le asigna una puntuación.

Dentro del funcionamiento interno del programa, tenemos a app.py, el archivo que corre nuestra aplicación, el cual se encarga de gestionar todos los procesos que se realicen en la página web. Se comunica con el SCRAPER, INDEXADOR y BUSCADOR para obtener los datos, registrarlos en la base de datos y comunicarse con app_sqlite.py por medio de consultas para obtener la información necesaria para mostrarla en la página web por medio del html.

Instrucciones de instalación y ejecución:
La aplicación viene lista para usarse, ya aparece la base de datos, los templates del html y el css, lo único que hay que hacer es correr el archivo app.py en nuestra consola.

Procedimiento para agregar nuevas URLs e incorporar nuevas actas:
El procedimiento de indexación de documentos es sencillo, es simplemente pegar el link en el buscador de la página de inicio, seleccionar la opción de URL y dar click en buscar, posteriormente hay que esperar a que el buscador haga su trabajo y automáticamente se redirige a la pestaña de archivos encontrados donde se muestran los pdfs que se añadieron al repositorio en esa consulta.

Instrucciones para descargar, indexar, actualizar y buscar documentos:
Ya está automatizada la parte de las descargas, la indexación de la información a la base de datos.

Explicación del almacenamiento y del control de archivos descargados:
Nuestra base de datos consiste de las tablas URL, ARCHIVO, ARCHIVO_DETALLES y PAGINAS. Utilizamos identificadores únicos para el manejo de la información y la integridad de la base de datos. En el URL se almacena el link original de donde proviene la consulta y no se permiten copias. ARCHIVO guarda toda la información de los pdfs, como la ruta, el hash, el url donde se encontró, el titulo del enlace, etc. En ARCHIVO_DETALLES se almacena la fecha del archivo, extraída desde el texto. PAGINAS separa el texto y almacena el número de pagina, el texto original y normalizado de cada archivo.

Descripción del criterio de similitud y ordenamiento:

Limitaciones conocidas y extras implementados:
