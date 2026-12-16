import altair as alt
import pandas as pd
import json
from fastapi import FastAPI, Query, Response
from fastapi.middleware.cors import CORSMiddleware



DAYS = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONATE = ['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember']

LOCATION_NAMES = {331: "Nord", 329: "Mitte", 330: "Süd", 670: "Lintheschergasse",}

YEAR_DOMAIN = [2021, 2022, 2023, 2024, 2025]
YEAR_COLORS = ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00"]

DIRECTION_MAP = {
    "Hauptbahnhof": "Richtung Hauptbahnhof",
    "Bürkliplatz": "Richtung Bürkliplatz",
    "Uraniastraße": "Richtung Bürkliplatz",
}
DIRECTION_DOMAIN = ["Richtung Hauptbahnhof", "Richtung Bürkliplatz"]
DIRECTION_COLORS = ["#ff8000", "#377eb8"]

WEATHER_MAP = {
    "clear-day": "Klar",
    "clear-night": "Klar",
    "partly-cloudy-day": "leicht Bewölkt",
    "partly-cloudy-night": "leicht Bewölkt",
    "cloudy": "Bewölkt",
    "wind": "Bewölkt",
    "rain": "Regen",
    "sleet": "Schnee",
    "fog": "Nebel",
    "snow": "Schnee",
}
WEATHER_DOMAIN = ["Klar", "leicht Bewölkt", "Bewölkt", "Regen", "Nebel", "Schnee"]
WEATHER_COLORS = ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00", "#ffff33"]

# ---------------------------------------------------------------------------
# Daten laden und vorbereiten (einmal beim Start)
# ---------------------------------------------------------------------------
df = pd.read_csv("data/Gesamtdatensatz.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

local = df["timestamp"].dt.tz_convert("Europe/Zurich")
df["year"] = local.dt.year
df["month"] = local.dt.month
df["stunde"] = local.dt.hour
df["wochentag"] = local.dt.dayofweek.map(dict(enumerate(DAYS)))
df["datum"] = local.dt.date

roh = df["weather_condition"].astype(str).str.strip().str.lower()
df["weather_condition"] = roh.map(WEATHER_MAP)

nicht_zugeordnet = sorted(roh[df["weather_condition"].isna()].unique())
if nicht_zugeordnet:
    print("Nicht zugeordnete Wetterwerte:", nicht_zugeordnet)

ltr_klasse = df["ltr_label"].str.strip().map(DIRECTION_MAP)
rtl_klasse = df["rtl_label"].str.strip().map(DIRECTION_MAP)

for klasse in DIRECTION_DOMAIN:
    df[klasse] = (
        df["ltr_pedestrians_count"].where(ltr_klasse.eq(klasse), 0)
        + df["rtl_pedestrians_count"].where(rtl_klasse.eq(klasse), 0)
    )

ohne_klasse = sorted(
    set(df.loc[ltr_klasse.isna(), "ltr_label"].astype(str))
    | set(df.loc[rtl_klasse.isna(), "rtl_label"].astype(str))
)
if ohne_klasse:
    print("Nicht zugeordnete Richtungen:", ohne_klasse)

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


@app.get("/api/spec/question")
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
            y=alt.Y("passanten_zeitfenster:Q", title="Ø Passanten im Zeitfenster", scale=alt.Scale(domain=[0, 160000]),),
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


@app.get("/api/data/question")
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

    selected_zones = zones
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
    
    return Response(result.to_json(orient="records"), media_type="application/json",)


@app.get("/api/spec/age")
def spec_age():
    display_mode = alt.param(name="display_mode", value="Anzahl")

    chart = (
        alt.Chart(alt.NamedData(name="age_data"))
        .transform_fold(
            ["adult_count", "child_count", "adult_share", "child_share"],
            as_=["metric", "value"],
        )
        .transform_calculate(
            group="indexof(['adult_count', 'adult_share'], datum.metric) >= 0 ? 'Erwachsene' : 'Kinder'",
            mode="indexof(['adult_count', 'child_count'], datum.metric) >= 0 ? 'Anzahl' : 'Anteil'",
        )
        .transform_filter(alt.datum.mode == display_mode)
        .mark_bar()
        .encode(
            x=alt.X("year:O", title="Jahr"),
            xOffset="group:N",
            y=alt.Y("value:Q", title="Anzahl oder Anteil (%)"),
            color=alt.Color("group:N", title="Gruppe"),
            tooltip=[
                alt.Tooltip("year:O", title="Jahr"),
                alt.Tooltip("group:N", title="Altersgruppe"),
                alt.Tooltip("value:Q", title="Wert", format=",.1f"),]
        )
        .add_params(display_mode)
        .properties(width=230, height=350)
    )

    return (
        chart
        .facet(column=alt.Column("location_name:N", title=None))
        .configure_axis(labelFontSize=14, titleFontSize=16)
        .configure_legend(labelFontSize=14, titleFontSize=16)
        .configure_header(labelFontSize=16, labelFontWeight="bold")
        .to_dict()
    )


@app.get("/api/data/age")
def data_alter(zones: list[int] = Query(default=[])):
    selected_zones = zones

    d = df.loc[df["collection_type"].eq("measured")& df["location_id"].isin(selected_zones)].copy()

    aggregated = (
        d.groupby(["year", "location_id"], as_index=False)[
            ["adult_pedestrians_count", "child_pedestrians_count", "pedestrians_count",]
        ]
        .sum()
    )

    denominator = aggregated["pedestrians_count"].where(aggregated["pedestrians_count"] != 0)

    aggregated["adult_portion"] = (aggregated["adult_pedestrians_count"].div(denominator) * 100)
    aggregated["child_portion"] = (aggregated["child_pedestrians_count"].div(denominator) * 100)

    aggregated = aggregated.rename(columns={
    "adult_pedestrians_count": "adult_count",
    "child_pedestrians_count": "child_count",
    "adult_portion": "adult_share",
    "child_portion": "child_share",})
    aggregated["location_name"] = aggregated["location_id"].map(LOCATION_NAMES)

    return Response(aggregated.round(1).to_json(orient="records"), media_type="application/json",)


@app.get("/api/spec/direction")
def spec_direction():
    klick = alt.selection_point(
        name="wochentag", fields=["wochentag"],
        on="click", toggle="true", clear="dblclick",
    )

    ltr = DIRECTION_DOMAIN[0]
    farbe = alt.Color(
        "richtung:N", title="Richtung",
        scale=alt.Scale(domain=list(DIRECTION_DOMAIN), range=DIRECTION_COLORS),
        legend=alt.Legend(orient="top", direction="horizontal"),
    )
    daten = alt.NamedData(name="fulldata")

    bar_direction = (
        alt.Chart(daten)
        .transform_filter(klick)
        .transform_aggregate(
            summe="sum(summe)", tage="sum(tage)", groupby=["stunde", "richtung"],
        )
        .transform_calculate(
            anzahl="datum.summe / datum.tage",
            wert=f"datum.richtung === '{ltr}' ? datum.anzahl : -datum.anzahl",
        )
        .mark_bar(cornerRadiusEnd=3)
        .encode(
            x=alt.X("stunde:O", title="Uhrzeit", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("wert:Q", title="Ø Passanten pro Stunde",
            scale=alt.Scale(domain=[-8000, 8000]),
            axis=alt.Axis(labelExpr="format(abs(datum.value), ',')")),
            color=farbe,
            tooltip=[
                alt.Tooltip("richtung:N", title="Richtung"),
                alt.Tooltip("stunde:O", title="Uhr"),
                alt.Tooltip("anzahl:Q", title="Ø Passanten", format=",.0f"),
            ],
        )
        .properties(width=1050, height=400)
    )

    days_direction = (
        alt.Chart(daten)
        .transform_aggregate(
            summe="sum(summe)", tage="max(tage)", groupby=["wochentag", "richtung"],
        )
        .transform_calculate(anzahl="datum.summe / datum.tage")
        .mark_bar(cursor="pointer")
        .encode(
            x=alt.X("wochentag:N", sort=DAYS, title=None,
                    axis=alt.Axis(labelAngle=0)),
            y=alt.Y("anzahl:Q", title="Ø pro Tag"),
            color=farbe,
            opacity=alt.condition(klick, alt.value(1), alt.value(0.25)),
            tooltip=[
                alt.Tooltip("wochentag:N", title="Wochentag"),
                alt.Tooltip("richtung:N", title="Richtung"),
                alt.Tooltip("anzahl:Q", title="Ø pro Tag", format=",.0f"),
            ],
        )
        .add_params(klick)
        .properties(width=1050, height=130,
                    title="Wochentage anklicken")
    )

    return (
        alt.vconcat(bar_direction, days_direction, spacing=30)
        .configure_axis(labelFontSize=14, titleFontSize=16)
        .configure_legend(labelFontSize=14, titleFontSize=16)
        .to_dict()
    )


@app.get("/api/data/direction")
def data_direction(zones: list[int] = Query(default=[])):
    selected_zones = zones or list(LOCATION_NAMES)
    d = df.loc[
        df["collection_type"].eq("measured")
        & df["location_id"].isin(selected_zones)
    ].copy()

    zeit = pd.to_datetime(d["timestamp"], utc=True).dt.tz_convert("Europe/Zurich")
    d["datum_lokal"] = zeit.dt.date
    d["stunde"] = zeit.dt.hour
    d["wochentag"] = zeit.dt.weekday.map(dict(enumerate(DAYS)))

    # Anzahl erfasster Tage je Wochentag (Nenner für den Durchschnitt)
    tage = d.groupby("wochentag")["datum_lokal"].nunique().rename("tage")

    result = (
        d.groupby(["wochentag", "stunde"])[list(DIRECTION_DOMAIN)]
        .sum()
        .rename_axis(columns="richtung")
        .stack()
        .rename("summe")
        .reset_index()
        .merge(tage.reset_index(), on="wochentag", how="left")
    )

    return Response(result.to_json(orient="records"), media_type="application/json")


@app.get("/api/spec/weather")
def spec_wetter():
    klick = alt.selection_point(
        name="weather", fields=["weather_condition"],
        bind="legend", on="click", clear="dblclick",
    )

    punkte_wetter = (
        alt.Chart(alt.NamedData(name="fulldata"))
        .mark_point(cursor="pointer", filled=True, size=120)
        .encode(
            x=alt.X(
                "month:O", title="Monat",
                axis=alt.Axis(
                    labelAngle=0,
                    labelExpr=f"{json.dumps(MONATE, ensure_ascii=False)}[datum.value - 1]",
                ),
            ),
            y=alt.Y("avg_stunden:Q", title="Ø Stunden pro Tag"),
            color=alt.Color(
                "weather_condition:N", title="Wetter",
                scale=alt.Scale(domain=WEATHER_DOMAIN, range=WEATHER_COLORS),
                legend=alt.Legend(orient="top", direction="horizontal"),
            ),
            opacity=alt.condition(klick, alt.value(1), alt.value(0.15)),
            tooltip=[
                alt.Tooltip("monat:O", title="Monat"),
                alt.Tooltip("weather_condition:N", title="Wetter"),
                alt.Tooltip("anzahl_messungen:Q", title="Anzahl Messungen", format=","),
                alt.Tooltip("temp_min:Q", title="Min. Temperatur (°C)", format=".1f"),
                alt.Tooltip("temp_max:Q", title="Max. Temperatur (°C)", format=".1f"),
            ],
        )
        .add_params(klick)
        .properties(width=1050, height=400)
    )

    return (
        punkte_wetter
        .configure_axis(labelFontSize=14, titleFontSize=16)
        .configure_legend(labelFontSize=14, titleFontSize=16)
        .to_dict()
    )


@app.get("/api/data/weather")
def data_wetter(zones: list[int] = Query(default=[])):
    d = df.loc[
        df["collection_type"].eq("measured")
        & df["weather_condition"].isin(WEATHER_DOMAIN)
    ].copy()

    keys = ["month", "weather_condition"]

    h = d.drop_duplicates("timestamp")


    pro_monat = (
        h.groupby(["year", "month", "weather_condition"])
        .size()
        .unstack("weather_condition", fill_value=0)
    )

    tage = h.groupby(["year", "month"])["datum"].nunique()

    stunden = (
        pro_monat.div(tage, axis=0)
        .groupby(level="month")
        .mean()
        .stack()
        .rename("avg_stunden")
    )
    stunden = stunden[stunden > 0]
    stunden = stunden.rename("avg_stunden")

    selected_zones = zones or list(LOCATION_NAMES)
    messungen = (
        d[d["location_id"].isin(selected_zones)]
        .groupby(keys)
        .size()
        .rename("anzahl_messungen")
    )

    temps = d.groupby("month")["temperature"].agg(temp_min="min", temp_max="max")

    result = (
        pd.concat([stunden, messungen], axis=1)
        .reset_index()
        .merge(temps.reset_index(), on="month", how="left")
        .round(1)
        .dropna(subset=["avg_stunden"])
    )
    result["anzahl_messungen"] = result["anzahl_messungen"].fillna(0).astype(int)
    result["monat"] = result["month"].map(lambda m: MONATE[m - 1])

    return Response(result.to_json(orient="records"), media_type="application/json")