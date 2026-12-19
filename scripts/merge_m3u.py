import re
import urllib.request
from pathlib import Path

SOURCES = [
    # Live TV (prioritized & clean groups)
    ("Sports - beIN", "https://iptv-org.github.io/iptv/categories/sports.m3u"),
    ("Morocco", "https://iptv-org.github.io/iptv/countries/ma.m3u"),
    ("News - Arabic", "https://iptv-org.github.io/iptv/languages/ara.m3u"),
    ("Kids", "https://iptv-org.github.io/iptv/categories/kids.m3u"),
    # Extra regions & categories
    ("Regions - Arab World", "https://iptv-org.github.io/iptv/regions/arab.m3u"),
    ("Regions - Africa", "https://iptv-org.github.io/iptv/regions/afr.m3u"),
    ("Countries - Egypt", "https://iptv-org.github.io/iptv/countries/eg.m3u"),
    ("Countries - Saudi Arabia", "https://iptv-org.github.io/iptv/countries/sa.m3u"),
    ("Countries - UAE", "https://iptv-org.github.io/iptv/countries/ae.m3u"),
    ("Countries - Algeria", "https://iptv-org.github.io/iptv/countries/dz.m3u"),
    ("Countries - Tunisia", "https://iptv-org.github.io/iptv/countries/tn.m3u"),
    ("Countries - France", "https://iptv-org.github.io/iptv/countries/fr.m3u"),
    ("Countries - Spain", "https://iptv-org.github.io/iptv/countries/es.m3u"),
    ("Countries - Turkey", "https://iptv-org.github.io/iptv/countries/tr.m3u"),
    ("Categories - Movies", "https://iptv-org.github.io/iptv/categories/movies.m3u"),
    ("Categories - Series", "https://iptv-org.github.io/iptv/categories/series.m3u"),
    ("Categories - Documentary", "https://iptv-org.github.io/iptv/categories/documentary.m3u"),
    ("Categories - Music", "https://iptv-org.github.io/iptv/categories/music.m3u"),
    ("Categories - Entertainment", "https://iptv-org.github.io/iptv/categories/entertainment.m3u"),
]

OUTPUT_FILE = Path("playlist.m3u")

BEIN_KEYWORDS = ("bein", "beinsport", "be in sport", "بي إن")
NEWS_KEYWORDS = ("aljazeera", "alarabiya", "sky news", "bbc arabic", "france 24", "alhadath", "asharq", "الجزيرة", "العربية", "الحدث")
KIDS_KEYWORDS = ("spacetoon", "cartoon", "disney", "nick", "mbc3", "jeem", "baraem", "kids", "طيور")


def fetch_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def classify_group(source_group: str, extinf: str, stream_url: str) -> str:
    haystack = f"{extinf} {stream_url}".lower()

    if any(k in haystack for k in BEIN_KEYWORDS):
        return "Sports - beIN"
    if source_group == "Morocco":
        return "Morocco"
    if any(k in haystack for k in KIDS_KEYWORDS) or source_group == "Kids":
        return "Kids"
    if source_group == "News - Arabic" or (
        source_group == "Regions - Arab World" and any(k in haystack for k in NEWS_KEYWORDS)
    ):
        return "News - Arabic"

    return source_group


def set_group_title(extinf: str, group_name: str) -> str:
    safe_group = group_name.replace('"', "")
    if re.search(r'group-title="[^"]*"', extinf):
        return re.sub(r'group-title="[^"]*"', f'group-title="{safe_group}"', extinf, count=1)
    if "," in extinf:
        prefix, title = extinf.split(",", 1)
        return f'{prefix} group-title="{safe_group}",{title}'
    return f'{extinf} group-title="{safe_group}"'


def main() -> None:
    seen_urls = set()
    entries = []

    for source_group, url in SOURCES:
        try:
            content = fetch_text(url)
        except Exception as exc:
            print(f"[WARN] Failed {source_group} ({url}): {exc}")
            continue

        lines = [line.strip() for line in content.splitlines() if line.strip()]
        current_extinf = None

        for line in lines:
            if line.startswith("#EXTINF"):
                current_extinf = line
            elif
