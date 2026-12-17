"""Send today's top three headlines to the ntfy topic, with a tap-through link to the site."""
import datetime
import json
import os
import urllib.request
from zoneinfo import ZoneInfo

topic = os.environ["NTFY_TOPIC"]
site = os.environ["SITE_URL"]
force = os.environ.get("FORCE") == "true"

with open("data/index.json", encoding="utf-8") as f:
    latest = json.load(f)["editions"][0]
today = datetime.datetime.now(ZoneInfo("America/New_York")).date().isoformat()
if latest != today and not force:
    print(f"Latest edition is {latest}, not today ({today}); no alert sent.")
    raise SystemExit(0)

with open(f"data/editions/{latest}.json", encoding="utf-8") as f:
    e = json.load(f)

heads = [e["lead"]["title"]]
secs = e.get("sections") or []
order = (
    [s for s in secs if s.get("id") == "world"]
    + [s for s in secs if "entertain" in str(s.get("id", "")).lower()]
    + secs
)
for s in order:
    if len(heads) >= 3:
        break
    for it in s.get("items") or []:
        if it.get("title") and it["title"] not in heads:
            heads.append(it["title"])
            break

d = datetime.date.fromisoformat(latest)
title = f"Morning Edition - {d:%a}, {d:%b} {d.day}"
body = "\n".join(f"- {h}" for h in heads[:3])
req = urllib.request.Request(
    f"https://ntfy.sh/{topic}",
    data=body.encode("utf-8"),
    headers={"Title": title, "Click": f"{site}#{latest}", "Tags": "sunrise"},
    method="POST",
)
with urllib.request.urlopen(req, timeout=30) as r:
    print("ntfy answered", r.status)
