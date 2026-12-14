# 《인간인가 AI인가》 원스토어(ONE store) Web 상품 등록 — 진행 현황

최종 갱신 2026-12-14 22:00 (KST) · 담당: 핸드오프 `🤖-인간인가-ai인가-웹-배포-및-스토어-출시` → `🚀-원스토어-인간인가-ai인가-판매중-전환` → `📱-원스토어-광고-지면-id-3종-게임-반영-배포`

## 1. 결과 요약

| 단계 | 상태 |
| --- | --- |
| 실행 페이지 | **배포 완료** — `https://mkkplus1-star.github.io/human-or-ai-game/onestore/` (HTTP 200) |
| URL 유효성 | **통과 — 등록 가능** (게임 문서 로드·SDK v1.2.0 탑재·SDK 초기화·로딩 100%·게임 실행·오리진 검증·브릿지 응답 전부 성공) |
| 상품 등록 | **완료** — PID `0001014993` · **Web AID `OH01014993`** · AI 게임 `예`(Gemini) · 카테고리 시뮬레이션 · 외부결제 사용안함 |
| 기본정보 | 실행 URL(위) · 유효성 검사 완료 · 화면 방향 **세로** · 광고 적용 **예** |
| 판매정보 | 상품제목 `인간인가 AI인가`(9/50) · 한줄설명 **56자** · 상품설명 **1,014자**(3,000 한도) · 그래픽 1024×578 · 아이콘 512² · 스크린샷 3장(720×1280) · 키워드 7개 · 판매자명 **데일리심 랩** · mkkplus1@gmail.com · 010-6485-2527 · 웹사이트 |
| 배포정보 | 대한민국 |
| 공통정보 | 정보 수집·공유 **예** — 앱 활동(분석)·기기 또는 기타 ID(분석), 나머지 유형 **아니오** · 국외 이전 **미국** · 확률형 아이템 **미포함** |
| 연령등급 | **인증 완료** — MS 스토어 IARC Global Rating ID `a649a22f-fdfd-8272-8ee0-3fd969316aa6` (GRAC 전체이용가) 기존 인증서 사용 등록 |
| 검증 | **검증완료** — 2026-12-14 09:13:38 `판매대기` 승인 (직접 적용 옵션) |
| 인앱 광고 지면 | **발급·반영 완료 (2026-12-14 21:5x)** — 전면 `xGJYD-EY2R-9GSH-AT2E` · 리워드 `xCVMV-338L-4MGR-2WR3`(리워드 지면 1개를 멘탈·야간 수당 2버튼 공용). `one-bridge.js` PLACEMENTS 반영 → `build.py` 재빌드 → 커밋 `8bfb7e3`·`946ddf7` → 라이브 검증 20/20 |
| 판매 상태 | **`판매중`** — 2026-12-14 09:18:49 전환 (사용자 지시) |

상태 흐름: `등록중` → (검증요청) `검증중` → `판매대기` → (상태 버튼) `판매중`.

증빙: `onestore/evidence/onestore-verification-blocked-2026-12-14-0633.png` (당시 PID·Web AID·등록중·검증 차단 사유), `onestore/evidence/onestore-human-ai-selling-2026-12-14.png` (판매중 배지), `onestore/evidence/onestore-human-ai-status-history-2026-12-14.png` (상태변경 히스토리 09:18:49 판매중), `onestore/evidence/onestore-product-list-allselling-2026-12-14.png` (3종 모두 판매중)

## 2. 왜 지금 멈췄나 (IARC)

- MS 스토어 심사는 2026-12-14 06:24 제출(`인증 중`). IARC Live Rating Notice 메일은 이전 두 게임 모두 **제출 다음 날** 도착했다(위험물 12-12 19:50, 화학커리어 12-12 19:55 / 프로신고러 12-11 18:02).
- 06:26 Gmail 확인 시점에 《인간인가 AI인가》 IARC 메일은 아직 없다 → **Global Rating ID 미확보**.
- 그래서 원스토어 `연령등급`을 채울 수 없고, 그 항목만 남아 검증요청이 막혀 있다. 나머지(기본정보·판매정보·배포정보·공통정보·광고 지면 요청)는 모두 끝냈다.
- 원스토어 화면에서 설문을 새로 작성하면 **별도 IARC 등급**이 생겨 MS 스토어 등급과 이중 관리가 된다. 이전 두 게임처럼 **MS 인증서를 그대로 등록**하는 방식으로 맞추기 위해 설문은 진행하지 않았다.

### IARC ID가 오면 할 일 (3단계)
1. Gmail `from:globalratings.com subject:인간인가` → 메일 본문의 **Global Rating ID**(예: 위험물 `9be63b1f-…`) 확인
2. ONEconsole → Apps → PID `0001014993` → `공통정보 > 연령등급` → **인증하기** → `기존 인증서 사용하기`에 ID 입력(상품명 대조로 GRAC 등급 자동 적용)
3. `검증요청` → 배포 옵션(직접 적용) 선택 → 요청. 보통 수 초 안에 승인되어 `판매대기`가 된다. `판매중` 전환은 사용자 확인 후 진행.

## 3. 인앱 광고 지면

- **반영 완료 (2026-12-14 21:5x)** — 발급된 상용 ID: 전면 `xGJYD-EY2R-9GSH-AT2E`, 리워드 `xCVMV-338L-4MGR-2WR3`. `onestore/one-bridge.js`의 `PLACEMENTS`는 이 게임의 보상 키에 맞춰 `{ mental, money, interstitial }` 3개다(exp·stamina 없음).
  - 이 게임의 보상형은 `mental`(멘탈 +15%), `money`(예산 +50 C) 두 종류라 **리워드 지면 1개**를 두 버튼이 함께 쓴다.
- **함께 고친 것**: `AdBridge.init()`이 인라인 스크립트 끝(브리지 모듈 실행 전)에서 돌아 `window.__ONESTORE_ADS__`를 아직 못 읽고 `markLimited()`(="지면 준비 중")가 걸린 채로 남았다. 지면 ID가 들어오면 이 제한이 풀리지 않아 보상 버튼이 영구히 숨는 문제였다 → `build.py`가 init 호출을 `load` 이후로 미루도록 바꿔 해결(다른 두 게임은 원래 `window.onload`에서 init).
- 지면 ID가 없을 때는 보상 버튼이 숨고 "원스토어 리워드 광고 지면을 준비하고 있습니다" 안내만 보이는 안전장치는 그대로 남아 있다(광고 없는 보상 지급 방지).
- 리워드 보상 확인은 SSV 콜백 없이 `showRewarded` 결과(`rewarded`) + `getRewardStatusAsync(requestId)`가 `received`인지 2초 간격 최대 30초 조회로 한다.
- 검증(로컬·라이브, `onestore/check_build.py` **20/20**): 지면 ID 3종 주입·`isLimited` false·보상 버튼 2종 노출·안내 문구 미표시·배지 `원스토어 · 리워드 광고`·외부 광고 0·콘솔/예외 0. 가짜 브리지로 시청 완료 → `{ok:true}`, 중도 이탈 → `{ok:false}`.
- **미확인**: 실제 광고 노출·보상 수신은 원스토어 앱 웹뷰 안에서만 일어난다 → 폰에서 1회 확인 필요.

## 4. 배포 페이지 (`work/human-or-ai-game/onestore/`)

- `index.html` — 웹판(`../index.html`)에서 `build.py`가 생성. 게임 로직·문항·밸런스는 동일.
- `build.py` 변환 내용
  1. `<head>`에 `window.__ONESTORE_BUILD__ = true`
  2. `AD_CONFIG.mode='onestore'` + `AD_CONFIG.onestore.placements`(빈 값)
  3. `loadAdSense`·`renderWebBanner` 본문 제거 → `adsbygoogle`·`pagead2.googlesyndication`·`daumcdn` 문자열 **0건**
  4. 상·하단 배너 자리(`#ad-top`·`#ad-bottom`) `display:none`
  5. 지면 ID가 없으면 `markLimited()` → 보상 버튼 2개 숨김 + 안내 문구, `claimReward` 가드(2026-12-14 지면 ID 반영 후에는 걸리지 않음)
  6. PWA 배선(매니페스트·서비스워커) 제거, canonical을 `/onestore/`로, `one-bridge.js` 모듈 태그 삽입
- `one-bridge.js` — 원스토어 H5 SDK v1.2.0 로드·초기화(`createSDK → initializeAsync → setLoadingProgress(100) → startGameAsync`), pause/resume/exit 저장 훅, `onBackPressed`, `window.__ONESTORE_ADS__` 노출. **`PLACEMENTS`가 지면 ID 자리**.
- `check_build.py` — 로컬/라이브 검증(**20/20 통과**, 2026-12-14 지면 ID 반영 후): 빌드 플래그·브리지·모드·지면 ID 3종 주입·배너 숨김·보상 버튼 2종 노출·안내 문구 미표시·배지·외부 광고 문자열 0·PWA 제거·canonical·가짜 브리지 보상 흐름·카드 렌더·판정 동작·외부 광고 요청 0·콘솔/예외 0. 스토리 팝업이 생기면 닫고 진행한다.
- `shoot.py` — 판매정보 스크린샷(360×640 → 720×1280).
- 재생성: `python3 onestore/build.py`

## 5. 판매 자산 (`work/human-or-ai-game/onestore-assets/`)

| 항목 | 규격 | 파일 | 크기 |
| --- | --- | --- | --- |
| 대표 아이콘 | 512×512 | `icon-512x512.png` | 41KB |
| 그래픽 | 1024×578 | `graphic-1024x578.png` | 67KB |
| 스크린샷 1 | 720×1280 | `screens/01-main-720x1280.png` | 251KB |
| 스크린샷 2 | 720×1280 | `screens/02-scan-720x1280.png` | 255KB |
| 스크린샷 3 | 720×1280 | `screens/03-shop-720x1280.png` | 186KB |

- 재생성: `python3 onestore-assets/make_assets.py`(아이콘·그래픽), `python3 onestore/shoot.py`(스크린샷)
- 판매정보 입력값·문구: `onestore-assets/listing-copy-ko.md`

## 6. 재현용 계정 메모
- 콘솔 아이디: `mkkplus1@naver.com` (vault `dev.onestore.net`)
- 2단계 인증 메일: `mkkplus1@gmail.com` (10분 유효, `gog gmail`로 판독)
- 정산정보는 계정 공통으로 이미 등록됨(우리은행/예금주 이정재) — 상품별 재입력 불필요
- 판매자명은 판매정보에서 `데일리심 랩`으로 입력(계정 기본값은 `mkkplus1@naver.com`)

## 7. 콘솔 조작 메모 (이번에 확인한 것)
- `신규 상품 등록`: 서비스 구분 `정식 상품으로 등록하기` → **AI를 활용한 게임 여부 `예`** → OS는 **Web만** 선택 가능 → 상품제목 입력 → 기본 언어 `한국어`.
- 언어 콤보박스는 목록 항목에 ref가 없어 **키보드 ArrowDown ×4 + Enter**로 골랐다(선택하세요→스페인어→영어→중국어(번체)→한국어).
- `유효성 검사`는 새 탭(`m.onestore.co.kr/.../webgame/verify`)에서 진행되며 결과는 좌측 패널의 `통과 — 등록 가능`. 탭을 닫으면 콘솔로 돌아온다.
- `공통정보 > 기본정보`: 외부결제 `사용안함`을 고르면 확인 팝업이 뜬다. 국외 이전 국가는 이름을 검색한 뒤 **목록의 라벨을 좌표 클릭**해야 선택된다(항목에 ref 없음).
- 스크린샷 3장은 슬롯이 따로 있어 한 번에 올려도 초기화되지 않는다(MS 파트너 센터와 다름).
- 시크릿(비밀번호) 입력 후에는 콘솔 화면 캡처가 막힌다. 판매정보 화면 캡처는 못 했고, 검증요청 화면은 캡처했다.
- 상품현황 목록의 `수정`(연필) 버튼은 PID 그룹명 인라인 편집이라 누르지 않는다. 상품 진입은 **상품제목 셀 클릭**.

## 8. 판매 개시 — `판매대기` → `판매중` (2026-12-14 09:18:49)

- 경로: `dev.onestore.net/dev/apps/product` → 상품제목 `인간인가 AI인가` 셀 클릭 → 좌측 `Web 상품관리 > 기본정보`(`/dev/apps/product/0001014993/web/basic-info`) → **우측 상단 상태 드롭다운 `판매대기`** → `판매중` 선택.
- 콘솔 알림: "상품 상태가 판매중으로 변경되었습니다. ONEconsole에 반영되어 상품이 노출될 때까지 다소 시간이 소요될 수 있습니다."
- 상태변경 히스토리: `2026. 12. 14. 오전 9:18:49 · 판매중` ← `오전 9:13:38 · 판매대기` (KST).
- 상품현황 목록에서 3종(《프로신고러》 `0001014888` · 《위험물》 `0001014939` · 《인간인가 AI인가》 `0001014993`) 모두 `검증완료 / 판매중` 확인.
- 노출면은 이전 두 게임과 동일하게 **원스토어 앱의 원플레이/AI Games 메뉴**(웹 스토어 `m.onestore.co.kr`에는 Web 상품 상세페이지가 생기지 않음).
- ~~인앱 광고 지면은 `발급 처리중`~~ → **2026-12-14 21:5x 반영·푸시 완료**(라이브 20/20). `scheduled-actions/🇰🇷-원스토어-심사·광고지면-확인`(매일 09:00)은 지면 ID가 나왔으므로 종료 검토. 남은 것: 원스토어 앱에서 실제 광고·보상 1회 확인.
