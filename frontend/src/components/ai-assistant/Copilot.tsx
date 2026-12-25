import { useState } from "react";
import { api } from "../../services/api";
import Panel from "../ui/Panel";
import { Sparkles } from "lucide-react";

export default function Copilot({
  cfg,
  name,
  code,
  r,
  error,
  apply,
  notes,
  busy,
}: any) {
  const [open, show] = useState(false),
    [mode, select] = useState("brief"),
    [input, write] = useState(""),
    [brief, set] = useState<any>(),
    [pending, wait] = useState(false),
    [err, fail] = useState(""),
    [chat, append] = useState<any[]>([]),
    [index, seek] = useState(Math.max(0, r?.rows.findIndex((x) => !x.ok) ?? 0));
  const rows = r?.rows || [],
    sample = Math.min(index, Math.max(0, rows.length - 1));
  const snippet = rows.slice(Math.max(0, sample - 3), sample + 4);
  const modes = {
    brief: "Requirements",
    waveform: "Waveform",
    diagnostics: "Diagnostics",
    chat: "Ask Agnes",
  };
  function change(k) {
    select(k);
    write(k === "brief" ? brief?.description || notes : "");
    fail("");
  }
  async function send() {
    wait(true);
    fail("");
    try {
      if (mode === "brief") {
        const info = await api("extract", { description: input });
        set({ ...info, description: input });
      } else {
        const evidence = JSON.stringify({
          notes,
          compiler: error || r?.warnings || "No diagnostics available",
          summary: r?.checks,
          selected: rows[sample],
          sampleWindow: snippet,
          firstFailure: rows.find((a) => !a.ok),
          cells: r?.stats,
        }).slice(0, 12000);
        const response = await api("assistant", {
          name,
          code,
          evidence,
          mode,
          question: input,
          history: JSON.stringify(chat.slice(-3)).slice(-4500),
        });
        append([...chat, { question: input || modes[mode], ...response }]);
        write("");
      }
    } catch (e) {
      fail(e.message);
    } finally {
      wait(false);
    }
  }
  const match = cfg.circuits[brief?.name];
  return (
    <>
      <button
        className="copilot"
        disabled={busy}
        onClick={() => {
          show(true);
          change(
            error
              ? "diagnostics"
              : r?.rows.some((x) => !x.ok)
                ? "waveform"
                : "brief",
          );
        }}
      >
        <Sparkles />
        Design assistant
      </button>
      {open && (
        <Panel title="Design assistant" close={() => show(false)}>
          <div className="row assist-tabs">
            {Object.entries(modes).map(([k, v]) => (
              <button
                key={k}
                disabled={pending}
                className={mode === k ? "accent" : ""}
                onClick={() => change(k)}
              >
                {v}
              </button>
            ))}
          </div>
          <p>
            {mode === "brief"
              ? "Describe your circuit. Review the extracted details and answer any questions by editing the description."
              : "Agnes receives this RTL revision, nearby samples, diagnostics and recent questions. Its answers are suggestions."}
          </p>
          {mode === "waveform" &&
            (rows.length ? (
              <>
                <label>Inspect sample · {rows[sample].ns} ns</label>
                <input
                  type="range"
                  min={0}
                  max={rows.length - 1}
                  value={sample}
                  onChange={(e) => seek(+e.target.value)}
                />
                <pre>
                  {snippet
                    .map(
                      (a) =>
                        a.ns +
                        " ns   " +
                        JSON.stringify(a.inputs) +
                        "   expected " +
                        a.expected +
                        "   q " +
                        a.actual,
                    )
                    .join("\n")}
                </pre>
              </>
            ) : (
              <p>Run verification to capture a waveform.</p>
            ))}
          {mode === "diagnostics" && (
            <pre>
              {error || r?.warnings || "No diagnostics in this revision."}
            </pre>
          )}
          {mode !== "brief" &&
            chat
              .slice()
              .reverse()
              .map((a, i) => (
                <article className="answer" key={i}>
                  <b>{a.question}</b>
                  <p>{a.text}</p>
                  <small>
                    {a.model} · {a.ms} ms · {a.usage?.total_tokens ?? "Unknown"}{" "}
                    tokens
                  </small>
                </article>
              ))}
          <textarea
            aria-label="Assistant input"
            disabled={pending}
            maxLength={mode === "brief" ? 1500 : 1200}
            placeholder={
              mode === "brief"
                ? "Design a counter with an enable input…"
                : "Ask a follow-up question…"
            }
            value={input}
            onChange={(e) => write(e.target.value)}
          />
          <button
            className="purple"
            disabled={
              pending ||
              (!input.trim() && ["brief", "chat"].includes(mode)) ||
              (mode === "waveform" && !r) ||
              (mode === "diagnostics" && !error && !r?.warnings)
            }
            onClick={send}
          >
            {pending
              ? "Asking Agnes…"
              : mode === "brief"
                ? "Analyze requirements"
                : mode === "waveform"
                  ? "Explain waveform"
                  : mode === "diagnostics"
                    ? "Explain diagnostics"
                    : "Send question"}
          </button>
          {err && (
            <p role="alert" className="bad">
              {err}
            </p>
          )}
          {mode === "brief" && brief && (
            <article className="answer">
              <h3>{brief.summary}</h3>
              <p>
                {Object.entries(brief.parameters)
                  .map(([k, v]) => k + " · " + v)
                  .join("   |   ")}
              </p>
              {brief.questions.map((q, i) => (
                <p key={i} className="bad">
                  {q}
                </p>
              ))}
              {match ? (
                <>
                  <b>Proposed contract · {brief.name}</b>
                  <p>{match.spec}</p>
                  <pre>{match.header}</pre>
                  <button
                    disabled={
                      pending ||
                      brief.description !== input ||
                      brief.questions.length > 0
                    }
                    className="accent"
                    onClick={() => {
                      apply(brief);
                      show(false);
                    }}
                  >
                    Confirm and load reference
                  </button>
                  <p>
                    Replaces editor contents. Save your current design first,
                    then use Generate RTL after confirmation.
                  </p>
                </>
              ) : (
                <p className="bad">
                  {brief.conflict ||
                    "No unique supported circuit. Add more detail or choose a supported template."}
                </p>
              )}
            </article>
          )}
        </Panel>
      )}
    </>
  );
}
