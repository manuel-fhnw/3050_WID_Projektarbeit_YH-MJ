import altair as alt
import pandas as pd
from fastapi import FastAPI, Query, Response
from fastapi.middleware.cors import CORSMiddleware



DAYS = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]

LOCATION_NAMES = {331: "Nord", 329: "Mitte", 330: "Süd", 670: "Lintheschergasse",}

YEAR_DOMAIN = [2021, 2022, 2023, 2024, 2025]
YEAR_COLORS = ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00"]

WEATHER_DOMAIN = ["Klar", "leicht Bewölkt", "Bewölkt", "Regen", "Nebel", "Schnee"]
WEATHER_COLORS = ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00", "#ffe600"]

# ---------------------------------------------------------------------------
# Daten laden und vorbereiten (einmal beim Start)
# ---------------------------------------------------------------------------
df = pd.read_csv("data/Gesamtdatensatz.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

local = df["timestamp"].dt.tz_convert("Europe/Zurich")
df["year"] = local.dt.year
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
    allow_methods=["GET"],
)

@app.get("/api/spec/fragestellung")
def spec_fragestellung():
    brush = alt.selection_interval(name="stundenbereich", encodings=["x"],)
    klick = alt.selection_point(name="jahr", fields=["year"], bind="legend", on="click", clear="dblclick", resolve="union",)

    basis = alt.Chart(alt.NamedData(name="passanten"))

    punkte = (
        basis.mark_point(cursor="pointer")
        .encode(
            opacity=alt.condition(brush & klick, alt.value(1), alt.value(0.15)),
            x=alt.X("stunde:Q", title="Uhrzeit"),
            y=alt.Y("avg_all:Q", title="Ø Passanten pro Stunde"),
            color=alt.Color("year:O", title="Jahr", scale=alt.Scale(domain=YEAR_DOMAIN, range=YEAR_COLORS),legend=alt.Legend(orient="top", direction="horizontal")),
            tooltip=[
                alt.Tooltip("year:O", title="Jahr"),
                alt.Tooltip("stunde:Q", title="Stunde"),
                alt.Tooltip("avg_all:Q", title="Gesamt", format=".1f"),
                alt.Tooltip("tooltip_zones:N", title="Ausgewählte Zonen")
            ],
        )
        .add_params(brush, klick)
        .properties(width=700, height=400)
    )

    balken = (
        basis.transform_filter(brush)
        .transform_aggregate(
            passanten_zeitfenster="sum(avg_all)",
            groupby=["year"],
        )
        .mark_bar(cursor="pointer")
        .encode(
            opacity=alt.condition(klick, alt.value(1), alt.value(0.1)),
            x=alt.X("year:O", title="Jahr"),
            y=alt.Y("passanten_zeitfenster:Q", title="Ø Passanten im Zeitfenster"),
            color=alt.Color("year:O", title="Jahr", scale=alt.Scale(domain=YEAR_DOMAIN, range=YEAR_COLORS),),
            tooltip=[
                alt.Tooltip("year:O", title="Jahr"),
                alt.Tooltip("passanten_zeitfenster:Q", title="Passanten", format=".1f",),
            ],
        )
        .add_params(klick)
        .properties(width=300, height=400)
    )

    return alt.hconcat(punkte, balken, spacing=75).configure_axis(labelFontSize=14, titleFontSize=16).configure_legend(labelFontSize=14, titleFontSize=16).configure_view(cursor="crosshair").to_dict()


@app.get("/api/data/fragestellung")
def data_fragestellung(days: list[str] = Query(default=[]), zones: list[int] = Query(default=[]),):
    d = df

    if days:
        d = d[d["wochentag"].isin(days)]

    d = d.loc[d["collection_type"].eq("measured")].copy()
    
    means = (
        d.groupby(["year", "stunde", "location_id"])["pedestrians_count"]
        .mean()
        .unstack("location_id")
        .rename(columns=LOCATION_NAMES)
        .reindex(columns=list(LOCATION_NAMES.values()))
        .round(1)
    )

    selected_zones = zones or list(LOCATION_NAMES)
    selected_fields = [
        LOCATION_NAMES[zone]
        for zone in selected_zones
        if zone in LOCATION_NAMES
    ]
    means["avg_all"] = means[selected_fields].sum(axis=1, min_count=1).round(1)

    result = means.reset_index()
    tooltip_zones = [(LOCATION_NAMES[zone], LOCATION_NAMES[zone])
        for zone in selected_zones
        if zone in LOCATION_NAMES]

    result["tooltip_zones"] = result.apply(lambda row: " | ".join(f"{name}: {row[field]:.1f}"
        for name, field in tooltip_zones
        if pd.notna(row[field])), axis=1,)
    
    return Response(
        result.to_json(orient="records"),
        media_type="application/json",
    )


@app.get("/api/spec/alter")
def spec_alter():
    pass


@app.get("/api/data/alter")
def data_alter():
    pass


@app.get("/api/spec/gehrichtung")
def spec_gehrichtung():
    pass


@app.get("/api/data/gehrichtung")
def data_gehrichtung():
    pass


@app.get("/api/spec/wetter")
def spec_wetter():
    klick = alt.selection_point(name="monat", fields=["month"], bind="legend", on="click", clear="dblclick", resolve="union",)

    basis = alt.Chart(alt.NamedData(name="fulldata"))

    punkte_wetter = (
        basis.mark_point(cursor="pointer")
        .encode(
            opacity=alt.condition( klick, alt.value(1), alt.value(0.15)),
            x=alt.X("monat:Q", title="Monat"),
            y=alt.Y("avg_all:Q", title="Ø Stunden pro Monat"),
            color=alt.Color("month:O", title="Monat", scale=alt.Scale(domain=WEATHER_DOMAIN, range=WEATHER_COLORS),legend=alt.Legend(orient="top", direction="horizontal")),
            tooltip=[
                alt.Tooltip("month:O", title="Monat"),
                alt.Tooltip("stunde:Q", title="Stunde"),
                alt.Tooltip("avg_all:Q", title="Gesamt", format=".1f"),
                alt.Tooltip("temp_min:O", title="Mindesttemperatur"),
                alt.Tooltip("temp_max:O", title="Maximaltemperatur")
            ],
        )
        .add_params( klick)
        .properties(width=700, height=400)
    )
    return alt.hconcat(punkte_wetter, spacing=75).configure_axis(labelFontSize=14, titleFontSize=16).configure_legend(labelFontSize=14, titleFontSize=16).configure_view(cursor="crosshair").to_dict()

@app.get("/api/data/wetter")
def data_wetter(zones: list[int] = Query(default=[])):
    d = df.loc[df["collection_type"].eq("measured")].copy()

    if "month" not in d.columns:
        d["month"] = pd.to_datetime(d["timestamp"]).dt.month

    keys = ["month", "weather_condition"]

    means = (
        d.groupby(keys + ["location_id"])["pedestrians_count"]
        .mean()
        .unstack("location_id")
        .rename(columns=LOCATION_NAMES)
        .reindex(columns=list(LOCATION_NAMES.values()))
    )

    selected_zones = zones or list(LOCATION_NAMES)
    selected_fields = [LOCATION_NAMES[z] for z in selected_zones if z in LOCATION_NAMES]
    means["avg_all"] = means[selected_fields].sum(axis=1, min_count=1)

    temps = d.groupby("month")["temperature"].agg(temp_min="min", temp_max="max")

    result = (
        means[["avg_all"]]
        .reset_index()
        .merge(temps.reset_index(), on="month", how="left")
        .round(1)
        .dropna(subset=["avg_all"])
    )

    return Response(result.to_json(orient="records"), media_type="application/json")
