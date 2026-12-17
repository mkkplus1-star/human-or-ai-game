#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《Human or AI?》 영문판 라이브 점검 — 데스크톱(1440x900) · 모바일(390x844).

    python3 en/verify_en.py [URL]

- 첫 화면 → 프롤로그 수락 → 심사 카드 → 딥 스캔(광고 자리) → 상점 모달
- 콘솔 에러 · pageerror · 가로 넘침(scrollWidth) 확인, 스크린샷 저장
"""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

CHROME = "/workspace/.chromelibs/chrome-wrap.sh"
URL = sys.argv[1] if len(sys.argv) > 1 else "https://mkkplus1-star.github.io/human-or-ai-game/en/"
OUT = pathlib.Path("/workspace/work/human-or-ai-game/screenshots/en")
OUT.mkdir(parents=True, exist_ok=True)

IGNORE = ("googletagmanager", "googlesyndication", "playgama.com/ads", "google-analytics")


def run(pw, name, w, h):
    browser = pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": w, "height": h})
    errors, pageerrors, failed = [], [], []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: pageerrors.append(str(e)))
    page.on("requestfailed", lambda r: failed.append(f"{r.url} :: {r.failure}"))

    page.goto(URL, wait_until="load")
    page.wait_for_timeout(1200)

    def close_any_modal(max_tries=4):
        for _ in range(max_tries):
            if page.evaluate("document.getElementById('modal').style.display === 'flex'"):
                page.evaluate("closeModal()")
                page.wait_for_timeout(350)
            else:
                return True
        return page.evaluate("document.getElementById('modal').style.display !== 'flex'")

    def overflow():
        return page.evaluate("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth")

    res = {"viewport": f"{w}x{h}", "url": page.url, "title": page.title()}
    res["overflow_first"] = overflow()
    res["ad_slots"] = page.evaluate("({top: !!document.getElementById('ad-top') && document.getElementById('ad-top').innerHTML.length > 0, bottom: !!document.getElementById('ad-bottom') && document.getElementById('ad-bottom').innerHTML.length > 0})")
    page.screenshot(path=str(OUT / f"en-{name}-01-first.png"), full_page=False)

    # prologue → first case
    page.evaluate("showOpeningPrologue()")
    page.wait_for_timeout(300)
    page.click("text=Accept the Mission and Begin the First Adjudication")
    page.wait_for_timeout(1500)
    res["modal_cleared"] = close_any_modal()
    res["case_name"] = page.inner_text("#card-name")
    res["overflow_card"] = overflow()
    page.screenshot(path=str(OUT / f"en-{name}-02-card.png"), full_page=False)

    # deep scan (rewarded ad path — before approval it must unlock with no error)
    page.click("#btn-scan")
    page.wait_for_timeout(1500)
    res["post_scan_modal"] = close_any_modal()
    res["scan_shown"] = page.evaluate("getComputedStyle(document.getElementById('scan-result')).display !== 'none' && document.getElementById('scan-result').innerText.length > 20")
    res["scan_log"] = page.inner_text("#ui-log")[:160]
    res["overflow_scan"] = overflow()
    page.screenshot(path=str(OUT / f"en-{name}-03-scan.png"), full_page=False)

    # shop modal
    page.evaluate("openShop()")
    page.wait_for_timeout(500)
    res["shop_modal"] = page.evaluate("document.getElementById('modal').style.display === 'flex'")
    page.screenshot(path=str(OUT / f"en-{name}-04-shop.png"), full_page=False)
    page.evaluate("closeModal()")
    page.wait_for_timeout(200)

    # verdict button works (advance one case)
    before = page.inner_text("#ui-day")
    page.click("#btn-pass")
    page.wait_for_timeout(900)
    close_any_modal()
    res["day_before"] = before
    res["day_after"] = page.inner_text("#ui-day")
    res["overflow_end"] = overflow()

    res["console_errors"] = [e for e in errors if not any(k in e for k in IGNORE)]
    res["pageerrors"] = pageerrors
    res["request_failed"] = [f for f in failed if not any(k in f for k in IGNORE)]
    browser.close()
    return res


def main() -> int:
    out = {}
    with sync_playwright() as pw:
        out["desktop"] = run(pw, "desktop", 1440, 900)
        out["mobile"] = run(pw, "mobile", 390, 844)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    bad = any(
        v["console_errors"] or v["pageerrors"] or v["overflow_first"] > 0 or v["overflow_card"] > 0
        or v["overflow_scan"] > 0 or not v["scan_shown"] or not v["shop_modal"]
        for v in (out["desktop"], out["mobile"])
    )
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
