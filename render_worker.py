#!/usr/bin/env python3
"""Render worker: renders a frame range of scene.html via headless Chromium + SwiftShader WebGL."""
import argparse, base64, sys, time, os
from playwright.sync_api import sync_playwright

FLAGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu-sandbox",
    "--ignore-gpu-blocklist",
    "--disable-background-timer-throttling",
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--s", type=int, required=True)
    ap.add_argument("--e", type=int, required=True)  # exclusive
    ap.add_argument("--out", required=True)
    ap.add_argument("--k", type=int, default=2)
    ap.add_argument("--sh", default="1")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    url = f"{args.url}?k={args.k}&sh={args.sh}"
    t_all = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=FLAGS)
        page = browser.new_page(viewport={"width": 1200, "height": 700})
        page.on("pageerror", lambda e: print("PAGEERROR:", e, flush=True))
        page.on("console", lambda m: print("CONSOLE:", m.text, flush=True) if m.type == "error" else None)
        page.goto(url, wait_until="load", timeout=120000)
        page.wait_for_function("window.__ready === true", timeout=120000)
        # verify WebGL actually works
        ok = page.evaluate("!!window.renderFrame")
        if not ok:
            print("FATAL: renderFrame missing", flush=True)
            sys.exit(2)
        t0 = time.time()
        for i in range(args.s, args.e):
            data = page.evaluate(f"window.renderFrame({i})")
            b64 = data.split(",", 1)[1]
            with open(os.path.join(args.out, f"f_{i:05d}.png"), "wb") as fh:
                fh.write(base64.b64decode(b64))
            if (i - args.s) % 24 == 0 or i == args.e - 1:
                done = i - args.s + 1
                rate = (time.time() - t0) / done
                eta = rate * (args.e - i - 1)
                print(f"[{args.s}-{args.e}] {done}/{args.e-args.s} fps={1/rate:.2f}f/s eta={eta:.0f}s", flush=True)
        browser.close()
    print(f"DONE {args.s}-{args.e} in {time.time()-t_all:.1f}s", flush=True)

if __name__ == "__main__":
    main()
