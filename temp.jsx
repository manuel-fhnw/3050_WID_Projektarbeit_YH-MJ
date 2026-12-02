// Filter Jahr
const YEARS = ["2021", "2022", "2023", "2024", "2025"];

const [years, setYears] = React.useState(
  Object.fromEntries(YEARS.map((y) => [y, false])),
);

  const valuesYears = Object.values(years);
  const allCheckedYears = valuesYears.every(Boolean);
  const someCheckedYears = valuesYears.some(Boolean);

  const handleChangeYears = (event) => {
    const { name, checked } = event.target;
    setYears((prev) => ({ ...prev, [name]: checked }));
  };

  const handleAllYears = (event) => {
    setYears(Object.fromEntries(YEARS.map((y) => [y, event.target.checked])));
  };

    years: Object.keys(years).filter((y) => years[y]),


<Box className="filter-column">
  <Typography className="filter-subtitle">Jahr</Typography>

  <FormControlLabel
    label="Alle / Keine"
    control={
      <Checkbox
        size="small"
        checked={allCheckedYears}
        indeterminate={someCheckedYears && !allCheckedYears}
        onChange={handleAllYears}
      />
    }
  />
  <Box className="filter-children">
    {YEARS.map((year) => (
      <FormControlLabel
        key={year}
        label={year}
        control={
          <Checkbox
            size="small"
            name={year}
            checked={years[year]}
            onChange={handleChangeYears}
          />
        }
      />
    ))}
  </Box>
</Box>;

    <p>
      <b>Jahre:</b>{" "}
      {filter.years.length > 0 ? filter.years.join(", ") : "keine ausgewählt"}
    </p>
