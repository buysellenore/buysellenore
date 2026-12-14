#!/usr/bin/env python3
"""Standards watch: a weekly check of each standard's publisher.

Run by .github/workflows/standards-watch.yml. For every source in watch-sources.json it reads one
marker (a release tag, a stage code, a date or a list of headlines). When a marker changes, it adds an
alert to watch.json, which the dashboard flags, and opens a GitHub issue, which emails everyone watching
the repository. Weeks with no change send nothing. A source that can't be read is shown on the dashboard
instead of emailed. Only the Python standard library is used.

Usage: python standards_watch.py <dashboard folder>
Set DRY_RUN=1 to skip opening issues.
"""
import datetime, hashlib, html, json, os, re, subprocess, sys, urllib.request

UA = "standards-watch/1.0 (weekly check for a compliance dashboard; +https://github.com)"


def fetch(url, accept="*/*"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    tok = os.environ.get("GH_TOKEN")
    if tok and url.startswith("https://api.github.com/"):
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read(3_000_000).decode("utf-8", "replace")


def text_of(page):
    """Visible text, one line per block, so a pattern can't run from one heading into the next."""
    page = re.sub(r"(?s)<!\[CDATA\[(.*?)\]\]>", r"\1", page)
    page = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", page)
    page = re.sub(r"(?i)<(?:br|/?(?:p|div|li|ul|ol|h[1-6]|tr|td|th|section|article|header|footer|title|item))\b[^>]*>", "\n", page)
    page = re.sub(r"(?s)<[^>]+>", " ", page)
    lines = (re.sub(r"[ \t\r\f\v]+", " ", l).strip() for l in html.unescape(page).split("\n"))
    return "\n".join(l for l in lines if l)


def marker(src):
    kind = src.get("kind", "page")
    if kind == "github-release":
        rel = json.loads(fetch("https://api.github.com/repos/%s/releases/latest" % src["repo"], "application/vnd.github+json"))
        first = (rel.get("body") or "").strip().splitlines()
        return "%s: %s" % (rel.get("tag_name", "?"), first[0][:200] if first else "")
    page = fetch(src["url"])
    if kind == "rss":
        titles = [text_of(t).replace("\n", " ") for t in re.findall(r"(?is)<item\b.*?<title>(.*?)</title>", page)]
        f = re.compile(src.get("filter", "."), re.I)
        keep = [t for t in titles if f.search(t)][:10]
        if not titles:
            raise ValueError("no items in the feed")
        return " | ".join(keep) or "(no matching items)"
    body = page if src.get("raw") else text_of(page)
    found = []
    for m in re.finditer(src["pattern"], body, re.I):
        v = (m.group(1) if m.groups() and m.group(1) else m.group(0)).strip()
        if v and v not in found:
            found.append(v)
    if not found:
        raise ValueError("the marker wasn't found on the page")
    return " | ".join(found)[:1500]


def open_issue(title, body):
    if os.environ.get("DRY_RUN") or not os.environ.get("GH_TOKEN"):
        print("[issue] " + title)
        return
    subprocess.run(["gh", "issue", "create", "--title", title, "--body", body], check=False)


def main(folder):
    sources = json.load(open(os.path.join(folder, "watch-sources.json"), encoding="utf-8"))
    path = os.path.join(folder, "watch.json")
    try:
        state = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    state.setdefault("sources", {})
    state.setdefault("alerts", [])
    today = datetime.date.today().isoformat()
    changes = 0
    for src in sources:
        sid = src["id"]
        st = state["sources"].setdefault(sid, {"fails": 0})
        try:
            m = marker(src)
        except Exception as e:  # network, parsing or layout changes
            st["fails"] = st.get("fails", 0) + 1
            st["error"] = str(e)[:200]
            print("FAIL  %-12s %s" % (sid, st["error"]))
            continue  # shown on the dashboard after a few failed weeks; no email, as nothing has changed
        st.update({"fails": 0, "checked": today})
        st.pop("error", None)
        old = st.get("marker")
        st["marker"] = m
        if old is None:
            print("NEW   %-12s %s" % (sid, m[:120]))
            continue
        if old == m:
            print("SAME  %-12s" % sid)
            continue
        changes += 1
        aid = "gh-%s-%s-%s" % (today, sid, hashlib.sha1(m.encode()).hexdigest()[:6])
        alert = {"id": aid, "fw": src["fw"], "date": today, "kind": "Change detected", "title": src["name"] + " changed",
                 "summary": "Now: " + m[:400] + "\nBefore: " + old[:300], "impact": src.get("impact", ""),
                 "actions": ["Read the source and confirm what changed", "Record the decision on the Standards watch page"],
                 "url": src.get("url", "")}
        state["alerts"].insert(0, alert)
        print("CHANGE %-11s %s" % (sid, m[:120]))
        open_issue("Standards watch: %s changed" % src["name"],
                   "The weekly check found a change.\n\n**Now:** %s\n\n**Before:** %s\n\nSource: %s\n\n"
                   "Confirm what changed on the source page, then record the decision on the dashboard's Standards watch page. "
                   "If it's a new version, map it with Add a standard." % (m[:1000], old[:600], src.get("url", "")))
    state["alerts"] = state["alerts"][:50]
    state["checkedAt"] = today
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    print("Done: %d change(s)." % changes)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
