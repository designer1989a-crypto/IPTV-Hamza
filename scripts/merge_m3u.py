import re
import urllib.request
from pathlib import Path

SOURCES = [
    # Regions
    ("Regions - Arab World", "https://iptv-org.github.io/iptv/regions/arab.m3u"),
    ("Regions - Africa", "https://iptv-org.github.io/iptv/regions/afr.m3u"),
    ("Regions - Asia", "https://iptv-org.github.io/iptv/regions/asia.m3u"),
    ("Regions - Americas", "https://iptv-org.github.io/iptv/regions/amer.m3u"),

    # Countries
    ("Countries - Morocco", "https://iptv-org.github.io/iptv/countries/ma.m3u"),
    ("Countries - Egypt", "https://iptv-org.github.io/iptv/countries/eg.m3u"),
    ("Countries - Saudi Arabia", "https://iptv-org.github.io/iptv/countries/sa.m3u"),
    ("Countries - UAE", "https://iptv-org.github.io/iptv/countries/ae.m3u"),
    ("Countries - Qatar", "https://iptv-org.github.io/iptv/countries/qa.m3u"),
    ("Countries - Kuwait", "https://iptv-org.github.io/iptv/countries/kw.m3u"),
    ("Countries - Algeria", "https://iptv-org.github.io/iptv/countries/dz.m3u"),
    ("Countries - Tunisia", "https://iptv-org.github.io/iptv/countries/tn.m3u"),
    ("Countries - France", "https://iptv-org.github.io/iptv/countries/fr.m3u"),
    ("Countries - Spain", "https://iptv-org.github.io/iptv/countries/es.m3u"),
    ("Countries - Germany", "https://iptv-org.github.io/iptv/countries/de.m3u"),
    ("Countries - Italy", "https://iptv-org.github.io/iptv/countries/it.m3u"),
    ("Countries - UK", "https://iptv-org.github.io/iptv/countries/uk.m3u"),
    ("Countries - Turkey", "https://iptv-org.github.io/iptv/countries/tr.m3u"),
    ("Countries - India", "https://iptv-org.github.io/iptv/countries/in.m3u"),
    ("Countries - Japan", "https://iptv-org.github.io/iptv/countries/jp.m3u"),
    ("Countries - USA", "https://iptv-org.github.io/iptv/countries/us.m3u"),
    ("Countries - Canada", "https://iptv-org.github.io/iptv/countries/ca.m3u"),
    ("Countries - Brazil", "https://iptv-org.github.io/iptv/countries/br.m3u"),

    # Categories
    ("Categories - Sports", "https://iptv-org.github.io/iptv/categories/sports.m3u"),
    ("Categories - Movies", "https://iptv-org.github.io/iptv/categories/movies.m3u"),
    ("Categories - Series", "https://iptv-org.github.io/iptv/categories/series.m3u"),
    ("Categories - Kids", "https://iptv-org.github.io/iptv/categories/kids.m3u"),
    ("Categories - News", "https://iptv-org.github.io/iptv/categories/news.m3u"),
    ("Categories - Documentary", "https://iptv-org.github.io/iptv/categories/documentary.m3u"),
    ("Categories - Music", "https://iptv-org.github.io/iptv/categories/music.m3u"),
    ("Categories - Entertainment", "https://iptv-org.github.io/iptv/categories/entertainment.m3u"),
]

OUTPUT_FILE = Path("playlist.m3u")


def fetch_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def add_or_replace_group(extinf: str, group_name: str) -> str:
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

    for group_name, url in SOURCES:
        try:
            content = fetch_text(url)
        except Exception as exc:
            print(f"[WARN] Failed {group_name} ({url}): {exc}")
            continue

        lines = [line.strip() for line in content.splitlines() if line.strip()]
        current_extinf = None

        for line in lines:
            if line.startswith("#EXTINF"):
                current_extinf = line
            elif line.startswith("#"):
                continue
            else:
                stream_url = line
                if stream_url in seen_urls:
                    current_extinf = None
                    continue
                seen_urls.add(stream_url)

                extinf = current_extinf or f"#EXTINF:-1,{group_name}"
                extinf = add_or_replace_group(extinf, group_name)
                entries.append((extinf, stream_url))
                current_extinf = None

    out_lines = ["#EXTM3U"]
    for extinf, stream_url in entries:
        out_lines.append(extinf)
        out_lines.append(stream_url)

    OUTPUT_FILE.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {len(entries)} channels to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
