# Project Charter - Entendimiento del Negocio

## Nombre del Proyecto

Uso de "ilegales" y sus variantes en las publicaciones de la agencia de inmigración de EE. UU., 1892-1995

## Objetivo del Proyecto

Medir, año por año, con qué frecuencia aparecen "ilegales", "extranjero(s) ilegal(es)", "inmigrante(s) ilegal(es)", "indocumentado(s)" y "no autorizado(s)" en las publicaciones oficiales de la agencia de inmigración de EE. UU. (Immigration Service, INS y sus antecesoras), y ver si el lenguaje oficial para referirse a la inmigración irregular ha cambiado con el tiempo. Como los documentos están en inglés, en ellos se buscan los equivalentes en inglés de cada término.

Hoy en EE. UU. hay un debate fuerte sobre inmigración, y una parte de ese debate es sobre las palabras: qué término usa el gobierno, los medios y cada lado político. La pregunta es si siempre se ha hablado así o si el lenguaje de la propia agencia cambió, cuándo cambió y qué términos reemplazaron a cuáles. Para responderla usamos una fuente oficial y continua: las publicaciones que la biblioteca histórica de USCIS tiene digitalizadas.

## Alcance del Proyecto

### Incluye:

- Las seis listas de la sección *Agency Publications* de la página del USCIS History Office and Library: Statistical Yearbook (1978-1995), Annual reports (1892-1986), Annual reports of the Commissioner of Naturalization (1913-1932), las series de conferencias de 1934 y 1943 y los documentos de la Segunda Guerra Mundial. En total son 189 registros del catálogo, 240 archivos PDF y 26.865 páginas con unos 12,9 millones de palabras, que se descargan desde el catálogo en línea de la biblioteca (EOS.Web OPAC). El detalle de las variables está en el [diccionario de datos](../data/data_dictionary.md).
- Como resultado se espera una serie anual con la frecuencia de cada término por cada 100.000 palabras, la identificación de los periodos en que cambia el término dominante, un modelo que ubique cada página en su década de publicación a partir de su texto y cuyos coeficientes muestren qué palabras marcan cada década, y un API para consultar el modelo y la frecuencia de cualquier término.
- El proyecto se considera exitoso si: (1) el corpus queda completo y reproducible desde el notebook de carga; (2) en una muestra revisada a mano de 200 menciones, al menos el 95 % corresponden de verdad al término buscado (no son errores de OCR ni otros usos de la palabra); y (3) la serie cubre todos los años con publicaciones y se puede decir, con los datos, si el lenguaje cambió y cuándo.

### Excluye:

- Publicaciones posteriores a 1995. La sección *Agency Publications* termina en ese año, así que el proyecto no cubre el lenguaje actual de USCIS, ICE o CBP.
- Los periódicos internos de la agencia (Monthly Review, Information Bulletin, I&N Reporter, Commissioner's Communiqué), que están en otra sección de la misma página. Pueden agregarse después para extender la serie hasta 2002.
- Las 1.072 páginas que no tienen capa de texto. En esta fase solo se cuentan; no se les aplica OCR nuevo.
- Cualquier juicio sobre cuál término es correcto. El proyecto describe el uso, no lo califica.

## Metodología

Seguimos TDSP (Team Data Science Process). En la fase 1 se define el problema y se construye el corpus: se leen las listas del catálogo, se descargan los PDF y se extrae el texto por página con `pypdf`. En la fase 2 se limpia el texto (OCR, guiones de fin de línea, encabezados repetidos), se normalizan los términos y sus variantes con expresiones regulares y se hace el análisis exploratorio: conteos por año y por colección y revisión manual de una muestra de menciones. En la fase 3 se extraen características del texto de cada página (bolsa de palabras, TF-IDF, selección chi² y LSA) y se entrenan modelos que clasifican su década de publicación: si el lenguaje cambió, el texto debería bastar para ubicar la página en el tiempo, y los coeficientes del modelo muestran qué palabras marcan cada década. En la fase 4 el modelo final se despliega como un API, que también da la frecuencia por año de cualquier término, y en la fase 5 se evalúa todo contra los criterios de éxito, se revisa con qué otras palabras se nombraba el tema antes de que aparecieran los términos del proyecto y se escribe el informe final.

## Cronograma

| Etapa | Duración Estimada | Fechas |
|------|---------|-------|
| Entendimiento del negocio y carga de datos | 1 semana | del 23 al 29 de noviembre de 2026 |
| Preprocesamiento, análisis exploratorio | 2 semanas | del 30 de noviembre al 13 de diciembre de 2026 |
| Modelamiento y extracción de características | 2 semanas | del 14 al 27 de diciembre de 2026 |
| Despliegue | 1 semana | del 28 de diciembre de 2026 al 3 de enero de 2027 |
| Evaluación y entrega final | 1 semana | del 4 al 10 de enero de 2027 |

## Equipo del Proyecto

- Julián Andrés Salazar - líder del proyecto, ingeniero de datos, científico de datos e ingeniero de machine learning (proyecto individual)

## Presupuesto

Es un proyecto académico y no tiene presupuesto asignado. Los datos son públicos y gratuitos, y todo se hace con herramientas de código abierto (Python, pandas, BeautifulSoup, pypdf, scikit-learn) en Google Colab o en un computador personal. El costo real es el tiempo de trabajo, que estimamos en unas 10 horas por semana durante las siete semanas del cronograma.

## Stakeholders

- Profesor y monitores del curso de Machine Learning Avanzado, que evalúan cada entrega.
- Investigadores de historia de la inmigración, periodistas y analistas de política migratoria, que son los usuarios del resultado: necesitan saber con datos cuándo y cómo cambió el lenguaje oficial, en lugar de suponerlo.
- USCIS History Office and Library, dueña de la fuente. No participa en el proyecto, pero de su catálogo depende la carga de datos.
- La expectativa principal es una serie confiable y reproducible, con la revisión manual que muestre que los conteos no son ruido del OCR.

## Aprobaciones

- Profesor del curso de Machine Learning Avanzado
- Firma: pendiente
- Fecha de aprobación: pendiente
