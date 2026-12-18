# Informe de salida

## Resumen Ejecutivo

El proyecto midió cómo cambió el lenguaje de las publicaciones oficiales de la agencia de inmigración de EE. UU. entre 1892 y 1995 para referirse a la inmigración irregular. Se construyó un corpus de 26.865 páginas (unos 12,9 millones de palabras) a partir de los 240 PDF de la sección *Agency Publications* del USCIS History Office and Library, se contaron los equivalentes en inglés de cinco términos ("ilegales", "extranjeros ilegales", "inmigrantes ilegales", "indocumentados" y "no autorizados"), se entrenó un modelo que ubica cada página en su década de publicación y se desplegó como un API.

La respuesta a la pregunta del proyecto es que el lenguaje sí cambió. Los cinco términos casi no existen antes de 1951: *illegal aliens* aparece en 1951, *undocumented* en 1976 y *unauthorized* en 1986. Antes de eso la agencia hablaba del mismo tema con otras palabras, como *debarred*, *surreptitious entry*, *wetback(s)* o *deportable aliens*. El modelo final ubica las páginas de prueba en su década con un F1 macro de 0,700 frente a 0,015 del modelo de referencia, y el 97,3 % queda en su década o en una vecina. Se cumplen los tres criterios de éxito del marco del proyecto.

El código de la evaluación está en [`scripts/evaluation/evaluacion.ipynb`](../../scripts/evaluation/evaluacion.ipynb), y todas las cifras de este informe salen de sus salidas.

## Resultados del proyecto

### Entregables por fase

| Fase | Entregable | Resultado |
|---|---|---|
| 1. Entendimiento del negocio y carga de datos | [Marco del proyecto](../business_understanding/project_charter.md), [diccionario de datos](../data/data_dictionary.md), `scripts/data_acquisition/carga_datos.ipynb` | Catálogo de 189 registros y 240 PDF; corpus de 26.865 páginas, 1.072 sin capa de texto |
| 2. Preprocesamiento y análisis exploratorio | [Definición de los datos](../data/data_definition.md), [resumen de los datos](../data/data_summary.md), `scripts/eda/analisis_exploratorio.ipynb` | 25.423 páginas con texto limpio, 480 menciones de los cinco términos, frecuencias por año y por colección y una muestra de 200 menciones para revisión manual |
| 3. Extracción de características y modelamiento | [Modelos de línea base](../modeling/baseline_models.md), [reporte del modelo](../modeling/model_report.md), `scripts/preprocessing/extraccion_caracteristicas.ipynb`, `scripts/training/modelamiento.ipynb` | TF-IDF, chi² y LSA versionados con DVC; cuatro modelos registrados en MLflow; modelo final: regresión logística con TF-IDF |
| 4. Despliegue | [Documento de despliegue](../deployment/deploymentdoc.md), `scripts/deployment/` | API en FastAPI y Docker, publicada en Railway, con `POST /decada` y `GET /frecuencia` |
| 5. Evaluación y entrega final | Este informe y `scripts/evaluation/evaluacion.ipynb` | Evaluación contra los criterios de éxito, evaluación del modelo final y vocabulario por década |

### Criterios de éxito

| Criterio del marco del proyecto | Resultado | ¿Se cumple? |
|---|---|---|
| 1. Corpus completo y reproducible desde el notebook de carga | 240 de 240 PDF del catálogo con sus páginas en el corpus; la carga no tiene pasos manuales | Sí |
| 2. Al menos 95 % de menciones correctas en una muestra de 200 revisada a mano | 197 de 200 correctas (98,5 %); intervalo de confianza exacto del 95 % de 95,7 % a 99,7 % | Sí |
| 3. La serie cubre todos los años con publicaciones y permite decir si el lenguaje cambió y cuándo | 104 de 104 años entre 1892 y 1995; *illegal aliens* aparece en 1951, *undocumented* en 1976 y *unauthorized* en 1986, y en la década de 1990 *undocumented* pasa a ser el término dominante | Sí |

En la revisión manual, 197 menciones de la muestra se refieren a personas en situación migratoria irregular. Las otras 3 son casos dudosos de *illegal alien* delante de otro sustantivo (*illegal alien entry*, *illegal alien activity*) y se contaron como incorrectas; ninguna es un error de OCR. Las definiciones del glosario de los anuarios estadísticos se repiten año tras año, y por eso 85 de las 480 menciones (17,7 %) tienen un contexto idéntico al de otra.

### Evaluación del modelo final y comparación con el modelo de referencia

El modelo final es un `Pipeline` de TF-IDF (palabras y bigramas, 20.000 términos) y regresión logística (`C = 10`). Se evaluó a través del API publicada en Railway (`POST /decada`), tal como la usa cualquier persona, en las 3.727 páginas de prueba, que pertenecen a registros del catálogo que no se usaron para entrenar ni para elegir hiperparámetros.

| Modelo | Exactitud | F1 macro |
|---|---:|---:|
| Referencia (década más frecuente) | 0,090 | 0,015 |
| Regresión logística con TF-IDF | 0,746 | 0,700 |

La década más frecuente en entrenamiento es 1940 (31,6 % de las páginas) y en prueba es 1980 (24,1 %), porque la partición separa registros completos del catálogo. Por eso el modelo de referencia, que siempre predice 1940, acierta solo el 9,0 %, y por eso la métrica principal es el F1 macro, que pesa igual a todas las décadas.

![Matriz de confusión del modelo final](figuras/matriz_confusion.png)

- **Distancia de los errores:** el 74,6 % de las páginas queda en su década, el 22,7 % en una vecina y solo el 2,7 % a más de diez años. El modelo ordena bien las páginas en el tiempo aunque no siempre acierte la década exacta, que es lo esperable si el lenguaje cambia de forma gradual.
- **Décadas:** las mejores son 1960 (F1 de 0,87) y 1950 (0,85). Las peores son 1930 (0,45), que reparte sus errores entre 1920 (35 páginas) y 1940 (34), y 1890 (0,51): solo 47 de sus 134 páginas quedan en su década y 63 quedan en 1900, porque los informes de fin de siglo comparten formato con los siguientes. El error más grande son 233 páginas de 1980 clasificadas como 1990.
- **Colecciones:** la exactitud va de 0,510 en las conferencias de 1934 a 1,000 en los documentos de la Segunda Guerra Mundial. Las colecciones de una sola década y formato propio son fáciles de reconocer, así que parte del acierto viene del tipo de documento. Los informes anuales, la única colección que cubre ocho décadas, quedan en 0,710; ese es el número que mejor mide si el lenguaje basta para ubicar una página en el tiempo.

### Resultados y su relevancia

**Cuándo aparece cada término.** La serie de los cinco términos da la primera respuesta:

| Década | Término dominante | Frecuencia por 100.000 palabras |
|---|---|---:|
| 1950 | *illegal aliens* | 12,37 |
| 1960 | *illegal aliens* | 3,47 |
| 1970 | *illegal aliens*, seguido muy de cerca por *undocumented* | 17,76 y 17,28 |
| 1980 | *illegal aliens* | 25,95 |
| 1990 | *undocumented* | 19,94 |

Antes de 1951 el único de los cinco términos que aparece es *illegal immigrant*, en 1924.

**Cómo se hablaba antes.** La ausencia de los cinco términos no quiere decir que la agencia no hablara del tema. Se consultaron en el endpoint `GET /frecuencia` del API dos familias de expresiones, elegidas después de leer sus contextos en el corpus:

![Vocabulario del control migratorio por década](figuras/vocabulario_decadas.png)

- **De 1890 a 1920 el vocabulario es el del control en los puertos.** Dominan *debarred* (extranjeros rechazados al llegar, con 67,2 por 100.000 palabras en la década de 1900) y *contract laborers* (trabajadores contratados en el exterior, prohibidos desde 1885). La entrada clandestina se nombra como *surreptitious entry*, y los extranjeros sin permiso dentro del país, como *unlawfully in the United States*.
- **En los años cincuenta el foco pasa a la entrada ilegal por tierra.** Crecen *illegal entry* e *illegal aliens*, y aparece *wetback(s)* (9,5), un término despectivo que la agencia usó de forma oficial en esa década y que casi no aparece en ninguna otra.
- **De 1960 a 1990 domina el lenguaje administrativo.** *Deportable alien(s)* es más frecuente que *illegal alien(s)* en las cuatro décadas, y *entered without inspection* describe la forma de entrada.
- **El contrabando cambia de objeto.** *Smuggling* tiene dos picos, de 1900 a 1920 y de 1950 a 1980. En 34 páginas entre 1909 y 1923 la agencia llama *contraband chinese* a los inmigrantes chinos que entraban a pesar de la ley de exclusión. En los años veinte aparece *liquor*, durante la prohibición; desde los cincuenta, *narcotic(s)*, y en los setenta, *marijuana* y *drug traffic*.

Para investigadores, periodistas y analistas de política migratoria, esto da una base de datos verificable para una discusión que suele hacerse de memoria: *illegal aliens* no es el término histórico de la agencia, sino uno de mediados del siglo XX, y cada época tuvo su propio vocabulario. Con el endpoint `GET /frecuencia` del API cualquier persona puede consultar otro término y ver su serie.

## Lecciones aprendidas

- **Los datos.** El OCR de los PDF es irregular: hay palabras partidas, letras confundidas y 1.072 páginas sin texto, 854 de ellas en los documentos de la Segunda Guerra Mundial. La limpieza de la fase 2 y la exigencia de que *undocumented* y *unauthorized* vayan seguidos de un sustantivo de persona contribuyeron a que la muestra revisada tuviera solo 3 casos dudosos y ningún error de OCR. Lo que no se midió es la exhaustividad: una mención deformada por el OCR no se encuentra.
- **La fuente.** La página de USCIS bloquea las peticiones automáticas, pero el catálogo de la biblioteca no, así que la carga se hizo reenviando los formularios de ASP.NET del catálogo. Si la biblioteca cambia de sistema, esa parte del código tendrá que ajustarse.
- **La mezcla de colecciones.** Los informes anuales terminan en 1986 y los anuarios estadísticos empiezan en 1978, con un formato muy distinto y un glosario que se repite cada año. Por eso las frecuencias se normalizan por palabras, se miran por colección y se revisa el texto repetido.
- **El modelamiento.** Un clasificador lineal sobre TF-IDF fue suficiente y además se puede interpretar: sus coeficientes muestran qué palabras marcan cada década. La partición por registro del catálogo evitó que páginas del mismo informe quedaran en entrenamiento y en prueba.
- **El despliegue.** Un modelo guardado con `joblib` solo se carga con la misma versión de scikit-learn, así que las versiones quedaron fijadas en `requirements.txt`. Las características se versionaron con DVC y se subieron con `dvc push` a un remoto en Google Drive; quien tenga permiso en la carpeta las baja con `dvc pull` sin volver a correr la fase 3.
- **El plan.** El marco del proyecto proponía modelos de tópicos, embeddings y un tablero. Se reemplazaron por el clasificador de décadas, que responde la misma pregunta con una métrica clara, y por un API, que es el despliegue que pide el curso. El análisis de vocabulario de la fase 5 cubre una parte de lo que se esperaba de los contextos.
- **Recomendación para proyectos parecidos:** revisar a mano una muestra de los conteos antes de interpretar cualquier serie que salga de texto con OCR, y separar la partición por documento y no por página.

## Impacto del proyecto

- **Impacto:** el proyecto deja una serie reproducible del lenguaje oficial sobre inmigración irregular entre 1892 y 1995, revisada a mano, y un API público para consultar la frecuencia de cualquier término en las publicaciones de la agencia. Describe el uso de las palabras; no juzga cuál es la correcta.
- **Mejoras y desarrollo futuro:**
  - Extender la serie hasta 2002 con los periódicos internos de la agencia (Monthly Review, I&N Reporter y otros), que están en la misma página de USCIS.
  - Aplicar OCR nuevo a las 1.072 páginas sin texto y medir la exhaustividad de los conteos.
  - Quitar el texto repetido de los anuarios estadísticos antes de calcular frecuencias.
  - Estudiar los contextos de cada término con embeddings entrenados por periodo para encontrar el vocabulario de cada época de forma automática, y no solo con listas elegidas a mano.
  - Monitorear el uso del API y registrar los términos consultados.

## Conclusiones

- El lenguaje oficial de la agencia sobre la inmigración irregular cambió: *illegal aliens* aparece en 1951, *undocumented* en 1976 y *unauthorized* en 1986. Antes se usaba otro vocabulario: *debarred*, *surreptitious entry*, *wetback(s)* y *deportable aliens*.
- Se cumplen los tres criterios de éxito: el corpus está completo y es reproducible, el 98,5 % de la muestra revisada es correcta (intervalo del 95 % de 95,7 % a 99,7 %) y la serie cubre los 104 años.
- El modelo final ubica las páginas en su década con un F1 macro de 0,700 frente a 0,015 del modelo de referencia, y el 97,3 % queda en su década o en una vecina. Parte de su acierto viene del tipo de documento.
- Para proyectos futuros se recomienda revisar a mano los conteos de texto con OCR antes de interpretarlos y medir también su exhaustividad.

## Agradecimientos

- Al profesor y a los monitores del curso de Machine Learning Avanzado de la Universidad Nacional de Colombia, por la plantilla, los talleres y las revisiones de cada entrega.
- Al USCIS History Office and Library, que digitalizó y publicó las publicaciones de la agencia con acceso libre.
