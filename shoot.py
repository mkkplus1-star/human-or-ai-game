#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""라이브 URL 스크린샷 — 스토어 목록·매니페스트용.

    python3 shoot.py [URL]

산출 (work/human-or-ai-game/screenshots/)
  screenshot-01-main-1920x1080.png     심사 카드(판정 화면)
  screenshot-02-scan-1920x1080.png     딥 스캔 + 센서 보조 지표 + 보상 카드
  screenshot-03-ending-1920x1080.png   엔딩 화면
  screenshot-04-mobile-390x844.png     모바일(390px) 심사 카드
  screenshot-05-mobile-shop-390x844.png 모바일 장비 상점
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

CHROME = "/workspace/.chromelibs/chrome-wrap.sh"
OUT = pathlib.Path("/workspace/work/human-or-ai-game/screenshots")
URL = sys.argv[1] if len(sys.argv) > 1 else "https://mkkplus1-star.github.io/human-or-ai-game/"


def start(page):
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(900)
    if page.evaluate("document.getElementById('modal').style.display === 'flex'"):
        page.evaluate("closeModal()")
        page.wait_for_timeout(300)


def run(page, w, h):
    start(page)
    # 실제 플레이: 첫 사건 수락 → 카드
    page.evaluate("showOpeningPrologue()")
    page.wait_for_timeout(300)
    page.click("text=임무 수락 및 첫 번째 심사 시작")
    page.wait_for_timeout(1300)
    if w <= 800:
        # 모바일: 판정 버튼이 보이도록 카드 위치로 스크롤 (스티키 하단 메뉴가 본문을 가리지 않게)
        page.eval_on_selector(".actions", "el => el.scrollIntoView({block: 'center'})")
        page.wait_for_timeout(500)
    path = OUT / f"screenshot-{'01-main-1920x1080' if w > 800 else '04-mobile-390x844'}.png"
    page.screenshot(path=str(path))
    print(path.name, path.stat().st_size)

    # 센서·딥 스캔: 장비 구매 + 딥 스캔 (실제 상점 구매 흐름)
    page.evaluate("state.money = 900; updateHUD();")
    page.evaluate("buyGear('poly', 120); buyGear('brain', 160); buyGear('empathy', 200)")
    page.evaluate("closeModal(); renderCard();")
    page.wait_for_timeout(300)
    page.click("#btn-scan")
    page.wait_for_timeout(1500)
    if w > 800:
        path = OUT / "screenshot-02-scan-1920x1080.png"
        page.screenshot(path=str(path))
        print(path.name, path.stat().st_size)

    # 모바일: 화면 맨 위(HUD) 상태도 한 장
    if w <= 800:
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(400)
        path = OUT / "screenshot-06-mobile-hud-390x844.png"
        page.screenshot(path=str(path))
        print(path.name, path.stat().st_size)

    # 장비 상점 (모바일)
    if w <= 800:
        page.evaluate("openShop()")
        page.wait_for_timeout(400)
        path = OUT / "screenshot-05-mobile-shop-390x844.png"
        page.screenshot(path=str(path))
        print(path.name, path.stat().st_size)
        page.evaluate("closeModal()")

    # 엔딩 화면 (데스크톱)
    if w > 800:
        page.evaluate("state.rankLevel = 1; state.trust = 45; state.index = 12; state.money = 260; state.mental = 0; renderCard();")
        page.wait_for_timeout(600)
        path = OUT / "screenshot-03-ending-1920x1080.png"
        page.screenshot(path=str(path))
        print(path.name, path.stat().st_size)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])
        for w, h in ((1920, 1080), (390, 844)):
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, locale="ko-KR")
            page = ctx.new_page()
            run(page, w, h)
            ctx.close()
        browser.close()


if __name__ == "__main__":
    main()
