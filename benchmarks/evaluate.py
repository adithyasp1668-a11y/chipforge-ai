"""Local mutation test or paid, opt-in Agnes comparison."""

from backend.app.services.agnes_service import agnes
from backend.app.utils.worker import verify
from verification.reference_models.catalog import catalog
import os, json, time
from pathlib import Path
import sys

live = "--live" in sys.argv
if live and not os.getenv("AGNES_API_KEY"):
    sys.exit("Set AGNES_API_KEY first")
results = []
for name, d in catalog.items():
    if live and "--all" not in sys.argv and len(results) >= 8:
        break
    entry = dict(name=name, spec=d["spec"], attempts=[])
    results.append(entry)
    failure = ""
    code = ""
    for i in range(2):
        started = time.monotonic()
        attempt = {}
        entry["attempts"].append(attempt)
        if live:
            try:
                attempt.update(agnes(name, d["spec"], code, failure))
            except Exception as e:
                attempt["elapsed_ms"] = round(1000 * (time.monotonic() - started))
                attempt["error"] = str(e)
                break
        else:
            attempt.update(code=d["faulty" if i == 0 else "code"])
        code = attempt["code"]
        try:
            out = verify(name, code)
            failure = next((x for x in out["rows"] if not x["ok"]), "")
            attempt.update(
                formal=out["formal"]["status"],
                passed=out["passed"],
                total=len(out["rows"]),
                verification_ms=out["ms"],
                first_failure=failure,
            )
            attempt["elapsed_ms"] = round(1000 * (time.monotonic() - started))
            if live and not failure:
                break
        except Exception as e:
            attempt["elapsed_ms"] = round(1000 * (time.monotonic() - started))
            failure = str(e)
            attempt["error"] = failure
    print(name, [a.get("passed", a.get("error")) for a in entry["attempts"]])
    target = Path(os.getenv("RESULTS", "benchmarks/results")).joinpath(
        "live.json" if live else "phase7.json"
    )
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps(results, indent=2))
    temp.replace(target)
if not live:
    for item in results:
        a, b = item["attempts"]
        assert a["passed"] < a["total"] and b["passed"] == b["total"]
