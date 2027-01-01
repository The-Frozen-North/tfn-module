"""What the client tests share: run a dev server command, drive the game, and check something."""
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "dev"), str(ROOT / "tools" / "control_panel")]
import config  # noqa: E402
import kit  # noqa: E402

_env = ROOT / ".env"
_cx = os.environ.get("NWNCX") or (config.get_env(config.read(_env), "NWNCX") if _env.exists() else None)
if not _cx or not (Path(_cx) / "tools" / "win" / "game.py").is_file():
    sys.exit("Put the folder of your cx checkout in .env, like NWNCX=E:\\cx")
sys.path.insert(0, str(Path(_cx) / "tools" / "win"))
import game  # noqa: E402


def dev(command):
    """A /dev command, such as dev("tp core"). Stops the test when the server says ERROR."""
    answer = kit.ask("cmd " + command)
    if answer.startswith("ERROR"):
        sys.exit(f"FAIL  /dev {command}: {answer}")
    return answer


def check(what, ok):
    print(("ok    " if ok else "FAIL  ") + what, flush=True)
    if not ok:
        print("      screenshot: " + game.shot()["file"])
        sys.exit(1)


def enter_world():
    """Start the game and log in with the first character, unless that's done already."""
    if not game.connection():
        game.start(f"127.0.0.1:{kit.core.PORT}")
    if game.ask("state")["screen"] != "game":
        game.login(1, 90)


def soon(question, seconds=8):
    """True once question() is, False when it still isn't after some seconds."""
    end = time.time() + seconds
    while time.time() < end:
        if question():
            return True
        time.sleep(0.2)
    return False


def window_open(window):
    return any(w["window"] == window for w in game.ask("widgets")["widgets"])
