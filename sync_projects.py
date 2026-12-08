#!/usr/bin/env python3
"""onurcakal.com'daki proje kartlarını okuyup profile.json'daki "projects" listesini günceller.

Kaynak: onurcakal0/onurcakal-web reposundaki index.html + script.js (siteyi yayınlayan dosyalar).
Sitedeki her <article class="project-card"> bir proje kartı olur; metinler sitenin İngilizce
çevirilerinden alınır. Siteye yeni proje eklenince profil de bir sonraki çalışmada güncellenir.
"""
import json, os, re, sys, urllib.request
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCES = [
    "https://raw.githubusercontent.com/onurcakal0/onurcakal-web/main/{}",
    "https://onurcakal.com/{}",
]
SITE = "https://onurcakal.com/#projects"


def fetch(name):
    local = os.environ.get("SITE_DIR")
    if local:
        return open(os.path.join(local, name), encoding="utf-8").read()
    last = None
    for src in SOURCES:
        try:
            req = urllib.request.Request(src.format(name), headers={"User-Agent": "profile-sync"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8")
        except Exception as ex:  # bir sonraki kaynağı dene
            last = ex
    raise SystemExit(f"{name} alınamadı: {last}")


def english_strings(js):
    m = re.search(r"\ben\s*:\s*\{", js)
    if not m:
        return {}
    i, depth = m.end(), 1
    while depth and i < len(js):
        depth += {"{": 1, "}": -1}.get(js[i], 0)
        i += 1
    block = js[m.end():i]
    out = {}
    for k, q, v in re.findall(r'(\w+)\s*:\s*(["\'`])((?:\\.|(?!\2).)*)\2', block, re.S):
        out[k] = re.sub(r"\\(.)", r"\1", v)
    return out


def text(el, en):
    if el is None:
        return ""
    key = el.get("data-lang-key")
    raw = en.get(key) if key and key in en else el.get_text(" ", strip=True)
    return re.sub(r"\s+", " ", BeautifulSoup(raw, "html.parser").get_text(" ")).strip()


def short(desc, limit=165):
    if len(desc) <= limit:
        return desc
    cut = ""
    for s in re.split(r"(?<=[.!?])\s+", desc):
        if len(cut) + len(s) + 1 > limit:
            break
        cut = (cut + " " + s).strip()
    if cut:
        return cut
    return desc[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def parse(html, en):
    soup = BeautifulSoup(html, "html.parser")
    projects = []
    for card in soup.select("article.project-card"):
        h3 = card.find("h3")
        if not h3:
            continue
        title = text(h3, en)
        ps = card.find_all("p", recursive=False)
        sub = next((p for p in ps if (p.get("data-lang-key") or "").endswith("_subtitle")), None)
        desc = next((p for p in ps if (p.get("data-lang-key") or "").endswith("_desc")), None)
        if desc is None:
            desc = next((p for p in ps if p is not sub), None)
        tags = [text(li, en) for li in card.select("ul.project-tags li")]
        if "featured-card" in card.get("class", []):
            kind = "FEATURED"
        elif card.select_one(".live-pulsing-badge"):
            kind = "LIVE"
        else:
            kind = "BUILDING"
        link = card.select_one("a.card-direct-btn[href]")
        gh = card.select_one('a[href*="github.com/onurcakal0/"]')
        url = (link or gh)["href"] if (link or gh) else SITE
        projects.append({
            "kind": kind,
            "title": title,
            "subtitle": text(sub, en),
            "desc": short(text(desc, en)),
            "tags": tags[:5],
            "url": url,
        })
    return projects


def main():
    en = english_strings(fetch("script.js"))
    projects = parse(fetch("index.html"), en)
    if not projects:
        sys.exit("Sitede proje kartı bulunamadı; profile.json değiştirilmedi.")
    path = os.path.join(ROOT, "profile.json")
    profile = json.load(open(path, encoding="utf-8"))
    profile["projects"] = projects
    json.dump(profile, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(path, "a", encoding="utf-8").write("\n")
    print(f"{len(projects)} proje senkronize edildi: " + ", ".join(p["title"] for p in projects))


if __name__ == "__main__":
    main()
