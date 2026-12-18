# Despliegue de modelos

El modelo final de la fase 3 se despliega como un API REST con dos servicios: recibe el texto de una o varias páginas y devuelve la década de publicación de cada una, y recibe cualquier término y devuelve su frecuencia por cada 100.000 palabras en cada año del corpus, como las series de la fase 2. Todo el proceso está en `scripts/deployment/despliegue.ipynb`, que entrena el modelo, lo registra en MLflow, escribe los archivos del API y lo prueba.

## Infraestructura

- **Nombre del modelo:** `decada_publicacion`. Es un `Pipeline` de scikit-learn con dos pasos: `TfidfVectorizer` (palabras y bigramas, 20.000 términos, frecuencia logarítmica) y `LogisticRegression` con `C = 10`, los mismos parámetros del modelo final de la fase 3. En la fase 3 el vectorizador y el clasificador se guardaron por separado y el clasificador recibía matrices; al unirlos en un `Pipeline` el API puede recibir texto. Se reentrena con las mismas 21.696 páginas de entrenamiento y en las 3.727 de prueba obtiene una exactitud de 0,746 y un F1 macro de 0,700 (0,699 en la fase 3; la diferencia es de una página bien clasificada). Queda registrado en MLflow como modelo `decada_publicacion` (cada corrida del notebook registra una versión nueva con los mismos parámetros), en la base `scripts/training/mlflow.db`, y guardado con `joblib` en `scripts/deployment/model.joblib` (1,9 MB).
- **Plataforma de despliegue:** un contenedor de Docker con el API en FastAPI servida por uvicorn. La imagen corre en cualquier máquina con Docker, por ejemplo el servidor del curso, y está publicada en Railway, que construye la imagen a partir del `Dockerfile` del repositorio: https://uscisagencypublications-production.up.railway.app (documentación interactiva en https://uscisagencypublications-production.up.railway.app/docs).
- **Requisitos técnicos:**
  - Python 3.11, la versión con la que se entrenó el modelo. La imagen parte de `python:3.11-slim`.
  - `scikit-learn==1.9.1`, `joblib==1.5.3` y `pandas==2.3.3`, fijadas en `requirements.txt` porque un archivo de `joblib` solo se carga con la misma versión de scikit-learn que lo creó.
  - `fastapi` y `uvicorn` para el API.
  - Docker para construir y correr la imagen.
  - Hardware: el modelo pesa 1,9 MB y el corpus del API 11,2 MB; todo corre en CPU, sin GPU. El contenedor usa unos 165 MB de memoria, así que cabe en el plan gratuito de Railway (0,5 GB por servicio).
- **Requisitos de seguridad:**
  - El API no tiene autenticación: el modelo y los datos de entrenamiento son publicaciones de dominio público del gobierno de EE. UU. y el API no recibe ni guarda datos personales.
  - El API no guarda los textos ni los términos que recibe; solo los limpia y devuelve la década o la serie de frecuencias.
  - En Railway el tráfico va cifrado con HTTPS.
  - Los tokens de GitHub y de Railway no se guardan en el repositorio (`.gitignore` excluye `*.env`, `env_vars*` y `credentials*`).
- **Diagrama de arquitectura:**

```mermaid
flowchart LR
    A[corpus_fase2.csv.gz<br>particion.csv] --> B[despliegue.ipynb<br>entrena el Pipeline]
    B --> C[(MLflow<br>decada_publicacion v1)]
    B --> D[model.joblib]
    A --> H[corpus_api.csv.gz]
    D --> E[Imagen de Docker<br>python:3.11-slim<br>main.py + model.joblib<br>+ corpus_api.csv.gz]
    H --> E
    E --> F[Contenedor<br>uvicorn + FastAPI<br>puerto 8000]
    G[Cliente<br>requests, curl] -- POST /decada: textos<br>GET /frecuencia: término --> F
    F -- décadas o serie por año --> G
```

En `/decada` el cliente envía una lista de textos; el API los limpia con las mismas reglas de la fase 2, el `Pipeline` los convierte en vectores TF-IDF y la regresión logística devuelve la década de cada uno. En `/frecuencia` el cliente envía un término; el API lo limpia igual, cuenta cuántas veces aparece como palabra o frase completa en cada página del corpus, suma por año y divide por el número de palabras de ese año.

## Código de despliegue

- **Archivo principal:** `scripts/deployment/main.py`. Carga `model.joblib` y `corpus_api.csv.gz` y define dos endpoints:
  - `POST /decada`: recibe `{"textos": [...]}` y devuelve `{"decadas": [...]}`. Antes de predecir aplica la limpieza de la fase 2 (minúsculas, unión de palabras partidas con guion, eliminación de números y signos y de espacios duplicados), porque el modelo se entrenó con texto limpio.
  - `GET /frecuencia?termino=...`: devuelve `{"anios": [...], "frecuencias": [...]}`, con la frecuencia del término por cada 100.000 palabras en cada uno de los 104 años del corpus. El término se busca como palabra completa, así que el singular y el plural se consultan por separado (`alien` no cuenta `aliens`).
- **Rutas de acceso a los archivos:**
  - `scripts/deployment/despliegue.ipynb`: entrena y registra el modelo, escribe `main.py`, `requirements.txt` y `Dockerfile`, prueba el API con uvicorn y después construye la imagen de Docker y prueba el contenedor.
  - `scripts/deployment/main.py`: código del API.
  - `scripts/deployment/model.joblib`: modelo entrenado.
  - `scripts/deployment/corpus_api.csv.gz`: año, texto limpio y número de palabras de cada página del corpus de la fase 2, para el endpoint de frecuencias.
  - `scripts/deployment/requirements.txt`: dependencias del API.
  - `scripts/deployment/Dockerfile`: imagen de Docker.
  - Entradas del notebook: `data/corpus_fase2.csv.gz` (texto limpio), `data/features/particion.csv` (partición de la fase 3) y `data/corpus_fase1.csv.gz` (texto sin limpiar, para el ejemplo).
- **Variables de entorno:**
  - `PORT`: puerto en el que escucha el API dentro del contenedor. Railway la asigna; si no existe, el API usa el 8000.

## Documentación del despliegue

- **Instrucciones de instalación:**
  1. Clonar el repositorio y traer `data/features` (incluye `data/features/particion.csv`) con `dvc pull`, desde el remoto de DVC en Google Drive; hace falta permiso en la carpeta. Sin ese permiso, se corre `scripts/preprocessing/extraccion_caracteristicas.ipynb`, que crea esos archivos. `data/corpus_fase2.csv.gz` sí está en el repositorio.
  2. Desde `scripts/deployment`, ejecutar `despliegue.ipynb`. El notebook instala `fastapi` y `uvicorn`, entrena el modelo y escribe `model.joblib`, `main.py`, `requirements.txt` y `Dockerfile`.
  3. Construir la imagen en una máquina con Docker (en Windows, Docker Desktop con WSL 2). El notebook lo hace en su sección 7; desde una terminal:

     ```bash
     cd scripts/deployment
     docker build -t decada_api .
     docker images
     ```

- **Instrucciones de configuración:**
  - En local, el contenedor se crea y se inicia publicando el puerto 8000:

    ```bash
    docker run -d -p 8000:8000 --name decada_api decada_api
    docker ps
    docker logs decada_api
    ```

  - En Railway: crear un proyecto desde el repositorio de GitHub (dándole a la aplicación de Railway en GitHub acceso solo a este repositorio) y en la configuración del servicio poner `/scripts/deployment` como carpeta raíz (*Root Directory*). Railway encuentra el `Dockerfile`, construye la imagen y asigna `PORT` (8080). Después, en *Networking*, generar el dominio público del servicio con el puerto 8080. Cada push a `main` vuelve a construir y desplegar el servicio.
- **Instrucciones de uso:** se envía un `POST` a `/decada` con una lista de textos. Con `requests`:

  ```python
  import requests
  r = requests.post("http://localhost:8000/decada", json={"textos": ["texto de una página", "texto de otra página"]})
  print(r.json())  # {"decadas": [..., ...]}
  ```

  o con `curl`:

  ```bash
  curl -X POST http://localhost:8000/decada -H "Content-Type: application/json" -d '{"textos": ["texto de una página"]}'
  ```

  Para la serie de un término se envía un `GET` a `/frecuencia`:

  ```python
  r = requests.get("http://localhost:8000/frecuencia", params={"termino": "illegal aliens"})
  print(r.json())  # {"anios": [1892, ...], "frecuencias": [0.0, ...]}
  ```

  En Railway se cambia `http://localhost:8000` por `https://uscisagencypublications-production.up.railway.app`; por ejemplo, https://uscisagencypublications-production.up.railway.app/frecuencia?termino=undocumented%20aliens. FastAPI genera la documentación interactiva del API en `/docs`, donde se pueden probar los dos endpoints desde el navegador.

  En la prueba del notebook se enviaron las 3.727 páginas de prueba, primero al API corriendo con uvicorn y después al contenedor de Docker: en los dos casos las décadas que devolvió el API son las mismas que da el modelo, y el F1 macro es 0,700. Para el endpoint de frecuencias se pidió `illegals`, el único término de la fase 2 que se buscó como una palabra exacta, y la serie es igual a la de `data/frecuencias_anio_fase2.csv` en los dos casos. Una página de 1951 enviada sin limpiar quedó clasificada en 1940, la década vecina, igual que su versión limpia; es el tipo de error más frecuente del modelo (ver [model_report.md](../modeling/model_report.md)).
- **Instrucciones de mantenimiento:**
  - **Reentrenar:** si cambian el corpus o las características, se corre de nuevo `despliegue.ipynb`. MLflow registra una versión nueva de `decada_publicacion` y se sobrescribe `model.joblib`; después se reconstruye la imagen (`docker build`) o se hace commit y push para que Railway la reconstruya.
  - **Versiones:** al actualizar scikit-learn hay que reentrenar y volver a guardar el modelo, porque `requirements.txt` toma las versiones del entorno donde se entrenó.
  - **Monitoreo:** `docker logs decada_api` (o los registros del servicio en Railway) muestra cada petición y su código de respuesta. Las versiones del modelo y sus métricas se consultan con `mlflow ui --backend-store-uri sqlite:///mlflow.db` desde `scripts/training`.
  - **Detener y borrar el contenedor:** `docker stop decada_api` y `docker rm decada_api`.
  - **Alcance:** el modelo se entrenó con publicaciones de 1892 a 1995. Un texto de otra época u otra fuente siempre recibe una de esas 11 décadas, y sus predicciones no son confiables porque el modelo aprendió el estilo de las publicaciones de la agencia. Las frecuencias solo cubren el corpus de USCIS: que un término aparezca poco puede significar que la agencia no trataba ese tema en estos documentos, no que no existiera.
