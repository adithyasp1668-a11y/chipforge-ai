import os
import json
import urllib.request
import urllib.error


def verify(name, code):

    url = os.getenv("WORKER", "").strip()
    secret = os.getenv("WORKER_SECRET", "")

    if not url or not secret:
        raise ValueError("EDA runner is not configured.")

    payload = json.dumps({
        "name": name,
        "code": code
    }).encode()

    request = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-Worker-Secret": secret
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=120
        ) as response:
            result = json.load(response)

    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise ValueError("EDA runner authentication failed.")

        raise ValueError(
            f"EDA runner returned HTTP {exc.code}."
        )

    except (OSError, TimeoutError):
        raise ValueError(
            "EDA runner unavailable. Please retry shortly."
        )

    if "error" in result:
        raise ValueError(result["error"])

    return result