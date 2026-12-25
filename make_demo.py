import os
import subprocess
import wave
from pathlib import Path

from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "takes" / "demo_work"
WORK.mkdir(parents=True, exist_ok=True)
A = ROOT / "takes" / "page@7a68bfc41b707baa6d285236b11fbec7.webm"
B = ROOT / "takes" / "page@d387e3fe77e2822bad3ed9b37e2644aa.webm"
FF = "ffmpeg"

FONT_B = r"C:\Windows\Fonts\arialbd.ttf"
FONT_R = r"C:\Windows\Fonts\arial.ttf"

SEGMENTS = [
    {
        "type": "slide",
        "html": """
        <div class="kicker">CATEGORY 3 &middot; EVENT MINI GAME</div>
        <h1>JET<span>FEINT</span> <em>///</em></h1>
        <p class="lead">Beat the feint. A 30-second booth reflex duel.</p>
        <div class="cards">
          <div class="card"><b>2 players</b><span>One key each &middot; F vs J<br>or tap a ship on touchscreens</span></div>
          <div class="card"><b>12 signals</b><span>Green GO: press fast<br>Red HOLD: hands off</span></div>
          <div class="card"><b>Zero setup</b><span>No account, no server<br>Self-resets between turns</span></div>
        </div>
        """,
        "tts": "Welcome to JetFeint, a booth reflex game built with PyCharm. Two players compete for thirty seconds with no sign up, no personal data, and automatic resets between turns.",
    },
    {
        "type": "clip",
        "src": str(A),
        "start": 0.0,
        "max_len": 17.0,
        "cap": "Cyan presses F, Coral presses J (or taps a pad). Press on green GO; hold still on red HOLD.",
        "tts": "Cyan presses F and Coral presses J, or taps a ship pad on a touchscreen. Press on a green GO arrow to score up to nine hundred points. On red HOLD, keep your hands off to earn one hundred points. An early or false press costs two hundred and fifty.",
    },
    {
        "type": "clip",
        "src": str(A),
        "start": 16.0,
        "max_len": 15.0,
        "cap": "Both racers share the same signal card; delays are shuffled so timing cannot be memorized.",
        "tts": "Both players face the same signal card, but response delays are shuffled so nobody can memorize the rhythm. Watch the score gap widen through fast reactions, clean holds, and fewer false presses.",
    },
    {
        "type": "clip",
        "src": str(A),
        "start": 33.0,
        "max_len": 17.5,
        "cap": "Results show score and median ms, then the table resets itself after 12 seconds. Solo mode vs CPU also included.",
        "tts": "After twelve signals, the results screen shows the winner, hit counts and median reaction time. Twelve seconds later the game resets itself to the lobby with scores cleared, ready for the next pair of attendees. Solo play against the computer is also built in.",
    },
    {
        "type": "clip",
        "src": str(B),
        "start": 31.0,
        "max_len": 12.0,
        "cap": "Live board (?board=1) on a second display: local Top 8 updates after every finish, offline via localStorage.",
        "tts": "On a second monitor, the live board view fills in automatically when a match finishes. It ranks a local top eight by score and median reaction time, using only browser storage on that machine.",
    },
    {
        "type": "slide",
        "html": """
        <div class="kicker">JETBRAINS TOOLING</div>
        <h2 class="title">Built and verified in PyCharm</h2>
        <div class="grid2">
          <div class="card"><b>PyCharm Test Runner</b><span>Ran pytest suites with structured diffs<br><code>3 passed</code> on final build</span></div>
          <div class="card"><b>Code Inspection</b><span><code>inspect</code> with Default profile<br><code>cards.js</code>, <code>build.py</code>, tests &middot; exit 0</span></div>
          <div class="card"><b>PyCharm Formatter</b><span><code>format</code> command on Python sources<br>consistent project style</span></div>
          <div class="card"><b>IDE Project Files</b><span>Committed <code>.idea/</code> modules, SDK<br>and inspection profiles</span></div>
        </div>
        <div class="note">Logs and .idea configuration are public in the repository &middot; PyCharm build PY-253.29346.142</div>
        """,
        "tts": "JetFeint was built and verified with JetBrains PyCharm. PyCharm's test runner, code inspection and formatter all checked this project, and its IDE configuration is committed publicly in the repository.",
    },
    {
        "type": "slide",
        "html": """
        <div class="kicker">REAL TEST FAILURE &middot; CAUGHT BY PYCHARM RUNNER</div>
        <h2 class="title">The fairness bug static code review missed</h2>
        <div class="term bad">
          <div class="tbar">PyCharm pytest session &middot; test_cards.py &middot; BEFORE FIX</div>
          <pre>test_cards.py::test_no_free_turns FAILED

def test_no_free_turns():
    for column in zip(*make_cards()):
&gt;       assert {go for delay, go in column} == {0, 1}
E       assert {1} == {0, 1}
E         Extra items in the left set: ...
E         Missing: 0  (this column was always GO!)

<span class="red">1 failed, 2 passed</span></pre>
        </div>
        <p class="explain">Column = a fixed signal position across all 220 cards. An all-GO column taught players to mash the first and last signals.</p>
        """,
        "tts": "PyCharm's test runner shaped the game design itself. Its failure report revealed that our first generator made some signal positions always GO, so regulars at a booth would learn to mash the first and last signals without watching.",
    },
    {
        "type": "slide",
        "html": """
        <div class="kicker">COMBINATORIAL FIX &middot; RE-RUN IN PYCHARM</div>
        <h2 class="title">220 balanced cards &middot; every slot unpredictable</h2>
        <div class="cards">
          <div class="card"><b>220 cards</b><span>Distinct combinations<br>reproducibly generated</span></div>
          <div class="card"><b>25% HOLD</b><span>165 / 220 GO at every slot<br>3 holds in every match</span></div>
          <div class="card"><b>28,620 ms</b><span>Identical delay budget<br>no stretched matches</span></div>
        </div>
        <div class="pass">PyCharm pytest re-run: 3 passed &nbsp;&middot;&nbsp; No position is all-GO &nbsp;&middot;&nbsp; Delays shuffled at runtime</div>
        """,
        "tts": "We replaced it with two hundred and twenty balanced cards where every position is a hold exactly twenty five percent of the time, and every match has the same total time budget. Re-running tests in PyCharm turned all three checks green.",
    },
    {
        "type": "slide",
        "html": """
        <div class="kicker">READY FOR AN EVENT BOOTH</div>
        <h2 class="title">Try it live &middot; inspect the MIT source</h2>
        <div class="links">
          <div><small>LIVE DEMO</small><b>https://2776709994.github.io/jetfeint/</b></div>
          <div><small>SOURCE &amp; PYCHARM LOGS</small><b>https://github.com/2776709994/jetfeint</b></div>
        </div>
        <ul>
          <li>Pure HTML, CSS and vanilla JS &middot; zero external libraries or copyrighted assets</li>
          <li>End-to-end Playwright verified: 12-signal duel, penalties, live board, auto-reset, 360px touch</li>
          <li>Offline localStorage standings &middot; Web Audio synthesized sound effects</li>
        </ul>
        """,
        "tts": "JetFeint is pure HTML, CSS and vanilla JavaScript, so it runs offline from any laptop with zero external libraries. Playwright tests verified full matches, penalties, standings and touch screens. Try the live build and inspect the MIT licensed code at the links shown.",
    },
]

CSS = """
* { box-sizing: border-box; }
body { margin:0; width:1280px; height:720px; overflow:hidden; background: radial-gradient(circle at 70% 20%, #26316b 0%, #101630 48%, #070a1a 100%); color:#eff7ff; font-family:Arial,sans-serif; padding:54px 70px; }
.kicker { font:bold 19px monospace; letter-spacing:3px; color:#8ee9ff; margin-bottom:22px; }
h1 { font:italic 900 84px Arial; margin:10px 0 6px; letter-spacing:-2px; }
h1 span { color:#67f5ff; } h1 em { font-style:normal; color:#bcfa69; font-size:56px; }
.title { font:900 46px Arial; margin:4px 0 30px; letter-spacing:-1px; }
.lead { font-size:32px; color:#dbe4ff; margin:0 0 44px; }
.cards { display:grid; grid-template-columns:repeat(3,1fr); gap:22px; }
.grid2 { display:grid; grid-template-columns:repeat(2,1fr); gap:20px; }
.card { background:rgba(20,28,64,.86); border:1px solid #5568a8; border-radius:18px; padding:28px 26px; }
.card b { display:block; font-size:32px; color:#bcfa69; margin-bottom:14px; }
.card span { font-size:22px; line-height:1.45; color:#dce5ff; display:block; }
code { font-family:Consolas,monospace; color:#8ee9ff; }
.note { margin-top:26px; font-size:21px; color:#b9c6ee; }
.term { border-radius:16px; overflow:hidden; border:1px solid #ff856e88; background:#0d1020; }
.tbar { background:#2a1624; color:#ffb4a2; font:bold 19px Consolas,monospace; padding:12px 22px; }
pre { margin:0; padding:20px 26px; font:21px/1.42 Consolas,monospace; color:#e6ecff; }
.red { color:#ff856e; font-weight:bold; } .green { color:#bcfa69; }
.explain { font-size:23px; color:#ffe2d9; margin-top:22px; }
.pass { margin-top:28px; background:rgba(82,160,50,.22); border:1px solid #bcfa69; color:#d8ffad; padding:20px 26px; border-radius:14px; font:bold 24px Arial; }
.links { display:flex; flex-direction:column; gap:16px; margin-bottom:26px; }
.links div { background:rgba(20,28,64,.9); border:1px solid #5568a8; border-radius:12px; padding:16px 24px; }
.links small { display:block; font:bold 15px monospace; color:#8ee9ff; letter-spacing:2px; margin-bottom:6px; }
.links b { font-size:27px; color:#bcfa69; }
ul { margin:0; padding-left:26px; font-size:23px; line-height:1.55; color:#e2e9ff; }
"""


def render_slides():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        for i, s in enumerate(SEGMENTS):
            if s["type"] == "slide":
                html = f"<!doctype html><html><meta charset='utf-8'><style>{CSS}</style><body>{s['html']}</body></html>"
                hp = WORK / f"slide_{i}.html"
                hp.write_text(html, encoding="utf-8")
                page.goto(hp.as_uri())
                page.screenshot(path=str(WORK / f"slide_{i}.png"))
        browser.close()


def make_cap_png(text, path):
    im = Image.new("RGBA", (1280, 120), (8, 12, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1280, 4), fill=(103, 245, 255, 255))
    font = ImageFont.truetype(FONT_B, 27)
    # wrap into max 2 lines around 78 chars
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 > 76:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    y = 22 if len(lines) > 1 else 42
    for ln in lines[:2]:
        tw = d.textlength(ln, font=font)
        d.text(((1280 - tw) / 2, y), ln, font=font, fill=(240, 247, 255))
        y += 38
    im.save(path)


def tts_wavs():
    ps_lines = [
        "Add-Type -AssemblyName System.Speech",
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer",
        "$s.SelectVoice('Microsoft Zira Desktop')",
        "$s.Rate = 0",
        "$s.Volume = 100",
    ]
    for i, s in enumerate(SEGMENTS):
        txt = WORK / f"tts_{i}.txt"
        wav = WORK / f"tts_{i}.wav"
        txt.write_text(s["tts"], encoding="utf-8")
        ps_lines.append(f"$s.SetOutputToWaveFile('{wav}')")
        ps_lines.append(f"$s.Speak([System.IO.File]::ReadAllText('{txt}'))")
    ps_lines.append("$s.Dispose()")
    ps1 = WORK / "speak.ps1"
    ps1.write_text("\n".join(ps_lines), encoding="utf-8")
    subprocess.run(["powershell.exe", "-NoProfile", "-File", str(ps1)], check=True)


def wav_seconds(p):
    with wave.open(str(p), "rb") as w:
        return w.getnframes() / w.getframerate()


def build_segments():
    segs = []
    for i, s in enumerate(SEGMENTS):
        wav = WORK / f"tts_{i}.wav"
        dur = wav_seconds(wav) + 0.45
        seg_mp4 = WORK / f"seg_{i}.mp4"
        audio_part = WORK / f"audio_{i}.m4a"
        # normalize audio to exact dur with padding
        subprocess.run([
            FF, "-y", "-v", "error", "-i", str(wav),
            "-af", "apad", "-t", f"{dur:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "160k", str(audio_part)
        ], check=True)
        if s["type"] == "slide":
            # gentle zoompan not needed; static crisp slide
            subprocess.run([
                FF, "-y", "-v", "error", "-loop", "1", "-framerate", "25", "-i", str(WORK / f"slide_{i}.png"),
                "-i", str(audio_part), "-t", f"{dur:.3f}",
                "-vf", "scale=1280:720,format=yuv420p", "-r", "25",
                "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "copy", "-shortest", str(seg_mp4)
            ], check=True)
        else:
            cap_png = WORK / f"cap_{i}.png"
            make_cap_png(s["cap"], cap_png)
            fc = "[0:v]scale=1280:600:force_original_aspect_ratio=decrease,pad=1280:600:(ow-iw)/2:(oh-ih)/2:color=0x070a1a,pad=1280:720:0:0:color=0x070a1a,setsar=1[top];[top][1:v]overlay=0:600,format=yuv420p[v]"
            cmd = [FF, "-y", "-v", "error", "-ss", str(s["start"]), "-i", s["src"]]
            if dur > s["max_len"]:
                cmd += ["-t", str(s["max_len"])]
            cmd += [
                "-loop", "1", "-t", f"{dur:.3f}", "-i", str(cap_png),
                "-i", str(audio_part),
                "-filter_complex", f"{fc};[v]tpad=stop_mode=clone:stop_duration=20,trim=duration={dur:.3f},setpts=PTS-STARTPTS[vout]",
                "-map", "[vout]", "-map", "2:a", "-t", f"{dur:.3f}",
                "-r", "25", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "copy", str(seg_mp4)
            ]
            subprocess.run(cmd, check=True)
        segs.append(seg_mp4)
        print(f"seg {i}: {dur:.2f}s", flush=True)
    return segs


def concat_all(segs):
    lst = WORK / "concat.txt"
    lst.write_text("\n".join(f"file '{str(p).replace(chr(92), '/')}'" for p in segs), encoding="utf-8")
    out = ROOT / "JetFeint.mp4"
    subprocess.run([
        FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "25",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", str(out)
    ], check=True)
    info = subprocess.run([FF, "-i", str(out), "-hide_banner"], capture_output=True, text=True).stderr
    for l in info.splitlines():
        if "Duration" in l:
            print(l.strip())
    return out


if __name__ == "__main__":
    render_slides()
    tts_wavs()
    segs = build_segments()
    out = concat_all(segs)
    print("WROTE", out, out.stat().st_size)
