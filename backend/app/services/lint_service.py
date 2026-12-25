def lint(run):
    try:
        return run(
            "verilator",
            "--lint-only",
            "-Wall",
            "-Wno-fatal",
            "-Wno-DECLFILENAME",
            "--top-module",
            "dut",
            "design.v",
        )
    except (ValueError, FileNotFoundError) as exc:
        return str(exc)
