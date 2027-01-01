"""Plays the basics in the real game: getting hurt, a chest, equipping, a shop, abilities and windows.

    python dev/kit.py start
    python dev/client_tests/play_controls.py

Run it after a change to cx or the cheats. It also shows how the game.py commands are used.
"""
from client import check, dev, enter_world, game, soon

ask = game.ask


def carried(name):
    """How many of these the character has, and the slots they're worn in."""
    found = ask(f"items {name}")["items"]
    return sum(i.get("stack", 1) for i in found), [i["slot"] for i in found if "slot" in i]


def hurt_and_healed():
    dev("heal")
    check("health is full after a heal", soon(lambda: ask("health")["hp"] == ask("health")["max"]))
    dev("hurt 4")
    check("health shows a wound", soon(lambda: ask("health")["hp"] < ask("health")["max"]))
    dev("heal")


def chest():
    before, _ = carried("torch")
    dev("chest nw_it_torch001")
    ask("use Dev chest")
    check("a chest opens and shows what's in it", soon(open_chest))
    ask("loot all")
    check("loot all takes it", soon(lambda: carried("torch")[0] > before))
    ask("loot close")


def open_chest():
    try:
        return any("Torch" in i["name"] for i in ask("loot")["items"])
    except game.Failed:    # it isn't open yet
        return False


def equip():
    ask("equip torch")
    check("equip puts it in a hand", soon(lambda: carried("torch")[1]))
    ask("unequip torch")
    check("unequip takes it off", soon(lambda: not carried("torch")[1]))
    have, _ = carried("torch")
    ask("drop torch")
    check("drop puts it down", soon(lambda: carried("torch")[0] < have))


def shop():
    dev("gold 500")
    dev("shop")

    def goods():
        try:
            return ask("store")["items"]
        except game.Failed:
            return []
    check("a shop shows what it sells", soon(goods))
    gold, ale = ask("items")["gold"], carried("ale")[0]
    ask("buy Ale")
    check("buying costs gold and puts it in the pack", soon(lambda: ask("items")["gold"] < gold and carried("ale")[0] > ale))
    game.close()
    check("close closes the shop", soon(lambda: not goods()))


def abilities():
    check("the quickbar can be read", ask("quickbar")["ok"])
    check("so can the feats", ask("feats")["feats"])
    ask("item cure light")
    check("drinking a potion shows in the log", soon(lambda: any("Potion of Cure Light" in x for x in ask("log 10")["lines"])))


def windows():
    ask("examine Dev chest")
    check("the examine window can be read", soon(lambda: ask("screen Dev chest")["screen"]))
    game.key("escape")
    ask("panel journal")
    check("the journal opens", soon(lambda: ask("screen Journal")["screen"]))
    game.close("Journal")
    check("close closes it", soon(lambda: not ask("screen Journal")["screen"]))


def main():
    enter_world()
    dev("god off")
    hurt_and_healed()
    chest()
    equip()
    shop()
    abilities()
    windows()
    print("PASS")


if __name__ == "__main__":
    main()
