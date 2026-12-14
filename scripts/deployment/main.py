import re
from typing import List

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

# Limpieza de la fase 2
guion = re.compile(r"(?<=[a-z])-\s*\n\s*(?=[a-z])")
pat = re.compile(r"[^a-z ]")
spaces = re.compile(r"\s+")

def preprocess(text):
    # Quitamos grafía
    lower_text = text.lower()
    # Unimos las palabras partidas con guion al final de la línea
    joined_text = re.sub(guion, "", lower_text)
    # Eliminamos números y caracteres especiales
    clean_text = re.sub(pat, " ", joined_text)
    # Eliminamos espacios duplicados
    spaces_text = re.sub(spaces, " ", clean_text)
    return spaces_text.strip()

class ApiInput(BaseModel):
    textos: List[str]

class ApiOutput(BaseModel):
    decadas: List[int]

class ApiFrecuencia(BaseModel):
    anios: List[int]
    frecuencias: List[float]

app = FastAPI()
model = joblib.load("model.joblib")
corpus = pd.read_csv("corpus_api.csv.gz")
palabras_anio = corpus.groupby("anio")["palabras"].sum()

@app.post("/decada")
async def predecir_decada(data: ApiInput) -> ApiOutput:
    predictions = model.predict([preprocess(texto) for texto in data.textos]).tolist()
    return ApiOutput(decadas=predictions)

@app.get("/frecuencia")
async def frecuencia_termino(termino: str) -> ApiFrecuencia:
    # Contamos el término en cada página y sumamos por año
    menciones = corpus["texto"].str.count(rf"\b{preprocess(termino)}\b").groupby(corpus["anio"]).sum()
    frecuencias = menciones.div(palabras_anio).mul(100000)
    return ApiFrecuencia(anios=frecuencias.index.tolist(), frecuencias=frecuencias.tolist())
