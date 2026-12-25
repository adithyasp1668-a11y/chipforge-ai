import { download } from "../../services/api";
export default function Logic({ r }: any) {
  return (
    <>
      <p>Yosys RTL cells · {JSON.stringify(r.stats)}</p>
      {r.svg && (
        <>
          <button onClick={() => download("logic.svg", r.svg)}>
            Export SVG
          </button>
          <img
            width="100%"
            src={
              "data:image/svg+xml;charset=utf-8," + encodeURIComponent(r.svg)
            }
          />
        </>
      )}
    </>
  );
}
