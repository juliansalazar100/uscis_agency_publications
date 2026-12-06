# Reporte del Modelo Final

## Resumen Ejecutivo

El modelo final es una regresión logística sobre la representación TF-IDF del texto de cada página (palabras y bigramas). Clasifica la década de publicación de las páginas de prueba con una exactitud de 0,746 y un F1 macro de 0,699, frente a 0,090 y 0,015 del modelo de referencia que siempre predice la década más frecuente. Los errores se concentran en décadas vecinas, y los coeficientes del modelo muestran qué palabras caracterizan cada década. Entre ellas aparecen los términos del proyecto: "undocumented" y "undocumented aliens" tienen su mayor peso en la década de 1970, e "illegal aliens" en las de 1950, 1970 y 1980.

## Descripción del Problema

El proyecto mide cómo cambió el lenguaje de las publicaciones oficiales de la agencia de inmigración de EE. UU. entre 1892 y 1995. La fase 2 contó cinco términos y mostró cambios en su frecuencia. Esta fase pregunta algo más amplio: si el lenguaje de la agencia cambió lo suficiente para que el texto de una página permita saber en qué década se publicó, y cuáles son las palabras que marcan cada década.

Se plantea como un problema de clasificación supervisada:

- **Unidad:** cada página con texto del corpus limpio (25.423 páginas).
- **Variable objetivo:** la década de publicación, con 11 clases (1890 a 1990).
- **Objetivo del modelo:** clasificar con un F1 macro claramente superior al del modelo de referencia, y que sus coeficientes se puedan leer para describir el lenguaje de cada década.

Un modelo que acierta solo por el tipo de documento no respondería la pregunta del proyecto. Por eso la partición es por publicación y el modelo elegido es lineal: así se puede revisar qué palabras usa para decidir.

## Descripción del Modelo

**Datos y partición.** Se parte de `data/corpus_fase2.csv.gz`. El 20 % de los registros del catálogo se separa para prueba con `GroupShuffleSplit` (semilla 42), de modo que todas las páginas de una publicación quedan en el mismo conjunto: 21.696 páginas de entrenamiento y 3.727 de prueba.

**Extracción y selección de características** (`scripts/preprocessing/extraccion_caracteristicas.ipynb`). Se probaron cuatro técnicas, ajustadas solo con entrenamiento:

| Técnica | Configuración | Por qué |
|---|---|---|
| Bolsa de palabras | Palabras y bigramas, sin palabras vacías del inglés, en al menos 5 páginas y en no más del 70 %, 20.000 más frecuentes | Los términos del proyecto son bigramas (`illegal aliens`, `undocumented aliens`); el mínimo de 5 páginas quita buena parte del ruido de OCR |
| TF-IDF | Misma configuración, frecuencia logarítmica | Baja el peso de las palabras comunes a todas las décadas y evita que una palabra repetida en una tabla domine la página |
| Selección chi² | 2.000 palabras con mayor chi² respecto a la década | Reduce el vocabulario a una décima parte y deja una lista legible de palabras que cambian entre décadas |
| LSA | 100 componentes de la matriz TF-IDF con `TruncatedSVD` (25,6 % de la varianza) | Resume el vocabulario en temas y reduce la dimensión de 20.000 a 100 |

Las matrices y los vocabularios se guardan en `data/features` y se versionan con DVC (`data/features.dvc`).

En la selección chi², tres términos del proyecto quedan entre las 2.000 palabras elegidas: "illegal" (posición 1.015), "undocumented" (1.083) y "undocumented aliens" (1.426). "Illegal aliens" queda en la posición 2.061, justo por fuera.

**Modelo final** (`scripts/training/modelamiento.ipynb`). `LogisticRegression` de scikit-learn sobre TF-IDF, con `C = 10` y `max_iter = 1000`. Se comparó con un modelo de referencia, con Naive Bayes sobre chi² y con regresión logística sobre LSA (ver [baseline_models.md](baseline_models.md)). El hiperparámetro `C` se eligió entre 1 y 10 con validación cruzada de 3 pliegues agrupada por registro y F1 macro. El modelo final es el de mayor F1 macro en validación (0,647). Todos los modelos quedaron registrados en MLflow, en la base local `scripts/training/mlflow.db`.

## Evaluación del Modelo

Resultados en el conjunto de prueba (3.727 páginas):

| Década | Precisión | Exhaustividad | F1 | Páginas |
|---|---:|---:|---:|---:|
| 1890 | 0,92 | 0,34 | 0,50 | 134 |
| 1900 | 0,70 | 0,67 | 0,69 | 401 |
| 1910 | 0,59 | 0,72 | 0,65 | 242 |
| 1920 | 0,69 | 0,69 | 0,69 | 289 |
| 1930 | 0,42 | 0,49 | 0,45 | 140 |
| 1940 | 0,72 | 0,91 | 0,81 | 337 |
| 1950 | 0,89 | 0,82 | 0,85 | 326 |
| 1960 | 0,97 | 0,78 | 0,87 | 382 |
| 1970 | 0,48 | 0,83 | 0,60 | 118 |
| 1980 | 0,96 | 0,67 | 0,79 | 900 |
| 1990 | 0,66 | 0,98 | 0,79 | 458 |
| **Exactitud** | | | **0,75** | 3.727 |
| **Promedio macro** | 0,73 | 0,72 | 0,70 | 3.727 |

![Matriz de confusión del modelo final](figuras/matriz_confusion.png)

- **Errores entre décadas vecinas:** la gran mayoría de los errores caen en la década anterior o en la siguiente. Los más grandes son 233 páginas de 1980 clasificadas como 1990, 105 de 1900 como 1910, 88 de 1920 como 1930, 68 de 1960 como 1970 y 64 de 1890 como 1900. Esto es lo esperable si el lenguaje cambia de forma gradual.
- **Mejores décadas:** 1950 y 1960, con F1 de 0,85 y 0,87.
- **Peores décadas:** 1930, con F1 de 0,45 y páginas confundidas con 1920 y 1940, y 1890, con exhaustividad de 0,34. En 1890, 64 de las 134 páginas de prueba quedan en 1900, porque los informes de fin de siglo comparten formato con los siguientes.

**Palabras que caracterizan cada década.** Las 10 palabras con mayor coeficiente en cada década muestran sobre todo cambios administrativos y de contexto histórico:
- 1890: *treasury*, *superintendent*, *secretary treasury*, de la época en que la inmigración dependía del Departamento del Tesoro.
- 1940: *defense*, *justice*, *war*, *enemy*, del traslado del servicio al Departamento de Justicia y de la Segunda Guerra Mundial.
- 1950: *security*, *subversive*, *nationality act*.
- 1980: *fy*, *ended september*, *september*, por el cambio del año fiscal.
- 1990: *soviet union*, *irca*, *yearbook*.

También aparecen restos de OCR como *oo*, *tile* o *na na*.

![Coeficientes de los términos del proyecto por década](figuras/coeficientes_terminos.png)

**Coeficientes de los términos del proyecto.** Los coeficientes coinciden con lo encontrado en la fase 2:
- "undocumented" (2,3) y "undocumented aliens" (2,0) empujan con fuerza hacia la década de 1970, y en las demás décadas tienen coeficientes cercanos a cero o negativos.
- "illegal aliens" tiene coeficientes positivos en 1950 (1,1), 1970 (1,6) y 1980 (0,9) y negativos antes de 1950 (-1,4 en 1940).
- "illegal" sola pesa sobre todo en 1950 (1,9), 1970 (1,3) y 1990 (1,2).
- "unauthorized" no tiene un patrón claro (entre -0,6 y 0,4).

## Conclusiones y Recomendaciones

**Fortalezas**
- El texto de una página permite ubicarla en su década con un F1 macro de 0,699, muy por encima del modelo de referencia (0,015). El lenguaje de la agencia cambió de forma medible.
- El modelo es lineal y sus coeficientes se pueden leer: muestran qué palabras caracterizan cada década, incluidos los términos del proyecto.
- La partición por publicación evita que el modelo acierte por reconocer un mismo documento en entrenamiento y prueba.
- Todo es reproducible: las características están versionadas con DVC y los modelos registrados en MLflow.

**Limitaciones**
- **Tipo de documento.** Cada década tiene una mezcla distinta de colecciones (los anuarios estadísticos solo existen desde 1978 y los documentos de guerra se concentran en los cuarenta). Parte del desempeño puede venir del tipo de documento y del formato, como el cambio de año fiscal, y no solo del lenguaje sobre inmigración.
- **Ruido de OCR.** Palabras como *oo* o *na na* entran al vocabulario y pesan en algunas décadas.
- **Partición desigual.** La partición por publicación deja una mezcla de décadas distinta en entrenamiento y prueba; con 1980 tan grande en prueba, la exactitud depende mucho de esa década.
- **El modelo no responde solo.** Clasificar décadas no dice por sí mismo cuándo cambió el término dominante; eso lo responde la serie de frecuencias de la fase 2, y el modelo la complementa con el contexto.

**Recomendaciones**
- Repetir la evaluación dentro de una misma colección, por ejemplo los informes anuales de 1892 a 1986, para separar el efecto del lenguaje del efecto del tipo de documento.
- Filtrar del vocabulario las palabras de dos letras o menos y las que no aparecen en un diccionario de inglés, para reducir el ruido de OCR.
- Usar los coeficientes por década de los términos del proyecto en el tablero de la fase de despliegue, junto con la serie de frecuencias.

## Referencias

- scikit-learn: `LogisticRegression`, `TfidfVectorizer`, `GridSearchCV`, `GroupKFold`, `GroupShuffleSplit`, `classification_report` y `confusion_matrix`. https://scikit-learn.org/stable/
- MLflow: https://mlflow.org/docs/latest/
- DVC: https://dvc.org/doc
- Talleres guiados del curso: extracción de características, optimización de hiperparámetros, DVC y MLflow.
