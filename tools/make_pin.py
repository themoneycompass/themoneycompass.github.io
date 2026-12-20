#!/usr/bin/env python3
"""Make the Pinterest / social image for one lesson.

Usage (from the repo root):  python3 tools/make_pin.py <slug> [<slug> ...]
Reads lessons.json, writes assets/pins/<slug>.jpg (1000 x 1500, JPEG) and sets
"pin": "assets/pins/<slug>.jpg" on that lesson in lessons.json.
Needs Python Playwright with Chromium (pip install playwright && playwright install chromium).
"""
import json, os, sys, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
os.chdir(ROOT)
e = lambda s: html.escape(str(s or ""), quote=True)
FONT = (ROOT / "assets/fonts").as_uri()

def pin_html(l):
    keys = "".join(f"<li>{e(k)}</li>" for k in l.get("keys", [])[:3])
    title = l["title"]
    size = 84 if len(title) <= 45 else 70 if len(title) <= 70 else 58
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:J;font-weight:500;src:url({FONT}/plus-jakarta-sans-latin-500-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url({FONT}/plus-jakarta-sans-latin-800-normal.woff2)}}
*{{box-sizing:border-box;margin:0}}
body{{width:1000px;height:1500px;font-family:J,sans-serif;background:#F3FAF7;color:#17302C;display:flex;flex-direction:column}}
.top{{background:#0E4D45;color:#fff;padding:60px 70px 96px;position:relative;overflow:hidden}}
.top:after{{content:"";position:absolute;right:-170px;top:-230px;width:420px;height:420px;border-radius:50%;border:34px solid #FFC845;opacity:.9}}
.brand{{display:flex;align-items:center;gap:16px;font-weight:800;font-size:34px;position:relative;z-index:1}}
.mark{{width:64px;height:64px;border-radius:18px;background:#0A7A6A;display:flex;align-items:center;justify-content:center}}
.pill{{display:inline-block;margin-top:54px;background:#FFC845;color:#17302C;font-weight:800;font-size:26px;padding:10px 24px;border-radius:999px;position:relative;z-index:1}}
h1{{font-weight:800;font-size:{size}px;line-height:1.08;margin-top:26px;position:relative;z-index:1;letter-spacing:-.5px}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:center;margin-top:-60px;padding-bottom:40px}}
.card{{margin:0 56px;background:#fff;border-radius:36px;padding:48px 52px;box-shadow:0 18px 40px rgba(14,77,69,.12);border-top:14px solid {e(l.get("tint") or "#CDEEE2")};position:relative}}
.card b{{font-size:26px;color:#0A7A6A;font-weight:800;letter-spacing:1px;text-transform:uppercase}}
ul{{list-style:none;padding:0;margin-top:22px}}
li{{font-weight:500;font-size:36px;line-height:1.36;padding:20px 0 20px 60px;position:relative;border-bottom:2px solid #E9F7F1}}
li:last-child{{border:0}}
li:before{{content:"";position:absolute;left:0;top:31px;width:30px;height:30px;border-radius:50%;background:#FFC845;box-shadow:inset 0 0 0 8px #FFF3CC}}
.foot{{padding:0 70px 64px;display:flex;justify-content:space-between;align-items:center}}
.cta{{background:#0E4D45;color:#fff;font-weight:800;font-size:30px;padding:22px 36px;border-radius:999px}}
.url{{font-weight:800;font-size:30px;color:#0E4D45}}
</style></head><body>
<div class="top"><div class="brand"><span class="mark"><svg width="38" height="38" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="#FFC845" stroke-width="2"/><path d="M12 5 L15 12 L12 19 L9 12 Z" fill="#fff"/></svg></span>Money Compass</div>
<span class="pill">{e(l.get("category"))} · {e(l.get("read"))} min</span>
<h1>{e(title)}</h1></div>
<div class="mid"><div class="card"><b>Key takeaways</b><ul>{keys}</ul></div></div>
<div class="foot"><span class="cta">Free lesson + quiz →</span><span class="url">themoneycompass.github.io</span></div>
</body></html>"""

def main(slugs):
    from playwright.sync_api import sync_playwright
    lessons = json.load(open("lessons.json", encoding="utf-8"))
    by = {l["slug"]: l for l in lessons}
    os.makedirs("assets/pins", exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1000, "height": 1500}, device_scale_factor=1)
        for s in slugs:
            l = by[s]
            tmp = ROOT / "tools" / "_pin.html"
            tmp.write_text(pin_html(l), encoding="utf-8")
            pg.goto(tmp.as_uri()); pg.wait_for_timeout(300)
            out = f"assets/pins/{s}.jpg"
            pg.screenshot(path=out, type="jpeg", quality=88, full_page=False)
            tmp.unlink()
            l["pin"] = out
            print("wrote", out)
        b.close()
    with open("lessons.json", "w", encoding="utf-8") as f:
        json.dump(lessons, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1:] or [l["slug"] for l in json.load(open("lessons.json", encoding="utf-8"))])
