#!/usr/bin/env python3
"""Generate a self-contained animated SVG with Antigravity's Pro tier.

Launches the Antigravity app in the background if needed, starts a fresh
agentapi conversation with a unique "Max vector <token>" title, finds the
conversation through Antigravity's local summary store (or the CLI JSON if it
returns first), stops the possibly-blocking CLI, polls the conversation
database for the completed answer, extracts and validates the SVG.

Usage:
  antigravity-svg.py --prompt "Build ..." --out animation.svg
  antigravity-svg.py --prompt-file brief.txt --out animation.svg [--timeout 360]
"""
import argparse
import glob
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import uuid

HOME = os.path.expanduser("~")
APP = "/Applications/Antigravity.app"
AGENTAPI = os.path.join(HOME, ".gemini/antigravity/bin/agentapi")
DAEMON = os.path.join(HOME, ".gemini/antigravity/daemon")
CONVS = os.path.join(HOME, ".gemini/antigravity/conversations")
SUMMARIES = os.path.join(HOME, ".gemini/antigravity/conversation_summaries.db")

NO_TOOLS = (
    "IMPORTANT: You are being consulted as a text-only vector animator. Answer directly in your reply. "
    "Do NOT call any tools, do NOT read, write or edit files, do NOT run commands, and do NOT ask for approval. "
    "Return only the SVG code in your reply.\n\n"
)


def die(message):
    print("antigravity-svg: " + message, file=sys.stderr)
    sys.exit(1)


def current_hub():
    files = sorted(glob.glob(os.path.join(DAEMON, "hub_*.json")), key=os.path.getmtime, reverse=True)
    for path in files:
        try:
            data = json.load(open(path))
            pid = int(data.get("pid") or 0)
            port = int(data.get("httpPort") or 0)
            csrf = data.get("csrfToken") or ""
            if pid <= 0 or port <= 0 or not csrf:
                continue
            try:
                os.kill(pid, 0)
            except OSError as exc:
                if exc.errno != 1:  # EPERM means alive
                    continue
            return port, csrf
        except Exception:
            continue
    return None


def ensure_hub(timeout=45):
    hub = current_hub()
    if hub:
        return hub
    if not os.path.isdir(APP):
        die("Google Antigravity is not installed at /Applications/Antigravity.app")
    if not os.access(AGENTAPI, os.X_OK):
        die("Antigravity agent API helper not found at " + AGENTAPI)
    subprocess.run(["/usr/bin/open", "-g", "-a", "Antigravity"], check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.time() + min(timeout, 45)
    while time.time() < deadline:
        hub = current_hub()
        if hub:
            return hub
        time.sleep(0.5)
    die("Antigravity did not start in time. Open Antigravity once, check you are signed in, then retry.")


def varint(buf, i):
    value = 0
    shift = 0
    while i < len(buf):
        b = buf[i]
        i += 1
        value |= (b & 0x7F) << shift
        if not (b & 0x80):
            return value, i
        shift += 7
        if shift > 63:
            break
    raise ValueError("bad varint")


def parse_fields(buf):
    out = []
    i = 0
    while i < len(buf):
        try:
            tag, i = varint(buf, i)
        except Exception:
            return out
        field, wire = tag >> 3, tag & 7
        try:
            if wire == 0:
                _, i = varint(buf, i)
                out.append((field, None))
            elif wire == 2:
                length, i = varint(buf, i)
                out.append((field, buf[i:i + length]))
                i += length
            elif wire == 1:
                out.append((field, buf[i:i + 8])); i += 8
            elif wire == 5:
                out.append((field, buf[i:i + 4])); i += 4
            else:
                return out
        except Exception:
            return out
    return out


def response_text(payload):
    top = parse_fields(payload)
    response = next((value for field, value in top if field == 20 and isinstance(value, bytes)), None)
    if response is None:
        return None
    sub = parse_fields(response)
    for number in (1, 8):
        for field, value in sub:
            if field == number and isinstance(value, bytes):
                text = value.decode("utf-8", "replace").strip()
                if text:
                    return text
    return None


def copy_sqlite(base, dest_dir, name):
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, name)
    for suffix in ("", "-wal", "-shm"):
        src = base + suffix
        if os.path.exists(src):
            shutil.copy2(src, dest + suffix)
    return dest


def find_conversation(title, work):
    try:
        copy = copy_sqlite(SUMMARIES, os.path.join(work, "summary-snapshot"), "summaries.db")
        db = sqlite3.connect(copy)
        try:
            row = db.execute(
                "SELECT conversation_id FROM conversation_summaries WHERE title = ? ORDER BY last_modified_time DESC LIMIT 1",
                (title,),
            ).fetchone()
            return row[0] if row and row[0] else None
        finally:
            db.close()
    except Exception:
        return None


def read_reply(cid, work):
    """Returns (state, text_or_message) where state is pending|answer|needs_approval."""
    base = os.path.join(CONVS, cid + ".db")
    if not os.path.exists(base):
        return "pending", None
    try:
        copy = copy_sqlite(base, os.path.join(work, "reply-snapshot"), cid + ".db")
        db = sqlite3.connect(copy)
        try:
            rows = db.execute("SELECT step_type, status, step_payload FROM steps ORDER BY idx").fetchall()
        finally:
            db.close()
    except Exception as exc:
        return "pending", str(exc)
    if not rows:
        return "pending", None
    step_type, status, payload = rows[-1]
    if int(step_type) == 15 and int(status) == 3 and payload:
        text = response_text(payload)
        if text:
            return "answer", text
    if int(status) == 9:
        return "needs_approval", None
    return "pending", None


def extract_svg(text):
    lower = text.lower()
    start = lower.find("<svg")
    end = lower.rfind("</svg>")
    if start < 0 or end < 0 or end <= start:
        return None
    return text[start:end + 6].strip()


def validate_svg(svg):
    if len(svg) < 200:
        return "the SVG is too short"
    if not svg.startswith("<svg") or not svg.endswith("</svg>"):
        return "document must start at <svg> and end at </svg>"
    if len(svg) > 1_600_000:
        return "SVG is larger than 1.6 MB"
    lower = svg.lower()
    if "<script" in lower or re.search(r"\son[a-z]+\s*=", lower):
        return "JavaScript is not allowed"
    for bad in ("<foreignobject", "<iframe", "<image", "<img"):
        if bad in lower:
            return "'%s' is not allowed" % bad
    if not re.search(r"@keyframes|animation\s*:|animation-name", lower):
        return "the SVG has no CSS @keyframes/animations (required by the CSS-seek renderer)"
    scrubbed = lower.replace("http://www.w3.org/2000/svg", "").replace("http://www.w3.org/1999/xlink", "")
    if re.search(r"https?://", scrubbed):
        return "external URLs are not allowed"
    if "<title" not in lower and "<text" not in lower:
        return "no <text> or <title> found"
    return None


def main():
    parser = argparse.ArgumentParser(description="Generate an animated SVG with Antigravity Pro")
    parser.add_argument("--prompt", default="")
    parser.add_argument("--prompt-file", default="")
    parser.add_argument("--out", required=True)
    parser.add_argument("--timeout", type=float, default=360)
    parser.add_argument("--model", default="pro")
    parser.add_argument("--no-tools-note", action="store_true", help="do not prepend the text-only no-tools instruction")
    args = parser.parse_args()

    prompt = args.prompt
    if args.prompt_file:
        prompt = open(args.prompt_file, encoding="utf-8").read()
    prompt = prompt.strip()
    if not prompt:
        die("provide --prompt or --prompt-file")
    if not args.no_tools_note:
        prompt = NO_TOOLS + prompt

    port, csrf = ensure_hub()
    token = uuid.uuid4().hex[:8]
    title = "Max vector " + token
    work = tempfile.mkdtemp(prefix="ag-svg-")
    started = time.time()
    process = None
    out_f = err_f = None
    try:
        out_path = os.path.join(work, "agentapi-out.json")
        err_path = os.path.join(work, "agentapi-err.txt")
        out_f = open(out_path, "wb")
        err_f = open(err_path, "wb")
        env = os.environ.copy()
        env["ANTIGRAVITY_LS_ADDRESS"] = "127.0.0.1:%d" % port
        env["ANTIGRAVITY_CSRF_TOKEN"] = csrf
        process = subprocess.Popen(
            [AGENTAPI, "new-conversation", "--model=" + args.model, "--title=" + title, "--", prompt],
            cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=out_f, stderr=err_f,
        )

        cid = None
        find_deadline = time.time() + 90
        while time.time() < find_deadline:
            try:
                data = json.load(open(out_path))
                cid = data["response"]["newConversation"]["conversationId"]
                if cid:
                    break
            except Exception:
                pass
            cid = find_conversation(title, work)
            if cid:
                break
            if process.poll() is not None and time.time() > started + 3:
                # Process exited; give the JSON file one more chance.
                try:
                    data = json.load(open(out_path))
                    cid = data["response"]["newConversation"]["conversationId"]
                except Exception:
                    pass
                break
            time.sleep(0.7)

        if not cid:
            try:
                out_f.flush()
                err = open(err_path, encoding="utf-8", errors="replace").read().strip()
            except Exception:
                err = ""
            die("Antigravity did not register the conversation in time." + (" " + err[-240:] if err else ""))

        # Stop the CLI if it is blocking on the long generation; the hub keeps running it.
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                try:
                    process.wait(timeout=2)
                except Exception:
                    pass

        deadline = time.time() + args.timeout
        reply = None
        while time.time() < deadline:
            state, text = read_reply(cid, work)
            if state == "answer":
                reply = text
                break
            if state == "needs_approval":
                die("Antigravity tried to use a tool that needs approval in its window. Keep the explicit no-tools instruction in the brief (the default) and retry.")
            time.sleep(0.8)
        if reply is None:
            die("Antigravity took longer than %d seconds to return the SVG." % int(args.timeout))

        svg = extract_svg(reply)
        if not svg:
            die("the reply did not contain a complete <svg>...</svg> (started: %r)" % reply[:160])
        problem = validate_svg(svg)
        if problem:
            die("the returned SVG is not usable: " + problem)

        out = os.path.abspath(args.out)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8").write(svg + "\n")
        print(json.dumps({
            "ok": True, "path": out, "bytes": len(svg.encode("utf-8")),
            "conversation_id": cid, "title": title,
            "animations": svg.count("@keyframes"), "seconds": round(time.time() - started, 1),
        }))
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=1)
            except Exception:
                try:
                    process.kill()
                except Exception:
                    pass
        for handle in (out_f, err_f):
            try:
                if handle:
                    handle.close()
            except Exception:
                pass
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
