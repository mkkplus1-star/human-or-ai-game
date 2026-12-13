#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《인간인가 AI인가》 라이브 검증 — 실제 브라우저로 플레이 흐름을 한 번 돌린다.

    python3 check_live.py [URL] [--shots 접두]

확인 항목
 1. 첫 방문: 저장 데이터가 없는데 '이어서 심사하시겠습니까?' 모달이 뜨지 않는지(오탐 방지)
 2. 프롤로그 → 첫 사건 카드 렌더
 3. 딥 스캔(무료) 결과 표시
 4. 정답 판정: state의 trueType을 읽어 올바른 버튼을 눌렀을 때 승진 포인트가 오르고 다음 사건으로 넘어가는지
 5. 오답 판정: 일부러 반대로 눌렀을 때 페널티(멘탈·예산·승진 포인트)가 적용되는지
 6. 보상형 광고 보상: 승인 전 즉시 지급 경로(멘탈 +15% / 예산 +50 C), 건당 1회 제한
 7. 상점 구매·도감·엔딩 모달
 8. 엔딩 화면(멘탈 0) 표시
 9. 새로고침 후 '이어하기' 모달 · 이어하기 동작
10. localStorage를 막은 환경에서도 게임이 뜨고 판정이 되는지 (예외 없음)
11. 콘솔 에러·페이지 예외 0건
"""
import json
import sys

from playwright.sync_api import sync_playwright

CHROME = "/workspace/.chromelibs/chrome-wrap.sh"
URL = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith("http") else \
    "https://mkkplus1-star.github.io/human-or-ai-game/"

results = []


def record(name, ok, detail=""):
    results.append((name, ok, detail))
    print(("OK   " if ok else "FAIL ") + name + ((" — " + str(detail)) if detail else ""))


def new_page(browser, width=390, height=844, init=None):
    ctx = browser.new_context(viewport={"width": width, "height": height},
                              device_scale_factor=2, locale="ko-KR")
    if init:
        ctx.add_init_script(init)
    page = ctx.new_page()
    errors, pageerrors = [], []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: pageerrors.append(str(e)))
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(1200)
    return ctx, page, errors, pageerrors


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])

        # ---- 1~7: 정상 플레이 ----
        ctx, page, errors, pageerrors = new_page(browser)

        modal_open = page.evaluate("document.getElementById('modal').style.display === 'flex'")
        modal_title = page.inner_text("#modal-body")[:80].replace("\n", " ")
        record("첫 방문에 이어하기 모달이 뜨지 않음", modal_open and "프롤로그" in modal_title,
               modal_title)
        record("프롤로그 팝업 표시", "프롤로그" in modal_title, modal_title)

        # 프롤로그 닫기 → 첫 사건 카드
        page.click("text=임무 수락 및 첫 번째 심사 시작")
        page.wait_for_timeout(400)
        card = page.evaluate("({id: document.getElementById('card-id').innerText, name: document.getElementById('card-name').innerText, speech: document.getElementById('card-speech').innerText})")
        record("첫 사건 카드 렌더", bool(card["name"]) and card["id"].startswith("FILE #"), card["id"])

        # 딥 스캔
        page.click("#btn-scan")
        page.wait_for_timeout(300)
        scan_visible = page.evaluate("getComputedStyle(document.getElementById('scan-result')).display !== 'none'")
        scan_text = page.inner_text("#scan-result")[:60]
        record("딥 스캔 결과 표시", scan_visible and "딥 스캔" in scan_text, scan_text)

        # 정답 판정 (state에서 실제 정체를 읽어 지침과 대조)
        before = page.evaluate("({trust: state.trust, index: state.index, mental: state.mental, money: state.money})")
        truth = page.evaluate("""(() => { const c = state.cases[state.index];
            return { trueType: c.trueType, directiveMatch: c.directiveMatch, willScrap: c.directiveMatch === 'scrap' }; })()""")
        right_btn = "#btn-scrap" if truth["willScrap"] else "#btn-pass"
        page.click(right_btn)
        page.wait_for_timeout(700)
        # 판정 후 팝업(뉴스/이벤트)이 뜨면 확인 버튼으로 닫는다
        for _ in range(4):
            if page.evaluate("document.getElementById('modal').style.display === 'flex'"):
                page.evaluate("closeModal()")
                page.wait_for_timeout(250)
        after = page.evaluate("({trust: state.trust, index: state.index, money: state.money, log: state.lastLog})")
        record("정답 판정 → 승진 포인트 증가·다음 사건", after["trust"] > before["trust"] and after["index"] == before["index"] + 1,
               {"전": before, "후": {"trust": after["trust"], "index": after["index"]}})

        # 오답 판정
        before2 = page.evaluate("({trust: state.trust, index: state.index, mental: state.mental, money: state.money})")
        truth2 = page.evaluate("""(() => { const c = state.cases[state.index];
            return { willScrap: c.directiveMatch === 'scrap' }; })()""")
        wrong_btn = "#btn-pass" if truth2["willScrap"] else "#btn-scrap"
        page.click(wrong_btn)
        page.wait_for_timeout(700)
        for _ in range(4):
            if page.evaluate("document.getElementById('modal').style.display === 'flex'"):
                page.evaluate("closeModal()")
                page.wait_for_timeout(250)
        after2 = page.evaluate("({trust: state.trust, index: state.index, mental: state.mental, money: state.money, log: state.lastLog})")
        record("오답 판정 → 페널티(멘탈 또는 예산 감소)",
               after2["mental"] < before2["mental"] or after2["money"] < before2["money"],
               {"전": before2, "후": {"mental": after2["mental"], "money": after2["money"]}})

        # 보상형 광고 (승인 전 즉시 지급)
        page.evaluate("state.mental = 50; state.money = 100; updateHUD();")
        page.click("#reward-mental")
        page.wait_for_timeout(600)
        mental_after = page.evaluate("({mental: state.mental, claims: state.adClaims, log: state.lastLog})")
        record("보상형(멘탈) 즉시 지급 +15%",
               mental_after["mental"] == 65 and mental_after["claims"]["mental"] == 1,
               mental_after)
        disabled = page.evaluate("document.getElementById('reward-mental').disabled")
        record("같은 사건에서 멘탈 보상 1회 제한", disabled is True, disabled)

        page.evaluate("state.money = 100; updateHUD();")
        page.click("#reward-money")
        page.wait_for_timeout(600)
        money_after = page.evaluate("({money: state.money, claims: state.adClaims})")
        record("보상형(예산) 즉시 지급 +50 C", money_after["money"] == 150 and money_after["claims"]["money"] == 1, money_after)

        # 다음 사건에서는 다시 열리는지
        page.evaluate("renderCard(); state.index += 1; renderCard();")
        page.wait_for_timeout(300)
        rearmed = page.evaluate("!document.getElementById('reward-mental').disabled")
        record("다음 사건에서 보상 다시 열림", rearmed is True, rearmed)
        page.evaluate("state.index -= 1; renderCard();")

        # 상점
        page.evaluate("state.money = 1000; updateHUD();")
        page.click("text=🛠️ 장비상점")
        page.wait_for_timeout(400)
        shop_items = page.evaluate("document.querySelectorAll('.shop-item').length")
        page.evaluate("buyGear('poly', 120)")
        page.wait_for_timeout(300)
        gear = page.evaluate("({poly: state.gear.poly, money: state.money})")
        record("상점 열림·장비 구매", shop_items >= 6 and gear["poly"] and gear["money"] == 880, {"items": shop_items, "state": gear})
        page.evaluate("closeModal()")

        # 상담
        page.evaluate("state.money = 100; state.mental = 40; updateHUD();")
        page.click("text=☕ 상담(-40C)")
        page.wait_for_timeout(300)
        counsel = page.evaluate("({mental: state.mental, money: state.money})")
        record("상담(-40 C, 멘탈 +50%)", counsel["mental"] == 90 and counsel["money"] == 60, counsel)

        # 도감·엔딩
        page.click("text=📁 도감")
        page.wait_for_timeout(300)
        dex_ok = "누적 판별 도감" in page.inner_text("#modal-body")
        page.evaluate("closeModal()")
        page.click("text=🏆 엔딩")
        page.wait_for_timeout(300)
        endings_text = page.inner_text("#modal-body")
        record("도감·엔딩 모달", dex_ok and "엔딩 달성 현황" in endings_text, endings_text[:40].replace("\n", " "))
        page.evaluate("closeModal()")

        record("콘솔 에러 0건", len(errors) == 0, errors[:3])
        record("페이지 예외 0건", len(pageerrors) == 0, pageerrors[:3])

        # ---- 8: 엔딩 화면 ----
        page.evaluate("state.mental = 0; renderCard();")
        page.wait_for_timeout(500)
        ending_txt = page.inner_text("#modal-body")
        record("엔딩 화면 표시", "엔딩" in ending_txt and "에필로그" in ending_txt, ending_txt[:60].replace("\n", " "))
        page.screenshot(path="/workspace/work/human-or-ai-game/screenshots/_check-ending.png")

        # ---- 9: 새로고침 후 이어하기 ----
        page.evaluate("state.mental = 80; saveState();")
        page.reload(wait_until="load")
        page.wait_for_timeout(1200)
        modal2 = page.evaluate("document.getElementById('next')")  # noop
        start_choice = page.evaluate("document.getElementById('modal').style.display === 'flex' && document.getElementById('modal-body').innerText.includes('이어')") 
        record("새로고침 후 '이어서 심사하시겠습니까?' 모달", start_choice is True,
               page.inner_text("#modal-body")[:40].replace("\n", " "))
        page.click("text=이어하기")
        page.wait_for_timeout(400)
        resumed = page.evaluate("({mental: state.mental, idx: state.index, id: document.getElementById('card-id').innerText})")
        record("이어하기 정상 복원", resumed["mental"] == 80 and resumed["id"].startswith("FILE #"), resumed)

        ctx.close()

        # ---- 10: localStorage 차단 환경 ----
        ctx2, page2, errors2, pageerrors2 = new_page(
            browser,
            init="Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked'); } });")
        body_ok = page2.evaluate("document.getElementById('card-name').innerText.length > 0")
        page2.click("text=임무 수락 및 첫 번째 심사 시작")
        page2.wait_for_timeout(400)
        id2 = page2.evaluate("document.getElementById('card-id').innerText")
        record("localStorage 차단 환경에서도 실행", body_ok and id2.startswith("FILE #"), id2)
        record("localStorage 차단 시 콘솔/예외 없음", len(errors2) == 0 and len(pageerrors2) == 0 and body_ok,
               {"console": errors2[:3], "page": pageerrors2[:3]})
        ctx2.close()
        browser.close()

    ok_count = sum(1 for _, ok, _ in results if ok)
    print("\n결과: %d / %d 통과" % (ok_count, len(results)))
    out = [{"name": n, "ok": o, "detail": str(d)} for n, o, d in results]
    open("/workspace/work/human-or-ai-game/evidence/check-live.json", "w", encoding="utf-8").write(
        json.dumps({"url": URL, "results": out}, ensure_ascii=False, indent=2))

    # ---- 11: 스크린샷 (스토어용) ----
    return 0 if ok_count == len(results) else 1


if __name__ == "__main__":
    import os
    os.makedirs("/workspace/work/human-or-ai-game/evidence", exist_ok=True)
    raise SystemExit(main())
