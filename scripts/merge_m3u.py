import urllib.request
from pathlib import Path

SOURCES = [
    ("Sports - beIN", "https://iptv-org.github.io/iptv/categories/sports.m3u"),
    ("Morocco", "https://iptv-org.github.io/iptv/countries/ma.m3u"),
    ("News - Arabic", "https://iptv-org.github.io/iptv/languages/ara.m3u"),
    ("Kids", "https://iptv-org.github.io/iptv/categories/kids.m3u"),
    ("Regions - Arab World", "https://iptv-org.github.io/iptv/regions/arab.m3u"),
    ("Countries - Egypt", "https://iptv-org.github.io/iptv/countries/eg.m3u"),
    ("Countries - Saudi Arabia", "https://iptv-org.github.io/iptv/countries/sa.m3u"),
    ("Countries - UAE", "https://iptv-org.github.io/iptv/countries/ae.m3u"),
    ("Countries - France", "https://iptv-org.github.io/iptv/countries/fr.m3u"),
    ("Countries - Spain", "https://iptv-org.github.io/iptv/countries/es.m3u"),
    ("Countries - Turkey", "https://iptv-org.github.io/iptv/countries/tr.m3u"),
    ("Categories - Movies", "https://iptv-org.github.io/iptv/categories/movies.m3u"),
    ("Categories - Series", "https://iptv-org.github.io/iptv/categories/series.m3u"),
]

OUTPUT_FILE = Path("playlist.m3u")

BEIN_KEYS = ("bein", "beinsport", "be in sport", "بي إن")
NEWS_KEYS = ("aljazeera", "alarabiya", "sky news", "bbc arabic", "france 24", "alhadath", "الجزيرة", "العربية")
KIDS_KEYS = ("spacetoon", "cartoon", "disney", "nick", "mbc3", "jeem", "baraem", "kids")


def fetch_text(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def set_group(extinf: str, group_name: str) -> str:
    safe_group = group_name.replace('"', "")
    if 'group-title="' in extinf:
        start = extinf.index('group-title="') + len('group-title="')
        end = extinf.find('"', start)
        if end != -1:
            return extinf[:start] + safe_group + extinf[end:]
    if "," in extinf:
        prefix, title = extinf.split(",", 1)
        return f'{prefix} group-title="{safe_group}",{title}'
    return f'{extinf} group-title="{safe_group}"'


def classify(source_group: str, extinf: str, url: str) -> str:
    text = f"{extinf} {url}".lower()
    if any(k in text for k in BEIN_KEYS):
        return "Sports - beIN"
    if source_group == "Morocco":
        return "Morocco"
    if source_group == "Kids" or any(k in text for k in KIDS_KEYS):
        return "Kids"
    if source_group == "News - Arabic" or (
        source_group == "Regions - Arab World" and any(k in text for k in NEWS_KEYS)
    ):
        return "News - Arabic"
    return source_group


def main() -> None:
    seen = set()
    rows = []

    for group_name, url in SOURCES:
        try:
            content = fetch_text(url)
        except Exception as e:
            print(f"[WARN] {group_name}: {e}")
            continue

        extinf = None
        for raw_line in content.splitlines():
            line = raw_line.strip()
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
                final_group = classify(group_name, extinf or "", line)
                tag = set_group(extinf or f"#EXTINF:-1,{final_group}", final_group)
                rows.append((final_group, tag, line))
                extinf = None

    order = {"Sports - beIN": 0, "Morocco": 1, "News - Arabic": 2, "Kids": 3}
    rows.sort(key=lambda r: (order.get(r[0], 99), r[0]))

    out = ["#EXTM3U"]
    for _, tag, url in rows:
        out.append(tag)
        out.append(url)

    OUTPUT_FILE.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"[OK] Saved {len(rows)} channels to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
