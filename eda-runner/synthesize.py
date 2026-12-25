"""Recreate the exported circuit in an offline HDL toolchain."""

from subprocess import check_call

check_call(
    [
        "yosys",
        "-p",
        "read_verilog -sv design.v; hierarchy -check -top dut; proc; opt; check -assert; write_json net.json; show -format dot -prefix graph dut",
    ],
    timeout=15,
)
check_call(["dot", "-Tsvg", "graph.dot", "-o", "logic.svg"])
