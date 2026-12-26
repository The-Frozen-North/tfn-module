"""Area settings that need the .are and the .git together, and the module's area list."""
import pytest

import tfn

INTERIOR, UNDERGROUND = 1, 2

# The climates inc_weather.nss knows. Any other value leaves the area with the
# weather of whichever area the loop looked at before it.
CLIMATES = {"moderate", "highland", "polar", "desert", "jungle"}

# Tilesets area_init.nss turns into a climate when the area has none.
POLAR_TILESETS = {"tts01", "tti01", "tts02"}   # rural winter, frozen wastes, rural winter facelift
DESERT_TILESETS = {"ttd01"}

AREAS = [tfn.resref(p) for p in tfn.files("are")]


def climate(area, variables):
    """The climate area_init.nss ends up with: the variable, or a guess from name and tileset."""
    if variables.get("climate"):
        return variables["climate"]
    name, tileset = area["name"], area["tileset"]
    if "Neverwinter" in name:
        return "moderate"
    if "Port Llast" in name:
        return "highland"
    if "Luskan" in name or tileset in POLAR_TILESETS:
        return "polar"
    if tileset in DESERT_TILESETS:
        return "desert"
    return ""


def is_live(resref, area):
    """on_mod_load runs area_init on every area but system (_) and prefab ones."""
    return not resref.startswith("_") and not area["name"].startswith("_PREFAB_")


@pytest.mark.parametrize("resref", AREAS)
def test_area_setup(resref, facts, baseline):
    area = facts[f"{resref}.are.json"]["are"]
    variables = facts.get(f"{resref}.git.json", {}).get("area", {})
    found = []
    if is_live(resref, area):
        if not area["loadscreen"]:
            found.append("no loading screen")
        outside = not area["flags"] & (INTERIOR | UNDERGROUND)
        if outside and not climate(area, variables):
            found.append("outdoors and above ground, but has no climate, so it never gets weather")
    if variables.get("climate") and variables["climate"] not in CLIMATES:
        found.append(f"climate {variables['climate']!r} isn't one inc_weather knows")
    baseline("area_setup", resref, found)


def test_module_area_list(facts):
    """A broken area list makes the module fail to load, so this has no baseline."""
    listed = facts["module.ifo.json"]["areas"]
    dupes = sorted({a for a in listed if listed.count(a) > 1})
    assert not dupes, f"listed twice in module.ifo: {dupes}"
    assert facts["module.ifo.json"]["entry"] in tfn.names("are"), "the module's start area has no .are file"


def test_climate_guess_matches_area_init():
    """Guards the copy of area_init's rules above."""
    text = tfn.script(tfn.NSS / "area_init.nss")
    for name in ("Neverwinter", "Port Llast", "Luskan", "TILESET_RESREF_RURAL_WINTER",
                 "TILESET_RESREF_FROZEN_WASTES", "TILESET_RESREF_RURAL_WINTER_FACELIFT", "TILESET_RESREF_DESERT"):
        assert name in text, f"area_init no longer mentions {name}. Update climate() in this file."
    for value in CLIMATES:
        assert f'"{value}"' in tfn.script(tfn.NSS / "inc_weather.nss"), f"inc_weather has no climate {value}"
