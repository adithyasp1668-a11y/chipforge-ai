# ChipForge AI

A student can write a shift register that passes 34 tests yet loses its value when disabled. ChipForge compares Verilog with a reference, shows the failing behavior, and lets the engineer review an Agnes AI correction before testing again.

**Code Red 2026 · Track 3 · Chip Design and Verification**  
[Challenge](https://www.codered26.xyz/tracks/track-3/problems/ps-1) · [Demo](docs/DEMO.md) · [Firebase](docs/FIREBASE.md) · [Testing](docs/TESTING.md) · [Submission](submission/Guide.md)

![ChipForge workspace](docs/Studio.png)

## Run on Windows

Start Docker Desktop in Linux containers mode. Use a recent Docker Compose v2 with --wait support. Extract the complete archive, open its chipforge-ai folder in VS Code and run the following in PowerShell from the directory containing docker-compose.yml.

```powershell
docker compose up -d --build --wait --wait-timeout 180
Start-Process "http://127.0.0.1:8081"
```

The React build is included. The first image build needs internet access. Allow time for Debian packages. If an older ChipForge instance owns port 8081, stop that instance first. Use a new extraction directory. The final release needs no earlier updates.

**Quick demo.** With no .env, select Open local demo. This is a shared local workspace with no password protection. Choose 4-bit shift register, Load hidden fault, then Run verification. Look for 34/34 and a counterexample in Formal & cells. Approval should be unavailable. Reset and test again.

**Real login.** Follow [Firebase setup](docs/FIREBASE.md) for accounts, password resets and private project lists. Set AUTH_MODE=firebase before allowing other users. The app does not ship with a Firebase tenant, Agnes credit or credentials.

**Live Agnes AI.** From the same PowerShell session, enter a fresh key at the hidden prompt. Never put a real key on a command line or in source control.

```powershell
$secret = Read-Host "Replacement Agnes API key" -AsSecureString
$env:AGNES_API_KEY = [System.Net.NetworkCredential]::new("", $secret).Password
docker compose up -d --wait
```

Reopen the studio. Generate RTL, inspect the proposal and accept it into the editor. Run verification. “Agnes configured” means a key exists. An actual proposal confirms API access. All model features use AGNES_MODEL, default agnes-3.0-flash, through the [Agnes chat endpoint](https://wiki.agnes-ai.com/en/docs/quickstart). Requirements and tutoring send relevant input, RTL, diagnostics and sampled evidence. Use permitted data. Repair offers up to three reviewed attempts. API errors require manual retry. Review billing before using a paid feature.

## What runs locally

- React, TypeScript and CodeMirror in frontend/src. The browser can export Verilog, a deterministic testbench, VCD, SVG, JSON and a print-ready report.
- FastAPI in backend/app. SQLite stores saved snapshots. The browser keeps recent activity per account in tab session storage. Saved snapshots and downloads serve different purposes. Export your report before changing revisions.
- A separate worker in eda-runner runs Icarus, Verilator, Yosys and Graphviz. Verification includes 21 fixed configurations with Python reference models. The waveform shows scalar input transitions and sampled bus and output values.
- Yosys checks combinational equivalence and bounded sequential behavior. A bounded pass covers states 2–8 with the documented reset and clock assumptions. Inconclusive proofs and warnings require review. Physical timing, power, area and manufacturing readiness are outside this release.

![Services and evidence flow](docs/architecture.svg)

## Reproduce results

Follow [the test procedure](docs/TESTING.md). The packaged local study compares compilation, simulation and formal checking on deliberately faulty designs. It does not measure Agnes improvement. The optional live experiment compares a single proposal with one feedback retry and records failures, durations, usage and code. Download results from Benchmarks.

## Deployment and troubleshooting

This is a private, single-host engineering prototype. See [deployment notes](docs/DEPLOYMENT.md). Do not expose the simulator to untrusted public submissions.

```powershell
docker compose ps
docker compose logs --tail 40
docker compose down
```

The named projects volume survives docker compose down. Avoid the -v flag if you need saved work. A restart ends active sessions. If generated code does not compile, read Tool log or the red compiler message, then ask Design assistant for diagnostics. Use Ctrl+Shift+R after updates.

## Development

Use Node 22.12+ or 24 for frontend changes. Run npm ci and npm run build in frontend. Run docker compose up -d --build --wait from the root. For hot reload, npm run dev proxies both /api and /auth to port 8081. The Docker images use Debian packages. Python dependencies for native development are in backend/requirements.txt. Native execution provides no container isolation. The GitHub Actions workflow runs builds, unit tests and local smoke tests without production credentials.
