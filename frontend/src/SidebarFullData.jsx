import * as React from "react";
import { Typography, Radio, FormControlLabel, Button } from "@mui/material";
import { CenterMap, ALLE_IDS } from "./CenterMap";

const TOPIC = [
  "Unterschied Erwachsene / Kinder",
  "Gehrichtungen",
  "Durchschnitt der Passanten pro Wetterbedingung",
];

export const SidebarFullData = ({ filter, setFilter }) => {
  const [topic, setTopic] = React.useState(TOPIC[0]);

  const handleChangeTopic = (event) => {
    setTopic(event.target.name);
  };

  React.useEffect(() => {
    setFilter((prev) => ({
      ...prev,
      topics: [topic],
    }));
  }, [topic, setFilter]);

  return (
    <aside className="sidebar">
      <h2>Filter</h2>

      <div className="filter-box themen-auswahl">
        <Typography className="filter-title">Themenauswahl</Typography>

        {TOPIC.map((t) => (
          <FormControlLabel
            key={t}
            label={t}
            control={
              <Radio
                size="small"
                name={t}
                checked={topic === t}
                onChange={handleChangeTopic}
                sx={{color: "#000", "&.Mui-checked": { color: "var(--accent)" },}}
              />
            }
          />
        ))}
      </div>
      <br />
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <Typography className="filter-title">Zonenauswahl</Typography>
          <Button size="small" disabled={filter.zones.length === ALLE_IDS.length}
                  onClick={() => setFilter((prev) => ({ ...prev, zones: ALLE_IDS }))} sx={{ color: 'var(--accent)' }}>
          Alle wählen
          </Button>
      </div>
      <CenterMap selected={filter.zones} setSelected={(zones) => setFilter((prev) => ({ ...prev, zones }))}/>
    </aside>
  );
};