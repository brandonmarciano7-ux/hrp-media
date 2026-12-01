"""HRP Travel animated Reel renderer (1080x1920, 30 fps, H.264 MP4, silent).

Usage: python3 studio/render_video.py spec.json
spec.json = {"out": "posts/2026-12-03/reel.mp4", "dur": 9,
             "vars": {"KICK": "CHARGEBACK MATH", "SIZE": "150",
                      "LINES": ["Paid in January.", "<b>At risk until</b>", "<b>October.</b>"],
                      "BODY": "...", "CTA": "Sell travel? Link in bio."}}
LINES: one string per headline line (keep each line short enough to fit 888px). Wrap accent words in <b>.
Also writes <out>_cover.png (a frame with the full headline) for checking the layout. Look at it before posting.
"""
import json, sys, pathlib, shutil, subprocess, tempfile
from playwright.sync_api import sync_playwright

STUDIO = pathlib.Path(__file__).parent.resolve()
ROOT = STUDIO.parent
FPS = 30

def main(spec_path):
    spec = json.load(open(spec_path))
    v = dict(spec["vars"]); dur = float(spec.get("dur", 9))
    v["LINES"] = "".join(f'<div class="l"><span>{x}</span></div>' for x in v["LINES"])
    v["DUR"] = str(dur)
    html = (STUDIO / "v_reel.html").read_text()
    for k, val in v.items():
        html = html.replace("{{%s}}" % k, str(val))
    tmp = STUDIO / "_render_v_reel.html"; tmp.write_text(html)
    out = ROOT / spec["out"]; out.parent.mkdir(parents=True, exist_ok=True)
    frames = pathlib.Path(tempfile.mkdtemp())
    exe = "/usr/bin/google-chrome" if pathlib.Path("/usr/bin/google-chrome").exists() else None
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(tmp.as_uri()); pg.wait_for_timeout(500)
        n = int(dur * FPS)
        for i in range(n):
            pg.evaluate(f"setT({i / FPS})")
            pg.screenshot(path=str(frames / f"f{i:04d}.png"))
        pg.evaluate(f"setT({dur - 3.0})")
        pg.screenshot(path=str(out.with_name(out.stem + "_cover.png")))
        b.close()
    tmp.unlink()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(frames / "f%04d.png"),
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", str(out)], check=True)
    shutil.rmtree(frames)
    print(spec["out"], round(out.stat().st_size / 1e6, 2), "MB")

if __name__ == "__main__":
    main(sys.argv[1])
