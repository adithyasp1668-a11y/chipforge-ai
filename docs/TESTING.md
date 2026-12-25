# Reproducible checks

## Local checker experiment

The included [results](../benchmarks/results/checker-study.json) cover 43 paired tool runs on Linux using Icarus 12, Verilator 5.032, Yosys 0.52 and Graphviz. Each design went through the same tool sequence. A compiled design passes the compile-only baseline. Simulation adds the independent Python sample checks. The combined method also rejects any Yosys counterexample.

| Group | Result |
|---|---|
| Reference designs | 21 passed all 2,439 sampled outputs and their stated equivalence checks |
| Intentionally faulty variants | 22 compiled, including one extra hidden fault |
| Simulation alone | 21 of 22 faults detected |
| Simulation and Yosys | 22 of 22 faults detected |
| Median local verification duration | 1,709 ms across 43 runs, excluding AI and network time |

The additional shift-register case was designed to expose a coverage gap. This small, selected suite cannot predict detection rates for real chip projects. The counterexample is a separate SAT trace, not a mismatch in the simulation waveform. The Benchmarks page shows the standard 21 variants. The extra case is under 4-bit shift register → Load hidden fault. The 8-step bound excludes the initial state and constrains reset at step one where present. Do not extrapolate to an infinite trace.

From the extracted root in PowerShell with Compose running, run the following.

```powershell
docker compose exec -T studio python3 -m unittest discover -s backend/tests
docker compose exec -T -w /app runner python3 -m unittest discover -s verification/test_suites
docker compose exec -T studio python3 -m benchmarks.checker_study
docker compose cp studio:/data/checker-study.json .\my-study.json
```

For a full HTTP smoke test, use a fresh local demo installation and run `python tests/smoke.py`. This requires a host Python interpreter. It deliberately waits twice for the tool rate limit. It checks unauthenticated access, bad HDL, all 21 correct and broken designs, artifacts, the extra fault and logout. No AI credits are used. The GitHub Actions workflow follows the same approach.

## Real Agnes evaluation

Before presenting, confirm access with one live generation. Check pricing at the [provider console](https://platform.agnes-ai.com/). The following commands use your configured key and may cost money. No production account key is bundled.

```powershell
docker compose exec -T studio python3 -m benchmarks.evaluate --live
docker compose exec -T studio python3 -m benchmarks.summarize
docker compose cp studio:/data/live.json .\my-live-results.json
```

The default suite runs the original eight contracts with up to 16 calls. Adding --all allows 21 tasks and up to 42 calls. Each contract's first generation is the baseline. A compiler error or failed sampled output allows one feedback retry. Both candidates use the same model, interface, reference and tool settings. API failures count as unsuccessful tasks. The metric is simulation pass rate. Check the separate formal status before approving anything. The experiment is automatic and never approves a design. It replaces the last live result file, so archive each run before repeating.

For a cost estimate append --input-price and --output-price with current dollar rates per million tokens to the summarize command. Divide total charges by successfully completed tasks for cost per success. Use the console as the authority for missing usage, caching, discounts and failed calls. Record elapsed time including retries. The release tests used no production Agnes or Firebase credentials. No live AI accuracy increase, inference latency or production bill is claimed.

## Firebase test procedure

The browser integration test uses the official Firebase CLI Authentication Emulator with a demo project. It never sends credentials to a hosted project. The test server redirects Identity Toolkit traffic only in that test process. The production backend always uses the HTTPS endpoint.

On a Linux development machine with Node, Chromium, Python dependencies and EDA tools installed, start these in separate terminals from the root.

1. `npx firebase-tools@14.22.0 emulators:start --only auth --project demo-chipforge` and wait for port 9099.
2. `python -m tests.emulator_server` on port 8095.
3. Install Python Playwright and run `python tests/firebase_browser.py`. Set CHROME to the browser binary if it is outside /usr/bin/chromium.

Checks cover creation, successful login, session cookie, logout, denial after logout, user isolation, saved project recovery, password reset request and mobile layout. Confirm actual reset email delivery and sign-in separately on your Firebase project.
