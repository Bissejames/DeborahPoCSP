"""Create a public release receipt and verify deployed HTML and removed routes."""
import argparse
import hashlib
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from build import entry_slug

ROUTE = re.compile(r"(?:|news/|publishing-status/|(?:pages|news)/[a-z0-9-]{1,80}/)")
ROOT = Path(__file__).resolve().parents[1]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def get(base, route, nonce):
    url = base.rstrip("/") + "/" + route + "?release=" + nonce
    try:
        with urlopen(Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "DCM-Publish-Check"}), timeout=12) as response:
            return response.status, response.read()
    except HTTPError as exc:
        return exc.code, b""

def create(dist, sha, content, previous=None):
    routes = {}
    for path in sorted(dist.rglob("index.html")):
        route = path.relative_to(dist).as_posix()[:-len("index.html")]
        if not ROUTE.fullmatch(route):
            raise ValueError("Unexpected generated route")
        routes[route] = digest(path.read_bytes())
    if not {"", "news/", "publishing-status/"} <= routes.keys():
        raise ValueError("Required pages are missing")
    absent = set()
    for collection, prefix in (("pages", "pages"), ("articles", "news")):
        for path in (content / collection).glob("*.json"):
            entry = json.loads(path.read_text())
            route = prefix + "/" + entry_slug(path, entry) + "/"
            if not ROUTE.fullmatch(route):
                raise ValueError("Invalid content route")
            if entry.get("published", False) is True:
                if route not in routes:
                    raise ValueError("Published content missing from build")
            else:
                absent.add(route)
    if previous:
        absent.update(r for r in previous.get("routes", {}) if ROUTE.fullmatch(r) and r not in routes)
    if absent & routes.keys():
        raise ValueError("Unpublished content included in deployable output")
    receipt = {"sha": sha, "routes": routes}
    (dist / "publish-receipt.json").write_text(json.dumps(receipt, sort_keys=True))
    return {"receipt": receipt, "absent": sorted(absent)}

def verify(base, expected, nonce):
    receipt = expected["receipt"]
    code, data = get(base, "publish-receipt.json", nonce)
    if code != 200 or json.loads(data) != receipt:
        raise ValueError("Live release receipt does not match this update yet")
    for route, hash_value in receipt["routes"].items():
        code, data = get(base, route, nonce)
        if code != 200 or digest(data) != hash_value:
            raise ValueError("A published page is missing or stale: " + route)
    for route in expected["absent"]:
        code, _ = get(base, route, nonce)
        if code not in (404, 410):
            raise ValueError("A removed or unpublished page is still accessible")
    return len(receipt["routes"]), len(expected["absent"])

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["prepare", "verify"])
    parser.add_argument("--base", required=True)
    parser.add_argument("--expected", type=Path, required=True)
    parser.add_argument("--sha", required=True)
    parser.add_argument("--dist", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    if args.command == "prepare":
        previous = None
        # Bootstrap if the older site did not have a receipt. Never hide other errors.
        for attempt in range(3):
            try:
                code, data = get(args.base, "publish-receipt.json", args.sha)
                if code == 200:
                    previous = json.loads(data)
                    break
                if code == 404:
                    break
                raise ValueError("Previous release receipt unavailable: " + str(code))
            except (OSError, ValueError) as exc:
                if attempt == 2:
                    raise
                print("Previous receipt unavailable; retrying")
                time.sleep(10)
        expected = create(args.dist, args.sha, ROOT / "content", previous)
        args.expected.write_text(json.dumps(expected))
        print("Release receipt created; unpublished URLs kept only in runner.")
    else:
        expected = json.loads(args.expected.read_text())
        for attempt in range(6):
            try:
                published, absent = verify(args.base, expected, args.sha + "-" + str(attempt))
                print(f"Verified {published} current pages and {absent} absent pages.")
                return
            except (OSError, ValueError) as exc:
                print(f"Live validation attempt {attempt+1}: {exc}")
                if attempt == 5:
                    raise SystemExit("Live website validation failed.")
                time.sleep(15)

if __name__ == "__main__":
    main()
