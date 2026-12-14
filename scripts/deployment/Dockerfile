# Partimos de una imagen de Linux (Debian) con Python 3.11
FROM python:3.11-slim

# Definimos la carpeta de trabajo dentro del contenedor
WORKDIR /app

# Instalamos las dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el API, el modelo y el corpus
COPY main.py model.joblib corpus_api.csv.gz ./

# Iniciamos el API al iniciar el contenedor
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
