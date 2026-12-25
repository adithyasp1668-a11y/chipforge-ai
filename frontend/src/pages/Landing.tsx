export default function Landing({ start }: any) {
  return (
    <section>
      <h1>ChipForge AI</h1>
      <p>
        Choose a circuit and available bit width. Enter optional instructions and
        generate a proposal, or import trusted RTL matching the interface. Agnes
        receives your instructions and, during repair, your design and failure
        details.
      </p>
      <p>
        Run verification. Compare the waveform and test results, then review or
        revise. A pass covers only the tested vectors. Save before switching
        circuits.
      </p>
      <button className="accent" onClick={start}>
        Open workspace
      </button>
    </section>
  );
}
