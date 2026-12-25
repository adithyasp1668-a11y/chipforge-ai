def compile_rtl(run):
    return run(
        "iverilog", "-Wall", "-g2012", "-s", "tb", "-o", "sim", "tb.v", "design.v"
    )
