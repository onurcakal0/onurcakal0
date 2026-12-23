#!/usr/bin/env python3
"""onurcakal.com'daki proje listesini okuyup profile.json'daki "projects" listesini günceller.

Kaynak: onurcakal0/onurcakal-web reposundaki js/projects.js (sitenin proje verisi).
Metinlerin İngilizcesi alınır. Siteye yeni proje eklenince profil de bir sonraki çalışmada güncellenir.
"""
import json, os, re, subprocess, sys, tempfile, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCES = [
    "https://raw.githubusercontent.com/onurcakal0/onurcakal-web/main/{}",
    "https://onurcakal.com/{}",
]
SITE = "https://onurcakal.com/#projeler"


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


def load_projects(js):
    """projects.js bir ES modülü; Node ile okunup JSON'a çevrilir."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "projects.mjs")
        with open(path, "w", encoding="utf-8") as f:
            f.write(js)
        code = "import(process.argv[1]).then(m => console.log(JSON.stringify(m.PROJECTS)))"
        run = subprocess.run(["node", "-e", code, "file://" + path], capture_output=True, text=True, encoding="utf-8")
    if run.returncode:
        raise SystemExit("projects.js okunamadı: " + run.stderr.strip())
    return json.loads(run.stdout)


def english(value):
    return value[1] if isinstance(value, list) else value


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


def convert(items):
    projects = []
    for i, p in enumerate(items):
        live = english(p["state"]) == "Live"
        # Etiketler: teknoloji tablosundaki dilden bağımsız değerler
        tags = [t.strip() for _, v in p.get("spec", []) if isinstance(v, str) for t in v.split(",")]
        links = p.get("links") or []
        projects.append({
            "kind": "FEATURED" if i == 0 else "LIVE" if live else "BUILDING",
            "title": p["name"],
            "subtitle": english(p["role"]),
            "desc": short(english(p["lead"])),
            "tags": list(dict.fromkeys(tags))[:4],
            "url": links[0][1] if links else SITE,
        })
    return projects


def main():
    projects = convert(load_projects(fetch("js/projects.js")))
    if not projects:
        sys.exit("Sitede proje bulunamadı; profile.json değiştirilmedi.")
    path = os.path.join(ROOT, "profile.json")
    profile = json.load(open(path, encoding="utf-8"))
    profile["projects"] = projects
    json.dump(profile, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(path, "a", encoding="utf-8").write("\n")
    print(f"{len(projects)} proje senkronize edildi: " + ", ".join(p["title"] for p in projects))


if __name__ == "__main__":
    main()
