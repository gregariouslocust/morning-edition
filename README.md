# Morning Edition

A daily briefing of world news, business, tech, entertainment and sports, ready every morning by 6 AM Eastern.

**Read it:** https://gregariouslocust.github.io/morning-edition/
**Follow it:** add https://gregariouslocust.github.io/morning-edition/feed.xml to any RSS reader.

## How it works

- Each morning a scheduled Claude task researches the day's news, writes a new edition as `data/editions/YYYY-MM-DD.json`, runs `python3 scripts/build.py`, and commits.
- `scripts/build.py` checks every edition (required fields, https links) and rebuilds `data/index.json` (the list of editions) and `feed.xml`.
- `index.html` is a static page: it loads the list, shows the latest edition (or the one named in the link, e.g. `#2026-12-17`), and can read the edition aloud with your device's built-in voice.

Summaries are short and written in our own words, with a link to the original reporting for every story.

## Morning alerts

Install the free **ntfy** app (iPhone or Android), tap **+**, and subscribe to the topic `morning-edition-48099b` on the default server (ntfy.sh). Each morning, when the new edition is saved, a GitHub Action sends the top three headlines; tap the alert to open the site. Anyone can subscribe with that topic name.
