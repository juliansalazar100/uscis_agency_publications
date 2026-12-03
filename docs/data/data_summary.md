# Reporte de Datos

Este documento resume el análisis exploratorio de `scripts/eda/analisis_exploratorio.ipynb`. Las cifras salen de las salidas de ese notebook.

## Resumen general de los datos

El corpus de la fase 1 (`data/corpus_fase1.csv.gz`) tiene 26.865 filas, una por página de cada PDF, y 11 columnas. Seis son numéricas (`id_registro`, `anio`, `parte`, `pagina`, `palabras` y el índice de fila) y las demás son de texto: la colección, el título, la editorial, la dirección y el nombre del PDF y el texto de la página. La unidad de análisis es la página, y para las frecuencias se agrega por año de publicación y por colección.

Después de la limpieza quedan 25.423 páginas con 6.683.861 palabras, de 189 registros, 238 archivos y 104 años distintos entre 1892 y 1995.

| Colección | Registros | Archivos | Páginas | Palabras | Palabras por página | Años |
|---|---:|---:|---:|---:|---:|---|
| Statistical Yearbook, 1978-1995 | 18 | 18 | 3.540 | 751.472 | 212,3 | 1978-1995 |
| Annual reports, 1892-1986 | 92 | 92 | 14.612 | 4.236.607 | 289,9 | 1892-1986 |
| Annual reports of Commissioner of Naturalization, 1913-1932 | 20 | 20 | 1.046 | 350.969 | 335,5 | 1913-1932 |
| INS 1934 Lecture series | 31 | 32 | 338 | 130.985 | 387,5 | 1934-1935 |
| INS 1943 Lecture series | 20 | 25 | 591 | 193.502 | 327,4 | 1943 |
| World War II INS Documents | 8 | 51 | 5.296 | 1.020.326 | 192,7 | 1940-1946 |

Los *Annual reports* son la mayor parte del corpus. Los anuarios estadísticos solo existen desde 1978 y los informes anuales llegan hasta 1986, así que la serie cambia de tipo de documento en esos años.

## Resumen de calidad de los datos

**Valores faltantes.** La única columna con valores faltantes es `texto`: 1.072 páginas no tienen capa de texto en el PDF. Por colección son 12 en los anuarios estadísticos (0,3 %), 190 en los informes anuales (1,3 %), 16 en los informes del comisionado de naturalización (1,5 %), ninguna en las dos series de conferencias y 854 en los documentos de la Segunda Guerra Mundial (13,5 %). Esas páginas se eliminan, porque el marco del proyecto no incluye OCR nuevo en esta etapa. Por eso los documentos de la Segunda Guerra Mundial quedan menos representados que el resto.

**Texto repetido y ruido.** Se eliminaron 187 portadas agregadas por la biblioteca y el encabezado de 6.759 páginas. Al quitar números y signos, el conteo de palabras baja de 12.848.636 a 6.683.861: casi la mitad de lo que se contaba como palabras eran cifras de tablas. Otras 183 páginas quedaron sin palabras (tablas solo con números) y también se eliminaron.

**Errores de OCR.** El texto conserva errores de reconocimiento. En la página de ejemplo del notebook aparecen *nonirritnigrant* por *nonimmigrant*, *inrnigrant* por *immigrant* y *tine* por *time*. Estos errores pueden hacer que se pierdan menciones, y algunas coincidencias pueden no ser el término buscado. Por eso se sacó una muestra de 200 menciones para revisar a mano (`data/muestra_revision_fase2.csv`). El criterio de éxito del proyecto es que al menos el 95 % sean correctas.

**Duplicados.** No hay filas repetidas: cada fila es una combinación única de archivo y página.

## Variable objetivo

No es un problema supervisado. La variable que se estudia es la **frecuencia de cada término por 100.000 palabras**, por año de publicación y por colección. Se encontraron 480 menciones:

| Término | Menciones | Páginas con mención | Primer año | Último año |
|---|---:|---:|---:|---:|
| ilegales | 4 | 3 | 1974 | 1975 |
| extranjeros ilegales | 263 | 167 | 1951 | 1995 |
| inmigrantes ilegales | 40 | 15 | 1924 | 1995 |
| indocumentados | 159 | 59 | 1976 | 1995 |
| no autorizados | 14 | 14 | 1986 | 1995 |

![Frecuencia de cada término por año](figuras/frecuencia_anio.png)

Frecuencia por 100.000 palabras en los años con alguna mención:

| Año | ilegales | extranjeros ilegales | inmigrantes ilegales | indocumentados | no autorizados |
|---|---:|---:|---:|---:|---:|
| 1924 | 0 | 0 | 0,49 | 0 | 0 |
| 1951 | 0 | 5,08 | 0 | 0 | 0 |
| 1952 | 0 | 10,17 | 0 | 0 | 0 |
| 1953 | 0 | 26,77 | 0 | 0 | 0 |
| 1954 | 0 | 28,56 | 0 | 0 | 0 |
| 1955 | 0 | 30,81 | 0 | 0 | 0 |
| 1956 | 0 | 4,89 | 0 | 0 | 0 |
| 1962 | 0 | 3,89 | 0 | 0 | 0 |
| 1963 | 0 | 3,53 | 0 | 0 | 0 |
| 1965 | 0 | 3,06 | 0 | 0 | 0 |
| 1966 | 0 | 2,87 | 0 | 0 | 0 |
| 1967 | 0 | 15,75 | 0 | 0 | 0 |
| 1968 | 0 | 2,45 | 0 | 0 | 0 |
| 1970 | 0 | 14,07 | 0 | 0 | 0 |
| 1971 | 0 | 8,49 | 0 | 0 | 0 |
| 1972 | 0 | 17,00 | 0 | 0 | 0 |
| 1973 | 0 | 35,57 | 0 | 0 | 0 |
| 1974 | 2,50 | 62,41 | 0 | 0 | 0 |
| 1975 | 7,45 | 39,73 | 0 | 0 | 0 |
| 1976 | 0 | 3,42 | 0 | 41,04 | 0 |
| 1977 | 0 | 0 | 0 | 43,57 | 0 |
| 1978 | 0 | 2,13 | 0 | 36,18 | 0 |
| 1979 | 0 | 3,15 | 0 | 34,64 | 0 |
| 1980 | 0 | 15,48 | 0 | 12,90 | 0 |
| 1981 | 0 | 29,38 | 0 | 8,01 | 0 |
| 1982 | 0 | 58,90 | 0 | 0 | 0 |
| 1983 | 0 | 6,23 | 0 | 0 | 0 |
| 1984 | 0 | 5,72 | 0 | 0 | 0 |
| 1985 | 0 | 6,18 | 0 | 0 | 0 |
| 1986 | 0 | 66,75 | 1,96 | 0 | 1,96 |
| 1987 | 0 | 16,51 | 2,36 | 9,43 | 0 |
| 1988 | 0 | 14,60 | 0 | 4,87 | 0 |
| 1989 | 0 | 16,42 | 0 | 4,69 | 2,35 |
| 1990 | 0 | 12,98 | 0 | 9,73 | 3,24 |
| 1991 | 0 | 14,06 | 0 | 5,27 | 3,51 |
| 1992 | 0 | 13,55 | 0 | 5,08 | 3,39 |
| 1993 | 0 | 9,96 | 29,88 | 4,98 | 3,32 |
| 1994 | 0 | 8,40 | 26,88 | 5,04 | 3,36 |
| 1995 | 0 | 9,41 | 4,71 | 84,73 | 3,14 |

## Variables individuales

**Palabras por página.** La media es 262,9 palabras, con desviación estándar de 204,1. La mediana es 182, el primer cuartil 108, el tercero 409 y el máximo 1.438. La distribución tiene cola a la derecha: muchas páginas son tablas o páginas cortas y unas pocas tienen texto corrido denso.

![Palabras por página](figuras/palabras_por_pagina.png)

**Año de publicación.** Hay 104 años con publicaciones. Un año tiene en promedio 64.268 palabras (mediana de 41.950), con un mínimo de 8.478 y un máximo de 699.281. El máximo corresponde a 1940, por los documentos de la Segunda Guerra Mundial. Como el tamaño del corpus cambia tanto entre años, las menciones se comparan como frecuencia por 100.000 palabras y no como conteos.

![Palabras por año de publicación](figuras/palabras_por_anio.png)

**Palabras más frecuentes.** Sin las palabras vacías del inglés, las más frecuentes son *year*, *states*, *united*, *aliens*, *total*, *years* e *immigration*. Esto muestra que el corpus es sobre todo administrativo y estadístico. *Aliens* y *alien* están entre las más frecuentes, lo que indica que "extranjero" es la palabra general del lenguaje de la agencia y "ilegal" es un calificativo que se le agrega solo en algunos periodos.

![Palabras más frecuentes](figuras/palabras_frecuentes.png)

**Colección.** Las seis colecciones son muy distintas en tamaño y tipo de texto (ver la tabla del resumen general). Las conferencias tienen más palabras por página (387,5 y 327,4) porque son texto corrido. Los anuarios estadísticos y los documentos de la guerra tienen menos (212,3 y 192,7) porque tienen más tablas y formularios.

## Ranking de variables

No hay un modelo predictivo en esta fase, así que en lugar de importancia de variables se ordenan los términos por su peso en el corpus. Por número de menciones, el orden es: extranjeros ilegales (263), indocumentados (159), inmigrantes ilegales (40), no autorizados (14) e ilegales (4). "Extranjeros ilegales" es el término más extendido: aparece en 167 páginas y en casi todos los años con alguna mención desde 1951. "Indocumentados" e "inmigrantes ilegales" están más concentrados: 159 menciones en 59 páginas y 40 menciones en 15 páginas, respectivamente.

## Relación entre variables explicativas y variable objetivo

**Año.** Ninguno de los cinco términos aparece en las publicaciones anteriores a 1951, salvo una mención aislada de "inmigrantes ilegales" en 1924. Desde 1951 "extranjeros ilegales" es el término dominante, con picos en 1953-1955, 1973-1975, 1982 y 1986 (66,75 por 100.000 palabras). Entre 1976 y 1979 "indocumentados" pasa a ser el término principal (entre 34,64 y 43,57) y "extranjeros ilegales" casi desaparece. Después de 1981 "extranjeros ilegales" vuelve a dominar. Desde 1987 los dos conviven, junto con "no autorizados", que aparece en 1986 y se mantiene estable alrededor de 3 por 100.000 palabras entre 1989 y 1995. "Inmigrantes ilegales" tiene un pico en 1993 y 1994 (29,88 y 26,88), y "indocumentados" alcanza su máximo en 1995 (84,73). "Ilegales" como sustantivo solo aparece en 1974 y 1975.

**Colección.** Todas las menciones están en dos colecciones. Los anuarios estadísticos tienen las frecuencias más altas (9,98 para extranjeros ilegales, 10,65 para indocumentados y 5,19 para inmigrantes ilegales). Los informes anuales tienen frecuencias menores (4,44 y 1,86 en los dos términos principales), porque cubren muchos años en los que ningún término aparece. Los informes del comisionado de naturalización, las dos series de conferencias y los documentos de la Segunda Guerra Mundial no tienen ninguna mención.

![Frecuencia por colección](figuras/frecuencia_coleccion.png)

**Conclusiones clave.**

1. El lenguaje de la agencia sí cambió con el tiempo: "extranjeros ilegales" aparece en los años cincuenta, "indocumentados" en 1976 y "no autorizados" en 1986. Antes de 1951 la agencia prácticamente no usaba ninguno de los cinco términos.
2. Hay un periodo claro (1976-1979) en el que "indocumentados" reemplaza a "extranjeros ilegales" en los textos de la agencia, seguido de un regreso al término anterior.
3. La serie mezcla tipos de documento: los informes anuales terminan en 1986 y los anuarios estadísticos empiezan en 1978. Los cambios cerca de esos años deben revisarse dentro de cada colección en la fase de modelamiento.
4. Algunos picos se apoyan en pocas páginas. En la fase de modelamiento conviene medir también el número de páginas con mención por año, para que una sola página larga no defina el término dominante de un año.
5. Falta la revisión manual de la muestra de 200 menciones para confirmar que los conteos no son ruido del OCR, según el criterio de éxito del proyecto.
