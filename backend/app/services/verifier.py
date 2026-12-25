from .formal import prove
import json, os, re, subprocess, tempfile, time, urllib.request, urllib.error
from pathlib import Path
from itertools import product
from verification.reference_models.catalog import catalog
from verification.assertions.compare import compare
from .compiler import compile_rtl
from .testbench_generator import bench
from .simulator import simulate
from .synthesis import synthesize
from .lint_service import lint
from .waveform_parser import transitions


def verify(name, code):
    start = time.monotonic()
    d = catalog[name]
    if len(code) > 12000 or re.search(
        r'[`$\\"]|\b(initial|forever|while|repeat|force|import|bind|tb)\b', code
    ):
        raise ValueError(
            "Use simple synthesizable RTL only. Directives, system tasks and simulation constructs are disabled."
        )
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "design.v").write_text(code)
        tb = bench(d)
        (p / "tb.v").write_text(tb)

        def run(*args):
            with (p / "log").open("w") as log:
                r = subprocess.run(
                    [
                        "prlimit",
                        "--cpu=4",
                        "--as=805306368",
                        "--fsize=2097152",
                        "--core=0",
                        "--",
                        *args,
                    ],
                    cwd=p,
                    env={"PATH": os.environ["PATH"], "HOME": tmp},
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    timeout=7,
                )
            output = (p / "log").read_text(errors="replace")
            if r.returncode:
                raise ValueError(
                    output[:1600] or "Tool stopped or exceeded resource limits"
                )
            return output

        warnings = compile_rtl(run) + lint(run)
        rows = compare(d, simulate(run))
        try:
            formal = prove(p, run, d)
        except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
            formal = dict(status="Inconclusive", scope=str(exc)[-450:])
        before = {}
        svg = stats = ""
        try:
            svg, stats, before = synthesize(p, run)
        except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
            stats = str(exc)[:600]
        vcd = (p / "wave.vcd").read_text()
        return dict(
            rows=rows,
            formal=formal,
            before=before,
            tb=tb,
            vcd=vcd,
            signals=transitions(vcd),
            warnings=warnings,
            svg=svg,
            stats=stats,
            ms=round((time.monotonic() - start) * 1000),
            passed=sum(x["ok"] for x in rows),
        )
