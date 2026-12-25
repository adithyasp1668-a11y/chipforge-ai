import { useApi } from "../hooks/useApi";
import { download } from "../services/api";
export default function Benchmarks() {
  const j = useApi("benchmark");
  return (
    <>
      <h1>Benchmarks</h1>
      <p>
        The local suite checks whether a deliberately broken circuit fails. Only
        the live suite measures Agnes.
      </p>
      {j?.error ||
        ["local", "live"].map((k) => (
          <section key={k}>
            <h2>
              {k === "local"
                ? "Seeded fault detection"
                : "Agnes · single attempt vs one repair"}
            </h2>
            {j?.[k].length ? (
              <>
                <div className="row controls">
                  {k === "local" ? (
                    <>
                      <span className="good">
                        {
                          j[k].filter(
                            (x) => x.attempts[0].passed < x.attempts[0].total,
                          ).length
                        }{" "}
                        / {j[k].length} faults caught
                      </span>
                      <b>
                        {j[k]
                          .reduce((n, x) => n + x.attempts[1].passed, 0)
                          .toLocaleString()}{" "}
                        reference checks passed
                      </b>
                    </>
                  ) : (
                    <>
                      <b>{j[k].length} tasks</b>
                      <span>
                        {j[k].reduce((n, x) => n + x.attempts.length, 0)} API
                        attempts
                      </span>
                      {["Initial", "Final"].map((title, index) => (
                        <span key={title} className="badge">
                          {title} ·{" "}
                          {
                            j[k].filter((x) => {
                              const a = x.attempts.at(index ? -1 : 0);
                              return a.total && a.total === a.passed;
                            }).length
                          }{" "}
                          passing designs
                        </span>
                      ))}
                    </>
                  )}
                </div>
                <table>
                  <thead>
                    <tr>
                      <th>Circuit</th>
                      <th>{k === "local" ? "Faulty" : "Initial"}</th>
                      <th>{k === "local" ? "Reference" : "Final"}</th>
                      <th>Tool time</th>
                    </tr>
                  </thead>
                  <tbody>
                    {j[k].map(({ name, attempts: a }) => (
                      <tr key={name}>
                        <td>{name}</td>
                        {[a[0], a.at(-1)].map((v, i) => (
                          <td key={i}>{v.error || v.passed + "/" + v.total}</td>
                        ))}
                        <td>{a.at(-1).verification_ms ?? "—"} ms</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <button onClick={() => download(k + ".json", j[k])}>
                  Download results
                </button>
              </>
            ) : (
              <p>
                No live results yet. See README for the optional paid benchmark.
              </p>
            )}
          </section>
        ))}
    </>
  );
}
