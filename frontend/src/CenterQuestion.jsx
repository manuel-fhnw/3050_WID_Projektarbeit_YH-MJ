import { useEffect, useState } from "react";
import { VegaChart } from "./VegaChart";
import { ALLE_IDS, ZONE_NAMES } from "./CenterMap";

const API = "http://localhost:8000/api";

export const CenterQuestion = ({ filter }) => {
  const [rows, setRows] = useState([]);
  const [spec, setSpec] = useState(null);
  const [dataError, setDataError] = useState("");
  const [specError, setSpecError] = useState("");

  const noZones = filter.zones.length === 0;
  const noDays = filter.days.length === 0;

  const zoneText = filter.zones.length === ALLE_IDS.length
    ? "alle" : filter.zones.map((z) => ZONE_NAMES[z]).join(", ");
  const dayText = filter.days.length === 7 ? "alle" : filter.days.join(", ");

  useEffect(() => {
    if (filter.zones.length === 0 || filter.days.length === 0) {
    setRows([]);
    setDataError("");
    return;
    }
    
    const params = new URLSearchParams();

    filter.days.forEach((day) => params.append("days", day));
    filter.zones.forEach((zone) => params.append("zones", String(zone)));

    const query = params.toString();
    const url = `${API}/data/question${query ? `?${query}` : ""}`;
    const controller = new AbortController();

    setDataError("");

    fetch(url, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then(setRows)
      .catch((error) => {
        if (error.name !== "AbortError") setDataError(error.message);
      });

    return () => controller.abort();
  }, [filter.days, filter.zones]);

  useEffect(() => {
    const controller = new AbortController();

    fetch(`${API}/spec/question`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then(setSpec)
      .catch((error) => {
        if (error.name !== "AbortError") setSpecError(error.message);
      });

    return () => controller.abort();
  }, []);

  return (
    <div className="center">
      <section className="question-text">
      <h2>Fragestellung</h2>
      <p>In dieser Porjektarbeit wird folgende Fragestellung behandelt:</p>
      <h5>
        Wie verändert sich die durchschnittliche Passantenanzahl über die
        einzelnen Jahren?
      </h5>

      <p>
        In der Seitenliste können die verwendeten Daten für die Berechnung der
        Anzahl Passanten verändert werden. Die verschiedenen Zonen und
        Wochentage können ein- und/oder ausgeschaltet werden.
      </p>
      </section>

      <div className="charts">
        {(dataError || specError) && (<p role="alert">API-Fehler: {dataError || specError}</p>)}

        {noZones && <p className="zone-prompt">Bitte Zone auswählen!</p>}
        {noDays && <p className="zone-prompt">Bitte einen Wochentag auswählen!</p>}

        {!noZones && !noDays && spec && rows.length > 0 && (
        <VegaChart spec={spec} data={rows} name="pedestrians" fileName="passanten-fragestellung"
            title="Wie verändert sich die durchschnittliche Passantenanzahl über die einzelnen Jahre?"
            selection={[`Ausgewählte Zonen: ${zoneText}`, `Ausgewählte Wochentage: ${dayText}`]}/>)}
      </div>
    </div>
  );
};