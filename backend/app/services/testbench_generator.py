def bench(d):
    names = list(d["inputs"])
    lines = ["`timescale 1ns/1ps", "module tb;"]
    if d["clock"]:
        lines.append("reg clk = 0;")
    for k, w in d["inputs"].items():
        lines.append(f"reg [{w-1}:0] {k};")
    lines += [
        f"wire [{d['width']-1}:0] q;",
        "dut u(.*);",
        "initial begin",
        '  $dumpfile("wave.vcd"); $dumpvars(0,tb);',
    ]
    for v, _, _ in d["tests"]:
        lines.append("  " + " ".join(f"{k}={x};" for k, x in zip(names, v)))
        lines.append(
            "  "
            + ("#5 clk=1; #1;" if d["clock"] else "#6;")
            + ' $display("ROW %0d",q); #4;'
            + (" clk=0;" if d["clock"] else "")
        )
    return "\n".join(lines + ["  $finish;", "end", "endmodule"])
