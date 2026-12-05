"""Scrape ALL J2/JCL/Kins dishes (not just veggie) into generic/data/menu.json, with ingredients-based diet tags.

Run from the repo root:  python generic/scrape_all.py
"""
import json, os, re, sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import scrape as base            # shared FoodPro helpers
from diet import classify

OUT, CACHE = "generic/data/menu.json", "generic/data/labels_cache.json"


def parse_label(page):
    lab = base.parse_label(page)
    t = base.text_of(page)
    m = re.search(r"INGREDIENTS:\s*(.*?)(?:\s*ALLERGENS?:|\s*$)", t, re.I)
    lab["ing"] = m.group(1).strip()[:1500] if m else ""
    return lab


def main():
    os.makedirs("generic/data", exist_ok=True)
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    old = json.load(open(OUT)) if os.path.exists(OUT) else {"days": {}, "items": {}}
    days, items = {}, {}
    for loc, num, name in base.LOCATIONS:
        try:
            start = base.get(base.start_url(num, name))
        except RuntimeError as e:
            print(f"skipping {loc}: {e}"); continue
        dls = list(dict.fromkeys(l for l in base.links(start, "dtdate=") if "shortmenu.aspx" in l))
        print(f"{loc}: {len(dls)} dates", flush=True)
        for dl in dls:
            iso = base.to_iso(base.qs(dl, "dtdate"))
            for ml in dict.fromkeys(base.links(base.get(dl), "longmenu.aspx")):
                meal = base.qs(ml, "mealName") or "Meal"
                entries = []
                for it in base.parse_longmenu(base.get(ml)):
                    rec = it["rec"]
                    if rec not in cache or not cache[rec].get("ok") or "ing" not in cache[rec]:
                        cache[rec] = parse_label(base.get(it["href"]))
                    c = cache[rec]
                    diet, tags = classify(it["name"], c.get("ing", ""), it["icons"])
                    items[rec] = {"name": it["name"], "serving": c["serving"], "n": c["n"], "diet": diet, "tags": tags}
                    if "dessert" in it["station"].lower():
                        items[rec]["dessert"] = True
                    if c.get("ok"):
                        entries.append({"id": rec, "station": it["station"]})
                if entries:
                    days.setdefault(iso, {}).setdefault(loc, {})[meal] = entries
                print(iso, loc, meal, len(entries), flush=True)
        json.dump(cache, open(CACHE, "w"), separators=(",", ":"))
    cutoff = (datetime.now(timezone.utc).date() - timedelta(days=1)).isoformat()
    for iso, halls in old.get("days", {}).items():       # keep yesterday if the site already dropped it
        if iso in days or iso < cutoff:
            continue
        days[iso] = halls
        for meals in halls.values():
            for es in meals.values():
                for e in es:
                    if e["id"] in old["items"]:
                        items.setdefault(e["id"], old["items"][e["id"]])
    if not items:
        raise SystemExit("No items parsed")
    json.dump({"updated": datetime.now(timezone.utc).isoformat(timespec="minutes"), "locations": [l[0] for l in base.LOCATIONS],
               "days": dict(sorted(days.items())), "items": items}, open(OUT, "w"), separators=(",", ":"))
    json.dump(cache, open(CACHE, "w"), separators=(",", ":"))
    print(f"wrote {OUT}: {len(days)} days, {len(items)} items")


if __name__ == "__main__":
    main()
