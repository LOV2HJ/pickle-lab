#!/usr/bin/env python3
"""Pickle Lab — 4종 앱 + 런처 하이브리드 UI 프로브.

사용:  python3 ui_probe.py <app> [app...]
       app ∈ launcher | chronoquant | resonance-sand | city-racing | crimson-blade

각 앱을 390x844(세로), 844x390(가로), 1440x900(데스크톱)으로 열고
 - 가로/세로 스크롤 오버플로
 - 클릭 가능한 요소 중 화면 밖으로 나간 것
 - 44px 미만 터치 타깃 (모바일 뷰포트)
 - 서로 겹치는 버튼 (같은 부모 그룹 안)
 - 스크린샷
을 기록한다.
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
EXE = "/workspace/work/resonance_sand/bin/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ["LD_LIBRARY_PATH"] = "/workspace/work/resonance_sand/bin/deps/usr/lib/x86_64-linux-gnu"
BASE = "file:///workspace/work/pickle-lab/"

PAGES = {
    "launcher": "index.html",
    "chronoquant": "chronoquant/index.html",
    "resonance-sand": "resonance-sand/index.html",
    "city-racing": "city-racing/index.html",
    "crimson-blade": "crimson-blade/index.html",
    "pastel-cake-shop": "pastel-cake-shop/index.html",
}

VIEWPORTS = [
    ("mobile", 390, 844, 3, True),
    ("landscape", 844, 390, 3, True),
    ("desktop", 1440, 900, 1, False),
]

PROBE_JS = """() => {
  const vw = window.innerWidth, vh = window.innerHeight;
  const visible = el => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return false;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return false;
    // 조상이 hidden/off-screen 인지
    let p = el;
    while (p && p !== document.body) {
      const c = getComputedStyle(p);
      if (c.display === 'none' || c.visibility === 'hidden') return false;
      if (p.hasAttribute && p.hasAttribute('hidden')) return false;
      p = p.parentElement;
    }
    return true;
  };
  const items = [];
  document.querySelectorAll('button, a[href], [role=button], input[type=range]').forEach(el => {
    if (!visible(el)) return;
    const r = el.getBoundingClientRect();
    items.push({
      tag: el.tagName.toLowerCase(),
      id: el.id || '',
      cls: (el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className) || '',
      text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 24),
      x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1),
      parent: el.parentElement ? (el.parentElement.id || el.parentElement.className || el.parentElement.tagName) : ''
    });
  });
  const offscreen = items.filter(i => i.x < -1 || i.y < -1 || i.x + i.w > vw + 1 || i.y + i.h > vh + 1);
  const small = items.filter(i => (i.w < 43.5 || i.h < 43.5));
  // 같은 부모 안에서 겹치는 버튼
  const overlaps = [];
  for (let i = 0; i < items.length; i++) {
    for (let j = i + 1; j < items.length; j++) {
      const a = items[i], b = items[j];
      if (a.parent !== b.parent) continue;
      if (a.id && a.id === b.id) continue;
      const ox = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
      const oy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
      if (ox > 2 && oy > 2) overlaps.push([a.id || a.text, b.id || b.text, +ox.toFixed(1), +oy.toFixed(1)]);
    }
  }
  return {
    vw, vh,
    scrollW: document.documentElement.scrollWidth,
    scrollH: document.documentElement.scrollHeight,
    bodyScrollW: document.body.scrollWidth,
    bodyScrollH: document.body.scrollHeight,
    count: items.length,
    offscreen, small, overlaps,
    items
  };
}"""


def probe(app, browser, only=None):
    out = {"app": app, "url": BASE + PAGES[app], "views": {}}
    for name, w, h, dsf, touch in VIEWPORTS:
        if only and name not in only:
            continue
        ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dsf,
                                  has_touch=touch, is_mobile=touch)
        page = ctx.new_page()
        console, errors = [], []
        page.on("console", lambda m: console.append({"type": m.type, "text": m.text}))
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(out["url"], wait_until="load")
        page.wait_for_timeout(1800)
        try:
            res = page.evaluate(PROBE_JS)
        except Exception as exc:  # noqa: BLE001
            res = {"error": str(exc)}
        res["console_errors"] = [c for c in console if c["type"] == "error"]
        res["page_errors"] = errors
        shot = os.path.join(ROOT, "_probe", "%s_%s.png" % (app, name))
        os.makedirs(os.path.dirname(shot), exist_ok=True)
        page.screenshot(path=shot)
        res["shot"] = shot
        out["views"][name] = res
        ctx.close()
    return out


def main():
    apps = sys.argv[1:] or list(PAGES)
    only = None
    if apps and apps[0].startswith("view="):
        only = apps[0].split("=", 1)[1].split(",")
        apps = apps[1:]
    report = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EXE, args=["--no-sandbox", "--mute-audio"])
        for app in apps:
            report[app] = probe(app, browser, only)
        browser.close()
    path = os.path.join(ROOT, "_probe", "ui_probe.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    for app, data in report.items():
        print("==", app)
        for name, v in data["views"].items():
            print("  %-9s %dx%d overflow(x:%s y:%s) offscreen=%d small=%d overlaps=%d errors=%d" % (
                name, v["vw"], v["vh"],
                v["scrollW"] > v["vw"] + 1, v["scrollH"] > v["vh"] + 1,
                len(v["offscreen"]), len(v["small"]), len(v["overlaps"]),
                len(v["console_errors"]) + len(v["page_errors"])))
    print("report:", path)


if __name__ == "__main__":
    main()
