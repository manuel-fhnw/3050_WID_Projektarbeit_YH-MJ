
import { useEffect, useRef } from "react";
import embed from "vega-embed";   

export const VegaChart = ({ spec, data, name }) => {
  const container = useRef(null);  
  const view = useRef(null);        
  const latest = useRef(data);      
  latest.current = data;            

  // ---------------------------------------------------------------------------
  // Effekt 1: Chart zeichnen. Läuft nur, wenn sich `spec` oder `name` ändern
  // ---------------------------------------------------------------------------
  useEffect(() => {
    if (!spec) return; 

    let result;         

    const startSpec = {
      ...spec,
      datasets: { ...spec.datasets, [name]: latest.current ?? [] },
    };

    embed(container.current, startSpec, { actions: false })  
      .then((res) => {
        result = res;
        view.current = res.view;
      });

    return () => {
      result?.finalize();
      view.current = null;
    };
  }, [spec, name]);

  // ---------------------------------------------------------------------------
  // Effekt 2: Daten tauschen. Läuft bei jeder Änderung von `data`.
  // Der Chart bleibt bestehen; Vega aktualisiert nur Balken und Achsen.
  // ---------------------------------------------------------------------------
  useEffect(() => {
    if (view.current && data) {
      view.current
        .data(name, data) 
        .runAsync();    
    }
  }, [data, name]);

  return <div ref={container} style={{ width: "100%" }} />;
};
