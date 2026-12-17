#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""itch.io 업로드용 self-contained 빌드 (en/index.html → dist/itch/index.html).

    python3 en/build_itch.py

itch.io는 ZIP 루트의 index.html을 iframe으로 띄운다. 그래서 이 빌드에서는
  - GA4 스크립트(외부 요청) 제거
  - ../icons 를 가리키는 파비콘 링크 제거
  - 상·하단 애드센스 자리(빈 점선 박스) 제거
  - canonical/OG/hreflang 제거(iframe 안에서는 의미 없음)
만 하고, 게임 로직·밸런스·localStorage(_en 키)는 그대로 둔다.
보상형 광고는 AD_CONFIG가 비어 있으므로 예전처럼 즉시 지급된다.
"""
import pathlib
import re
import shutil
import sys
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "index.html"
OUTDIR = HERE.parent / "dist" / "itch"
OUT = OUTDIR / "index.html"
ZIP = OUTDIR / "human-or-ai-en.zip"


def strip(html, pattern, label, expect=1):
    new, n = re.subn(pattern, "", html, flags=re.S)
    if n != expect:
        sys.exit("%s: expected %d removals, got %d" % (label, expect, n))
    return new


def main() -> int:
    html = SRC.read_text(encoding="utf-8")

    html = strip(html, r'\s*<!-- GA4: visits / page views -->\s*<script async src="https://www\.googletagmanager\.com/gtag/js\?id=G-NTSP6HP2P4"></script>\s*<script>\s*window\.dataLayer.*?</script>', "GA4")
    html = strip(html, r'\s*<link rel="icon"[^>]*>', "favicon-32")
    html = strip(html, r'\s*<link rel="apple-touch-icon"[^>]*>', "apple-touch-icon")
    html = strip(html, r'\s*<link rel="canonical"[^>]*>', "canonical")
    html = strip(html, r'\s*<link rel="alternate" hreflang="[^"]*"[^>]*>', "hreflang", expect=3)
    html = strip(html, r'\s*<!-- Top ad slot \(before AdSense approval: placeholder\) -->\s*<div class="ad-slot" id="ad-top"></div>', "ad-top")
    html = strip(html, r'\s*<!-- Bottom ad slot \(before AdSense approval: placeholder\) -->\s*<div class="ad-slot" id="ad-bottom"></div>', "ad-bottom")
    # iframe 밖으로 나가는 링크는 '한국어' 하나만 남긴다 (itch에서는 아웃바운드 링크 허용)
    html = re.sub(
        r'<div style="text-align:center; font-size:11px; color:var\(--sub\); padding:2px 0 4px;">.*?</div>',
        '<div style="text-align:center; font-size:11px; color:var(--sub); padding:2px 0 4px;">Korean version: '
        '<a href="https://mkkplus1-star.github.io/human-or-ai-game/" target="_blank" rel="noopener" style="color:var(--accent);">인간인가 AI인가</a></div>',
        html,
        count=1,
        flags=re.S,
    )

    OUTDIR.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    shutil.copyfile(HERE / "playgama-ads.js", OUTDIR / "playgama-ads.js")

    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(OUT, "index.html")
        z.write(HERE / "playgama-ads.js", "playgama-ads.js")

    checks = [
        ("no GA4", "googletagmanager" not in html),
        ("no ad slots", 'id="ad-top"' not in html and 'id="ad-bottom"' not in html),
        ("no ../ refs", "../" not in html),
        ("game intact", "ENDINGS_INFO" in html and "const CASE_POOL" in html),
        ("adapter kept", "AdBridge" in html and "playgama-ads.js" in html),
        ("zip has index.html", "index.html" in zipfile.ZipFile(ZIP).namelist()),
    ]
    for name, ok in checks:
        print(("OK   " if ok else "FAIL ") + name)
    print("dist/itch/index.html:", OUT.stat().st_size, "bytes")
    print("dist/itch/human-or-ai-en.zip:", ZIP.stat().st_size, "bytes")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
