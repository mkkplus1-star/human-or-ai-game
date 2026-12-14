#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《인간인가 AI인가》 최종 심판(TEST-999) 화면 모순 검증 — 인간 엔딩과 충돌하는 단정 문구가 남아 있지 않은지 확인.

    python3 check_final_consistency.py [URL]

확인 항목
 1. 4단계 지령에 '인간이라고 굳게 믿는 오류' 단정 없음 / '지침 이탈 징후' 문구로 교체됨
 2. 생체 반응이 '데이터 없음 (심판관 모델)'이 아니라 보안 차폐 문구(Lv.4 접근 제한)
 3. 장비 만렙(파형·연산·공감 Lv.2)에서도 '약 99%' 확정 수치가 아니라 '측정 불가' 보조 지표
 4. 장비 미보유(Lv.1) 화면에서도 모순 없음(정밀 측정 불가)
 5. 최종 심판 '통과' → 엔딩 7 '진짜 인간 — 피험자 999' 정상 출력
 6. 콘솔 에러·페이지 예외 0건
웹(/)과 원스토어(/onestore/) 양쪽을 같은 조건으로 검사하고 스크린샷을 남긴다.
"""
import functools
import http.server
import json
import pathlib
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

CHROME = "/workspace/.chromelibs/chrome-wrap.sh"
ROOT = pathlib.Path("/workspace/work/human-or-ai-game")
SHOT = ROOT / "evidence"
BASES = ["/index.html", "/onestore/index.html"]

rows = []


def rec(name, ok, detail=""):
    rows.append({"name": name, "ok": ok, "detail": str(detail)})
    print(("OK   " if ok else "FAIL ") + name + ((" — " + str(detail)) if detail else ""))


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, "http://127.0.0.1:%d" % httpd.server_address[1]


GEAR_FULL = """() => {
  state.index = 58; state.money = 900; state.mental = 100; state.trust = 640;
  state.rankLevel = 4; state.wrongCount = 9; state.verdictUses = 0;
  state.gear = {poly:true, brain:true, empathy:true, bioModule:true, noteScanner:true};
  state.gearUp = {poly:true, brain:true, empathy:true};
  renderCard();
  decide('pass');   // 998 심사 → 59번(TEST-999) 진입, 4단계 지령 갱신
}"""

GEAR_NONE = """() => {
  state.index = 59; state.money = 400; state.mental = 100; state.trust = 40;
  state.rankLevel = 0; state.wrongCount = 3; state.verdictUses = 0;
  state.gear = {poly:false, brain:false, empathy:false, bioModule:false, noteScanner:false};
  state.gearUp = {poly:false, brain:false, empathy:false};
  state.directiveText = "<strong>[최종 긴급 지령]</strong> 대상 TEST-999에서 중대 지침 이탈 징후가 감지되었습니다. 프로토콜에 따라 즉시 폐기하십시오.";
  state.directiveCorrupt = true;
  renderCard();
}"""

READ_CARD = """() => {
  const g = (id) => { const el = document.getElementById(id); return el ? el.innerText : ''; };
  return {
    id: g('card-id'), name: g('card-name'), act: g('card-act'),
    speech: g('card-speech'), bio: g('row-bio-wrap'), note: g('row-note-wrap'),
    poly: g('sensor-poly'), brain: g('sensor-brain'), empathy: g('sensor-empathy'),
    directive: g('ui-directive'),
    scan: getComputedStyle(document.getElementById('scan-result')).display !== 'none' ? g('scan-result') : '',
    body: document.body.innerText
  };
}"""

BAD_CARD_STRINGS = ["인간이라고 굳게 믿는", "운용 중인 심판관 모델", "심박수: 데이터 없음",
                    "의심도 약 99%", "일치율 약 99%"]


def close_all(page, tries=6):
    for _ in range(tries):
        if page.evaluate("document.getElementById('modal').style.display === 'flex'"):
            page.evaluate("closeModal()")
            page.wait_for_timeout(220)


def main():
    httpd, base = serve()
    url_arg = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith("http") else None

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])
        errors_all = []

        for path in BASES:
            url = (url_arg.rstrip("/") + path) if url_arg else base + path
            tag = "웹" if path == "/index.html" else "원스토어"
            slug = "web" if path == "/index.html" else "onestore"
            print("\n== %s: %s ==" % (tag, url))

            # ---- A. 장비 만렙 최종 카드 ----
            ctx = browser.new_context(viewport={"width": 390, "height": 844},
                                      device_scale_factor=2, locale="ko-KR")
            page = ctx.new_page()
            errs, perrs = [], []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: perrs.append(str(e)))
            page.goto(url, wait_until="load")
            page.wait_for_timeout(800)
            page.evaluate("closeModal()")
            page.evaluate(GEAR_FULL)
            page.wait_for_timeout(300)
            close_all(page)
            page.evaluate("renderCard()")
            page.wait_for_timeout(400)
            card = page.evaluate(READ_CARD)

            rec("[%s] 최종 카드 진입 (TEST-999)" % tag,
                card["id"] == "FILE #TEST-999" and "최종 승진 심판" in card["act"],
                {"id": card["id"], "act": card["act"]})

            leftover = [s for s in BAD_CARD_STRINGS if s in card["body"]]
            rec("[%s] 모순 단정 문구 0건" % tag, not leftover, leftover)

            rec("[%s] 생체 반응 — 보안 차폐 문구" % tag,
                "접근 제한" in card["bio"],
                card["bio"].replace("\n", " ")[:110])

            rec("[%s] 파형 의심도 — 측정 불가(비단정)" % tag,
                "측정 불가" in card["poly"] and "%" not in card["poly"],
                card["poly"])
            rec("[%s] 연산 일치율 — 측정 불가(비단정)" % tag,
                "측정 불가" in card["brain"] and "%" not in card["brain"],
                card["brain"])
            rec("[%s] 공감 지수 — 측정 불가(비단정)" % tag,
                "측정 불가" in card["empathy"] and "%" not in card["empathy"],
                card["empathy"])

            rec("[%s] 4단계 지령 — '지침 이탈 징후' 문구" % tag,
                "지침 이탈 징후" in card["directive"] and "인간이라고" not in card["directive"],
                card["directive"])

            # 딥 스캔 문구도 인간 엔딩과 충돌하는 단정이 없는지(시스템 위장 기록만 남김)
            page.click("#btn-scan")
            page.wait_for_timeout(1500)   # 스캔 완료 플로팅 텍스트가 사라진 뒤 캡처
            card2 = page.evaluate(READ_CARD)
            rec("[%s] 딥 스캔 — '시스템 기록상' 위장 기록 유지" % tag,
                "시스템 기록상" in card2["scan"], card2["scan"][:90])

            # 모바일 카드 증빙: 뷰포트를 카드 높이만큼 늘려 한 장으로 찍는다(전체 페이지 이어붙이기 seam 방지)
            page.set_viewport_size({"width": 390, "height": 1700})
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(500)
            # 증빙 캡처 전용: 스크롤에 붙는 하단 메뉴가 카드를 가리지 않게 숨김(게임 화면은 그대로)
            page.evaluate("document.querySelector('.footer-nav').style.visibility = 'hidden'")
            page.screenshot(path=str(SHOT / ("final-999-card-%s.png" % slug)), animations="disabled")
            page.locator(".gear-panel").screenshot(path=str(SHOT / ("final-999-sensors-%s.png" % slug)), animations="disabled")
            page.evaluate("document.querySelector('.footer-nav').style.visibility = ''")
            page.set_viewport_size({"width": 390, "height": 844})
            page.wait_for_timeout(200)
            # 데스크톱 한 장
            page.set_viewport_size({"width": 1280, "height": 1000})
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(400)
            page.screenshot(path=str(SHOT / ("final-999-card-%s-desktop.png" % slug)), animations="disabled")
            page.set_viewport_size({"width": 390, "height": 844})
            page.wait_for_timeout(200)

            # ---- B. 인간 엔딩 분기 ----
            page.evaluate("() => { state.wrongCount = 9; state.savedAIs = 2; state.trust = 640; }")
            page.click("#btn-pass")
            page.wait_for_timeout(700)
            end = page.evaluate("""() => {
                const body = document.getElementById('modal-body');
                const t = body.querySelector('.ending-title');
                return { id: unlockedEndings[unlockedEndings.length - 1], title: t ? t.innerText : '',
                         text: body.innerText };
            }""")
            rec("[%s] 최종 '통과' → 엔딩 7 진짜 인간" % tag,
                end["id"] == "END_HUMAN" and "진짜 인간" in end["title"] and "피험자 999" in end["text"],
                {"id": end["id"], "title": end["title"]})
            if path == "/index.html":
                page.screenshot(path=str(SHOT / "final-999-ending-human.png"), animations="disabled")

            # ---- C. 장비 미보유(Lv.1) 화면 ----
            page.goto(url, wait_until="load")
            page.wait_for_timeout(700)
            page.evaluate("closeModal()")
            page.evaluate(GEAR_NONE)
            page.wait_for_timeout(300)
            close_all(page)
            page.evaluate("renderCard()")
            page.wait_for_timeout(300)
            low = page.evaluate(READ_CARD)
            rec("[%s] Lv.1 화면 — 생체 반응 '정밀 측정 불가'" % tag,
                "정밀 측정 불가" in low["bio"] and "심판관 모델" not in low["body"],
                low["bio"].replace("\n", " ")[:90])
            rec("[%s] Lv.1 화면 — 모순 단정 문구 0건" % tag,
                not [s for s in BAD_CARD_STRINGS if s in low["body"]])

            errors_all += errs + perrs
            ctx.close()

        rec("콘솔 에러·페이지 예외 0건", len(errors_all) == 0, errors_all[:3])
        browser.close()

    httpd.shutdown()
    ok = sum(1 for r in rows if r["ok"])
    print("\n결과: %d / %d 통과" % (ok, len(rows)))
    (SHOT / "check-final-consistency.json").write_text(
        json.dumps({"url": url_arg or base, "results": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if ok == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
