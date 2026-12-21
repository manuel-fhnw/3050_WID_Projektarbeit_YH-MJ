# Passantenfrequenzen an der Bahnhofstrasse, Zürich

Projektarbeit im Modul 3050 Webprogrammierung und interaktive Datenvisualisierung (FHNW, Institut Geomatik).

Autoren: Yannik Hausherr und Manuel Jermann  
Zeitraum: HS26

## Fragestellung

Wie verändert sich die durchschnittliche Passantenanzahl über die einzelnen Jahre?
Die App beantwortet die Frage mit einem Punkt- und einem Balkendiagramm. Das Punktdiagramm zeigt den Tagesverlauf pro Jahr. Das Balkendiagramm zeigt die Summe der Passanten pro Jahr.

## Exploration des ganzen Datensatzes

Auf der Seite «Ganzer Datensatz» können drei Themen erkundet werden:

- **Erwachsene / Kinder:** Anteil oder Anzahl pro Jahr und Messgebiet
- **Gehrichtung:** Passanten pro Stunde Richtung Hauptbahnhof bzw. Bürkliplatz, filterbar nach Wochentag
- **Wetter:** Wetterbedingungen im Jahresverlauf

## Interaktionsmöglichkeiten

Filter (in Sidebar), Brush, Klick, Zusatzinformationen über Tooltip

## Applikation starten

Backend und Frontend laufen als zwei getrennte Prozesse (zwei Terminals).

**Voraussetzungen**

- Python 3.11 oder neuer
- Node.js 20.19 oder neuer (inkl. npm)

**Terminal 1: Backend**

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Das Backend läuft auf http://localhost:8000, die API-Dokumentation steht unter http://localhost:8000/docs.

**Terminal 2: Frontend**

```bash
cd frontend
npm install
npm run dev
```

Die App läuft auf http://localhost:5173

> Das Backend erlaubt per CORS nur Port 5173, das Frontend erwartet das Backend auf Port 8000.

## Verwendete Bibliotheken

| Bereich  | Bibliotheken                                            |
| -------- | ------------------------------------------------------- |
| Frontend | React, Vite, MUI, CSS, React-Leaflet, Vega / Vega-Embed |
| Backend  | Python, FastAPI, Pandas, Altair                         |

## Projektstruktur

```
backend/    FastAPI-Server, Datenaufbereitung, Diagramm-Specs, data/Gesamtdatensatz.csv
frontend/   React-App (Header, Sidebar (Question, FullData), Center (Home, Question, FullData, Map), Grafik (VegaChart.jsx), Footer, Impressum)
```

## Hinweise zu den Daten

- Zeitstempel werden in die Zeitzone Europe/Zurich umgerechnet.
- Quelle: Stadt Zürich, Open Data Portal ([Passantenfrequenzen an der Bahnhofstrasse](https://data.stadt-zuerich.ch/dataset/hystreet_fussgaengerfrequenzen)).
- Kartenhintergrund: © swisstopo
