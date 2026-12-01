# Busqueda-Actas
Proyecto final de la clase de Desarrollo de Sistemas IV: Sistema de recopilación y búsqueda de actas en PDF

Integrantes:

Montoya Ramírez Fátima Priscila 

Ortíz Navarro Pamela Lizeth

Descripción del sistema:
El proyecto consistió en el desarrollo de un sistema que nos permite; recopilar, descargar, almacenar e indexar documentos PDF, contienen actas, facilitando su búsqueda y consulta mediante una aplicación web.

Nuestro sistema nos permitirá ingresar direcciones URL de paginas web para localizar documentos PDF disponibles en ellas. Una vez identificado los archivos se pueden descargar, procesar para su extracción contenido textual, registrando información que facilite su organización. 

Cuenta con un buscador que nos permite localizar documentos mediante palabra clave, incorporando un algoritmo de similitud basándose en la distancia de Levenshtein que nos permite encontrar coincidencia aunque el usuario escriba una palabra con pequeñas diferencias y equivocaciones ortográficas.  

El propósito es facilitar la localización de actas y reducir el tiempo necesario para consultar grandes cantidades de documentos.

Nuestro sistema comienza desde la inserción de un URL o un archivo en la página de inicio de nuestra página web. Si se consulta un URL, el programa va a escanear la página web proporcionada, en caso de que sea valida, con nuestro SCRAPER en busca de archivos pdf y va a ir recopilando información de los archivos, comparándolos con los archivos existentes en la carpeta de pdfs de nuestro repositorio digital, por medio del contenido (hash SHA-256). Si ya se encuentra el archivo en nuestro repositorio no lo descarga. Una vez que ya tenemos los pdfs descargados, nuestro programa registra su URL de origen en nuestra base de datos y los datos del archivo en la tabla de ARCHIVOS. Posteriormente, se utiliza el INDEXADOR para recuperar el texto original y normalizado de los pdfs, y se registran en nuestra base de datos ordenados por PAGINAS.

Ahora, en caso de haber realizado una consulta en nuestro repositorio digital, nuestro BUSCADOR es el que se encarga de verificar la similitud de la consulta con los textos extraídos (por coincidencia exacta y distancia de Levenshtein), si la consulta coincide con algún texto, le asigna una puntuación.

Dentro del funcionamiento interno del programa, tenemos a app.py, el archivo que corre nuestra aplicación, el cual se encarga de gestionar todos los procesos que se realicen en la página web. Se comunica con el SCRAPER, INDEXADOR y BUSCADOR para obtener los datos, registrarlos en la base de datos y comunicarse con app_sqlite.py por medio de consultas para obtener la información necesaria para mostrarla en la página web por medio del html.

Instrucciones de instalación y ejecución:
Para usar nuestro sistema se deberan usar:
- Pyhton 3.
- Navegador web.
- Git para obtener el repositorio.
- Las biblioteca de Python necesarias para la ejecutar el proyecto.

Primero debe descargarse el repositorio:
 
  "Git hub git clone https://github.com/PamelaOrtiz-01/Busqueda-Actas.git".
  Después debe ingresar la carpeta de proyecto "cd Busqueda-Actas".
  
  Instala las dependencia del proyecto "pip install -r requirements.txt".

  Para la ejecución debe iniciar aplicación Flask mostrar una dirección local en terminal, se debe     abrir esa dirección en el navegador para acceder a nuestro sistema.

Procedimiento para agregar nuevas URLs e incorporar nuevas actas:

El sistema permite agregar  nuevas fuente mediante URL, a partir de las cuales se pueden localizar documentos PDF.

1. Ingresa una dirección URL de la pagina que contiene documentos.
2. El sistema analizara la pagina para identificar enlaces disponibles.
3. Recorren enlaces que cumplan con las condiciones establecidas para localizar documentos PDF.
4. Los archivos encontrados se descargaran y almacenara en la carpeta correspondiente.
5. Procesa cada documento y extrae el contenido.
6. Registra la información de documentos base de datos permite que la consulta posterior

En este procedimiento facilitara el incorporar las nuevas actas sin necesidad de agregar manualmente.
Procedimiento para agregar nuevas URLs e incorporar nuevas actas:
El procedimiento de indexación de documentos es sencillo, es simplemente pegar el link en el buscador de la página de inicio, seleccionar la opción de URL y dar click en buscar, posteriormente hay que esperar a que el buscador haga su trabajo y automáticamente se redirige a la pestaña de archivos encontrados donde se muestran los pdfs que se añadieron al repositorio en esa consulta.

Instrucciones para descargar, indexar, actualizar y buscar documentos:
Descargar
 - El sistema identifica enlace que corresponde a archivos PDF dentro de la pagina consultada permite obtener documentos para almacenar localmente.

Indexar
 - Se realiza un proceso de extracción textual para obtener contenido de cada documento, usando para el buscador pueda localizar coincidencia dentro de las actas.

Actualizar:
 - Incorpora nuevos documentos o fuentes que puedan realizar nuevamente procesos de recopilación e indexación para mantener actualizado la información disponible en el sistema.

Busqueda
  - El usuario puede escribir en una palabra o termino en el buscador para localizar documentos relacionados a lo que el sistema compara termino ingresado con contenido indexado de los documentos, calculando similitud y presenta los resultados ordenados según puntuación.

Explicación del almacenamiento y del control de archivos descargados:
Nuestra base de datos consiste de las tablas URL, ARCHIVO, ARCHIVO_DETALLES y PAGINAS. Utilizamos identificadores únicos para el manejo de la información y la integridad de la base de datos. En el URL se almacena el link original de donde proviene la consulta y no se permiten copias. ARCHIVO guarda toda la información de los pdfs, como la ruta, el hash, el url donde se encontró, el titulo del enlace, etc. En ARCHIVO_DETALLES se almacena la fecha del archivo, extraída desde el texto. PAGINAS separa el texto y almacena el número de pagina, el texto original y normalizado de cada archivo.

Descripción del criterio de similitud y ordenamiento:
El sistema utiliza SQLite como gestor de base de dato, permite almacenar, organizar la información de direcciones URL, documentos, autor, fecha y otros datos relacionados con las actas.

Los archivos descargados guardan en una carpeta local del proyecto, mientras que base de datos conserva sus registros y ruta necesario para localizar.

Para controlar los archivos y evitar que se duplique usa algoritmo SHA-256  que genera huella digital única a partir del contenido de cada archivo, cuando se procese un documento su hash compara registros existentes para identificar si ya encuentra almacenado.

Además contempla normalizacion de direccion URL evitando registrar varias veces una misma direccion cuando se presenta diferencias que modifiquen su destino, permite mantener un mejor control de documentos y reducir registros repetidos.

Descripción del criterio de similitud y ordenamiento:

Para mejorar la búsqueda el sistema implementa un algoritmo de similitud basado en distancia de Levenshtein, nuestro algoritmo permite calcular la cantidad mínima de operaciones necesarias para transformar una palabra en otra, las operaciones consideradas; Inserción, eliminación y sustitución de caracteres.

A partir de distancia obtenida se calcula en porcentaje de similitud entre los términos comparados por el ejemplo al usuario escribe una palabra con pequeño error ortográfico, así mismo el sistema pueda identificar termino similar dentro del documento. El porcentaje se usa como criterio para obtener los resultados de búsqueda debido a que los documentos presenten mayor similitud mostrándose primero, mientras que tiene menor coincidencia aparecen despues

Esto permite que el buscador sea flexible y no dependa únicamente de que el usuario escriba la palabra exactamente como aparecen en documentos.

Limitaciones conocidas y extras implementados:

Limitaciones conocidas

-  Algunos PDF escaneados no permiten extraer texto.
- La extracción depende de la calidad del documento.
- Algunas páginas pueden bloquear las descargas.
- Los resultados dependen de los documentos registrados.
- La similitud no reconoce el significado de las palabras.

 
Extras implementados

- Búsqueda con errores ortográficos usando Levenshtein.
- Normalización de URLs.
- Detección de PDF duplicados con SHA-256.
- Almacenamiento en SQLite.
- Extracción de texto de los PDF.
- Ordenamiento de resultados por similitud.

En realidad las limitaciones del programa son oportunidades de mejora. Al realizar la aplicación nos dimos cuenta de que si esto fuera un proyecto real, nos gustaría implementar lo siguiente:

- Poder poner varios links: nuestro programa no lo hace porque se tarda un poco en extraer los        pdfs. La solución sería agilizar el proceso de descarga y comprobación de los archivos para que     sea mas rápido.
-  Este punto es muy importante: Pasar por un filtro de antivirus los pdf antes de descargarlos         para no comprometer la base de datos, ni nuestros equipos.
-  Comprobar licencias antes de descargar los archivos: esto es en caso de que se pueda añadir         cualquier archivo, no solo los de la facultad.
-  Almacenar fuentes alternas: cmo nuestro programa ya detecta si un url tiene el pdf que está en      nuestro repositorio, podríamos almacenar al menos 5 links para usarlos en caso de que nuestra       fuente principal deje de funcionar.
-  Espacio para comentarios: un espacio donde los estudiantes puedan comentar en caso de que un         archivo falle o esté comprometido de alguna manera.
-   Por último: sería una ventaja para los alumnos que el repositorio también almacenara software.
