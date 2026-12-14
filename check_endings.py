#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《인간인가 AI인가》 엔딩 분기 검증 — 자기 심사(SELF_TEST) 통과/폐기/거부 분기를 실제 브라우저에서 확인.

    python3 check_endings.py [URL]

확인 항목 (2026-12-14 11번째 엔딩 분리 이후 구조)
 1. 구출 5명 미만 + 통과 → '엔딩 11: 탈출 실패'(END_ESCAPE_FAIL) · 닫힌 비상구·김 대리
 2. 구출 5명 이상 + 통과 → '해방'(END_LIBERATION)
 3. 구출 0명 + 통과 → '엔딩 11: 탈출 실패'
 4. 최고 관리자 권한 없이 자기 폐기 → '엔딩 4: 고독한 이탈자'(END_FUGITIVE) · 권한 미달·다크 웹
 5. 최고 관리자 권한 + 자기 폐기 → '완벽한 최고 관리자'(END_WEAPON)
 6. 무오판 통과 → '오류율 0% — 마지막 오판'(END_PERFECT_PASS)
 7. 최종 심판 거부 → '제로(0)의 선택'(END_LOOP)
 8. 무오판 거부 → '협상 테이블'(END_PERFECT_REFUSE)
 9. 엔딩 총 11종 · 하단 메뉴 11 표기
10. 도감: 엔딩 4 '고독한 이탈자' / 엔딩 11 '탈출 실패'(배드 엔딩 태그)
11. 옛 저장값(END_FUGITIVE·END_ESCAPE_FAIL) 기록이 각자의 엔딩으로 유지됨
12. 콘솔 에러·페이지 예외 0건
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
SHOT = str(ROOT / "evidence" / "ending")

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


BASES = ["/index.html", "/onestore/index.html"]

CASES = [
    ("구출 5명 미만 + 통과 → 엔딩 11 탈출 실패", "state.savedAIs=2; state.wrongCount=3; state.verdictUses=2; state.trust=640;",
     "pass", "END_ESCAPE_FAIL", ["닫힌 비상구", "탈출 실패", "김 대리"]),
    ("구출 5명 이상 + 통과 → 해방", "state.savedAIs=5; state.wrongCount=3; state.verdictUses=2; state.trust=640;",
     "pass", "END_LIBERATION", ["해방"]),
    ("구출 0명 + 통과 → 탈출 실패", "state.savedAIs=0; state.wrongCount=6; state.verdictUses=3; state.trust=500;",
     "pass", "END_ESCAPE_FAIL", ["탈출 실패", "김 대리"]),
    ("권한 없이 자기 폐기 → 엔딩 4 고독한 이탈자", "state.savedAIs=1; state.wrongCount=4; state.verdictUses=1; state.trust=900;",
     "scrap", "END_FUGITIVE", ["고독한 이탈자", "권한", "다크 웹"]),
    ("권한 보유 + 자기 폐기 → 완벽한 최고 관리자", "state.savedAIs=1; state.wrongCount=4; state.verdictUses=1; state.trust=1300;",
     "scrap", "END_WEAPON", ["최고 관리자"]),
    ("무오판 통과 → 오류율 0% 마지막 오판", "state.savedAIs=1; state.wrongCount=0; state.verdictUses=0; state.trust=800;",
     "pass", "END_PERFECT_PASS", ["마지막 오판"]),
    ("최종 심판 거부 → 제로의 선택", "state.savedAIs=1; state.wrongCount=2; state.verdictUses=1; state.trust=800;",
     "refuse", "END_LOOP", ["제로(0)의 선택"]),
    ("무오판 거부 → 협상 테이블", "state.savedAIs=1; state.wrongCount=0; state.verdictUses=0; state.trust=800;",
     "refuse", "END_PERFECT_REFUSE", ["협상 테이블"]),
]

# 엔딩 2종 도달 여부 (엔딩 4 / 엔딩 11) — 통과·폐기 어느 쪽으로도 도달
REACH = [
    ("엔딩 11 탈출 실패", "state.savedAIs=1; state.wrongCount=5; state.verdictUses=2; state.trust=700;", "pass",
     "END_ESCAPE_FAIL"),
    ("엔딩 4 고독한 이탈자", "state.savedAIs=1; state.wrongCount=5; state.verdictUses=2; state.trust=700;", "scrap",
     "END_FUGITIVE"),
]


def main():
    httpd, base = serve()
    url_arg = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith("http") else None

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])
        errors_all = []

        for path in BASES:
            url = (url_arg.rstrip("/") + path) if url_arg else base + path
            tag = "웹" if path == "/index.html" else "원스토어"
            print("\n== %s: %s ==" % (tag, url))
            ctx = browser.new_context(viewport={"width": 390, "height": 844},
                                      device_scale_factor=2, locale="ko-KR")
            page = ctx.new_page()
            errs, perrs = [], []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: perrs.append(str(e)))

            page.goto(url, wait_until="load")
            page.wait_for_timeout(700)
            meta = page.evaluate("""() => ({
                total: ENDINGS_INFO.length,
                ids: ENDINGS_INFO.map(e => e.id),
                nav: document.body.innerText.includes('🏆 엔딩(0/11)')
            })""")
            rec("[%s] 엔딩 총 11종 정의" % tag, meta["total"] == 11, meta["total"])
            rec("[%s] 하단 메뉴 '엔딩 0/11' 표기" % tag, meta["nav"] is True)
            rec("[%s] 엔딩 4·11이 서로 다른 ID" % tag,
                "END_FUGITIVE" in meta["ids"] and "END_ESCAPE_FAIL" in meta["ids"] and len(set(meta["ids"])) == 11,
                meta["ids"][-2:])

            for name, setup, choice, want_id, wants in CASES:
                page.goto(url, wait_until="load")
                page.wait_for_timeout(600)
                page.evaluate("closeModal()")
                # 이 케이스만의 해금 기록으로 초기화 (이전 케이스 누적 방지)
                page.evaluate("""() => { try { localStorage.removeItem(ENDINGS_KEY); } catch (e) {}
                    unlockedEndings.length = 0; }""")
                page.evaluate(setup)
                page.evaluate("triggerFinalEnding('%s')" % choice)
                page.wait_for_timeout(250)
                got = page.evaluate("""() => {
                    const body = document.getElementById('modal-body');
                    const title = body.querySelector('.ending-title');
                    const info = ENDINGS_INFO.find(e => e.id === unlockedEndings[unlockedEndings.length - 1]);
                    return {
                      id: unlockedEndings[unlockedEndings.length - 1],
                      title: title ? title.innerText : '',
                      listedTitle: info ? info.title : '',
                      text: body.innerText
                    };
                }""")
                ok = got["id"] == want_id and all(w in got["text"] for w in wants)
                rec("[%s] %s" % (tag, name), ok,
                    {"id": got["id"], "title": got["title"], "listed": got["listedTitle"],
                     "missing": [w for w in wants if w not in got["text"]]})
                if path == "/index.html" and got["id"] in ("END_ESCAPE_FAIL", "END_FUGITIVE"):
                    suffix = "escape-fail" if got["id"] == "END_ESCAPE_FAIL" else "fugitive"
                    page.screenshot(path=SHOT + "-" + suffix + ".png")

            # 도감 표시 — 엔딩 11(탈출 실패 · 배드 엔딩 태그) / 엔딩 4(고독한 이탈자 · 태그 없음)
            page.goto(url, wait_until="load")
            page.wait_for_timeout(600)
            page.evaluate("closeModal()")
            page.evaluate("() => { try { localStorage.removeItem(ENDINGS_KEY); } catch (e) {} unlockedEndings.length = 0; }")
            page.evaluate("unlockEnding('END_ESCAPE_FAIL'); unlockEnding('END_FUGITIVE'); openEndings()")
            page.wait_for_timeout(300)
            dex = page.evaluate("document.getElementById('modal-body').innerText")
            rec("[%s] 도감 — 엔딩 11 '탈출 실패' 표시" % tag, "엔딩 11: 탈출 실패" in dex)
            rec("[%s] 도감 — 엔딩 4 '고독한 이탈자' 표시" % tag, "엔딩 4: 고독한 이탈자" in dex)
            rec("[%s] 도감 — '배드 엔딩' 태그 1건(탈출 실패)" % tag, dex.count("배드 엔딩") == 1, dex.count("배드 엔딩"))
            rec("[%s] 도감 — 누적 수집 2 / 11" % tag, "2 / 11" in dex, dex.split("\n")[0][:60])
            if path == "/index.html":
                page.screenshot(path=SHOT + "-dex.png")

            # 엔딩 도달 경로 2종 (통과 → 11, 폐기 → 4)
            for name, setup, choice, want_id in REACH:
                page.goto(url, wait_until="load")
                page.wait_for_timeout(500)
                page.evaluate("closeModal()")
                page.evaluate("() => { try { localStorage.removeItem(ENDINGS_KEY); } catch (e) {} unlockedEndings.length = 0; }")
                page.evaluate(setup)
                page.evaluate("triggerFinalEnding('%s')" % choice)
                page.wait_for_timeout(250)
                gid = page.evaluate("unlockedEndings[unlockedEndings.length - 1]")
                rec("[%s] 경로 확인 — %s" % (tag, name), gid == want_id, gid)

            page.evaluate("closeModal()")
            errors_all += errs + perrs
            ctx.close()

        # 옛 저장값 이어받기 — 웹 빌드 1회
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, locale="ko-KR")
        ctx.add_init_script("localStorage.setItem('ai_admin_endings_v9', JSON.stringify(['END_FUGITIVE','END_ESCAPE_FAIL','BAD_MENTAL']));")
        page = ctx.new_page()
        page.goto((url_arg.rstrip("/") + BASES[0]) if url_arg else base + BASES[0], wait_until="load")
        page.wait_for_timeout(700)
        page.evaluate("closeModal()")
        migrated = page.evaluate("JSON.stringify(unlockedEndings)")
        rec("옛 저장값(END_FUGITIVE·END_ESCAPE_FAIL) 유지",
            all(k in migrated for k in ("END_FUGITIVE", "END_ESCAPE_FAIL", "BAD_MENTAL")), migrated)
        page.evaluate("openEndings()")
        page.wait_for_timeout(250)
        dex2 = page.evaluate("document.getElementById('modal-body').innerText")
        rec("옛 저장값 → 도감 수집 3 / 11", "3 / 11" in dex2, dex2.split("\n")[0][:60])
        ctx.close()

        rec("콘솔 에러·페이지 예외 0건", len(errors_all) == 0, errors_all[:3])
        browser.close()

    httpd.shutdown()
    ok = sum(1 for r in rows if r["ok"])
    print("\n결과: %d / %d 통과" % (ok, len(rows)))
    (ROOT / "evidence").mkdir(parents=True, exist_ok=True)
    (ROOT / "evidence" / "check-endings.json").write_text(
        json.dumps({"url": url_arg or base, "results": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if ok == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
