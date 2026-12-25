import json
from .schematic import schematic


def synthesize(p, run):
    run(
        "yosys",
        "-q",
        "-p",
        "read_verilog -sv design.v; hierarchy -check -top dut; proc; write_json before.json; opt; check -assert; write_json net.json; show -format dot -prefix graph dut",
    )
    cells = json.loads((p / "net.json").read_text())["modules"]["dut"]["cells"]
    from collections import Counter

    stats = dict(Counter(x["type"] for x in cells.values()))
    before = json.loads((p / "before.json").read_text())["modules"]["dut"]["cells"]
    return schematic(run), stats, dict(Counter(x["type"] for x in before.values()))
