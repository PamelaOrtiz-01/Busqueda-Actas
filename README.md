# Busqueda-Actas
Proyecto final de la clase de Desarrollo de Sistemas IV: Sistema de recopilación y búsqueda de actas en PDF

Integrantes:
Montoya Ramírez Fátima Priscila 
Ortíz Navarro Pamela Lizeth

Descripción del sistema:
Nuestro sistema comienza desde la inserción de un URL o un archivo en la página de inicio de nuestra página web. Si se consulta un URL, el programa va a escanear la página web proporcionada, en caso de que sea valida, con nuestro SCRAPER en busca de archivos pdf y va a ir recopilando información de los archivos, comparándolos con los archivos existentes en la carpeta de pdfs de nuestro repositorio digital, por medio del contenido (hash SHA-256). Si ya se encuentra el archivo en nuestro repositorio no lo descarga.

Una vez que ya tenemos los pdfs descargados, nuestro programa registra su URL de origen en nuestra base de datos y los datos del archivo en la tabla de ARCHIVOS. Posteriormente, se utiliza el INDEXADOR para recuperar el texto original y normalizado de los pdfs, y se registran en nuestra base de datos ordenados por PAGINAS.

En caso de haber realizado una consulta en nuestro repositorio digital, 

Instrucciones de instalación y ejecución:

Procedimiento para agregar nuevas URLs e incorporar nuevas actas:

Instrucciones para descargar, indexar, actualizar y buscar documentos:

Explicación del almacenamiento y del control de archivos descargados:

Descripción del criterio de similitud y ordenamiento:

Limitaciones conocidas y extras implementados:
