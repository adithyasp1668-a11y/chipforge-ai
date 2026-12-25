def transitions(vcd):
    signals = {}
    depth = 0
    t = 0
    for line in vcd.splitlines():
        if line.startswith("$scope"):
            depth += 1
        elif line.startswith("$upscope"):
            depth -= 1
        elif line.startswith("$var") and depth <= 1:
            _, _, _, id, name, *_ = line.split()
            signals.setdefault(id, dict(name=name, events=[]))
        elif line.startswith("#"):
            t = int(line[1:]) / 1000
        elif line and line[0] in "01xz b" and line.strip():
            val, id = line[1:].split() if line.startswith("b") else (line[0], line[1:])
            if id in signals:
                signals[id]["events"].append([t, val])
    return list(signals.values())
