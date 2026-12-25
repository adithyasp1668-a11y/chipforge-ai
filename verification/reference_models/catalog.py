import json, os, re, subprocess, tempfile, time, urllib.request, urllib.error
from pathlib import Path
from itertools import product

catalog = {}


def add(name, spec, inputs, width, body, bug, tests, clock=False):
    ports = ", ".join(
        "input " + (f"[{w-1}:0] " if w > 1 else "") + k for k, w in inputs.items()
    )
    if clock:
        ports = "input clk, " + ports
    header = (
        f"module dut(\n    {ports},\n    output "
        + ("reg " if clock else "")
        + (f"[{width-1}:0] " if width > 1 else "")
        + "q\n);"
    )
    code = header + "\n\n" + body + "\n\nendmodule\n"
    catalog[name] = dict(
        spec=spec,
        header=header,
        inputs=inputs,
        width=width,
        clock=clock,
        code=code,
        faulty=code.replace(*bug),
        tests=list(tests),
    )


def sequence():
    q = 0
    for r, e in [(1, 1), (0, 1), (0, 0)] + [(0, 1)] * 17 + [(1, 0), (0, 0)]:
        q = 0 if r else (q + e) % 16
        yield [r, e], q, (
            "Reset" if r else "Hold" if not e else "Wrap" if not q else "Increment"
        )


add(
    "4-bit counter",
    "Build a 4-bit up counter. On rising clk, synchronous active-high reset clears q, otherwise increment when enable is high. Hold when disabled and wrap after 15.",
    dict(reset=1, enable=1),
    4,
    """always @(posedge clk) begin
    if (reset)
        q <= 4'b0000;
    else if (enable)
        q <= q + 1'b1;
end""",
    ("else if (enable)", "else"),
    sequence(),
    True,
)
for title, n, c in [("Full adder", 1, 1), ("Half adder", 1, 0), ("4-bit adder", 4, 1)]:
    inputs = dict(a=n, b=n)
    if c:
        inputs["cin"] = 1
    add(
        title,
        f"Add unsigned {n}-bit a and b"
        + (" plus carry input cin" if c else "")
        + ". Return the full result including carry in q.",
        inputs,
        n + 1,
        "assign q = a + b" + (" + cin" if c else "") + ";",
        (" + cin", "") if c else ("+", "^"),
        (
            (v, sum(v), "Sum and carry")
            for v in product(*(range(2**w) for w in inputs.values()))
        ),
    )
add(
    "XOR gate",
    "Output q high exactly when a and b differ.",
    dict(a=1, b=1),
    1,
    "assign q = a ^ b;",
    ("^", "|"),
    ((v, int(v[0] != v[1]), "Parity") for v in product(range(2), repeat=2)),
)
add(
    "4:1 multiplexer",
    "Select bit sel of data, with index 0 selecting the least significant bit.",
    dict(data=4, sel=2),
    1,
    "assign q = data[sel];",
    ("[sel]", "[0]"),
    (([d, s], d >> s & 1, "Select") for d, s in product(range(16), range(4))),
)
add(
    "D flip-flop",
    "Capture d into q at each rising edge of clk.",
    dict(d=1),
    1,
    "always @(posedge clk)\n    q <= d;",
    ("<= d", "<= ~d"),
    (([i], i, "Capture") for i in [0, 1, 1, 0, 0, 1]),
    True,
)
add(
    "4-bit ALU",
    "Unsigned 4-bit ALU with op 0 add, 1 subtract, 2 AND, 3 OR. Wrap modulo 16.",
    dict(a=4, b=4, op=2),
    4,
    """assign q = op == 0 ? a + b :
           op == 1 ? a - b :
           op == 2 ? a & b : a | b;""",
    ("a - b", "a + b"),
    (
        (
            [a, b, o],
            [a + b, a - b, a & b, a | b][o] % 16,
            ["Add", "Subtract", "AND", "OR"][o],
        )
        for a, b, o in product(range(16), range(16), range(4))
    ),
)

from .advanced import register

register(add)

# Extra negative control. This state is absent from the default shift trace.
shift = catalog["4-bit shift register"]
shift["hiddenFault"] = shift["code"].replace(
    "else if (enable)", "else if (q == 4'd15) q <= 0;\n    else if (enable)"
)
