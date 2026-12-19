#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원스토어(ONE store) Web 상품용 실행 페이지 생성 — 《인간인가 AI인가》.

- 원본: ../index.html (웹판. 게임 로직·문항·밸런스는 건드리지 않는다)
- 하는 일
  1. window.__ONESTORE_BUILD__ = true 를 head 초입에 넣어 광고 어댑터가 원스토어 분기를 타게 한다.
  2. AD_CONFIG.mode = 'onestore' + 지면 ID 자리(빈 값)를 만든다.
  3. 외부 광고(구글 애드센스) 로더·배너 렌더를 제거한다(원스토어는 인앱 광고만 허용).
  4. 상·하단 배너 자리를 숨기고, 지면 ID가 없으면 보상 버튼을 숨긴다(광고 없는 보상 지급 방지).
  5. 원스토어 브리지(one-bridge.js) 태그를 넣고 PWA(매니페스트·서비스워커) 배선을 뺀다.
- 실행 URL: https://mkkplus1-star.github.io/human-or-ai-game/onestore/
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "index.html")

FLAG = ('<meta charset="UTF-8">\n'
        '<script>window.__ONESTORE_BUILD__ = true;</script>\n')
BRIDGE = ('    <!-- 원스토어 Web 상품 전용 브리지 (원스토어 빌드에서만 로드) -->\n'
          '    <script type="module" src="./one-bridge.js"></script>\n')

HELPERS = '''// 원스토어 빌드: 배너 자리 숨김 · 지면 제한 상태 (광고 없는 보상 지급 방지)
let adsLimited = false;
function hideAdArea(id) {
  try {
    const el = document.getElementById(id);
    if (!el) return;
    if (el.style) el.style.display = 'none';
  } catch (e) {}
}
function hideAllAdAreas() { hideAdArea('ad-top'); hideAdArea('ad-bottom'); }

'''

ONESTORE_ADS = '''  // ---------- 원스토어 H5 Game SDK (리워드) ----------
  function isOnestore() {
    const mode = (AD_CONFIG && AD_CONFIG.mode) || '';
    if (mode === 'onestore') return true;
    if (mode === 'web' || mode === 'toss') return false;
    return !!(window.__ONESTORE_BUILD__ || window.__ONESTORE_ADS__);
  }

  function onestorePlacement(type) {
    const b = window.__ONESTORE_ADS__ || {};
    const bridge = b.placements || {};
    const conf = (AD_CONFIG.onestore && AD_CONFIG.onestore.placements) || {};
    const pick = (k) => bridge[k] || conf[k] || '';
    return (type && pick(type)) || '';
  }

  function onestoreHasPlacements() {
    return !!(onestorePlacement('mental') || onestorePlacement('money'));
  }

  async function onestoreRewarded(type) {
    const b = window.__ONESTORE_ADS__;
    if (!b || !b.showRewarded) return { ok: false, reason: 'unsupported' };
    if (b.isSupported && !b.isSupported('rewarded')) return { ok: false, reason: 'unsupported' };
    const placementId = onestorePlacement(type);
    if (!placementId) return { ok: false, reason: 'no-placement' };

    const requestId = 'hoa-' + Date.now() + '-' + Math.random().toString(36).slice(2, 10);
    let res;
    try { res = await b.showRewarded({ placementId: placementId, requestId: requestId }); }
    catch (e) { return { ok: false, reason: 'error' }; }
    if (!res || res.status !== 'rewarded') {
      const r = (res && res.reason) || '';
      if (res && res.status === 'dismissed') return { ok: false, reason: 'dismissed' };
      if (r === 'no_fill') return { ok: false, reason: 'no-fill' };
      if (r === 'ad_opt_out' || r === 'platform_not_supported') return { ok: false, reason: 'unsupported' };
      return { ok: false, reason: 'failed' };
    }

    // 정적 웹 게임이라 SSV 콜백 서버가 없다 — 시청 완료(rewarded)를 받으면 그대로 지급한다.
    // (예전에는 getRewardStatus(SSV)를 30초 폴링해, 콜백 서버가 없으면 영영 received 가 되지 않아
    //  끝까지 본 사람에게 '보상 확인 지연' 실패가 났다. 지금은 폴링하지 않는다.)
    gtagEvent('ad_impression', { reward_type: type, env: 'onestore' });
    return { ok: true, reason: 'rewarded' };
  }

  function markLimited() {
    adsLimited = true;
    hideAllAdAreas();
    try {
      if (!document.getElementById('onestore-limited-style')) {
        const st = document.createElement('style');
        st.id = 'onestore-limited-style';
        st.textContent = '.sponsor-ad-btn{display:none!important}#onestore-ad-note{display:block!important}';
        document.head.appendChild(st);
      }
      const badge = document.getElementById('reward-badge');
      if (badge) badge.innerText = '원스토어 · 광고 준비 중';
    } catch (e) {}
  }
  function isLimited() { return adsLimited; }

  // ---------- 원스토어 전면(인터스티셜) 광고 — 후반부 전용 노출 가드 ----------
  // 2026-12-15 사용자 결정: 전면광고가 길고 닫기 불편해 초반에 뜨면 이탈이 크다 →
  //   심사 초반·중반에는 절대 띄우지 않고 후반 30% 구간에서만 최대 2회 노출한다.
  //   · 원스토어 빌드 + 전면 지면 ID가 있을 때만 — 웹판은 요청 자체를 하지 않는다
  //   · 마일스톤: 심사 40건째(전체 60건의 67%) · 55건째(92%) — 60건 엔딩 직전은 제외
  //   · 180초(3분) 쿨다운 · 로컬 날짜 기준 하루 3회 상한 — 안전장치로 유지
  //   · SDK 미지원/에러/타임아웃은 게임 진행에 영향이 없다(비차단)
  const INT_GATE = { milestones: [40, 55], minGapMs: 180000, dailyCap: 3, key: 'humanOrAiInt.v1' };
  const intMem = { last: 0, date: '', count: 0 };   // localStorage가 막힌 웹뷰에서 쓰는 세션 기억

  function intLoad() {
    let raw = null, usable = false;
    try { raw = localStorage.getItem(INT_GATE.key); usable = true; } catch (e) { usable = false; }
    let st = null;
    if (usable && raw) { try { st = JSON.parse(raw); } catch (e) { st = null; } }
    if (!usable) st = intMem;   // localStorage 자체가 막힌 웹뷰에서만 세션 기억을 쓴다
    if (!st || typeof st !== 'object') st = { last: 0, date: '', count: 0 };
    return {
      last: Number(st.last) || 0,
      date: typeof st.date === 'string' ? st.date : '',
      count: Number(st.count) || 0
    };
  }
  function intSave(st) {
    intMem.last = st.last; intMem.date = st.date; intMem.count = st.count;
    try { localStorage.setItem(INT_GATE.key, JSON.stringify(st)); } catch (e) {}
  }
  function intDayKey() {
    const d = new Date();
    return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
  }

  function interstitialCan() {
    try {
      if (!isOnestore()) return false;                                    // 원스토어 빌드에서만
      const b = window.__ONESTORE_ADS__;
      if (!b || typeof b.showInterstitial !== 'function') return false;     // SDK 미탑재
      if (b.isSupported && !b.isSupported('interstitial')) return false;    // 미지원 → 조용히 넘어간다
      if (!onestorePlacement('interstitial')) return false;                // 지면 ID 없으면 요청하지 않는다
      const st = intLoad();
      if (st.date !== intDayKey()) st.count = 0;                           // 로컬 날짜가 바뀌면 일일 상한 초기화
      if (st.count >= INT_GATE.dailyCap) return false;
      if (Date.now() - st.last < INT_GATE.minGapMs) return false;          // 쿨다운
      return true;
    } catch (e) { return false; }
  }

  function interstitialShow(tag) {
    try {
      if (!interstitialCan()) return false;
      const st = intLoad();
      const today = intDayKey();
      if (st.date !== today) st.count = 0;
      st.date = today;
      st.last = Date.now();
      st.count += 1;
      intSave(st);   // 요청 전에 기록 — 응답이 없어도 쿨다운·상한이 지켜진다
      const b = window.__ONESTORE_ADS__;
      const p = b.showInterstitial({ placementId: onestorePlacement('interstitial'), tag: tag || 'turn' });
      if (p && typeof p.catch === 'function') p.catch(function () {});      // 실패·타임아웃은 게임에 전달하지 않는다
      gtagEvent('ad_impression', { reward_type: 'interstitial', env: 'onestore' });
      return true;
    } catch (e) { return false; }   // 광고가 안 떠도 다음 사건은 그대로 진행
  }

  // 심사 후반부 마일스톤(40·55건째)에만 요청한다. 팝업 닫힘 시점은 flushPendingInterstitial이 정한다.
  function interstitialOnMilestone(judged) {
    try {
      const n = Math.floor(Number(judged));
      if (!isFinite(n) || INT_GATE.milestones.indexOf(n) < 0) return false;
      return interstitialShow('case' + n);
    } catch (e) { return false; }
  }

'''

INIT_OLD = """  function init() {
    loadAdSense();
    renderWebBanner('top');
    renderWebBanner('bottom');
    updateRewardCard();
  }
"""
INIT_NEW = """  function init() {
    if (isOnestore()) {
      // 원스토어 Web SDK에는 배너 지면이 없다 — 상·하단 배너 자리를 숨긴다.
      hideAllAdAreas();
      if (!onestoreHasPlacements()) markLimited(); // 지면 발급 전: 광고 없는 보상 지급 금지
      updateRewardCard();
      return;
    }
    loadAdSense();
    renderWebBanner('top');
    renderWebBanner('bottom');
    updateRewardCard();
  }
"""

SHOW_OLD = """  async function showRewarded(type) {
    gtagEvent('ad_reward_click', { reward_type: type, env: 'web', ad_status: adConfigured() ? 'live' : 'pending' });"""
SHOW_NEW = """  async function showRewarded(type) {
    const env = isOnestore() ? 'onestore' : 'web';
    const live = env === 'onestore' ? onestoreHasPlacements() : adConfigured();
    gtagEvent('ad_reward_click', { reward_type: type, env: env, ad_status: live ? 'live' : 'pending' });
    if (env === 'onestore') {
      if (!onestoreHasPlacements()) return { ok: false, reason: 'no-placement' };
      return onestoreRewarded(type);
    }"""

EXTERNAL_AD_FUNCS = {
    "loadAdSense": "원스토어 빌드: 구글 애드센스 스크립트 로드 제거",
    "renderWebBanner": "원스토어 빌드: 웹 배너(애드센스) 렌더 제거",
}


def strip_function_body(src, name, note):
    marker = "function %s(" % name
    i = src.find(marker)
    if i < 0:
        return None
    line_start = src.rfind("\n", 0, i) + 1
    indent = src[line_start:i]
    j = src.find("{", i)
    depth, k, quote = 0, j, None
    while k < len(src):
        c = src[k]
        if quote:
            if c == "\\":
                k += 2
                continue
            if c == quote:
                quote = None
            k += 1
            continue
        if c in "\"'`":
            quote = c
        elif c == "/" and src[k:k + 2] == "//":
            nl = src.find("\n", k)
            if nl < 0:
                return None
            k = nl + 1
            continue
        elif c == "/" and src[k:k + 2] == "/*":
            endc = src.find("*/", k)
            if endc < 0:
                return None
            k = endc + 2
            continue
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                break
        k += 1
    else:
        return None
    body_end = src.find("\n", k)
    if body_end < 0:
        body_end = len(src)
    return src[:line_start] + "%sfunction %s() { /* %s */ }" % (indent, name, note) + src[body_end:]


def cut_block(src, begin, end, label):
    i = src.find(begin)
    if i < 0:
        sys.exit("%s 블록을 찾지 못했습니다" % label)
    line_start = src.rfind("\n", 0, i) + 1
    j = src.find(end, i)
    if j < 0:
        sys.exit("%s 블록 끝을 찾지 못했습니다" % label)
    j = src.find("\n", j) + 1
    # 마커 앞의 들여쓰기까지 함께 지운다
    return src[:line_start] + src[j:]


def must_replace(html, old, new, label, count=1):
    n = html.count(old)
    if n != count:
        sys.exit("%s 앵커를 찾지 못했습니다 (발견 %d건)" % (label, n))
    return html.replace(old, new, count)


html = open(SRC, encoding="utf-8").read()

if "window.__ONESTORE_BUILD__ = true" in html:
    sys.exit("이미 생성된 파일입니다. ../index.html(웹판)에서 다시 생성하세요.")
if "인간인가 AI인가" not in html:
    sys.exit("원본이 이 게임이 아닙니다: %s" % SRC)

# 1) 환경 플래그
html = must_replace(html, '<meta charset="UTF-8">\n', FLAG, "charset")

# 2) 광고 모드 + 지면 ID 자리
html = must_replace(
    html,
    "const AD_CONFIG = {\n  adsenseClient: '',",
    "const AD_CONFIG = {\n"
    "  mode: 'onestore',                         // 원스토어 빌드 고정 — 웹 외부 광고 분기 차단\n"
    "  onestore: { placements: { mental: '', money: '', scan: '', interstitial: '' } },\n"
    "  adsenseClient: '',",
    "AD_CONFIG",
)

# 3) 숨김 헬퍼
html = must_replace(html, "const AdBridge = (function () {\n", HELPERS + "const AdBridge = (function () {\n", "AdBridge")

# 4) 원스토어 분기
html = must_replace(
    html,
    "  // H5 보상형 광고 (adBreak type:'reward') — 끝까지 본 경우에만 reward\n  function h5Rewarded(type) {",
    ONESTORE_ADS + "  // H5 보상형 광고 (adBreak type:'reward') — 끝까지 본 경우에만 reward\n  function h5Rewarded(type) {",
    "h5Rewarded",
)

# 5) init / showRewarded / 공개 API
html = must_replace(html, INIT_OLD, INIT_NEW, "init")
html = must_replace(html, SHOW_OLD, SHOW_NEW, "showRewarded")
html = must_replace(html, "  return { init, showRewarded };",
                    "  return { init, showRewarded, isLimited, markLimited, isOnestore,\n"
                    "           interstitialCan, interstitialShow, interstitialOnMilestone,\n"
                    "           intMilestones: INT_GATE.milestones };", "return")

# 5-b) 전면광고 대기열 — 판정 팝업이 모두 닫힌 뒤에 한 번만 띄운다.
QUEUE_BLOCK = '''
// ---------- 원스토어 전면(인터스티셜) 광고 — 심사 후반부 마일스톤 노출 ----------
// 판정 직후에는 승진·지침·오판·폐기 반응·뉴스 팝업이 겹치므로, 팝업이 모두 닫힌
// 뒤(closeModal 마지막 호출)에 한 번만 요청한다. 팝업이 남아 있으면 기다린다.
// 노출 시점은 심사 40건째·55건째 두 번뿐이다(60건 중 후반 30% · 엔딩 직전 제외).
var pendingMilestoneAd = null;
function queueMilestoneInterstitial(judged) {
  var n = Math.floor(Number(judged));
  var list = (typeof AdBridge !== 'undefined' && AdBridge && AdBridge.intMilestones) || [];
  if (!Number.isFinite(n) || list.indexOf(n) < 0) return;   // 후반부 마일스톤(40·55건째)에만
  try { saveState(); } catch (e) {}   // 전면광고가 화면을 덮기 전에 진행 상황을 먼저 저장한다
  pendingMilestoneAd = 'case' + n;
}
function flushPendingInterstitial() {
  if (!pendingMilestoneAd) return;
  if (isModalOpen() || modalQueue.length) return;
  var tag = pendingMilestoneAd;
  pendingMilestoneAd = null;
  try { if (AdBridge && AdBridge.interstitialShow) AdBridge.interstitialShow(tag); } catch (e) {}
}
'''
html = must_replace(html, "let modalQueue = [];\n", "let modalQueue = [];\n" + QUEUE_BLOCK, "modalQueue")

CLOSE_OLD = """function closeModal() {
  document.getElementById('modal').style.display = 'none';
  const next = modalQueue.shift();
  if (next) next();
}"""
CLOSE_NEW = """function closeModal() {
  document.getElementById('modal').style.display = 'none';
  const next = modalQueue.shift();
  if (next) next();
  flushPendingInterstitial();   // 원스토어 전면광고: 남은 팝업이 없으면 여기서 노출한다
}"""
html = must_replace(html, CLOSE_OLD, CLOSE_NEW, "closeModal")

DECIDE_OLD = """  renderCard();
}

function triggerFinalEnding(choice) {"""
DECIDE_NEW = """  renderCard();
  queueMilestoneInterstitial(state.index);   // 원스토어 전면광고: 심사 40·55건째
  flushPendingInterstitial();
}

function triggerFinalEnding(choice) {"""
html = must_replace(html, DECIDE_OLD, DECIDE_NEW, "decide 끝")

# 6) 외부 광고 로더 본문 제거
for name, note in EXTERNAL_AD_FUNCS.items():
    out = strip_function_body(html, name, note)
    if out is None:
        sys.exit("%s 함수를 찾지 못했습니다" % name)
    html = out

# 7) 보상 카드: 지면 발급 전에는 버튼 숨김 + 안내 한 줄
html = must_replace(
    html,
    '<button class="reward-btn" id="reward-mental"',
    '<button class="sponsor-ad-btn reward-btn" id="reward-mental"',
    "mental-btn",
)
html = must_replace(
    html,
    '<button class="reward-btn" id="reward-money"',
    '<button class="sponsor-ad-btn reward-btn" id="reward-money"',
    "money-btn",
)
html = must_replace(
    html,
    '      <button class="sponsor-ad-btn reward-btn" id="reward-money" onclick="claimReward(\'money\')">📺 야간 수당<br><span>+50 C</span></button>\n',
    '      <button class="sponsor-ad-btn reward-btn" id="reward-money" onclick="claimReward(\'money\')">📺 야간 수당<br><span>+50 C</span></button>\n'
    '      <div id="onestore-ad-note" style="display:none; grid-column:1 / -1; font-size:11px; color:var(--sub); background:#0d1117; border:1px solid var(--border); border-radius:6px; padding:6px 8px; line-height:1.45;">원스토어 리워드 광고 지면을 준비하고 있습니다. 지금은 광고 보상 없이 플레이합니다.</div>\n',
    "ad-note",
)

# 7-b) 보상 카드 배지: 지면 ID가 반영된 원스토어 빌드에서는 '광고 자리(승인 전)' 대신 리워드 광고 상태를 표시
html = must_replace(
    html,
    "  if (badge) badge.innerText = busy ? '광고 확인 중' : (adConfigured() ? '광고 연결됨' : '광고 자리(승인 전)');",
    "  if (badge) badge.innerText = busy ? '광고 확인 중' : ((AD_CONFIG.mode === 'onestore') ? (AdBridge.isLimited() ? '원스토어 · 광고 준비 중' : '원스토어 · 리워드 광고') : (adConfigured() ? '광고 연결됨' : '광고 자리(승인 전)'));",
    "reward-badge",
)

# 7-c) AdBridge.init() 은 브리지 모듈이 실행된 뒤(load)에 돌린다.
#      인라인 스크립트 끝에서 바로 돌리면 아직 window.__ONESTORE_ADS__ 가 없어
#      '지면 준비 중' 제한이 걸린 채로 남는다(다른 두 게임은 window.onload 에서 init).
#      (2026-12-15: 웹판에 일일 보상·도전 과제가 들어오면서 init 줄과 저장복 복원 줄이 떨어졌다 —
#       init 줄만 정확히 잡아 load 뒤로 미룬다.)
html = must_replace(
    html,
    "\nAdBridge.init();\n",
    "\nif (document.readyState === 'complete') { AdBridge.init(); }\n"
    "else { window.addEventListener('load', function () { AdBridge.init(); }); }\n",
    "AdBridge.init",
)

# 8) claimReward 가드
html = must_replace(
    html,
    "  if (_rewardBusy) return;\n  if (type !== 'mental' && type !== 'money') return;",
    "  if (_rewardBusy) return;\n  if (type !== 'mental' && type !== 'money') return;\n"
    "  if (AdBridge.isLimited && AdBridge.isLimited()) {\n"
    "    state.lastLog = '📺 [광고] 원스토어 리워드 광고 지면을 준비하고 있습니다. 지금은 광고 보상을 받을 수 없습니다.';\n"
    "    state.lastLogType = 'bad';\n"
    "    updateHUD();\n"
    "    return;\n"
    "  }",
    "claim-guard",
)

# 9) 광고 실패 문구
html = must_replace(
    html,
    "  const map = {\n    'dismissed':",
    "  const map = {\n"
    "    'no-placement': '아직 광고 지면이 준비되지 않았습니다. 잠시 후 다시 시도해 주세요.',\n"
    "    'not-confirmed': '광고 보상 확인이 지연되고 있습니다. 조금 뒤에 다시 시도해 주세요.',\n"
    "    'no-fill': '지금은 보여줄 광고가 없습니다. 잠시 후 다시 시도해 주세요.',\n"
    "    'unsupported': '이 환경에서는 아직 광고를 사용할 수 없습니다.',\n"
    "    'dismissed':",
    "adFail",
)

# 10) PWA 배선 제거
html = cut_block(html, "<!-- PWA-STORE-HEAD:BEGIN", "<!-- PWA-STORE-HEAD:END", "PWA head")
html = cut_block(html, "<!-- PWA-STORE:BEGIN", "<!-- PWA-STORE:END", "PWA script")

# 11) 브리지 태그
if 'src="./one-bridge.js"' in html:
    sys.exit("one-bridge 태그가 이미 있습니다")
html = must_replace(html, "</body>\n</html>", BRIDGE + "</body>\n</html>", "body")

# 12) canonical
html = must_replace(
    html,
    '<link rel="canonical" href="https://mkkplus1-star.github.io/human-or-ai-game/">',
    '<link rel="canonical" href="https://mkkplus1-star.github.io/human-or-ai-game/onestore/">',
    "canonical",
)

# 검색 색인 제외(2026-12-20): 원스토어 Web 상품 실행 페이지는 본체 웹판과 같은 내용이라 중복 색인을 막는다.
_ROBOTS_INDEX = '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'
if _ROBOTS_INDEX in html:
    html = html.replace(_ROBOTS_INDEX, '<meta name="robots" content="noindex,follow">', 1)
else:
    html = html.replace('</head>', '    <meta name="robots" content="noindex,follow">\n</head>', 1)

open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(html)

checks = [
    ("환경 플래그", "window.__ONESTORE_BUILD__ = true" in html),
    ("one-bridge 태그", 'src="./one-bridge.js"' in html),
    ("광고 모드 고정", "mode: 'onestore'" in html),
    ("원스토어 지면 배선", "onestorePlacement" in html),
    ("리워드 호출 경로", "async function onestoreRewarded(type)" in html),
    ("배너 자리 숨김", "function hideAllAdAreas()" in html),
    ("보상 버튼 숨김 클래스", "sponsor-ad-btn reward-btn" in html),
    ("전면광고 가드", "function interstitialOnMilestone(judged)" in html and "INT_GATE" in html),
    ("전면광고 후반부 마일스톤(40·55건째)", "milestones: [40, 55]" in html and "minJudged" not in html),
    ("전면광고 대기열(팝업 뒤)", "function flushPendingInterstitial()" in html and "flushPendingInterstitial();" in html),
    ("전면광고 호출 지점(후반부 마일스톤)", "queueMilestoneInterstitial(state.index)" in html),
    ("보상 즉시 지급(SSV 폴링 없음)", "getRewardStatus(requestId)" not in html),
    ("안내 문구", "onestore-ad-note" in html),
    ("애드센스 제거", "adsbygoogle" not in html and "pagead2.googlesyndication" not in html),
    ("광고 호스트 문자열 0", "googlesyndication" not in html and "daumcdn" not in html),
    ("PWA 배선 제거", "PWA-STORE" not in html and "manifest.webmanifest" not in html),
    ("canonical", "human-or-ai-game/onestore/" in html),
]
for name, ok in checks:
    print(("OK   " if ok else "FAIL ") + name)
print("onestore/index.html:", len(html.encode("utf-8")), "bytes")
sys.exit(0 if all(ok for _, ok in checks) else 1)
