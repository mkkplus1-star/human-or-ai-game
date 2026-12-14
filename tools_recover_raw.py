#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""배포본(index.html)에서 build_web.py 주입분을 걷어내 src/game-raw.html(사용자 원본)을 복원한다.

사용자가 라이브 페이지(빌드 결과)를 내려받아 수정해 보내는 경우가 있어,
그 파일에서 빌드 주입분만 되돌려 원본을 얻는다. 여러 번 실행해도 같은 결과.

    python3 tools_recover_raw.py <빌드된 html> [--write]
"""
import pathlib
import sys

import build_web as B

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "src" / "game-raw.html"


def undo(html, old, new, label):
    n = html.count(old)
    if n != 1:
        sys.exit("[%s] 되돌릴 조각을 %d건 발견했습니다 (1건이어야 함)" % (label, n))
    return html.replace(old, new, 1)


def main():
    if len(sys.argv) < 2:
        sys.exit("사용법: tools_recover_raw.py <빌드된 html> [--write]")
    path = pathlib.Path(sys.argv[1])
    html = path.read_text(encoding="utf-8")

    # 10) 꼬리 서비스워커 블록
    html = undo(html, B.BODY_TAIL + "</html>", "</script>\n</body>\n</html>", "PWA 꼬리")
    # 9) localStorage 방어
    html = undo(html, "  try { if (localStorage.getItem(SAVE_KEY)) localStorage.removeItem(SAVE_KEY); } catch (e) {}",
                "  if (localStorage.getItem(SAVE_KEY)) localStorage.removeItem(SAVE_KEY);", "부팅 저장소 방어")
    html = undo(html, "  if (minigameTimer) clearInterval(minigameTimer);\n  try { localStorage.removeItem(SAVE_KEY); } catch (e) {}",
                "  if (minigameTimer) clearInterval(minigameTimer);\n  localStorage.removeItem(SAVE_KEY);", "리셋 저장소 방어")
    # 8) updateHUD 끝 보상 카드 갱신
    html = undo(html,
                """    syncLabel.innerText = "보안 권한 연동";
    syncLabel.classList.remove('glitch');
    syncVal.classList.remove('glitch');
  }

  updateRewardCard();
}""",
                """    syncLabel.innerText = "보안 권한 연동";
    syncLabel.classList.remove('glitch');
    syncVal.classList.remove('glitch');
  }
}""", "updateHUD 꼬리")
    # 7) 부팅 광고 초기화
    html = undo(html, "AdBridge.init();\nconst existingSave = parseSavedState();",
                "const existingSave = parseSavedState();", "부팅 광고 초기화")
    # 6) 광고 엔진
    html = undo(html, B.AD_ENGINE, "const soundBtnInit = document.getElementById('btn-sound');", "광고 엔진")
    # 5) 보상 카드 + 하단 광고 자리
    html = undo(html, B.REWARD_CARD, "  <!-- 하단 메뉴 -->", "보상 카드")
    tail_new = """    <button class="nav-btn" onclick="openEndings()">🏆 엔딩(<span id="end-count">0</span>/11)</button>
  </div>
  <!-- 하단 광고 자리 (애드센스 승인 전: 플레이스홀더) -->
  <div class="ad-slot" id="ad-bottom"></div>
</div>
"""
    tail_anchor = """    <button class="nav-btn" onclick="openEndings()">🏆 엔딩(<span id="end-count">0</span>/11)</button>
  </div>
</div>
"""
    html = undo(html, tail_new, tail_anchor, "하단 광고 자리")
    # 4) 상단 광고 자리
    html = undo(html, B.BODY_TOP_AD, '<div class="app">\n', "상단 광고 자리")
    # 3) 광고 CSS
    html = undo(html, B.CSS_EXTRA + "</style>\n</head>", "</style>\n</head>", "광고 CSS")
    # 2) Noto Sans KR
    html = undo(html, "font-family: 'Pretendard', 'Noto Sans KR', -apple-system, BlinkMacSystemFont, sans-serif;",
                "font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;", "폰트 스택")
    # 1) head
    html = undo(html, B.HEAD_EXTRA, "<title>인간인가 AI인가</title>\n", "head")

    if "--write" in sys.argv:
        SRC.write_text(html, encoding="utf-8")
        print("복원 완료:", SRC, len(html.encode("utf-8")), "bytes")
    else:
        out = HERE / "src" / "_recovered_raw.html"
        out.write_text(html, encoding="utf-8")
        print("검토용 저장:", out, len(html.encode("utf-8")), "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
