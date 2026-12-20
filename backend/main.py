import altair as alt
import pandas as pd
import json
from fastapi import FastAPI, Query, Response
from fastapi.middleware.cors import CORSMiddleware



DAYS = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONTHS = ['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember']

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
df["hour"] = local.dt.hour
df["weekday"] = local.dt.dayofweek.map(dict(enumerate(DAYS)))
df["date"] = local.dt.date

raw = df["weather_condition"].astype(str).str.strip().str.lower()
df["weather_condition"] = raw.map(WEATHER_MAP)

unassigned = sorted(raw[df["weather_condition"].isna()].unique())
if unassigned:
    print("Nicht zugeordnete Wetterwerte:", unassigned)

ltr_class = df["ltr_label"].str.strip().map(DIRECTION_MAP)
rtl_class = df["rtl_label"].str.strip().map(DIRECTION_MAP)

for category in DIRECTION_DOMAIN:
    df[category] = (
        df["ltr_pedestrians_count"].where(ltr_class.eq(category), 0)
        + df["rtl_pedestrians_count"].where(rtl_class.eq(category), 0)
    )

uncategorized = sorted(
    set(df.loc[ltr_class.isna(), "ltr_label"].astype(str))
    | set(df.loc[rtl_class.isna(), "rtl_label"].astype(str))
)
if uncategorized:
    print("Nicht zugeordnete Richtungen:", uncategorized)

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET"],
)

# ---------------------------------------------------------------------------
# Spec Fragestellung
# ---------------------------------------------------------------------------
@app.get("/api/spec/question")
def spec_question():
    brush = alt.selection_interval(name="time_range", encodings=["x"],)
    click = alt.selection_point(name="jahr", fields=["year"], bind="legend", on="click", clear="dblclick", resolve="union",)

    basis = alt.Chart(alt.NamedData(name="pedestrians"))

    points = (
        basis.mark_point(cursor="pointer")
        .encode(
            opacity=alt.condition(brush & click, alt.value(1), alt.value(0.15)),
            x=alt.X("hour:Q", title="Uhrzeit"),
            y=alt.Y("avg_all:Q", title="Ø Passanten pro Stunde"),
            color=alt.Color("year:O", title="Jahr", scale=alt.Scale(domain=YEAR_DOMAIN, range=YEAR_COLORS),legend=alt.Legend(orient="top", direction="horizontal")),
            tooltip=[
                alt.Tooltip("year:O", title="Jahr"),
                alt.Tooltip("hour:Q", title="Uhrzeit"),
                alt.Tooltip("avg_all:Q", title="Gesamt", format=".1f"),
                alt.Tooltip("tooltip_zones:N", title="Ausgewählte Zonen")
            ],
        )
        .add_params(brush, click)
        .properties(width=700, height=400)
    )

    beam = (
        basis.transform_filter(brush)
        .transform_aggregate(
            pedestrian_timeslot="sum(avg_all)",
            groupby=["year"],
        )
        .mark_bar(cursor="pointer")
        .encode(
            opacity=alt.condition(click, alt.value(1), alt.value(0.1)),
            x=alt.X("year:O", title="Jahr"),
            y=alt.Y("pedestrian_timeslot:Q", title="Ø Passanten im Zeitfenster", scale=alt.Scale(domain=[0, 160000]),),
            color=alt.Color("year:O", title="Jahr", scale=alt.Scale(domain=YEAR_DOMAIN, range=YEAR_COLORS),),
            tooltip=[
                alt.Tooltip("year:O", title="Jahr"),
                alt.Tooltip("pedestrian_timeslot:Q", title="Passanten", format=".1f",),
            ],
        )
        .add_params(click)
        .properties(width=300, height=400)
    )

    return alt.hconcat(points, beam, spacing=75).configure_axis(labelFontSize=14, titleFontSize=16).configure_legend(labelFontSize=14, titleFontSize=16).configure_view(cursor="crosshair").to_dict()

# ---------------------------------------------------------------------------
# Daten Fragestellung
# ---------------------------------------------------------------------------
@app.get("/api/data/question")
def data_question(days: list[str] = Query(default=[]), zones: list[int] = Query(default=[]),):
    d = df

    if days:
        d = d[d["weekday"].isin(days)]

    d = d.loc[d["collection_type"].eq("measured")].copy()
    
    means = (
        d.groupby(["year", "hour", "location_id"])["pedestrians_count"]
        .mean()
        .unstack("location_id")
        .rename(columns=LOCATION_NAMES)
        .reindex(columns=list(LOCATION_NAMES.values()))
        .round(1)
    )

    selected_fields = [LOCATION_NAMES[z] for z in zones if z in LOCATION_NAMES]
    means["avg_all"] = means[selected_fields].sum(axis=1, min_count=1).round(1)

    result = means.reset_index()
    result["tooltip_zones"] = result.apply(lambda row: " | ".join(
        f"{field}: {row[field]:.1f}" 
        for field in selected_fields
        if pd.notna(row[field])),axis=1,)

    return Response(result.to_json(orient="records"), media_type="application/json")

# ---------------------------------------------------------------------------
# Spec Alter
# ---------------------------------------------------------------------------
@app.get("/api/spec/age")
def spec_age():
    display_mode = alt.param(name="display_mode", value="number")

    chart = (
        alt.Chart(alt.NamedData(name="age_data"))
        .transform_fold(
            ["adult_count", "child_count", "adult_share", "child_share"],
            as_=["metric", "value"],
        )
        .transform_calculate(
            group="indexof(['adult_count', 'adult_share'], datum.metric) >= 0 ? 'Erwachsene' : 'Kinder'",
            mode="indexof(['adult_count', 'child_count'], datum.metric) >= 0 ? 'number' : 'percentage'",
        )
        .transform_filter("datum.mode === display_mode")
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

# ---------------------------------------------------------------------------
# Daten Alter
# ---------------------------------------------------------------------------
@app.get("/api/data/age")
def data_age(zones: list[int] = Query(default=[])):

    d = df.loc[df["collection_type"].eq("measured")& df["location_id"].isin(zones)].copy()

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

# ---------------------------------------------------------------------------
# Spec Gehrichtung
# ---------------------------------------------------------------------------
@app.get("/api/spec/direction")
def spec_direction():
    click = alt.selection_point(
        name="weekday", fields=["weekday"],
        on="click", toggle="true", clear="dblclick",
    )

    ltr = DIRECTION_DOMAIN[0]
    colors = alt.Color(
        "direction:N", title="Richtung",
        scale=alt.Scale(domain=list(DIRECTION_DOMAIN), range=DIRECTION_COLORS),
        legend=alt.Legend(orient="top", direction="horizontal"),
    )
    DATA = alt.NamedData(name="fulldata")

    bar_direction = (
        alt.Chart(DATA)
        .transform_filter(click)
        .transform_aggregate(
            total="sum(total)", days="sum(days)", groupby=["hour", "direction"],
        )
        .transform_calculate(
            number="datum.total / datum.days",
            value=f"datum.direction === '{ltr}' ? datum.number : -datum.number",
        )
        .mark_bar(cornerRadiusEnd=3)
        .encode(
            x=alt.X("hour:O", title="Uhrzeit", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("value:Q", title="Ø Passanten pro Stunde",
            scale=alt.Scale(domain=[-8000, 8000]),
            axis=alt.Axis(labelExpr="format(abs(datum.value), ',')")),
            color=colors,
            tooltip=[
                alt.Tooltip("direction:N", title="Richtung"),
                alt.Tooltip("hour:O", title="Uhr"),
                alt.Tooltip("number:Q", title="Ø Passanten", format=",.0f"),
            ],
        )
        .properties(width=1050, height=400)
    )

    days_direction = (
        alt.Chart(DATA)
        .transform_aggregate(
            total="sum(total)", days="max(days)", groupby=["weekday", "direction"],
        )
        .transform_calculate(number="datum.total / datum.days")
        .mark_bar(cursor="pointer")
        .encode(
            x=alt.X("weekday:N", sort=DAYS, title=None,
                    axis=alt.Axis(labelAngle=0)),
            y=alt.Y("number:Q", title="Ø pro Tag"),
            color=colors,
            opacity=alt.condition(click, alt.value(1), alt.value(0.25)),
            tooltip=[
                alt.Tooltip("weekday:N", title="Wochentag"),
                alt.Tooltip("direction:N", title="Richtung"),
                alt.Tooltip("number:Q", title="Ø pro Tag", format=",.0f"),
            ],
        )
        .add_params(click)
        .properties(width=1050, height=130,
                    title="Wochentage anklicken")
    )

    return (
        alt.vconcat(bar_direction, days_direction, spacing=30)
        .configure_axis(labelFontSize=14, titleFontSize=16)
        .configure_legend(labelFontSize=14, titleFontSize=16)
        .to_dict()
    )

# ---------------------------------------------------------------------------
# Daten Gehrichtung
# ---------------------------------------------------------------------------
@app.get("/api/data/direction")
def data_direction(zones: list[int] = Query(default=[])):
    selected_zones = zones or list(LOCATION_NAMES)
    d = df.loc[
        df["collection_type"].eq("measured")
        & df["location_id"].isin(selected_zones)
    ].copy()

    time = pd.to_datetime(d["timestamp"], utc=True).dt.tz_convert("Europe/Zurich")
    d["local_date"] = time.dt.date
    d["hour"] = time.dt.hour
    d["weekday"] = time.dt.weekday.map(dict(enumerate(DAYS)))

    # Anzahl erfasster Tage je Wochentag (Nenner für den Durchschnitt)
    days = d.groupby("weekday")["local_date"].nunique().rename("days")

    result = (
        d.groupby(["weekday", "hour"])[list(DIRECTION_DOMAIN)]
        .sum()
        .rename_axis(columns="direction")
        .stack()
        .rename("total")
        .reset_index()
        .merge(days.reset_index(), on="weekday", how="left")
    )

    return Response(result.to_json(orient="records"), media_type="application/json")

# ---------------------------------------------------------------------------
# Spec Wetter
# ---------------------------------------------------------------------------
@app.get("/api/spec/weather")
def spec_weather():
    click = alt.selection_point(
        name="weather", fields=["weather_condition"],
        bind="legend", on="click", clear="dblclick",
    )

    weather_points = (
        alt.Chart(alt.NamedData(name="fulldata"))
        .mark_point(cursor="pointer", filled=True, size=120)
        .encode(
            x=alt.X(
                "month:O", title="Monat",
                axis=alt.Axis(
                    labelAngle=0,
                    labelExpr=f"{json.dumps(MONTHS, ensure_ascii=False)}[datum.value - 1]",
                ),
            ),
            y=alt.Y("avg_hour:Q", title="Ø Stunden pro Tag"),
            color=alt.Color(
                "weather_condition:N", title="Wetter",
                scale=alt.Scale(domain=WEATHER_DOMAIN, range=WEATHER_COLORS),
                legend=alt.Legend(orient="top", direction="horizontal"),
            ),
            opacity=alt.condition(click, alt.value(1), alt.value(0.15)),
            tooltip=[
                alt.Tooltip("month_name:O", title="Monat"),
                alt.Tooltip("weather_condition:N", title="Wetter"),
                alt.Tooltip("number_measurements:Q", title="Anzahl Messungen", format=","),
                alt.Tooltip("temp_min:Q", title="Min. Temperatur (°C)", format=".1f"),
                alt.Tooltip("temp_max:Q", title="Max. Temperatur (°C)", format=".1f"),
            ],
        )
        .add_params(click)
        .properties(width=1050, height=400)
    )

    return (
        weather_points
        .configure_axis(labelFontSize=14, titleFontSize=16)
        .configure_legend(labelFontSize=14, titleFontSize=16)
        .to_dict()
    )

# ---------------------------------------------------------------------------
# Daten Wetter
# ---------------------------------------------------------------------------
@app.get("/api/data/weather")
def data_weather(zones: list[int] = Query(default=[])):
    selected_zones = zones or list(LOCATION_NAMES)

    d = df.loc[
        df["collection_type"].eq("measured")
        & df["weather_condition"].isin(WEATHER_DOMAIN)
        & df["location_id"].isin(selected_zones)
    ].copy()

    h = d.drop_duplicates("timestamp")

    per_month = (
        h.groupby(["year", "month", "weather_condition"])
        .size()
        .unstack("weather_condition", fill_value=0)
    )

    days = h.groupby(["year", "month"])["date"].nunique()

    hour = (
        per_month.div(days, axis=0)
        .groupby(level="month")
        .mean()
        .stack()
        .rename("avg_hour")
    )
    hour = hour[hour > 0]

    measurements = (
        d.groupby(["month", "weather_condition"])
        .size()
        .rename("number_measurements")
    )

    temps = d.groupby("month")["temperature"].agg(temp_min="min", temp_max="max")

    result = (
        pd.concat([hour, measurements], axis=1)
        .reset_index()
        .merge(temps.reset_index(), on="month", how="left")
        .round(1)
        .dropna(subset=["avg_hour"])
    )
    result["number_measurements"] = result["number_measurements"].fillna(0).astype(int)
    result["month_name"] = result["month"].map(lambda m: MONTHS[m - 1])

    return Response(result.to_json(orient="records"), media_type="application/json")