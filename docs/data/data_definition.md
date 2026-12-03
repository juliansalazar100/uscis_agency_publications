# Definición de los datos

## Origen de los datos

Los datos son las publicaciones oficiales de la agencia de inmigración de EE. UU. (Immigration Service, INS y sus antecesoras) que la biblioteca histórica de USCIS tiene digitalizadas en la sección *Agency Publications* de su página ([About the History Office and Library](https://www.uscis.gov/about-us/our-history/about-the-history-office-and-library)). Esa sección enlaza seis listas del catálogo en línea de la biblioteca (EOS.Web OPAC):

| Código de lista | Colección | Años |
|---|---|---|
| 9040350 | Statistical Yearbook | 1978-1995 |
| 9040390 | Annual reports | 1892-1986 |
| 9040369 | Annual reports of the Commissioner of Naturalization | 1913-1932 |
| 8711627 | INS 1934 Lecture series | 1934-1935 |
| 8710147 | INS 1943 Lecture series | 1943 |
| 10607303 | World War II INS Documents | 1940-1946 |

Cada registro del catálogo tiene uno o más archivos PDF escaneados, con una capa de texto OCR hecha por la biblioteca. Son documentos del gobierno federal de EE. UU. y de dominio público. En total son 189 registros, 240 archivos PDF y 26.865 páginas.

Los datos se obtienen con código desde el catálogo: se leen las seis listas, se recorren los archivos de cada registro, se descargan los PDF y se extrae el texto de cada página con `pypdf`. No se hace OCR nuevo.

## Especificación de los scripts para la carga de datos

| Script | Qué hace | Entrada | Salida |
|---|---|---|---|
| `scripts/data_acquisition/carga_datos.ipynb` | Lee las seis listas del catálogo reenviando su formulario de ASP.NET, saca los enlaces a los PDF de la galería de medios de cada registro, descarga los PDF que no existen y extrae el texto página por página | Catálogo EOS.Web OPAC | `data/pdf/`, `data/catalogo_fase1.csv`, `data/corpus_fase1.csv.gz` |
| `scripts/eda/analisis_exploratorio.ipynb` | Revisa los valores faltantes, limpia el texto, describe el corpus, cuenta los términos del proyecto, calcula sus frecuencias y saca la muestra para revisión manual | `data/corpus_fase1.csv.gz` | `data/corpus_fase2.csv.gz`, `data/menciones_fase2.csv`, `data/frecuencias_anio_fase2.csv`, `data/frecuencias_coleccion_fase2.csv`, `data/muestra_revision_fase2.csv` |

Las rutas de los dos notebooks son relativas a su carpeta (`../../data`), así que se ejecutan desde la estructura del repositorio sin cambios. Las librerías están en `pyproject.toml`.

## Referencias a rutas o bases de datos origen y destino

### Rutas de origen de datos

- **Ubicación.** El catálogo está en `https://eosfcweb01.eosfc-intl.net/U95007/OPAC`. Cada lista se abre en `Search/SpecialTitles.aspx?List_Code=<código>` y los archivos de cada registro en `Common/UserControls/EOSMediaLinksPopUp.aspx`. Los PDF descargados quedan en `data/pdf/<id_registro>_<parte>.pdf` y no se suben al repositorio (unos 2 GB).
- **Estructura.** Cada PDF es un escaneo de una publicación o de una parte de ella, con una página de imagen y su capa de texto por hoja. La fase 1 los convierte en dos archivos CSV separados por comas y codificados en UTF-8:
  - `data/catalogo_fase1.csv`: una fila por archivo PDF (240 filas y 8 columnas).
  - `data/corpus_fase1.csv.gz`: una fila por página (26.865 filas y 11 columnas), comprimido con gzip. La columna `texto` tiene el texto de la página tal como sale de la capa OCR.

  La descripción de cada columna de estos dos archivos está en el [diccionario de datos](data_dictionary.md).
- **Transformación y limpieza.** Las hace `scripts/eda/analisis_exploratorio.ipynb`, en este orden:
  1. Se eliminan las 1.072 páginas sin capa de texto (`texto` vacío). Son los únicos valores faltantes del corpus; 854 de ellas están en los documentos de la Segunda Guerra Mundial.
  2. Se eliminan las 187 portadas que la biblioteca agregó al comienzo de muchos PDF (*If you have problems reading this document...*).
  3. Se borra el encabezado de 6.759 páginas: la primera línea de la página, sin números ni signos, cuando se repite en al menos 5 páginas del mismo PDF.
  4. El texto se pasa a minúsculas, se unen las palabras partidas con guion al final de una línea, se eliminan números y caracteres especiales y se deja un solo espacio entre palabras.
  5. Se recuentan las palabras de cada página y se eliminan las 183 páginas que quedan sin palabras (tablas que solo tenían números).

  El corpus limpio tiene 25.423 páginas y 6.683.861 palabras. Antes de los pasos 3 a 5, el corpus sumaba 12.848.636 palabras: la diferencia son sobre todo las cifras de las tablas.

  Sobre el texto limpio se buscan con expresiones regulares los equivalentes en inglés de los cinco términos del proyecto:

  | Término | Columna | Expresión en inglés |
  |---|---|---|
  | ilegales | `ilegales` | `illegals` |
  | extranjero(s) ilegal(es) | `extranjeros_ilegales` | `illegal alien(s)` |
  | inmigrante(s) ilegal(es) | `inmigrantes_ilegales` | `illegal immigrant(s)` |
  | indocumentado(s) | `indocumentados` | `undocumented` seguido de alien, immigrant, migrant, worker, person, resident, entrant, individual (en singular o plural) o population |
  | no autorizado(s) | `no_autorizados` | `unauthorized` seguido de los mismos sustantivos |

  La frecuencia de cada término es el número de menciones dividido por el número de palabras del año (o de la colección), multiplicado por 100.000.

### Base de datos de destino

No hay una base de datos: las salidas son archivos CSV en `data/`, separados por comas y codificados en UTF-8, que se leen con `pd.read_csv`. Son la entrada de la fase de modelamiento.

| Archivo | Unidad | Filas |
|---|---|---|
| `data/corpus_fase2.csv.gz` | Una página con texto, ya limpia | 25.423 |
| `data/menciones_fase2.csv` | Una mención de un término | Una por mención |
| `data/frecuencias_anio_fase2.csv` | Un año de publicación | 104 |
| `data/frecuencias_coleccion_fase2.csv` | Una colección | 6 |
| `data/muestra_revision_fase2.csv` | Una mención de la muestra para revisión manual | 200 |

**`data/corpus_fase2.csv.gz`** (comprimido con gzip)

| Variable | Descripción | Tipo de dato |
|---|---|---|
| id_registro | Identificador del registro en el catálogo | entero |
| coleccion | Lista de *Agency Publications* a la que pertenece el registro | categórico |
| titulo | Título del registro en el catálogo | texto |
| anio | Año de publicación | entero |
| archivo | Nombre del PDF en `data/pdf/` | texto |
| pagina | Número de la página dentro del PDF | entero |
| texto | Texto limpio de la página: minúsculas, sin números ni signos, un espacio entre palabras | texto |
| palabras | Número de palabras del texto limpio | entero |

**`data/menciones_fase2.csv`**

| Variable | Descripción | Tipo de dato |
|---|---|---|
| termino | Término encontrado (`ilegales`, `extranjeros_ilegales`, `inmigrantes_ilegales`, `indocumentados`, `no_autorizados`) | categórico |
| coleccion, anio, archivo, pagina | Ubicación de la mención, igual que en el corpus | categórico / entero / texto / entero |
| mencion | Texto exacto que coincidió con la expresión | texto |
| contexto | Hasta 100 caracteres antes y después de la mención | texto |

**`data/frecuencias_anio_fase2.csv` y `data/frecuencias_coleccion_fase2.csv`**

| Variable | Descripción | Tipo de dato |
|---|---|---|
| anio o coleccion | Año de publicación o colección | entero o categórico |
| ilegales, extranjeros_ilegales, inmigrantes_ilegales, indocumentados, no_autorizados | Menciones del término por 100.000 palabras | real |
| palabras | Palabras del texto limpio en ese año o colección | entero |

**`data/muestra_revision_fase2.csv`**

Tiene las mismas columnas que `menciones_fase2.csv` más `correcta`, que se llena a mano: 1 si la mención corresponde de verdad al término buscado y 0 si es un error de OCR u otro uso de la palabra. El notebook no vuelve a generar este archivo si ya existe, para no borrar la revisión.
