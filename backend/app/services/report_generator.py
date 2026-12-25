def summary(rows):
    checks = {}
    for r in rows:
        c = checks.setdefault(r["check"], dict(total=0, passed=0))
        c["total"] += 1
        c["passed"] += int(r["ok"])
    return checks
