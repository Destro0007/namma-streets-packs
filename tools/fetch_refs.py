"""Download free-licence (CC / public domain) reference photos of Bengaluru places
from Wikimedia Commons, 8 per place, with a credits file. Used for game textures/look."""
import json, os, re, sys, time, urllib.parse, urllib.request

UA = {"User-Agent": "NammaStreetsRefBot/1.0 (https://github.com/Destro0007/namma-streets-packs)"}
PLACES = {
    "mg_road": "MG Road Bangalore", "brigade_road": "Brigade Road Bangalore",
    "church_street": "Church Street Bangalore", "commercial_street": "Commercial Street Bangalore",
    "cubbon_park": "Cubbon Park", "vidhana_soudha": "Vidhana Soudha",
    "kr_market": "KR Market Bangalore", "majestic": "Kempegowda bus station Majestic Bangalore",
    "shivajinagar": "Shivajinagar Bangalore", "ulsoor": "Ulsoor lake Bangalore",
    "chinnaswamy": "Chinnaswamy Stadium", "indiranagar": "Indiranagar Bangalore",
    "koramangala": "Koramangala Bangalore", "silk_board": "Silk Board junction Bangalore",
    "lalbagh": "Lalbagh Bangalore", "bangalore_palace": "Bangalore Palace",
    "race_course_road": "Race Course Road Bangalore", "namma_metro": "Namma Metro Purple Line station",
    "whitefield": "Whitefield Bangalore", "nandi_hills": "Nandi Hills",
    "street_shops": "Bangalore street shops", "autos": "auto rickshaw Bangalore",
    "bmtc_bus": "BMTC bus", "night_traffic": "Bangalore traffic night",
}
PER = 8
out = sys.argv[1]
credits = []


def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except Exception as e:
            print("api retry", e, flush=True)
            time.sleep(20 * (i + 1))
    return {}


for slug, q in PLACES.items():
    d = api({"action": "query", "generator": "search", "gsrnamespace": "6",
             "gsrsearch": q + " filetype:bitmap", "gsrlimit": "40", "prop": "imageinfo",
             "iiprop": "url|extmetadata|mime", "iiurlwidth": "1600", "format": "json"})
    pages = sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    got = 0
    for p in pages:
        if got >= PER:
            break
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime") != "image/jpeg":
            continue
        m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        if not re.search(r"CC|public domain|PD", lic, re.I) or re.search(r"\bNC\b|\bND\b", lic):
            continue
        if re.search(r"map|logo|plan|diagram", p["title"], re.I):
            continue
        artist = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "unknown")).strip()
        fn = re.sub(r"[^A-Za-z0-9._-]+", "_", p["title"][5:])[:80]
        try:
            data = urllib.request.urlopen(urllib.request.Request(ii.get("thumburl") or ii["url"], headers=UA), timeout=90).read()
        except Exception as e:
            print("download failed", e, flush=True)
            time.sleep(5)
            continue
        os.makedirs(f"{out}/{slug}", exist_ok=True)
        open(f"{out}/{slug}/{fn}", "wb").write(data)
        credits.append(f"{slug}/{fn} | {artist} | {lic} | {ii.get('descriptionurl')}")
        got += 1
        time.sleep(1)
    print(slug, got, flush=True)
    time.sleep(3)

open(f"{out}/CREDITS.txt", "w").write(
    "Wikimedia Commons photos: file | author | licence | source page.\n"
    "Credit the author when used. CC BY-SA: derived textures must keep the same licence.\n\n"
    + "\n".join(credits) + "\n")
print("total", len(credits))
