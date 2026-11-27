#!/usr/bin/env python3
"""게임 플레이 중 HUD 프로브 — crimson-blade / city-racing 의 실제 플레이 화면 점검."""
import json
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
EXE = "/workspace/work/resonance_sand/bin/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ["LD_LIBRARY_PATH"] = "/workspace/work/resonance_sand/bin/deps/usr/lib/x86_64-linux-gnu"
BASE = "file:///workspace/work/pickle-lab/"

PROBE_JS = open(os.path.join(ROOT, "ui_probe.py"), encoding="utf-8").read().split('PROBE_JS = """')[1].split('"""')[0]

CASES = {
    "crimson-blade": {
        "url": BASE + "crimson-blade/index.html",
        "start": "#btnStart",
        "wait": 2600,
    },
    "city-racing": {
        "url": BASE + "city-racing/index.html",
        "start": "#btnStart",
        "wait": 5200,
    },
}

VIEWPORTS = [
    ("mobile", 390, 844, 3),
    ("landscape", 844, 390, 3),
    ("desktop", 1440, 900, 1),
]


def main():
    apps = sys.argv[1:] or list(CASES)
    rep = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EXE, args=["--no-sandbox", "--mute-audio"])
        for app in apps:
            case = CASES[app]
            rep[app] = {}
            for name, w, h, dsf in VIEWPORTS:
                ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dsf,
                                          has_touch=True, is_mobile=True)
                page = ctx.new_page()
                console, errors = [], []
                page.on("console", lambda m: console.append({"type": m.type, "text": m.text}))
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(case["url"], wait_until="load")
                page.wait_for_timeout(800)
                try:
                    page.click(case["start"], timeout=8000)
                except Exception as exc:  # noqa: BLE001
                    print("start click failed", app, name, str(exc)[:100])
                page.wait_for_timeout(case["wait"])
                res = page.evaluate(PROBE_JS)
                res["console_errors"] = [c for c in console if c["type"] == "error"]
                res["page_errors"] = errors
                shot = os.path.join(ROOT, "_probe", "%s_play_%s.png" % (app, name))
                page.screenshot(path=shot)
                res["shot"] = shot
                rep[app][name] = res
                ctx.close()
        browser.close()
    path = os.path.join(ROOT, "_probe", "play_probe.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1)
    for app, views in rep.items():
        print("==", app)
        for name, v in views.items():
            print("  %-9s overflow(x:%s y:%s) offscreen=%d small=%d overlaps=%d err=%d" % (
                name, v["scrollW"] > v["vw"] + 1, v["scrollH"] > v["vh"] + 1,
                len(v["offscreen"]), len(v["small"]), len(v["overlaps"]),
                len(v["console_errors"]) + len(v["page_errors"])))
            for o in v["offscreen"]:
                print("     off:", o["id"] or o["text"], [o["x"], o["y"], o["w"], o["h"]])
            for s in v["small"]:
                print("     small:", s["id"] or s["text"], [s["w"], s["h"]])
            for ov in v["overlaps"]:
                print("     overlap:", ov)
    print("report:", path)


if __name__ == "__main__":
    main()
