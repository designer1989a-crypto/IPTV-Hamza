import urllib.request
from pathlib import Path

SOURCES = [
    ("01 - beIN Sports", "https://iptv-org.github.io/iptv/categories/sports.m3u"),
    ("02 - Morocco", "https://iptv-org.github.io/iptv/countries/ma.m3u"),
    ("03 - News Arabic", "https://iptv-org.github.io/iptv/languages/ara.m3u"),
    ("04 - Kids", "https://iptv-org.github.io/iptv/categories/kids.m3u"),
    ("05 - Sports", "https://iptv-org.github.io/iptv/categories/sports.m3u"),
    ("07 - World / Regions", "https://iptv-org.github.io/iptv/regions/arab.m3u"),
    ("07 - World / Regions", "https://iptv-org.github.io/iptv/regions/afr.m3u"),
    ("07 - World / Regions", "https://iptv-org.github.io/iptv/countries/fr.m3u"),
    ("07 - World / Regions", "https://iptv-org.github.io/iptv/countries/es.m3u"),
    ("07 - World / Regions", "https://iptv-org.github.io/iptv/countries/tr.m3u"),
]

OUTPUT_FILE = Path("playlist.m3u")

BEIN_KEYS = ("bein", "beinsport", "be in sport", "بي إن")
MOROCCO_KEYS = ("morocco", "maroc", "2m", "al aoula", "arriadia", "medi1", "المغربية", "الرياضية")
NEWS_KEYS = ("aljazeera", "alarabiya", "sky news", "bbc arabic", "france 24", "alhadath", "asharq", "الجزيرة", "العربية", "الحدث")
KIDS_KEYS = ("spacetoon", "cartoon", "disney", "nick", "mbc3", "jeem", "baraem", "kids", "طيور")


def fetch_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def set_group(extinf: str, group_name: str) -> str:
    safe = group_name.replace('"', "")
    if 'group-title="' in extinf:
        s = extinf.index('group-title="') + len('group-title="')
        e = extinf.find('"', s)
        if e != -1:
            return extinf[:s] + safe + extinf[e:]
    if "," in extinf:
        p, t = extinf.split(",", 1)
        return f'{p} group-title="{safe}",{t}'
    return f'{extinf} group-title="{safe}"'


def classify(source_group: str, extinf: str, url: str) -> str:
    text = f"{extinf} {url}".lower()
    if any(k in text for k in BEIN_KEYS):
        return "01 - beIN Sports"
    if source_group == "02 - Morocco" or any(k in text for k in MOROCCO_KEYS):
        return "02 - Morocco"
    if source_group == "04 - Kids" or any(k in text for k in KIDS_KEYS):
        return "04 - Kids"
    if source_group == "03 - News Arabic" or (
        source_group == "07 - World / Regions" and any(k in text for k in NEWS_KEYS)
    ):
        return "03 - News Arabic"
    if source_group in ("01 - beIN Sports", "05 - Sports"):
        return "05 - Sports"
    return "07 - World / Regions"


def main() -> None:
    seen = set()
    items = []

    for group_name, url in SOURCES:
        try:
            content = fetch_text(url)
        except Exception as e:
            print(f"[WARN] {group_name}: {e}")
            continue

        extinf = None
        for raw in content.splitlines():
            line = raw.strip()
            if not line:
                continue
            if line.startswith("#EXTINF"):
                extinf = line
            elif line.startswith("#"):
                continue
            else:
                if line in seen:
                    extinf = None
                    continue
                seen.add(line)
                g = classify(group_name, extinf or "", line)
                tag = set_group(extinf or f"#EXTINF:-1,{g}", g)
                items.append((g, tag, line))
                extinf = None

    items.sort(key=lambda x: x[0])

    out = ["#EXTM3U"]
    for _, tag, url in items:
        out.append(tag)
        out.append(url)

    OUTPUT_FILE.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {len(items)} channels")


if __name__ == "__main__":
    main()
