#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""새 v22-16 수정분 확인 — 폐기 판정 반응 팝업(showScrapReactionPopup) 및 팝업 단일 버튼.

    python3 check_scrap_popup.py [URL]

확인
 1. 폐기 판정 시 '🔴 폐기 판정 집행 기록' 팝업이 뜬다 (지침상 폐기 대상에서 폐기 버튼을 눌렀을 때)
 2. 그 팝업의 버튼은 하나뿐이고 '건너뛰기'가 없다
 3. 팝업을 모두 닫으면 다음 사건 카드로 넘어간다
 4. 콘솔 에러·페이지 예외 0건
"""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

CHROME = "/workspace/.chromelibs/chrome-wrap.sh"
URL = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith("http") else \
    "http://127.0.0.1:8766/index.html"

out = []


def record(name, ok, detail=""):
    out.append({"item": name, "ok": bool(ok), "detail": str(detail)[:700]})
    print(("OK   " if ok else "FAIL ") + name + ((" — " + str(detail)[:400]) if detail else ""))


def modal_open(page):
    return page.evaluate("document.getElementById('modal').style.display === 'flex'")


def close_popups(page, limit=8):
    closed = 0
    for _ in range(limit):
        if not modal_open(page):
            break
        page.evaluate("closeModal()")
        page.wait_for_timeout(250)
        closed += 1
    return closed


def main():
    errors, page_errors = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.goto(URL, wait_until="load")
        page.wait_for_selector("#btn-pass", state="visible")
        page.wait_for_timeout(300)
        close_popups(page)   # 프롤로그 등 시작 팝업
        page.wait_for_selector("#btn-scrap", state="visible")

        # 지침상 '폐기'가 정답인 사건이 나올 때까지 정답 판정으로 진행
        target = None
        for _ in range(12):
            truth = page.evaluate("""(() => { const c = state.cases[state.index];
                return { directiveMatch: c.directiveMatch, trueType: c.trueType, id: c.id }; })()""")
            if truth["directiveMatch"] == "scrap":
                target = truth
                break
            page.evaluate("decide('pass')")
            page.wait_for_timeout(500)
            close_popups(page)
            page.wait_for_timeout(200)
        record("폐기 대상 사건 확보", target is not None, target)

        before = page.evaluate("({index: state.index, trust: state.trust})")
        page.evaluate("decide('scrap')")
        page.wait_for_timeout(600)
        text = page.inner_text("#modal") if modal_open(page) else ""
        record("폐기 판정 반응 팝업 표시", "폐기 판정 집행 기록" in text, text[:220])
        btns = page.eval_on_selector_all("#modal button", "els => els.map(e => e.innerText.trim())")
        record("팝업 버튼 1개", len(btns) == 1, btns)
        record("'건너뛰기' 버튼 없음", all("건너뛰기" not in b for b in btns), btns)

        closed = close_popups(page)
        page.wait_for_timeout(300)
        after = page.evaluate("({index: state.index, trust: state.trust, sanity: state.mental, money: state.money})")
        card = page.inner_text("#card-name") if page.query_selector("#card-name") else ""
        record("팝업 닫은 뒤 다음 사건 진행", after["index"] == before["index"] + 1,
               {"before": before, "after": after, "닫은 팝업": closed, "카드": card[:80]})
        record("콘솔 에러 0건", not errors, errors[:5])
        record("페이지 예외 0건", not page_errors, page_errors[:5])
        browser.close()

    path = pathlib.Path(__file__).resolve().parent / "evidence" / "check-scrap-popup.json"
    path.write_text(json.dumps({"url": URL, "results": out}, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = all(r["ok"] for r in out)
    print("\n결과: %d / %d 통과" % (sum(1 for r in out if r["ok"]), len(out)))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
