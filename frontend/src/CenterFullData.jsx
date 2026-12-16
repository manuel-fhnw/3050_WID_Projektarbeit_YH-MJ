import { useEffect, useState } from "react";
import { VegaChart } from "./VegaChart";

const API = "http://localhost:8000/api";

const TEXTE = {
  alter: {
    titel: "Unterschied Erwachsene / Kinder",
    frage:
      "Wie unterscheidet sich die Anzahl erwachsener und minderjähriger Passanten?",
    beschreibung:
      "Hier steht später die Beschreibung des Diagramms zu Erwachsenen und Kindern.",
  },
  direction: {
    titel: "Gehrichtung",
    frage: "In welche Richtung bewegen sich die Passanten?",
    beschreibung:
      "Das Diagramm zeigt, wie viele Passanten pro Stunde durchschnittlich Richtung " +
      "Hauptbahnhof (orange, nach oben) und Richtung Bürkliplatz (blau, nach unten) " +
      "gehen. Unten lassen sich einzelne oder mehrere Wochentage anklicken, ein " +
      "Doppelklick auf einen Balken zeigt wieder alle Tage.",
  },
  wetter: {
    titel: "Durchschnitt der Passanten pro Wetterbedingung",
    frage: "Wie oft tritt welche Wetterbedingung in den einzelnen Monaten auf?",
    beschreibung:
      "Das Diagramm zeigt pro Monat, wie viele Stunden pro Tag durchschnittlich " +
      "welche Wetterbedingung herrschte. Mit einem Klick auf die Legende oder einen " +
      "Punkt lässt sich eine Wetterbedingung hervorheben; ein Klick auf eine leere " +
      "Stelle hebt die Auswahl wieder auf. Im Tooltip sind zusätzlich die Anzahl " +
      "Messungen sowie die minimale und maximale Temperatur des Monats ersichtlich.",
  },
};

export const CenterFullData = ({ filter }) => {
  const [rows, setRows] = useState([]);
  const [spec, setSpec] = useState(null);
  const [dataError, setDataError] = useState("");
  const [specError, setSpecError] = useState("");

  const topic = filter.topics?.[0] ?? "alter";
  const text = TEXTE[topic];

  useEffect(() => {
    const params = new URLSearchParams();
    filter.days.forEach((day) => params.append("days", day));
    filter.zones.forEach((zone) => params.append("zones", String(zone)));

    const query = params.toString();
    const url = `${API}/data/${topic}${query ? `?${query}` : ""}`;
    const controller = new AbortController();

    setDataError("");
    setRows([]);
    fetch(url, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then((data) => setRows(Array.isArray(data) ? data : []))
      .catch((error) => {
        if (error.name !== "AbortError") setDataError(error.message);
      });

    return () => controller.abort();
  }, [filter.days, filter.zones, topic]);

  useEffect(() => {
    const controller = new AbortController();

    setSpec(null);
    setSpecError("");
    fetch(`${API}/spec/${topic}`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then(setSpec)
      .catch((error) => {
        if (error.name !== "AbortError") setSpecError(error.message);
      });

    return () => controller.abort();
  }, [topic]);

  return (
    <div className="center">
      <h2>Ganzer Datensatz</h2>

      {text && (
        <div className="beschreibung">
          <h3>{text.titel}</h3>
          {text.frage && (
            <p>
              <em>{text.frage}</em>
            </p>
          )}
          <p>{text.beschreibung}</p>
        </div>
      )}

      <div className="charts">
        {(dataError || specError) && (
          <p role="alert">API-Fehler: {dataError || specError}</p>
        )}

        {spec?.status === "ok" ? (
          <p>Spec-API erreichbar: {spec.topic}</p>
        ) : spec && rows?.length > 0 ? (
          <VegaChart key={topic} spec={spec} data={rows} name="fulldata" />
        ) : null}
      </div>
    </div>
  );
};
