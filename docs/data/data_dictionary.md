# Diccionario de datos

Las dos tablas las genera `scripts/data_acquisition/carga_datos.ipynb` a partir del catálogo en línea del USCIS History Office and Library (EOS.Web OPAC, `https://eosfcweb01.eosfc-intl.net/U95007/OPAC`), en las seis listas de la sección *Agency Publications*. La segunda tabla contiene todas las columnas de la primera más las de cada página.

## Base de datos 1: `data/catalogo_fase1.csv`

Una fila por archivo PDF (240 filas). Un registro del catálogo puede tener varios PDF cuando la publicación está dividida en partes o tomos; las imágenes de portada que tienen algunos registros no se incluyen.

| Variable | Descripción | Tipo de dato | Rango/Valores posibles | Fuente de datos |
| --- | --- | --- | --- | --- |
| id_registro | Identificador del registro en el catálogo (BibCode) | entero | 3898843 a 9028917; 189 valores distintos | Enlace `ViewNewCompleteDisplayRecord` de cada registro en la lista especial (`SpecialTitles.aspx`) |
| coleccion | Lista de *Agency Publications* a la que pertenece el registro | categórico | Statistical Yearbook, 1978-1995; Annual reports, 1892-1986; Annual reports of Commissioner of Naturalization, 1913-1932; INS 1934 Lecture series; INS 1943 Lecture series; World War II INS Documents | Código de la lista (`List_Code`) tomado de la página de USCIS |
| titulo | Título del registro tal como aparece en el catálogo | texto | Por ejemplo `Annual report [1893] [electronic resource]... / Immigration Service.` | Primera fila de la celda del registro en `SpecialTitles.aspx` |
| editorial | Lugar, editorial y fecha de publicación | texto | Por ejemplo `Washington, DC : U.S. Government Printing Office, 1893.` | Campo `Publisher` del registro |
| anio | Año de publicación: el primer número de cuatro cifras del campo editorial | entero | 1892 a 1995 (104 años distintos) | Calculado a partir de `editorial` |
| parte | Posición del archivo dentro de los medios del registro | entero | 1 a 36 | Galería de medios (`EOSMediaLinksPopUp.aspx`, parámetro `PageNum`) |
| url_pdf | Dirección del PDF en el servidor de la biblioteca | texto (URL) | Empieza por `https://eosfcweb01.eosfc-intl.net/eosfcsql01_U95007_Documents/` | Enlace `LargePopUpImageLink` de la galería de medios |
| archivo | Nombre del PDF descargado en `data/pdf/` | texto | `<id_registro>_<parte>.pdf` | Construido en el notebook |

- **Variable**: nombre de la variable.
- **Descripción**: breve descripción de la variable.
- **Tipo de dato**: tipo de dato que contiene la variable.
- **Rango/Valores posibles**: rango o valores que puede tomar la variable.
- **Fuente de datos**: fuente de los datos de la variable.

## Base de datos 2: `data/corpus_fase1.csv.gz`

Una fila por página de cada PDF (26.865 filas, unos 12,9 millones de palabras). Es la entrada de la fase de preprocesamiento. Trae las ocho columnas de `catalogo_fase1.csv` y además:

| Variable | Descripción | Tipo de dato | Rango/Valores posibles | Fuente de datos |
| --- | --- | --- | --- | --- |
| pagina | Número de la página dentro del PDF | entero | 1 a 504 | `PdfReader(...).pages` |
| texto | Texto de la página extraído de la capa OCR del PDF, sin limpiar | texto | 1.072 páginas quedan sin palabras (vacías o solo espacios) porque no tienen capa de texto | `page.extract_text()` de `pypdf` |
| palabras | Número de palabras de la página (separadas por espacios) | entero | 0 a 4.552 | Calculado a partir de `texto` |

- **Variable**: nombre de la variable.
- **Descripción**: breve descripción de la variable.
- **Tipo de dato**: tipo de dato que contiene la variable.
- **Rango/Valores posibles**: rango o valores que puede tomar la variable.
- **Fuente de datos**: fuente de los datos de la variable.
