"""Reads and changes the settings files without disturbing the rest of their text."""
import re


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".new")
    with open(part, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    part.replace(path)


def newline(text):
    return "\r\n" if "\r\n" in text else "\n"


# KEY=value files: config/common.env and .env

def get_env(text, key):
    found = re.search(rf"^(?:export\s+)?{key}=([^\r\n]*)", text, re.M)
    return found.group(1).strip().strip('"') if found else None


def set_env(text, key, value):
    line = rf"^((?:export\s+)?{key}=)[^\r\n]*"
    if re.search(line, text, re.M):
        return re.sub(line, lambda m: m.group(1) + value, text, count=1, flags=re.M)
    end = newline(text)
    return text + ("" if not text or text.endswith("\n") else end) + f"{key}={value}{end}"


# The environment list in a compose file. NWN_SERVERNAME keeps the quotes around
# its value, because the files have always had them.

ITEM = r"^([ \t]*-[ \t]*)(['\"]?){key}=([^\r\n]*?)[ \t]*(?=\r?$)"


def get_compose(text, key):
    found = re.search(ITEM.format(key=key), text, re.M)
    if not found:
        return None
    quote, value = found.group(2), found.group(3)
    if quote and value.endswith(quote):
        value = value[:-1].replace("''", "'") if quote == "'" else value[:-1]
    return value.replace("$$", "$").strip('"')


def set_compose(text, key, value):
    """Set one variable. An empty value removes it, except for the server name."""
    value = f'"{value}"' if key == "NWN_SERVERNAME" else value
    item = f"{key}={value}".replace("$", "$$")
    if not re.fullmatch(r'[\w=".,!?()+/$-]([\w ="\.,!?()+/$-]*[\w=".,!?()+/$-])?', item):
        item = "'" + item.replace("'", "''") + "'"
    found = re.search(ITEM.format(key=key), text, re.M)
    if found:
        if not value:
            return text[:found.start()] + re.sub(r"^\r?\n", "", text[found.end():])
        return text[:found.start()] + found.group(1) + item + text[found.end():]
    if not value:
        return text
    after = re.search(ITEM.format(key="NWN_PORT"), text, re.M)
    if not after:
        raise ValueError("no NWN_PORT line to add it after")
    return text[:after.end()] + newline(text) + after.group(1) + item + text[after.end():]


# env.2da, which the module reads for developer names and Discord addresses

def get_2da(text, row):
    found = re.search(rf"^[ \t]*{row}[ \t]+\S+[ \t]+([^\r\n]*?)[ \t]*(?=\r?$)", text, re.M)
    value = found.group(1).strip('"') if found else ""
    return "" if value == "****" or value.startswith("<") else value


def set_2da(text, row, value):
    value = f'"{value}"' if " " in value else value or "****"
    line = rf"^([ \t]*{row}[ \t]+\S+[ \t]+)[^\r\n]*"
    if not re.search(line, text, re.M):
        raise ValueError(f"env.2da has no row {row}")
    return re.sub(line, lambda m: m.group(1) + value, text, count=1, flags=re.M)


# What the settings page shows. Each load returns plain values, each save takes the same.

def dev_settings(root):
    text = read(root / ".env") if (root / ".env").exists() else ""
    default = get_compose(read(root / "docker-compose-dev.yml"), "NWN_DMPASSWORD") or ""
    return {"decoration": get_env(text, "TFN_DEV_DECORATION") == "1",
            "dm_password": get_env(text, "TFN_DEV_DMPASSWORD") or default}


def save_dev_settings(root, values):
    if not values["dm_password"]:
        raise ValueError("The DM password can't be empty.")
    check_password(values["dm_password"], "The DM password")
    text = read(root / ".env") if (root / ".env").exists() else ""
    text = set_env(text, "TFN_DEV_DECORATION", "1" if values["decoration"] else "0")
    text = set_env(text, "TFN_DEV_DMPASSWORD", values["dm_password"])
    write(root / ".env", text)


def theme(root):
    """"light", "dark", or None to follow the system."""
    value = get_env(read(root / ".env"), "TFN_PANEL_THEME") if (root / ".env").exists() else None
    return value if value in ("light", "dark") else None


def save_theme(root, value):
    text = read(root / ".env") if (root / ".env").exists() else ""
    write(root / ".env", set_env(text, "TFN_PANEL_THEME", value))


RULES = {
    "NWN_MAXCLIENTS": (1, 255),
    "NWN_MINLEVEL": (1, 40),
    "NWN_MAXLEVEL": (1, 40),
    "NWN_DIFFICULTY": (1, 4),
    "NWN_ONEPARTY": (0, 1),
    "NWN_PAUSEANDPLAY": (0, 1),
}


def rules(root):
    text = read(root / "config" / "common.env")
    return {key: get_env(text, key) or "" for key in RULES}


def save_rules(root, values):
    path = root / "config" / "common.env"
    text = read(path)
    for key, (low, high) in RULES.items():
        value = values[key].strip()
        if not value.isdigit() or not low <= int(value) <= high:
            raise ValueError(f"{key} has to be a number from {low} to {high}.")
        text = set_env(text, key, str(int(value)))
    if int(values["NWN_MINLEVEL"]) > int(values["NWN_MAXLEVEL"]):
        raise ValueError("The lowest level can't be above the highest level.")
    if text != read(path):
        write(path, text)


LIVE_COMPOSE = {"name": "NWN_SERVERNAME", "public": "NWN_PUBLICSERVER", "player_password": "NWN_PLAYERPASSWORD",
                "dm_password": "NWN_DMPASSWORD"}
LIVE_2DA = {"admin_key": 0, "admin_name": 1, "webhook": 2, "bug_webhook": 3, "admin2_key": 4, "admin2_name": 5}


def live_is_set_up(root):
    return (root / "server" / "docker-compose.yml").exists()


def live_files(root):
    """The live server's two settings files, or their templates before setup."""
    compose, env = root / "server" / "docker-compose.yml", root / "server" / "env" / "env.2da"
    text = read(compose) if compose.exists() else re.sub(
        r"\A(#[^\n]*\n)+\s*", "", read(root / "server" / "docker-compose-template.yml"))
    return text, read(env if env.exists() else root / "templates" / "env.2da")


def live_settings(root):
    compose, env = live_files(root)
    values = {name: get_compose(compose, key) or "" for name, key in LIVE_COMPOSE.items()}
    values["public"] = values["public"] == "1"
    values.update({name: get_2da(env, row) for name, row in LIVE_2DA.items()})
    return values


def save_live_settings(root, values):
    values = {k: v.strip() if isinstance(v, str) else v for k, v in values.items()}
    problem = live_name_problem(values["name"])
    if problem:
        raise ValueError(problem)
    for who, key, name in (("The developer", "admin_key", "admin_name"), ("The second developer", "admin2_key", "admin2_name")):
        if bool(values[key]) != bool(values[name]):
            raise ValueError(f"{who} needs both a player name and a CD key, or neither.")
    if not values["dm_password"]:
        raise ValueError("The live server needs a DM password.")
    # Only what changed is checked and written, so values someone typed into the files by hand survive.
    old = live_settings(root)
    changed = {k: v for k, v in values.items() if v != old[k] or not live_is_set_up(root)}
    for name, what in (("player_password", "The player password"), ("dm_password", "The DM password")):
        check_password(changed.get(name, ""), what)
    for name in ("webhook", "bug_webhook"):
        if name in changed:
            changed[name] = webhook_path(changed[name])
    if any('"' in v or "\n" in v for v in changed.values() if isinstance(v, str)):
        raise ValueError("These settings can't have quotation marks in them.")
    compose, env = live_files(root)
    for name, value in changed.items():
        if name in LIVE_COMPOSE:
            compose = set_compose(compose, LIVE_COMPOSE[name], str(int(value)) if name == "public" else value)
        else:
            env = set_2da(env, LIVE_2DA[name], value)
    write(root / "server" / "docker-compose.yml", compose)
    write(root / "server" / "env" / "env.2da", env)


def live_name_problem(name):
    """on_mod_load looks for these words in the server name."""
    if not name.strip():
        return "The live server needs a name."
    if '"' in name:
        return "The server name can't have quotation marks in it."
    if "DEV" in name:
        return "The live server's name can't contain DEV in capitals. The module would run in developer mode."
    if "SEED" in name:
        return "The live server's name can't contain SEED in capitals. The module would start seeding and shut down."
    return None


def check_password(value, what):
    if value and not re.fullmatch(r"[A-Za-z0-9_.!?+-]+", value):
        raise ValueError(f"{what} can only have letters, numbers and _ . ! ? + - in it.")


def webhook_path(value):
    """The module sends to a path on discord.com, so take the address Discord gives you and keep that part."""
    if not value:
        return ""
    found = re.fullmatch(r"(?:https://(?:\w+\.)?discord(?:app)?\.com)?(/api/webhooks/\d+/[\w-]+(?:/slack)?)/?", value)
    if not found:
        raise ValueError("That isn't a Discord webhook address. In Discord it's under Channel settings, Integrations.")
    path = found.group(1)
    return path if path.endswith("/slack") else path + "/slack"
