
import { useEffect, useRef } from "react";
import embed from "vega-embed";
import { Button } from "@mui/material";
import DownloadIcon from "@mui/icons-material/Download";   

export const VegaChart = ({ spec, data, name, displayMode, fileName = "diagramm", title = "", selection = [],}) => {
  const container = useRef(null);  
  const view = useRef(null);        
  const latest = useRef(data);      
  const latestDisplayMode = useRef(displayMode);

  latest.current = data; 
  latestDisplayMode.current = displayMode;           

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

        if (latestDisplayMode.current) {
          res.view.signal("display_mode", latestDisplayMode.current).runAsync();}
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

  useEffect(() => {
    if (view.current && displayMode) {
      view.current.signal("display_mode", displayMode).runAsync();
    }
  }, [displayMode]);

  // ---------------------------------------------------------------------------
  // Download Grafik
  // ---------------------------------------------------------------------------
  const handleDownload = async () => {
    if (!view.current) return;

    const scale = 3; // Qualität: 2 = gut, 3 = sehr scharf (Druck)
    const chart = await view.current.toCanvas(scale);

    const pad = 24 * scale;
    const titleSize = 22 * scale;
    const lineSize = 15 * scale;
    const lineGap = 6 * scale;
    const font = (size, weight = "400") =>
      `${weight} ${size}px Roboto, Helvetica, Arial, sans-serif`;
    const maxWidth = chart.width;

    const measure = document.createElement("canvas").getContext("2d");
    measure.font = font(lineSize);
    const wrap = (text) => {
      const words = text.split(" ");
      const lines = [];
      let line = "";
      for (const word of words) {
        const test = line ? `${line} ${word}` : word;
        if (measure.measureText(test).width > maxWidth && line) {
          lines.push(line);
          line = word;
        } else {
          line = test;
        }
      }
      if (line) lines.push(line);
      return lines;
    };
    const footerLines = selection.flatMap(wrap);

    const titleHeight = title ? titleSize + pad : 0;
    const footerHeight = footerLines.length
      ? footerLines.length * (lineSize + lineGap) + pad
      : 0;

    const out = document.createElement("canvas");
    out.width = chart.width + 2 * pad;
    out.height = chart.height + titleHeight + footerHeight + 2 * pad;
    const ctx = out.getContext("2d");

    ctx.fillStyle = "#fff";
    ctx.fillRect(0, 0, out.width, out.height);
    ctx.textBaseline = "top";

    let y = pad;
    if (title) {
      ctx.fillStyle = "#00838f"; // var(--accent)
      ctx.font = font(titleSize, "700");
      ctx.fillText(title, pad, y);
      y += titleHeight;
    }

    ctx.drawImage(chart, pad, y);
    y += chart.height + pad;

    ctx.fillStyle = "#333";
    ctx.font = font(lineSize);
    footerLines.forEach((line) => {
      ctx.fillText(line, pad, y);
      y += lineSize + lineGap;
    });

    const link = document.createElement("a");
    link.href = out.toDataURL("image/png");
    link.download = `${fileName}.png`;
    link.click();
  };

  return (
    <div style={{ width: "100%" }}>
      <div ref={container} style={{ width: "100%" }} />
      <Button
        size="small"
        startIcon={<DownloadIcon />}
        onClick={handleDownload}
        sx={{ color: "var(--accent)", mt: 1 }}
      >
        Als PNG speichern
      </Button>
    </div>
  );
};