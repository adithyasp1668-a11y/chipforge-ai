import Analysis from "../components/verification/Analysis";
import { download } from "../services/api";
import Signals from "../components/waveform/Signals";
import Tests from "../components/verification/Tests";
export default function Reports({ data }: any) {
  return (
    <section>
      <h1>Verification report</h1>
      {!data ? (
        <p>Verify a design in the workspace first.</p>
      ) : (
        <>
          <h2>
            {data.name} · {data.run.passed}/{data.run.rows.length} passed
          </h2>
          <p>{data.spec}</p>
          <p>
            {data.source} · {data.decision} · {data.run.ms} ms · Sampled outputs
            only
          </p>
          {data.ai && (
            <p>
              {data.ai.model} · {data.ai.ms} ms ·{" "}
              {JSON.stringify(data.ai.usage)}
            </p>
          )}
          <button onClick={() => download("verification.json", data)}>
            Export JSON
          </button>{" "}
          <button onClick={() => window.print()}>Print / Save PDF</button>
          {data.ai?.repairReport && <>
            <h3>Repair evidence</h3>
            <p>{data.ai.repairReport.before} → {data.ai.repairReport.after}</p>
            {data.ai.repairReport.analysis && <p style={{whiteSpace:"pre-wrap"}}>Agnes review · {data.ai.repairReport.analysis}</p>}
          </>}
          <h3>Tested revision</h3>
          {data.ai && (
            <p>
              Instructions · {data.notes || "Use the specified interface"}
              <br />
              {data.ai.feedback && "Repair evidence · " + data.ai.feedback}
            </p>
          )}
          <pre>{data.code}</pre>
          <h3>Waveform excerpt</h3>
          <Signals r={data.run} />
          <p>
            Scalar inputs show transitions. Outputs are sampled every 10 ns. The
            JSON download includes full VCD data.
          </p>
          <h3>Tool diagnostics</h3>
          <pre>{data.run.warnings || "No warnings reported."}</pre>
          <Analysis r={data.run} />
          <h3>Requirement checks</h3>
          <Tests r={data.run} />
        </>
      )}
    </section>
  );
}
