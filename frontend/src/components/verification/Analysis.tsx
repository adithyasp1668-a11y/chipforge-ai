import type { Run } from "../../types";
export default function Analysis({ r }: { r: Run }) {
  const f = r.formal;
  const after =
    typeof r.stats === "object" ? (r.stats as Record<string, number>) : null;
  const keys = [
    ...new Set([...Object.keys(r.before), ...Object.keys(after || {})]),
  ].sort();
  const total = (counts: Record<string, number>) =>
    Object.values(counts).reduce((sum, n) => sum + n, 0);
  return (
    <div className="analysis">
      <div className="row">
        <h3>RTL equivalence</h3>
        <span
          className={
            f.status === "Counterexample"
              ? "bad"
              : f.status === "Inconclusive"
                ? "badge"
                : "good"
          }
        >
          {f.status}
        </span>
      </div>
      <p>{f.scope}</p>
      <p>
        Yosys compares q against the reference. Sequential checks assume
        synchronous rising-edge operation. Review clock wiring and lint
        separately.
      </p>
      {f.witness && (
        <details open>
          <summary>
            Counterexample · gold is reference, gate is candidate
          </summary>
          <pre>{f.witness}</pre>
        </details>
      )}
      <hr />
      <h3>Optimization comparison</h3>
      {after ? (
        <>
          <p>
            Generic RTL cells before and after Yosys opt for this design. Counts
            do not predict physical area or timing.
          </p>
          <table>
            <thead>
              <tr>
                <th>Cell</th>
                <th>Before</th>
                <th>After</th>
                <th>Change</th>
              </tr>
            </thead>
            <tbody>
              {[...keys, "Total"].map((key) => {
                const a =
                    key === "Total" ? total(r.before) : r.before[key] || 0,
                  b = key === "Total" ? total(after) : after[key] || 0;
                return (
                  <tr key={key}>
                    <td>{key}</td>
                    <td>{a}</td>
                    <td>{b}</td>
                    <td>
                      {b - a > 0 ? "+" : ""}
                      {b - a}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </>
      ) : (
        <pre>{String(r.stats)}</pre>
      )}
    </div>
  );
}
