import { useEffect, useState } from "react";
import { VegaChart } from "./VegaChart";
import daten from "./data/test_backend.json";

export const CenterQuestion = ({filter}) => (
  <div className="center">
    <h2>Fragestellung</h2>
    <p>In dieser Porjektarbeit wird folgende Fragestellung behandelt:</p>
    <h5>Wie verändert sich die durchschnittliche Passantenanzahl über die einzelnen Jahren?</h5>
    <br />
    <p>In der Seitenliste können die verwendeten Daten für die Berechnung der Anzahl Passanten verändert werden.<br />
      Die verschiedenen Zonen und Wochentage können ein und/oder ausgeschaltet werden.</p>
    <br />


    
    <p>
      <b>Wochentage:</b>{" "}
      {filter.days.length > 0 ? filter.days.join(", ") : "keine ausgewählt"}
    </p>

    <p>
      <b>Zonen (IDs):</b>{" "}
      {filter.zones.length > 0 ? filter.zones.join(", ") : "keine ausgewählt"}
    </p>
  </div>
)