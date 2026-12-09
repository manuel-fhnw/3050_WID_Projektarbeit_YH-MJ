import { useEffect, useState } from "react";
import { VegaChart } from "./VegaChart";

const API = "http://localhost:8000/api";


export const CenterFullData = ({ filter }) => {
  const [rows, setRows] = useState([]);
  const [spec, setSpec] = useState(null);
  const [dataError, setDataError] = useState("");
  const [specError, setSpecError] = useState("");

  const topic = filter.topics?.[0] ?? "alter";

  useEffect(() => {
    const params = new URLSearchParams();
    filter.days.forEach((day) => params.append("days", day));
    filter.zones.forEach((zone) => params.append("zones", String(zone)));

    const query = params.toString();
    const url = `${API}/data/${topic}${query ? `?${query}` : ""}`;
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

    return () => controller.abort();}, [topic]);

  return (
    <div className="center">
      <h2>Ganzer Datensatz</h2>
        <div className="charts">
            {(dataError || specError) && (
          <p role="alert">API-Fehler: {dataError || specError}</p>
          )}
    
          {spec?.status === "ok" ? (
            <p>Spec-API erreichbar: {spec.topic}</p>) : spec && rows.length > 0 ? (
            <VegaChart spec={spec} data={rows} name="fulldata" />) : null}
        </div>
    </div>
    );
  };