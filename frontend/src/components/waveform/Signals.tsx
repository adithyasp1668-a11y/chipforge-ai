import { useState } from "react";
import { download } from "../../services/api";
import type { Run } from "../../types";
export default function Signals({ r }: { r: Run }) {
  const [count, zoom] = useState(16),
    [offset, slide] = useState(Math.max(0, r.rows.findIndex((a) => !a.ok) - 3)),
    [focus, set] = useState(0);
  const [base, radix] = useState(10),
    [hidden, hide] = useState<string[]>([]),
    [marker, mark] = useState<number | null>(null);
  const fmt = (v: any) =>
    Number.isFinite(Number(v))
      ? Number(v).toString(base).toUpperCase()
      : String(v);
  const start = Math.min(offset, Math.max(0, r.rows.length - count)),
    rows = r.rows.slice(start, start + count),
    w = 1060 / rows.length,
    cur = Math.min(focus, rows.length - 1);
  const all = r.signals
    .filter((s) => s.name === "clk" || s.name in rows[0].inputs)
    .sort((a, b) => Number(b.name === "clk") - Number(a.name === "clk"));
  const signals = all.filter((s) => !hidden.includes(s.name));
  function jump(i: number) {
    const left = Math.min(
      Math.max(0, i - 2),
      Math.max(0, r.rows.length - count),
    );
    slide(left);
    set(i - left);
  }
  const fails = r.rows.map((x, i) => (x.ok ? -1 : i)).filter((i) => i >= 0);
  return (
    <>
      <div className="row controls scope">
        <select
          aria-label="Display radix"
          value={base}
          onChange={(e) => radix(+e.target.value)}
        >
          <option value={10}>Decimal</option>
          <option value={16}>Hex</option>
          <option value={2}>Binary</option>
        </select>
        {all.map((s) => (
          <label key={s.name}>
            <input
              type="checkbox"
              checked={!hidden.includes(s.name)}
              onChange={() =>
                hide(
                  hidden.includes(s.name)
                    ? hidden.filter((x) => x !== s.name)
                    : [...hidden, s.name],
                )
              }
            />
            {s.name}
          </label>
        ))}
        <button onClick={() => jump(Math.max(0, start + cur - 1))}>
          Previous
        </button>
        <button
          onClick={() => jump(Math.min(r.rows.length - 1, start + cur + 1))}
        >
          Next
        </button>
        <button
          disabled={!fails.length}
          onClick={() => jump(fails.find((i) => i > start + cur) ?? fails[0])}
        >
          Next failure
        </button>
        <button onClick={() => mark(marker === null ? rows[cur].ns : null)}>
          {marker === null ? "Set marker" : "Clear marker"}
        </button>
        {marker !== null && <b>Δ {Math.abs(rows[cur].ns - marker)} ns</b>}
      </div>
      <div className="wave">
        <svg
          viewBox={"0 0 1200 " + (100 + signals.length * 31)}
          style={{
            maxHeight: "none",
            minWidth: base === 2 ? Math.max(800, rows.length * 160) : 840,
            width: "100%",
          }}
        >
          {rows.map((a, i) => (
            <g key={i} transform={"translate(" + (124 + i * w) + " 0)"}>
              <rect
                width={w}
                height="100%"
                fill={
                  a.ns === marker
                    ? "#d9e8ff"
                    : !a.ok
                      ? "#ffe8df"
                      : i === cur
                        ? "#fff2e9"
                        : "transparent"
                }
                stroke="#edf0f6"
              />
              <text x={7} y={16}>
                {a.ns} ns
              </text>
            </g>
          ))}
          {signals.map((s, i) => {
            const changes = s.events.filter(
              ([t]) => t <= 10 * (start + rows.length),
            );
            const y = i * 31 + 50,
              level = (v) => (v === "1" ? y - 15 : y);
            let val = "0",
              path = "";
            for (let [t, v] of changes) {
              if (t <= start * 10) val = v;
              else {
                if (!path) path = "M124 " + level(val);
                path += " H" + (124 + (t / 10 - start) * w) + " V" + level(v);
              }
            }
            return (
              <g key={i}>
                <text x="8" y={y - 3}>
                  {s.name}
                </text>
                {s.events.some((e) => e[1].length > 1) ? (
                  rows.map((a, k) => (
                    <text key={k} x={136 + k * w} y={y - 3}>
                      {fmt(a.inputs[s.name])}
                    </text>
                  ))
                ) : (
                  <path
                    d={(path || "M124 " + level(val)) + " H1184"}
                    stroke={["#5461d9", "#d56534", "#3373a9"][i % 3]}
                    fill="none"
                    strokeWidth="2"
                  />
                )}
              </g>
            );
          })}
          {["expected", "actual"].map((key, j) => (
            <g
              key={key}
              transform={
                "translate(0 " + (48 + (signals.length + j) * 31) + ")"
              }
            >
              <text x="8">{j ? "q · actual" : "q · expected"}</text>
              {rows.map((a, i) => (
                <g key={i} transform={"translate(" + (124 + i * w) + " -5)"}>
                  <path
                    d={
                      "M0 0 l5 -10 h" +
                      (w - 10) +
                      " l5 10 -5 10 h-" +
                      (w - 10) +
                      "Z"
                    }
                    fill={j ? "#e0f6ee" : "#f1f1ff"}
                    stroke={j ? "#16966b" : "#7973d8"}
                  />
                  <text x={w / 2} y={4} textAnchor="middle">
                    {fmt(a[key])}
                  </text>
                </g>
              ))}
            </g>
          ))}
          {rows.map((a, i) => (
            <rect
              key={i}
              x={124 + i * w}
              width={w}
              height="100%"
              fill="transparent"
              style={{ cursor: "crosshair" }}
              onClick={() => set(i)}
            />
          ))}
        </svg>
      </div>
      <div className="row controls">
        <b>{rows[cur].ns} ns</b> {rows[cur].check} · q = {fmt(rows[cur].actual)}{" "}
        <input
          aria-label="Pan waveform"
          type="range"
          min="0"
          max={Math.max(0, r.rows.length - count)}
          value={start}
          onChange={(e) => slide(+e.target.value)}
        />
        <button onClick={() => zoom(count === 16 ? 8 : 16)}>
          {count === 16 ? "Zoom in" : "Zoom out"}
        </button>
        <button onClick={() => download("wave.vcd", r.vcd)}>VCD ↓</button>
      </div>
    </>
  );
}
