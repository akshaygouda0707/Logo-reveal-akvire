"""Deterministic headless-Chromium frame renderer -> H.264/AAC MP4 via PyAV."""
import sys
import os
import io
import math
import argparse
import wave
import av
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
HTML_URL = f"file://{os.path.join(HERE, 'index.html')}?render=1"
WIDTH = 1920
HEIGHT = 1080
FPS = 30
DURATION = 24.0
TOTAL_FRAMES = int(DURATION * FPS)


def render_preview(out_sheet):
    times = [0.65, 3.20, 4.55, 6.90, 9.60, 10.90, 13.00, 16.20, 18.80, 20.60, 22.45, 23.60]
    tiles = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            args=["--no-sandbox", "--disable-gpu-sandbox", "--disable-dev-shm-usage", "--use-gl=angle", "--use-angle=swiftshader"],
        )
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        page.goto(HTML_URL, wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.evaluate("() => { window.__RENDER_MODE = true; }")
        for t in times:
            page.evaluate(f"() => window.__setTime({t:.4f})")
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            png = page.screenshot(type="png")
            im = Image.open(io.BytesIO(png)).convert("RGB")
            tiles.append((t, im))
            if t in (22.45, 23.60):
                full_out = os.path.join(os.path.dirname(out_sheet), f"full_{t:05.2f}.png")
                im.save(full_out)
        browser.close()

    cols, tw, th = 4, 480, 270
    rows = math.ceil(len(tiles) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * th), (10, 10, 12))
    draw = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (c * tw, r * th))
        lbl = f"t={t:05.2f}s"
        draw.rectangle([c * tw, r * th, c * tw + 90, r * th + 20], fill=(0, 0, 0))
        draw.text((c * tw + 6, r * th + 4), lbl, fill=(255, 200, 120))
    os.makedirs(os.path.dirname(out_sheet), exist_ok=True)
    sheet.save(out_sheet, quality=92)
    print(f"Saved preview contact sheet: {out_sheet}")


def render_mp4(wav_path, out_mp4):
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    container = av.open(out_mp4, mode="w", format="mp4")
    vstream = container.add_stream("libx264", rate=FPS)
    vstream.width = WIDTH
    vstream.height = HEIGHT
    vstream.pix_fmt = "yuv420p"
    vstream.options = {"crf": "18", "preset": "medium", "movflags": "+faststart"}

    astream = container.add_stream("aac", rate=44100)
    astream.layout = "stereo"
    astream.bit_rate = 192000

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            args=["--no-sandbox", "--disable-gpu-sandbox", "--disable-dev-shm-usage", "--use-gl=angle", "--use-angle=swiftshader"],
        )
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        page.goto(HTML_URL, wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.evaluate("() => { window.__RENDER_MODE = true; }")

        for fidx in range(TOTAL_FRAMES):
            t = fidx / FPS
            page.evaluate(f"() => window.__setTime({t:.6f})")
            png = page.screenshot(type="jpeg", quality=96)
            im = Image.open(io.BytesIO(png)).convert("RGB")
            vf = av.VideoFrame.from_image(im)
            vf.pts = fidx
            for pkt in vstream.encode(vf):
                container.mux(pkt)
            if fidx % 60 == 0 or fidx == TOTAL_FRAMES - 1:
                print(f"Rendered frame {fidx + 1}/{TOTAL_FRAMES} ({t:.2f}s)", flush=True)
        browser.close()

    for pkt in vstream.encode():
        container.mux(pkt)

    # Mux stereo WAV audio into AAC stream
    if os.path.exists(wav_path):
        with av.open(wav_path) as ac:
            ain = ac.streams.audio[0]
            resampler = av.AudioResampler(format="fltp", layout="stereo", rate=44100)
            for af in ac.decode(ain):
                for rf in resampler.resample(af):
                    for pkt in astream.encode(rf):
                        container.mux(pkt)
            for pkt in astream.encode():
                container.mux(pkt)

    container.close()
    print(f"DONE! Wrote MP4: {out_mp4} ({os.path.getsize(out_mp4) / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "akvire-logo-reveal.mp4"))
    ap.add_argument("--wav", default=os.path.join(HERE, "akvire-audio.wav"))
    ap.add_argument("--sheet", default="/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/ededebce-7df9-4044-99e5-ef1efdcf43ed/scratch/preview_sheet.jpg")
    args = ap.parse_args()
    if args.preview:
        render_preview(args.sheet)
    else:
        render_mp4(args.wav, args.out)
