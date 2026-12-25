import re


def prove(p, run, d):
    # Keep the specification independent of the candidate.
    (p / "gold.v").write_text(d["code"].replace("module dut", "module golden", 1))
    bounds = ""
    if d["clock"]:
        bounds = "-seq 8 -prove-skip 1 "
        if "reset" in d["inputs"]:
            bounds += "-set-at 1 in_reset 1 "
    script = (
        "read_verilog -sv design.v gold.v; proc; memory; opt; "
        "miter -equiv -make_outputs -flatten golden dut proof; hierarchy -top proof; "
        "flatten; opt_clean; check -assert; sat -timeout 3 -show-inputs -show-outputs "
        + bounds
        + "-prove trigger 0 proof"
    )
    log = run("yosys", "-p", script)
    status = (
        "Equivalent"
        if "no model found: SUCCESS!" in log
        else "Counterexample" if "model found: FAIL!" in log else "Inconclusive"
    )
    if bounds and status == "Equivalent":
        status = "Bounded pass"
    return dict(
        status=status,
        scope=(
            (
                "8 SAT steps, compare states 2–8. One rising edge per step. "
                + (
                    "Reset asserted on step 1."
                    if "reset" in d["inputs"]
                    else "First state excluded."
                )
            )
            if bounds
            else "All binary input combinations against reference RTL."
        ),
        witness=(
            "\n".join(
                line
                for line in log.splitlines()
                if re.match(r"^\s*(?:\d+\s+)?\\(in_|gold_|gate_|trigger)", line)
            )
            if status == "Counterexample"
            else ""
        ),
    )
