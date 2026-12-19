import re
import urllib.request

SOURCES = [
    ("Arab World", "https://iptv-org.github.io/iptv/regions/arab.m3u"),
    ("Morocco", "https://iptv-org.github.io/iptv/countries/ma.m3u"),
    ("Egypt", "https://iptv-org.github.io/iptv/countries/eg.m3u"),
    ("Saudi Arabia", "https://iptv-org.github.io/iptv/countries/sa.m3u"),
    ("UAE", "https://iptv-org.github.io/iptv/countries/ae.m3u"),
    ("Qatar", "https://iptv-org.github.io/iptv/countries/qa.m3u"),
    ("Kuwait", "https://iptv-org.github.io/iptv/countries/kw.m3u"),
    ("Algeria", "https://iptv-org.github.io/iptv/countries/dz.m3u"),
    ("Tunisia", "https://iptv-org.github.io/iptv/countries/tn.m3u"),
    ("Africa", "https://iptv-org.github.io/iptv/regions/afr.m3u"),
    ("France", "https://iptv-org.github.io/iptv/countries/fr.m3u"),
    ("Spain", "https://iptv-org.github.io/iptv/countries/es.m3u"),
    ("Germany", "https://iptv-org.github.io/iptv/countries/de.m3u"),
    ("Italy", "https://iptv-org.github.io/iptv/countries/it.m3u"),
    ("United Kingdom", "https://iptv-org.github.io/iptv/countries/uk.m3u"),
    ("Asia", "https://iptv-org.github.io/iptv/regions/asia.m3u"),
    ("Turkey", "https://iptv-org.github.io/iptv/countries/tr.m3u"),
    ("India", "https://iptv-org.github.io/iptv/countries/in.m3u"),
    ("Japan", "https://iptv-org.github.io/iptv/countries/jp.m3u"),
    ("Americas", "https://iptv-org.github.io/iptv/regions/amer.m3u"),
    ("United States", "https://iptv-org.github.io/iptv/countries/us.m3u"),
    ("Canada", "https://iptv-org.github.io/iptv/countries/ca.m3u"),
    ("Brazil", "https://iptv-org.github.io/iptv/countries/br.m3u"),
    ("Sports", "https://iptv-org.github.io/iptv/categories/sports.m3u"),
    ("Movies", "https://iptv-org.github.io/iptv/categories/movies.m3u"),
    ("Series", "https://iptv-org.github.io/iptv/categories/series.m3u"),
    ("Kids", "https://iptv-org.github.io/iptv/categories/kids.m3u"),
    ("News", "https://iptv-org.github.io/iptv/categories/news.m3u"),
    ("Documentary", "https://iptv-org.github.io/iptv/categories/documentary.m3u"),
    ("Music", "https://iptv-org.github.io/iptv/categories/music.m3u"),
    ("Entertainment", "https://iptv-org.github.io/iptv/categories/entertainment.m3u"),
]

BEIN_GROUP = "00 - beIN Sports"
BEIN_PATTERN = re.compile(r"\bbein(\s*sports)?\b", re.I)

MOROCCO_GROUP = "01 - Morocco"
MOROCCO_PATTERN = re.compile(
    r"\b("
    r"morocco|maroc|maghrib|ma|"
    r"al aoula|laayoune|laâyoune|dakhla|tamazight|arryadia|arradia|assadissa|ethaqafia|m24|"
    r"2m|medi1|chada|tele maroc|télé maroc|el maghribia|al maghribia|"
    r"snrt|hit radio|radio mars|aswat|mfm|cap radio|radio 2m|atlantic radio|chada fm|medradio|radio plus|yabiladi|luxe radio"
    r")\b",
    re.I,
)

OUTPUT_FILE = "playlist.m3u"


def set_group(extinf: str, group: str) -> str:
    if re.search(r'group-title="[^"]*"', extinf):
        return re.sub(r'group-title="[^"]*"', f'group-title="{group}"', extinf)
    if "," in extinf:
        head, tail = extinf.rsplit(",", 1)
        return f'{head} group-title="{group}",{tail}'
    return f'{extinf} group-title="{group}"'


def fetch_lines(url: str) -> list[str]:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        text = resp.read().decode("utf-8", errors="ignore")
    return [line.strip() for line in text.splitlines() if line.strip()]


def main() -> None:
    seen_urls: set[str] = set()
    bein_entries: list[tuple[str, str]] = []
    morocco_entries: list[tuple[str, str]] = []
    other_entries: list[tuple[str, str]] = []

    for group_name, url in SOURCES:
        try:
            lines = fetch_lines(url)
        except Exception as exc:
            print(f"[SKIP] {group_name}: {exc}")
            continue

        i = 0
        while i < len(lines):
            if (
                lines[i].startswith("#EXTINF:")
                and i + 1 < len(lines)
                and not lines[i + 1].startswith("#")
            ):
                extinf, stream_url = lines[i], lines[i + 1]
                if stream_url not in seen_urls:
                    seen_urls.add(stream_url)
                    if BEIN_PATTERN.search(extinf):
                        bein_entries.append((set_group(extinf, BEIN_GROUP), stream_url))
                    elif group_name == "Morocco" or MOROCCO_PATTERN.search(extinf):
                        morocco_entries.append((set_group(extinf, MOROCCO_GROUP), stream_url))
                    else:
                        other_entries.append((set_group(extinf, group_name), stream_url))
                i += 2
            else:
                i += 1

    out = ["#EXTM3U"]
    for extinf, stream_url in bein_entries + morocco_entries + other_entries:
        out.append(extinf)
        out.append(stream_url)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    print(
        f"Done. beIN: {len(bein_entries)}, Morocco: {len(morocco_entries)}, "
        f"Other: {len(other_entries)}, Total: {len(seen_urls)}"
    )


if __name__ == "__main__":
    main()
