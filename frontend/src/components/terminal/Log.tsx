export default function Log({ r }: any) {
  return (
    <pre>
      Icarus · {r.rows.length} samples · {r.ms} ms including tool checks{"\n"}
      {r.warnings || "No compiler or lint warnings."}
    </pre>
  );
}
