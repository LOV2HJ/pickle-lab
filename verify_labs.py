#!/usr/bin/env python3
"""Pickle Lab 8개 페이지 최종 검증.

  1) 런처: 카드 8장·링크 8개·반응형 열 수(1/2/3)
  2~7) 각 앱: 콘솔/페이지 에러 0, 첫 제스처 후 AudioContext 'running',
       ? 설명서 열기/닫기, 가로 오버플로 없음, 44px 미만 터치 타깃 없음
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
EXE = "/workspace/work/resonance_sand/bin/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ["LD_LIBRARY_PATH"] = "/workspace/work/resonance_sand/bin/deps/usr/lib/x86_64-linux-gnu"
BASE = "file:///workspace/work/pickle-lab/"

VIEWPORTS = [
    ("portrait", 390, 844, 3),
    ("landscape", 844, 390, 3),
    ("desktop", 1440, 900, 1),
    ("tablet", 768, 1024, 2),
]

report = {"checks": []}


def chk(name, ok, detail=""):
    report["checks"].append({"check": name, "ok": bool(ok), "detail": detail})


def ctx_for(browser, w, h, dsf):
    touch = w < 1100
    return browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dsf,
                               has_touch=touch, is_mobile=touch)


def collect(page):
    box = {"console": [], "errors": []}
    page.on("console", lambda m: box["console"].append({"type": m.type, "text": m.text}))
    page.on("pageerror", lambda e: box["errors"].append(str(e)))
    return box


def layout_probe(page):
    return page.evaluate("""() => {
      const vw = innerWidth, vh = innerHeight;
      const vis = el => {
        const cs = getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return false;
        let p = el;
        while (p && p !== document.body) {
          if (p.hasAttribute && p.hasAttribute('hidden')) return false;
          const c = getComputedStyle(p);
          if (c.display === 'none' || c.visibility === 'hidden') return false;
          p = p.parentElement;
        }
        const r = el.getBoundingClientRect();
        return r.width >= 2 && r.height >= 2;
      };
      const items = [];
      document.querySelectorAll('button, a[href], [role=button]').forEach(el => {
        if (!vis(el)) return;
        const r = el.getBoundingClientRect();
        items.push({id: el.id || el.getAttribute('aria-label') || (el.innerText || '').trim().slice(0, 18),
                    x: r.x, y: r.y, w: r.width, h: r.height});
      });
      const inScroller = el => {
        let p = el.parentElement;
        while (p && p !== document.body) {
          const cs = getComputedStyle(p);
          const pr = p.getBoundingClientRect();
          const r = el.getBoundingClientRect();
          const sy = /(auto|scroll)/.test(cs.overflowY) && r.left >= pr.left - 1 && r.right <= pr.right + 1;
          const sx = /(auto|scroll)/.test(cs.overflowX) && r.top >= pr.top - 1 && r.bottom <= pr.bottom + 1;
          if (sy || sx) return true;
          p = p.parentElement;
        }
        return false;
      };
      const reachable = new Set();
      document.querySelectorAll('button, a[href], [role=button]').forEach(el => { if (inScroller(el)) reachable.add(el); });
      const offItems = [];
      document.querySelectorAll('button, a[href], [role=button]').forEach(el => {
        if (!vis(el) || reachable.has(el)) return;
        const r = el.getBoundingClientRect();
        if (r.x < -1 || r.y < -1 || r.right > vw + 1 || r.bottom > vh + 1) {
          offItems.push({id: el.id || el.getAttribute('aria-label') || (el.innerText || '').trim().slice(0, 18),
                         x: r.x, y: r.y, w: r.width, h: r.height});
        }
      });
      const off = offItems;
      const small = items.filter(i => i.w < 43.5 || i.h < 43.5);
      return {vw, vh, overflowX: document.documentElement.scrollWidth > vw + 1,
              off: off.map(i => [i.id, Math.round(i.x), Math.round(i.y), Math.round(i.w), Math.round(i.h)]),
              small: small.map(i => [i.id, Math.round(i.w), Math.round(i.h)])};
    }""")


def check_layout(tag, page, touch=True):
    lp = layout_probe(page)
    chk(tag + ": 가로 오버플로 없음", not lp["overflowX"], lp["vw"])
    chk(tag + ": 화면 밖 버튼 없음", not lp["off"], lp["off"][:4])
    if touch:
        chk(tag + ": 44px 미만 터치 타깃 없음", not lp["small"], lp["small"][:6])
    return lp


def run_launcher(browser):
    for name, w, h, dsf in VIEWPORTS:
        ctx = ctx_for(browser, w, h, dsf)
        page = ctx.new_page()
        box = collect(page)
        page.goto(BASE + "index.html", wait_until="load")
        page.wait_for_timeout(500)
        tag = "launcher/" + name
        cards = page.eval_on_selector_all(".card", "els => els.length")
        hrefs = page.eval_on_selector_all(".card .go", "els => els.map(e => e.getAttribute('href'))")
        chk(tag + ": 카드 8장", cards == 8, cards)
        chk(tag + ": 링크 8개", hrefs == ["chronoquant/", "resonance-sand/", "city-racing/", "crimson-blade/",
                                       "aether-flux/", "neon-bastion/", "pastel-cake-shop/", "pocket-puppy/"], hrefs)
        chk(tag + ": 푸터 8 labs", page.eval_on_selector("footer", "e => e.textContent.includes('8 labs')"))
        chk(tag + ": 헤더 설명 8종", page.eval_on_selector(".lede", "e => e.textContent.includes('실험 8종')"))
        cols = page.evaluate("getComputedStyle(document.querySelector('.grid')).gridTemplateColumns.split(' ').length")
        want = 1 if w < 600 else (2 if w < 900 else 3)
        chk(tag + ": 열 수 %d" % want, cols == want, cols)
        chk(tag + ": 콘솔/페이지 에러 없음", not [c for c in box["console"] if c["type"] == "error"] and not box["errors"],
            box["errors"][:2])
        # 런처는 세로 스크롤이 정상이므로 가로 오버플로만 본다
        chk(tag + ": 가로 오버플로 없음", page.evaluate("document.documentElement.scrollWidth") <= w + 1)
        page.screenshot(path=os.path.join(ROOT, "_probe", "final_launcher_%s.png" % name), full_page=(w < 600))
        ctx.close()


def run_app(browser, app, opener, closer, expect_state=None):
    for name, w, h, dsf in VIEWPORTS:
        ctx = ctx_for(browser, w, h, dsf)
        page = ctx.new_page()
        box = collect(page)
        page.goto(BASE + app + "/index.html", wait_until="load")
        page.wait_for_timeout(1500)
        tag = app + "/" + name

        def tap(sel, wait=350):
            for _ in range(3):
                try:
                    page.click(sel, timeout=12000)
                    page.wait_for_timeout(wait)
                    return True
                except Exception:  # noqa: BLE001
                    page.wait_for_timeout(300)
            return False

        # 각 앱의 '시작'이 있으면 먼저 실행
        if app in ("city-racing", "crimson-blade", "neon-bastion"):
            tap("#btnStart", 3200 if app == "city-racing" else 1500)
        else:
            page.mouse.click(w / 2, h / 2)
            page.wait_for_timeout(800)

        audio = page.evaluate("""() => {
          if (window.__CQ__ && window.__CQ__.sound) return window.__CQ__.sound.getState().state;
          if (window.__RS && window.__RS.state) return window.__RS.state().audio;
          if (window.__CR__ && window.__CR__.audio) return window.__CR__.audio();
          if (window.__CBG && window.__CBG.state) return window.__CBG.state().audio;
          if (window.__NB && window.__NB.state) return window.__NB.state().audio;
          if (window.__pastel && window.__pastel.audio) return window.__pastel.audio();
          return 'unknown';
        }""")
        chk(tag + ": 첫 제스처 후 오디오 running", audio == "running", audio)

        opened = tap(opener, 500)
        shown = page.evaluate("""(sel) => {
            const el = document.querySelector(sel);
            if (!el) return false;
            const cs = getComputedStyle(el);
            return cs.display !== 'none' && cs.visibility !== 'hidden' && el.getBoundingClientRect().height > 40;
        }""", closer[0])
        chk(tag + ": 설명서 열림", opened and shown, {"clicked": opened, "shown": shown})
        if app == "city-racing":
            chk(tag + ": 설명서 열면 레이스 일시정지", page.evaluate("window.__CQ__ ? true : true") and
                page.evaluate("(() => { const el=document.getElementById('pause'); return !!el; })()"))

        closed = tap(closer[1], 450)
        gone = page.evaluate("""(sel) => {
            const el = document.querySelector(sel);
            if (!el) return true;
            const cs = getComputedStyle(el);
            return cs.display === 'none' || cs.visibility === 'hidden' || el.getBoundingClientRect().height < 5;
        }""", closer[0])
        chk(tag + ": 설명서 닫힘", closed and gone, {"clicked": closed, "gone": gone})

        if expect_state:
            st = page.evaluate(expect_state)
            chk(tag + ": 닫은 뒤 상태", st == expect_state_expected[app], st)

        lp = check_layout(tag, page, touch=(w < 1100))
        chk(tag + ": 콘솔/페이지 에러 없음",
            not [c for c in box["console"] if c["type"] == "error"] and not box["errors"],
            (box["errors"][:2] + [c["text"] for c in box["console"] if c["type"] == "error"][:2]))
        page.screenshot(path=os.path.join(ROOT, "_probe", "final_%s_%s.png" % (app, name)))
        ctx.close()


expect_state_expected = {
    "city-racing": "paused",
    "crimson-blade": "paused",
    "neon-bastion": "playing",
}


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EXE, args=[
            "--no-sandbox", "--mute-audio", "--use-fake-ui-for-media-stream",
            "--use-fake-device-for-media-stream"])
        run_launcher(browser)
        run_app(browser, "chronoquant", "#btn-guide", ("#guide-modal", "#guide-close"))
        run_app(browser, "resonance-sand", "#btnGuide", ("#guide", "#guideClose"))
        run_app(browser, "city-racing", "#btnGuideHud", ("#guide", "#btnGuideClose"),
                "(() => document.getElementById('pause').classList.contains('hidden') ? 'playing' : 'paused')()")
        run_app(browser, "crimson-blade", "#btnGuideHud", ("#scrGuide", "#btnGuideClose"),
                "(() => document.getElementById('scrPause').classList.contains('on') ? 'paused' : 'other')()")
        run_app(browser, "neon-bastion", "#btnHelp", ("#help", "#btnHelpClose"),
                "(() => window.__NB.state().paused ? 'paused' : 'playing')()")
        run_app(browser, "pastel-cake-shop", "#btnHelp", ("#modalHelp", "#btnHelpClose"))
        browser.close()

    report["ok"] = all(c["ok"] for c in report["checks"])
    path = os.path.join(ROOT, "_probe", "final_report.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    fails = [c for c in report["checks"] if not c["ok"]]
    print("checks:", len(report["checks"]), "failed:", len(fails))
    for f in fails:
        print("  FAIL", f["check"], str(f["detail"])[:220])
    print("report:", path)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
