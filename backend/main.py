import pandas as pd
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware


DAYS = ["Montag", "Dienstag", "Mittwoch", "Donnerstag",
        "Freitag", "Samstag", "Sonntag"]


# ---------------------------------------------------------------------------
# Daten laden und vorbereiten (einmal beim Start)
# ---------------------------------------------------------------------------
df = pd.read_csv("data/Gesamtdatensatz.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

local = df["timestamp"].dt.tz_convert("Europe/Zurich")
df["stunde"] = local.dt.hour
df["wochentag"] = local.dt.dayofweek.map(dict(enumerate(DAYS)))

ALLE_TAGE = set(DAYS)
ALLE_ZONEN = {int(z) for z in df["location_id"].unique()}

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/fragestellung")
def fragestellung(days: list[str] = Query(default=[]), zones: list[int] = Query(default=[]),):
    d = df

    if days:
        d = d[d["wochentag"].isin(days)]
    if zones:
        d = d[d["location_id"].isin(zones)]

    return (d.groupby(["year", "stunde"], as_index=False)["pedestrians_count"]
              .mean()
              .round(1)
              .to_dict(orient="records"))



@app.get("/api/alter")
def alter():
    
    return 


@app.get("/api/gehrichtung")
def gehrichtung():
    
    return 


@app.get("/api/wetter")
def wetter():
    
    return 
