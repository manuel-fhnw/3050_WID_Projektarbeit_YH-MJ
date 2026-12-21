import { useEffect, useState } from "react";
import { Typography, Checkbox, FormControlLabel, Button } from "@mui/material";
import { CenterMap, ALLE_IDS } from "./CenterMap";

export const DAYS = [
  "Montag",
  "Dienstag",
  "Mittwoch",
  "Donnerstag",
  "Freitag",
  "Samstag",
  "Sonntag",
];

export const SidebarQuestion = ({ filter, setFilter }) => {
  const [days, setDays] = useState(DAYS);

  const allCheckedDays = days.length === DAYS.length;
  const someCheckedDays = days.length > 0;

  const handleChangeDays = (event) => {
    const { name, checked } = event.target;
    setDays((prev) =>
      checked ? [...prev, name] : prev.filter((d) => d !== name),
    );
  };

  const handleAllDays = (event) => {
    setDays(event.target.checked ? DAYS : []);
  };

  useEffect(() => {
    setFilter((prev) => ({
      ...prev,
      days,
    }));
  }, [days, setFilter]);

  return (
    <aside className="sidebar">
      <h2>Filter</h2>

      <div className="filter-box day-selection">
        <Typography className="filter-title">Verwendete Wochentage</Typography>

        <FormControlLabel
          label="Alle / Keine"
          control={
            <Checkbox
              size="small"
              checked={allCheckedDays}
              indeterminate={someCheckedDays && !allCheckedDays}
              onChange={handleAllDays}
              sx={{
                color: "#000",
                "&.Mui-checked": { color: "var(--accent)" },
                "&.MuiCheckbox-indeterminate": { color: "var(--accent)" },
              }}
            />
          }
        />

        <div className="filter-children">
          {DAYS.map((day) => (
            <FormControlLabel
              key={day}
              label={day}
              control={
                <Checkbox
                  size="small"
                  name={day}
                  checked={days.includes(day)}
                  onChange={handleChangeDays}
                  sx={{
                    color: "#000",
                    "&.Mui-checked": { color: "var(--accent)" },
                  }}
                />
              }
            />
          ))}
        </div>
      </div>
      <br />

      <div className="zone-selection">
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
    </aside>
  );
};
