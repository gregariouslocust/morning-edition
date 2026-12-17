#!/usr/bin/env python3
"""Check every edition in data/editions/, then rebuild data/index.json and feed.xml.

Run from anywhere:  python3 scripts/build.py
Exits with an error message if an edition is missing fields or has a bad link,
so a broken edition never reaches the site.
"""
import datetime
import glob
import json
import os
import sys
from email.utils import format_datetime
from xml.sax.saxutils import escape

SITE = "https://gregariouslocust.github.io/morning-edition/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEED_ITEMS = 30


def fail(msg):
    sys.exit(f"build.py: {msg}")


def check_url(where, u):
    if not isinstance(u, str) or not u.startswith("https://"):
        fail(f"{where}: url must start with https:// (got {u!r})")


def check(e, name):
    date = name[:-5]
    if e.get("date") != date:
        fail(f"{name}: 'date' must be {date}")
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        fail(f"{name}: file name must be YYYY-MM-DD.json")
    lead = e.get("lead") or {}
    for k in ("title", "summary", "source", "url"):
        if not lead.get(k):
            fail(f"{name}: lead.{k} is missing")
    check_url(f"{name} lead", lead["url"])
    for i, h in enumerate(e.get("hits") or []):
        for k in ("title", "text"):
            if not h.get(k):
                fail(f"{name}: hits[{i}].{k} is missing")
        if h.get("url"):
            check_url(f"{name} hits[{i}]", h["url"])
    secs = e.get("sections")
    if not isinstance(secs, list) or not secs:
        fail(f"{name}: sections must be a non-empty list")
    for s in secs:
        if not s.get("id") or not s.get("name"):
            fail(f"{name}: every section needs id and name")
        for i, it in enumerate(s.get("items") or []):
            for k in ("title", "summary", "source", "url"):
                if not it.get(k):
                    fail(f"{name}: {s['id']} item {i} is missing {k}")
            check_url(f"{name} {s['id']}[{i}]", it["url"])
    for i, r in enumerate(e.get("radar") or []):
        if not r.get("when") or not r.get("what"):
            fail(f"{name}: radar[{i}] needs when and what")


def pub_date(e):
    try:
        t = datetime.datetime.fromisoformat(str(e.get("updatedAt", "")).replace("Z", "+00:00"))
    except ValueError:
        t = datetime.datetime.fromisoformat(e["date"] + "T11:00:00+00:00")
    if t.tzinfo is None:
        t = t.replace(tzinfo=datetime.timezone.utc)
    return format_datetime(t)


def nice(date):
    d = datetime.date.fromisoformat(date)
    return f"{d:%a}, {d:%b} {d.day}"


def main():
    eds = []
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "editions", "*.json")), reverse=True):
        name = os.path.basename(path)
        try:
            with open(path, encoding="utf-8") as f:
                e = json.load(f)
        except json.JSONDecodeError as err:
            fail(f"{name} is not valid JSON: {err}")
        check(e, name)
        eds.append(e)
    if not eds:
        fail("no editions found in data/editions/")

    with open(os.path.join(ROOT, "data", "index.json"), "w", encoding="utf-8") as f:
        json.dump({"editions": [e["date"] for e in eds]}, f, indent=1)
        f.write("\n")

    items = []
    for e in eds[:FEED_ITEMS]:
        lead = e["lead"]
        lines = [lead["summary"]] + [f"{h['title']} {h['text']}" for h in e.get("hits") or []]
        body = "".join(f"<p>{escape(x)}</p>" for x in lines)
        link = f"{SITE}#{e['date']}"
        items.append(
            "<item>"
            f"<title>{escape(nice(e['date']) + ': ' + lead['title'])}</title>"
            f"<link>{escape(link)}</link>"
            f"<guid isPermaLink=\"false\">morning-edition-{e['date']}-{escape(str(e.get('updatedAt', '')))}</guid>"
            f"<pubDate>{pub_date(e)}</pubDate>"
            f"<description>{escape(body)}</description>"
            "</item>"
        )
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
        "<title>Morning Edition</title>"
        f"<link>{SITE}</link>"
        f'<atom:link href="{SITE}feed.xml" rel="self" type="application/rss+xml"/>'
        "<description>A daily briefing of world news, business, tech, entertainment and sports.</description>"
        "<language>en</language>"
        f"<lastBuildDate>{pub_date(eds[0])}</lastBuildDate>"
        + "".join(items)
        + "</channel></rss>\n"
    )
    with open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8") as f:
        f.write(feed)
    print(f"build.py: {len(eds)} edition(s) OK, latest {eds[0]['date']}")


if __name__ == "__main__":
    main()
