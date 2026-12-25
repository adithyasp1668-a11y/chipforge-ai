def compare(d, vals):
    if len(vals) != len(d["tests"]):
        raise ValueError("Incomplete simulation")
    rows = [
        dict(
            ns=i * 10 + 6,
            inputs=dict(zip(d["inputs"], v)),
            check=c,
            expected=e,
            actual=a,
            ok=str(e) == a,
        )
        for i, ((v, e, c), a) in enumerate(zip(d["tests"], vals))
    ]
    return rows
