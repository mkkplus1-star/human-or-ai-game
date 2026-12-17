#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《Human or AI?》 영문판 웹 생성기.

    python3 en/build_en.py [원본 HTML 경로]

- 원본: src/game-raw-en.html (사용자가 뮤즈/제미나이로 만든 영문 HTML 그대로 — 게임 로직·문항·밸런스는 손대지 않는다)
- 산출: en/index.html (GitHub Pages `https://mkkplus1-star.github.io/human-or-ai-game/en/`)
- 넣는 것
  1. 영문 메타/OG/canonical/hreflang/JSON-LD + GA4(G-NTSP6HP2P4)
  2. 상·하단 애드센스 자리(56px) — 승인 전에는 플레이스홀더
  3. 보상형 광고 어댑터(AD_CONFIG · AdBridge) + Playgama Ads 훅
     (CLID 비어 있으면 아무 것도 내려받지 않는 무동작 어댑터 en/playgama-ads.js)
  4. localStorage 방어(저장소가 막힌 환경에서 부팅이 죽지 않게)
- 여러 번 실행해도 같은 산출이 나온다(원본에서 매번 새로 만든다).
"""
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent          # work/human-or-ai-game/en
ROOT = HERE.parent                                      # work/human-or-ai-game
SRC = ROOT / "src" / "game-raw-en.html"
OUT = HERE / "index.html"
SITE = "https://mkkplus1-star.github.io/human-or-ai-game"
URL_EN = SITE + "/en/"
URL_KO = SITE + "/"

TITLE_ANCHOR = """<meta name="description" content="Human or AI? You are an adjudicator in 2040, deciding who passes and who gets scrapped. One wrong verdict could end a human life — or set an AI free. 12 endings.">
<title>Human or AI?</title>
"""

HEAD_EXTRA = """<meta name="description" content="Play a 2040 AI Bureau adjudicator: read statement logs, biometrics and deep scans, then rule who is human and who is a rogue AI. 60 cases, 12 endings, free.">
<title>Human or AI? — 2040 AI Adjudication Game (Free, 12 Endings)</title>
<meta property="og:title" content="Human or AI? — 2040 AI Adjudication Game">
<meta property="og:description" content="You are an adjudicator in 2040. Read the statement log, the biometrics and the deep scan, then decide who passes and who gets scrapped. 60 cases, 12 endings.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Chemtech Webtools">
<meta property="og:image" content="URL_ENog-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Human or AI? — 2040 AI adjudication browser game">
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="ko_KR">
<meta property="og:url" content="URL_EN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Human or AI? — 2040 AI Adjudication Game">
<meta name="twitter:description" content="Read the logs, weigh the biometrics, then decide who is human and who is a rogue AI. Free browser game, 12 endings.">
<meta name="twitter:image" content="URL_ENog-image.png">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<meta name="theme-color" content="#0d1117">
<link rel="canonical" href="URL_EN">
<link rel="alternate" hreflang="en" href="URL_EN">
<link rel="alternate" hreflang="ko" href="URL_KO">
<link rel="alternate" hreflang="x-default" href="URL_EN">
<link rel="icon" type="image/png" sizes="32x32" href="../icons/favicon-32.png">
<link rel="apple-touch-icon" href="../icons/apple-touch-icon-180.png">
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "VideoGame", "name": "Human or AI?", "alternateName": "인간인가 AI인가", "url": "URL_EN", "description": "A 2040 AI Security Control Bureau simulation: compare statement logs, biometric signals and deep scans to decide which subjects are human and which are rogue AIs. 60 reviews, 12 endings.", "image": "URL_ENog-image.png", "inLanguage": "en", "genre": ["Simulation", "Detective", "Visual Novel"], "applicationCategory": "Game", "operatingSystem": "Web", "playMode": "SinglePlayer", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": {"@type": "Organization", "name": "Chemtech Webtools", "url": "https://mkkplus1-star.github.io/"}}</script>

    <!-- GA4: visits / page views -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-NTSP6HP2P4"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){dataLayer.push(arguments);}
        gtag('js', new Date());
        gtag('config', 'G-NTSP6HP2P4');
    </script>
"""

CSS_EXTRA = """
  /* ===== Ad slots (AdSense banner · rewarded) — layout only, no game logic ===== */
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
  <!-- Top ad slot (before AdSense approval: placeholder) -->
  <div class="ad-slot" id="ad-top"></div>
"""

BOTTOM_AD_ANCHOR = """</div>

<!-- Modal window -->"""

BOTTOM_AD_NEW = """  <!-- Bottom ad slot (before AdSense approval: placeholder) -->
  <div class="ad-slot" id="ad-bottom"></div>
</div>

<!-- Modal window -->"""

LANG_LINK_ANCHOR = """">Cafe Owner Tycoon</a></div>"""
LANG_LINK_NEW = """">Cafe Owner Tycoon</a> · <a href="./" hreflang="ko" style="color:var(--accent);">한국어</a></div>"""

AD_ENGINE = r"""// ==========================================================
// Ad slots (AdSense banner + rewarded adapters)
//   - Game logic, cases and balance are untouched — this block only owns ad slots.
//   - Fill AD_CONFIG.adsenseClient / adsenseSlots to go live; empty shows the
//     "web ad slot (pending approval)" placeholder.
//   - Before approval, rewarded ads are never requested and rewards are granted
//     immediately, so play is never blocked.
//   - Playgama Ads (playgama-ads.js) takes over automatically once its CLID is set.
// ==========================================================
const AD_CONFIG = {
  adsenseClient: '',                        // after AdSense approval: 'ca-pub-1789929172356675'
  adsenseSlots: { top: '', bottom: '' },    // ad unit (slot) IDs
  h5Rewarded: true,                         // AdSense H5 rewarded (adBreak) hook
  demoSeconds: 8,                           // short in-game wait, only when no ad is available
  rewards: {
    scan:   { icon: '📺', title: 'Deep Scan · detailed memory data' },
    mental: { icon: '📺', title: 'Mental recovery · +15%' },
    money:  { icon: '📺', title: 'Night-shift stipend · +50 C' }
  }
};

function adConfigured() {
  return !!AD_CONFIG.adsenseClient;
}

function gtagEvent(name, params) {
  try { if (typeof gtag === 'function') gtag('event', name, params || {}); } catch (e) {}
}

function playgamaOn() {
  return !!(window.PlaygamaAds && window.PlaygamaAds.enabled());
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
    if (playgamaOn()) { window.PlaygamaAds.mountBanner('ad-' + which); return; }
    const client = AD_CONFIG.adsenseClient;
    const slot = AD_CONFIG.adsenseSlots[which];
    if (client && slot) {
      el.innerHTML =
        '<div style="display:flex;justify-content:space-between;font-size:9px;color:var(--sub);padding:0 2px;"><span style="font-weight:bold;">Ad</span><span>Google AdSense</span></div>' +
        '<ins class="adsbygoogle" style="display:block" data-ad-client="' + client + '" data-ad-slot="' + slot + '" data-ad-format="auto" data-full-width-responsive="true"></ins>';
      try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
    } else {
      placeholder(el, 'Web ad slot (pending approval)', 'shows automatically once approved');
    }
  }

  // H5 rewarded (adBreak type:'reward') — reward only when watched to the end
  function h5Rewarded(type) {
    return new Promise((resolve) => {
      let rewarded = false, settled = false;
      const done = (r) => { if (!settled) { settled = true; resolve(r); } };
      try {
        window.adBreak({
          type: 'reward',
          name: 'human_or_ai_en_' + type,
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

  // Only when no real ad is available: a short in-game countdown (not an external ad)
  function demoRewarded(type) {
    return new Promise((resolve) => {
      const sec = AD_CONFIG.demoSeconds;
      const info = AD_CONFIG.rewards[type] || { title: 'Reward' };
      const overlay = document.createElement('div');
      overlay.id = 'ad-demo-overlay';
      overlay.className = 'ad-demo-overlay';
      overlay.innerHTML =
        '<div class="ad-demo-box">' +
          '<div style="font-size:10px;font-weight:700;letter-spacing:.16em;color:var(--sub);">AD · SLOT (PRE-APPROVAL DEMO)</div>' +
          '<div style="font-size:32px;">📺</div>' +
          '<div style="font-size:15px;font-weight:800;">Rewarded ad preparing</div>' +
          '<div style="font-size:12px;color:var(--sub);">' + info.title + ' in <b id="ad-demo-sec" style="color:var(--warn);">' + sec + '</b>s</div>' +
          '<div style="width:100%;height:6px;background:#0d1117;border-radius:99px;overflow:hidden;"><div class="ad-progress" style="height:100%;background:var(--warn);--ad-sec:' + sec + 's;"></div></div>' +
          '<button id="ad-demo-cancel" style="background:none;border:0;color:var(--sub);font-size:11px;font-weight:700;text-decoration:underline;cursor:pointer;">Stop watching</button>' +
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
  }

  async function showRewarded(type) {
    gtagEvent('ad_reward_click', { reward_type: type, env: 'web', ad_status: adConfigured() ? 'live' : 'pending' });
    // Playgama first (only acts once its CLID is filled in playgama-ads.js)
    if (playgamaOn()) {
      let r = 'error';
      try { r = await window.PlaygamaAds.showRewarded('human-or-ai-en'); } catch (e) {}
      if (r === 'rewarded') {
        gtagEvent('ad_impression', { reward_type: type, env: 'playgama' });
        return { ok: true, reason: 'rewarded' };
      }
      if (r === 'closed' || r === 'dismissed') return { ok: false, reason: 'dismissed' };
      // 'empty' or 'error': no inventory — fall through so play is not blocked
    }
    // Before approval: no ad request, immediate reward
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
    'dismissed': "You closed the ad before it finished, so no reward was granted.",
    'failed': "The ad could not be loaded. Please try again shortly.",
    'error': "Something went wrong with the ad. Please try again shortly.",
    'timeout': "The ad did not respond. Please try again shortly.",
    'canceled': "You stopped watching the ad.",
    'frequencyCapped': "No ad is available right now. Please try again later."
  };
  return map[reason] || "The ad could not be loaded. Please try again shortly.";
}

const soundBtnInit = document.getElementById('btn-sound');"""

PLAYGAMA_TAG_ANCHOR = """
<script>
// Definitions for the 12 endings (hidden until unlocked)"""

PLAYGAMA_TAG_NEW = """
<!-- Playgama Ads adapter: no-op until its CLID is filled in -->
<script src="playgama-ads.js"></script>

<script>
// Definitions for the 12 endings (hidden until unlocked)"""


def must_replace(html, old, new, label, count=1):
    n = html.count(old)
    if n != count:
        sys.exit("%s anchor not found (found %d)" % (label, n))
    return html.replace(old, new, count)


def main() -> int:
    src_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else SRC
    html = src_path.read_text(encoding="utf-8")

    # 1) head: title/description/OG/canonical/hreflang/JSON-LD/GA4
    head = HEAD_EXTRA.replace("URL_EN", URL_EN).replace("URL_KO", URL_KO)
    html = must_replace(html, TITLE_ANCHOR, head, "title")

    # 2) ad CSS
    html = must_replace(html, "</style>\n</head>", CSS_EXTRA + "</style>\n</head>", "style")

    # 3) top ad slot
    html = must_replace(html, '<div class="app">\n', BODY_TOP_AD, "app")

    # 4) bottom ad slot (inside .app, after the footer links)
    html = must_replace(html, BOTTOM_AD_ANCHOR, BOTTOM_AD_NEW, "app-end")

    # 5) language switch back to the Korean build
    html = must_replace(html, LANG_LINK_ANCHOR, LANG_LINK_NEW, "lang-link")

    # 6) Playgama adapter script tag (must exist before the inline game script runs)
    html = must_replace(html, PLAYGAMA_TAG_ANCHOR, PLAYGAMA_TAG_NEW, "playgama-tag")

    # 7) ad engine before the boot block
    html = must_replace(html, "const soundBtnInit = document.getElementById('btn-sound');", AD_ENGINE, "boot")

    # 8) init ad slots at boot (before saved-state restore renders the card)
    html = must_replace(
        html,
        "const existingSave = parseSavedState();",
        "AdBridge.init();\nconst existingSave = parseSavedState();",
        "boot-init",
    )

    # 9) localStorage defence — boot must not die where storage is blocked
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
    html = must_replace(
        html,
        "  localStorage.removeItem(SAVE_KEY);\n  const modal = document.getElementById('modal');",
        "  try { localStorage.removeItem(SAVE_KEY); } catch (e) {}\n  const modal = document.getElementById('modal');",
        "ending-storage",
    )

    OUT.write_text(html, encoding="utf-8")

    # playgama-ads.js ships next to the page so the folder can be zipped for itch.io etc.
    adapter = ROOT.parent.parent / "handoffs" / "🎮-웹게임-playgama-수익-채널-검토" / "prepared" / "playgama-ads.js"
    if adapter.exists() and not (HERE / "playgama-ads.js").exists():
        shutil.copyfile(adapter, HERE / "playgama-ads.js")

    checks = [
        ("GA4", "G-NTSP6HP2P4" in html),
        ("top ad slot", 'id="ad-top"' in html),
        ("bottom ad slot", 'id="ad-bottom"' in html),
        ("AD_CONFIG", "const AD_CONFIG = {" in html),
        ("rewarded adBreak", "type: 'reward'" in html),
        ("AdBridge defined", "const AdBridge = (function ()" in html),
        ("Playgama hook", "playgamaOn()" in html and '<script src="playgama-ads.js"></script>' in html),
        ("canonical", 'href="' + URL_EN + '"' in html),
        ("hreflang", 'hreflang="ko"' in html and 'hreflang="x-default"' in html),
        ("OG image", "og:image" in html),
        ("JSON-LD", '"@type": "VideoGame"' in html),
        ("localStorage defence", "try { if (localStorage.getItem(SAVE_KEY)) localStorage.removeItem(SAVE_KEY); } catch (e) {}" in html),
        ("game intact (12 endings)", "ENDINGS_INFO" in html and "END_HUMAN_REFUSE" in html),
        ("game intact (case pool)", "const CASE_POOL" in html),
    ]
    for name, ok in checks:
        print(("OK   " if ok else "FAIL ") + name)
    print("en/index.html:", OUT.stat().st_size, "bytes")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
