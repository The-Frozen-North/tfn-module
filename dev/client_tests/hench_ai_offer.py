"""The first-henchman AI offer in the real game: it opens once, and each button saves its answer.

    python dev/kit.py start --ai
    python dev/kit.py push
    python dev/client_tests/hench_ai_offer.py
"""
import time

from client import check, dev, enter_world, game, soon, window_open

WINDOW = "hen_ai_ask"


def hire_in_conversation(tag):
    """Hire by talking, so the dialogue script runs too."""
    dev("dismiss")
    dev(f"bring {tag}")
    time.sleep(1)
    dev(f"talk {tag}")
    last = None
    for _ in range(40):
        talk = game.ask("dialog")
        if window_open(WINDOW):
            return
        if talk["talking"] and talk["text"] != last:
            last = talk["text"]
            welcome = [i for i, r in enumerate(talk["replies"], 1) if "Welcome aboard" in r]
            game.ask(f"reply {welcome[0] if welcome else 1}")
        time.sleep(0.3)


def main():
    enter_world()
    asked, off = dev("option option_rw_asked")[-1], dev("option option_rw_off")[-1]
    try:
        check("Role Weaver is on", dev("modint rw_on").endswith("= 1"))
        dev("closewindows")
        dev("gold 5000")

        dev("option option_rw_asked clear")
        hire_in_conversation("hen_tomi")
        check("the offer opens when the first henchman is hired", window_open(WINDOW))
        check("it's marked as asked", dev("option option_rw_asked").endswith("= 1"))
        game.ask(f"click {WINDOW} leave_off")
        check("Leave it off closes it", soon(lambda: not window_open(WINDOW)))
        check("and turns AI talk off", dev("option option_rw_off").endswith("= 1") and dev("int rw_off").endswith("= 1"))

        dev("dismiss")
        dev("hire linu")
        check("a second hire doesn't ask again", not soon(lambda: window_open(WINDOW), 2))

        dev("option option_rw_asked clear")
        dev("dismiss")
        dev("hire tomi")
        check("a new account is asked", soon(lambda: window_open(WINDOW)))
        game.click(WINDOW, "turn_on")
        check("a mouse click on Turn it on closes it", soon(lambda: not window_open(WINDOW)))
        check("and turns AI talk on", dev("option option_rw_off").endswith("= 0") and dev("int rw_off").endswith("= 0"))
        print("PASS")
    finally:
        dev("dismiss")
        dev(f"option option_rw_asked {asked if asked != '0' else 'clear'}")
        dev(f"option option_rw_off {off if off != '0' else 'clear'}")


if __name__ == "__main__":
    main()
