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
        getRewardStatus: async () => ({ status: 'pending' })   // SSV 콜백 서버가 없는 정적 웹 — 영영 received 가 아니다
      });
      const out = {};
      try {
        window.__ONESTORE_ADS__ = mk('rewarded');
        const t0 = Date.now();
        out.rewarded = await AdBridge.showRewarded('mental');
        out.ms = Date.now() - t0;
        window.__ONESTORE_ADS__ = mk('dismissed');
        out.dismissed = await AdBridge.showRewarded('money');
        window.__ONESTORE_ADS__ = real;
      } catch (e) { out.error = String(e); }
      return out;
    })()""")
    rec("가짜 브리지: 시청 완료 → 보상 지급(ok)", (flow.get("rewarded") or {}).get("ok") is True, flow.get("rewarded"))
    rec("가짜 브리지: SSV 없이 지연 없이 지급(<3s)",
        (flow.get("rewarded") or {}).get("reason") == "rewarded" and (flow.get("ms") if flow.get("ms") is not None else 99999) < 3000,
        {"reason": (flow.get("rewarded") or {}).get("reason"), "ms": flow.get("ms")})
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

    # ---------- 원스토어 전면(인터스티셜) 광고 노출 타이밍 ----------
    # 가짜 브리지(호출 기록)로 15건 단위·초반 보호·180초 쿨다운·일 3회 상한·팝업 뒤 노출·실패 무영향을 확인한다.
    ad = pg.evaluate("""(() => {
      const real = window.__ONESTORE_ADS__;
      const KEY = 'humanOrAiInt.v1';
      const calls = [];
      const today = (() => { const d = new Date(); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); })();
      const setSt = (o) => { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} };
      const clearSt = () => { try { localStorage.removeItem(KEY); } catch (e) {} };
      const mk = (opt) => {
        opt = opt || {};
        return {
          placements: Object.assign({}, real.placements, opt.placements || {}),
          isSupported: () => opt.supported === false ? false : true,
          showRewarded: async () => ({ status: 'rewarded' }),
          getRewardStatus: async () => ({ status: 'received' }),
          showInterstitial: (o) => {
            calls.push(o);
            if (opt.fail) return Promise.reject(new Error('sdk fail'));
            if (opt.throw) throw new Error('sdk throw');
            return Promise.resolve({ status: 'shown' });
          }
        };
      };
      const out = { phase: {} };
      try {
        // A) 게이트: 15건 단위만 · 15건 미만·45건 초과는 호출 안 함
        window.__ONESTORE_ADS__ = mk();
        clearSt();
        out.phase.case14 = AdBridge.interstitialOnMilestone(14);
        out.phase.case20 = AdBridge.interstitialOnMilestone(20);
        out.phase.case60 = AdBridge.interstitialOnMilestone(60);
        out.phase.beforeAny = calls.length;
        out.phase.case15 = AdBridge.interstitialOnMilestone(15);
        out.phase.after15 = calls.length;
        out.phase.first = calls[0] ? { placementId: calls[0].placementId, tag: calls[0].tag } : null;
        // B) 180초 쿨다운 — 179초는 막히고 181초 경과 시 노출
        out.phase.cooldown = AdBridge.interstitialOnMilestone(30);
        out.phase.afterCooldown = calls.length;
        setSt({ date: today, count: 1, last: Date.now() - 179000 });
        out.phase.beforeGap = AdBridge.interstitialOnMilestone(30);
        setSt({ date: today, count: 1, last: Date.now() - 181000 });
        out.phase.case30 = AdBridge.interstitialOnMilestone(30);
        out.phase.afterElapsed = calls.length;
        // C) 하루 3회 상한 — 3번째는 허용, 4번째는 차단
        setSt({ date: today, count: 2, last: Date.now() - 200000 });
        out.phase.thirdOk = AdBridge.interstitialOnMilestone(45);
        out.phase.afterThird = calls.length;
        setSt({ date: today, count: 3, last: Date.now() - 200000 });
        out.phase.capped = AdBridge.interstitialShow('capped');
        out.phase.afterCap = calls.length;
        // D) 전면 지면 ID 없음 / SDK 미지원 → 요청 안 함
        clearSt();
        window.__ONESTORE_ADS__ = mk({ placements: { interstitial: '' } });
        out.phase.noPlacement = AdBridge.interstitialShow('noplace');
        window.__ONESTORE_ADS__ = mk({ supported: false });
        out.phase.unsupported = AdBridge.interstitialShow('unsupported');
        // E) SDK 거부·예외 — 요청해도 진행은 그대로
        clearSt();
        window.__ONESTORE_ADS__ = mk({ fail: true });
        out.phase.failRequested = AdBridge.interstitialOnMilestone(30);
        clearSt();
        window.__ONESTORE_ADS__ = mk({ throw: true });
        out.phase.throwRequested = AdBridge.interstitialOnMilestone(45);
        // F) 웹 모드에서는 요청 안 함
        clearSt();
        window.__ONESTORE_ADS__ = mk();
        const mode = AD_CONFIG.mode;
        AD_CONFIG.mode = 'web';
        out.phase.webMode = AdBridge.interstitialShow('web');
        AD_CONFIG.mode = mode;
        // G) 배선: 15건째 판정 → 팝업 떠 있는 동안은 0회, 팝업을 닫으면 1회
        clearSt();
        modalQueue = [];
        state.index = 14;
        state.mental = 100;
        state.money = 500;
        state.gameEnded = false;
        const before = calls.length;
        decide('scrap');   // 폐기 반응 팝업이 함께 뜨는 경로
        out.phase.afterDecide = {
          index: state.index,
          modalOpen: isModalOpen(),
          queued: modalQueue.length,
          calls: calls.length - before
        };
        for (let i = 0; i < 10 && isModalOpen(); i++) closeModal();
        for (let i = 0; i < 10 && modalQueue.length; i++) closeModal();
        out.phase.afterClose = {
          modalOpen: isModalOpen(),
          calls: calls.length - before,
          last: calls[calls.length - 1] || null,
          card: ((document.getElementById('card-id') || {}).innerText || '')
        };
      } catch (e) { out.error = String(e); }
      window.__ONESTORE_ADS__ = real;
      out.calls = calls.length;
      return out;
    })()""")
    ph = (ad or {}).get("phase", {}) or {}
    rec("전면: 15건 미만·비단위·45건 초과 미호출", ph.get("beforeAny") == 0 and ph.get("case14") is False
        and ph.get("case20") is False and ph.get("case60") is False,
        {"case14": ph.get("case14"), "case20": ph.get("case20"), "case60": ph.get("case60"), "calls": ph.get("beforeAny")})
    rec("전면: 15건째 1회 호출", ph.get("case15") is True and ph.get("after15") == 1,
        {"case15": ph.get("case15"), "n": ph.get("after15")})
    rec("전면: 지면 ID = xGJYD-EY2R-9GSH-AT2E", (ph.get("first") or {}).get("placementId") == "xGJYD-EY2R-9GSH-AT2E", ph.get("first"))
    rec("전면: 180초 쿨다운 차단", ph.get("cooldown") is False and ph.get("beforeGap") is False and ph.get("afterCooldown") == 1,
        {"cooldown": ph.get("cooldown"), "beforeGap": ph.get("beforeGap"), "n": ph.get("afterCooldown")})
    rec("전면: 쿨다운 경과 후 30건째 노출", ph.get("case30") is True and ph.get("afterElapsed") == 2, ph.get("afterElapsed"))
    rec("전면: 하루 3회 상한(3번째 허용·4번째 차단)", ph.get("thirdOk") is True and ph.get("afterThird") == 3
        and ph.get("capped") is False and ph.get("afterCap") == 3,
        {"thirdOk": ph.get("thirdOk"), "n3": ph.get("afterThird"), "capped": ph.get("capped"), "n4": ph.get("afterCap")})
    rec("전면: 지면 ID 없으면 요청 안 함", ph.get("noPlacement") is False, ph.get("noPlacement"))
    rec("전면: SDK 미지원이면 요청 안 함", ph.get("unsupported") is False, ph.get("unsupported"))
    rec("전면: SDK 거부·예외에도 진행", ph.get("failRequested") is True and ph.get("throwRequested") is False,
        {"reject": ph.get("failRequested"), "throw": ph.get("throwRequested")})
    rec("전면: 웹 모드 미노출", ph.get("webMode") is False, ph.get("webMode"))
    ad_ = ph.get("afterDecide") or {}
    ac = ph.get("afterClose") or {}
    rec("전면: 판정 팝업 떠 있는 동안 미노출", ad_.get("index") == 15 and ad_.get("modalOpen") is True and ad_.get("calls") == 0, ad_)
    rec("전면: 팝업 닫으면 15건째 1회 노출", ac.get("calls") == 1 and (ac.get("last") or {}).get("tag") == "case15", ac)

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
    json.dumps({"url": URL, "info": info, "flow": flow, "interstitial": ad, "results": rows}, ensure_ascii=False, indent=2))
sys.exit(0 if ok == len(rows) else 1)
