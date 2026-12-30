#!/usr/bin/env python3
"""Render a 4-second 3D title film with Bloodshot's verified AFTERLIGHT engine.

Derives a temporary film from vendor/bloodshot/src/examples/flagship/afterlight.blood
with the supplied title/caption/overline, compiles and renders it via BLOOD/MetalRT,
copies the MP4 to --out, and removes the temporary film/binary.

Usage:
  bloodshot-afterlight.py --title "Orca's Tide" --out "Orca's Tide.mp4" [--fast]
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))


def die(message):
    print("bloodshot-afterlight: " + message, file=sys.stderr)
    sys.exit(1)


def studio_root():
    try:
        out = subprocess.check_output([os.path.join(HERE, "find-studio.sh")], text=True).strip()
        if out:
            return out
    except Exception:
        pass
    env = os.environ.get("ANIMATION_STUDIO_ROOT")
    if env and os.path.isdir(env):
        return env
    return None


def sanitize(raw, limit):
    if not raw:
        return ""
    folded = raw.upper()
    out = []
    for ch in folded:
        v = ord(ch)
        keep = (65 <= v <= 90) or (48 <= v <= 57) or v in (32, 38, 39, 45, 46, 44, 33, 63, 43)
        if keep:
            out.append(ch)
        elif out and out[-1] != " ":
            out.append(" ")
    collapsed = " ".join("".join(out).split())
    return collapsed[:limit].strip()


def make_source(template, slug, title, caption, overline, fast):
    title_size = 64.0 * min(1.0, 17.0 / max(1, len(title)))
    s = template
    s = s.replace("AN ORIGINAL BLOODSHOT STUDY", overline)
    s = s.replace("A STUDY IN LIGHT & MOTION", caption)
    s = s.replace('"AFTERLIGHT"', '"%s"' % title)
    s = s.replace('"Afterlight"', '"%s"' % title)
    s = s.replace("Afterlight:", title + ":")
    s = s.replace("TypeBox.measure(64.0", "TypeBox.measure(%.2f" % title_size)
    if fast:
        s = s.replace("spp: 48u32, bounces: 6u32", "spp: 16u32, bounces: 4u32")
        s = s.replace("denoise_passes: 3u32", "denoise_passes: 2u32")
    s = s.replace("bloodshot.afterlight", "bloodshot." + slug)
    s = s.replace("afterlight_scene", slug + "_scene")
    s = s.replace("afterlight", slug)
    return s


def main():
    parser = argparse.ArgumentParser(description="Bloodshot AFTERLIGHT 3D title film")
    parser.add_argument("--title", required=True)
    parser.add_argument("--caption", default="A STUDY IN LIGHT & MOTION")
    parser.add_argument("--overline", default="A MAX ANIMATION")
    parser.add_argument("--out", required=True)
    parser.add_argument("--fast", action="store_true", help="30 fps, 16 spp, 4 bounces (about 3 min)")
    parser.add_argument("--fps", type=int, default=0, help="override fps (default 30 fast / 60 full)")
    parser.add_argument("--timeout", type=float, default=1500)
    args = parser.parse_args()

    title = sanitize(args.title, 22)
    if not title:
        die("title must contain letters or digits")
    caption = sanitize(args.caption, 34) or "A STUDY IN LIGHT & MOTION"
    overline = sanitize(args.overline, 30) or "A MAX ANIMATION"
    fps = args.fps or (30 if args.fast else 60)

    studio = studio_root()
    if not studio:
        die("Animation Studio root not found (set ANIMATION_STUDIO_ROOT)")
    checkout = os.environ.get("BLOODSHOT_ROOT") or os.path.join(studio, "vendor", "bloodshot")
    template_path = os.path.join(checkout, "src/examples/flagship/afterlight.blood")
    runner = os.path.join(checkout, "scripts/bloodshot")
    if not (os.path.isfile(template_path) and os.access(runner, os.X_OK)):
        die("Bloodshot checkout/template not found at " + checkout)

    cache = os.environ.get("MAX_BLOODSHOT_CACHE") or os.path.join(studio, ".build", "bloodshot-cache")
    os.makedirs(os.path.join(cache, "blood"), exist_ok=True)

    slug = "maxfilm" + uuid.uuid4().hex[:8]
    film = os.path.join(checkout, "src/examples/flagship", slug + ".blood")
    target_dir = os.path.join(checkout, "target")
    rendered = os.path.join(target_dir, slug + ".mp4")
    started = time.time()
    try:
        template = open(template_path, encoding="utf-8").read()
        open(film, "w", encoding="utf-8").write(make_source(template, slug, title, caption, overline, args.fast))
        env = os.environ.copy()
        env["XDG_CACHE_HOME"] = cache
        env["BLOOD_CACHE_DIR"] = os.path.join(cache, "blood")
        env["PATH"] = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:" + env.get("PATH", "")
        print("bloodshot-afterlight: rendering %r at %d fps (%s quality); this takes minutes..." %
              (title, fps, "fast" if args.fast else "full"), file=sys.stderr)
        try:
            proc = subprocess.run([runner, "render", slug, "target/%s.mp4" % slug, "--fps", str(fps)],
                                  cwd=checkout, env=env, capture_output=True, text=True, timeout=args.timeout)
        except subprocess.TimeoutExpired:
            die("Bloodshot render timed out after %d seconds" % int(args.timeout))
        if proc.returncode != 0 or not os.path.isfile(rendered):
            detail = ((proc.stderr or "") + (proc.stdout or "")).strip()[-500:]
            die("Bloodshot render failed (exit %s): %s" % (proc.returncode, detail))
        out = os.path.abspath(args.out)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if os.path.exists(out):
            os.remove(out)
        shutil.copy2(rendered, out)
        print(json.dumps({
            "ok": True, "path": out, "title": title, "caption": caption, "overline": overline,
            "fps": fps, "seconds": 4.0, "bytes": os.path.getsize(out),
            "quality": "fast" if args.fast else "full", "render_seconds": round(time.time() - started, 1),
        }))
    finally:
        for path in [film] + glob.glob(os.path.join(target_dir, slug + "*")):
            try:
                if os.path.isdir(path):
                    shutil.rmtree(path, ignore_errors=True)
                elif os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass


if __name__ == "__main__":
    main()
