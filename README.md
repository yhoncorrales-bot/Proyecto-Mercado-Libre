## Programa desarrollado en Python para realizar búsquedas de productos en Mercado Libre y exportar los resultados a un archivo Excel

El programa permite leer un archivo JSON que contiene una lista de productos, realizar búsquedas automatizadas en Mercado Libre mediante Selenium y extraer información relevante de los productos encontrados.

Durante el proceso se obtiene información como el nombre del producto, el precio, el vendedor, la calificación y la disponibilidad de envío gratis. Cuando el vendedor no se encuentra disponible directamente en los resultados de búsqueda, el programa accede al detalle del producto para intentar obtener esta información.

Finalmente, los resultados obtenidos son procesados y exportados a un archivo Excel estructurado y organizado.

A continuación se muestra la estructura del proyecto y lo que se ha usado para su desarrollo:

## Estructura del proyecto

El proyecto se encuentra organizado en diferentes carpetas y archivos, cada uno con una función específica dentro del proceso de búsqueda, extracción y exportación de la información.

### Input

Esta carpeta contiene los archivos de entrada utilizados por el programa.

En este caso, contiene el archivo Productos.json, que almacena la lista de productos que serán buscados en Mercado Libre.

### Logs

Esta carpeta almacena los archivos de registro generados durante la ejecución del programa.

Estos registros permiten realizar un seguimiento del proceso y conocer las diferentes acciones realizadas por el programa, así como posibles errores o incidencias ocurridas durante la ejecución.

### Output

Esta carpeta contiene los archivos generados como resultado del proceso.

En este caso, el programa genera el archivo Resultados.xlsx, que contiene la información extraída de los productos buscados.

### MercadoLibreServices.py

Contiene la clase principal `MercadoLibreServices`, encargada de gestionar la automatización del navegador y el proceso de búsqueda y extracción de información de Mercado Libre.

Entre sus funciones se encuentran la carga de productos, el inicio del WebDriver, la búsqueda de productos, la extracción de información, la obtención del vendedor desde el detalle del producto y el procesamiento de los resultados.

### main.py

Es el archivo principal de ejecución del proyecto.

Se encarga de iniciar el proceso y coordinar la ejecución de las diferentes funciones necesarias para realizar las búsquedas y generar el archivo Excel con los resultados obtenidos.

### Archivo Config.py

El archivo `Config.py` contiene la configuración general utilizada por el proyecto.

En este archivo se definen las rutas de los archivos de entrada, salida y logs, así como los parámetros utilizados durante la ejecución del proceso de automatización.

Para facilitar la gestión de las rutas, se utiliza la clase `Path` del módulo `pathlib`, lo que permite construir las rutas de forma dinámica a partir de la ubicación del proyecto.

Asimismo, contiene la URL base de Mercado Libre utilizada para la navegación y la realización de las búsquedas de productos.

### Archivo Logger.py

El archivo `Logger.py` contiene la configuración del sistema de registro de eventos del proyecto.

Su función es generar los logs de la ejecución del proyecto. Estos logs permiten realizar un seguimiento del proceso y, en caso de presentarse algún error, ayudan a identificar en qué parte de la ejecución se produjo.

Los archivos generados se almacenan en la carpeta `logs`.

## Archivo MercadoLibreServices.py

El archivo `MercadoLibreServices.py` contiene la lógica principal del proyecto.

En este archivo se encuentra la clase `MercadoLibreServices`, encargada de gestionar todo el proceso de automatización en Mercado Libre, desde la carga de los productos definidos en el archivo JSON hasta la búsqueda, extracción, procesamiento y exportación de los resultados obtenidos.

La clase también se encarga de iniciar y controlar el navegador mediante Selenium, obtener la información de los productos y vendedores, gestionar los casos en los que la información no está disponible directamente en los resultados de búsqueda y generar el archivo Excel final con los datos obtenidos.

### Método __init__

Inicializa la clase `MercadoLibreServices`.

En este método se crea la instancia del sistema de logs y se inicializan las variables utilizadas para controlar el navegador y los tiempos de espera de Selenium.

### Método wait_for_login

Este método permite realizar el inicio de sesión manual en Mercado Libre.

El inicio de sesión se realiza manualmente para permitir que el usuario gestione la autenticación directamente en Mercado Libre antes de iniciar el proceso automatizado.

### Método load_products

Este método se encarga de leer el archivo `Productos.json` y cargar los productos que serán procesados durante la ejecución del programa.

Una vez cargados los productos, se registra en el log el número total de elementos encontrados.

### Método start_driver

Este método se encarga de iniciar y configurar el WebDriver de Selenium.

Para realizar las búsquedas, el navegador se inicia utilizando un perfil de Chrome previamente configurado con la sesión de Mercado Libre.

También se configuran diferentes parámetros del navegador y el tiempo máximo de espera utilizado durante la interacción con los elementos de la página.

# Configuración del perfil de Chrome

Para que Selenium pueda utilizar la sesión iniciada en Mercado Libre, el proyecto utiliza un perfil de Google Chrome configurado en start_driver().

La ruta configurada actualmente corresponde al equipo utilizado durante el desarrollo, por lo que debe ser reemplazada por la ruta del perfil de Chrome del equipo donde se ejecute el proyecto.

Para obtener esta información, se deben seguir los siguientes pasos:

Abrir Google Chrome.
Escribir en la barra de direcciones:
chrome://version/
Localizar el campo Ruta del perfil.
Copiar la ruta correspondiente al perfil utilizado.
Reemplazar la ruta configurada en:
options.add_argument(
    r"--user-data-dir=RUTA_DEL_PERFIL"
)
Iniciar sesión manualmente en Mercado Libre utilizando ese perfil antes de ejecutar el proceso.

La sesión iniciada en el perfil configurado permite que Selenium acceda al entorno autenticado durante la ejecución del proceso.

Importante: el navegador Google Chrome debe estar cerrado antes de ejecutar el programa para evitar conflictos con el perfil que será utilizado por Selenium.

### Método extract_results

Este método se encarga de extraer la información de los resultados obtenidos para cada producto buscado.

Para cada resultado se obtiene:

- Producto.
- Precio.
- Vendedor.
- Calificación.
- Disponibilidad de envío gratuito.
- Enlace al detalle del producto.

El método limita el número de resultados procesados según el valor configurado en `MAX_RESULTS`.

La información básica de todos los productos se recopila antes de navegar a las páginas de detalle. Esto permite conservar los resultados iniciales y posteriormente completar únicamente la información que no haya sido encontrada en el listado.

### Método extract_seller_from_detail

Este método se encarga de obtener el nombre del vendedor directamente desde la página de detalle del producto.

Cuando el vendedor no se encuentra disponible en la tarjeta del resultado de búsqueda, el programa utiliza el enlace del producto para acceder a su página individual.

Una vez cargada la página, se utilizan diferentes selectores CSS para localizar la información del vendedor.

El método recorre las diferentes alternativas disponibles y devuelve el primer valor válido encontrado.

Si la sección del vendedor no aparece o no es posible obtener la información, devuelve `No disponible`.

Esta lógica permite completar la información de los resultados que no disponían del vendedor directamente en la página de búsqueda.

### Método get_text_multiple

Este método permite buscar información utilizando varios selectores CSS.

El programa recorre los selectores recibidos y devuelve el primer valor encontrado.

Si ninguno de los selectores permite obtener información, devuelve `No disponible`.

Este método permite utilizar diferentes alternativas de búsqueda cuando la estructura HTML de los elementos puede variar.

### Método process_products

Este método coordina el flujo principal del proceso de búsqueda.

Sus principales acciones son:

1. Cargar los productos desde el archivo JSON.
2. Iniciar el WebDriver.
3. Acceder a Mercado Libre.
4. Esperar a que el usuario complete el inicio de sesión.
5. Procesar cada producto de la lista.
6. Realizar las búsquedas correspondientes.
7. Almacenar todos los resultados obtenidos.
8. Cerrar el navegador al finalizar el proceso.

Finalmente, devuelve todos los resultados obtenidos durante la ejecución.

### Método export_to_excel

Este método se encarga de procesar y exportar los resultados obtenidos a un archivo Excel.

Antes de generar el archivo, se realizan diferentes transformaciones sobre los datos:

- Conversión del precio a formato numérico.
- Conversión de la calificación a formato numérico.
- Aplicación del formato de moneda al precio.
- Aplicación del formato decimal a la calificación.
- Ajuste automático del ancho de las columnas.
- Congelación de la primera fila para facilitar la navegación por el archivo.

Finalmente, el archivo Excel se guarda en la ruta definida en la configuración del proyecto.

## Flujo de ejecución del proyecto

El proceso comienza desde el archivo main.py, que se encarga de iniciar la ejecución del programa y coordinar las diferentes etapas del proceso.

El flujo de ejecución se desarrolla de la siguiente manera:

1. Inicio del programa

El programa se ejecuta desde main.py, donde se crea una instancia de la clase MercadoLibreServices.

A partir de esta instancia se inicia el proceso principal de búsqueda y extracción de información.

2. Carga de productos

El programa accede al archivo Productos.json, ubicado en la carpeta Input.

Los productos almacenados en este archivo se cargan en memoria y se prepara la lista de elementos que serán procesados.

3. Inicio del navegador

Se inicia el WebDriver de Selenium utilizando la configuración definida en Config.py.

Durante esta etapa se configura el navegador y se establece el perfil de Chrome que será utilizado para acceder a Mercado Libre.

4. Inicio de sesión

El programa accede a Mercado Libre y solicita al usuario que complete manualmente el inicio de sesión.

Una vez finalizado el proceso de autenticación, el usuario confirma desde la consola que el programa puede continuar.

5. Búsqueda de productos

El programa recorre cada producto cargado desde el archivo JSON y realiza una búsqueda en Mercado Libre.

Para cada búsqueda se obtienen los resultados disponibles y se limita el número de productos procesados según el valor configurado en MAX_RESULTS.

6. Extracción de información

De cada producto encontrado se obtiene la información disponible en los resultados de búsqueda:

Producto.
Precio.
Vendedor.
Calificación.
Disponibilidad de envío gratis.
Enlace al producto.

Cuando el vendedor no está disponible directamente en el resultado de búsqueda, el programa accede al detalle del producto para intentar obtener esta información.

7. Almacenamiento de resultados

Los resultados obtenidos de cada búsqueda se almacenan y se consolidan en una única lista.

Esta lista contiene la información de todos los productos procesados durante la ejecución.

8. Generación del archivo Excel

Una vez finalizadas todas las búsquedas, los resultados se procesan y se exportan al archivo Resultados.xlsx.

Durante esta etapa se aplican las transformaciones y formatos definidos para presentar la información de forma organizada.

9. Cierre del navegador

Una vez finalizado el proceso, el WebDriver se cierra correctamente y el programa finaliza la ejecución.

El archivo Excel generado queda almacenado en la carpeta Output y el registro de la ejecución queda almacenado en la carpeta Logs.

## Repositorio en GitHub

El código fuente de este proyecto se encuentra disponible en el siguiente repositorio:

[Repositorio del proyecto](https://github.com/yhoncorrales-bot/Proyecto-Mercado-Libre.git)





