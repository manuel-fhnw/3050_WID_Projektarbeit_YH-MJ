import { useState, useEffect } from "react";
import "./App.css";
import { Header } from "./Header.jsx";
import { CenterHome } from "./CenterHome.jsx";
import { CenterQuestion } from "./CenterQuestion.jsx";
import { CenterFullData } from "./CenterFullData.jsx";
import { SidebarQuestion } from "./SidebarQuestion.jsx";
import { SidebarFullData } from "./SidebarFullData.jsx";
import { Impressum } from "./Impressum.jsx";
import { Footer } from "./Footer.jsx";
import { ALLE_IDS } from "./CenterMap.jsx";

function App() {
  // useEffect sorgt dafür, dass beim Refresh der Seite nicht zurück zum Home gesprungen wird
  const [page, setPage] = useState(() => localStorage.getItem("page") || "Home");
  useEffect(() => {
    localStorage.setItem("page", page);
  }, [page]);

  const [filter, setFilter] = useState({
    years: [],
    days: [],
    zones: ALLE_IDS,
    topics: [],
  });

  return (
    <div className="app">
      <Header page={page} setPage={setPage} />

      <div className="app__content">
        {page === "Home" && (
          <main>
            <CenterHome setPage={setPage} />
          </main>
        )}

        {page === "Fragestellung" && (
          <>
            <SidebarQuestion filter={filter} setFilter={setFilter} />
            <main>
              <CenterQuestion filter={filter} />
            </main>
          </>
        )}

        {page === "Ganzer Datensatz" && (
          <>
            <SidebarFullData filter={filter} setFilter={setFilter} />
            <main>
              <CenterFullData filter={filter} />
            </main>
          </>
        )}

        {page === "Impressum" && (
          <main>
            <Impressum />
          </main>
        )}
      </div>

      <Footer page={page} setPage={setPage} />
    </div>
  );
}

export default App;