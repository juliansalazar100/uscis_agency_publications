# Reporte del Modelo Baseline

Este documento compara los modelos entrenados en `scripts/training/modelamiento.ipynb` con un modelo de referencia básico. Las cifras salen de las salidas de ese notebook y de `scripts/preprocessing/extraccion_caracteristicas.ipynb`.

## Descripción del modelo

El problema es clasificar la década de publicación de cada página del corpus a partir de su texto. Si el lenguaje de la agencia cambió con el tiempo, el texto de una página debería bastar para ubicarla en su década.

El modelo de referencia es un `DummyClassifier` de scikit-learn con la estrategia `most_frequent`: no mira el texto y siempre predice la década con más páginas en entrenamiento, que es 1940. Es el punto de partida que cualquier modelo útil tiene que superar.

Frente a él se entrenaron tres modelos:

| Modelo | Características | Hiperparámetros explorados |
|---|---|---|
| Naive Bayes multinomial | 2.000 palabras seleccionadas con chi² sobre la bolsa de palabras | `alpha`: 0,01, 0,1 y 1 |
| Regresión logística | TF-IDF de 20.000 palabras y bigramas | `C`: 1 y 10 |
| Regresión logística | LSA: 100 componentes de la matriz TF-IDF | `C`: 0,1, 1 y 10 |

## Variables de entrada

Las variables de entrada son representaciones numéricas del texto limpio de cada página (`data/corpus_fase2.csv.gz`), calculadas en `scripts/preprocessing/extraccion_caracteristicas.ipynb` y versionadas con DVC en `data/features`:

- **Bolsa de palabras:** conteo de palabras y bigramas, sin palabras vacías del inglés, presentes en al menos 5 páginas y en no más del 70 % de ellas. Se conservan las 20.000 más frecuentes.
- **TF-IDF:** la misma configuración con ponderación TF-IDF y frecuencia logarítmica.
- **Selección chi²:** las 2.000 palabras de la bolsa con mayor estadístico chi² respecto a la década.
- **LSA:** 100 componentes de la matriz TF-IDF obtenidos con `TruncatedSVD`, que explican el 25,6 % de la varianza.

Todas se ajustan solo con las páginas de entrenamiento.

## Variable objetivo

`decada`: década de publicación de la página (1890, 1900, ..., 1990), con 11 clases. El 20 % de los registros del catálogo se separó para prueba con `GroupShuffleSplit`, de modo que todas las páginas de una publicación quedan del mismo lado. Así quedan 21.696 páginas de entrenamiento y 3.727 de prueba:

| Década | Entrenamiento | Prueba |
|---|---:|---:|
| 1890 | 192 | 134 |
| 1900 | 949 | 401 |
| 1910 | 3.062 | 242 |
| 1920 | 3.180 | 289 |
| 1930 | 2.130 | 140 |
| 1940 | 6.866 | 337 |
| 1950 | 1.062 | 326 |
| 1960 | 834 | 382 |
| 1970 | 1.361 | 118 |
| 1980 | 1.174 | 900 |
| 1990 | 886 | 458 |

Como la partición es por publicación y no por página, la distribución de décadas es distinta en los dos conjuntos. Por ejemplo, la década de 1940 es la más grande en entrenamiento, y la de 1980 lo es en prueba.

## Evaluación del modelo

### Métricas de evaluación

- **F1 macro:** promedio del F1 de las 11 décadas, con el mismo peso para cada una. Es la métrica principal porque las décadas tienen tamaños muy distintos y la exactitud premiaría acertar solo en las más grandes.
- **Exactitud:** proporción de páginas clasificadas en su década correcta.

Los hiperparámetros se eligieron con validación cruzada de 3 pliegues agrupada por registro (`GroupKFold`) sobre el conjunto de entrenamiento. El conjunto de prueba solo se usó para la evaluación final. Cada modelo quedó registrado en MLflow con sus hiperparámetros, sus métricas y el modelo entrenado.

### Resultados de evaluación

| Modelo | Mejores hiperparámetros | F1 macro (validación) | Exactitud (prueba) | F1 macro (prueba) |
|---|---|---:|---:|---:|
| Referencia (clase más frecuente) | `strategy`: most_frequent | 0,018 | 0,090 | 0,015 |
| Naive Bayes con chi² | `alpha`: 0,01 | 0,501 | 0,567 | 0,537 |
| Regresión logística con TF-IDF | `C`: 10 | 0,647 | 0,746 | 0,699 |
| Regresión logística con LSA | `C`: 10 | 0,453 | 0,568 | 0,510 |

![F1 macro en prueba por modelo](figuras/f1_modelos.png)

## Análisis de los resultados

- **El modelo de referencia no sirve:** acierta en el 9 % de las páginas de prueba (las de 1940) y tiene un F1 macro de 0,015. Confirma que el problema no se resuelve con la distribución de clases.
- **Los tres modelos entrenados lo superan con amplitud.** El mejor, la regresión logística con TF-IDF, clasifica bien el 74,6 % de las páginas de prueba, con un F1 macro de 0,699.
- **Naive Bayes con chi²** es mucho más simple: usa 2.000 palabras en lugar de 20.000 y alcanza un F1 macro de 0,537. La selección por chi² conserva buena parte de la información, pero pierde las palabras menos frecuentes que distinguen algunas décadas.
- **La regresión logística con LSA** queda por debajo de Naive Bayes. Los 100 componentes explican solo el 25,6 % de la varianza de TF-IDF y mezclan temas que comparten varias décadas.
- **El orden se mantiene en validación y en prueba.** Los valores de prueba son más altos que los de validación. Una razón probable es que la mezcla de décadas en prueba es distinta: por ejemplo, tiene muchas páginas de 1980, que el modelo clasifica bien.

## Conclusiones

El texto de una página tiene información suficiente para ubicarla en su década, muy por encima del modelo de referencia. La representación TF-IDF con bigramas y un clasificador lineal es la que mejor aprovecha esa información, y se eligió como modelo final (ver [model_report.md](model_report.md)). Las áreas de mejora son reducir el ruido del OCR en el vocabulario y probar partición por colección para medir cuánto del desempeño viene del tipo de documento y no del lenguaje.

## Referencias

- scikit-learn: `DummyClassifier`, `MultinomialNB`, `LogisticRegression`, `CountVectorizer`, `TfidfVectorizer`, `SelectKBest`, `TruncatedSVD`, `GridSearchCV`, `GroupKFold` y `GroupShuffleSplit`. https://scikit-learn.org/stable/
- Talleres guiados del curso: extracción de características, optimización de hiperparámetros, DVC y MLflow.
- MLflow: https://mlflow.org/docs/latest/
- DVC: https://dvc.org/doc
