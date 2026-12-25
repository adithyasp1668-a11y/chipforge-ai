import Analysis from "../components/verification/Analysis";
import { ShieldCheck } from "lucide-react";
import Copilot from "../components/ai-assistant/Copilot";
import { useState, useRef, useEffect } from "react";
import {
  Play,
  Save,
  Download,
  Upload,
  Bug,
  RotateCcw,
  Sparkles,
  Activity,
  ListChecks,
  Workflow,
  Terminal,
  FileCode2,
  SlidersHorizontal,
  CheckCircle2,
  Maximize2,
  Minimize2,
  Box,
  ChevronDown,
} from "lucide-react";
import { api, download } from "../services/api";
import { record } from "../store/history";
import type { Run } from "../types";
import Signals from "../components/waveform/Signals";
import Logic from "../components/schematic/Logic";
import Editor from "../components/editor/Editor";
import Tests from "../components/verification/Tests";
import Log from "../components/terminal/Log";
import Proposal from "../components/ai-assistant/Proposal";
import Panel from "../components/ui/Panel";
const tabs = [
    "Waveform",
    "Test results",
    "Schematic",
    "Formal & cells",
    "Tool log",
  ],
  icons = [Activity, ListChecks, Workflow, ShieldCheck, Terminal];
// Only choose a unique catalog match. Leave ambiguous instructions to Agnes.
function detectCircuit(prompt: string, names: string[]) {
  const normalize = (s: string) => s.toLowerCase()
    .replace(/[‐‑–—-]/g, " ")
    .replace(/\b(\d+)\s*bits?\b/g, "$1 bit")
    .replace(/\b4\s*(?:to|:)\s*1\b/g, "4:1")
    .replace(/\bmux\b/g, "multiplexer")
    .replace(/\b(?:dff|d\s*flip\s*flop)\b/g, "d flip flop")
    .replace(/\b101 (?:sequence )?detector(?: fsm)?\b/g, "101 detector fsm")
    .replace(/\s+/g, " ").trim();
  const text = normalize(prompt);
  if (/\b(?:not|instead|rather|except|avoid|down|asynchronous)\b/.test(text)) return;
  const widths = new Set(Array.from(text.matchAll(/\b(\d+) bit\b/g), m => m[1]));
  const matches = names.filter(name => {
    const normalized = normalize(name);
    const size = normalized.match(/^(\d+) bit (.+)$/);
    if (!size) return new RegExp("\\b" + normalized + "\\b").test(text);
    return widths.size === 1 && widths.has(size[1]) &&
      new RegExp("\\b" + size[2] + "\\b").test(text);
  });
  return matches.length === 1 ? matches[0] : undefined;
}

export default function Workspace({ cfg, project, setReport }: any) {
  const [name, choose] = useState(project?.name || "4-bit counter"),
    d = cfg.circuits[name];
  const [code, set] = useState(project?.code ?? d.code),
    [notes, note] = useState(project?.notes || ""),
    [source, origin] = useState(project ? "Saved project" : "Reference RTL");
  const [r, result] = useState<Run>(),
    [tab, view] = useState(0),
    [tb, bench] = useState(false),
    [full, expand] = useState(false);
  const [busy, wait] = useState(""),
    [error, err] = useState(""),
    [proposal, propose] = useState<any>(),
    [ai, meta] = useState<any>(),
    [status, review] = useState("Pending"),
    [save, saving] = useState(false),
    [title, label] = useState(project?.title || ""),
    [notice, tell] = useState("");
  const repairs = useRef<any[]>([]);
  const [revision, tick] = useState(0);
  const [brief, setBrief] = useState<any>();
  const file = useRef<HTMLInputElement>(null);
  const formalFail = r?.formal?.status === "Counterexample";
  const family = (n: string) => n.replace(/^\d+-bit /, "");
  const widths = Object.keys(cfg.circuits)
    .filter((n) => family(n) === family(name))
    .sort((a, b) => parseInt(a) - parseInt(b));
  function switchDesign(n: string) {
    setBrief(null);
    choose(n);
    label("");
    note("");
    replace(cfg.circuits[n].code, "Reference RTL");
  }
  const bad = r?.rows.find((a) => !a.ok),
    feedback =
      error ||
      (bad
        ? JSON.stringify(bad)
        : formalFail
          ? "Formal counterexample: " + r.formal.witness
          : "");
  function replace(s, from, a = null) {
    if (!a?.repair) repairs.current = [];
    tick((v) => v + 1);
    set(s);
    origin(from);
    meta(a);
    result(undefined);
    err("");
    review("Pending");
    bench(false);
    tell("");
    setReport(null);
  }
  function report(run, decision) {
    return {
      name,
      code,
      notes: ai?.instructions ?? notes,
      source,
      ai,
      extraction: brief,
      repairs: repairs.current.map((a) => ({ ...a })),
      spec: d.spec,
      run,
      decision,
    };
  }
  function decide(decision) {
    review(decision);
    setReport(report(r, decision));
    record({
      name,
      code,
      notes,
      source,
      decision,
      passed: r.passed,
      total: r.rows.length,
      ms: r.ms,
    });
  }
  const restricted = cfg.preview && code !== d.code && code !== d.faulty;
  async function run() {
    if (restricted) return;
    wait("Verifying…");
    err("");
    tell("");
    result(undefined);
    setReport(null);
    bench(false);
    review("Pending");
    try {
      const out = await api("verify", { name, code });
      if (ai?.repair)
        repairs.current[ai.repair - 1].result =
          out.passed + "/" + out.rows.length;
      result(out);
      view(0);
      setReport(report(out, "Pending"));
      record({
        name,
        code,
        notes,
        source,
        decision: "Tested",
        passed: out.passed,
        total: out.rows.length,
        ms: out.ms,
      });
    } catch (e) {
      if (ai?.repair) repairs.current[ai.repair - 1].result = e.message;
      err(e.message);
    } finally {
      wait("");
    }
  }
  useEffect(() => {
    run();
  }, []);
  useEffect(() => {
    if (ai?.repair) run();
  }, [ai]);
  const detected = detectCircuit(notes, Object.keys(cfg.circuits));
  const [auto, setAuto] = useState(true);
  const target = auto && detected !== name ? detected : undefined;
  async function generate(fix = false) {
    if (fix && repairs.current.length >= 3) return;
    const next = fix ? undefined : target;
    if (next && (source !== "Reference RTL" || code !== d.code || r || title) &&
        !window.confirm("Switch to " + next + "? This replaces the current editor and results. Cancel to keep them.")) return;
    wait("Asking Agnes…");
    tell("");
    try {
      const answer = await api("agnes", {
        name: next || name,
        request: notes,
        previous: next ? "" : code,
        code: fix ? code : "",
        failure: fix ? feedback.slice(0, 1700) : "",
      });
      if (fix)
        repairs.current.push({
          ...answer,
          previous: code,
          feedback,
          decision: "Pending",
        });
      if (next) {
        switchDesign(next);
        note(notes);
      }
      propose({ ...answer, repair: fix ? repairs.current.length : 0 });
    } catch (e) {
      if (fix)
        repairs.current.push({
          previous: code,
          feedback,
          decision: "Request failed",
          result: e.message,
        });
      tell(e.message);
    } finally {
      wait("");
    }
  }
  async function persist() {
    try {
      await api("projects", { title: title.trim() || name, name, code, notes });
      saving(false);
      tell("Version saved in Projects.");
    } catch (e) {
      tell(e.message);
    }
  }
  return (
    <>
      <div className="row heading">
        <div>
          <div className="kicker">DESIGN WORKSPACE</div>
          <h1>{title || name}</h1>
        </div>
        <span className="badge">
          {d.clock ? "Sequential" : "Combinational"}
        </span>
        <div className="right">
          {!cfg.preview && <Copilot
            key={revision + "-" + (r?.ms ?? error)}
            cfg={cfg}
            name={name}
            code={code}
            r={r}
            error={error}
            notes={notes}
            busy={!!busy}
            apply={(info) => {
              choose(info.name);
              setBrief(info);
              note(info.description);
              label("");
              replace(cfg.circuits[info.name].code, "Confirmed contract");
            }}
          />}
        </div>
        <button onClick={() => saving(true)}>
          <Save />
          Save
        </button>
        <button onClick={() => download("design.v", code)}>
          <Download />
          Export RTL
        </button>
        <button className="accent" disabled={!!busy || restricted} onClick={run}>
          <Play fill="currentColor" />
          {busy || "Run verification"}
        </button>
      </div>
      <div className={"layout " + (full ? "wide" : "")}>
        <aside>
          <div className="row">
            <SlidersHorizontal />
            <h3>Design inputs</h3>
          </div>
          <label>Circuit template</label>
          <div className="select">
            <Box />
            <select
              disabled={!!busy}
              value={name}
              aria-label="Circuit"
              onChange={(e) => switchDesign(e.target.value)}
            >
              {Object.keys(cfg.circuits).map((n) => (
                <option key={n}>{n}</option>
              ))}
            </select>
            <ChevronDown />
          </div>
          {widths.length > 1 && (
            <div className="row widths">
              <small>Width</small>
              {widths.map((n) => (
                <button
                  key={n}
                  disabled={!!busy}
                  aria-pressed={n === name}
                  onClick={() => switchDesign(n)}
                >
                  {parseInt(n)} bit
                </button>
              ))}
            </div>
          )}
          <p>{d.spec}</p>
          {d.hiddenFault && (
            <button
              disabled={!!busy}
              onClick={() => replace(d.hiddenFault, "Formal challenge")}
            >
              Load hidden fault
            </button>
          )}
          <details>
            <summary>Interface · {d.tests} checks</summary>
            <pre>{d.header}</pre>
            {d.requirements.join(" · ")}
          </details>
          <hr />
          {cfg.preview ? <div role="status">
            <h3>Public preview</h3>
            <p>Run a reference circuit or select Load bug to investigate a failure. Save and export your edits. AI and custom verification require owner approval.</p>
            {restricted && <strong>Save your edits before choosing Reset or Load bug to run checks.</strong>}
          </div> : <>
          <div className="row">
            <Sparkles color="#7655d6" />
            <h3>Agnes AI</h3>
            <small className="right">
              {cfg.online ? "Configured" : "Offline"}
            </small>
          </div>
          <textarea
            disabled={!!busy}
            maxLength={1500}
            value={notes}
            onChange={(e) => note(e.target.value)}
            placeholder="Add design instructions, e.g. use non-blocking assignments…"
            aria-label="Design instructions"
          />
          <label style={{display:"flex",alignItems:"center",gap:8}}>
            <input type="checkbox" style={{width:"auto"}} checked={auto} disabled={!!busy}
              onChange={e => setAuto(e.target.checked)} />
            Auto-select template
          </label>
          {target && <p role="status">Generate with <strong>{target}</strong>. Uncheck to keep {name}.</p>}
          <button
            disabled={!!busy}
            className="purple"
            onClick={() => generate()}
          >
            <Sparkles />
            Generate RTL
          </button>
          {feedback && (
            <button
              className="purple"
              disabled={!!busy || repairs.current.length >= 3}
              onClick={() => generate(true)}
            >
              Suggest a fix · {repairs.current.length}/3 used
            </button>
          )}
          </>}
          {!!repairs.current.length && (
            <div className="repair">
              <b>Repair history</b>
              {repairs.current.map((a, i) => (
                <div key={i}>
                  {i + 1}. {a.decision} {a.result}
                </div>
              ))}
              <button
                disabled={!!busy}
                onClick={() =>
                  replace(repairs.current[0].previous, "Restored original")
                }
              >
                Restore original
              </button>
            </div>
          )}
          {notice && <p role="status">{notice}</p>}
        </aside>
        <div className="editor">
          <div className="row files">
            <button className={!tb ? "file" : ""} onClick={() => bench(false)}>
              <FileCode2 />
              design.v
            </button>
            <button
              className={tb ? "file" : ""}
              disabled={!r}
              onClick={() => bench(true)}
            >
              testbench.v
            </button>
            <button
              className="right"
              title="Toggle focus mode"
              onClick={() => expand(!full)}
            >
              {full ? <Minimize2 /> : <Maximize2 />}
            </button>
          </div>
          <Editor
            key={tb ? "tb" : name}
            code={tb ? r?.tb : code}
            locked={tb || !!busy}
            edit={(s) => {
              if (!tb && s !== code) replace(s, "Edited");
            }}
          />
          <div className="row editorbar">
            <small>{tb ? "Generated testbench" : source}</small>
            <small>Verilog</small>
            {tb ? (
              <button className="right" onClick={() => download("tb.v", r.tb)}>
                Export testbench
              </button>
            ) : (
              <>
                <button
                  className="right"
                  disabled={!!busy}
                  onClick={() => replace(d.faulty, "Seeded bug")}
                >
                  <Bug />
                  Load bug
                </button>
                <button
                  disabled={!!busy}
                  onClick={() => replace(d.code, "Reference RTL")}
                >
                  <RotateCcw />
                  Reset
                </button>
                <input
                  hidden
                  ref={file}
                  type="file"
                  accept=".v,.sv"
                  onChange={async (e) => {
                    const f = e.target.files[0];
                    if (f) {
                      replace(await f.text(), "Imported");
                      file.current.value = "";
                    }
                  }}
                />
                <button disabled={!!busy} onClick={() => file.current.click()}>
                  <Upload />
                  Import
                </button>
              </>
            )}
          </div>
        </div>
      </div>
      {error && <pre className="bad">{error}</pre>}
      <section className="results">
        <div className="row tabs">
          {tabs.map((n, i) => {
            const Icon = icons[i];
            return (
              <button
                key={n}
                className={i === tab ? "selected" : ""}
                onClick={() => view(i)}
              >
                <Icon />
                {n}
              </button>
            );
          })}
          {r && (
            <>
              <small className="right">{r.ms} ms</small>
              <span className={bad || formalFail ? "bad" : "good"}>
                <CheckCircle2 />
                {r.passed}/{r.rows.length} passed
              </span>
            </>
          )}
        </div>
        {r && (
          <button className="proof" onClick={() => view(3)}>
            Formal · {r.formal.status} →
          </button>
        )}
        {bad && (
          <div className="bad">
            First mismatch · {bad.ns} ns · {bad.check} · expected {bad.expected}
            , observed {bad.actual}
          </div>
        )}
        {r ? (
          [
            <Signals r={r} />,
            <Tests r={r} />,
            <Logic r={r} />,
            <Analysis r={r} />,
            <Log r={r} />,
          ][tab]
        ) : (
          <p>{busy || "Run verification to inspect this revision."}</p>
        )}
        {r && (
          <div className="row review">
            Review · {status}
            <button className="right" onClick={() => decide("Rejected")}>
              Reject
            </button>
            <button
              disabled={!!bad || formalFail}
              onClick={() => decide("Approved")}
            >
              Approve RTL
            </button>
          </div>
        )}
      </section>
      {proposal && (
        <Proposal
          name={name}
          before={r}
          feedback={feedback}
          old={code}
          proposal={proposal}
          close={() => {
            if (proposal.repair)
              repairs.current[proposal.repair - 1].decision = "Discarded";
            propose(null);
          }}
          accept={(repairReport) => {
            if (proposal.repair)
              repairs.current[proposal.repair - 1].decision = "Accepted";
            replace(proposal.code, "Agnes proposal", {
              ...proposal,
              repairReport,
              instructions: notes,
              previous: code,
              feedback,
            });
            propose(null);
          }}
        />
      )}
      {save && (
        <Panel title="Save a version" close={() => saving(false)}>
          <input
            placeholder={name}
            aria-label="Project title"
            value={title}
            onChange={(e) => label(e.target.value)}
            maxLength={80}
          />
          <button onClick={persist}>Save version</button>
        </Panel>
      )}
    </>
  );
}
