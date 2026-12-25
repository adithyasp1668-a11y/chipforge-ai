# Three-minute demo

1. Open Workspace and select the counter. Expand Interface. A student must preserve the count while disabled, including after wraparound. A compile-only workflow misses functional bugs.
2. Choose Generate RTL. The contract is fixed. Ask for nonblocking assignments, review the Agnes proposal, accept, and click Run verification. Save a project snapshot. Show the model, test results and elapsed time on Reports. Keep API keys out of the recording.
3. Choose Load bug. Explain that this is a deliberately faulty variant. It compiles, but q advances when enable is low. At 26 ns the reference is 1 and the DUT produces 2. Show the failed Hold check and the waveform. Other mismatches include the effect of this earlier divergence.
4. Ask for a fix. Review the proposed RTL, accept and reverify. Show the actual pass count even if repair fails. Reset restores a known reference and must be described as a local fallback. Approve only after reviewing the evidence.
5. Show Yosys logic, the downloadable testbench, and the JSON report. In Benchmarks distinguish seeded bug detection from actual model evaluation. Cite live results only after running the optional experiment. Include failures, retries and billing data.
6. Demonstrate error handling by dropping the semicolon on a Verilog assignment. Run verification and inspect the compiler message. Reset before switching projects.

## Suggested slide outline

- User and bottleneck. Beginners can compile a counter with a broken enable.
- Workflow. Fixed interface, Agnes RTL, simulator, Python oracle, human review.
- Evidence. Show the first divergence, waveform and human-reviewed correction.
- Experiment. Single attempt vs one feedback retry on identical contracts.
- Limits. Fixed circuits, incomplete sequential coverage, tool warnings, charges, local prototype.
- Pilot. Test whether other students can find and correct a hidden hold error faster using the studio. Collect elapsed time and errors with consent.
