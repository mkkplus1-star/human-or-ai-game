#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원스토어 판매정보용 스크린샷 — /onestore/ 빌드를 360×640으로 띄워 720×1280으로 저장.

    python3 onestore/shoot.py [URL]
"""
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

CHROME = "/workspace/.chromelibs/chrome-wrap.sh"
URL = sys.argv[1] if len(sys.argv) > 1 else "https://mkkplus1-star.github.io/human-or-ai-game/onestore/"
OUT = "/workspace/work/human-or-ai-game/onestore-assets/screens"
RAW = OUT + "/raw"
os.makedirs(RAW, exist_ok=True)
os.makedirs(OUT, exist_ok=True)


def shot(pg, name):
    path = f"{RAW}/{name}.png"
    pg.screenshot(path=path)
    im = Image.open(path).convert("RGB").resize((720, 1280), Image.LANCZOS)
    out = f"{OUT}/{name}-720x1280.png"
    im.save(out, optimize=True)
    print(out, os.path.getsize(out), "bytes")


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])
    ctx = b.new_context(viewport={"width": 360, "height": 640}, device_scale_factor=3, locale="ko-KR")
    pg = ctx.new_page()
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(1500)

    # 프롤로그 닫고 첫 사건
    if pg.evaluate("document.getElementById('modal').style.display === 'flex'"):
        pg.click("text=임무 수락 및 첫 번째 심사 시작")
        pg.wait_for_timeout(900)

    # 01: 화면 맨 위 (HUD + 지침 + 카드 시작)
    pg.evaluate("window.scrollTo(0, 0)")
    pg.wait_for_timeout(500)
    shot(pg, "01-main")

    # 02: 판정 버튼이 보이는 위치 + 딥 스캔
    pg.click("#btn-scan")
    pg.wait_for_timeout(1500)
    pg.eval_on_selector(".actions", "el => el.scrollIntoView({block: 'center'})")
    pg.wait_for_timeout(500)
    shot(pg, "02-scan")

    # 03: 장비 상점
    pg.evaluate("state.money = 900; updateHUD(); openShop();")
    pg.wait_for_timeout(700)
    shot(pg, "03-shop")

    ctx.close()
    b.close()
