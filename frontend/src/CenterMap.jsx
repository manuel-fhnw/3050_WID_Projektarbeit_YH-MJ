import { MapContainer, TileLayer, GeoJSON, useMap } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import Fab from "@mui/material/Fab";
import HomeIcon from "@mui/icons-material/Home";

import flaechen from "./data/hystreet_locations.json";

const zuerich = [47.3725, 8.5392];
const zoom = 15;

export const ALLE_IDS = flaechen.features.map((f) => f.properties.hystreet_location_id,);

const HomeButton = () => {
  const map = useMap();

  const handleHome = () => {map.flyTo(zuerich, zoom, { duration: 1 });};

  return (
    <Fab aria-label="Zur Startseite" size="small" onClick={handleHome} onMouseDown={(e) => e.stopPropagation()} onDoubleClick={(e) => e.stopPropagation()}
      sx={{position: "absolute", top: 15, right: 15, zIndex: 1000, backgroundColor: "var(--accent)", color: "#fff",
        "&:hover": {backgroundColor: "var(--accent)", filter: "brightness(0.9)",}, }}
    >
      <HomeIcon />
    </Fab>
  );
};

export const CenterMap = ({selected, setSelected, width = 250, height = 450,
  selectable = true,}) => {const toggle = (id) =>setSelected(
      selected.includes(id) ? selected.filter((x) => x !== id) : [...selected, id],);

  return (
    <div className="map-box" style={{ width, height }}>
      <MapContainer center={zuerich} zoom={zoom} minZoom={10} maxZoom={18} style={{ height: "100%", width: "100%" }}>
        <TileLayer
          url="https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-grau/default/current/3857/{z}/{x}/{y}.jpeg"
          attribution='&copy; <a href="https://www.swisstopo.admin.ch">swisstopo</a>'
          opacity={0.4}
        />
        <GeoJSON key={selected.join(",")} data={flaechen} interactive={selectable}
          style={(f) => ({color: 'var(--accent)', weight: 2, fillOpacity: selected.includes(f.properties.hystreet_location_id) ? 0.6 : 0.1,})}
          onEachFeature={(f, layer) => {const id = f.properties.hystreet_location_id;
            if (selectable) {layer.on("click", () => toggle(id));}
            layer.bindTooltip(f.properties.name ?? "", {permanent: true, direction: id === 670 ? "left" : "right",
              className: selected.includes(id)? "zonen-label zonen-label--active" : "zonen-label",});}}
        />
        <HomeButton />
      </MapContainer>
    </div>
  );
};