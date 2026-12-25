# ChipForge AI

**A browser-based Verilog design and verification studio for students and hardware engineers**

[Open ChipForge AI](https://chipforge-ai-nnia.vercel.app/) · [90-second demo script](submission/Guide.md) · [Download the 40-second MP4](https://raw.githubusercontent.com/adithyasp1668-a11y/chipforge-ai/main/submission/Local-demo.mp4) · [Cloud architecture](docs/cloud.svg) · [Local architecture](docs/architecture.svg)

A 4-bit shift register passed all 34 sampled checks and still lost data when disabled. ChipForge found a failing sequence with Yosys. Students can inspect that sequence, compare a proposed Verilog repair with their code and see what changed before accepting it.

[![ChipForge workspace showing the RTL editor and verification results](docs/Studio.png)](submission/Local-demo.mp4)

[View the demo on GitHub](submission/Local-demo.mp4). The silent walkthrough shows the local verification tools. It contains no live AI calls.

## Try a failing design

Sign in with Google. Choose **4-bit counter**, select **Load bug** and run verification. Find the first clock edge where enable is low but the output changes. Select **Reset** and verify again. The reference design should pass 22 checks. Free Render services can take a minute or more to wake up.

Public preview allows reference designs and built-in Load bug examples. Approved accounts can also run custom RTL, try the hidden shift-register fault and request Agnes AI repairs. A repair must pass simulation and the supported formal check before the review dialog offers to apply it.

## How ChipForge checks a design

1. **Choose a contract.** Each circuit has a module interface, a behavior specification and a set of tests. The prompt matcher suggests a template when it finds one clear match. Review the selected interface before generating register-transfer level (RTL) code.
2. **Review the implementation.** Edit or import Verilog, load an example or ask Agnes to propose code. Inspect the highlighted changes or compare both versions side by side.
3. **Simulate.** Icarus Verilog runs the testbench. Python reference models compute the expected outputs independently. The results table shows the time, inputs and observed value of each mismatch.
4. **Check beyond the samples.** Verilator provides lint diagnostics. Yosys compares the circuit against reference RTL and can return a counterexample. Graphviz displays the synthesized logic. Review the scope of the formal result before approving a revision.
5. **Investigate and repair.** For approved accounts, Suggest a fix sends failure evidence to Agnes. The proposed revision runs through verification before replacing the editor contents. Inspect the first failing sample, request an explanation if needed, then apply a passing fix and rerun the checks.
6. **Keep the evidence.** Save a named snapshot, export RTL or download a report. A project snapshot stores the circuit, source and notes. Export waveforms and reports separately to keep a record of a particular run.

### Why 34 passing samples can miss a bug

In the 4-bit shift-register challenge, four enabled ones fill the register. On the next disabled clock edge the register should hold its value. The seeded fault clears it instead.

| Signal | Before the edge | Expected after | Faulty result |
|---|---|---|---|
| Output q with enable low | `1111` | `1111` | `0000` |

The simulated sequence misses that combination. A bounded formal search finds it. [Inspect the counterexample](docs/Counterexample.png).

## What the checker found

| Local experiment | Result |
|---|---:|
| Supported circuit configurations | 21 |
| Passing reference samples | 2,439 |
| Deliberately faulty variants that compiled | 22 of 22 |
| Faults caught by simulation | 21 of 22 |
| Faults caught with simulation and formal checks | 22 of 22 |

[Raw runs](benchmarks/results/checker-study.json) measure detection on seeded examples. AI repair accuracy and general correctness remain separate questions.

## Cloud architecture

![Vercel, Render, Firebase, Neon and Agnes](docs/cloud.svg)

Vercel forwards the browser's API requests to FastAPI. Firebase authenticates users. Neon stores design snapshots by account. The backend sends permitted circuits to a separate Render worker and checks access before calling Agnes.

Keep PUBLIC_PREVIEW=1 and populate ALLOWED_UIDS with trusted Firebase UIDs for the hosted preview. Keep DATABASE_URL and AGNES_API_KEY on the backend. WORKER_SECRET is shared only between the two Render services. The worker exposes GET /health and authenticated POST /verify. The browser never needs the worker secret.

**Code Red 2026 · Track 3 · Chip Design and Verification**  
[Challenge](https://www.codered26.xyz/tracks/track-3/problems/ps-1) · [Demo](docs/DEMO.md) · [Firebase](docs/FIREBASE.md) · [Testing](docs/TESTING.md) · [Submission](submission/Guide.md)

## Repository map

| Directory | Purpose |
|---|---|
| [frontend/src](frontend/src) | React workspace, CodeMirror editor, login, waveforms, project history and reports |
| [backend/app](backend/app) | FastAPI routes, Firebase sessions, Agnes requests and database access |
| [eda-runner](eda-runner) | Separate process that runs the hardware design tools |
| [verification](verification) | Circuit contracts, Python references, input sequences and tests |
| [benchmarks](benchmarks) | Reproducible fault study and optional model evaluation |
| [submission](submission) | Presentation, recorded walkthrough and judging guide |

## Run on Windows

Start Docker Desktop in Linux containers mode. Use a recent Docker Compose v2 with --wait support. Install Node 24 and Python 3, open the cloned repository in VS Code and run the following in PowerShell from the directory containing docker-compose.yml.

```powershell
$env:WORKER_SECRET = python -c "import secrets; print(secrets.token_hex(32))"
npm --prefix frontend ci
npm --prefix frontend run build
docker compose up -d --build --wait --wait-timeout 180
Start-Process "http://127.0.0.1:8081"
```

Keep the same PowerShell session for subsequent commands. The first image build needs internet access. Allow time for Debian packages. If an older ChipForge instance owns port 8081, stop that instance first. Use a new extraction directory. The final release needs no earlier updates.

**Quick demo.** With no .env, select Open local demo. This is a shared local workspace with no password protection. Choose 4-bit shift register, Load hidden fault, then Run verification. Look for 34/34 and a counterexample in Formal & cells. Approval should be unavailable. Reset and test again.

**Real login.** Follow [Firebase setup](docs/FIREBASE.md) for accounts, password resets and private project lists. Set AUTH_MODE=firebase before allowing other users. The app does not ship with a Firebase tenant, Agnes credit or credentials.

**Live Agnes AI.** From the same PowerShell session, enter a fresh key at the hidden prompt. Never put a real key on a command line or in source control.

```powershell
$secret = Read-Host "Replacement Agnes API key" -AsSecureString
$env:AGNES_API_KEY = [System.Net.NetworkCredential]::new("", $secret).Password
docker compose up -d --wait
```

Reopen the studio. Generate RTL, inspect the proposal and accept it into the editor. Run verification. “Agnes configured” means a key exists. An actual proposal confirms API access. All model features use AGNES_MODEL, default agnes-3.0-flash, through the [Agnes chat endpoint](https://wiki.agnes-ai.com/en/docs/quickstart). Requirements and tutoring send relevant input, RTL, diagnostics and sampled evidence. Use permitted data. Repair offers up to three reviewed attempts. API errors require manual retry. Review billing before using a paid feature.

## Configuration and access

| Setting | Where it belongs | Purpose |
|---|---|---|
| `WORKER_SECRET` | Backend and runner | Use the same random secret on both services. |
| `WORKER` | Backend | Set to the runner HTTPS URL ending in `/verify`. Compose sets the local address. |
| `AUTH_MODE`, `FIREBASE_PROJECT_ID`, `FIREBASE_WEB_API_KEY` | Backend | Set mode to `firebase` for hosted accounts. Enable Google in Firebase and authorize the frontend domain. |
| `SECURE_COOKIE` | Backend | Set to `1` over HTTPS and `0` for local HTTP. |
| `PUBLIC_PREVIEW`, `ALLOWED_UIDS` | Backend | Use `1` for preview and list approved Firebase UIDs separated by commas. Keep this list populated when disabling preview. |
| `DATABASE_URL` | Backend | Neon PostgreSQL connection string. Without this variable, local deployments use SQLite. Existing SQLite data requires a separate migration. |
| `AGNES_API_KEY`, `AGNES_MODEL` | Backend | Enable generation and explanations. Each additional AI request may consume credits. |

Keep credentials out of Git, screenshots and browser bundles. The Firebase web configuration is visible to the browser by design. Only share RTL with Agnes when you have permission. Uploaded designs can contain confidential information.

## What runs locally

- React, TypeScript and CodeMirror in frontend/src. The browser can export Verilog, a deterministic testbench, VCD, SVG, JSON and a print-ready report.
- FastAPI in backend/app. SQLite stores saved snapshots. The browser keeps recent activity per account in tab session storage. Saved snapshots and downloads serve different purposes. Export your report before changing revisions.
- A separate worker in eda-runner runs Icarus, Verilator, Yosys and Graphviz. Verification includes 21 fixed configurations with Python reference models. The waveform shows scalar input transitions and sampled bus and output values.
- Yosys checks combinational equivalence and bounded sequential behavior. A bounded pass covers states 2–8 with the documented reset and clock assumptions. Inconclusive proofs and warnings require review. Physical timing, power, area and manufacturing readiness are outside this release.

![Services and evidence flow](docs/architecture.svg)

## Reproduce results

Follow [the test procedure](docs/TESTING.md). The packaged local study compares compilation, simulation and formal checking on deliberately faulty designs. It does not measure Agnes improvement. The optional live experiment compares a single proposal with one feedback retry and records failures, durations, usage and code. Download results from Benchmarks.

## Deployment and troubleshooting

The following commands apply to the local Docker Compose setup. See [deployment notes](docs/DEPLOYMENT.md). Do not expose the simulator to untrusted public submissions.

```powershell
docker compose ps
docker compose logs --tail 40
docker compose down
```

The named projects volume survives docker compose down. Avoid the -v flag if you need saved work. A restart ends active sessions. If generated code does not compile, read Tool log or the red compiler message, then ask Design assistant for diagnostics. Use Ctrl+Shift+R after updates.

## Development

Use Node 22.12+ or 24 for frontend changes. Run npm ci and npm run build in frontend. Run docker compose up -d --build --wait from the root. For hot reload, npm run dev proxies both /api and /auth to port 8081. The Docker images use Debian packages. Python dependencies for native development are in backend/requirements.txt. Native execution provides no container isolation. The GitHub Actions workflow runs builds, unit tests and local smoke tests without production credentials.

Website Link:https://chipforge-ai-nnia.vercel.app/
