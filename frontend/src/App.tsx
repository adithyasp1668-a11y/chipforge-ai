import { Access } from "./pages/Login";
import { createRoot } from "react-dom/client";
import { useState } from "react";
import {
  PanelsTopLeft,
  FolderOpen,
  History,
  ChartNoAxesColumn,
  FileText,
  CircleHelp,
} from "lucide-react";
import "@fontsource-variable/inter/index.css";
import "./style.css";
import Workspace from "./pages/Workspace";
import Dashboard from "./pages/Dashboard";
import Projects from "./pages/Projects";
import Reports from "./pages/Reports";
import Benchmarks from "./pages/Benchmarks";
import Landing from "./pages/Landing";
import { useApi } from "./hooks/useApi";
function App({ user, logout }: any) {
  const cfg = useApi("catalog"),
    [page, go] = useState(0),
    [project, load] = useState<any>(),
    [data, report] = useState();
  function open(v) {
    load({ ...v, id: Date.now() });
    go(0);
  }
  if (!cfg?.circuits) return <p>{cfg?.error || "Loading studio…"}</p>;
  return (
    <>
      <header className="row">
        <img width="34" src="/chip.svg" />
        <strong>
          ChipForge <em>AI</em>
        </strong>
        <nav>
          {["Workspace", "Projects", "History", "Benchmarks", "Reports"].map(
            (t, i) => {
              const I = [
                PanelsTopLeft,
                FolderOpen,
                History,
                ChartNoAxesColumn,
                FileText,
              ][i];
              return (
                <button
                  key={t}
                  className={page === i ? "active" : ""}
                  onClick={() => go(i)}
                >
                  <I />
                  {t}
                </button>
              );
            },
          )}
        </nav>
        <small className="right">
          <i className={cfg.online ? "online" : ""} />{" "}
          {user.preview ? "Public preview" : cfg.online ? "Agnes configured" : "Local mode"}
        </small>
        <button onClick={() => go(5)} title="Help">
          <CircleHelp />
        </button>
        <button title={user.email} onClick={logout}>
          Sign out
        </button>
      </header>
      <main>
        <div hidden={page !== 0}>
          <Workspace
            key={project?.id}
            cfg={{...cfg, preview: user.preview}}
            project={project}
            setReport={report}
          />
        </div>
        {
          [
            null,
            <Projects open={open} />,
            <Dashboard open={open} />,
            <Benchmarks />,
            <Reports data={data} />,
            <Landing start={() => go(0)} />,
          ][page]
        }
      </main>
    </>
  );
}
createRoot(document.getElementById("root")).render(<Access studio={App} />);
