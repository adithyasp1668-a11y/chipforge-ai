import json, os, re, subprocess, tempfile, time, urllib.request, urllib.error
from pathlib import Path
from itertools import product
from verification.reference_models.catalog import catalog

model = os.getenv("AGNES_MODEL", "agnes-3.0-flash")


def agnes(name, request, code="", failure=""):
    d = catalog[name]
    prompt = f"""Return only synthesizable Verilog for this exact interface, no directives or system tasks.
{d['header']}
Required contract: {d['spec']}
User design notes: {request[:1500]}
If notes conflict with the contract respond CLARIFY and explain.
Previous RTL: {code[:12000]}
Independent test or compiler feedback: {str(failure)[:1600]}"""
    answer = complete(prompt)
    msg = answer.pop("text")
    match = re.search(r"\bmodule\s+dut\b.*?\bendmodule\b", msg, re.S)
    if not match or msg.lstrip().startswith("CLARIFY"):
        raise ValueError(msg[:400] or "No RTL returned")
    return dict(code=match[0], **answer)


def complete(prompt):
    key = os.getenv("AGNES_API_KEY")
    if not key:
        raise ValueError(
            "Agnes is offline. Set AGNES_API_KEY on the server and restart."
        )
    req = urllib.request.Request(
        "https://apihub.agnes-ai.com/v1/chat/completions",
        json.dumps(
            dict(model=model, messages=[dict(role="user", content=prompt)])
        ).encode(),
        {"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            data = json.load(response)
    except urllib.error.HTTPError as e:
        raise ValueError(
            f"Agnes HTTP {e.code}. Check credentials or quota. For rate limits, wait before retrying."
        )
    except (OSError, ValueError):
        raise ValueError("Agnes unavailable or returned invalid JSON. Retry later.")
    try:
        msg = data["choices"][0]["message"]["content"]
        if not isinstance(msg, str) or not msg.strip():
            raise ValueError("Empty Agnes response")
    except (KeyError, IndexError, TypeError):
        raise ValueError("Unexpected Agnes response. Please retry.")
    return dict(
        text=msg,
        model=model,
        usage=data.get("usage"),
        ms=round((time.monotonic() - start) * 1000),
    )
