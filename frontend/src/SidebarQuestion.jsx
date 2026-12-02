import * as React from "react";
import { Typography, Checkbox, FormControlLabel } from "@mui/material";
import { CenterMap } from "./CenterMap";

const DAYS = [
  "Montag",
  "Dienstag",
  "Mittwoch",
  "Donnerstag",
  "Freitag",
  "Samstag",
  "Sonntag",
];

export const SidebarQuestion = ({ setFilter }) => {
  const [days, setDays] = React.useState(
    Object.fromEntries(DAYS.map((d) => [d, true])),
  );

  const valuesDays = Object.values(days);
  const allCheckedDays = valuesDays.every(Boolean);
  const someCheckedDays = valuesDays.some(Boolean);

  const handleChangeDays = (event) => {
    const { name, checked } = event.target;
    setDays((prev) => ({ ...prev, [name]: checked }));
  };

  const handleAllDays = (event) => {
    setDays(Object.fromEntries(DAYS.map((d) => [d, event.target.checked])));
  };

  React.useEffect(() => {
    setFilter((prev) => ({
      ...prev,
      days: Object.keys(days).filter((d) => days[d]),
    }));
  }, [days, setFilter]);

  return (
    <aside className="sidebar">
      <h2>Filter</h2>

      <div className="filter-box">
        <Typography className="filter-title">Verwendete Wochentage</Typography>
        <FormControlLabel
          label="Alle / Keine"
          control={
            <Checkbox
              size="small"
              checked={allCheckedDays}
              indeterminate={someCheckedDays && !allCheckedDays}
              onChange={handleAllDays}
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
                  checked={days[day]}
                  onChange={handleChangeDays}
                />
              }
            />
          ))}
        </div>
      </div>
      <br />
      <Typography className="filter-title">Zoneauswahl</Typography>
      <CenterMap setFilter={setFilter} />
    </aside>
  );
};
