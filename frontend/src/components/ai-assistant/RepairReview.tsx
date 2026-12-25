import { useEffect, useState } from "react";
import { api, download } from "../../services/api";
import type { Run } from "../../types";

function summary(run?: Run) {
  if (!run) return "No completed simulation";
  return run.passed + "/" + run.rows.length + " checks · " + run.formal.status;
}

export default function RepairReview({name, old, proposal, before, feedback, accept}: any) {
  const [after, setAfter] = useState<Run>();
  const [error, fail] = useState("");
  const [attempt, retry] = useState(0);
  const [writing, wait] = useState(false);
  const [analysis, explain] = useState("");
  const [message, notify] = useState("");
  useEffect(() => {
    let active = true;
    const timer = setTimeout(() => {
      api("verify", { name, code: proposal.code })
        .then(run => { if (active) setAfter(run); })
        .catch(e => { if (active) fail(e.message); });
    }, 0);
    return () => { active = false; clearTimeout(timer); };
  }, [name, proposal.code, attempt]);

  const first = before?.rows.find(row => !row.ok);
  const sample = after?.rows.find(row => row.ns === first?.ns);
  const mismatch = after?.rows.find(row => !row.ok);
  const pass = after && after.rows.length > 0 && after.passed === after.rows.length &&
    !mismatch && ["Equivalent", "Bounded pass"].includes(after.formal.status);
  const report = {
    circuit: name, before: summary(before), after: error || summary(after),
    originalFailure: feedback, repairedSample: sample, remainingMismatch: mismatch,
    originalFormal: before?.formal, proposedFormal: after?.formal,
    warnings: after?.warnings, model: proposal.model,
  };
  async function diagnose() {
    wait(true);
    notify("");
    try {
      const response = await api("assistant", {
        name, code: old, mode: "diagnostics", history: "[]",
        evidence: JSON.stringify(report).slice(0, 5500) + "\nProposed diff (may be truncated)\n" +
          (proposal.diff || []).join("\n").slice(0, 6000),
        question: "Write a short engineering report. Explain the original failure, expected versus observed output if available, likely RTL cause, what changed, remaining risks and one next test. Separate measured evidence from hypotheses. A bounded check only covers its stated scope."
      });
      explain(response.text);
    } catch (e) { notify(e.message); }
    finally { wait(false); }
  }
  return <div style={{padding:16, background:"#f5f7ff", borderRadius:12, marginBottom:16, overflowWrap:"anywhere"}}>
    <h3>Repair verification</h3>
    <p>Original · {summary(before)}</p>
    <p role="status" className={pass ? "good" : after || error ? "bad" : ""}>
      Proposal · {error || (after ? summary(after) : "Running checks before acceptance…")}
    </p>
    {first ? <p>{first.check} at {first.ns} ns · Expected {first.expected} · Original {first.actual} · Proposed {sample?.actual ?? "—"}</p>
      : <p style={{whiteSpace:"pre-wrap"}}>{feedback}</p>}
    {after && <p>{after.formal.scope}</p>}
    {mismatch && <p className="bad">Still failing at {mismatch.ns} ns · Expected {mismatch.expected}, observed {mismatch.actual}</p>}
    {after?.formal.status === "Counterexample" && <pre>{after.formal.witness}</pre>}
    {error && <button disabled={writing} onClick={() => { fail(""); explain(""); notify(""); retry(attempt+1); }}>Retry verification</button>}
    {!!(after || error) && <>
      <button disabled={writing} onClick={diagnose}>{writing ? "Asking Agnes…" : "Explain with Agnes"}</button>{" "}
      <button onClick={() => download("repair-report.json", {...report, analysis, original:old, proposed:proposal.code})}>Download repair report</button>
      <p>Explanation sends RTL, changes and evidence to Agnes in one additional request.</p>
    </>}
    {message && <p role="alert">{message}</p>}
    {analysis && <p style={{whiteSpace:"pre-wrap"}}>{analysis}</p>}
    {pass && <button className="accent" disabled={writing} onClick={() => accept({...report, analysis})}>Apply fix and verify again</button>}
    {after && !pass && <p>Approval blocked. Keep your original RTL and review the remaining failures.</p>}
  </div>;
}
