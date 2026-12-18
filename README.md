# USCIS Agency Publications

Proyecto aplicado de Machine Learning Avanzado (Universidad Nacional de Colombia) que mide con qué frecuencia aparecen **"ilegales"**, **"extranjero(s) ilegal(es)"**, **"inmigrante(s) ilegal(es)"**, **"indocumentado(s)"** y **"no autorizado(s)"** (sus equivalentes en inglés en el texto original) en las publicaciones oficiales de la agencia de inmigración de EE. UU. entre **1892 y 1995**, a partir de los PDF digitalizados por el USCIS History Office and Library. La pregunta es simple: hoy el lenguaje sobre inmigración está en el centro del debate en EE. UU., pero ¿siempre se habló así, o el lenguaje oficial de la agencia cambió con el tiempo?

El repositorio sigue la plantilla [TDSP](https://github.com/mindlab-unal/tdsp_template) del curso, con una carpeta de documentos y una de notebooks por fase:

| Fase | Qué hace | Estado |
|---|---|---|
| **1. Entendimiento del negocio y carga de datos** | Marco del proyecto, diccionario de datos y notebook que arma el corpus desde el catálogo de la biblioteca | Entregada |
| **2. Preprocesamiento y análisis exploratorio** | Limpieza del texto OCR, normalización de los términos y conteos por año | Entregada |
| **3. Modelamiento** | Clasificación de la década de cada página con bolsa de palabras, TF-IDF, chi² y LSA; Naive Bayes y regresión logística frente a un modelo de referencia | Entregada |
| **4. Despliegue** | API con FastAPI, empaquetada en Docker: década de una página y frecuencia por año de cualquier término | Entregada |
| **5. Evaluación y entrega final** | Evaluación contra los criterios de éxito, evaluación del modelo final, vocabulario por década e informe de salida | Entregada |

**El marco del proyecto (objetivo, alcance, criterios de éxito, cronograma) está en [`docs/business_understanding/project_charter.md`](docs/business_understanding/project_charter.md)** y las variables de cada tabla en [`docs/data/data_dictionary.md`](docs/data/data_dictionary.md). Este README es el manual de uso; esos documentos son el porqué.

---

<a id="toc"></a>

# Tabla de contenido

- [Estructura del repositorio](#estructura)
- [Fuente de los datos](#fuente)
- [Entorno](#entorno)
- [Cómo correr la carga](#correr)
- [Fase 1: carga de datos](#fase-1)
- [Fase 2: preprocesamiento y análisis exploratorio](#fase-2)
- [Fase 3: extracción de características y modelamiento](#fase-3)
- [Fase 4: despliegue](#fase-4)
- [Fase 5: evaluación y entrega final](#fase-5)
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
│   ├── corpus_fase1.csv.gz                # una fila por página con su texto
│   ├── corpus_fase2.csv.gz                # páginas con el texto limpio
│   ├── menciones_fase2.csv                # una fila por mención de un término
│   ├── frecuencias_anio_fase2.csv         # frecuencia de cada término por año
│   ├── frecuencias_coleccion_fase2.csv    # frecuencia de cada término por colección
│   ├── muestra_revision_fase2.csv         # 200 menciones para revisar a mano
│   ├── features/                          # características de la fase 3 (versionadas con DVC, no se suben)
│   └── features.dvc                       # huella de DVC de data/features
├── docs/
│   ├── business_understanding/
│   │   └── project_charter.md             # marco del proyecto (fase 1)
│   ├── data/
│   │   ├── data_dictionary.md             # diccionario de datos (fase 1)
│   │   ├── data_definition.md             # definición de los datos (fase 2)
│   │   ├── data_summary.md                # reporte del análisis exploratorio (fase 2)
│   │   └── figuras/                       # gráficos del reporte
│   ├── modeling/
│   │   ├── baseline_models.md             # reporte de línea base (fase 3)
│   │   ├── model_report.md                # reporte del modelo final (fase 3)
│   │   └── figuras/                       # gráficos de los reportes
│   ├── deployment/
│   │   └── deploymentdoc.md               # despliegue e infraestructura (fase 4)
│   └── acceptance/
│       ├── exit_report.md                 # informe de salida (fase 5)
│       └── figuras/                       # gráficos del informe
├── scripts/
│   ├── data_acquisition/
│   │   └── carga_datos.ipynb              # notebook de la fase 1
│   ├── preprocessing/
│   │   └── extraccion_caracteristicas.ipynb  # notebook de la fase 3
│   ├── eda/
│   │   └── analisis_exploratorio.ipynb    # notebook de la fase 2
│   ├── training/
│   │   └── modelamiento.ipynb             # notebook de la fase 3 (registra los modelos en MLflow)
│   ├── deployment/
│   │   ├── despliegue.ipynb               # notebook de la fase 4
│   │   ├── main.py                        # API en FastAPI
│   │   ├── model.joblib                   # modelo final (TF-IDF y regresión logística)
│   │   ├── corpus_api.csv.gz              # año, texto y palabras de cada página, para las frecuencias
│   │   ├── requirements.txt               # dependencias del API
│   │   └── Dockerfile                     # imagen de Docker del API
│   └── evaluation/
│       └── evaluacion.ipynb               # notebook de la fase 5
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
pip install pandas requests truststore beautifulsoup4 pypdf matplotlib seaborn scikit-learn dvc "mlflow==3.6.0" "sqlalchemy<2.1" fastapi uvicorn jupyter
```

El notebook también corre en Google Colab, que ya trae todo menos `pypdf` y `truststore` (`!pip install pypdf truststore`).

[↑ Volver a la tabla de contenido](#toc)

---

<a id="correr"></a>
# Cómo correr la carga

```bash
cd scripts/data_acquisition
jupyter nbconvert --to notebook --execute --inplace carga_datos.ipynb
```

o abrir `carga_datos.ipynb` y ejecutar todas las celdas. Las rutas son relativas al notebook, así que los datos quedan en `data/` en la raíz del repositorio.

La primera corrida descarga unos 2 GB de PDF. Según la conexión puede tardar más de una hora, y la extracción de texto toma varios minutos más. Los PDF que ya existen en `data/pdf/` no se vuelven a descargar.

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

<a id="fase-2"></a>
# Fase 2: preprocesamiento y análisis exploratorio

`scripts/eda/analisis_exploratorio.ipynb` parte de `data/corpus_fase1.csv.gz` y tiene ocho secciones:

| Sección | Qué hace |
|---|---|
| **1. Librerías y rutas** | Imports y carpeta de datos |
| **2. Carga y descripción general** | Tamaño, columnas y tipos del corpus |
| **3. Valores faltantes** | Cuenta por colección las páginas sin capa de texto y las elimina |
| **4. Limpieza del texto** | Quita portadas y encabezados repetidos, pasa a minúsculas, une palabras partidas y elimina números y signos |
| **5. Estadísticas descriptivas** | Palabras por página, por colección y por año, y palabras más frecuentes |
| **6. Menciones de cada término** | Busca con expresiones regulares los equivalentes en inglés de los cinco términos |
| **7. Frecuencia por 100.000 palabras** | Frecuencias por año y por colección |
| **8. Muestra para revisión manual** | Saca 200 menciones al azar para revisar a mano |

Se ejecuta igual que la carga, desde `scripts/eda`, y tarda alrededor de un minuto. La definición de los datos está en [`docs/data/data_definition.md`](docs/data/data_definition.md) y los resultados del análisis en [`docs/data/data_summary.md`](docs/data/data_summary.md).

[↑ Volver a la tabla de contenido](#toc)

---

<a id="fase-3"></a>
# Fase 3: extracción de características y modelamiento

El modelo clasifica la década de publicación de cada página a partir de su texto. Si el lenguaje de la agencia cambió con el tiempo, el texto debería bastar para ubicar la página en su década, y las palabras que más pesan en cada década muestran en qué cambió.

| Notebook | Qué hace |
|---|---|
| `scripts/preprocessing/extraccion_caracteristicas.ipynb` | Define la década como variable objetivo, separa el 20 % de los registros para prueba, extrae bolsa de palabras, TF-IDF, selección chi² y LSA, y versiona las características con DVC |
| `scripts/training/modelamiento.ipynb` | Entrena un modelo de referencia, Naive Bayes y dos regresiones logísticas con búsqueda de hiperparámetros, registra todo en MLflow y evalúa el modelo final |

Se ejecutan en ese orden, desde su carpeta. El primero inicializa DVC la primera vez y hace los commits de las características; el segundo crea la base local de MLflow, que se consulta con `mlflow ui --backend-store-uri sqlite:///mlflow.db` desde `scripts/training`.

El modelo final es la regresión logística con TF-IDF, con F1 macro de 0,699 en prueba frente a 0,015 del modelo de referencia. La comparación de modelos está en [`docs/modeling/baseline_models.md`](docs/modeling/baseline_models.md) y el detalle del modelo final en [`docs/modeling/model_report.md`](docs/modeling/model_report.md).

[↑ Volver a la tabla de contenido](#toc)

---

<a id="fase-4"></a>
# Fase 4: despliegue

El modelo final se despliega como un API con dos endpoints: `POST /decada` recibe el texto de una o varias páginas y devuelve la década de publicación de cada una, y `GET /frecuencia` recibe cualquier término y devuelve su frecuencia por cada 100.000 palabras en cada año, como las series de la fase 2.

| Archivo | Qué hace |
|---|---|
| `scripts/deployment/despliegue.ipynb` | Une el TF-IDF y la regresión logística de la fase 3 en un `Pipeline`, lo entrena con la misma partición, lo registra en MLflow como `decada_publicacion`, lo guarda en `model.joblib`, escribe el API, sus dependencias y el `Dockerfile`, y prueba el API con las páginas de prueba, primero con uvicorn y después en un contenedor de Docker |
| `scripts/deployment/main.py` | API en FastAPI con los endpoints `POST /decada` y `GET /frecuencia` |
| `scripts/deployment/Dockerfile` | Imagen con Python 3.11, las dependencias, el API y el modelo |

Para correr el API en un contenedor, desde `scripts/deployment`:

```bash
docker build -t decada_api .
docker run -d -p 8000:8000 --name decada_api decada_api
curl -X POST http://localhost:8000/decada -H "Content-Type: application/json" -d '{"textos": ["texto de una página"]}'
curl "http://localhost:8000/frecuencia?termino=illegal%20aliens"
```

El API está publicada en Railway: https://uscisagencypublications-production.up.railway.app/docs, donde se pueden probar los dos endpoints desde el navegador.

La infraestructura, las instrucciones de instalación, configuración, uso y mantenimiento y el despliegue en Railway están en [`docs/deployment/deploymentdoc.md`](docs/deployment/deploymentdoc.md).

[↑ Volver a la tabla de contenido](#toc)

---

<a id="fase-5"></a>
# Fase 5: evaluación y entrega final

`scripts/evaluation/evaluacion.ipynb` parte de los archivos de las fases anteriores y del API de la fase 4 publicada en Railway, y tiene siete secciones:

| Sección | Qué hace |
|---|---|
| **1. Librerías y rutas** | Imports y carpeta de datos |
| **2. Criterio 1** | Revisa que cada PDF del catálogo tenga sus páginas en el corpus |
| **3. Criterio 2** | Lee la revisión manual de `data/muestra_revision_fase2.csv` (columna `correcta`), calcula la proporción de menciones correctas con su intervalo de confianza exacto y cuenta las menciones con texto repetido |
| **4. Criterio 3** | Revisa la cobertura de la serie y el término dominante de cada década |
| **5. Evaluación del modelo final** | Envía las páginas de prueba a `POST /decada` del API y las evalúa frente al modelo de referencia, con la matriz de confusión, la proporción de cada década en entrenamiento y en prueba, la distancia en años de los errores y la exactitud por colección |
| **6. Vocabulario del control migratorio por década** | Consulta en `GET /frecuencia` del API dos familias de expresiones (entrada y permanencia irregular, y contrabando) y las pasa a frecuencia por década |
| **7. Resultado frente a los criterios de éxito** | Tabla de resumen |

Se ejecuta desde `scripts/evaluation` y tarda menos de un minuto. Los resultados y su interpretación están en [`docs/acceptance/exit_report.md`](docs/acceptance/exit_report.md).

[↑ Volver a la tabla de contenido](#toc)

---

<a id="salidas"></a>
# Archivos de salida

| Archivo | Unidad | Uso |
|---|---|---|
| `data/catalogo_fase1.csv` | Un archivo PDF (240 filas) | Metadatos y URL de cada PDF |
| `data/corpus_fase1.csv.gz` | Una página de un PDF (26.865 filas) | Texto de entrada para la fase 2 |
| `data/pdf/<id_registro>_<parte>.pdf` | Un archivo PDF | Copia local de los originales, no se sube al repositorio |
| `data/corpus_fase2.csv.gz` | Una página con texto, ya limpia (25.423 filas) | Texto de entrada para la fase 3 |
| `data/menciones_fase2.csv` | Una mención de un término | Contextos de cada término |
| `data/frecuencias_anio_fase2.csv` | Un año de publicación (104 filas) | Serie de frecuencias por 100.000 palabras |
| `data/frecuencias_coleccion_fase2.csv` | Una colección (6 filas) | Frecuencias por colección |
| `data/muestra_revision_fase2.csv` | Una mención (200 filas) | Revisión manual de la precisión de los conteos |
| `data/features/` | Matrices TF-IDF, chi² y LSA de entrenamiento y prueba, partición y vocabularios | Entrada del modelamiento; se versiona con DVC (`data/features.dvc`) |
| `scripts/training/mlflow.db` y `scripts/training/mlruns/` | Un experimento de MLflow con un registro por modelo | Hiperparámetros, métricas y modelos entrenados; no se suben al repositorio |

La descripción de cada columna está en el [diccionario de datos](docs/data/data_dictionary.md) para la fase 1 y en la [definición de los datos](docs/data/data_definition.md) para la fase 2. Las características de la fase 3 se describen en el [reporte del modelo final](docs/modeling/model_report.md).

[↑ Volver a la tabla de contenido](#toc)

---

<a id="software"></a>
# Requisitos de software

| Paquete | Uso |
|---|---|
| `requests` | Sesión con el catálogo, reenvío de formularios y descarga de PDF |
| `truststore` | Verificación del certificado del catálogo con los certificados del sistema operativo |
| `beautifulsoup4` | Lectura del formulario y de las celdas de cada registro |
| `pypdf` | Extracción del texto de cada página |
| `pandas` | Tablas de catálogo y corpus |
| `matplotlib` y `seaborn` | Gráficos del análisis exploratorio |
| `scikit-learn` | Conteo de palabras, extracción y selección de características, modelos y evaluación |
| `dvc` | Versionamiento de las características |
| `mlflow` | Registro de los experimentos y modelos |
| `joblib` | Guardado del modelo que usa el API |
| `fastapi` y `uvicorn` | API del modelo |
| Docker | Imagen y contenedor del API |
| `jupyter` | Ejecución del notebook |

[↑ Volver a la tabla de contenido](#toc)

---

<a id="advertencias"></a>
# Advertencias conocidas

- **Calidad del OCR.** El texto es el que trae cada PDF. Hay errores de reconocimiento, sobre todo en los informes más antiguos y en las tablas, y 1.072 páginas no tienen texto (la mayoría en los documentos de la Segunda Guerra Mundial). En la fase 5 se revisaron a mano las 200 menciones de la muestra de la fase 2 y 197 son correctas; lo que no se midió es cuántas menciones se pierden por errores del OCR.
- **Cobertura.** La sección *Agency Publications* llega hasta 1995 y no todos los años tienen el mismo tipo de documento: hasta 1986 hay informes anuales y desde 1978 anuarios estadísticos. Por eso las frecuencias se normalizan por número de palabras y se miran también por colección.
- **El año es el de publicación.** Sale del campo de editorial del catálogo. En los registros que cubren varios años (por ejemplo `1941-42`) se toma el primero.
- **Dependencia del catálogo.** La carga depende de la estructura actual del EOS.Web OPAC (nombres de controles ASP.NET y de la galería de medios). Si la biblioteca cambia el sistema, las secciones 2 y 3 del notebook tendrán que ajustarse.

[↑ Volver a la tabla de contenido](#toc)

---

<a id="autor"></a>
# Autor

- Julián Andrés Salazar

[↑ Volver a la tabla de contenido](#toc)
