# Human or AI? — English build (`/en/`)

Live: https://mkkplus1-star.github.io/human-or-ai-game/en/

The English page is generated from the HTML the user makes with Gemini/Muse.
Never hand-edit `en/index.html` — rebuild it.

## Rebuild

```bash
python3 en/build_en.py                       # uses src/game-raw-en.html
python3 en/build_en.py path/to/new-version.html   # or a new drop
```

`build_en.py` copies nothing but adds:

1. English `<title>`, description, OG/Twitter, canonical, hreflang (`en`/`ko`/`x-default`), VideoGame JSON-LD, GA4 `G-NTSP6HP2P4`
2. top/bottom AdSense slots (56px placeholder until approval)
3. `AD_CONFIG` + `AdBridge` (rewarded `adBreak` hook) — the raw game calls
   `AdBridge.showRewarded('scan')`, which does not exist in the bare Gemini file
4. Playgama Ads hook (`playgama-ads.js`, no-op while `CLID` is empty)
5. `localStorage` guards so a blocked storage does not kill boot
6. a `한국어` link back to the Korean build

Local checks:

```bash
python3 en/verify_en.py http://127.0.0.1:8000/en/     # desktop 1440x900 + mobile 390x844
```

## itch.io package

```bash
python3 en/build_itch.py        # en/index.html → dist/itch/index.html + human-or-ai-en.zip
python3 en/verify_itch.py http://127.0.0.1:8766/dist/itch/_harness.html   # iframe 임베드 테스트
```

The itch build drops GA4, favicon/`../` links and the ad slots, and keeps only one outbound
link (the Korean version). Listing copy, cover and screenshots are in `dist/itch/LISTING.md`.

## Going live with ads

- **AdSense**: fill `adsenseClient` (`ca-pub-1789929172356675`) and `adsenseSlots.top/bottom` in `build_en.py`, rebuild.
- **Playgama**: put the issued CLID into `en/playgama-ads.js` (`var CLID = 'p_...'`), rebuild is not needed.
  Root `ads.txt` on `mkkplus1-star.github.io` must carry the Playgama line
  (see `handoffs/🎮-웹게임-playgama-수익-채널-검토/prepared/APPLY.md`).

## Do not touch

- `onestore/`, `ms-store/`, `toss/` builds — Korean store builds.
- `src/game-raw-en.html` is the user's raw drop; game logic, cases and balance are not edited here.
- The `_en` suffix on every `localStorage` key keeps English saves separate from the Korean build.
