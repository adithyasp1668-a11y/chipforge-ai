import type { Run } from "../../types";
export default function Tests({ r }: { r: Run }) {
  return (
    <>
      <div className="row controls">
        {Object.entries(r.checks).map(([key, v]) => (
          <span key={key} className={v.passed === v.total ? "good" : "bad"}>
            {key} {v.passed}/{v.total}
          </span>
        ))}
      </div>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {[
                "Time",
                "Requirement",
                "Inputs",
                "Expected",
                "Actual",
                "Result",
              ].map((x) => (
                <th key={x}>{x}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {[...r.rows]
              .sort((a, b) => Number(a.ok) - Number(b.ok))
              .map((a) => (
                <tr key={a.ns}>
                  <td>{a.ns} ns</td>
                  <td>{a.check}</td>
                  <td>{JSON.stringify(a.inputs)}</td>
                  <td>{a.expected}</td>
                  <td>{a.actual}</td>
                  <td>{a.ok ? "Pass" : "Fail"}</td>
                </tr>
              ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
