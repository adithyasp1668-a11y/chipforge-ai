import RepairReview from "./RepairReview";
import Panel from "../ui/Panel";
import { useState } from "react";
export default function Proposal({ old, proposal, close, accept, name, before, feedback }: any) {
  const [split, toggle] = useState(false);
  return (
    <Panel
      title={
        proposal.repair
          ? "Repair proposal · " + proposal.repair + "/3"
          : "Review Agnes proposal"
      }
      close={close}
    >
      <p>
        {proposal.model} · {proposal.ms} ms ·{" "}
        {proposal.usage?.total_tokens ?? "Unknown"} tokens
      </p>
      {!!proposal.repair && <RepairReview {...{name, before, feedback, old, proposal, accept}} />}
      <button onClick={() => toggle(!split)}>
        {split ? "Highlighted changes" : "Side by side"}
      </button>
      {split ? (
        <div className="two">
          {[old, proposal.code].map((v, i) => (
            <div key={i}>
              <h3>{i ? "Proposed" : "Current"}</h3>
              <pre>{v}</pre>
            </div>
          ))}
        </div>
      ) : (
        <pre className="diff">
          {proposal.diff?.length
            ? proposal.diff.map((line, i) => (
                <span
                  key={i}
                  className={
                    line.startsWith("+")
                      ? "plus"
                      : line.startsWith("-")
                        ? "minus"
                        : line.startsWith("@@")
                          ? "line"
                          : ""
                  }
                >
                  {line || " "}
                </span>
              ))
            : "No changes to RTL."}
        </pre>
      )}
      {!proposal.repair && <button className="accent" onClick={() => accept()}>Accept into editor</button>}{" "}
      <button onClick={close}>Discard</button>
    </Panel>
  );
}
