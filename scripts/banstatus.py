"""Hämtar banstatus från Ljunghusens GK och sparar den i banstatus.json.
Körs av GitHub Actions (.github/workflows/banstatus.yml)."""
import datetime, json, re, urllib.request
from bs4 import BeautifulSoup, NavigableString

URL = "https://www.ljgk.se/banan/"
SKIP = re.compile(r"^(visa mer|visa mindre|läs mer)$", re.I)

def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (POST-appen banstatus)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript", "svg"]):
        t.decompose()
    heads = [h for h in soup.find_all(re.compile(r"^h[1-6]$"))
             if re.search(r"\d+\s*-?\s*håls?banan", h.get_text(" ", strip=True), re.I)]
    sections = []
    for i, h in enumerate(heads):
        nxt = heads[i + 1] if i + 1 < len(heads) else None
        lines = []
        for el in h.next_elements:
            if el is nxt:
                break
            if getattr(el, "name", None) == "footer":
                break
            if getattr(el, "name", None) in ("h1", "h2", "h3") and lines:
                break
            if isinstance(el, NavigableString) and h not in el.parents:
                txt = " ".join(el.split())
                if txt and not SKIP.match(txt) and (not lines or lines[-1] != txt):
                    lines.append(txt)
            if len(lines) >= 30:
                break
        sections.append({
            "title": h.get_text(" ", strip=True),
            "status": lines[0] if lines else "",
            "notes": lines[1:],
        })
    return sections

def main():
    sections = parse(fetch())
    if not sections:
        raise SystemExit("Hittade ingen banstatus på sidan – sidans uppbyggnad kan ha ändrats.")
    try:
        old = json.load(open("banstatus.json", encoding="utf-8"))
    except Exception:
        old = {}
    if old.get("sections") == sections:
        print("Ingen ändring.")
        return
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    json.dump({"source": URL, "changed": now, "sections": sections},
              open("banstatus.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("Uppdaterad:", json.dumps(sections, ensure_ascii=False))

if __name__ == "__main__":
    main()
