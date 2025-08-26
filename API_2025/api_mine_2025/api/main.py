# Creación de Archivo Principal de la API
import fastapi
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import re

# Crear la instancia de FastAPI
app = FastAPI()

# Cargar los datos
df = pd.read_csv('datos/goleadores.csv')


def normalizar_texto(texto: str) -> str:
    """Normaliza texto eliminando tildes, ñ, espacios y caracteres especiales."""
    texto = texto.lower()
    texto = (
        texto.replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
        .replace("ñ", "n")
    )
    texto = texto.replace(" ", "")
    texto = re.sub(r'[^a-zA-Z]', '', texto)
    return texto


def jugadores_info(nombre: str):
    """Devuelve la información de un jugador filtrado por nombre."""
    df_copy = df.copy()
    df_copy['Player'] = (
        df_copy['Player']
        .str.lower()
        .str.replace("á", "a")
        .str.replace("é", "e")
        .str.replace("í", "i")
        .str.replace("ó", "o")
        .str.replace("ú", "u")
        .str.replace("ñ", "n")
        .str.replace(" ", "")
        .str.replace(r'[^a-zA-Z]', '', regex=True)
    )

    nombre = normalizar_texto(nombre)
    df_player = df_copy[df_copy['Player'].str.contains(nombre, case=False, regex=True)]

    if df_player.empty:
        return {"error": "Player not found"}

    df_player = df.loc[df_player.index]

    return df_player.to_dict(orient='records')


# Modelo de Pydantic (por si deseas POST en el futuro)
class Player(BaseModel):
    name: str
    team: str
    country: str
    team_nationality: str
    goals: int
    penalty_goals: int


@app.get("/")
def read_root():
    return {"message": "API de goleadores activa"}


# País con más goles
@app.get("/players/country/top")
def country_goals():
    df_goals = df.groupby("Country")["Goals"].sum().reset_index()
    df_goals = df_goals.sort_values(by="Goals", ascending=False).head(1)
    return df_goals.to_dict(orient="records")


# Todos los goles por país
@app.get("/players/goals/country")
def goals_country():
    df_goals = df.groupby("Country")["Goals"].sum().reset_index()
    df_goals = df_goals.sort_values(by="Goals", ascending=False)
    return df_goals.to_dict(orient="records")


# Información completa de un jugador
@app.get("/players/{player_name}")
def infofull_player(player_name: str):
    return jugadores_info(player_name)


# Top goles de jugadores
@app.get("/players/top/{n}")
def top_players(n: int):
    df_top = df.sort_values(by="Goals", ascending=False).head(n)
    return df_top.to_dict(orient="records")


# Goles por equipo
@app.get("/players/goals/team")
def goals_team():
    df_goals = df.groupby("Team")["Goals"].sum().reset_index()
    df_goals = df_goals.sort_values(by="Goals", ascending=False)
    return df_goals.to_dict(orient="records")
