#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원스토어 Web 상품 실행 페이지 검증 — 라이브 URL을 실제 브라우저로 띄워 확인한다.

    python3 onestore/check_build.py [URL] [PNG접두]

확인: 원스토어 빌드 플래그 · 브리지(one-bridge) 로드 · 외부 광고(애드센스) 문자열/요청 0건 ·
      상·하단 배너 자리 숨김 · 지면 발급 전 보상 버튼 숨김 + 안내 문구 · 콘솔/페이지 에러 0건 ·
      게임 진입(카드 렌더)과 판정 동작
"""
import json
import sys

from playwright.sync_api import sync_playwright

CHROME = "/workspace/.chromelibs/chrome-wrap.sh"
URL = sys.argv[1] if len(sys.argv) > 1 else "https://mkkplus1-star.github.io/human-or-ai-game/onestore/"
SHOT = sys.argv[2] if len(sys.argv) > 2 else "/workspace/work/human-or-ai-game/onestore/evidence/check"

rows = []


def rec(name, ok, detail=""):
    rows.append({"name": name, "ok": ok, "detail": detail})
    print(("OK   " if ok else "FAIL ") + name + ((" — " + str(detail)) if detail else ""))


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs, perrs, hosts = [], [], set()
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: perrs.append(str(e)))
    pg.on("request", lambda r: hosts.add(r.url.split("/")[2] if "://" in r.url else r.url))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(2500)

    info = pg.evaluate("""(() => {
      const vis = id => { const e = document.getElementById(id); return e ? getComputedStyle(e).display !== 'none' : null; };
      return {
        buildFlag: !!window.__ONESTORE_BUILD__,
        bridge: !!window.__ONESTORE_ADS__,
        placements: (window.__ONESTORE_ADS__ && window.__ONESTORE_ADS__.placements) || null,
        mode: (typeof AD_CONFIG !== 'undefined' && AD_CONFIG.mode) || null,
        adTop: vis('ad-top'), adBottom: vis('ad-bottom'),
        rewardMentalHidden: (() => { const e = document.getElementById('reward-mental'); return e ? getComputedStyle(e).display === 'none' : null; })(),
        rewardMoneyHidden: (() => { const e = document.getElementById('reward-money'); return e ? getComputedStyle(e).display === 'none' : null; })(),
        limited: (typeof AdBridge !== 'undefined' && AdBridge.isLimited) ? AdBridge.isLimited() : null,
        noteShown: vis('onestore-ad-note'),
        badge: (document.getElementById('reward-badge') || {}).innerText || '',
        adsenseStrings: (document.documentElement.innerHTML.match(/adsbygoogle|googlesyndication|daumcdn/g) || []).length,
        manifest: !!document.querySelector('link[rel="manifest"]'),
        canonical: (document.querySelector('link[rel="canonical"]') || {}).href || ''
      };
    })()""")
    rec("원스토어 빌드 플래그", info["buildFlag"] is True, info["buildFlag"])
    rec("one-bridge 브리지 로드", info["bridge"] is True, info["bridge"])
    rec("광고 모드 onestore", info["mode"] == "onestore", info["mode"])
    rec("상단 배너 자리 숨김", info["adTop"] is False, info["adTop"])
    rec("하단 배너 자리 숨김", info["adBottom"] is False, info["adBottom"])
    rec("지면 ID 3종 주입", info["placements"] == {"mental": "xCVMV-338L-4MGR-2WR3", "money": "xCVMV-338L-4MGR-2WR3", "interstitial": "xGJYD-EY2R-9GSH-AT2E"}, info["placements"])
    rec("지면 제한 해제(markLimited 미적용)", info["limited"] is False, info["limited"])
    rec("보상 버튼 2종 노출(지면 반영)", info["rewardMentalHidden"] is False and info["rewardMoneyHidden"] is False,
        {"mental": info["rewardMentalHidden"], "money": info["rewardMoneyHidden"]})
    rec("지면 대기 안내 미표시", info["noteShown"] is False, info["noteShown"])
    rec("배지 문구 = 원스토어 리워드 광고", "리워드 광고" in (info["badge"] or ""), info["badge"])
    rec("외부 광고 문자열 0건", info["adsenseStrings"] == 0, info["adsenseStrings"])
    rec("PWA 배선 제거", info["manifest"] is False, info["manifest"])
    rec("canonical = /onestore/", info["canonical"].endswith("/onestore/"), info["canonical"])

    # SSV 없이 동작하는지 — 가짜 브리지로 보상 흐름만 검사(앱 웹뷰 밖에서는 실제 SDK가 응답하지 않음)
    flow = pg.evaluate("""(async () => {
      const real = window.__ONESTORE_ADS__;
      const mk = (shown) => ({
        placements: real.placements,
        isSupported: () => true,
        showRewarded: async () => ({ status: shown, reason: shown === 'rewarded' ? '' : 'user_canceled' }),
        showInterstitial: async () => ({ status: 'shown' }),
        getRewardStatus: async () => ({ status: 'received' })
      });
      const out = {};
      try {
        window.__ONESTORE_ADS__ = mk('rewarded');
        out.rewarded = await AdBridge.showRewarded('mental');
        window.__ONESTORE_ADS__ = mk('dismissed');
        out.dismissed = await AdBridge.showRewarded('money');
        window.__ONESTORE_ADS__ = real;
      } catch (e) { out.error = String(e); }
      return out;
    })()""")
    rec("가짜 브리지: 시청 완료 → 보상 지급(ok)", (flow.get("rewarded") or {}).get("ok") is True, flow.get("rewarded"))
    rec("가짜 브리지: 중도 이탈 → 보상 거부", (flow.get("dismissed") or {}).get("ok") is False, flow.get("dismissed"))

    # 게임 진입·판정
    pg.evaluate("""() => {
        for (let i = 0; i < 12; i++) {
            const el = document.getElementById('story-modal') || document.getElementById('story-popup-overlay');
            if (!el) break;
            const btn = [...el.querySelectorAll('button')].find(b => /closeStoryPopup/.test(b.getAttribute('onclick') || ''));
            if (!btn) break;
            btn.click();
        }
    }""")
    pg.wait_for_timeout(300)
    pg.evaluate("closeModal()")
    pg.wait_for_timeout(400)
    card = pg.evaluate("document.getElementById('card-id').innerText + ' / ' + document.getElementById('card-name').innerText")
    before = pg.evaluate("({i: state.index, t: state.trust})")
    will_scrap = pg.evaluate("state.cases[state.index].directiveMatch === 'scrap'")
    pg.click("#btn-scrap" if will_scrap else "#btn-pass")
    pg.wait_for_timeout(800)
    for _ in range(4):
        if pg.evaluate("document.getElementById('modal').style.display === 'flex'"):
            pg.evaluate("closeModal()")
            pg.wait_for_timeout(200)
    after = pg.evaluate("({i: state.index, t: state.trust})")
    rec("게임 카드 렌더", "FILE #" in card, card)
    rec("판정 1회 동작(다음 사건)", after["i"] == before["i"] + 1, {"before": before, "after": after})

    # 광고 호스트 요청 확인 (원스토어 SDK는 앱 웹뷰 밖에서 Platform Not Supported)
    bad_hosts = sorted(h for h in hosts if "doubleclick" in h or "googlesyndication" in h or "adservice" in h)
    rec("외부 광고 요청 0건", len(bad_hosts) == 0, bad_hosts)
    rec("콘솔 에러 0건", len(errs) == 0, errs[:3])
    rec("페이지 예외 0건", len(perrs) == 0, perrs[:3])

    pg.screenshot(path=SHOT + "-onestore.png")
    ctx.close()
    b.close()

ok = sum(1 for r in rows if r["ok"])
print("\n결과: %d / %d 통과" % (ok, len(rows)))
open("/workspace/work/human-or-ai-game/onestore/evidence/check-build.json", "w", encoding="utf-8").write(
    json.dumps({"url": URL, "info": info, "flow": flow, "results": rows}, ensure_ascii=False, indent=2))
sys.exit(0 if ok == len(rows) else 1)
