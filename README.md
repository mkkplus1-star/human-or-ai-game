# 인간인가 AI인가

2040년 AI 보안통제국의 신입 감별관이 되어 인간과 불법 AI를 판별하는 심사 시뮬레이션 게임.
진술 로그·생체 신호·딥 스캔·센서 보조 지표를 대조해 **인간(통과)** 과 **AI(폐기)** 를 판정하고,
승진과 함께 60건의 심사를 통과하며 11가지 엔딩을 수집한다.

- 웹(라이브): https://mkkplus1-star.github.io/human-or-ai-game/
- 원스토어 Web 상품 실행 페이지: https://mkkplus1-star.github.io/human-or-ai-game/onestore/
- 개인정보처리방침: https://mkkplus1-star.github.io/human-or-ai-game/privacy.html

## 구조

| 경로 | 내용 |
| --- | --- |
| `src/game-raw.html` | 사용자가 제미나이로 만든 원본 HTML (가공 없이 보관) |
| `build_web.py` | 원본 → `index.html` 웹판 생성 (GA4·광고 자리·PWA 배선 주입) |
| `index.html` | GitHub Pages 배포본 (`build_web.py` 산출물, 커밋 대상) |
| `manifest.webmanifest` · `sw.js` · `privacy.html` · `icons/` | PWA · MS 스토어 등록 자산 |
| `make_icons.py` | 아이콘·스토어 로고 재생성 (PIL, 코드로 그림) |
| `screenshots/` | 스토어·매니페스트용 스크린샷 (1920×1080 / 390×844) |
| `check_live.py` | 라이브 URL 브라우저 검증(첫 방문·판정·상점·도감·엔딩·광고 보상·콘솔 에러) |
| `check_endings.py` | 엔딩 분기 검증 — 자기 심사 통과/폐기/거부 시 해방·탈출 실패(엔딩 11)·고독한 이탈자(엔딩 4)·최고 관리자·오류율 0%·제로의 선택이 정확히 갈리는지, 엔딩 11종 도감 표시까지 |
| `check_final_consistency.py` | 최종 심판(TEST-999) 화면 검증 — 인간 엔딩과 충돌하는 단정 문구(심박수 데이터 없음·파형 99%·'인간이라고 믿는 오류')가 없는지, 생체·센서·지령 문구와 END_HUMAN 분기 확인 |
| `check_scrap_popup.py` | 폐기 판정 반응 팝업(showScrapReactionPopup)·팝업 단일 버튼·다음 사건 진행 검증 |
| `tools_recover_raw.py` | 사용자가 라이브(빌드) HTML을 내려받아 수정해 보낸 경우, `build_web.py` 주입분만 걷어내 `src/game-raw.html` 원본을 복원 (빌드 재현성 유지) |
| `shoot.py` | 라이브 URL 스크린샷 촬영 |
| `ms-store/` | MS 스토어(PWABuilder 패키지·목록 문구·제출 기록) |
| `onestore/` | 원스토어 Web 상품 실행 페이지 빌드 (`build.py` 산출물 + `one-bridge.js`) |
| `onestore-assets/` | 원스토어 판매 자산(아이콘·그래픽·스크린샷·판매정보 문구) |

## 광고 자리 (애드센스 배너 + 보상형)

- `AD_CONFIG` — `index.html` 스크립트의 `광고 자리` 블록
  - `adsenseClient: ''` → 애드센스 승인 후 `'ca-pub-1789929172356675'` 입력
  - `adsenseSlots: { top: '', bottom: '' }` → 광고 단위(슬롯) ID 입력
  - `h5Rewarded: true` → AdSense H5 보상형(`adBreak`) 훅 사용
- **배너**: `#ad-top`(HUD 위)·`#ad-bottom`(하단 메뉴 아래) 56px 자리. 값이 비어 있으면 `웹 · 광고 자리(승인 전)` 플레이스홀더, 채우면 `adsbygoogle.js` + `<ins class="adsbygoogle">` 동적 로드.
- **보상형**: `7팀 비공식 지원` 카드의 `claimReward('mental'|'money')` → `adBreak({type:'reward'})`.
  심사 건(state.index)마다 각 1회, **멘탈 +15% / 예산 +50 C**. 승인 전에는 광고 호출 없이 즉시 지급되어 플레이가 막히지 않고,
  승인 후 광고가 없을 때만 8초 데모를 보여준 뒤 지급한다.
- **GA4 이벤트**: `ad_reward_click`(`ad_status: pending|live`), `ad_impression`, `ad_reward_granted`.
- 게임 로직·문항·밸런스는 광고 코드와 분리되어 있다(광고를 모두 꺼도 게임은 그대로 동작).

## 빌드·검증

```bash
python3 build_web.py           # src/game-raw.html → index.html
python3 make_icons.py          # icons/ · ms-store/listing/ · onestore-assets/ 아이콘
python3 check_live.py https://mkkplus1-star.github.io/human-or-ai-game/   # 라이브 검증
python3 check_endings.py https://mkkplus1-star.github.io/human-or-ai-game   # 엔딩 분기 검증(웹·원스토어)
python3 check_final_consistency.py   # 최종 심판(TEST-999) 화면 모순·인간 엔딩 분기 검증(웹·원스토어)
python3 shoot.py               # 라이브 스크린샷 → screenshots/
cd onestore && python3 build.py # index.html(웹판) → onestore/index.html
```

## 배포

- GitHub Pages: `main` 브랜치 루트(`/`) 배포. `/onestore/`는 같은 저장소 하위 경로.
- GA4 `G-NTSP6HP2P4` 로 방문·이벤트 집계.

## 메모

- 게임 저장은 브라우저 `localStorage`(`ai_admin_save_v22` 등)에만 남는다. 계정·서버 없음.
- 첫 방문에는 저장 데이터가 없으므로 `이어하기` 모달이 뜨지 않고 프롤로그가 열린다.
  두 번째 방문부터 저장 데이터 감지 → `이어서 심사하시겠습니까?` 모달이 뜬다.
- 앱(스토어) 판은 웹판을 그대로 감싼 PWA다. 폰 브라우저에서는 웹판을 쓴다.

## 변경 이력

### 2026-12-14 — v22-16 (사용자 수정본 반영)

- 엔딩 3(END_WEAPON) 힌트를 실제 조건으로 수정 — '승진 포인트 1,120점 이상'
- 직급 표기 정리 — `rankLevel` 주석에 Lv.1~4 명시, 4단계 명칭 '최고 관리자 내정자'(옛 '최고 관리자 (국장)')
- 인트로 감별 등급 설명·승진 팝업에 보안인가 Lv.(`getClearanceLevel()`) 표기 추가
- 팝업 '건너뛰기' 버튼 제거 → '계속하기' 단일 버튼(이벤트 팝업·뉴스 팝업)
- 폐기 판정 시 대상자 반응 팝업 `showScrapReactionPopup()` 추가(인간/AI 반응 3종, 케이스 ID 해시로 고정 선택, 팝업 큐 순서 유지)
- 2·3단계 긴급 지침 문구 명확화 — 공인·보호(폐기 금지)·폐기 보류 개체와 '변종 AI로 간주'·'특별 감사 지침 대상' 명시 기준 추가
- 사용자가 보낸 파일은 빌드된 라이브 HTML이라 `tools_recover_raw.py`로 주입분을 걷어 원본을 복원 → `python3 build_web.py` 산출이 첨부 파일과 **바이트 동일**(md5 `b70d6057…390f`)임을 확인
