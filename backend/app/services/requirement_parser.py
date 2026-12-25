from verification.reference_models.catalog import catalog


def contracts():
    return {
        n: dict(
            **{k: v for k, v in d.items() if k != "tests"},
            tests=len(d["tests"]),
            requirements=sorted(set(c for _, _, c in d["tests"]))
        )
        for n, d in catalog.items()
    }
