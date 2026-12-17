import json, pathlib, sys
from playwright.sync_api import sync_playwright
CHROME="/workspace/.chromelibs/chrome-wrap.sh"
URL=sys.argv[1]
OUT=pathlib.Path("/workspace/work/human-or-ai-game/screenshots/en")
errors, pageerrors = [], []
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    p=b.new_page(viewport={"width":1024,"height":640})
    p.on("console", lambda m: errors.append(m.text) if m.type=="error" else None)
    p.on("pageerror", lambda e: pageerrors.append(str(e)))
    missing=[]
    p.on("response", lambda r: missing.append(r.url) if r.status>=400 else None)
    p.goto(URL, wait_until="load"); p.wait_for_timeout(1500)
    fr=[f for f in p.frames if "index.html" in (f.url or "")][0]
    res={"frame":fr.url,"title":fr.title()}
    res["modal_on_load"]=fr.evaluate("document.getElementById('modal').style.display")
    fr.evaluate("showOpeningPrologue()"); p.wait_for_timeout(300)
    fr.click("text=Accept the Mission and Begin the First Adjudication"); p.wait_for_timeout(1200)
    for _ in range(3):
        if fr.evaluate("document.getElementById('modal').style.display === 'flex'"):
            fr.evaluate("closeModal()"); p.wait_for_timeout(300)
    res["case"]=fr.inner_text("#card-name")
    fr.click("#btn-scan"); p.wait_for_timeout(1200)
    res["scan"]=fr.evaluate("document.getElementById('scan-result').innerText.length > 20")
    res["overflow"]=fr.evaluate("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth")
    res["body_overflow"]=p.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    p.screenshot(path=str(OUT/"en-itch-embed.png"))
    res["console_errors"]=errors; res["pageerrors"]=pageerrors; res["http_4xx"]=missing
    b.close()
print(json.dumps(res,ensure_ascii=False,indent=2))
sys.exit(1 if (errors or pageerrors or res["overflow"]>0 or not res["scan"]) else 0)
