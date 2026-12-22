#!/usr/bin/env python3
"""CricGo channel list -> cricgo.m3u. Each entry: channel logo, name, play-page URL ending with <Capture>."""
import html, re
import requests

SITE = "https://cricgo.pro"
SUFFIX = "<Capture>"
OUT = "cricgo.m3u"
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0 Safari/537.36"

def get(u):
    r = S.get(u, timeout=40); r.raise_for_status(); return r.text

def clean(s): return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def main():
    try: home = get(SITE + "/")
    except Exception as e: print("site down, keeping old file:", e); return
    chans = []
    for path, logo, name in re.findall(r'<a href="(/channels/[^"]+)" class="widget-link">\s*<img src="([^"]+)" alt="([^"]*)"', home):
        if path not in [c[0] for c in chans]: chans.append((path, logo, html.unescape(name)))
    lines, n = ["#EXTM3U"], 0
    for path, logo, name in chans:
        try: t = get(SITE + path)
        except Exception as e: print("skip", path, e); continue
        rows = re.findall(r'<td>([^<]*)</td>\s*<td class="hide-mobile">([^<]*)</td>.*?href="(https?://[^"]+)"', t, re.S)
        seen = []
        for _, lang, url in rows:
            url = html.unescape(url).strip()
            if url in seen: continue
            seen.append(url)
        for i, url in enumerate(seen, 1):
            title = name if len(seen) == 1 else f"{name} {i}"
            lines.append(f'#EXTINF:-1 tvg-id="{path.split("/")[-1].replace("-live-streaming","")}" tvg-name="{title}" tvg-logo="{logo}" group-title="CricGo",{title}')
            lines.append(url + SUFFIX); n += 1
    if n == 0: print("no channels parsed, keeping old file"); return
    open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(len(chans), "channels,", n, "links")

if __name__ == "__main__": main()
