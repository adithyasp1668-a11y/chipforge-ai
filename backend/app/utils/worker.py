import os, urllib.request, json


def verify(name, code):
    url = os.getenv("WORKER")
    if not url:
        from ..services.verifier import verify as local

        return local(name, code)
    try:
        with urllib.request.urlopen(
            url, json.dumps(dict(name=name, code=code)).encode(), timeout=40
        ) as response:
            result = json.load(response)
    except OSError:
        raise ValueError(
            "Simulation worker unavailable. Check docker compose logs runner."
        )
    if "error" in result:
        raise ValueError(result["error"])
    return result
