import { useEffect, useState } from "react";
import { VegaChart } from "./VegaChart";
import { Switch } from "@mui/material";
import { ALLE_IDS, ZONE_NAMES } from "./CenterMap";

const API = "http://localhost:8000/api";

const TEXTE = {
  age: {
    title: "Unterschied Erwachsene / Kinder",
    question:
      "Wie unterscheidet sich die Anteil oder Anzahl erwachsener und minderjähriger Passanten?",
    description:
      "Das Diagramm zeigt pro Jahr, wie sich der Anteil zwischen erwachsenen und " +
      "minderjährigen Passanten verändert hat. Dabei wird jede Zone in einem separaten " +
      "Diagramm dargestellt. Die Auswahl der Zonen kann über die Sidebar gesteuert werden. " +
      "Zudem kann die Darstellung des Grahps über den Slider zwischen Anteil und effektiver " +
      "Anzahl Passanten gewechselt werden.",
  },
  direction: {
    title: "Gehrichtung",
    question: "In welche Richtung bewegen sich die Passanten?",
    description:
      "Das Diagramm zeigt, wie viele Passanten pro Stunde durchschnittlich Richtung " +
      "Hauptbahnhof (orange, nach oben) und Richtung Bürkliplatz (blau, nach unten) " +
      "gehen. Unten lassen sich einzelne oder mehrere Wochentage anklicken, ein " +
      "Doppelklick auf einen Balken zeigt wieder alle Tage.",
  },
  weather: {
    title: "Durchschnitt der Passanten pro Wetterbedingung",
    question: "Wie oft tritt welche Wetterbedingung in den einzelnen Monaten auf?",
    description:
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
  const [showShare, setShowShare] = useState(false);

  const [showCount, setShowCount] = useState(false);
  const displayMode = showCount ? "number" : "percentage";

  const topic = filter.topics?.[0] ?? "age";
  const text = TEXTE[topic];
  const datasetName = topic === "age" ? "age_data" : "fulldata";
  const zoneRequired = topic === "age" || topic === "direction";

  const zoneText =
    filter.zones.length === ALLE_IDS.length
      ? "alle"
      : filter.zones.map((z) => ZONE_NAMES[z]).join(", ");

  const selection = [];
  if (topic !== "weather") selection.push(`Ausgewählte Zonen: ${zoneText}`);
  if (topic === "age") selection.push(`Darstellung: ${showCount ? "Anzahl" : "Anteil"}`);
  
  useEffect(() => {
    if (zoneRequired && filter.zones.length === 0) {
    setRows([]);
    return;
    }
  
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
        <div className="description">
          <h3>{text.title}</h3>
          {text.question && (
            <p>
              <em>{text.question}</em>
            </p>
          )}
          <p>{text.description}</p>
        </div>
      )}

      <div className="charts">
        {topic === "age" && filter.zones.length > 0 && (
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span>Anteil</span>
              <Switch
                checked={showCount}
                onChange={(event) => setShowCount(event.target.checked)}
                slotProps={{ input: { "aria-label": "Darstellung wählen" } }}
                sx={{"& .MuiSwitch-switchBase.Mui-checked": {color: "var(--accent)",},
                    "& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track": 
                    {backgroundColor: "var(--accent)", opacity: 1,},
                  }}
              />
            <span>Anzahl</span>
          </div>
        )}

        {zoneRequired && filter.zones.length === 0 ? (
          <p className="zone-prompt">Bitte Zone auswählen!</p>) : spec && rows.length > 0 ? (
          <VegaChart key={topic} spec={spec} data={rows} name={datasetName}
            displayMode={topic === "age" ? displayMode : undefined}
            fileName={`passanten-${topic}`} title={text.title} selection={selection}
          />) : null}
      </div>
    </div>
  );
};
