import { useEffect, useState } from "react";
import { Typography, Radio, FormControlLabel, Button } from "@mui/material";
import { CenterMap, ALLE_IDS } from "./CenterMap";

export const TOPIC = [
  { key: "age", label: "Unterschied Erwachsene / Kinderer" },
  { key: "direction", label: "Gehrichtung" },
  { key: "weather", label: "Wetterbedingungen im Jahresverlauf" },
];

export const SidebarFullData = ({ filter, setFilter }) => {
  const [topic, setTopic] = useState(TOPIC[0].key);

  const zonesOff = topic === "weather";

  const handleChangeTopic = (event) => {
    setTopic(event.target.value);
  };

  useEffect(() => {
    setFilter((prev) => ({
      ...prev,
      topics: [topic],
    }));
  }, [topic, setFilter]);

  return (
    <aside className="sidebar">
      <h2>Filter</h2>

      <div className="filter-box topic-selection">
        <Typography className="filter-title">Themenauswahl</Typography>

        {TOPIC.map((t) => (
          <FormControlLabel
            key={t.key}
            label={t.label}
            control={
              <Radio
                size="small"
                value={t.key}
                checked={topic === t.key}
                onChange={handleChangeTopic}
                sx={{
                  color: "#000",
                  "&.Mui-checked": { color: "var(--accent)" },
                }}
              />
            }
          />
        ))}
      </div>
      <br />

      <div
        className={`zone-selection ${zonesOff ? "deaktiviert" : ""}`}
        aria-disabled={zonesOff}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <Typography className="filter-title">Zonenauswahl</Typography>
          <Button
            size="small"
            disabled={filter.zones.length === ALLE_IDS.length}
            onClick={() => setFilter((prev) => ({ ...prev, zones: ALLE_IDS }))}
            sx={{ color: "#000" }}
          >
            Alle wählen
          </Button>
        </div>
        <CenterMap
          selected={filter.zones}
          setSelected={(zones) => setFilter((prev) => ({ ...prev, zones }))}
        />
      </div>

      {zonesOff && (
        <p className="hinweis">
          Die Wetterdaten gelten für die ganze Bahnhofstrasse. Die Zonenauswahl
          hat hier keinen Einfluss.
        </p>
      )}
    </aside>
  );
};
