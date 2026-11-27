# USCIS Agency Publications

Proyecto aplicado de Machine Learning Avanzado (Universidad Nacional de Colombia) que mide con qué frecuencia aparecen **"ilegales"**, **"extranjero(s) ilegal(es)"**, **"inmigrante(s) ilegal(es)"**, **"indocumentado(s)"** y **"no autorizado(s)"** (sus equivalentes en inglés en el texto original) en las publicaciones oficiales de la agencia de inmigración de EE. UU. entre **1892 y 1995**, a partir de los PDF digitalizados por el USCIS History Office and Library. La pregunta es simple: hoy el lenguaje sobre inmigración está en el centro del debate en EE. UU., pero ¿siempre se habló así, o el lenguaje oficial de la agencia cambió con el tiempo?

El repositorio sigue la plantilla [TDSP](https://github.com/mindlab-unal/tdsp_template) del curso, con una carpeta de documentos y una de notebooks por fase:

| Fase | Qué hace | Estado |
|---|---|---|
| **1. Entendimiento del negocio y carga de datos** | Marco del proyecto, diccionario de datos y notebook que arma el corpus desde el catálogo de la biblioteca | Entregada |
| **2. Preprocesamiento y análisis exploratorio** | Limpieza del texto OCR, normalización de los términos y conteos por año | Pendiente |
| **3. Modelamiento** | Series normalizadas, puntos de cambio y contextos de cada término (n-gramas, embeddings, tópicos) | Pendiente |
| **4. Despliegue** | Tablero con las series | Pendiente |
| **5. Evaluación y entrega final** | Revisión contra los criterios de éxito e informe | Pendiente |

**El marco del proyecto (objetivo, alcance, criterios de éxito, cronograma) está en [`docs/business_understanding/project_charter.md`](docs/business_understanding/project_charter.md)** y las variables de cada tabla en [`docs/data/data_dictionary.md`](docs/data/data_dictionary.md). Este README es el manual de uso; esos documentos son el porqué.

---

<a id="toc"></a>

# Tabla de contenido

- [Estructura del repositorio](#estructura)
- [Fuente de los datos](#fuente)
- [Entorno](#entorno)
- [Cómo correr la carga](#correr)
- [Fase 1: carga de datos](#fase-1)
- [Archivos de salida](#salidas)
- [Requisitos de software](#software)
- [Advertencias conocidas](#advertencias)
- [Autor](#autor)

---

<a id="estructura"></a>
# Estructura del repositorio

```bash
uscis_agency_publications/
├── data/                                  # se crea al correr la carga
│   ├── pdf/                               # 240 PDF descargados (no se suben, ver .gitignore)
│   ├── catalogo_fase1.csv                 # un registro por archivo PDF
│   └── corpus_fase1.csv.gz                # una fila por página con su texto
├── docs/
│   ├── business_understanding/
│   │   └── project_charter.md             # marco del proyecto (fase 1)
│   ├── data/
│   │   ├── data_dictionary.md             # diccionario de datos (fase 1)
│   │   ├── data_definition.md
│   │   └── data_summary.md
│   ├── modeling/
│   ├── deployment/
│   └── acceptance/
├── scripts/
│   ├── data_acquisition/
│   │   └── carga_datos.ipynb              # notebook de la fase 1
│   ├── preprocessing/
│   ├── eda/
│   ├── training/
│   └── evaluation/
├── src/nombre_paquete/                    # paquete de la plantilla, se llena en fases siguientes
├── pyproject.toml
└── README.md
```

Las carpetas y documentos que todavía no tienen contenido son los de la plantilla y se llenan en su fase.

[↑ Volver a la tabla de contenido](#toc)

---

<a id="fuente"></a>
# Fuente de los datos

La página [About the History Office and Library](https://www.uscis.gov/about-us/our-history/about-the-history-office-and-library) de USCIS tiene, en *Collection Highlights*, una sección llamada **Agency Publications** con seis enlaces. Cada enlace abre una lista especial del catálogo en línea de la biblioteca (EOS.Web OPAC, `eosfcweb01.eosfc-intl.net/U95007`):

| Código de lista | Colección | Años |
|---|---|---|
| 9040350 | Statistical Yearbook | 1978-1995 |
| 9040390 | Annual reports | 1892-1986 |
| 9040369 | Annual reports of the Commissioner of Naturalization | 1913-1932 |
| 8711627 | INS 1934 Lecture series | 1934-1935 |
| 8710147 | INS 1943 Lecture series | 1943 |
| 10607303 | World War II INS Documents | 1940-1946 |

Los PDF son escaneos con capa de texto OCR hecha por la biblioteca. Son documentos del gobierno federal de EE. UU. y de dominio público.

La página de USCIS bloquea las peticiones automáticas, por eso el notebook no la lee: los seis códigos de lista se tomaron de sus enlaces y están escritos en la primera celda. El catálogo sí responde a peticiones normales.

[↑ Volver a la tabla de contenido](#toc)

---

<a id="entorno"></a>
# Entorno

Python 3.10 o superior. Las dependencias están en `pyproject.toml`:

```bash
pip install pandas requests beautifulsoup4 pypdf jupyter
```

El notebook también corre en Google Colab, que ya trae todo menos `pypdf` (`!pip install pypdf`).

[↑ Volver a la tabla de contenido](#toc)

---

<a id="correr"></a>
# Cómo correr la carga

```bash
cd scripts/data_acquisition
jupyter nbconvert --to notebook --execute --inplace carga_datos.ipynb
```

o abrir `carga_datos.ipynb` y ejecutar todas las celdas. Las rutas son relativas al notebook, así que los datos quedan en `data/` en la raíz del repositorio.

La primera corrida descarga unos 2 GB de PDF y tarda alrededor de 10 minutos (la mayor parte es la extracción de texto). Los PDF que ya existen en `data/pdf/` no se vuelven a descargar.

[↑ Volver a la tabla de contenido](#toc)

---

<a id="fase-1"></a>
# Fase 1: carga de datos

`scripts/data_acquisition/carga_datos.ipynb` tiene cinco secciones:

| Sección | Qué hace |
|---|---|
| **1. Librerías y rutas** | Imports, carpetas de datos y los seis códigos de lista |
| **2. Catálogo de registros** | Carga cada lista reenviando su formulario de ASP.NET (`LoadListButton`, 100 registros por página) y saca de cada registro su identificador, título, editorial y año |
| **3. Enlaces a los PDF** | Recorre la galería de medios de cada registro (`EOSMediaLinksPopUp.aspx`), que entrega un archivo por llamada, y se queda con los PDF |
| **4. Descarga y extracción de texto** | Descarga cada PDF si no existe y extrae el texto página por página con `pypdf` |
| **5. Corpus** | Une catálogo, archivos y páginas, cuenta palabras y guarda los dos archivos de salida |

Resultado de la última ejecución (las salidas quedan guardadas en el notebook):

| Colección | Registros | PDF | Páginas | Páginas sin texto | Palabras |
|---|---:|---:|---:|---:|---:|
| Statistical Yearbook, 1978-1995 | 18 | 18 | 3.570 | 12 | 2.199.928 |
| Annual reports, 1892-1986 | 92 | 94 | 14.908 | 190 | 8.042.612 |
| Annual reports of Commissioner of Naturalization, 1913-1932 | 20 | 20 | 1.082 | 16 | 552.296 |
| INS 1934 Lecture series | 31 | 32 | 370 | 0 | 140.684 |
| INS 1943 Lecture series | 20 | 25 | 616 | 0 | 206.024 |
| World War II INS Documents | 8 | 51 | 6.319 | 854 | 1.709.897 |
| **Total** | **189** | **240** | **26.865** | **1.072** | **12.851.441** |

[↑ Volver a la tabla de contenido](#toc)

---

<a id="salidas"></a>
# Archivos de salida

| Archivo | Unidad | Uso |
|---|---|---|
| `data/catalogo_fase1.csv` | Un archivo PDF (240 filas) | Metadatos y URL de cada PDF |
| `data/corpus_fase1.csv.gz` | Una página de un PDF (26.865 filas) | Texto de entrada para la fase 2 |
| `data/pdf/<id_registro>_<parte>.pdf` | Un archivo PDF | Copia local de los originales, no se sube al repositorio |

La descripción de cada columna está en el [diccionario de datos](docs/data/data_dictionary.md).

[↑ Volver a la tabla de contenido](#toc)

---

<a id="software"></a>
# Requisitos de software

| Paquete | Uso |
|---|---|
| `requests` | Sesión con el catálogo, reenvío de formularios y descarga de PDF |
| `beautifulsoup4` | Lectura del formulario y de las celdas de cada registro |
| `pypdf` | Extracción del texto de cada página |
| `pandas` | Tablas de catálogo y corpus |
| `jupyter` | Ejecución del notebook |

[↑ Volver a la tabla de contenido](#toc)

---

<a id="advertencias"></a>
# Advertencias conocidas

- **Calidad del OCR.** El texto es el que trae cada PDF. Hay errores de reconocimiento, sobre todo en los informes más antiguos y en las tablas, y 1.072 páginas no tienen texto (la mayoría en los documentos de la Segunda Guerra Mundial). En la fase 2 se revisa a mano una muestra de menciones antes de confiar en los conteos.
- **Cobertura.** La sección *Agency Publications* llega hasta 1995 y no todos los años tienen el mismo tipo de documento: hasta 1986 hay informes anuales y desde 1978 anuarios estadísticos. Por eso las frecuencias se normalizan por número de palabras y se miran también por colección.
- **El año es el de publicación.** Sale del campo de editorial del catálogo. En los registros que cubren varios años (por ejemplo `1941-42`) se toma el primero.
- **Dependencia del catálogo.** La carga depende de la estructura actual del EOS.Web OPAC (nombres de controles ASP.NET y de la galería de medios). Si la biblioteca cambia el sistema, las secciones 2 y 3 del notebook tendrán que ajustarse.

[↑ Volver a la tabla de contenido](#toc)

---

<a id="autor"></a>
# Autor

- Julián Andrés Salazar

[↑ Volver a la tabla de contenido](#toc)
