# ChipForge AI · submission guide

## Abstract

Junior hardware designers can spend hours inspecting code that compiles but violates a requirement. ChipForge AI turns a supported design brief into a reviewable Verilog proposal through Agnes AI. Icarus simulates the circuit. An independent Python reference model checks each sample. Yosys compares the candidate with reference RTL and can find failures outside the simulated sequence. Engineers inspect differences, decide whether to run a proposed correction and export the evidence. In a local study, simulation caught 21 of 22 deliberately constructed logic faults. A bounded formal check exposed the remaining fault. The experiment measures the checker. Live AI benefits must be measured separately.

## Presenter checklist

- Open Pitch.html in a browser. Use the arrow keys and F11. The eight slides work offline. The [editable deck](https://chatgpt.com/space/page_36a0bafcb34c81919fe66b918ea8164f) is private to the creator's workspace. Use the local slides for judges without access.
- Follow [the live demo script](../docs/DEMO.md). The included Local-demo.mp4 is a silent, captioned walkthrough made from real browser captures of the local checker. It contains no live model calls. Record actual Agnes generation and a reviewed correction before submitting a live-AI demo.
- Include README, architecture, test inputs, baseline, timing, failures and price data. Run the optional live evaluation only with enough credits. Rehearse the API failure path. Never display a real key or password.
- Before publishing to a GitHub repository, review git status and staged filenames. Exclude .env, credentials, private designs, local databases and raw personal results. The bundled workflow runs local checks. Grant the judges access to the repository separately.

## Questions judges may ask

**Why separate the oracle from the AI?** A generated testbench can repeat a wrong assumption. Here fixed Python models compute expected outputs and a separate RTL reference supports equivalence checks.

**What did the extra formal check find?** After four enabled ones, the faulty shift register clears 1111 even on a disabled edge. The sampled trace never reached that state. A SAT search produced a witness.

**Does a bounded pass prove correctness?** It covers the stated clock and reset assumptions through step eight. A longer sequence may still fail. Neither physical timing nor fabrication has been validated.

**Can it handle arbitrary chips?** The studio verifies 21 contracts. Broader requirements need reviewed reference models and tests. Agnes interprets the request, but the selected interface defines acceptance.

**How would you measure user value?** Compare matched debugging tasks with and without the studio. Alternate task order, record time to the first correct fix, retries, costs and explanation quality. No user study is claimed.
