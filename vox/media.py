"""Optional fixed allowlist. No network during startup or image display."""
from .store import ROOT, now, dump
from urllib.request import Request, urlopen
import json

CREDITS = json.loads((ROOT / "sample" / "credits.json").read_text(encoding="utf8"))


def inventory(home):
    result = {}
    for key, credit in CREDITS.items():
        path = home / "media" / (key + ".json")
        meta = {**credit, "retrieved": None}
        if path.exists() and path.with_suffix(".jpg").exists():
            try:
                meta.update(json.loads(path.read_text(encoding="utf8")))
            except ValueError:
                pass
        result[key] = meta
    return result


def cache(home):
    folder = home / "media"
    folder.mkdir(exist_ok=True, parents=True)
    report = {}
    for key, item in inventory(home).items():
        if item["retrieved"]:
            report[key] = "cached"
            continue
        try:
            req = Request(item["url"], headers={"User-Agent": "VoxResearch/1.0 (https://github.com/kurthellis/vox)"})
            with urlopen(req, timeout=12) as response:
                data = response.read(8_000_001)
            if not data.startswith(b"\xff\xd8") or len(data) > 8_000_000:
                raise ValueError("Expected JPEG, maximum 8 MB")
            (folder/(key+".jpg")).write_bytes(data)
            (folder/(key+".json")).write_text(dump({"retrieved": now(), "bytes": len(data)}),encoding="utf8")
            report[key] = len(data)
        except Exception as e:
            report[key] = str(e)
    return report
