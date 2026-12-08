"""HRP Travel post renderer.

Usage: python3 studio/render.py spec.json
spec.json = [{"tpl": "t_faq.html", "out": "posts/2026-12-02/faq.png", "vars": {...}}, ...]
Paths in "out" are relative to the repo root. Prints each output and any layout warnings
(text running off the canvas or overlapping another block). Always look at the PNG before posting.
Templates: t_faq, t_headline, t_number, t_poll, t_steps, t_story_founder, t_story_scenario, t_story_news
(all 1080x1350, 4:5, safe on IG/LinkedIn/X). A 'WARN off-canvas: logo' on the story templates is expected (logo sits low).
In HEAD, wrap the accent words in <b>...</b> to make them blue.
"""
import json, sys, pathlib, shutil
from playwright.sync_api import sync_playwright

STUDIO = pathlib.Path(__file__).parent.resolve()
ROOT = STUDIO.parent

CHECK = """() => {
  const sel = ['h1','.body','.kick','.num','.opts','.list','.lg','.logo','.blk','.rule'];
  const els = sel.flatMap(s => [...document.querySelectorAll(s)]).filter(e => getComputedStyle(e).display!='none');
  const R = e => e.getBoundingClientRect(); const out = [];
  for (const e of els){const r=R(e); if(r.bottom>1290||r.right>1076||r.left<0||r.top<0) out.push('off-canvas: '+(e.className||e.tagName));}
  const blocks = [...document.querySelectorAll('h1,.body,.opts,.list,.num')];
  for (let i=0;i<blocks.length;i++) for (let j=i+1;j<blocks.length;j++){
    if (blocks[i].contains(blocks[j])||blocks[j].contains(blocks[i])) continue;
    const a=R(blocks[i]), b=R(blocks[j]);
    if (a.left<b.right && b.left<a.right && a.top<b.bottom && b.top<a.bottom) out.push('overlap: '+(blocks[i].className||blocks[i].tagName)+' / '+(blocks[j].className||blocks[j].tagName));}
  return out; }"""

def chrome():
    for p in ["/usr/bin/google-chrome", shutil.which("chromium") or "", shutil.which("chromium-browser") or ""]:
        if p and pathlib.Path(p).exists():
            return p
    return None

def main(spec):
    jobs = json.load(open(spec))
    with sync_playwright() as p:
        exe = chrome()
        b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for j in jobs:
            s = (STUDIO / j["tpl"]).read_text()
            for k, v in j["vars"].items():
                s = s.replace("{{%s}}" % k, str(v))
            tmp = STUDIO / ("_render_" + j["tpl"])
            tmp.write_text(s)
            pg.goto(tmp.as_uri()); pg.wait_for_timeout(300)
            warn = pg.evaluate(CHECK)
            out = ROOT / j["out"]; out.parent.mkdir(parents=True, exist_ok=True)
            pg.screenshot(path=str(out))
            tmp.unlink()
            print(j["out"], ("WARN " + "; ".join(warn)) if warn else "ok")
        b.close()

if __name__ == "__main__":
    main(sys.argv[1])
