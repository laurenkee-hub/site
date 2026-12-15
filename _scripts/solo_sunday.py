"""
Reads https://www.solosunday.com/upcoming-shows.html and writes every
upcoming show to _data/solo_sunday.yml (the soonest one also at the top
level, for the "Next at Solo Sunday" feature on the homepage). Runs automatically on GitHub every
morning (see .github/workflows/build.yml). If anything goes wrong, it leaves
the existing _data/solo_sunday.yml alone, so the site never breaks.
Standard library only.
"""
import datetime as dt
import html
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser

URL = "https://www.solosunday.com/upcoming-shows.html"
OUT = "_data/solo_sunday.yml"

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], 1)}
DATE_RE = re.compile(r"(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})", re.I)
TIME_RE = re.compile(r"(\d{1,2}(?::\d{2})?\s*[ap]\.?m\.?)", re.I)


class Flattener(HTMLParser):
    """Turns the page into a list of lines; each line remembers images and links seen."""
    BREAKS = {"br", "p", "div", "td", "tr", "h1", "h2", "h3", "h4", "li", "table", "strong"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items = []  # ("text", str) | ("img", src) | ("link", href, text) | ("br",)
        self._a = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table":
            self.items.append(("table",))
        if tag in self.BREAKS:
            self.items.append(("br",))
        if tag == "img" and a.get("src"):
            self.items.append(("img", a["src"]))
        if tag == "a":
            self._a = [a.get("href", ""), ""]

    def handle_endtag(self, tag):
        if tag == "a" and self._a:
            self.items.append(("link", self._a[0], self._a[1].strip()))
            self._a = None
        if tag in self.BREAKS:
            self.items.append(("br",))

    def handle_data(self, data):
        if self._a is not None:
            self._a[1] += data
        self.items.append(("text", data))


def segments_from(items):
    """Splits the page into blocks, one per <table> (each show is its own table),
    and each block into lines."""
    segs, lines, cur = [], [], {"text": "", "imgs": [], "links": []}

    def end_line():
        nonlocal cur
        cur["text"] = re.sub(r"\s+", " ", cur["text"].replace("\u200b", "")).strip()
        lines.append(cur)
        cur = {"text": "", "imgs": [], "links": []}

    for it in items:
        if it[0] == "table":
            end_line()
            segs.append(lines)
            lines = []
        elif it[0] == "br":
            end_line()
        elif it[0] == "text":
            cur["text"] += it[1]
        elif it[0] == "img":
            cur["imgs"].append(it[1])
        elif it[0] == "link":
            cur["links"].append((it[1], it[2]))
    end_line()
    segs.append(lines)
    return segs


def absolute(src):
    if src.startswith("//"):
        return "https:" + src
    if src.startswith("/"):
        return "https://www.solosunday.com" + src
    return src


BY_RE = re.compile(r"(?:^|\s)By\s+(?=\S)")


def find_shows(segs):
    shows = []
    for seg in segs:
        texts = [l for l in seg if l["text"]]
        by_i = next((k for k, l in enumerate(texts[:8]) if BY_RE.search(l["text"])), None)
        if by_i is None:
            continue
        by_line = texts[by_i]["text"]
        m = BY_RE.search(by_line)
        title = " ".join([l["text"] for l in texts[:by_i]] + [by_line[:m.start()].strip()]).strip()
        by = by_line[m.end():].strip()
        date = time = None
        for l in texts[by_i:by_i + 6]:
            dm = DATE_RE.search(l["text"])
            if dm and not date:
                date = dt.date(int(dm.group(3)), MONTHS[dm.group(1).lower()], int(dm.group(2)))
            tm = TIME_RE.search(l["text"])
            if tm and not time:
                time = tm.group(1).upper().replace(".", "").replace("  ", " ")
        if not title or not date:
            continue
        imgs = [absolute(src) for l in seg for src in l["imgs"] if "/uploads/" in src]
        link = next((h for l in seg for h, txt in l["links"] if "ticket" in txt.lower()), None)
        blurb = next((l["text"] for l in texts[by_i + 1:] if len(l["text"]) > 80), "")
        shows.append({
            "title": title,
            "by": by,
            "date": date.isoformat(),
            "time": time,
            "image": imgs[0] if imgs else None,
            "link": absolute(link) if link else None,
            "blurb": blurb,
        })
    return shows


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "laurenkee.com site build"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    p = Flattener()
    p.feed(page)
    shows = find_shows(segments_from(p.items))
    today = dt.date.today().isoformat()
    upcoming = [s for s in shows if s["date"] and s["date"] >= today]
    if not upcoming:
        print("No dated upcoming Solo Sunday show found; leaving existing data alone.")
        return 1
    upcoming = sorted(upcoming, key=lambda s: s["date"])
    nxt = upcoming[0]
    keys = ["title", "by", "date", "time", "image", "link", "blurb"]
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# Written automatically from solosunday.com each morning.\n")
        f.write("# You can edit it by hand too; the next automatic run will replace it.\n")
        f.write("# Top-level fields = the next show. 'upcoming' = every upcoming show.\n")
        for k in keys:
            if nxt.get(k):
                f.write(f"{k}: {json.dumps(nxt[k], ensure_ascii=False)}\n")
        f.write("upcoming:\n")
        for show in upcoming:
            first = True
            for k in keys:
                if show.get(k):
                    f.write(("  - " if first else "    ") + f"{k}: {json.dumps(show[k], ensure_ascii=False)}\n")
                    first = False
    print("Upcoming Solo Sunday shows:", ", ".join(f'{x["title"]} ({x["date"]})' for x in upcoming))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # never break the site build
        print("Solo Sunday check failed:", e)
        sys.exit(0)
