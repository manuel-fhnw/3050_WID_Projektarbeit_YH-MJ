import * as React from "react";
import { Typography, Radio, FormControlLabel } from "@mui/material";
import { CenterMap } from "./CenterMap";

const TOPIC = [
  "Unterschied Erwachsene / Kinder",
  "Gehrichtungen",
  "Durchschnitt der Passanten pro Wetterbedingung",
];

export const SidebarFullData = ({ setFilter }) => {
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
              />
            }
          />
        ))}
      </div>
      <br />
      <Typography className="filter-title">Zoneauswahl</Typography>
      <CenterMap setFilter={setFilter} />
    </aside>
  );
};