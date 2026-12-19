#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《인간인가 AI인가》 웹판 생성기.

    python3 build_web.py

- 원본: src/game-raw.html (사용자가 제미나이로 만든 HTML 그대로. 게임 로직·문항·밸런스는 손대지 않는다)
- 산출: index.html (GitHub Pages 배포본)
- 넣는 것
  1. GA4(G-NTSP6HP2P4) · 메타/OG/canonical/theme-color
  2. 상·하단 애드센스 자리(56px) — 승인 전에는 플레이스홀더
  3. 보상형 광고 어댑터(AD_CONFIG · AdBridge, adBreak type:'reward') + 7팀 비공식 지원 카드
     (멘탈 +15% / 예산 +50 C, 심사 건당 각 1회). 승인 전에는 광고 호출 없이 즉시 지급.
  4. GA4 광고 이벤트(ad_reward_click · ad_impression · ad_reward_granted)
  5. PWA 배선(manifest · 서비스워커 · 아이콘)
- 여러 번 실행해도 같은 산출이 나온다(원본에서 매번 새로 만든다).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "src" / "game-raw.html"
OUT = HERE / "index.html"

HEAD_EXTRA = """<title>인간인가 AI인가</title>
    <meta name="description" content="2040년 AI 보안통제국의 신입 감별관이 되어 인간과 불법 AI를 판별하는 심사 시뮬레이션. 진술 로그·생체 신호·딥 스캔을 대조해 통과와 폐기를 결정하고, 승진과 함께 11가지 엔딩을 수집하는 무료 웹게임.">
    <meta property="og:title" content="인간인가 AI인가">
    <meta property="og:description" content="인간과 구별되지 않는 AI를 판별하는 심사 시뮬레이션 — 진술·생체 신호·딥 스캔으로 판정하고 60건의 심사를 통과하세요.">
    <meta property="og:type" content="website">
    <meta property="og:url" content="https://mkkplus1-star.github.io/human-or-ai-game/">
    <meta name="theme-color" content="#0d1117">
    <link rel="canonical" href="https://mkkplus1-star.github.io/human-or-ai-game/">
    <link rel="alternate" hreflang="ko" href="https://mkkplus1-star.github.io/human-or-ai-game/">
    <link rel="alternate" hreflang="en" href="https://mkkplus1-star.github.io/human-or-ai-game/en/">
    <link rel="alternate" hreflang="x-default" href="https://mkkplus1-star.github.io/human-or-ai-game/en/">

    <!-- GA4: 방문·조회수 추적 -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-NTSP6HP2P4"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){dataLayer.push(arguments);}
        gtag('js', new Date());
        gtag('config', 'G-NTSP6HP2P4');
    </script>
    <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet">

    <!-- PWA-STORE-HEAD:BEGIN (build_web.py 자동 삽입. 손으로 고치지 말 것) -->
    <link rel="manifest" href="./manifest.webmanifest">
    <meta name="mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-title" content="인간인가 AI인가">
    <link rel="apple-touch-icon" href="./icons/apple-touch-icon-180.png">
    <link rel="icon" type="image/png" sizes="32x32" href="./icons/favicon-32.png">
    <link rel="icon" type="image/png" sizes="192x192" href="./icons/icon-192.png">
    <!-- PWA-STORE-HEAD:END -->
"""

CSS_EXTRA = """
  /* ===== 광고 자리(애드센스 배너 · 보상형) — 레이아웃만, 게임 로직과 무관 ===== */
  .ad-slot { width: 100%; min-height: 56px; }
  .ad-slot-empty {
    background-image: repeating-linear-gradient(45deg, rgba(139,148,158,.07) 0 8px, transparent 8px 16px);
    border: 1px dashed var(--border);
    border-radius: 10px;
    min-height: 56px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    font-size: 10.5px;
    color: var(--sub);
    padding: 0 10px;
  }
  .ad-slot-empty b {
    font-size: 9px; letter-spacing: .18em; font-weight: 800; color: var(--sub);
    border: 1px solid var(--border); border-radius: 4px; padding: 1px 5px;
  }
  @keyframes adBar { from { width: 0%; } to { width: 100%; } }
  .ad-progress { animation: adBar var(--ad-sec, 5s) linear forwards; }

  /* 7팀 비공식 지원(보상형 광고) 카드 */
  .reward-card { background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 9px 10px; display: flex; flex-direction: column; gap: 7px; }
  .reward-head { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .reward-head strong { font-size: 11.5px; color: var(--warn); }
  .reward-badge { font-size: 9px; color: var(--sub); white-space: nowrap; }
  .reward-btns { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .reward-btn {
    background: #21262d; border: 1px solid var(--border); color: var(--text);
    border-radius: 8px; padding: 7px 4px; font-size: 11.5px; font-weight: 700;
    cursor: pointer; line-height: 1.35; transition: .15s;
  }
  .reward-btn span { font-size: 10px; font-weight: 600; color: var(--sub); }
  .reward-btn:hover:not(:disabled) { border-color: var(--warn); background: rgba(210,153,34,.12); }
  .reward-btn:disabled { opacity: .5; cursor: default; }

  /* 보상형 데모 오버레이 (승인 전 · 광고 없음) */
  .ad-demo-overlay {
    position: fixed; inset: 0; z-index: 400; background: rgba(3,6,10,.92);
    display: flex; align-items: center; justify-content: center; padding: 16px;
  }
  .ad-demo-box {
    width: 100%; max-width: 300px; background: #161b22; border: 1px solid #30363d;
    border-radius: 14px; padding: 18px; text-align: center; display: flex;
    flex-direction: column; gap: 9px; box-shadow: 0 18px 50px rgba(0,0,0,.6);
  }
"""

BODY_TOP_AD = """<div class="app">
  <!-- 상단 광고 자리 (애드센스 승인 전: 플레이스홀더) -->
  <div class="ad-slot" id="ad-top"></div>
"""

REWARD_CARD = """  <!-- 7팀 비공식 지원 — 보상형 광고 (심사 건당 각 1회) -->
  <div class="reward-card" id="reward-card">
    <div class="reward-head">
      <strong>🎁 7팀 비공식 지원 (심사 건당 각 1회)</strong>
      <span class="reward-badge" id="reward-badge">광고 자리(승인 전)</span>
    </div>
    <div class="reward-btns">
      <button class="reward-btn" id="reward-mental" onclick="claimReward('mental')">📺 멘탈 회복<br><span>+15%</span></button>
      <button class="reward-btn" id="reward-money" onclick="claimReward('money')">📺 야간 수당<br><span>+50 C</span></button>
    </div>
  </div>

  <!-- 하단 메뉴 -->"""

AD_ENGINE = r"""// ==========================================================
// 광고 자리 (애드센스 배너 + H5 보상형 광고 어댑터)
//   - 게임 로직·문항·밸런스는 건드리지 않고 '광고 자리'만 맡는다.
//   - AD_CONFIG.adsenseClient·adsenseSlots를 채우면 실제 광고로 바뀌고,
//     비어 있으면 '웹 · 광고 자리(승인 전)' 플레이스홀더가 표시된다.
//   - 보상형은 승인 전(adsenseClient === '')에 광고를 부르지 않고 즉시 지급된다.
// ==========================================================
const AD_CONFIG = {
  adsenseClient: '',                        // 애드센스 승인 후 'ca-pub-1789929172356675' 입력
  adsenseSlots: { top: '', bottom: '' },    // 광고 단위(슬롯) ID
  h5Rewarded: true,                         // AdSense H5 보상형(adBreak) 훅 사용
  demoSeconds: 8,                           // 승인 후 광고가 없을 때만 쓰는 짧은 대기
  rewards: {
    mental: { icon: '📺', title: '멘탈 회복권 시청 · 멘탈 +15%' },
    money:  { icon: '📺', title: '야간 수당 지원 시청 · 예산 +50 C' },
    scan:   { icon: '📺', title: '딥 스캔 시청 · 정밀 메모리 데이터 열람' }
  }
};

function adConfigured() {
  return !!AD_CONFIG.adsenseClient;
}

function gtagEvent(name, params) {
  try { if (typeof gtag === 'function') gtag('event', name, params || {}); } catch (e) {}
}

const AdBridge = (function () {
  function loadAdSense() {
    const client = AD_CONFIG.adsenseClient;
    if (!client || document.getElementById('adsbygoogle-js')) return;
    const s = document.createElement('script');
    s.id = 'adsbygoogle-js';
    s.async = true;
    s.crossOrigin = 'anonymous';
    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + encodeURIComponent(client);
    document.head.appendChild(s);
  }

  function placeholder(el, label, detail) {
    if (!el) return;
    el.innerHTML = '<div class="ad-slot-empty"><b>AD</b><span>' + label + ' · ' + detail + '</span></div>';
  }

  function renderWebBanner(which) {
    const el = document.getElementById('ad-' + which);
    if (!el) return;
    const client = AD_CONFIG.adsenseClient;
    const slot = AD_CONFIG.adsenseSlots[which];
    if (client && slot) {
      el.innerHTML =
        '<div style="display:flex;justify-content:space-between;font-size:9px;color:var(--sub);padding:0 2px;"><span style="font-weight:bold;">광고</span><span>Google AdSense</span></div>' +
        '<ins class="adsbygoogle" style="display:block" data-ad-client="' + client + '" data-ad-slot="' + slot + '" data-ad-format="auto" data-full-width-responsive="true"></ins>';
      try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
    } else {
      placeholder(el, '웹 · 광고 자리(승인 전)', '승인 후 자동 표시');
    }
  }

  // H5 보상형 광고 (adBreak type:'reward') — 끝까지 본 경우에만 reward
  function h5Rewarded(type) {
    return new Promise((resolve) => {
      let rewarded = false, settled = false;
      const done = (r) => { if (!settled) { settled = true; resolve(r); } };
      try {
        window.adBreak({
          type: 'reward',
          name: 'human_or_ai_' + type,
          beforeReward: (showAdFn) => { try { showAdFn(); } catch (e) { done({ ok: false, reason: 'error' }); } },
          adDismissed: () => {},
          adViewed: () => { rewarded = true; },
          adBreakDone: (info) => {
            const status = (info && info.breakStatus) || 'done';
            done({ ok: rewarded && status !== 'frequencyCapped' && status !== 'other', reason: rewarded ? 'rewarded' : status });
          }
        });
      } catch (e) { done({ ok: false, reason: 'error' }); }
      setTimeout(() => done({ ok: false, reason: 'timeout' }), 45000);
    });
  }

  // 승인 후 광고가 없을 때만: 게임 안에서 도는 짧은 데모 시청(외부 광고 재생 아님)
  function demoRewarded(type) {
    return new Promise((resolve) => {
      const sec = AD_CONFIG.demoSeconds;
      const overlay = document.createElement('div');
      overlay.id = 'ad-demo-overlay';
      overlay.className = 'ad-demo-overlay';
      overlay.innerHTML =
        '<div class="ad-demo-box">' +
          '<div style="font-size:10px;font-weight:700;letter-spacing:.16em;color:var(--sub);">AD · 광고 자리 (승인 전 데모)</div>' +
          '<div style="font-size:32px;">📺</div>' +
          '<div style="font-size:15px;font-weight:800;">리워드 광고 준비 중</div>' +
          '<div style="font-size:12px;color:var(--sub);">' + AD_CONFIG.rewards[type].title + ' 지급까지 <b id="ad-demo-sec" style="color:var(--warn);">' + sec + '</b>초</div>' +
          '<div style="width:100%;height:6px;background:#0d1117;border-radius:99px;overflow:hidden;"><div class="ad-progress" style="height:100%;background:var(--warn);--ad-sec:' + sec + 's;"></div></div>' +
          '<button id="ad-demo-cancel" style="background:none;border:0;color:var(--sub);font-size:11px;font-weight:700;text-decoration:underline;cursor:pointer;">그만 보기</button>' +
        '</div>';
      document.body.appendChild(overlay);
      let left = sec, closed = false;
      const tick = setInterval(() => {
        left--;
        const el = document.getElementById('ad-demo-sec');
        if (el) el.textContent = Math.max(0, left);
        if (left <= 0) finish(true);
      }, 1000);
      function finish(ok) {
        if (closed) return;
        closed = true;
        clearInterval(tick);
        overlay.remove();
        resolve({ ok, reason: ok ? 'demo' : 'canceled' });
      }
      const cancelBtn = document.getElementById('ad-demo-cancel');
      if (cancelBtn) cancelBtn.onclick = () => finish(false);
    });
  }

  function init() {
    loadAdSense();
    renderWebBanner('top');
    renderWebBanner('bottom');
    updateRewardCard();
  }

  async function showRewarded(type) {
    gtagEvent('ad_reward_click', { reward_type: type, env: 'web', ad_status: adConfigured() ? 'live' : 'pending' });
    // 승인 전에는 광고를 부르지 않고 즉시 지급 → 플레이가 막히지 않는다
    if (!adConfigured()) return { ok: true, reason: 'pending' };
    if (AD_CONFIG.h5Rewarded && typeof window.adBreak === 'function') {
      const r = await h5Rewarded(type);
      if (r.ok) { gtagEvent('ad_impression', { reward_type: type, env: 'web' }); return r; }
      if (r.reason === 'frequencyCapped') return r;
    }
    const d = await demoRewarded(type);
    if (d.ok) gtagEvent('ad_impression', { reward_type: type, env: 'web' });
    return d;
  }

  return { init, showRewarded };
})();

function adFailMessage(reason) {
  const map = {
    'dismissed': '광고를 끝까지 보지 않아 보상이 지급되지 않았습니다.',
    'failed': '광고를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.',
    'error': '광고 오류가 발생했습니다. 잠시 후 다시 시도해 주세요.',
    'timeout': '광고 응답이 없습니다. 잠시 후 다시 시도해 주세요.',
    'canceled': '광고 시청을 취소했습니다.',
    'frequencyCapped': '지금은 광고를 볼 수 없습니다. 잠시 후 다시 시도해 주세요.'
  };
  return map[reason] || '광고를 불러오지 못했습니다.';
}

// 심사 건(state.index)마다 각 1회 — 다음 대상자로 넘어가면 다시 열린다
function adClaims() {
  if (!state.adClaims || state.adClaims.caseIndex !== state.index) {
    state.adClaims = { caseIndex: state.index, mental: 0, money: 0 };
  }
  return state.adClaims;
}

function updateRewardCard() {
  const card = document.getElementById('reward-card');
  if (!card) return;
  const claims = adClaims();
  const busy = card.dataset.busy === '1';
  const badge = document.getElementById('reward-badge');
  if (badge) badge.innerText = busy ? '광고 확인 중' : (adConfigured() ? '광고 연결됨' : '광고 자리(승인 전)');
  const mBtn = document.getElementById('reward-mental');
  const cBtn = document.getElementById('reward-money');
  if (mBtn) {
    mBtn.disabled = busy || !!claims.mental || state.mental >= 100;
    mBtn.innerHTML = claims.mental ? '📺 멘탈 회복<br><span>완료</span>' : '📺 멘탈 회복<br><span>+15%</span>';
  }
  if (cBtn) {
    cBtn.disabled = busy || !!claims.money;
    cBtn.innerHTML = claims.money ? '📺 야간 수당<br><span>완료</span>' : '📺 야간 수당<br><span>+50 C</span>';
  }
}

let _rewardBusy = false;
async function claimReward(type) {
  if (_rewardBusy) return;
  if (type !== 'mental' && type !== 'money') return;
  const claims = adClaims();
  if (claims[type]) return;
  if (type === 'mental' && state.mental >= 100) return;

  _rewardBusy = true;
  const card = document.getElementById('reward-card');
  if (card) card.dataset.busy = '1';
  updateRewardCard();

  const ad = await AdBridge.showRewarded(type);

  _rewardBusy = false;
  if (card) card.dataset.busy = '0';
  const now = adClaims();
  if (!ad.ok) {
    state.lastLog = '📺 [광고] ' + adFailMessage(ad.reason);
    state.lastLogType = 'bad';
    updateHUD();
    updateRewardCard();
    return;
  }
  if (now[type]) { updateRewardCard(); return; }  // 광고를 보는 사이 이미 받은 경우

  if (type === 'mental') {
    const before = state.mental;
    state.mental = Math.min(100, state.mental + 15);
    if (state.mental > 30) state.warned30 = false;
    if (state.mental > 15) state.warned15 = false;
    sfxPass();
    spawnFloatText('멘탈 +' + (state.mental - before) + '%', '#3fb950', 0);
    state.lastLog = '🎁 7팀 비공식 지원: 멘탈 회복권 사용 완료! (멘탈 +' + (state.mental - before) + '%)';
    state.lastLogType = 'good';
  } else {
    state.money += 50;
    sfxShop();
    spawnFloatText('+50 C', '#d29922', 0);
    state.lastLog = '🎁 7팀 비공식 지원: 야간 수당 +50 C';
    state.lastLogType = 'good';
  }
  now[type] = 1;
  gtagEvent('ad_reward_granted', { reward_type: type, env: 'web' });
  updateHUD();
  updateRewardCard();
  saveState();
}

const soundBtnInit = document.getElementById('btn-sound');"""

BODY_TAIL = """</script>
    <!-- PWA-STORE:BEGIN (서비스 워커 등록 — build_web.py 자동 삽입) -->
    <script>
        if ('serviceWorker' in navigator && location.protocol === 'https:') {
            window.addEventListener('load', function () {
                navigator.serviceWorker.register('./sw.js').catch(function () {});
            });
        }
    </script>
    <!-- PWA-STORE:END -->
</body>
"""


def must_replace(html, old, new, label, count=1):
    n = html.count(old)
    if n != count:
        sys.exit("%s 앵커를 찾지 못했습니다 (발견 %d건)" % (label, n))
    return html.replace(old, new, count)


def main() -> int:
    html = SRC.read_text(encoding="utf-8")

    # 1) head
    html = must_replace(html, "<title>인간인가 AI인가</title>\n", HEAD_EXTRA, "title")

    # 2) 폰트 스택에 Noto Sans KR 추가 (한글 렌더링 통일)
    html = must_replace(
        html,
        "font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;",
        "font-family: 'Pretendard', 'Noto Sans KR', -apple-system, BlinkMacSystemFont, sans-serif;",
        "font-family",
    )

    # 3) 광고 CSS
    html = must_replace(html, "</style>\n</head>", CSS_EXTRA + "</style>\n</head>", "style")

    # 4) 상단 광고 자리
    html = must_replace(html, '<div class="app">\n', BODY_TOP_AD, "app")

    # 5) 보상 카드 + 하단 광고 자리
    html = must_replace(html, "  <!-- 하단 메뉴 -->", REWARD_CARD, "footer-nav")
    tail_anchor = """    <button class="nav-btn" onclick="openEndings()">🏆 엔딩(<span id="end-count">0</span>/11)</button>
  </div>
</div>
"""
    tail_new = """    <button class="nav-btn" onclick="openEndings()">🏆 엔딩(<span id="end-count">0</span>/11)</button>
  </div>
  <!-- 하단 광고 자리 (애드센스 승인 전: 플레이스홀더) -->
  <div class="ad-slot" id="ad-bottom"></div>
</div>
"""
    html = must_replace(html, tail_anchor, tail_new, "footer-nav-end")

    # 6) 광고 엔진 (부팅 블록 앞)
    html = must_replace(html, "const soundBtnInit = document.getElementById('btn-sound');", AD_ENGINE, "boot")

    # 7) 부팅 시 광고 초기화
    html = must_replace(
        html,
        "const existingSave = parseSavedState();",
        "AdBridge.init();\nconst existingSave = parseSavedState();",
        "boot-init",
    )

    # 8) updateHUD 끝에 보상 카드 갱신
    html = must_replace(
        html,
        """    syncLabel.innerText = "보안 권한 연동";
    syncLabel.classList.remove('glitch');
    syncVal.classList.remove('glitch');
  }
}""",
        """    syncLabel.innerText = "보안 권한 연동";
    syncLabel.classList.remove('glitch');
    syncVal.classList.remove('glitch');
  }

  updateRewardCard();
}""",
        "updateHUD-tail",
    )

    # 9) localStorage 방어 — 저장소가 막힌 환경(시크릿·정책·용량 초과)에서 부팅이 죽지 않게
    html = must_replace(
        html,
        "  if (localStorage.getItem(SAVE_KEY)) localStorage.removeItem(SAVE_KEY);",
        "  try { if (localStorage.getItem(SAVE_KEY)) localStorage.removeItem(SAVE_KEY); } catch (e) {}",
        "boot-storage",
    )
    html = must_replace(
        html,
        "  if (minigameTimer) clearInterval(minigameTimer);\n  localStorage.removeItem(SAVE_KEY);",
        "  if (minigameTimer) clearInterval(minigameTimer);\n  try { localStorage.removeItem(SAVE_KEY); } catch (e) {}",
        "reset-storage",
    )

    # 9-1) 영문판(/en/) 전환 링크 — 한국판 하단 '웹게임 모음' 줄 끝 (2026-12-20 접힘 블록으로 이동)
    html = must_replace(
        html,
        '">웹게임 모음</a></div>',
        '">웹게임 모음</a> · <a href="./en/" hreflang="en" style="color:var(--sub);text-decoration:underline;text-underline-offset:2px;">English</a></div>',
        "en-link",
    )

    # 10) 꼬리: 서비스 워커
    html = must_replace(html, "</script>\n</body>\n</html>", BODY_TAIL + "</html>", "body-tail")

    OUT.write_text(html, encoding="utf-8")

    checks = [
        ("GA4", "G-NTSP6HP2P4" in html),
        ("상단 광고 자리", 'id="ad-top"' in html),
        ("하단 광고 자리", 'id="ad-bottom"' in html),
        ("AG_CONFIG", "const AD_CONFIG = {" in html),
        ("보상형 adBreak", "type: 'reward'" in html),
        ("GA4 광고 이벤트", all(k in html for k in ("ad_reward_click", "ad_impression", "ad_reward_granted"))),
        ("보상 카드", 'id="reward-mental"' in html and 'id="reward-money"' in html),
        ("보상 한도 로직", "function adClaims" in html),
        ("PWA manifest", 'rel="manifest"' in html),
        ("서비스워커 등록", "navigator.serviceWorker.register" in html),
        ("canonical", "https://mkkplus1-star.github.io/human-or-ai-game/" in html),
        ("게임 원문 보존(엔딩 11종)", "ENDINGS_INFO" in html and "END_LOOP" in html
         and "END_FUGITIVE" in html and "END_ESCAPE_FAIL" in html),
        ("게임 원문 보존(사건 풀)", "const CASE_POOL" in html),
        ("localStorage 방어", html.count("catch (e) {}") >= 8 and "try { localStorage.removeItem(SAVE_KEY); }" in html),
    ]
    for name, ok in checks:
        print(("OK   " if ok else "FAIL ") + name)
    print("index.html:", OUT.stat().st_size, "bytes")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
