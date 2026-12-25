"""Verify a local Compose demo, including logout and all 42 RTL variants."""

import urllib.request as u, urllib.error, json, http.cookiejar, os

root = os.getenv("STUDIO_URL", "http://127.0.0.1:8081")
opener = u.build_opener(u.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def fetch(path, data=None, status=200):
    req = u.Request(
        root + path,
        json.dumps(data).encode() if data is not None else None,
        {"Content-Type": "application/json", "X-ChipForge": "local"},
    )
    try:
        with opener.open(req, timeout=60) as response:
            assert response.status == status
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code != status:
            raise


assert fetch("/auth/session")["mode"] == "demo"
fetch("/api/catalog", status=401)
fetch("/auth/demo", {})
catalog = fetch("/api/catalog")["circuits"]
assert len(catalog) == 21
assert len(fetch("/api/benchmark")["local"]) == 21
if not fetch("/api/catalog")["online"]:
    fetch("/api/agnes", dict(name="Full adder", code="", request="test"), 400)
fetch("/api/verify", dict(name="Full adder", code="module dut( ; endmodule"), 400)
samples = 0
for i, (name, d) in enumerate(catalog.items()):
    for key in ("code", "faulty"):
        out = fetch("/api/verify", dict(name=name, code=d[key]))
        assert (
            len(out["rows"]) == d["tests"]
            and out["signals"]
            and out["svg"]
            and out["tb"]
            and out["vcd"]
        )
        if key == "code":
            assert out["passed"] == d["tests"] and out["formal"]["status"] in [
                "Equivalent",
                "Bounded pass",
            ], name
            samples += out["passed"]
        else:
            assert (
                out["passed"] < d["tests"]
                and out["formal"]["status"] == "Counterexample"
            ), name
    print(i + 1, name, "OK", flush=True)
    if i in (8, 17):
        import time

        time.sleep(61)
name = "4-bit shift register"
out = fetch("/api/verify", dict(name=name, code=catalog[name]["hiddenFault"]))
assert out["passed"] == 34 and out["formal"]["status"] == "Counterexample"
assert samples == 2439
fetch("/auth/logout", {})
fetch("/api/projects", status=401)
print("PASS", samples, "samples, 21 seeded faults and extra hidden fault")
